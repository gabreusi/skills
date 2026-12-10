"""Core of the layered workflow: roles, layers, raster core, adapters, trace, mannequin, export."""
import json
import shutil
import numpy as np
import pytest

from pixkit import Roles, Piece
from pixkit.color import srgb_to_oklab
from pixkit.grid import from_ascii, to_ascii
from pixkit import raster, organic, trace
from pixkit.mannequin import Mannequin
from pixkit.sdf import Scene
from conftest import EXAMPLES


def roles():
    r = Roles()
    r.ramp("skin", [0.35, 0.5, 0.65, 0.8], hue=50, chroma=0.08)
    r.ramp("cloth", [0.25, 0.4, 0.55], hue=250, chroma=0.07)
    r.add("ink", 0.12)
    return r


def test_roles_keep_the_value_plan():
    r = roles()
    for rid in r.ramps["skin"]:
        L = srgb_to_oklab(r.rgb(rid))[0]
        assert abs(L - r.info[rid]["L"]) < 0.01
    assert r.step("skin.0", -1) == r.id("skin.0") and r.step("skin.1", 1) == r.id("skin.2")
    v = r.table("value")
    assert v[r.id("skin.2"), 0] == v[r.id("skin.2"), 1] == v[r.id("skin.2"), 2]


def test_snap_reports_drift():
    r = roles()
    rep = r.snap(["#000000", "#808080", "#ffffff", "#c08060"])
    assert len(rep) == len(r) and all("dL=" in line for line in rep)


def test_ascii_rows_and_mirror():
    r = roles()
    with pytest.raises(ValueError):
        from_ascii("aa.\na.", {"a": "ink"}, r)
    arr = from_ascii("ab.\n.ba", {"a": "ink", "b": "skin.1"}, r, mirror="x", odd=True)
    assert arr.shape == (2, 5) and (arr == arr[:, ::-1]).all()
    text, legend = to_ascii(arr, r)
    assert len(text.splitlines()) == 2 and set(legend.values()) == {"ink", "skin.1"}


def test_raster_mandatory_thin_layer_survives():
    k = 8
    base = np.zeros((16 * k, 16 * k), np.int32); base[:, :] = 1
    thin = np.zeros_like(base); thin[60:62, 10:120] = 2      # 2/8 of a cell thick
    out, own, info = raster.reduce([base, thin], k, 16, 16)
    assert not (out[1] > 0).any()
    out, own, info = raster.reduce([base, thin], k, 16, 16, priority=[1, 4], mandatory=[False, True])
    assert (out[1] > 0).sum() >= 12


def test_piece_compose_override_and_export(tmp_path):
    r = roles()
    p = Piece(16, 16, r, name="t")
    a = p.layer("back", z=0); a.buf[:, :] = r.id("cloth.1")
    b = p.layer("front", z=5, tags={"figure"}); b.buf[4:12, 4:12] = r.id("skin.2")
    b.outline = {"mode": "inner"}
    p.override(0, 0, "ink")
    m = p.export(tmp_path)
    comp, owner = p.compose(0)
    assert comp[0, 0] == r.id("ink") and comp[8, 8] == r.id("skin.2") and comp[4, 4] == r.id("skin.1")
    man = json.load(open(tmp_path / "manifest.json"))
    assert man["layers"][1]["tags"] == ["figure"] and (tmp_path / "t-4x.png").exists()


def test_animation_exports_contact_and_gif(tmp_path):
    r = roles()
    p = Piece(8, 8, r, frames=3, name="a")
    L = p.layer("dot", animated=True)
    for f in range(3):
        L.buf[f][4, f + 2] = r.id("ink")
    m = p.export(tmp_path)
    assert (tmp_path / "a.gif").exists() and (tmp_path / "a-contact-4x.png").exists()


def test_stroke_and_blob_are_not_primitives():
    m = organic.stroke(64, 64, [(10, 60), (30, 30), (50, 5)], w0=6, w1=1.5, seed=1)
    widths = m.sum(1)[m.any(1)]
    assert widths.max() >= 3 * max(widths.min(), 1)
    b = organic.blob(64, 64, 32, 32, 20, wobble=0.25, seed=2)
    yy, xx = np.mgrid[0:64, 0:64] + 0.5
    e = (xx - 32) ** 2 + (yy - 32) ** 2 <= 400
    assert (b ^ e).sum() > 40


def test_mannequin_proportions_and_ground():
    man = Mannequin(height=80, heads=6.5)
    J = man.joints({})
    assert abs(J["head"][1] - (80 - 80 / 6.5 / 2)) < 4
    low = min(J["ankle_n"][1], J["ankle_f"][1])
    assert 0 <= low <= 3
    sc, J = man.scene({"shoulder_n": 90})
    res = sc.render(32, 32, k=2, view="side", anchor=(16, 30))
    assert res.mask().sum() > 50


def test_trace_mask_bands_fit_and_score():
    rgb = np.zeros((60, 60, 3)); rgb[...] = 230
    yy, xx = np.mgrid[0:60, 0:60]
    disk = (xx - 30) ** 2 + (yy - 30) ** 2 <= 20 ** 2
    rgb[disk] = np.stack([xx[disk] * 3, xx[disk] * 3, xx[disk] * 3], -1)
    m = trace.mask_border(rgb)
    assert trace.iou(m, disk) > 0.95
    b, edges = trace.bands(rgb, m, n=3)
    assert set(np.unique(b[m])) == {1, 2, 3}
    f = trace.fit(b, height=10, k=4)
    assert f.shape == (40, 40)


def test_pxl_spec_adapter():
    r = Roles()
    p = Piece(16, 16, r, name="potion")
    from pixkit.adapters import from_pxl
    L = from_pxl(EXAMPLES / "potion.yaml", p, "potion")
    assert (L.buf > 0).sum() > 60 and all(n.startswith("potion.") for n in r.names[1:])


@pytest.mark.skipif(shutil.which("rsvg-convert") is None, reason="rsvg-convert not installed")
def test_svg_adapter_decodes_roles_exactly():
    r = roles()
    p = Piece(16, 16, r)
    from pixkit.adapters import from_svg
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
           '<g id="body" data-tags="figure"><rect x="2" y="2" width="12" height="12" fill="@cloth.1"/></g>'
           '<g id="face" data-mandatory="1"><circle cx="8" cy="8" r="3" fill="@skin.2"/></g></svg>')
    layers = from_svg(svg, p, k=4)
    assert set(np.unique(layers[0].buf)) == {0, r.id("cloth.1")}
    assert set(np.unique(layers[1].buf)) == {0, r.id("skin.2")}
    comp, _ = p.compose(0, p.native())
    assert (comp == r.id("skin.2")).sum() >= 20 and "figure" in layers[0].tags


def test_sdf_iso_box_has_three_faces():
    sc = Scene().box((0, 4, 0), (6, 4, 6), "wood")
    res = sc.render(32, 32, k=2, view="iso", anchor=(16, 24), light=(-1, 1, 0.6), shadows=False)
    lam = np.round(res.lam[res.mask()], 2)
    assert len(np.unique(lam)) >= 3
