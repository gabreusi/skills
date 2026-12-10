"""Work folders where the config says, and the finished piece exported under a clean name
(scripts/work.py, scripts/export.py, pixkit/aseprite.py, the `output` config keys)."""
import json
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, features

import export
import mode
import rounds
import scopes
import work as workmod
from pixkit import Piece, Roles, aseprite


@pytest.fixture
def env(tmp_path):
    proj = tmp_path / "proj"
    proj.mkdir()
    return {"HOME": str(tmp_path / "home"), "PIXEL_ART_HOME": str(tmp_path / "data")}, proj


def _roles():
    r = Roles()
    r.ramp("glass", L=[0.35, 0.55, 0.75])
    r.set_hue("glass", hue=200, chroma=0.08, hue_shift=-8)
    r.ramp("liquid", L=[0.40, 0.60])
    r.set_hue("liquid", hue=20, chroma=0.15, hue_shift=-8)
    r.add("ink", L=0.12)
    return r


def _piece(w: Path, frames=1, name="piece"):
    """A two-layer piece with one hand patch, rendered, snapshotted and shipped in work folder `w`."""
    r = _roles()
    p = Piece(16, 16, r, frames=frames, name=name, durations=[120] * frames if frames > 1 else None)
    b = p.layer("bottle", z=0)
    b.buf[4:14, 4:12] = r.id("glass.1")
    liquid = p.layer("liquid", z=5, animated=frames > 1)
    for f in range(frames):
        (liquid.buf[f] if frames > 1 else liquid.buf)[8 + f % 2:13, 5:11] = r.id("liquid.1")
    p.override(5, 5, "glass.2")
    p.export(w / "out")
    n = len(list((w / "rounds").glob("r*"))) + 1 if (w / "rounds").is_dir() else 1
    rounds.snapshot(w, n, name)
    rounds.ship(w)
    return [np.asarray(Image.open(w / "final" / (f"{name}-f{i}-1x.png" if frames > 1 else f"{name}-1x.png")).convert("RGBA"))
            for i in range(frames)]


def _rgba(path, frame=0):
    im = Image.open(path)
    im.seek(frame)
    return np.asarray(im.convert("RGBA"))


def _down(a, k):
    return a[::k, ::k]


# ---------------------------------------------------------------- config keys
def test_output_defaults_resolve_from_the_working_folder(env):
    e, proj = env
    d = scopes.output_dirs(e, proj)
    assert d["work"]["path"] == proj / "pixel-art-work" and d["work"]["from"] == "default"
    assert d["export"]["path"] == proj / "pixel-art"
    assert scopes.validate_config(scopes.load_config(e, proj)[0]) == []


def test_a_project_path_starts_at_the_project_root_and_a_user_path_where_you_are(env):
    e, proj = env
    (proj / "a/b").mkdir(parents=True)
    mode.set_value("user", "output.export_dir", "art", e, proj)
    assert scopes.output_dirs(e, proj / "a/b")["export"]["path"] == proj / "a/b/art"       # personal: follows you
    mode.set_value("project", "output.export_dir", "assets/sprites", e, proj)
    d = scopes.output_dirs(e, proj / "a/b")["export"]
    assert d["path"] == proj / "assets/sprites" and d["from"] == "project"                 # shared: one place
    mode.set_value("user", "output.work_dir", "user", e, proj)
    assert scopes.output_dirs(e, proj)["work"]["path"] == Path(e["PIXEL_ART_HOME"]) / "work"
    mode.set_value("user", "output.work_dir", "~/px/work", e, proj)
    assert scopes.output_dirs(e, proj)["work"]["path"] == Path(e["HOME"]) / "px/work"


