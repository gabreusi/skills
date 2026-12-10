"""WARN heuristics fire on constructed bad cases and stay quiet on good renders."""
import numpy as np

from conftest import EXAMPLES, ids, png
from pixelart import render, spec as specmod, validate as val, palette as pal


def run(s, rgba=None):
    a = render.render(s)
    pngs = [render.encode(render.to_image(f, a.colors)) for f in a.frames]
    if rgba is not None:
        pngs = [png(rgba)]
    return val.validate(pngs, s, a)


def test_orphan_pixel_and_intentional_exception(prepare):
    s = prepare(overrides=[[7, 0, 15]])
    assert "ALG-12" in ids(run(s), "WARN")
    s = prepare(overrides=[[7, 0, 15]], intentional_pixels=[[7, 0]])
    assert "ALG-12" not in ids(run(s))


def test_ramp_not_monotonic(prepare):
    s = prepare(materials={"m": {"ramp": [14, 1, 9], "volume": "sphere"}})
    assert "ALG-11" in ids(run(s), "WARN")


def test_ramp_steps_too_close(prepare):
    s = prepare(materials={"m": {"ramp": [3, 7], "volume": "sphere"}})  # db16 #4e4a4e -> #757161? close-ish
    L = pal.to_oklab(s["_palette"])[:, 0]
    if L[7] - L[3] < .04:
        assert "ALG-09" in ids(run(s), "WARN")
    s = prepare(review_thresholds={"ramp_delta": .9})
    assert "ALG-09" in ids(run(s), "WARN")


def test_background_contrast(prepare):
    s = prepare(background="#442434", materials={"m": {"ramp": [1], "volume": "flat"}})
    assert "ALG-09" in ids(run(s), "WARN")


def test_palette_budget(prepare):
    s = prepare(color_budget=2)
    assert "ALG-10" in ids(run(s), "WARN")


def test_jaggies_detected():
    mask = np.zeros((16, 16), bool)
    steps = [1, 3, 1, 3, 1, 3]  # irregular staircase
    x = 0
    for y, r in enumerate(steps):
        mask[y, : x + r] = True
        x += r
    mask[len(steps):, :] = True
    rep = val.Report()
    val._jaggies(rep, mask, 0)
    assert any(d.id == "ALG-06" for d in rep.items)
    good = np.tri(16, 16, 0, bool)  # clean 1:1 diagonal
    rep = val.Report()
    val._jaggies(rep, good, 0)
    assert not rep.items


def test_banding_detected():
    m = np.full((8, 10), 0)
    for y in range(8):
        m[y, :] = 2
        m[y, : y + 2] = 0
        m[y, y + 2] = 1  # 1px band of mid tone parallel to the 0|2 boundary
    L = np.array([0.2, 0.5, 0.8])
    rep = val.Report()
    val._banding(rep, m, L, 0)
    assert any(d.id == "ALG-07" for d in rep.items)


def test_pillow_shading_detected_and_sphere_clean(prepare):
    """Concentric shading driven by distance to the edge triggers ALG-08; real light does not."""
    regions = "\n".join(["." * 16] + ["." + "A" * 14 + "."] * 14 + ["." * 16])
    s = prepare(canvas=[16, 16], regions=regions, materials={"m": {"ramp": [1, 4, 9, 14, 15], "volume": "flat"}},
                light={"direction": [-1, 0, 0.4]})
    a = render.render(s)
    mask = a.frames[0].mask
    d = val._distance(mask)
    idx = np.where(mask, np.asarray([1, 4, 9, 14, 15])[np.clip(d - 1, 0, 4)], 0)
    colors = np.asarray(s["_palette"])
    rgba = np.zeros((16, 16, 4), np.uint8)
    rgba[..., :3] = colors[idx]
    rgba[..., 3] = mask * 255
    assert "ALG-08" in ids(val.validate([png(rgba)], s, a), "WARN")
    s2 = prepare(canvas=[16, 16], regions=regions, materials={"m": {"ramp": [1, 4, 9, 14, 15], "volume": "cylinder-y"}},
                 light={"direction": [-1, 0, 0.4]})
    assert "ALG-08" not in ids(run(s2))


def test_justification_marks_warn_but_not_error(prepare):
    s = prepare(overrides=[[7, 0, 15]], warnings={"ALG-12": "Deliberate star glint at the top-right corner."})
    diags = run(s)
    assert all(d.justification for d in diags if d.id == "ALG-12")
    assert val.summary(diags)["status"] == "ok"
