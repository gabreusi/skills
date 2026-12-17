"""Scope folders, merged config and the mode resolver (by hand unless PixelLab is asked for)."""
from pathlib import Path

import pytest

import mode
import scopes


@pytest.fixture
def env(tmp_path):
    home = tmp_path / "home"
    proj = tmp_path / "proj"
    proj.mkdir()
    return {"HOME": str(home), "PIXEL_ART_HOME": str(home / "data")}, proj


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def test_user_dir_order(tmp_path):
    assert scopes.user_dir({"PIXEL_ART_HOME": "/a", "CLAUDE_PLUGIN_DATA": "/b"})[0] == Path("/a")
    assert scopes.user_dir({"CLAUDE_PLUGIN_DATA": "/b"})[0] == Path("/b")
    here = tmp_path / ".claude/plugins/cache/my.mkt/pixel-art/0.2.0/skills/pixel-art/scripts/scopes.py"
    d, how = scopes.user_dir({"HOME": str(tmp_path)}, here)
    assert d == tmp_path / ".claude/plugins/data/pixel-art-my-mkt" and "derived" in how
    d, how = scopes.user_dir({"HOME": str(tmp_path)}, tmp_path / "dev/skills/scopes.py")
    assert d == tmp_path / ".local/share/pixel-art" and "XDG" in how
    assert scopes.user_dir({"XDG_DATA_HOME": "/x"}, tmp_path / "s.py")[0] == Path("/x/pixel-art")


def test_user_dir_shares_claude_data_with_other_agents(tmp_path):
    here = tmp_path / "dev/skills/scopes.py"
    data = tmp_path / ".claude/plugins/data/pixel-art-mkt"
    (data / "exemplars").mkdir(parents=True)
    (tmp_path / ".claude/plugins/data/pixel-art-empty").mkdir()
    d, how = scopes.user_dir({"HOME": str(tmp_path)}, here)
    assert d == data and "Claude Code" in how
    assert scopes.user_dir({"HOME": str(tmp_path), "PIXEL_ART_HOME": ""}, here)[0] == data
    # an XDG folder the user already has, or an explicit XDG_DATA_HOME, wins
    assert scopes.user_dir({"HOME": str(tmp_path), "XDG_DATA_HOME": "/x"}, here)[0] == Path("/x/pixel-art")
    (tmp_path / ".local/share/pixel-art").mkdir(parents=True)
    assert scopes.user_dir({"HOME": str(tmp_path)}, here)[0] == tmp_path / ".local/share/pixel-art"


def test_project_dir_found_upward(tmp_path):
    (tmp_path / "p/.pixel-art").mkdir(parents=True)
    (tmp_path / "p/a/b").mkdir(parents=True)
    assert scopes.project_dir({}, tmp_path / "p/a/b") == tmp_path / "p/.pixel-art"
    assert scopes.project_dir({}, tmp_path) is None


def test_project_config_beats_user(env):
    e, proj = env
    write(Path(e["PIXEL_ART_HOME"]) / "config.yaml", "mode: pixellab\npixellab: {max_calls_per_request: 7}\n")
    write(proj / ".pixel-art/config.yaml", "mode: manual\n")
    cfg, used = scopes.load_config(e, proj)
    assert cfg["mode"] == "manual" and cfg["pixellab"]["max_calls_per_request"] == 7
    assert [s for s, _ in used] == ["user", "project"]


BY_HAND = "Made by hand by the pixel-art skill."
WITH_PIXELLAB = "Made with PixelLab, refined by the pixel-art skill."