def test_set_takes_lists_paths_and_colours_as_typed_and_refuses_bad_values(env):
    e, proj = env
    p = mode.set_value("user", "output.formats", "png,aseprite", e, proj)
    assert scopes.read_yaml(p)["output"]["formats"] == ["png", "aseprite"]
    mode.set_value("user", "output.scales", "[1, preview, 4]", e, proj)
    assert scopes.load_config(e, proj)[0]["output"]["scales"] == [1, "preview", 4]
    mode.set_value("user", "output.background", "#202020", e, proj)                          # `#` is a YAML comment
    assert scopes.load_config(e, proj)[0]["output"]["background"] == "#202020"
    mode.set_value("user", "output.export_dir", "none", e, proj)
    assert scopes.output_dirs(e, proj)["export"]["path"] is None
    for key, bad in (("output.formats", "bmp"), ("output.scales", "0"), ("output.scales", "big"),
                     ("output.background", "white"), ("output.work_dir", "none"), ("nope.key", "1")):
        with pytest.raises(SystemExit):
            mode.set_value("user", key, bad, e, proj)


def test_unset_gives_the_key_back_to_the_scope_below(env):
    e, proj = env
    mode.set_value("user", "output.formats", "png", e, proj)
    mode.set_value("project", "output.formats", "png,jpg", e, proj)
    assert scopes.origin("output.formats", e, proj) == "project"
    assert mode.unset_value("project", "output.formats", e, proj) is not None
    assert scopes.origin("output.formats", e, proj) == "user"
    assert "output" not in scopes.read_yaml(proj / ".pixel-art/config.yaml")                 # the emptied group goes too
    assert mode.unset_value("project", "output.formats", e, proj) is None
    mode.unset_value("user", "output.formats", e, proj)
    assert scopes.origin("output.formats", e, proj) == "default"
    assert scopes.load_config(e, proj)[0]["output"]["formats"] == ["png", "gif"]


def test_every_key_is_documented_and_has_a_default():
    rows = mode.keys({"PIXEL_ART_HOME": "/nonexistent", "HOME": "/nonexistent"}, Path("/"))
    assert {r["key"] for r in rows} == set(scopes.KEYS)
    missing = object()
    assert all(scopes.get_key(scopes.DEFAULTS, k, missing) is not missing for k in scopes.KEYS)

    def leaves(d, pre=""):
        for k, v in d.items():
            yield from leaves(v, f"{pre}{k}.") if isinstance(v, dict) else [pre + k]
    assert set(leaves(scopes.DEFAULTS)) - {"version"} == set(scopes.KEYS)


def test_preview_scale_reaches_512_px():
    assert [scopes.preview_scale(s, s) for s in (16, 32, 64, 128, 200, 512, 900)] == [32, 16, 8, 4, 3, 1, 1]
    assert scopes.resolve_scales([1, "preview", 8], 64, 48) == [1, 8]
    assert scopes.resolve_scales(["preview"], 640, 360) == [1]


# ---------------------------------------------------------------- work folders
def test_new_work_folder_has_templates_a_slug_and_a_self_ignoring_root(env):
    e, proj = env
    w = workmod.new("Potion icon!", env=e, cwd=proj, today="2026-12-10")
    assert w == proj / "pixel-art-work/2026-12-10-potion-icon"
    assert all((w / f).exists() for f in ("make.py", "art-direction.md", "state.md"))
    assert json.loads((w / "work.json").read_text())["slug"] == "potion-icon"
    assert (proj / "pixel-art-work/.gitignore").read_text().rstrip().endswith("*")
    again = workmod.new("potion icon", env=e, cwd=proj, today="2026-12-10")
    assert again.name == "2026-12-10-potion-icon-2"                                           # never into an older piece
    named = workmod.new("potion", folder="src/art/potion", env=e, cwd=proj)
    assert named == proj / "src/art/potion" and not (proj / "src/art/.gitignore").exists()


# ---------------------------------------------------------------- exports
def test_a_still_exports_the_asset_and_a_zoomed_copy_and_nothing_else(env):
    e, proj = env
    w = workmod.new("potion icon", env=e, cwd=proj)
    (src,) = _piece(w)
    r = export.run(w, env=e, log=lambda *_: None)
    assert sorted(p.name for p in (proj / "pixel-art").iterdir()) == ["potion-icon-32x.png", "potion-icon.png"]
    assert (_rgba(proj / "pixel-art/potion-icon.png") == src).all()
    big = _rgba(proj / "pixel-art/potion-icon-32x.png")
    assert big.shape == (512, 512, 4) and (_down(big, 32) == src).all()
    rec = json.loads((w / "exports.json").read_text())
    assert rec["base"] == "potion-icon" and len(rec["files"]) == 2 and r["notes"] == []
    assert workmod.find("potion-icon.png", e, proj) == [w] and workmod.find("potion", e, proj) == [w]


