"""One deliberately broken image or spec per ERROR rule (VAL-01..VAL-15)."""
import json
from copy import deepcopy

import numpy as np
import pytest

from conftest import EXAMPLES, ids, png
from pixelart import render, spec as specmod, validate as val, pipeline
from pixelart.errors import SpecError


def asset_png(s):
    a = render.render(s)
    return a, [render.encode(render.to_image(f, a.colors, s["export"]["mode"])) for f in a.frames]


def rgba_of(s):
    a, pngs = asset_png(s)
    return a, val.decode(pngs[0])[0].copy()


def nes_spec(**over):
    s = specmod.load(EXAMPLES / "nes-slime.yaml")
    for k, v in over.items():
        s[k] = v
    return s


def test_val01_color_outside_palette(prepare):
    s = prepare()
    a, rgba = rgba_of(s)
    rgba[3, 3, :3] = (1, 2, 3)
    assert "VAL-01" in ids(val.validate([png(rgba)], s, a), "ERROR")


def test_val02_partial_alpha(prepare):
    s = prepare()
    a, rgba = rgba_of(s)
    rgba[3, 3, 3] = 128
    assert "VAL-02" in ids(val.validate([png(rgba)], s, a), "ERROR")


def test_val03_too_many_colors_in_obj():
    s = nes_spec()
    a, rgba = rgba_of(s)
    rgba[10, 3, :3] = (0xf7, 0x6a, 0x63)  # two extra NES colors inside OBJ 2 -> 4+ opaque colors
    rgba[11, 3, :3] = (0xa3, 0x18, 0x00)
    assert "VAL-03" in ids(val.validate([png(rgba)], s, a), "ERROR")


def test_val04_tile_colors():
    s = specmod.prepare({"style": "nes", "mode": "strict", "kind": "tile", "canvas": [8, 8], "palette": "nes",
                         "outline": "none", "regions": "\n".join(["ABCDEABC"] * 8),
                         "legend": {"A": "a", "B": "b", "C": "c", "D": "d", "E": "e"},
                         "materials": {k: {"ramp": [i]} for k, i in zip("abcde", (13, 22, 38, 41, 33))}}, EXAMPLES)
    a, pngs = asset_png(s)
    assert "VAL-04" in ids(val.validate(pngs, s, a), "ERROR")


def test_val05_zx_attribute_clash():
    s = specmod.load(EXAMPLES / "zx-key.yaml")
    a, rgba = rgba_of(s)
    rgba[2, 2, :3] = (0xff, 0x00, 0x00)  # bright red joins bright yellow in cell (0,0): 2 colors ok
    rgba[3, 1, :3] = (0x00, 0xff, 0x00)  # bright green: 3rd color in the cell
    assert "VAL-05" in ids(val.validate([png(rgba)], s, a), "ERROR")
    _, rgba2 = rgba_of(s)
    rgba2[2, 2, :3] = (0xcd, 0x00, 0x00)  # normal red next to bright yellow: BRIGHT mix
    diags = val.validate([png(rgba2)], s, a)
    assert any(d.id == "VAL-05" and "BRIGHT" in d.message for d in diags)


def test_val06_atari_two_colors_on_a_line():
    s = specmod.load(EXAMPLES / "atari2600-rocket.yaml")
    a, rgba = rgba_of(s)
    rgba[3, 1, :3] = (0xfc, 0xfc, 0x54)  # flame yellow on a hull line
    assert "VAL-06" in ids(val.validate([png(rgba)], s, a), "ERROR")


def test_val07_unit_size_and_stray_pixels():
    s = nes_spec()
    s["hardware"] = deepcopy(s["hardware"])
    s["hardware"]["sprites"] = s["hardware"]["sprites"][:3] + [{"x": 8, "y": 8, "w": 8, "h": 4, "palette": 0}]
    a, pngs = asset_png(s)
    diags = val.validate(pngs, s, a)
    assert sum(d.id == "VAL-07" for d in diags) >= 2  # bad size + uncovered pixels


