#!/usr/bin/env python3
"""check.py: anti-pattern detectors on any pixel-art PNG.

    python scripts/check.py out/piece-1x.png --manifest out/manifest.json
    python scripts/check.py any.png [--kind scene|sprite|tile] [--figure mask.png] [--ground "#203040"]
    python scripts/check.py any.png --only stray,double

Each flag prints: DETECTOR LEVEL x,y,w,h message. Exit 0 = no flag, 1 = flags (fix them or
explain each in art-direction.md). Silence is necessary, not sufficient: the 1x look and the
blind critic decide quality. Detectors: repeat void stray unlit pool separation jaggy double
near-dup pillow (references/checks.md).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixkit.detect import load_context, run, DETECTORS  # noqa: E402
from pixkit.color import hex2rgb  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("png")
    ap.add_argument("--manifest")
    ap.add_argument("--kind", choices=["scene", "sprite", "tile", "icon", "item", "character", "prop", "effect"])
    ap.add_argument("--figure", help="1-bit mask PNG of the figure (white = figure)")
    ap.add_argument("--ground", help="ground colour for a sprite on transparency, e.g. #304050")
    ap.add_argument("--only", help="comma list of detectors")
    a = ap.parse_args(argv)
    kind = a.kind
    if kind and kind not in ("scene", "tile"):
        kind = "sprite"
    ground = hex2rgb(a.ground) if a.ground else None
    ctx = load_context(a.png, a.manifest, kind, a.figure, ground)
    only = set(a.only.split(",")) if a.only else None
    if only and only - set(DETECTORS):
        ap.error(f"unknown detectors: {sorted(only - set(DETECTORS))}; known: {', '.join(DETECTORS)}")
    flags = run(ctx, only)
    print(f"check {a.png}: {ctx.W}x{ctx.H}, {len(ctx.colors)} colours, scene={ctx.is_scene}, "
          f"figure={'yes' if ctx.figure is not None else 'no'}, manifest={'yes' if a.manifest else 'no'}")
    for f in flags:
        print(f.line())
    counts = {}
    for f in flags:
        counts[f.detector] = counts.get(f.detector, 0) + 1
    ran = [d for d in DETECTORS if not only or d in only]
    print("summary: " + ", ".join(f"{d}={counts.get(d, 0)}" for d in ran))
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