def test_another_pieces_file_is_never_overwritten(env):
    e, proj = env
    (proj / "pixel-art").mkdir()
    (proj / "pixel-art/potion.png").write_bytes(b"someone else's")
    w = workmod.new("potion", env=e, cwd=proj)
    _piece(w)
    r = export.run(w, env=e, log=lambda *_: None)
    assert r["base"] == "potion-2" and (proj / "pixel-art/potion.png").read_bytes() == b"someone else's"
    r = export.run(w, env=e, log=lambda *_: None)                                             # a re-ship keeps its own name
    assert r["base"] == "potion-2" and not (proj / "pixel-art/potion-3.png").exists()


def test_an_animation_exports_a_sheet_and_a_transparent_gif(env):
    e, proj = env
    w = workmod.new("drip", env=e, cwd=proj)
    frames = _piece(w, frames=4)
    export.run(w, env=e, log=lambda *_: None)
    d = proj / "pixel-art"
    assert sorted(p.name for p in d.iterdir()) == ["drip-sheet.json", "drip-sheet.png", "drip.gif"]
    assert (_rgba(d / "drip-sheet.png") == np.concatenate(frames, axis=1)).all()
    js = json.loads((d / "drip-sheet.json").read_text())
    assert [f["duration"] for f in js["frames"]] == [120] * 4 and js["frames"][3]["frame"]["x"] == 48
    gif = Image.open(d / "drip.gif")
    assert gif.n_frames == 4 and gif.size == (512, 512)
    for i, f in enumerate(frames):
        got = _down(_rgba(d / "drip.gif", i), 32)
        assert (got[..., 3] == f[..., 3]).all() and (got[f[..., 3] > 0] == f[f[..., 3] > 0]).all()
        gif.seek(i)
        assert gif.info["duration"] == 120


def test_aseprite_keeps_layers_frames_times_and_every_pixel(env):
    e, proj = env
    w = workmod.new("drip", env=e, cwd=proj)
    frames = _piece(w, frames=4)
    export.run(w, formats=["aseprite"], env=e, log=lambda *_: None)
    a = aseprite.read(proj / "pixel-art/drip.aseprite")
    assert a["size"] == (16, 16) and a["durations"] == [120] * 4 and a["tags"] == [("drip", 0, 3)]
    assert a["layers"] == ["bottle", "liquid", "patches"]                                     # bottom first, the hand patch on top
    assert all((got == want).all() for got, want in zip(a["frames"], frames))
    patch = a["cels"][0][2]
    assert patch[5, 5, 3] == 255 and (patch[..., 3] > 0).sum() == 1
    assert a["palette"][0] == (0, 0, 0, 0) and len(a["palette"]) == 1 + len(np.unique(np.concatenate(frames).reshape(-1, 4), axis=0)) - 1


def test_aseprite_of_an_image_with_no_layer_record_is_one_layer(env):
    e, proj = env
    w = workmod.new("imported", env=e, cwd=proj, templates=False)
    (w / "out").mkdir()
    im = np.zeros((8, 8, 4), np.uint8)
    im[2:6, 2:6] = (200, 40, 40, 255)
    Image.fromarray(im).save(w / "out/sprite-1x.png")
    rounds.snapshot(w, 1, "sprite")
    rounds.ship(w)
    export.run(w, formats=["aseprite"], env=e, log=lambda *_: None)
    a = aseprite.read(proj / "pixel-art/imported.aseprite")
    assert a["layers"] == ["Layer 1"] and (a["frames"][0] == im).all()