def test_val08_too_many_obj_on_a_scanline():
    s = nes_spec()
    s["hardware"] = deepcopy(s["hardware"])
    s["hardware"]["sprites"] = [{"x": i % 2 * 8, "y": 0, "w": 8, "h": 8, "palette": 0} for i in range(9)] + \
        s["hardware"]["sprites"][2:]
    a, pngs = asset_png(s)
    assert "VAL-08" in ids(val.validate(pngs, s, a), "ERROR")


def test_val08_strict_needs_unit_table():
    s = nes_spec()
    s["hardware"] = {"palettes": [[15, 25, 41]]}
    a, pngs = asset_png(s)
    assert "VAL-08" in ids(val.validate(pngs, s, a), "ERROR")


def test_val09_frame_size_and_plte():
    s = specmod.load(EXAMPLES / "walk-cycle.yaml")
    a, pngs = asset_png(s)
    small = png(np.zeros((16, 16, 4)))
    assert "VAL-09" in ids(val.validate([pngs[0], small], s, a), "ERROR")
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(pngs[1]))
    p = im.getpalette()
    p[0:3] = [9, 9, 9]
    im.putpalette(p)
    buf = io.BytesIO()
    im.save(buf, format="PNG", transparency=im.info.get("transparency"))
    assert "VAL-09" in ids(val.validate([pngs[0], buf.getvalue()], s, a), "ERROR")
    raw = specmod.read_yaml(EXAMPLES / "walk-cycle.yaml")
    raw["frames"][1]["canvas"] = [16, 16]
    with pytest.raises(SpecError) as e:
        specmod.frames(specmod.prepare(raw, EXAMPLES))
    assert e.value.diagnostic.id == "VAL-09"


def test_val10_pivot_moved_without_permission():
    raw = specmod.read_yaml(EXAMPLES / "walk-cycle.yaml")
    raw["frames"][2]["pivot"] = [15, 30]
    with pytest.raises(SpecError) as e:
        specmod.frames(specmod.prepare(raw, EXAMPLES))
    assert e.value.diagnostic.id == "VAL-10"
    raw["allow_pivot_motion"] = True
    assert len(specmod.frames(specmod.prepare(raw, EXAMPLES))) == 6


def test_val11_repeat_tile_not_periodic():
    raw = specmod.read_yaml(EXAMPLES / "sms-bricks.yaml")
    raw["materials"]["brick"]["volume"] = "sphere"  # bounds follow the whole tiled region: not periodic
    s = specmod.prepare(raw, EXAMPLES)
    a, pngs = asset_png(s)
    assert "VAL-11" in ids(val.validate(pngs, s, a), "ERROR")


def test_val11_repeat_alpha_hole():
    s = specmod.load(EXAMPLES / "sms-bricks.yaml")
    a, rgba = rgba_of(s)
    rgba[5, 0, 3] = 0
    assert "VAL-11" in ids(val.validate([png(rgba)], s, a), "ERROR")


def test_val11_corrupted_autotile_seam():
    s = specmod.load(EXAMPLES / "tileset-grass.yaml")
    a = render.render(s)
    assert not a.extra["seam_check"](a.extra["validate"])
    rgba = val.decode(a.extra["validate"][0])[0].copy()
    r = a.extra["mapping"]["255"]
    rgba[r["y"] + 5, r["x"] + 15, :3] = rgba[r["y"] + 5, r["x"] + 14, :3] ^ 0  # copy, then break
    rgba[r["y"] + 5, r["x"] + 15, :3] = (0x14, 0x0c, 0x1c) if tuple(rgba[r["y"] + 5, r["x"] + 15, :3]) != (0x14, 0x0c, 0x1c) else (255, 255, 255)
    assert "VAL-11" in ids(val.validate([png(rgba)], s, a), "ERROR")


def test_val11_parallax_layer_not_periodic():
    raw = specmod.read_yaml(EXAMPLES / "parallax-hills.yaml")
    raw["scene"]["layers"][1]["waves"] = [[2, 1.0], [5, 0.35]]
    s = specmod.prepare(raw, EXAMPLES)
    a = render.render(s)
    from pixelart import scene
    orig = scene.ridge_profile
    try:
        scene.ridge_profile = lambda layer, xs, period: orig(layer, xs, period * 1.01)
        assert "VAL-11" in ids(val.validate(a.extra["validate"], s, a), "ERROR")
    finally:
        scene.ridge_profile = orig


