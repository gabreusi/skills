#!/usr/bin/env python3
"""export.py: copy the finished piece out of its work folder, under a clean name, in the formats asked for.

    python scripts/export.py WORK                                  # what `rounds.py ship` runs: config formats and folder
    python scripts/export.py WORK --formats png,aseprite           # this once, other formats
    python scripts/export.py WORK --to ~/Desktop --scales 1,8      # this once, another folder and other scales
    python scripts/export.py WORK --name health-potion             # another file name
    python scripts/export.py WORK --round 2                        # an earlier round instead of final/
    python scripts/export.py WORK --bundle WORK/export             # a folder made by `frames.py export`, as <name>/

A work folder holds sources, renders at several zooms, rounds and judge files. The person who asked
for a piece wants the piece: this writes only that, flat, into `output.export_dir` (default
`./pixel-art/`), named after the work folder's slug.

| format   | a still                                   | an animation                                              |
|----------|-------------------------------------------|-----------------------------------------------------------|
| png      | <name>.png, and <name>-<k>x.png per scale | <name>-sheet.png (one row of frames, 1x) and -sheet.json  |
| jpg      | <name>.jpg per scale, on the background   | no (it has no frames)                                     |
| webp     | <name>.webp per scale, lossless           | <name>.webp, animated, lossless, at the largest scale     |
| gif      | no                                        | <name>.gif at the largest scale, transparent              |
| aseprite | <name>.aseprite, 1x, layers, palette      | the same with every frame, its duration and a tag         |
| frames   | no                                        | <name>-frames/<name>-00.png ..., 1x                       |

Scales are integers, nearest neighbour; `preview` is the smallest one whose long side reaches 512 px.
JPG loses colour exactness and transparency: use it only where PNG is not accepted, at a scale of 4
or more. Layers in the Aseprite file are the pixels each layer shows in the finished piece (what one
layer hides of another is not there); a piece with no layer record (an imported image) is one layer.

A name is never taken from a file this work folder did not write: another piece's `potion.png`
stays, and this one becomes `potion-2.png`. What was written is recorded in WORK/exports.json.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import scopes  # noqa: E402
import work as workmod  # noqa: E402
from pixkit import aseprite  # noqa: E402


# ---------------------------------------------------------------- reading the finished piece
def _piece_name(work: Path, src: Path, rnd: str | None) -> str:
    names = workmod.read_json(work / "rounds" / "best.json").get("names", {})
    if rnd and names.get(rnd.lstrip("r")):
        return names[rnd.lstrip("r")]
    stems = sorted((f.name[:-7] for f in src.glob("*-1x.png") if not re.search(r"-(f\d+|sheet)-1x\.png$", f.name)),
                   key=len)
    if not stems:
        raise SystemExit(f"{src}: no <name>-1x.png (render, snapshot and ship first)")
    return stems[0]


def load(work: Path, rnd: int | None = None) -> dict:
    """The shipped piece: frames (RGBA arrays), durations, and layers when the render recorded them."""
    if rnd is None:
        src = work / "final"
        if not src.is_dir():
            raise SystemExit(f"{work}: no final/ (run `rounds.py ship` first, or pass --round N)")
        label = (src / "ROUND.txt").read_text().strip() if (src / "ROUND.txt").exists() else None
    else:
        src, label = work / "rounds" / f"r{rnd}" / "out", f"r{rnd}"
        if not src.is_dir():
            raise SystemExit(f"{work}: no rounds/r{rnd}/out")
    name = _piece_name(work, src, label)

    def num(p):
        return int(re.search(r"-f(\d+)-", p.name).group(1))

    files = sorted((f for f in src.glob(f"{name}-f*-1x.png") if re.fullmatch(re.escape(name) + r"-f\d+-1x\.png", f.name)), key=num)
    if len(files) < 2:
        files = [src / f"{name}-1x.png"]
    frames = [np.asarray(Image.open(f).convert("RGBA")) for f in files]
    man = workmod.read_json(src / "manifest.json")
    man = man if man.get("name") == name else {}
    durations = man.get("durations")
    if not (isinstance(durations, list) and len(durations) == len(frames)):
        durations = _gif_durations(src / f"{name}.gif", len(frames)) or [100] * len(frames)
    owners = []
    if man.get("layers"):
        for i in range(len(frames)):
            p = src / (f"{name}-f{i}-owner.png" if len(frames) > 1 else f"{name}-owner.png")
            if not p.exists():
                owners = []
                break
            owners.append(np.asarray(Image.open(p).convert("L")))
    return {"name": name, "round": label, "frames": frames, "durations": [int(d) for d in durations],
            "layers": _split_layers(frames, owners, man) if owners else None}


def _gif_durations(path: Path, n: int):
    if not path.exists():
        return None
    try:
        im, out = Image.open(path), []
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i)
            out.append(int(im.info.get("duration", 100)) or 100)
        return out if len(out) == n else None
    except (OSError, ValueError):
        return None


def _split_layers(frames, owners, man):
    """[(layer name, [frame, ...])], bottom first: each layer gets the pixels it owns in the finished
    frame. Owner values (pixkit export): 0 nothing (an opaque pixel there is the background), k+1 the
    layer of index k, `override_owner` a hand patch."""
    if any(o.shape != f.shape[:2] for o, f in zip(owners, frames)):
        return None
    wanted = [(0, "background")] + [(L["index"] + 1, L["name"]) for L in man["layers"]]
    wanted.append((int(man.get("override_owner", 255)), "patches"))
    known, out = {v for v, _ in wanted}, []
    for value, lname in wanted:
        cels = []
        for f, o in zip(frames, owners):
            m = (o == value) | (~np.isin(o, list(known)) if lname == "patches" else False)
            c = np.zeros_like(f)
            c[m] = f[m]
            cels.append(c)
        if any(c[..., 3].any() for c in cels):
            out.append((lname, cels))
    return out or None


# ---------------------------------------------------------------- writers
def _img(a, k=1):
    im = Image.fromarray(a, "RGBA")
    return im if k == 1 else im.resize((im.width * k, im.height * k), Image.NEAREST)


def _flat(a, k, background):
    rgb = tuple(int(background[i:i + 2], 16) for i in (1, 3, 5))
    bg = Image.new("RGBA", (a.shape[1] * k, a.shape[0] * k), rgb + (255,))
    bg.alpha_composite(_img(a, k))
    return bg.convert("RGB")


def _gif(frames, durations, path, k, background):
    """Exact colours and a transparent background when the clip has at most 255 colours; else each
    frame is reduced to 255 colours on the background colour. Returns a note or None."""
    note = None
    ms = [max(20, int(round(d / 10.0)) * 10) for d in durations]
    if ms != list(durations):
        note = f"gif: frame times rounded to 10 ms steps ({durations} -> {ms}); the aseprite and sheet files keep the exact ones"
    px = np.concatenate([f.reshape(-1, 4) for f in frames])
    cols = np.unique(px[px[:, 3] > 0][:, :3], axis=0)
    if len(cols) <= 255:
        lut = {tuple(c): i for i, c in enumerate(cols.tolist())}
        pal = cols.astype(np.uint8).tobytes() + bytes(3 * (256 - len(cols)))
        ims = []
        for f in frames:
            idx = np.full(f.shape[:2], 255, np.uint8)
            m = f[..., 3] > 0
            idx[m] = [lut[tuple(c)] for c in f[m][:, :3].tolist()]
            im = Image.fromarray(idx, "P")
            im.putpalette(pal)
            ims.append(im if k == 1 else im.resize((im.width * k, im.height * k), Image.NEAREST))
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=ms, loop=0, disposal=2,
                    transparency=255, optimize=False)
    else:
        ims = [_flat(f, k, background).quantize(255, dither=Image.Dither.NONE) for f in frames]
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=ms, loop=0, optimize=False)
        more = f"gif: {len(cols)} colours, more than a GIF holds: reduced to 255 on {background}, no transparency"
        note = f"{note}; {more}" if note else more
    return note


def _sheet(frames, durations, base, d: Path):
    h, w = frames[0].shape[:2]
    strip = np.concatenate(frames, axis=1)
    _img(strip).save(d / f"{base}-sheet.png")
    js = {"frames": [{"filename": f"{base} {i}", "frame": {"x": i * w, "y": 0, "w": w, "h": h}, "rotated": False,
                      "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h},
                      "sourceSize": {"w": w, "h": h}, "duration": int(ms)} for i, ms in enumerate(durations)],
          "meta": {"app": "pixel-art skill", "image": f"{base}-sheet.png", "format": "RGBA8888",
                   "size": {"w": w * len(frames), "h": h}, "scale": "1",
                   "frameTags": [{"name": base, "from": 0, "to": len(frames) - 1, "direction": "forward"}]}}
    (d / f"{base}-sheet.json").write_text(json.dumps(js, indent=1) + "\n")


def plan(piece: dict, base: str, formats, scales) -> list[tuple[str, str, object]]:
    """[(file name, what it is, writer(path) -> note or None)] for this piece, in the order asked."""
    frames, durations = piece["frames"], piece["durations"]
    h, w = frames[0].shape[:2]
    ks = scopes.resolve_scales(scales, w, h)
    top, anim, out = max(ks), len(frames) > 1, []

    def suffix(k):
        return "" if k == 1 else f"-{k}x"

    def size(k):
        return f"{w * k}x{h * k}"

    for fmt in dict.fromkeys(formats):
        if fmt == "png" and not anim:
            for k in ks:
                out.append((f"{base}{suffix(k)}.png", f"{size(k)}, " + ("the asset" if k == 1 else f"zoomed {k}x"),
                            lambda p, k=k: _img(frames[0], k).save(p)))
        elif fmt == "png":
            out.append((f"{base}-sheet.png", f"{len(frames)} frames of {w}x{h} in one row, the asset",
                        lambda p: _sheet(frames, durations, base, p.parent)))
            out.append((f"{base}-sheet.json", "frame boxes and times for the sheet", None))
        elif fmt == "jpg" and not anim:
            bg = piece["background"]
            for k in ks:
                out.append((f"{base}{suffix(k)}.jpg", f"{size(k)}, on {bg}",
                            lambda p, k=k: _flat(frames[0], k, bg).save(p, quality=95, subsampling=0)))
        elif fmt == "jpg":
            out.append((None, "jpg: not written for an animation (it has no frames); gif, webp or the sheet carry it", None))
        elif fmt == "webp" and not anim:
            for k in ks:
                out.append((f"{base}{suffix(k)}.webp", f"{size(k)}, lossless",
                            lambda p, k=k: _img(frames[0], k).save(p, lossless=True, quality=100, exact=True)))
        elif fmt == "webp":
            def webp(p):
                # kmin = kmax = 1: every frame whole. With frames stored as differences, libwebp 1.x drops
                # the transparency of some clips (seen 2026-12-10 on a 3-colour clip at 2x); read back to be sure.
                ims = [_img(f, top) for f in frames]
                ims[0].save(p, save_all=True, append_images=ims[1:], duration=durations, loop=0, lossless=True,
                            quality=100, exact=True, kmin=1, kmax=1)
                back = Image.open(p)
                for i, im in enumerate(ims):
                    back.seek(i)
                    if not (np.asarray(back.convert("RGBA")) == np.asarray(im)).all():
                        back.close()
                        p.unlink()
                        raise ValueError("this WebP encoder did not keep the frames exact")
            out.append((f"{base}.webp", f"{len(frames)} frames at {top}x, lossless", webp))
        elif fmt == "gif" and anim:
            out.append((f"{base}.gif", f"{len(frames)} frames at {top}x",
                        lambda p: _gif(frames, durations, p, top, piece["background"])))
        elif fmt == "aseprite":
            layers = piece["layers"]
            what = (f"{len(layers)} layers" if layers else "1 layer") + (f", {len(frames)} frames" if anim else "")
            out.append((f"{base}.aseprite", what, lambda p: aseprite.write(
                p, None if layers else frames, durations, layers, [(base, 0, len(frames) - 1)] if anim else None) and None))
        elif fmt == "frames" and anim:
            def write_frames(p):
                p.mkdir(parents=True, exist_ok=True)
                digits = max(2, len(str(len(frames) - 1)))
                for i, f in enumerate(frames):
                    _img(f).save(p / f"{base}-{i:0{digits}d}.png")
            out.append((f"{base}-frames", f"{len(frames)} numbered frames at 1x", write_frames))
    return out


# ---------------------------------------------------------------- where and under which name
def _base_dir(work: Path) -> Path:
    """The folder the session worked in when the piece was started (work.json, here or in the folder of
    the set this piece is a part of), so a relative export folder does not follow the shell around."""
    for d in [work, *work.parents][:3]:
        b = workmod.read_json(d / workmod.META).get("base")
        if b and Path(b).is_dir():
            return Path(b)
    return Path(os.getcwd())


def default_name(work: Path, piece_name: str) -> str:
    slug = workmod.read_json(work / workmod.META).get("slug")
    if slug:
        return slug
    stripped = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", work.name)
    return workmod.slugify(stripped) if stripped else piece_name


def free_name(want: str, dest: Path, names_for, mine: set[str]) -> str:
    """`want`, or want-2, want-3...: the first whose files are all free or already this work folder's."""
    k = 1
    while True:
        base = want if k == 1 else f"{want}-{k}"
        if all(not (dest / n).exists() or str((dest / n).resolve()) in mine for n in names_for(base)):
            return base
        k += 1


