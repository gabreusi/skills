"""pixkit/sheet.py and scripts/construction.py: construction sheets, their checker, lookup and sketch."""
import copy
import subprocess
from pathlib import Path

import pytest
import yaml

import construction
from pixkit import sheet as sh

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT.parents[1]
SHEETS = sorted((ROOT / "constructions").glob("*.yaml"))
WEB = "https:" + "//"                      # built from parts: no tracked file of this work carries an address


def _raw():
    """A small valid sheet: a post with a ball on top."""
    return {
        "sheet": 1, "subject": "ball-post", "title": "A post with a ball", "area": "object", "aliases": ["finial", "post"],
        "default": "a plain post", "covers": {"views": ["side"], "sizes": "from {min_px} pixels tall", "styles": ["any"]},
        "not_covered": ["a leaning post"],
        "unit": {"name": "b", "is": "the ball's radius"}, "frame": {"origin": "the foot of the post", "y": "up"},
        "values": {
            "post_h": {"value": 4, "basis": "sourced", "sources": ["s1", "s2"], "is": "height of the post"},
            "post_hw": {"value": "1/2", "basis": "choice", "why": "no source states it", "is": "half-width of the post"},
            "top_y": {"from": "post_h + 1", "basis": "derived", "is": "height of the ball's centre"},
            "min_px": {"value": 12, "basis": "choice", "why": "below it the ball is one pixel", "is": "smallest height"},
        },
        "steps": [{"do": "Stand the post, {post_h} units tall.", "guides": ["post"]},
                  {"do": "Set the ball on it.", "guides": ["ball"], "landmarks": ["top"]},
                  {"do": "Mark where it meets the ground.", "landmarks": ["foot"]}],
        "landmarks": {"foot": {"x": "post_hw", "y": 0, "mirror": True, "is": "the post's foot"},
                      "top": {"x": 0, "y": "top_y", "is": "the ball's centre"},
                      "neck": {"x": 0, "y": "top.y - 1", "is": "where ball and post meet"}},
        "guides": [{"id": "post", "box": [["0 - post_hw", 0], ["post_hw", "post_h"]]}, {"id": "ball", "circle": ["top", 1]}],
        "shape_facts": [{"fact": "The ball is wider than the post.", "against": "a pencil"},
                        {"fact": "The post is straight.", "against": "a mushroom"}],
        "variants": [{"name": "tall", "changes": "A longer post.", "set": {"post_h": {"value": 7, "basis": "choice", "why": "to show a variant"}}}],
        "light": ["Light from the upper left; the ball's lower right is dark."],
        "mistakes": ["A ball no wider than the post.", "A post that tapers."],
        "disagreements": [], "rules": [], "sources": {"s1": "a tutorial on turned wood", "s2": "a drawing reference on finials"},
    }


def _sheet(raw=None, tmp_path=None, name=None):
    raw = _raw() if raw is None else raw
    if tmp_path is None:
        return sh.Sheet(raw)
    p = tmp_path / f"{name or raw['subject']}.yaml"
    p.write_text(yaml.safe_dump(raw, sort_keys=False))
    return sh.load(p)


def test_values_landmarks_and_place():
    s = _sheet()
    v = s.values()
    assert v["post_hw"] == 0.5 and v["top_y"] == 5
    lm = s.landmarks()
    assert lm["foot_l"] == (-0.5, 0) and lm["foot_r"] == (0.5, 0) and lm["neck"] == (0, 4)
    assert s.values(("tall",))["top_y"] == 8                       # a variant's value flows into derived ones
    px = s.place(unit_px=3, origin=(10, 30))
    assert px["top"] == (10, 15) and px["foot_l"] == (8.5, 30)     # y up: higher on the subject is a smaller row
    assert s.fill("it is {post_h} tall") == "it is 4 tall"
    with pytest.raises(sh.SheetError):
        s.values(("short",))