def test_val12_upscaled_and_wrong_size(prepare):
    s = prepare()
    a, rgba = rgba_of(s)
    big = np.repeat(np.repeat(rgba, 2, 0), 2, 1)
    assert "VAL-12" in ids(val.validate([png(big)], s, a), "ERROR")
    odd = np.repeat(rgba, 3, 1)[:, :12]  # 1.5x horizontally: mixels
    assert "VAL-12" in ids(val.validate([png(odd)], s, a), "ERROR")
    assert "VAL-12" in ids(val.validate([png(big)], None, None, {}, None), "ERROR")
    with pytest.raises(SpecError) as e:
        prepare(export={"scale": 2})
    assert e.value.diagnostic.id == "VAL-12"


@pytest.mark.parametrize("over,needle", [
    ({"colour": 1}, "unknown fields"), ({"canvas": [9, 8]}, "Region grid"), ({"dither": "fs"}, "dither"),
    ({"overrides": [[0, 0, 99]]}, "out of range"), ({"light": {"direction": [0, 0, float("nan")]}}, "finite"),
    ({"materials": {"m": {"ramp": [1], "volume": "cube"}}}, "unknown volume")])
def test_val13_spec_domain(prepare, over, needle):
    with pytest.raises(SpecError) as e:
        prepare(**over)
    assert needle in str(e.value)


def test_val14_hardware_colors_and_banks():
    s = nes_spec()
    s["_palette"] = [tuple(c) for c in s["_palette"]]
    s["_palette"][41] = (0x79, 0xc4, 0x00)  # off-table green
    a, pngs = asset_png(s)
    assert "VAL-14" in ids(val.validate(pngs, s, a), "ERROR")
    s = nes_spec()
    s["hardware"] = deepcopy(s["hardware"])
    s["hardware"]["palettes"] = [[15, 25]]
    a, pngs = asset_png(s)
    assert "VAL-14" in ids(val.validate(pngs, s, a), "ERROR")


def test_val15_scene_sprite_with_other_light(tmp_path):
    (tmp_path / "other-light.yaml").write_text("direction: [1, -1, 1]\nintensity: 0.8\nambient: 0.2\n")
    for name in ("walk-cycle.yaml", "scene-light.yaml"):
        (tmp_path / name).write_text((EXAMPLES / name).read_text())
    raw = specmod.read_yaml(tmp_path / "walk-cycle.yaml")
    raw["light"] = {"file": "other-light.yaml"}
    import yaml
    (tmp_path / "walk-cycle.yaml").write_text(yaml.safe_dump(raw))
    (tmp_path / "scene.yaml").write_text((EXAMPLES / "parallax-hills.yaml").read_text())
    r = pipeline.run(tmp_path / "scene.yaml", None, write=False)
    assert "VAL-15" in {d["id"] for d in r["diagnostics"] if d["severity"] == "ERROR"}
    with pytest.raises(SpecError) as e:
        specmod.prepare({**specmod.read_yaml(EXAMPLES / "potion.yaml"), "light": {"file": "missing.yaml"}}, EXAMPLES)
    assert e.value.diagnostic.id == "VAL-15"


def test_rejected_render_writes_no_deliverable(tmp_path):
    raw = specmod.read_yaml(EXAMPLES / "sms-bricks.yaml")
    raw["materials"]["brick"]["volume"] = "sphere"
    import yaml
    for name in ("scene-light.yaml",):
        (tmp_path / name).write_text((EXAMPLES / name).read_text())
    (tmp_path / "bad.yaml").write_text(yaml.safe_dump(raw))
    r = pipeline.run(tmp_path / "bad.yaml", tmp_path / "out")
    assert r["status"] == "rejected"
    assert not list((tmp_path / "out").glob("sms-bricks.png"))
    assert json.loads((tmp_path / "out" / "sms-bricks-report.json").read_text())["status"] == "rejected"
