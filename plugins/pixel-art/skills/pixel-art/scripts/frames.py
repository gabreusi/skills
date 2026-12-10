#!/usr/bin/env python3
"""frames.py: consistency checks and export for animation frames and directions (any pipeline).

    python scripts/frames.py flicker out/knight-walking-south-f*-1x.png [--json]
    python scripts/frames.py drift out/knight-*-1x.png --ref out/knight-south-1x.png
    python scripts/frames.py propagate --before raw/knight-south-1x.png --after out/knight-south-1x.png \\
        --frames out/knight-walking-south-f*-1x.png            # writes the frames in place
    python scripts/frames.py export --clip walk-south='out/knight-walking-south-f*-1x.png' \\
        --clip walk-east='...' --base knight --scale 4 --ms 100 --out WORK/export
    python scripts/frames.py contact OUT.png --row raw='raw/knight-*-1x.png' --row refined='out/knight-*-1x.png' --scale 4

flicker: isolated changes in still regions between frames (a twinkle in video); report events, the
  ones past the JND ("visible"), and boxes per frame. Run before and after every refine step on a
  clip: the count must not grow.
drift: colours farther than the JND from every colour of the reference (default: the first image),
  per image; between frames of a clip, or between the directions of one character.
propagate: a fix made on one image copied to every frame whose pixels around it are identical to
  that image's before state; frames where the area moves are listed and left alone.
Frame order: by the number after `-f` in the file name.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from plab import motion as M  # noqa: E402
from plab import video as V  # noqa: E402


def _key(p):
    m = re.search(r"-f(\d+)", Path(p).stem)
    return (int(m.group(1)) if m else -1, p)


def expand(pats):
    out = []
    for pat in pats:
        hits = glob.glob(pat)
        out += sorted(hits, key=_key) if hits else ([pat] if Path(pat).exists() else [])
    return out


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("flicker"); p.add_argument("frames", nargs="+"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("drift"); p.add_argument("images", nargs="+"); p.add_argument("--ref"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("propagate"); p.add_argument("--before", required=True); p.add_argument("--after", required=True)
    p.add_argument("--frames", nargs="+", required=True); p.add_argument("--out-dir", help="default: in place")
    p = sub.add_parser("export"); p.add_argument("--clip", action="append", required=True, help="name='glob'")
    p.add_argument("--base", required=True); p.add_argument("--scale", type=int, default=4); p.add_argument("--ms", type=int, default=100)
    p.add_argument("--out", required=True); p.add_argument("--no-loop", action="store_true")
    p = sub.add_parser("contact"); p.add_argument("out"); p.add_argument("--row", action="append", required=True, help="label='glob'")
    p.add_argument("--scale", type=int, default=4)
    a = ap.parse_args(argv)

    if a.cmd == "flicker":
        files = expand(a.frames)
        r = M.flicker([load(f) for f in files])
        if a.json:
            print(json.dumps({k: v for k, v in r.items() if k != "list"}, indent=1))
        else:
            print(f"frames {r['frames']}: flicker events {r['events']} ({r['visible']} past the JND), "
                  f"still px {r['still_px']}; per frame {r['per_frame']}")
            for b in r["boxes"][:12]:
                print(f"  f{b['frame']} box {','.join(map(str, b['box']))} ({b['px']} px)  {Path(files[b['frame']]).name}")
        return 0
    if a.cmd == "drift":
        files = expand(a.images)
        ref = load(a.ref) if a.ref else None
        r = M.drift([load(f) for f in files], ref)
        if a.json:
            print(json.dumps(r, indent=1))
            return 0
        print(f"reference colours {r['reference_colors']}; colours over the set {r['union_colors']}; "
              f"mean share of pixels in drifted colours {r['mean_new_px_share']:.2%}")
        for f, row in zip(files, r["images"]):
            worst = ", ".join(f"{h} d={d:.3f} ({n} px)" for d, h, n in row["worst"][:3])
            print(f"  {Path(f).name}: {row['colors']} colours, {row['new_colors']} new ({row['new_px_share']:.2%} px){'; ' + worst if worst else ''}")
        return 0
    if a.cmd == "propagate":
        files = expand(a.frames)
        new, rep = M.propagate(load(a.before), load(a.after), [load(f) for f in files])
        for f, arr, r in zip(files, new, rep):
            dst = Path(a.out_dir) / Path(f).name if a.out_dir else Path(f)
            if r["applied"]:
                dst.parent.mkdir(parents=True, exist_ok=True)
                Image.fromarray(arr, "RGBA").save(dst)
            print(f"{Path(f).name}: " + (f"applied ({r['px']} px)" if r["applied"] else f"not applied: {r['why']}"))
        return 0
    if a.cmd == "export":
        clips = {}
        for c in a.clip:
            name, _, pat = c.partition("=")
            files = expand([pat])
            if not files:
                print(f"no files for clip {name}: {pat}", file=sys.stderr)
                return 2
            clips[name] = [Image.open(f).convert("RGBA") for f in files]
        rep = V.export(clips, a.out, a.base, a.scale, a.ms, not a.no_loop)
        t = rep["timing"]
        print(f"exported {len(clips)} clip(s) to {a.out}: frames at 1x and {a.scale}x, sheets with Aseprite JSON, GIFs")
        print(f"timing: {t['frame_ms']} ms per frame ({t['fps']} fps); video frames per art frame: {t['video_frames_per_art_frame']}")
        for k, v in rep["clips"].items():
            print(f"  {k}: {v['frames']} frames {v['size'][0]}x{v['size'][1]}, {v['colors']} colours" + (f"; {v['gif_note']}" if v["gif_note"] else ""))
        return 0
    if a.cmd == "contact":
        from pixkit.imaging import contact
        from PIL import ImageDraw
        rows = []
        for r in a.row:
            label, _, pat = r.partition("=")
            files = expand([pat])
            ims = [Image.open(f).convert("RGBA") for f in files]
            sheet = contact(ims, a.scale)
            lab = Image.new("RGBA", (sheet.width, sheet.height + 14), (40, 40, 46, 255))
            ImageDraw.Draw(lab).text((4, 1), label, fill=(230, 230, 230, 255))
            lab.alpha_composite(sheet, (0, 14))
            rows.append(lab)
        out = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows)), (40, 40, 46, 255))
        y = 0
        for r in rows:
            out.alpha_composite(r, (0, y))
            y += r.height
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        out.save(a.out)
        print(f"wrote {a.out} ({len(rows)} rows)")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