def test_checker_accepts_the_small_sheet_and_every_shipped_sheet():
    assert sh.check(_sheet()) == ([], [])
    assert SHEETS, "the plugin ships at least the worked sheet"
    for p in SHEETS:
        errors, _ = sh.check(sh.load(p))
        assert errors == [], f"{p.name}: {errors}"


@pytest.mark.parametrize("change, said", [
    (lambda r: r["steps"][0].update(do="Stand the post, 4 units tall."), "a number in prose"),
    (lambda r: r["landmarks"]["top"].update(y="post_h + 1.5"), "has no basis"),
    (lambda r: r["values"]["post_h"].update(sources=["s1"]), "two or more sources"),
    (lambda r: r["values"]["post_hw"].pop("why"), "a choice needs `why`"),
    (lambda r: r["steps"].append({"do": "Make it look good."}), "names no guide and no landmark"),
    (lambda r: r.pop("not_covered"), "not_covered: required"),
    (lambda r: r.pop("disagreements"), "disagreements: required"),
    (lambda r: r["sources"].pop("s2"), "sources: required, at least 2"),
    (lambda r: r["sources"].update(s2="see www.example.org for more"), "an address or handle"),
    (lambda r: r["shape_facts"][0].update({"or a crayon": None}), "unknown key"),
    (lambda r: r["guides"].append({"id": "x", "line": ["top", "nowhere"]}), "'nowhere' is not a landmark"),
    (lambda r: r["landmarks"]["top"].update(y="height"), "'height' is not a value"),
    (lambda r: r["variants"][0]["set"].update(girth={"value": 2, "basis": "choice", "why": "x"}), "not a value of this sheet"),
    (lambda r: r.update(area="weapon"), "area: one of"),
    (lambda r: r["shape_facts"].pop(), "shape_facts: required, at least 2"),
])
def test_checker_rejects(change, said):
    raw = _raw()
    change(raw)
    errors, _ = sh.check(_sheet(raw))
    assert any(said in e for e in errors), errors


def test_checker_refuses_a_sheet_of_advice():
    raw = _raw()
    raw["steps"] = [{"do": "Stand the post.", "guides": ["post"]}] + [{"do": f"Advice {w}.", "no_guide": "cannot be drawn"} for w in ("one", "two", "three")]
    errors, _ = sh.check(_sheet(raw))
    assert any("advice, not yet a construction" in e for e in errors)


def test_credit_check_uses_the_private_names():
    raw = _raw()
    raw["mistakes"][0] = "A ball no wider than the post, as Turner Woodsworth shows."
    assert any("source's name" in e for e in sh.check(_sheet(raw), banned=["Turner Woodsworth"])[0])
    assert sh.check(_sheet(raw))[0] == []                          # without the private index it cannot know


def test_a_sheet_drawn_on_a_base(tmp_path):
    _sheet(tmp_path=tmp_path)
    child = {k: copy.deepcopy(v) for k, v in _raw().items() if k not in ("unit", "frame")}
    child.update(subject="post-cap", title="A cap on the ball", base="ball-post", aliases=["cap"],
                 values={"cap_w": {"value": 2, "basis": "choice", "why": "wider than the ball", "is": "the cap's half-width"}},
                 landmarks={"brim": {"x": "cap_w", "y": "top.y + 1", "mirror": True, "is": "the brim's end"}},
                 guides=[{"id": "brim_line", "line": ["brim_l", "brim_r"]}],
                 steps=[{"do": "Lay the brim across the ball's top.", "guides": ["brim_line"], "landmarks": ["brim"]}] * 3,
                 variants=[{"name": "wide", "changes": "A wider brim.", "set": {"cap_w": {"value": 4, "basis": "choice", "why": "x"}}}])
    s = _sheet(child, tmp_path)
    assert sh.check(s)[0] == []
    assert s.base.subject == "ball-post" and s.unit["name"] == "b"
    assert s.landmarks()["brim_r"] == (2, 6) and "top" in s.landmarks()      # the base's landmarks are the child's
    assert s.landmarks(("tall", "wide"))["brim_r"] == (4, 9)                   # variants of both sheets combine
    assert [g["own"] for g in s.guides()] == [False, False, True]
    assert "DRAWN ON the sheet ball-post" in sh.text(s)


