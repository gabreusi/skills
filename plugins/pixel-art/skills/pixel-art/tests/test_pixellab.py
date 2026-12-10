"""The PixelLab pipeline's local side: template filler, call log and cap, import (DESIGN.md 12)."""
import io
import json
import zipfile

import numpy as np
import pytest
import yaml
from PIL import Image

from plab import calls as C
from plab import ingest as I
from plab import prompts as P

KNIGHT = {"subject": "old knight", "build": "stooped, gaunt, long white beard",
          "outfit": "dented steel plate, faded red tabard", "props": "notched longsword", "condition": "weary",
          "size": 128, "view": "side", "seed": 7}


def fill(**kw):
    return P.fill("character", {**KNIGHT, **kw}, "create_image_pixen")


# --- filler ---------------------------------------------------------------------------------

def test_fill_orders_fields_subject_first_and_maps_parameters():
    c = fill()
    assert c["arguments"]["description"].startswith("old knight, stooped")
    assert c["arguments"]["description"].endswith("weary")
    a = c["arguments"]
    assert (a["width"], a["height"], a["view"], a["direction"], a["seed"], a["no_background"]) == (128, 128, "side", "south", 7, True)
    assert c["template"] == "character" and c["template_version"] == 1 and len(c["hash"]) == 16


def test_every_template_loads_and_names_its_version():
    shared = P.load_shared()
    assert shared["choices"] and shared["banned_terms"]
    for fam in P.FAMILIES:
        t = P.load_template(fam)
        assert t["family"] == fam and isinstance(t["version"], int) and t["tools"]


def test_required_field_missing_is_refused():
    with pytest.raises(P.FillError, match="subject is required"):
        P.fill("character", {k: v for k, v in KNIGHT.items() if k != "subject"}, "create_image_pixen")


def test_required_parameter_missing_is_refused():
    with pytest.raises(P.FillError, match="character_id"):
        P.fill("animation", {"template_action": "walking"}, "animate_character")


@pytest.mark.parametrize("text,word,tool", [
    ("knight, side view", "view", "create_image_pixen"), ("knight on a white background", "background", "create_image_pixen"),
    ("knight, 16 colors", "palette", "create_character_pro_flash"), ("knight, 128x128", "size", "create_image_pixen"),
    ("knight facing left", "direction", "create_image_pixen"), ("knight, black outline", "outline", "create_image_pixen"),
    ("knight, highly detailed", "detail", "create_image_pixen"), ("knight, NES palette", "palette", "create_character_pro_flash"),
])
def test_a_structured_choice_said_again_in_the_text_is_refused(text, word, tool):
    with pytest.raises(P.FillError, match=f"repeats the {word} choice"):
        P.fill("character", {**KNIGHT, "subject": text}, tool)


def test_a_choice_the_tool_has_no_parameter_for_may_be_in_the_text():
    assert "16 colors" in fill(subject="knight, 16 colors")["arguments"]["description"]   # pixen has no palette
    c = P.fill("edit", {"change": "turn the head to a side view", "image_url": "https://x/y.png"}, "edit_image_pixen")
    assert "side view" in c["arguments"]["description"]


@pytest.mark.parametrize("text,why", [
    ("knight, in the style of a famous painter", "names an artist"),
    ("Zelda-style hero", "names an artist"),
    ("hero from hollow knight", "existing game"),
    ("knight by Jane Doe", "names an artist"),
    ("knight, masterpiece, 8k", "noise"),
])
def test_banned_content_is_refused(text, why):
    with pytest.raises(P.FillError, match=why):
        fill(subject=text)


def test_template_placeholders_are_refused():
    import pathlib
    ad = pathlib.Path(P.TEMPLATE_DIR).parent / "art-direction.md"
    with pytest.raises(P.FillError, match="placeholder left unfilled"):
        P.fill("character", P.read_direction(ad, "hero"), "create_image_pixen")
    with pytest.raises(P.FillError, match="placeholder"):
        P.fill("animation", P.read_direction(ad, "walk"), "animate_character")


def test_redundant_words_warn_but_pass():
    c = fill(condition="weary, pixel art")
    assert any("redundant" in w for w in c["warnings"])


def test_enum_range_and_multiple_checks():
    with pytest.raises(P.FillError, match="view='front'"):
        fill(view="front")
    with pytest.raises(P.FillError, match="multiple of 4"):
        fill(size=130)
    with pytest.raises(P.FillError, match="above 256"):
        P.fill("character", {**KNIGHT, "size": 300}, "create_character")


def test_word_budget_scales_with_size():
    long_outfit = "dented steel plate, faded red tabard, leather belt, iron gauntlets"
    P.fill("character", {**KNIGHT, "outfit": long_outfit}, "create_image_pixen")            # 128 px: fits
    with pytest.raises(P.FillError, match="budget 14 at 32 px"):
        P.fill("character", {**KNIGHT, "outfit": long_outfit, "size": 32}, "create_image_pixen")
    with pytest.raises(P.FillError, match="field build"):
        fill(build="very " * 9 + "old")


