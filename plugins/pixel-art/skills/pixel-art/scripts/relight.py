#!/usr/bin/env python3
"""relight.py: normals from finished pixel art, and relighting under a new light.

    python scripts/relight.py estimate out/rock-1x.png --ramps out/manifest.json --out /tmp/rock
    python scripts/relight.py estimate pixellab-tree.png --ramps auto --out /tmp/tree
    python scripts/relight.py apply out/rock-1x.png --ramps out/manifest.json --light dusk --out /tmp/rock-dusk.png
    python scripts/relight.py apply cave.png --ramps auto --light torch --at 40,52 --radius 30 --out /tmp/torch.png
    python scripts/relight.py apply img.png --ramps auto --light '{"key": [[1, -0.3, 0.6], "warm", 0.6]}' --variant warm:25 --out o.png

estimate writes <out>_n.png (normal map at 1x; --convention gl (OpenGL, green up: what Godot and
Unity state for materials) or dx) and prints its warnings: it infers height from each pixel's
ramp step inside each material region, which works on rounded forms and badly on small details,
and it refuses images under 24 px. apply re-quantises every ramp pixel through the lit-layer path
(pixkit/lighting.py): light picks a step and, for a coloured light, a variant ramp
(--variant name:hue_delta or name:target_hue/degrees, new colours on purpose); pixels outside any ramp keep their colour.
Presets: day, dusk, night, torch (needs --at), magic (needs --at). Also serves PixelLab output:
relight a generated sprite to match a scene (library light/relight-by-recolor).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from pixkit import relight as rl  # noqa: E402
from pixkit.lighting import Light, Point, normal_map  # noqa: E402


def load_ramps(spec, rgba):
    if spec == "auto":
        return rl.ramps_auto(rgba)
    with open(spec) as fh:
        return rl.ramps_from_manifest(json.load(fh), rgba)


def make_light(spec, at=None, radius=28.0):
    variants = {}
    if spec in rl.PRESETS:
        kw = dict(rl.PRESETS[spec])
        variants = dict(rl.PRESET_VARIANTS.get(spec, {}))
        if spec in ("torch", "magic"):
            if at is None:
                raise SystemExit(f"--light {spec} needs --at x,y (the light source)")
            kw["points"] = [Point(x=at[0], y=at[1], z=8, radius=radius, intensity=0.75, steps=3,
                                  shift="warm" if spec == "torch" else "cool")]
        return Light(**kw), variants
    kw = json.loads(open(spec).read() if os.path.exists(spec) else spec)
    if "points" in kw:
        kw["points"] = [Point(**p) for p in kw["points"]]
    if "key" in kw and isinstance(kw["key"], list):
        kw["key"] = tuple(kw["key"])
    return Light(**kw), variants


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("estimate", "apply"):
        p = sub.add_parser(c)
        p.add_argument("img")
        p.add_argument("--ramps", default="auto", help="manifest.json of a pixkit export, or auto")
        p.add_argument("--out", required=True)
        p.add_argument("--relief", type=float, default=1.0, help="how much light steps raise the height")
        if c == "estimate":
            p.add_argument("--convention", choices=("gl", "dx"), default="gl")
        else:
            p.add_argument("--light", required=True, help="preset (day dusk night torch magic) or JSON")
            p.add_argument("--at", help="x,y of the torch or magic light")
            p.add_argument("--radius", type=float, default=28.0)
            p.add_argument("--variant", action="append", default=[],
                           help="name:hue_delta (warm:25), or name:target_hue/degrees (warm:60/25)")
            p.add_argument("--shading", choices=("smooth", "region", "raw"), default="smooth")
    a = ap.parse_args(argv)
    rgba = np.asarray(Image.open(a.img).convert("RGBA"))
    ramps = load_ramps(a.ramps, rgba)
    if not ramps:
        raise SystemExit("no ramp found in the image; give --ramps manifest.json")
    try:
        est = rl.estimate(rgba, ramps, relief=a.relief)
    except ValueError as e:
        raise SystemExit(str(e))
    for w in est["warnings"]:
        print("note:", w)
    if a.cmd == "estimate":
        out = a.out[:-4] if a.out.endswith(".png") else a.out
        Image.fromarray(normal_map(est["normal"], rgba[..., 3] >= 128, a.convention), "RGBA").save(out + "_n.png")
        print(f"{out}_n.png ({a.convention}): {len(set(r for r, _, _ in ramps.values()))} ramps, "
              f"{int(est['region'].max())} regions")
        return
    at = tuple(float(v) for v in a.at.split(",")) if a.at else None
    light, variants = make_light(a.light, at, a.radius)
    for v in a.variant:
        name, dh = v.split(":")
        variants[name] = tuple(float(x) for x in dh.split("/")) if "/" in dh else float(dh)
    img, roles = rl.apply(rgba, ramps, light, est, variants=variants, shading=a.shading)
    Image.fromarray(img, "RGBA").save(a.out)
    print(f"{a.out}: {len(np.unique(img.reshape(-1, 4), axis=0))} colours")


if __name__ == "__main__":
    main()
