#!/usr/bin/env python3
"""patch.py: fix pixels through text. Dump a box as letters, edit the letters, apply them back.

    python scripts/patch.py dump IMG --box x,y,w,h [--margin 2] --out patches/03-horn-tip.txt
            [--palette set.json] [--manifest out/manifest.json] [--finding "F2: horn tip blunt"]
    python scripts/patch.py apply IMG PATCH --out OUT                 # refuses on any mismatch
    python scripts/patch.py status IMG PATCH...                       # would each patch apply, or is it stale?
    python scripts/patch.py recolor IMG --from '#5a3020' --to '#6b3a26' --box x,y,w,h --out OUT
    python scripts/patch.py ramp-shift IMG --box x,y,w,h --steps 1 --out OUT [--ramps ramps.json]

Why text: the model reads letters on a grid exactly, and pixels in an image reliably only at 32x
or more. Decide every change on the text; the images `apply` writes (the box at 32x, the whole
image at 4x, before | after) are for the critic and the owner.

`dump` writes a header (sha256 of the image's pixels and of the region, the box, the margin), a
legend with one symbol per colour present in the box and margin (RGBA hex, pixel count, the role
name when a manifest.json gives one) plus, marked '+', the other colours the palette allows; and
the grid with the margin rows ('r') and margin columns (outside the bars) read-only. With more
colours than symbols (62) it stops: consolidate first (scripts/consolidate.py merge).

`apply` refuses when the image changed since the dump, a symbol is not in the legend, the grid's
shape changed, or a change falls outside the box. It writes OUT, OUT-stem.box-32x.png and
OUT-stem.full-4x.png, prints the changed pixel count, and warns above a quarter of the box.

`recolor` and `ramp-shift` change colours without per-pixel edits (a hue fix, a light fix);
`--patch-out FILE` also saves the edit as a patch, so a re-render of a manual piece keeps it
(templates/make.py applies patches/*.txt in name order; stale patches are reported, not applied).
Ramps for `ramp-shift`: --ramps JSON ({"name": ["#hex", ... dark to light]}), else the roles of
the manifest beside IMG, else inferred from the image's colours by hue (printed; check them).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from pixkit import patch as P  # noqa: E402
from pixkit.grid import parse_hex, rgba_hex  # noqa: E402
from pixkit.imaging import on_checker, zoom, zoom_grid  # noqa: E402


def load(path):
    return P.as_rgba(np.asarray(Image.open(path).convert("RGBA")))


def save(arr, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(path)


def parse_box(s):
    v = [int(t) for t in s.split(",")]
    if len(v) != 4:
        raise SystemExit("--box is x,y,w,h")
    return tuple(v)


def manifest_for(img, explicit=None):
    p = Path(explicit) if explicit else Path(img).parent / "manifest.json"
    if p.is_file():
        try:
            return json.loads(p.read_text())
        except ValueError:
            return None
    return None


def role_names(manifest):
    return {rgba_hex(parse_hex(r["hex"])): r["name"] for r in (manifest or {}).get("roles", [])}


def palette_colors(path):
    d = json.loads(Path(path).read_text())
    cols = d.get("colors", d) if isinstance(d, dict) else d
    return [parse_hex(c) for c in cols]


def compare(before, after, box, out):
    """Before | after: the box at 32x (grid and rulers) and the whole image at 4x."""
    stem = Path(out).with_suffix("")
    b, a = Image.fromarray(before, "RGBA"), Image.fromarray(after, "RGBA")
    pair = []
    for z, crop, name in ((32, box, f"{stem}.box-32x.png"), (4, None, f"{stem}.full-4x.png")):
        if crop:
            ib, ia = zoom_grid(b, z, 8, crop), zoom_grid(a, z, 8, crop)
        else:
            ib, ia = on_checker(zoom(b, z), z), on_checker(zoom(a, z), z)
        sheet = Image.new("RGBA", (ib.width + ia.width + 16, max(ib.height, ia.height)), (20, 20, 24, 255))
        sheet.paste(ib, (0, 0))
        sheet.paste(ia, (ib.width + 16, 0))
        sheet.save(name)
        pair.append(name)
    return pair


def finish(before, after, box, out, changed, patch_out=None, meta=None, margin=2):
    save(after, out)
    imgs = compare(before, after, box, out)
    _, _, w, h = box
    share = changed / float(w * h)
    print(f"wrote {out}; changed {changed} px ({share:.0%} of the {w}x{h} box)")
    print("compare: " + "  ".join(imgs))
    if share > P.WARN_SHARE:
        print(f"WARNING: more than a quarter of the box changed; this is a redraw, not a local fix. "
              "Keep it only if a blind pair judgement prefers it.")
    if patch_out:
        text = P.dump(before, box, margin, meta=meta, content=after)
        Path(patch_out).parent.mkdir(parents=True, exist_ok=True)
        Path(patch_out).write_text(text)
        print(f"saved as patch {patch_out}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dump")
    d.add_argument("image")
    d.add_argument("--box", required=True)
    d.add_argument("--margin", type=int, default=2)
    d.add_argument("--out", required=True)
    d.add_argument("--palette", help="JSON palette whose other colours the fixer may use")
    d.add_argument("--manifest", help="manifest.json for role names (default: beside the image)")
    d.add_argument("--finding", help="the critic finding this patch answers (kept in the header)")
    d.add_argument("--frame", type=int)
    a_ = sub.add_parser("apply")
    a_.add_argument("image")
    a_.add_argument("patch")
    a_.add_argument("--out", required=True)
    st = sub.add_parser("status")
    st.add_argument("image")
    st.add_argument("patches", nargs="+")
    for name in ("recolor", "ramp-shift"):
        o = sub.add_parser(name)
        o.add_argument("image")
        o.add_argument("--box")
        o.add_argument("--mask", help="PNG; white or opaque pixels are in")
        o.add_argument("--out", required=True)
        o.add_argument("--patch-out", help="also save the edit as a persistent patch")
        o.add_argument("--finding")
        if name == "recolor":
            o.add_argument("--from", dest="src", required=True)
            o.add_argument("--to", dest="dst", required=True)
        else:
            o.add_argument("--steps", type=int, required=True, help="+ lighter, - darker")
            o.add_argument("--ramps", help='JSON {"name": ["#hex", ...]} dark to light')
            o.add_argument("--manifest")
    a = ap.parse_args(argv)

    if a.cmd == "dump":
        img = load(a.image)
        man = manifest_for(a.image, a.manifest)
        extras = palette_colors(a.palette) if a.palette else \
            [parse_hex(r["hex"]) for r in (man or {}).get("roles", [])]
        meta = {"image": a.image, "frame": a.frame, "finding": a.finding, "palette": a.palette}
        try:
            text = P.dump(img, parse_box(a.box), a.margin, role_names(man), extras, meta)
        except P.PatchError as e:
            print(f"refused: {e}", file=sys.stderr)
            return 2
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text)
        n_col = sum(1 for ln in text.splitlines() if ln.startswith("  ") and not ln.startswith("  .")
                    and not ln.startswith("  +"))
        print(f"wrote {a.out}: {len(text)} characters (~{round(len(text) / 2.3)} tokens), "
              f"{n_col} colours in the region")
        return 0

    if a.cmd in ("apply", "status"):
        img = load(a.image)
        if a.cmd == "status":
            bad = 0
            for f in a.patches:
                p = P.parse(Path(f).read_text())
                try:
                    _, ch = P.apply(img, p, check_image=False)
                    print(f"{f}: applies, {len(ch)} px")
                except P.PatchError as e:
                    bad += 1
                    print(f"{f}: {'stale' if str(e).startswith('stale') else 'refused: ' + str(e)}")
            return 1 if bad else 0
        try:
            p = P.parse(Path(a.patch).read_text())
            out, changed = P.apply(img, p)
        except P.PatchError as e:
            print(f"refused: {e}", file=sys.stderr)
            return 2
        finish(img, out, p.box, a.out, len(changed))
        return 0

    img = load(a.image)
    box = parse_box(a.box) if a.box else (0, 0, img.shape[1], img.shape[0])
    mask = None
    if a.mask:
        m = np.asarray(Image.open(a.mask).convert("RGBA"))
        mask = (m[..., 3] > 0) & (m[..., :3].max(axis=2) > 127)
    meta = {"image": a.image, "finding": a.finding, "op": a.cmd}
    if a.cmd == "recolor":
        out, n = P.recolor(img, a.src, a.dst, box, mask)
    else:
        if a.ramps:
            ramps = {k: [parse_hex(c) for c in v] for k, v in json.loads(Path(a.ramps).read_text()).items()}
        else:
            man = manifest_for(a.image, a.manifest)
            ramps = P.ramps_from_roles(man["roles"]) if man else {}
            if not ramps:
                ramps = P.ramps_from_colors(np.unique(img.reshape(-1, 4), axis=0).tolist())
                print("ramps inferred from the image (dark to light):")
                for k, v in ramps.items():
                    print(f"  {k}: " + " ".join(rgba_hex(c)[:7] for c in v))
        out, n, unmapped = P.ramp_shift(img, a.steps, ramps, box, mask)
        if unmapped:
            print(f"not in any ramp, left unchanged: {' '.join(unmapped)}")
    finish(img, out, box, a.out, n, a.patch_out, meta)
    return 0


if __name__ == "__main__":
    sys.exit(main())
