"""Golden renders: every YAML example and a set of pixkit pieces render byte-identical to the
hashes recorded before the lit-layer work. Regenerate only on purpose:

    PIXKIT_GOLDEN=write .venv/bin/python -m pytest tests/test_golden.py
"""
import hashlib
import json
import os

import numpy as np
import pytest

from conftest import EXAMPLES, ROOT
from pixelart import render, spec as specmod
from pixkit import Piece, Roles, organic, shade, sdf

GOLDEN = ROOT / "tests" / "golden.json"


def _h(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def yaml_hashes():
    out = {}
    for p in sorted(EXAMPLES.glob("*.yaml")):
        if p.name == "scene-light.yaml":       # an include, not a spec
            continue
        s = specmod.load(p)
        a = render.render(s)
        out[f"yaml/{p.stem}"] = _h(np.concatenate(
            [np.frombuffer(render.encode(render.to_image(f, a.colors, s["export"]["mode"])), np.uint8)
             for f in a.frames]))
    return out


def _roles():
    r = Roles()
    r.ramp("bark", L=[0.25, 0.4, 0.55], hue=50, chroma=0.05)
    r.ramp("leaf", L=[0.3, 0.45, 0.6, 0.75], hue=140, chroma=0.1)
    r.ramp("rock", L=[0.3, 0.45, 0.6, 0.72], hue=250, chroma=0.02)
    r.ramp("sky", L=[0.8, 0.9], hue=230, chroma=0.05)
    return r


def pixkit_hashes():
    out = {}
    H = W = 48
    out["organic/stroke"] = _h(organic.stroke(H, W, [(10, 44), (16, 30), (24, 6)], w0=6, w1=1.5, seed=3))
    out["organic/stroke-long"] = _h(organic.stroke(96, 96, [(5, 90), (40, 50), (90, 8)], w0=9, w1=2,
                                                   jitter=0.9, seed=11))
    tips = []
    out["organic/branch"] = _h(organic.branch(64, 64, (32, 62), 0, 26, 6, seed=5, depth=3, tips=tips))
    out["organic/branch-tips"] = _h(np.asarray(tips))
    out["organic/blob"] = _h(organic.blob(H, W, 24, 24, 14, seed=1))
    m, parts = organic.lobes(H, W, 24, 24, 16, seed=2)
    out["organic/lobes"] = _h(m) + _h(np.asarray(parts))
    out["organic/perturb"] = _h(organic.perturb(organic.blob(H, W, 24, 24, 14, seed=4), seed=2))
    roles = _roles()
    blob = organic.blob(H, W, 24, 26, 15, seed=7)
    out["shade/shade_mask"] = _h(shade.shade_mask(blob, roles.ramps["rock"]))
    out["shade/shade_mask-light"] = _h(shade.shade_mask(blob, roles.ramps["leaf"], light=(1, -0.5, 1)))
    sc = sdf.Scene()
    sc.box((0, 6, 0), (8, 6, 5), "rock", round=1)
    sc.sphere((0, 16, 0), 5, "leaf")
    res = sc.render(W=40, H=40, k=4, view="three-quarter", anchor=(20, 34))
    hires = res.to_roles({"rock": roles.ramps["rock"], "leaf": roles.ramps["leaf"]})
    out["sdf/to_roles"] = _h(hires)

    p = Piece(W, H, roles, name="g")
    sky = p.layer("sky", z=0)
    sky.buf[:24] = roles.id("sky.1")
    sky.buf[24:] = roles.id("sky.0")
    rock = p.layer("rock", z=2)
    rock.buf[:] = shade.shade_mask(blob, roles.ramps["rock"])
    tree = p.layer("tree", z=3, scale=4)
    tree.fill(organic.branch(H * 4, W * 4, (100, 190), 0, 90, 18, seed=5, depth=2), "bark.1")
    p.override(3, 3, "leaf.3")
    comp, owner = p.compose(0)
    out["piece/compose"] = _h(comp) + _h(owner)
    return out


def current():
    return {**yaml_hashes(), **pixkit_hashes()}


def test_renders_match_golden():
    now = current()
    if os.environ.get("PIXKIT_GOLDEN") == "write":
        GOLDEN.write_text(json.dumps(now, indent=1, sort_keys=True) + "\n")
        pytest.skip("golden hashes written")
    want = json.loads(GOLDEN.read_text())
    diff = sorted(k for k in want if now.get(k) != want[k])
    assert not diff, f"renders changed: {diff}"
