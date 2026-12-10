#!/usr/bin/env python3
"""refs.py: record an image the user brings (a reference, a sketch, a sprite made elsewhere) before
any use, with where it came from and its licence.

    python scripts/refs.py add WORK img.png --subject "old knight, 3/4 view" \\
        --origin "PixelLab web app" [--licence "..."] [--prompt "..."] [--seed N]

The image is copied to WORK/refs/<slug>-<seed>.png with a .json beside it, and one line is added to
WORK/sources.md. Images never go into a git repository.

    python scripts/refs.py unscale refs/sprite-x.png --out refs/sprite-1x.png [--scale K]

Pixel art saved upscaled (a screenshot at 4x, an export at 8x) is brought back to one pixel per art
pixel, exactly: the block size and offset are found from the runs of identical rows and columns, and
every block must be one colour. Mixed blocks (smoothing, JPEG, a non-integer scale) make it refuse
and print how many blocks are mixed; then it is not pixel art at that scale, and nothing is guessed.

Replaces gen.py (removed in 0.2.0, DESIGN.md section 8): its image-generator backends and the
generated-mockup route are replaced by the PixelLab pipeline; `reduce` downscaled a
generated figure by vote and destroyed it at 32 px, and nothing in either pipeline needs it.
"""
import argparse
import datetime
import io
import json
import re
import sys
from pathlib import Path


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "ref"


def save(work, subject, raw, meta):
    from PIL import Image
    d = Path(work) / "refs"
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{slug(subject)}-{meta.get('seed', 'x')}.png"
    if out.exists():
        raise SystemExit(f"{out} exists; use another --seed")
    Image.open(io.BytesIO(raw)).convert("RGBA").save(out)
    meta = {**meta, "file": str(out), "date": datetime.date.today().isoformat()}
    out.with_suffix(".json").write_text(json.dumps(meta, indent=1) + "\n")
    with open(Path(work) / "sources.md", "a") as f:
        f.write(f"{out.relative_to(work)} | from: {meta.get('origin', '?')} | "
                f"licence: {meta.get('licence', 'unknown: ask the user')} | prompt: {meta.get('prompt', '')}\n")
    print(out)
    return out


def find_scale(a):
    """Block size and offset (k, ox, oy) of an integer-upscaled image, from the gcd of the runs of
    identical columns and rows, the first and last run excluded (the border may cut them)."""
    from math import gcd
    import numpy as np

    def runs(axis):
        lines = a if axis == 0 else a.transpose(1, 0, 2)
        same = np.all(lines[1:] == lines[:-1], axis=(1, 2))
        out, n = [], 1
        for s_ in same:
            if s_:
                n += 1
            else:
                out.append(n)
                n = 1
        out.append(n)
        return out

    ry, rx = runs(0), runs(1)
    inner = ry[1:-1] + rx[1:-1] or ry + rx
    k = 0
    for r in inner:
        k = gcd(k, r)
    return max(k, 1), rx[0] % max(k, 1), ry[0] % max(k, 1)


def unscale(src, out, scale=None):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(src).convert("RGBA"))
    k, ox, oy = find_scale(a)
    if scale:
        k, ox, oy = int(scale), 0, 0
    if k == 1:
        raise SystemExit(f"{src}: no block size above 1 found; it is already 1x, or not upscaled pixel art")
    H, W = a.shape[:2]
    h, w = (H - oy) // k, (W - ox) // k
    blocks = a[oy:oy + h * k, ox:ox + w * k].reshape(h, k, w, k, 4)
    ref = blocks[:, :1, :, :1]
    mixed = int((~np.all(blocks == ref, axis=(1, 3, 4))).sum())
    if mixed:
        raise SystemExit(f"{src}: {mixed} of {h * w} {k}x{k} blocks hold more than one colour "
                         "(smoothing, JPEG or a non-integer scale): refusing, nothing written")
    Image.fromarray(np.ascontiguousarray(ref[:, 0, :, 0])).save(out)
    print(f"{out}: {w}x{h} from {W}x{H}, block {k}, offset {ox},{oy}")
    return k


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("work"); p.add_argument("image"); p.add_argument("--subject", required=True)
    p.add_argument("--origin", required=True, help="where the image came from (a tool, a site, the user's own drawing)")
    p.add_argument("--prompt", default=""); p.add_argument("--seed", default="x")
    p.add_argument("--licence", default="unknown: ask the user")
    p = sub.add_parser("unscale")
    p.add_argument("image"); p.add_argument("--out", required=True)
    p.add_argument("--scale", type=int, help="block size, when the image has too few edges to find it")
    a = ap.parse_args(argv)
    if a.cmd == "unscale":
        unscale(a.image, a.out, a.scale)
        return
    save(a.work, a.subject, Path(a.image).read_bytes(),
         dict(origin=a.origin, prompt=a.prompt, seed=a.seed, licence=a.licence))


if __name__ == "__main__":
    sys.exit(main())
