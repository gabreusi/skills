"""Export animation clips for video and game engines.

For each clip (an animation in one direction, or the rotations as a one-row clip):
    <out>/frames/1x/<clip>/<base>-<clip>-0000.png ...   numbered frames, 1 art pixel = 1 px
    <out>/frames/<k>x/<clip>/<base>-<clip>-0000.png ...  the same at the integer scale k (nearest)
    <out>/sheets/<base>-<clip>-sheet.png + .json        one-row sheet, Aseprite JSON (pixelart.anim.sheet)
    <out>/gif/<base>-<clip>-<k>x.gif                    preview at k, transparent, exact frame times
and for the whole set: <out>/sheets/<base>-all-sheet.png + .json (one row per clip, a frameTag per
clip), <out>/<base>-contact-<k>x.png, and <out>/timing.json with the frame time and what it is in
video frames. Frame times must be multiples of 10 ms (GIF stores centiseconds).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

from pixelart import anim, render
from pixkit.imaging import contact


def _arr(f):
    return np.asarray(f.convert("RGBA") if isinstance(f, Image.Image) else f)


def to_asset(name, frames, ms, loop=True, scale=1):
    """RGBA frames -> pixelart Asset (indices, masks, durations), optionally upscaled by `scale`."""
    arrs = [_arr(f) for f in frames]
    if scale > 1:
        arrs = [np.repeat(np.repeat(a, scale, 0), scale, 1) for a in arrs]
    opaque = np.concatenate([a[a[..., 3] > 0][:, :3] for a in arrs]) if arrs else np.zeros((0, 3), np.uint8)
    cols = np.unique(opaque, axis=0) if len(opaque) else np.zeros((1, 3), np.uint8)
    lut = {tuple(c): i for i, c in enumerate(cols.tolist())}
    out = []
    for a in arrs:
        mask = a[..., 3] > 0
        idx = np.zeros(mask.shape, int)
        if mask.any():
            idx[mask] = [lut[tuple(c)] for c in a[mask][:, :3].tolist()]
        h, w = mask.shape
        out.append(render.Frame(idx, mask, int(ms), (w // 2, h - 1)))
    return render.Asset({"name": name, "loop": loop}, out, [tuple(c) for c in cols.tolist()])


def export(clips, out, base, scale=4, ms=100, loop=True, video_fps=(24, 30, 60)):
    """`clips`: {clip name: [frames]} (PIL images or RGBA arrays, one size per clip). Returns a report."""
    if ms % 10:
        raise ValueError(f"frame time {ms} ms: use a multiple of 10 ms (GIF stores centiseconds)")
    if scale < 1 or int(scale) != scale:
        raise ValueError("scale must be a positive integer (nearest neighbour only)")
    out = Path(out)
    rep = {"base": base, "scale": scale, "frame_ms": ms, "clips": {}, "files": []}
    all_frames, tags, entries = [], [], []
    nframes = 0
    cell = None
    for clip, frames in clips.items():
        arrs = [_arr(f) for f in frames]
        if len({a.shape for a in arrs}) > 1:
            raise ValueError(f"clip {clip}: frames differ in size")
        cell = cell or arrs[0].shape[:2]
        for k in (1, scale) if scale > 1 else (1,):
            d = out / "frames" / f"{k}x" / clip
            d.mkdir(parents=True, exist_ok=True)
            for i, a in enumerate(arrs):
                im = Image.fromarray(a, "RGBA")
                if k > 1:
                    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
                im.save(d / f"{base}-{clip}-{i:04d}.png")
        asset = to_asset(f"{base}-{clip}", arrs, ms, loop)
        (out / "sheets").mkdir(parents=True, exist_ok=True)
        img, js = anim.sheet(asset, mode="RGBA")
        img.save(out / "sheets" / f"{base}-{clip}-sheet.png")
        js["meta"]["image"] = f"{base}-{clip}-sheet.png"
        anim.write_json(js, out / "sheets" / f"{base}-{clip}-sheet.json")
        (out / "gif").mkdir(parents=True, exist_ok=True)
        data, problem = anim.gif_bytes(to_asset(f"{base}-{clip}", arrs, ms, loop, scale))
        gif = out / "gif" / f"{base}-{clip}-{scale}x.gif"
        if data is None:                                 # > 255 colours: preview on a checker instead
            from pixkit.imaging import save_gif
            save_gif([Image.fromarray(a, "RGBA") for a in arrs], [ms] * len(arrs), gif, scale)
            problem = f"{problem}; preview written on a checker background"
        else:
            gif.write_bytes(data)
        rep["clips"][clip] = {"frames": len(arrs), "size": [arrs[0].shape[1], arrs[0].shape[0]],
                              "colors": len(asset.colors), "gif_note": problem}
        start = nframes
        nframes += len(arrs)
        all_frames.append(arrs)
        tags.append({"name": clip, "from": start, "to": start + len(arrs) - 1, "direction": "forward",
                     "repeat": "0" if loop else "1"})
    # combined sheet: one row per clip
    h = max(a[0].shape[0] for a in all_frames)
    w = max(a[0].shape[1] for a in all_frames)
    cols = max(len(a) for a in all_frames)
    sheet = Image.new("RGBA", (cols * w, len(all_frames) * h))
    for r, arrs in enumerate(all_frames):
        for c, a in enumerate(arrs):
            sheet.paste(Image.fromarray(a, "RGBA"), (c * w, r * h))
            entries.append({"filename": f"{base} {tags[r]['name']} {c}", "frame": {"x": c * w, "y": r * h, "w": a.shape[1], "h": a.shape[0]},
                            "rotated": False, "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": a.shape[1], "h": a.shape[0]},
                            "sourceSize": {"w": a.shape[1], "h": a.shape[0]}, "duration": ms})
    sheet.save(out / "sheets" / f"{base}-all-sheet.png")
    anim.write_json({"frames": entries, "meta": {"app": "pixel-art skill plab.video", "image": f"{base}-all-sheet.png",
                                                 "format": "RGBA8888", "size": {"w": sheet.width, "h": sheet.height}, "scale": "1",
                                                 "frameTags": tags, "layers": [{"name": "art", "opacity": 255, "blendMode": "normal"}]}},
                    out / "sheets" / f"{base}-all-sheet.json")
    rows = [contact([Image.fromarray(a, "RGBA") for a in arrs], scale) for arrs in all_frames]
    cw = max(r.width for r in rows)
    cs = Image.new("RGBA", (cw, sum(r.height for r in rows)), (40, 40, 46, 255))
    y = 0
    for r in rows:
        cs.alpha_composite(r, (0, y))
        y += r.height
    cs.save(out / f"{base}-contact-{scale}x.png")
    holds = {f"{fps} fps": round(ms * fps / 1000, 3) for fps in video_fps}
    timing = {"frame_ms": ms, "fps": round(1000 / ms, 3), "video_frames_per_art_frame": holds, "loop": loop,
              "scale_exported": [1, scale], "note": "hold each art frame for the number of video frames shown; "
              "a non-integer hold means the editor will round: pick a frame time that divides evenly"}
    (out / "timing.json").write_text(json.dumps(timing, indent=1) + "\n")
    rep["timing"] = timing
    rep["files"] = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    return rep