def test_sketch_and_draw_make_images(tmp_path):
    s = _sheet()
    im = sh.sketch(s, steps=True)
    assert im.width >= 380 and len(im.getcolors(1 << 16)) > 3                  # panels with coloured guides
    on = sh.draw(s, unit_px=3, origin=(10, 30), canvas=(20, 32), zoom=4)
    assert on.size == (80, 128)
    assert on.getpixel((10 * 4 + 1, 15 * 4 - 3 * 4)) != on.getpixel((1, 1))    # the ball's top edge is drawn at its pixel


def test_text_is_the_whole_sheet_with_numbers_filled():
    t = sh.text(_sheet())
    for part in ("CONSTRUCTION SHEET ball-post", "STEPS, in drawing order", "LANDMARKS", "SHAPE FACTS", "VARIANTS", "LIGHT AND SURFACE",
                 "MISTAKES", "VALUES", "CHOICE: no source states it", "WHERE SOURCES DISAGREE", "Stand the post, 4 units tall."):
        assert part in t


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXEL_ART_HOME", str(tmp_path / "home"))
    monkeypatch.delenv("PIXEL_ART_PROJECT", raising=False)
    monkeypatch.chdir(tmp_path)
    return tmp_path / "home"


def test_add_find_and_the_private_index(home, tmp_path, capsys):
    p = tmp_path / "new" / "ball-post.yaml"
    p.parent.mkdir()
    p.write_text(yaml.safe_dump(_raw(), sort_keys=False))
    src = tmp_path / "new" / "sources.yaml"
    src.write_text(yaml.safe_dump({"sources": {"s1": {"url": WEB + "www.turnedwood.example/finials", "site": "Turned Wood Weekly"},
                                               "s2": {"url": WEB + "draw.example/ref", "author": "Ada Example"}}}))
    assert construction.add(p, src, "user", False) == 0
    assert (home / "constructions" / "ball-post.yaml").is_file()
    assert (home / "constructions" / "private" / "ball-post.sources.yaml").is_file()
    names = construction.private_names()
    assert "Turned Wood Weekly" in names and "turnedwood" in names and "Ada Example" in names
    capsys.readouterr()
    assert construction.find(["a finial"]) == 0                                # by alias, the whole sheet
    out = capsys.readouterr().out
    assert "CONSTRUCTION SHEET ball-post" in out and "MISTAKES" in out and "VALUES" in out
    assert construction.add(p, src, "user", False) == 1                        # exists: --force to replace
    bad = _raw(); bad["light"] = ["As Turned Wood Weekly says, light it from the left."]
    p.write_text(yaml.safe_dump(bad, sort_keys=False))
    assert construction.add(p, src, "user", True) == 1                         # a source's name: refused


def test_find_says_what_to_do_when_there_is_no_sheet(home, capsys):
    assert construction.find(["a zeppelin"], web="yes") == 2
    out = capsys.readouterr().out
    assert "NO SHEET" in out and "pixel-art-researcher" in out and "unresearched: a zeppelin" in out
    assert construction.find(["a zeppelin"], web="no") == 3
    out = capsys.readouterr().out
    assert "RESEARCH CANNOT RUN" in out and "pixel-art-researcher" not in out and "unresearched: a zeppelin" in out
    (home / "config.yaml").write_text("research: {allowed: false}\n")
    assert construction.find(["a zeppelin"], web="yes") == 3                   # switched off in config
    assert "switched off" in capsys.readouterr().out
    assert "asked for, no sheet yet: zeppelin (3x)" in construction.coverage()


def test_find_matches_whole_words_only(home):
    scores = dict((s, sc) for sc, s in construction.match("head"))
    assert scores.get("head-front") == 3
    assert not any(sc >= 2 for sc, _ in construction.match("arrowhead"))
    assert construction.match("a portrait of a girl")[0] == (2, "head-front")  # an alias inside a longer request