def test_template_rules_exclusive_and_only_with():
    base = {"character_id": "c1"}
    with pytest.raises(P.FillError, match="cannot be given together"):
        P.fill("animation", {**base, "template_action": "walking", "action": "slow walk"}, "animate_character")
    with pytest.raises(P.FillError, match="cannot be given together"):
        P.fill("animation", {**base, "template_action": "walking", "frame_count": 8}, "animate_character")
    with pytest.raises(P.FillError, match="only with"):
        P.fill("animation", {**base, "action": "slow walk", "subject": "old knight", "anim_mode": "v3"}, "animate_character")
    c = P.fill("animation", {**base, "action": "slow walk", "subject": "old knight", "anim_mode": "pixminimax"}, "animate_character")
    assert c["arguments"]["subject_description"] == "old knight"
    with pytest.raises(P.FillError, match="needs one of"):
        P.fill("animation", base, "animate_character")


def test_reference_drops_the_hints_the_tool_ignores():
    c = P.fill("character", {**KNIGHT, "reference_url": "upload:abc"}, "create_character")
    assert "outline" not in c["arguments"] and "detail" not in c["arguments"]
    assert any("dropped outline" in n for n in c["notes"])


def test_motion_text_with_a_location_warns():
    c = P.fill("animation", {"character_id": "c1", "action": "slow walk across the bridge"}, "animate_character")
    assert any("location" in w for w in c["warnings"])


def test_plain_keeps_parameters_and_replaces_text():
    t, p = fill(), P.plain("character", "an old, tired knight walking", KNIGHT, "create_image_pixen")
    assert p["arguments"]["description"] == "an old, tired knight walking"
    assert {k: v for k, v in p["arguments"].items() if k != "description"} == \
           {k: v for k, v in t["arguments"].items() if k != "description"}
    assert p["template"] == "character-plain"


def test_read_direction_merges_common(tmp_path):
    f = tmp_path / "art-direction.md"
    f.write_text("# x\n```pixellab\ncommon:\n  size: 64\nknight:\n  subject: old knight\n  size: 128\nlamp:\n  subject: lamp\n```\n")
    assert P.read_direction(f, "knight") == {"size": 128, "subject": "old knight"}
    assert P.read_direction(f, "lamp") == {"size": 64, "subject": "lamp"}
    with pytest.raises(P.FillError, match="no asset"):
        P.read_direction(f, "nope")


# --- calls ----------------------------------------------------------------------------------

def test_log_refuses_a_call_without_a_template(tmp_path):
    with pytest.raises(ValueError, match="without a template"):
        C.log_call(tmp_path, {"tool": "create_image_pixen", "arguments": {"description": "x"}})


def test_log_scrubs_secrets_and_inline_images(tmp_path):
    c = fill()
    c["arguments"]["Authorization"] = "Bearer abc"
    c["arguments"]["image_base64"] = "A" * 400
    C.log_call(tmp_path, c, job="j1", out="out/k-1x.png")
    text = (tmp_path / "sources.md").read_text() + (tmp_path / "calls.jsonl").read_text()
    assert "Bearer" not in text and "abc" not in text and "A" * 300 not in text
    assert "template character@v1" in text and "<image sha256:" in text


def test_budget_cap_and_approval(tmp_path):
    c = P.fill("animation", {"character_id": "c1", "template_action": "walking",
                             "directions": ["south", "east", "north", "west"]}, "animate_character")
    C.log_call(tmp_path, c, job="j", canvas=128)
    assert C.calls_used(tmp_path) == 4
    ok, msg = C.budget(tmp_path, 5, next_jobs=2)
    assert not ok and "ask the user" in msg
    C.approve(tmp_path, 10, "owner said yes")
    assert C.budget(tmp_path, 5, next_jobs=2)[0]
    assert not C.budget(tmp_path, 0, 1)[0] or C.cap_of(tmp_path, 0)[0] == 10


def test_cached_returns_a_logged_call_with_its_output(tmp_path):
    c = fill()
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "k-1x.png").write_bytes(b"x")
    C.log_call(tmp_path, c, job="j", out="out/k-1x.png")
    assert C.cached(tmp_path, c["hash"])["job"] == "j"
    assert C.cached(tmp_path, "0" * 16) is None


@pytest.mark.parametrize("tool,args,canvas,want", [
    ("create_image_pixen", {"width": 128, "height": 128}, None, (1, 1)),
    ("create_character", {"mode": "v3", "size": 128, "reference_image_url": "upload:x"}, None, (2, 2)),
    ("create_character", {"mode": "v3", "size": 128}, None, (3, 3)),
    ("create_character_pro_flash", {"width": 128, "height": 128}, None, (8, 8)),
    ("animate_character", {"template_action": "walking", "directions": C.DIRECTIONS8}, 128, (8, 8)),
    ("animate_character", {"action_description": "walk", "mode": "v3", "directions": ["south"]}, 128, (4, 4)),
    ("inpaint_image_pro_flash", {}, 128, (6, 6)),
    ("get_character", {}, None, (0, 0)),
])
def test_estimates_follow_the_guide(tool, args, canvas, want):
    assert C.estimate(tool, args, canvas)[0] == want


