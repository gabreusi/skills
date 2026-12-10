#!/usr/bin/env python3
"""exemplar.py: pieces the owner accepts, kept as letter grids to start new pieces from.

  exemplar.py add IMAGE NAME [--notes FILE]    store a finished 1x PNG as an exemplar in the user scope
  exemplar.py list                             the exemplars there are
  exemplar.py path NAME                        the folder of one (grid.txt, legend.json, piece-1x.png, NOTES.md)
  exemplar.py alone PNG --keep "#hex,#hex" [--box x,y,w,h] --out FILE [--zoom 8]
                                               one object cut out of its piece, on grey, for a cold read

An exemplar carries a manner: which colours there are and what each is for, how edges, shadows and
textures are placed by hand. It does not carry the form of a new object; the playbook
(playbooks/from-an-exemplar.md) asks for that in writing before any pixel. Exemplars live in the user
scope (PIXEL_ART_HOME, see scopes.py), never in the plugin: they are the owner's pieces.
Why: ../../../DESIGN.md section 14.5.
"""
from __future__ import annotations

import argparse
import json
import shutil
import string
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import scopes

LETTERS = string.ascii_lowercase + string.ascii_uppercase + string.digits


def root() -> Path:
    return scopes.user_dir()[0] / "exemplars"


def to_grid(image: Path):
    """(rows, legend): the piece as letters, darkest colour first; '.' is transparent."""
    im = np.array(Image.open(image).convert("RGBA"))
    cols = {}
    for p in im.reshape(-1, 4):
        if p[3] >= 128:
            k = "#%02x%02x%02x" % tuple(int(v) for v in p[:3])
            cols[k] = cols.get(k, 0) + 1
    if len(cols) > len(LETTERS):
        raise SystemExit(f"{len(cols)} colours: an exemplar is a finished pixel-art piece with at most {len(LETTERS)}")
    lum = lambda h: 0.2126 * int(h[1:3], 16) + 0.7152 * int(h[3:5], 16) + 0.0722 * int(h[5:7], 16)
    legend = {LETTERS[i]: h for i, h in enumerate(sorted(cols, key=lum))}
    back = {h: ch for ch, h in legend.items()}
    rows = ["".join(back["#%02x%02x%02x" % tuple(int(v) for v in px[:3])] if px[3] >= 128 else "." for px in line) for line in im]
    return rows, legend, cols


def add(image: Path, name: str, notes: Path | None) -> Path:
    d = root() / name
    d.mkdir(parents=True, exist_ok=True)
    rows, legend, cols = to_grid(image)
    head = [f"# exemplar {name}: {len(rows[0])}x{len(rows)}, {len(legend)} colours. '.' is transparent; rows are y = 0.., columns x = 0..",
            "# letter  colour   pixels   (write what each colour is for in NOTES.md)"]
    head += [f"# {ch}  {h}  {cols[h]}" for ch, h in legend.items()]
    (d / "grid.txt").write_text("\n".join(head + rows) + "\n")
    (d / "legend.json").write_text(json.dumps(legend, indent=1) + "\n")
    shutil.copy(image, d / "piece-1x.png")
    if notes:
        shutil.copy(notes, d / "NOTES.md")
    elif not (d / "NOTES.md").exists():
        (d / "NOTES.md").write_text(f"# {name}: what the piece does, region by region\n\n(to write: each colour's job; how edges, shadows, textures and outlines are placed; rows and columns of each region)\n")
    return d


def load(name_or_dir):
    """(text, legend) of an exemplar for a make.py: text is the grid without its comment lines, legend
    maps each letter to a colour hex. Build roles from the legend and pass both to grid.from_ascii."""
    d = Path(name_or_dir)
    if not (d / "grid.txt").exists():
        d = root() / str(name_or_dir)
    rows = [r for r in (d / "grid.txt").read_text().splitlines() if r and not r.startswith("#")]
    return "\n".join(rows), json.loads((d / "legend.json").read_text())


def alone(png: Path, keep: list[str], box, out: Path, zoom: int) -> None:
    im = np.array(Image.open(png).convert("RGBA"))
    H, W = im.shape[:2]
    hexs = np.array([["#%02x%02x%02x" % tuple(int(v) for v in im[y, x, :3]) for x in range(W)] for y in range(H)])
    m = np.isin(hexs, [k.lower() for k in keep]) & (im[..., 3] >= 128)
    if box:
        x, y, w, h = box
        inside = np.zeros((H, W), bool); inside[y:y + h, x:x + w] = True
        m &= inside
    if not m.any():
        raise SystemExit("nothing kept: check --keep and --box")
    ys, xs = np.nonzero(m)
    cut = np.zeros_like(im); cut[m] = im[m]
    cut = cut[max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3]
    a = Image.fromarray(cut, "RGBA")
    sheet = Image.new("RGBA", (a.width * (zoom + 1) + 30, a.height * zoom + 20), (118, 118, 126, 255))
    sheet.alpha_composite(a, (10, 10))
    sheet.alpha_composite(a.resize((a.width * zoom, a.height * zoom), Image.NEAREST), (a.width + 20, 10))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(out)
    print(f"{out}: {int(m.sum())} px of the object, at 1x and {zoom}x. Read it cold: is it the thing, with nothing around to say so?")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("image", type=Path); a.add_argument("name"); a.add_argument("--notes", type=Path)
    sub.add_parser("list")
    p = sub.add_parser("path"); p.add_argument("name")
    o = sub.add_parser("alone"); o.add_argument("png", type=Path); o.add_argument("--keep", required=True); o.add_argument("--box")
    o.add_argument("--out", type=Path, required=True); o.add_argument("--zoom", type=int, default=8)
    args = ap.parse_args(argv)
    if args.cmd == "add":
        print(add(args.image, args.name, args.notes))
    elif args.cmd == "list":
        r = root()
        names = sorted(d.name for d in r.iterdir() if (d / "grid.txt").exists()) if r.exists() else []
        for n in names:
            leg = json.loads((r / n / "legend.json").read_text())
            rows = [x for x in (r / n / "grid.txt").read_text().splitlines() if x and not x.startswith("#")]
            print(f"{n}  {len(rows[0])}x{len(rows)}  {len(leg)} colours  {r / n}")
        if not names:
            print(f"no exemplar in {r}")
    elif args.cmd == "path":
        print(root() / args.name)
    else:
        alone(args.png, args.keep.split(","), [int(v) for v in args.box.split(",")] if args.box else None, args.out, args.zoom)
    return 0


if __name__ == "__main__":
    sys.exit(main())