def test_defect_notes_reach_the_next_reader(home, capsys):
    assert construction.defect("head-front", "landmarks.ear_top:   no way to   place it at this size") == 0
    assert "OPEN DEFECTS" in construction.show("head-front") and "landmarks.ear_top: no way to place it" in construction.show("head-front")
    assert "head-front" in construction.coverage()


def test_landmarks_in_pixels_and_proof_image(home, tmp_path):
    t = construction.landmarks("head-front", 26, (64, 61.3), ("anime",))
    assert "chin" in t and " 99.0" in t                                        # the chin of pixkit.head's anime preset at r = 26
    from PIL import Image
    Image.new("RGBA", (32, 40), (90, 60, 40, 255)).save(tmp_path / "piece.png")
    construction.proof("head-front", tmp_path / "piece.png", tmp_path / "proof.png", label="test")
    assert Image.open(tmp_path / "proof.png").width > 700


def test_head_sheet_agrees_with_the_head_module():
    """The worked sheet restates pixkit.head: same guide rows for both presets at r = 26."""
    from pixkit import head
    s = sh.load("head-front")
    for preset, variants in (("classic", ()), ("anime", ("anime",))):
        hd = head.construct(preset, r=26, chin_row=99)
        px = s.place(26, (hd.cx + 0.5, hd.brow_line), variants)
        assert px["chin"][1] == pytest.approx(99, abs=0.6)
        assert px["nose"][1] == pytest.approx(hd.nose[1] + 1, abs=1.0)
        assert px["mouth"][1] == pytest.approx(hd.mouth[1], abs=1.0)
        assert px["eye_l"][1] == pytest.approx((hd.eye_top + hd.eye_bottom + 1) / 2, abs=1.0)
        assert px["side_r"][0] - px["side_l"][0] == pytest.approx(2 * hd.cut, abs=0.01)


def test_template_names_every_field_the_checker_knows():
    t = (ROOT / "templates" / "construction-sheet.yaml").read_text()
    for key in sh._TOP:
        assert f"\n{key}:" in t or f"\n# {key}:" in t, key
    for kind in sh.KINDS:
        assert f"{kind}:" in t, kind


def test_no_tracked_sheet_or_doc_carries_an_address_or_a_machine_path():
    for p in SHEETS + [ROOT / "templates" / "construction-sheet.yaml", ROOT / "playbooks" / "research-a-construction.md",
                       PLUGIN / "agents" / "pixel-art-researcher.md"]:
        t = p.read_text()
        assert "http:" + "//" not in t and WEB not in t and "/ho" + "me/" not in t, p.name


def test_cli_runs(home, tmp_path):
    env = {"PYTHONPATH": str(ROOT / "scripts"), "PIXEL_ART_HOME": str(home), "PATH": "/usr/bin:/bin"}
    import sys
    run = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts" / "construction.py"), *a], capture_output=True, text=True, env=env, cwd=tmp_path)
    r = run("find", "head")
    assert r.returncode == 0 and "CONSTRUCTION SHEET head-front" in r.stdout
    assert run("find", "zeppelin", "--web", "no").returncode == 3
    r = run("check")
    assert r.returncode == 0 and "0 errors" in r.stdout
    assert run("sketch", "head-front", "--steps", "--out", str(tmp_path / "s.png")).returncode == 0 and (tmp_path / "s.png").stat().st_size > 2000
    assert "head-front" in run("list").stdout