def test_jpg_is_flattened_on_the_background_and_refused_for_an_animation(env):
    e, proj = env
    mode.set_value("user", "output.background", "#102030", e, proj)
    w = workmod.new("potion", env=e, cwd=proj)
    (src,) = _piece(w)
    export.run(w, formats=["jpg"], scales=[8], env=e, log=lambda *_: None)
    jpg = np.asarray(Image.open(proj / "pixel-art/potion-8x.jpg").convert("RGB")).astype(int)
    assert jpg.shape == (128, 128, 3) and np.abs(jpg[0, 0] - (16, 32, 48)).max() <= 3
    assert np.abs(jpg[9 * 8 + 4, 7 * 8 + 4] - src[9, 7, :3].astype(int)).max() <= 6            # block centres keep their colour
    w2 = workmod.new("drip", env=e, cwd=proj)
    _piece(w2, frames=2)
    r = export.run(w2, formats=["jpg"], env=e, log=lambda *_: None)
    assert r["files"] == [] and "jpg" in r["notes"][0]


@pytest.mark.skipif(not features.check("webp"), reason="this Pillow build has no WebP")
def test_webp_is_lossless_still_and_animated(env):
    e, proj = env
    w = workmod.new("potion", env=e, cwd=proj)
    (src,) = _piece(w)
    export.run(w, formats=["webp"], scales=[1], env=e, log=lambda *_: None)
    assert (_rgba(proj / "pixel-art/potion.webp") == src).all()
    w2 = workmod.new("drip", env=e, cwd=proj)
    frames = _piece(w2, frames=3)
    export.run(w2, formats=["webp", "frames"], scales=[1, 2], env=e, log=lambda *_: None)
    assert Image.open(proj / "pixel-art/drip.webp").n_frames == 3
    assert all((_down(_rgba(proj / "pixel-art/drip.webp", i), 2) == f).all() for i, f in enumerate(frames))
    assert (_rgba(proj / "pixel-art/drip-frames/drip-02.png") == frames[2]).all()


def test_this_once_options_and_export_off(env, tmp_path):
    e, proj = env
    w = workmod.new("potion", env=e, cwd=proj)
    _piece(w)
    r = export.run(w, to=tmp_path / "elsewhere", name="health-potion", scales=[1], env=e, log=lambda *_: None)
    assert [p.name for p in r["files"]] == ["health-potion.png"] and not (proj / "pixel-art").exists()
    mode.set_value("user", "output.export_dir", "none", e, proj)
    said = []
    assert export.run(w, env=e, log=said.append) is None and "final" in said[0]


def test_a_bundle_folder_is_copied_under_the_piece_name(env):
    e, proj = env
    w = workmod.new("knight", env=e, cwd=proj)
    (w / "export/sheets").mkdir(parents=True)
    (w / "export/sheets/knight-walk-sheet.png").write_bytes(b"x")
    r = export.run(w, bundle=w / "export", env=e, log=lambda *_: None)
    assert r["files"] == [proj / "pixel-art/knight"] and (proj / "pixel-art/knight/sheets/knight-walk-sheet.png").exists()


def test_the_export_folder_holds_whatever_the_shell_directory_is_by_then(env, monkeypatch):
    e, proj = env
    w = workmod.new("potion", env=e, cwd=proj)
    _piece(w)
    monkeypatch.chdir(w)                                  # the session moved into the work folder
    export.run(w, env=e, log=lambda *_: None)
    assert (proj / "pixel-art/potion.png").exists() and not (w / "pixel-art").exists()


def test_snapshot_keeps_what_the_exporter_needs(env):
    e, proj = env
    w = workmod.new("drip", env=e, cwd=proj)
    _piece(w, frames=2)
    kept = {p.name for p in (w / "rounds/r1/out").iterdir()}
    assert {"manifest.json", "piece-f0-owner.png", "piece-f1-owner.png", "piece-owner.png"} <= kept


def test_aseprite_writer_refuses_frames_of_different_sizes(tmp_path):
    a = np.zeros((4, 4, 4), np.uint8)
    with pytest.raises(ValueError):
        aseprite.write(tmp_path / "x.aseprite", [a, np.zeros((4, 5, 4), np.uint8)])
    with pytest.raises(ValueError):
        aseprite.write(tmp_path / "x.aseprite", [a], durations=[100, 100])
