import hashlib
import subprocess
import sys

import numpy as np

from conftest import EXAMPLES, ROOT
from pixelart import render, spec as specmod, palette as pal


def render_bytes(path):
    s = specmod.load(path)
    a = render.render(s)
    return [render.encode(render.to_image(f, a.colors, s["export"]["mode"])) for f in a.frames]


def test_same_spec_same_bytes():
    a = render_bytes(EXAMPLES / "potion.yaml")
    b = render_bytes(EXAMPLES / "potion.yaml")
    assert a == b


def test_determinism_across_processes():
    code = ("import sys,hashlib; sys.path.insert(0,'scripts'); from pixelart import render, spec;"
            "s=spec.load('examples/walk-cycle.yaml'); a=render.render(s);"
            "print(''.join(hashlib.sha256(render.encode(render.to_image(f,a.colors))).hexdigest() for f in a.frames))")
    outs = {subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                           env={"PYTHONHASHSEED": str(seed)}).stdout for seed in (1, 2)}
    assert len(outs) == 1 and len(next(iter(outs)).strip()) == 64 * 6


def test_particles_seeded():
    s = specmod.load(EXAMPLES / "pico8-explosion.yaml")
    h1 = [hashlib.sha256(f.indices.tobytes()).hexdigest() for f in render.render(s).frames]
    s2 = specmod.load(EXAMPLES / "pico8-explosion.yaml")
    s2["seed"] = 7
    h2 = [hashlib.sha256(f.indices.tobytes()).hexdigest() for f in render.render(s2).frames]
    assert h1 == [hashlib.sha256(f.indices.tobytes()).hexdigest() for f in render.render(s).frames]
    assert h1 != h2


def test_light_comes_from_upper_left_not_from_the_edge(prepare):
    """A sphere lit from the upper left is brighter there than at the lower right (ALG-03)."""
    s = prepare(canvas=[16, 16], regions="\n".join(["." * 16] + ["." + "A" * 14 + "."] * 14 + ["." * 16]),
                materials={"m": {"ramp": [1, 4, 9, 14], "volume": "sphere"}})
    idx, mask = render.buffers(s)[:2]
    L = pal.to_oklab(s["_palette"])[:, 0]
    assert L[idx[4, 4]] > L[idx[11, 11]]


def test_p_mode_keeps_black_opaque(prepare):
    """Transparency index never swallows an opaque black pixel (DESIGN review point 1)."""
    s = prepare(palette=["#000000", "#ffffff"], materials={"m": {"ramp": [0], "volume": "flat"}})
    a = render.render(s)
    data = render.encode(render.to_image(a.frames[0], a.colors, "P"))
    from pixelart.validate import decode
    rgba = decode(data)[0]
    assert rgba[3, 3, 3] == 255 and tuple(rgba[3, 3, :3]) == (0, 0, 0)
    assert rgba[0, 0, 3] == 0


def test_dither_only_adjacent_steps():
    from pixelart import dither
    levels = np.linspace(0, 1, 64).reshape(8, 8)
    st = dither.steps(levels, 4, "bayer4")
    q = levels * 3
    assert np.all((st == np.floor(q)) | (st == np.ceil(q)))
