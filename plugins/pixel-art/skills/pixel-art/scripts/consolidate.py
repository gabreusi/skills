#!/usr/bin/env python3
"""consolidate.py: merge colours the eye cannot tell apart; lock and apply a palette for an asset set.

    python scripts/consolidate.py merge IMG --out OUT [--jnd 0.025] [--max-colors N]
    python scripts/consolidate.py lock IMG [IMG ...] --out .pixel-art/palettes/<set>.json [--name NAME]
    python scripts/consolidate.py map IMG --palette .pixel-art/palettes/<set>.json --out OUT

`merge` merges colours closer than the near-duplicate JND (OKLab 0.025, as check.py's `near-dup`):
the more frequent colour absorbs the other, so no colour is invented and the count never grows. It
prints the count before and after and the largest merge. `--max-colors` is an opt-in hard cap that
keeps merging the closest pairs past the JND: it can destroy small features (a 12-colour cap lost a
PixelLab knight's face and beard), so look at the result before keeping it.
`lock` pools the colours of a set of assets, merges them the same way and writes a palette JSON
(the format of palettes/*.json) that `map`, `patch.py dump --palette` and later assets share.
`map` moves every colour to its nearest palette colour (lightness weighted twice, to keep values)
and lists the colours that moved most: a large move means the palette lacks that colour.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from pixkit import consolidate as C  # noqa: E402
from pixkit.detect import NEAR_DUP_JND  # noqa: E402


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def save(arr, p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(p)


def say_merges(rep):
    print(f"colours: {rep['before']} -> {rep['after']} ({len(rep['merges'])} merges"
          + (f", {rep['pixels_changed']} px changed)" if "pixels_changed" in rep else ")"))
    big = rep["largest"]
    if big:
        print(f"largest merge: {big['drop']} ({big['drop_px']} px) into {big['keep']} ({big['keep_px']} px), "
              f"OKLab distance {big['d']:.3f}" + ("  (past the JND: check it)" if big["d"] >= NEAR_DUP_JND else ""))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("merge")
    m.add_argument("image")
    m.add_argument("--out", required=True)
    m.add_argument("--jnd", type=float, default=NEAR_DUP_JND)
    m.add_argument("--max-colors", type=int)
    lk = sub.add_parser("lock")
    lk.add_argument("images", nargs="+")
    lk.add_argument("--out", required=True)
    lk.add_argument("--name")
    lk.add_argument("--jnd", type=float, default=NEAR_DUP_JND)
    lk.add_argument("--max-colors", type=int)
    mp = sub.add_parser("map")
    mp.add_argument("image")
    mp.add_argument("--palette", required=True)
    mp.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "merge":
        out, rep = C.merge(load(a.image), a.jnd, a.max_colors)
        save(out, a.out)
        say_merges(rep)
        print(f"wrote {a.out}")
        return 0
    if a.cmd == "lock":
        pal, rep = C.lock([load(p) for p in a.images], a.jnd, a.max_colors)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps({
            "name": a.name or Path(a.out).stem, "colors": pal, "jnd": a.jnd, "max_colors": a.max_colors,
            "locked_from": [Path(p).name for p in a.images], "date": datetime.date.today().isoformat()}, indent=1) + "\n")
        say_merges(rep)
        print(f"wrote {a.out} ({len(pal)} colours)")
        return 0
    d = json.loads(Path(a.palette).read_text())
    out, rep = C.map_to_palette(load(a.image), d["colors"] if isinstance(d, dict) else d)
    save(out, a.out)
    print(f"colours: {rep['colors']} -> {rep['after']}; {rep['pixels_changed']} px changed")
    for r in rep["moved"][:8]:
        flag = "  <- far: the palette may lack this colour" if r["d"] > 2 * NEAR_DUP_JND else ""
        print(f"  {r['from']} -> {r['to']}  d={r['d']:.3f}  {r['px']} px{flag}")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