def test_plan_counts_jobs_and_flags_the_cap():
    rows, tot = C.plan_table([{"tool": "create_image_pixen", "count": 8, "size": 128},
                              {"tool": "animate_character", "template_action": "walking", "directions": "all8", "canvas": 128}], cap=20)
    assert tot["jobs"] == 16 and not tot["over"]
    assert C.plan_table([{"tool": "create_image_pixen", "count": 21}], cap=20)[1]["over"]


# --- import ---------------------------------------------------------------------------------

def sprite(bg=None, size=16):
    a = np.zeros((size, size, 4), np.uint8)
    if bg is not None:
        a[:] = (*bg, 255)
    a[4:12, 5:11] = (180, 40, 40, 255)
    a[7, 7] = (*(bg or (0, 0, 0)), 255)          # an interior pixel of the background colour
    return a


def png(a):
    b = io.BytesIO()
    Image.fromarray(a, "RGBA").save(b, "PNG")
    return b.getvalue()


def test_opaque_background_is_keyed_from_the_border_only(tmp_path):
    out, rep = I.import_image(tmp_path, png(sprite(bg=(255, 255, 255))), "k-south-1x.png")
    a = np.asarray(Image.open(out))
    assert rep["keyed"] and rep["key"] == "#ffffff"
    assert a[0, 0, 3] == 0 and a[7, 7, 3] == 255         # interior white kept
    assert (tmp_path / "raw" / "k-south-1x.png").exists() and (tmp_path / "raw" / "k-south-1x.json").exists()


def test_transparent_input_is_kept_and_semi_alpha_snapped(tmp_path):
    a = sprite()
    a[4, 5, 3] = 100
    out, rep = I.import_image(tmp_path, png(a), "k.png")
    assert not rep["keyed"] and rep["semi_alpha_snapped"] == 1
    assert np.asarray(Image.open(out))[4, 5, 3] == 0


def test_halo_near_the_key_colour_is_reported(tmp_path):
    a = sprite(bg=(255, 255, 255))
    a[4, 5:11] = (240, 240, 240, 255)                  # a near-white rim on the top edge
    _, rep = I.import_image(tmp_path, png(a), "k.png")
    assert rep["halo_px"] >= 6


def test_raw_imports_are_immutable_and_reimport_is_a_no_op(tmp_path):
    I.import_image(tmp_path, png(sprite()), "k.png")
    _, rep = I.import_image(tmp_path, png(sprite()), "k.png")          # the same pixels again: skipped
    assert rep["already_imported"]
    other = sprite()
    other[5, 6] = (0, 255, 0, 255)
    with pytest.raises(FileExistsError):
        I.import_image(tmp_path, png(other), "k.png")


def test_character_zip_layout_is_imported_with_names_rounds_py_expects(tmp_path):
    z = tmp_path / "c.zip"
    with zipfile.ZipFile(z, "w") as zf:
        for d in ("south", "east"):
            zf.writestr(f"Old Knight/rotations/{d}.png", png(sprite()))
            for n in range(3):
                zf.writestr(f"Old Knight/animations/Walking/{d}/frame_{n:03d}.png", png(sprite()))
        zf.writestr("Old Knight/metadata.json", "{}")
    s = I.import_zip(tmp_path / "w", z, "knight", call=fill(), job="j")
    assert set(s["rotations"]) == {"south", "east"} and len(s["clips"][("walking", "south")]) == 3
    out = tmp_path / "w" / "out"
    for f in ("knight-south-1x.png", "knight-walking-east-f2-1x.png", "knight-walking-east-1x.png", "knight-walking-east-contact-4x.png"):
        assert (out / f).exists(), f
    meta = json.loads((tmp_path / "w" / "raw" / "knight-walking-east-f2-1x.json").read_text())
    assert meta["template"] == "character" and meta["frame"] == 2 and meta["job"] == "j"


def test_zip_member_parser():
    assert I.parse_member("S/rotations/north-west.png") == ("rotation", "S", "north-west", None, None)
    assert I.parse_member("animations/walk/east/frame_007.png") == ("frame", None, "east", "walk", 7)
    assert I.parse_member("S/metadata.json") is None


def test_cli_count_checks_every_call_names_a_template(tmp_path, capsys):
    import pixellab
    C.log_call(tmp_path, fill(), job="j")
    assert pixellab.main(["count", str(tmp_path)]) == 0
    assert "1 name a template" in capsys.readouterr().out


def test_cli_fill_refuses_with_exit_2(tmp_path, capsys):
    import pixellab
    f = tmp_path / "ad.md"
    f.write_text("```pixellab\nk:\n  subject: knight, side view\n  size: 64\n```\n")
    assert pixellab.main(["fill", "character", "--direction", str(f), "--asset", "k", "--tool", "create_image_pixen"]) == 2
    assert "repeats the view choice" in capsys.readouterr().err
