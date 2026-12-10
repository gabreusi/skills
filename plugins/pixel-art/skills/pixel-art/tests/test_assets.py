"""Animation, tiles, scene and gallery end-to-end."""
import json
import subprocess
import sys

import pytest

from conftest import EXAMPLES, ROOT
from pixelart import anim, render, spec as specmod, tiles, pipeline


def test_sheet_json_is_aseprite_shaped():
    s = specmod.load(EXAMPLES / "walk-cycle.yaml")
    a = render.render(s)
    image, meta = anim.sheet(a)
    assert image.size == (32 * 6, 32)
    assert [f["duration"] for f in meta["frames"]] == [100] * 6
    assert meta["meta"]["frameTags"][0]["to"] == 5
    pivots = {(k["pivot"]["x"], k["pivot"]["y"]) for k in meta["meta"]["slices"][0]["keys"]}
    assert pivots == {(16, 30)}


def test_gif_and_apng_timing():
    s = specmod.load(EXAMPLES / "pico8-explosion.yaml")
    a = render.render(s)
    gif, problem = anim.gif_bytes(a)
    assert anim.read_gif_durations(gif) == s["particles"]["durations"]
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(anim.apng_bytes(a)))
    assert im.n_frames == 12


def test_gif_refuses_non_centisecond_timing():
    s = specmod.load(EXAMPLES / "walk-cycle.yaml")
    a = render.render(s)
    a.frames[0].duration = 33
    a.frames[2].duration = 125
    gif, problem = anim.gif_bytes(a)
    assert gif is None and "10 ms" in problem[0]
    assert problem[1] == 0  # first offending frame is reported, not always frame 0
    a.frames[0].duration = 100
    assert anim.gif_bytes(a)[1][1] == 2


def test_frame_overrides_merge_with_top_level():
    from conftest import sprite_raw
    raw = sprite_raw(overrides=[[3, 3, 15]],
                     frames=[{}, {"overrides": [[4, 4, 2]]}, {"overrides": [[3, 3, 1]]}])
    fr = specmod.frames(specmod.prepare(raw, EXAMPLES))
    assert fr[0]["overrides"] == [[3, 3, 15]]
    assert fr[1]["overrides"] == [[3, 3, 15], [4, 4, 2]]  # top-level kept in every frame
    a = render.render(specmod.prepare(raw, EXAMPLES))
    assert a.frames[1].indices[3, 3] == 15 and a.frames[1].indices[4, 4] == 2
    assert a.frames[2].indices[3, 3] == 1  # frame override wins on the same pixel


def test_material_outline_opt_out():
    from conftest import sprite_raw
    raw = sprite_raw(outline="dark", regions="\n".join(
        ["........", "..BBBB..", ".AAAAAA.", ".AAAAAA.", ".AAAAAA.", ".AAAAAA.", "..AAAA..", "........"]),
        legend={"A": "m", "B": "thin"},
        materials={"m": {"ramp": [1, 4, 9, 14], "volume": "sphere"},
                   "thin": {"ramp": [5, 11, 14], "volume": "flat", "outline": False}})
    s = specmod.prepare(raw, EXAMPLES)
    idx = render.render(s).frames[0].indices
    assert idx[1, 3] != s["outline"]["index"]   # thin brim keeps its own colour
    assert idx[2, 1] == s["outline"]["index"]   # body edge still outlined
    with pytest.raises(Exception):
        specmod.prepare(sprite_raw(materials={"m": {"ramp": [1], "outline": "none"}}), EXAMPLES)


def test_new_uses_style_palette_and_copies_light(tmp_path):
    for style in ("gameboy", "snes"):
        target = tmp_path / style / "thing.yaml"
        subprocess.run([sys.executable, str(ROOT / "scripts" / "pxl.py"), "new", str(target), "--style", style],
                       check=True, capture_output=True)
        s = specmod.load(target)
        assert s["style"] == style and s["name"] == "thing"
        assert s["palette"] == json.loads((ROOT / "styles" / f"{style}.json").read_text())["palette"]
        assert (target.parent / "scene-light.yaml").exists()


def test_autotile_mask_counts():
    assert len(tiles.blob_masks()) == 47
    assert len(tiles.corner_masks()) == 16
    assert tiles.prune(tiles.NE) == 0 and tiles.prune(tiles.N | tiles.E | tiles.NE) == 7


def test_corner16_tileset_is_seamless():
    raw = specmod.read_yaml(EXAMPLES / "tileset-grass.yaml")
    raw["tiles"]["scheme"] = "corner16"
    raw["tiles"]["variants"] = 0
    s = specmod.prepare(raw, EXAMPLES)
    a = render.render(s)
    assert a.extra["seam_check"](a.extra["validate"]) == []


def test_every_example_renders_clean():
    examples = [p for p in sorted(EXAMPLES.glob("*.yaml")) if "style" in specmod.read_yaml(p)]
    assert len(examples) >= 12
    styles = set()
    for p in examples:
        r = pipeline.run(p, None, write=False)
        assert r["status"] == "ok", (p.name, r["diagnostics"])
        styles.add(r["style"])
    assert len(styles) >= 6


def test_cli_validate_external_png(tmp_path):
    from PIL import Image
    img = tmp_path / "x.png"
    Image.new("RGBA", (8, 8), (255, 0, 0, 255)).save(img)
    r = subprocess.run([sys.executable, "scripts/pxl.py", "validate", "--png", str(img), "--palette", "db16"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 1 and "VAL-01" in r.stdout
    r = subprocess.run([sys.executable, "scripts/pxl.py", "palette", "show", "pico8"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0 and "#ff004d" in r.stdout


def test_profiles_reference_existing_palettes_and_rules():
    index = (ROOT / "research" / "INDEX.md").read_text()
    for p in (ROOT / "styles").glob("*.json"):
        d = json.loads(p.read_text())
        assert (ROOT / "palettes" / f"{d['palette']}.json").exists(), p.name
        for rid in d["rule_ids"]:
            assert f"**{rid}**" in index, (p.name, rid)
        space = d["modes"]["strict"].get("color_space", {})
        if space.get("type") == "table":
            assert (ROOT / "palettes" / f"{space['palette']}.json").exists()
