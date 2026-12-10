#!/usr/bin/env python3
"""view.py: zoom any PNG with a pixel grid and coordinate rulers, optionally a crop.

    python scripts/view.py out/piece-1x.png --zoom 8 --out /tmp/v.png
    python scripts/view.py out/piece-1x.png --crop 40,60,32,24 --zoom 12 --out /tmp/face.png

    python scripts/view.py out/piece-1x.png --tiles 16 --out /tmp/tiles     # 16x16 blocks at 32x
    python scripts/view.py out/piece-1x.png --ascii --crop 8,4,16,12         # exact pixels as text
    python scripts/view.py --sheet out/rock-s*-1x.png --zoom 4 --out /tmp/seeds.png   # pick a seed
    (to edit pixels as text and write them back, use scripts/patch.py dump / apply)

Rulers label every 8th pixel in source coordinates (red lines), so positions read off the view
can be typed straight into code. You cannot read single pixels reliably below about 32 screen pixels
per art pixel (DESIGN.md section 1): inspect pixels in --tiles at 32x or in --ascii, count
with scripts, and leave the 1x read to the blind gate.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
from pixkit.imaging import zoom_grid, zoom, on_checker, sheet  # noqa: E402
from pixkit.grid import SYMBOLS  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("png", nargs="+", help="one PNG (several with --sheet)")
    ap.add_argument("--zoom", type=int, default=None, help="default 8 (--sheet: 4)")
    ap.add_argument("--crop", help="x,y,w,h in source pixels")
    ap.add_argument("--every", type=int, default=8, help="strong grid line every N pixels")
    ap.add_argument("--plain", action="store_true", help="no grid (a clean zoom)")
    ap.add_argument("--tiles", type=int, metavar="N", help="write NxN-pixel blocks at --zoom 32 into the --out folder")
    ap.add_argument("--ascii", action="store_true", help="print the pixels as letters with a colour legend")
    ap.add_argument("--sheet", action="store_true",
                    help="a labelled contact sheet of all the PNGs (seed candidates), --cols per row")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.sheet:
        if not a.out:
            ap.error("--out is required with --sheet")
        names = [os.path.splitext(os.path.basename(p))[0] for p in a.png]
        out = sheet([Image.open(p).convert("RGBA") for p in a.png], names, a.zoom or 4, a.cols)
        out.save(a.out)
        print(f"{a.out}: {out.size[0]}x{out.size[1]}, {len(a.png)} candidates")
        return
    if len(a.png) > 1:
        ap.error("several PNGs need --sheet")
    zoom_given = a.zoom is not None
    a.zoom = a.zoom or 8
    a.png = a.png[0]
    im = Image.open(a.png).convert("RGBA")
    crop = tuple(int(v) for v in a.crop.split(",")) if a.crop else None
    if a.ascii:
        print(ascii_dump(im, crop))
        return
    if not a.out:
        ap.error("--out is required unless --ascii")
    if a.tiles:
        z = a.zoom if zoom_given else 32
        for name, size in write_tiles(im, a.tiles, z, a.out):
            print(f"{name}: {size[0]}x{size[1]}")
        return
    if a.plain:
        if crop:
            x, y, w, h = crop
            im = im.crop((x, y, x + w, y + h))
        out = on_checker(zoom(im, a.zoom), a.zoom)
    else:
        out = zoom_grid(im, a.zoom, a.every, crop)
    out.save(a.out)
    print(f"{a.out}: {out.size[0]}x{out.size[1]}")


def ascii_dump(im, crop=None):
    """One letter per pixel ('.' transparent) and a legend of hex colours, with x/y rulers."""
    if crop:
        x0, y0, w, h = crop
    else:
        x0, y0, (w, h) = 0, 0, im.size
    px = im.load()
    letters = SYMBOLS
    legend, rows = {}, []
    for y in range(y0, y0 + h):
        row = []
        for x in range(x0, x0 + w):
            r, g, b, a = px[x, y]
            if a == 0:
                row.append(".")
                continue
            key = f"#{r:02x}{g:02x}{b:02x}"
            if key not in legend:
                legend[key] = letters[len(legend)] if len(legend) < len(letters) else "?"
            row.append(legend[key])
        rows.append(f"{y:3d} " + "".join(row))
    head = "    " + "".join(str((x0 + i) % 10) for i in range(w))
    leg = "  ".join(f"{v}={k}" for k, v in legend.items())
    return "\n".join([head] + rows + ["legend: " + leg])


def write_tiles(im, n, z, outdir):
    """Cut the image into n x n blocks (with 1 px of overlap context) and save each with rulers."""
    os.makedirs(outdir, exist_ok=True)
    W, H = im.size
    out = []
    for y in range(0, H, n):
        for x in range(0, W, n):
            w, h = min(n, W - x), min(n, H - y)
            t = zoom_grid(im, z, 8, (x, y, w, h))
            name = os.path.join(outdir, f"tile-x{x}-y{y}.png")
            t.save(name)
            out.append((name, t.size))
    return out


if __name__ == "__main__":
    main()