def run(work, formats=None, scales=None, to=None, name=None, rnd=None, bundle=None, env=None, log=print) -> dict | None:
    work = Path(work).resolve()
    cwd = _base_dir(work)
    cfg, _ = scopes.load_config(env, cwd)
    errs = scopes.validate_config(cfg)
    if errs:
        raise SystemExit("config error: " + "; ".join(errs))
    out_cfg = cfg["output"]
    formats = list(formats or out_cfg["formats"])
    scales = list(scales or out_cfg["scales"])
    bad = [f for f in formats if f not in scopes.FORMATS]
    if bad:
        raise SystemExit(f"unknown format(s) {bad}: use {', '.join(scopes.FORMATS)}")
    if to:
        dest = Path(to).expanduser().resolve()
    else:
        dest = scopes.output_dirs(env, cwd)["export"]["path"]
        if dest is None:
            log(f"not exported (output.export_dir is none): the piece is in {work / 'final'}")
            return None
    rec = workmod.read_json(work / workmod.EXPORTS)
    mine = set(rec.get("files", []))
    same_place = rec.get("dir") == str(dest)

    if bundle:
        src = Path(bundle).resolve()
        if not src.is_dir():
            raise SystemExit(f"{src}: not a folder")
        want = name or (rec.get("base") if same_place else None) or default_name(work, src.name)
        base = free_name(want, dest, lambda b: [b], mine)
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest / base, dirs_exist_ok=True)
        written, lines = [dest / base], [(f"{base}/", f"{sum(1 for f in (dest / base).rglob('*') if f.is_file())} files from {src.name}/")]
        notes, label = [], None
    else:
        piece = load(work, rnd)
        piece["background"] = out_cfg["background"]
        label = piece["round"]
        want = name or (rec.get("base") if same_place else None) or default_name(work, piece["name"])
        base = free_name(want, dest, lambda b: [n for n, _, _ in plan(piece, b, formats, scales) if n], mine)
        dest.mkdir(parents=True, exist_ok=True)
        written, lines, notes = [], [], []
        for fname, what, writer in plan(piece, base, formats, scales):
            if fname is None:
                notes.append(what)
                continue
            if writer is not None:
                try:
                    note = writer(dest / fname)
                except (OSError, KeyError, ValueError) as e:       # e.g. a Pillow build without WebP
                    notes.append(f"{fname}: not written ({e})")
                    continue
                if note:
                    notes.append(note)
            written.append(dest / fname)
            lines.append((fname, what))
        if base != want:
            notes.append(f"{want}.* in {dest} belongs to another piece: exported as {base}")

    files = sorted(mine | {str(p) for p in written}) if same_place else sorted(str(p) for p in written)
    (work / workmod.EXPORTS).write_text(json.dumps({
        "version": 1, "base": base, "dir": str(dest), "round": label,
        "when": datetime.datetime.now().isoformat(timespec="seconds"), "files": files}, indent=1) + "\n")
    log(f"exported{' ' + label if label else ''} to {dest}:")
    width = max((len(n) for n, _ in lines), default=0)
    for n, what in lines:
        log(f"  {n:<{width}}  {what}")
    for n in notes:
        log(f"note: {n}")
    log(f"work folder (sources, rounds, patches): {work}")
    return {"dir": dest, "base": base, "files": written, "notes": notes}


def _list(text):
    import yaml
    return [yaml.safe_load(x) for x in text.replace(",", " ").split()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work")
    ap.add_argument("--formats", help="this once, in place of output.formats: e.g. png,aseprite")
    ap.add_argument("--scales", help="this once, in place of output.scales: e.g. 1,8 or 1,preview")
    ap.add_argument("--to", help="this once, in place of output.export_dir")
    ap.add_argument("--name", help="file name, without extension (default: the work folder's slug)")
    ap.add_argument("--round", type=int, help="export rounds/rN instead of final/")
    ap.add_argument("--bundle", help="copy this folder (e.g. the one `frames.py export` wrote) as <name>/")
    a = ap.parse_args(argv)
    scales = _list(a.scales) if a.scales else None
    if scales and not all(s == "preview" or (isinstance(s, int) and 1 <= s <= scopes.MAX_SCALE) for s in scales):
        raise SystemExit(f"--scales: integers from 1 to {scopes.MAX_SCALE} and/or the word preview")
    run(a.work, _list(a.formats) if a.formats else None, scales, a.to, a.name, a.round, a.bundle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