@pytest.mark.parametrize("config,tools,request_,want_mode,want_line", [
    (None, False, None, "manual", BY_HAND),
    (None, True, None, "manual", BY_HAND),             # connected tools alone never select PixelLab
    ("manual", True, None, "manual", BY_HAND),
    ("pixellab", True, None, "pixellab", WITH_PIXELLAB),
    ("pixellab", False, None, "ask", None),
    ("ask", True, None, "ask", None),
    ("ask", False, None, "manual", BY_HAND),
    ("pixellab", True, "manual", "manual", BY_HAND),
    ("manual", True, "pixellab", "pixellab", WITH_PIXELLAB),
    (None, True, "pixellab", "pixellab", WITH_PIXELLAB),
    ("manual", False, "pixellab", "ask", None),
])
def test_resolve_cases(env, config, tools, request_, want_mode, want_line):
    e, proj = env
    if config:
        write(Path(e["PIXEL_ART_HOME"]) / "config.yaml", f"mode: {config}\n")
    r = mode.resolve(tools, request_, e, proj)
    assert r["mode"] == want_mode, r["reason"]
    if want_line:
        assert r["report"] == want_line
    else:
        assert "report" not in r and r["options"]["pixellab"] == WITH_PIXELLAB


def test_manual_is_the_default_mode(env):
    e, proj = env
    assert scopes.DEFAULTS["mode"] == "manual"
    write(Path(e["PIXEL_ART_HOME"]) / "config.yaml", "pixellab: {max_calls_per_request: 5}\n")   # no mode key
    r = mode.resolve(True, None, e, proj)
    assert r["mode"] == "manual" and r["report"] == BY_HAND and r["call_cap"] == 5


def test_ask_offers_by_hand_and_pixellab(env):
    e, proj = env
    write(Path(e["PIXEL_ART_HOME"]) / "config.yaml", "mode: ask\n")
    r = mode.resolve(True, None, e, proj)
    assert r["options"] == {"manual": BY_HAND, "pixellab": WITH_PIXELLAB}


def test_pixellab_without_tools_offers_unavailable(env):
    e, proj = env
    write(Path(e["PIXEL_ART_HOME"]) / "config.yaml", "mode: pixellab\n")
    r = mode.resolve(False, None, e, proj)
    assert r["options"]["manual"] == "Made by hand by the pixel-art skill: PixelLab unavailable."
    assert "no PixelLab tools" in r["reason"]


def test_bad_config_is_refused(env):
    e, proj = env
    write(Path(e["PIXEL_ART_HOME"]) / "config.yaml", "mode: magic\n")
    with pytest.raises(SystemExit):
        mode.resolve(True, None, e, proj)


def test_set_writes_the_chosen_scope(env):
    e, proj = env
    p = mode.set_value("project", "mode", "manual", {**e, "PIXEL_ART_PROJECT": str(proj / ".pixel-art")}, proj)
    assert p == proj / ".pixel-art/config.yaml" and "mode: manual" in p.read_text()
    p = mode.set_value("user", "pixellab.max_calls_per_request", "12", e, proj)
    assert scopes.read_yaml(p)["pixellab"]["max_calls_per_request"] == 12
    with pytest.raises(SystemExit):
        mode.set_value("user", "mode", "sometimes", e, proj)
    assert scopes.load_config(e, proj)[0]["defaults"]["display_scale"] == 1
    p = mode.set_value("project", "defaults.display_scale", "4", {**e, "PIXEL_ART_PROJECT": str(proj / ".pixel-art")}, proj)
    assert scopes.read_yaml(p)["defaults"]["display_scale"] == 4
    with pytest.raises(SystemExit):
        mode.set_value("user", "defaults.display_scale", "0", e, proj)


def test_study_scope_key(tmp_path):
    e = {"PIXEL_ART_HOME": str(tmp_path / "u"), "HOME": str(tmp_path)}
    proj = tmp_path / "proj"
    proj.mkdir()
    assert scopes.load_config(e, proj)[0]["library"]["study_scope"] == "user"
    p = mode.set_value("user", "library.study_scope", "project", e, proj)
    assert scopes.read_yaml(p)["library"]["study_scope"] == "project"
    with pytest.raises(SystemExit):
        mode.set_value("user", "library.study_scope", "plugin", e, proj)