def test_fill_only_and_step_sources():
    raw = _raw()
    raw["guides"][1]["fill"] = "lit"
    raw["guides"].append({"id": "brace", "line": ["foot_l", "top"], "only": ["tall"]})
    raw["steps"][1]["guides"].append("brace")
    raw["steps"][0]["sources"] = ["s1", "s2"]
    s = _sheet(raw)
    assert sh.check(s) == ([], [])
    assert [g["id"] for g in s.guides()] == ["post", "ball"] and [g["id"] for g in s.guides(("tall",))] == ["post", "ball", "brace"]
    im = sh.draw(s, size=(200, 300))
    assert sh.TONES["lit"] in {c for _, c in im.getcolors(1 << 16)}            # the lit ball is filled
    raw["landmarks"]["neck"]["only"] = ["tall"]
    assert "neck" not in sh.text(_sheet(raw)).split("SHAPE FACTS")[0].split("LANDMARKS")[1] and "neck" in sh.text(_sheet(raw), ("tall",))
    assert "(sources s1, s2)" in sh.text(s) and sh.basis_counts(s) == {"sourced": 1, "choice": 3, "derived": 1}
    raw["guides"].append({"id": "stay", "line": ["foot_r", "top"], "except": ["tall"]})
    raw["steps"][2]["guides"] = ["stay"]
    assert "stay" in [g["id"] for g in _sheet(raw).guides()] and "stay" not in [g["id"] for g in _sheet(raw).guides(("tall",))]
    raw["guides"][0]["fill"] = "bright"
    raw["guides"][2]["only"] = ["short"]
    errors, _ = sh.check(_sheet(raw))
    assert any("fill is one of" in e for e in errors) and any("is not a variant" in e for e in errors)


def test_views_of_one_subject_share_their_numbers():
    """The side view repeats the front view's rows by hand: the two must not drift apart."""
    a, b = sh.load("human-body-front"), sh.load("human-body-side")
    for variants in [()] + [(n,) for n in a.variant_specs() if n in b.variant_specs()]:
        va, vb = a.values(variants), b.values(variants)
        shared = [k for k in va if k in vb and k.endswith("_y") or k in ("heads",)]
        assert len(shared) >= 5, variants
        for k in shared:
            assert va[k] == pytest.approx(vb[k], abs=0.011), (variants, k)


def test_a_piece_sets_a_value_of_its_own(home, tmp_path):
    s = _sheet()
    assert s.values(("post_h=9",))["top_y"] == 10 and s.place(2, (0, 0), ("tall", "post_h=3"))["top"] == (0, -8)
    with pytest.raises(sh.SheetError):
        s.values(("girth=2",))
    assert " 30.0" in construction.landmarks("isometric-solids", 1, (24, 42), ("w=30",))      # the right corner follows the width asked for
    assert sh.sketch(s, ["tall,post_h=3"], steps=True).width >= 380


def test_rules_hand_the_reader_the_library_entries():
    raw = _raw(); raw["rules"] = ["form/canopy-from-valued-lobes"]
    assert sh.check(_sheet(raw)) == ([], [])
    assert "lib.py show form/canopy-from-valued-lobes" in sh.text(_sheet(raw)) and "scaffolding" in sh.text(_sheet(raw))
    raw["rules"] = ["form/no-such-rule", "not an id"]
    errors, _ = sh.check(_sheet(raw))
    assert sum("rules:" in e for e in errors) == 2
    raw.pop("rules")
    assert any("rules: none listed" in w for w in sh.check(_sheet(raw))[1])


def test_the_owner_can_send_every_new_sheet_to_the_plugin(home, tmp_path, monkeypatch, capsys):
    assert construction.store_scope() == "user"
    home.mkdir(parents=True, exist_ok=True)
    (home / "config.yaml").write_text("research: {store: plugin}\n")
    assert construction.store_scope() == "plugin"                              # a checkout: the sheet would ship
    cache = tmp_path / "plugins" / "cache" / "mkt" / "pixel-art" / "1.0" / "skills" / "pixel-art" / "constructions"
    monkeypatch.setattr(sh, "plugin_dir", lambda: cache)
    assert construction.store_scope() == "user" and "installed copy" in capsys.readouterr().out
    import scopes
    assert "research.store must be user, project or plugin" in scopes.validate_config(scopes._merge(scopes.DEFAULTS, {"research": {"store": "cloud"}}))
