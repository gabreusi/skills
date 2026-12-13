"""Tests for scripts/lib.py. Run from the library folder:
uv run --with pytest --with pillow --with numpy --with pyyaml pytest -q
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

LIB_ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pal_lib", LIB_ROOT / "scripts" / "lib.py")
lib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)


# ------------------------------------------------------------------ fixtures

@pytest.fixture(autouse=True)
def no_real_overlays(tmp_path, monkeypatch):
    """Keep the developer's own user and project rules out of every test."""
    monkeypatch.setenv("PIXEL_ART_HOME", str(tmp_path / "_user_scope"))
    monkeypatch.setenv("PIXEL_ART_PROJECT", str(tmp_path / "_no_project" / ".pixel-art"))


def entry_text(eid, body, colors=(9, 21), size=(8, 32), view="any", material="any", kind="any",
               motion=None, topic=("shading",), sources=(("references/a-png", None),), src="crops/a.png",
               element=None, style=None):
    scope = [f"  kind: {kind if isinstance(kind, str) else list(kind)}",
             f"  view: {view if isinstance(view, str) else list(view)}",
             f"  material: {material if isinstance(material, str) else list(material)}",
             f"  colors: [{colors[0]}, {colors[1]}]", f"  size: [{size[0]}, {size[1]}]",
             "  not_for:", "    - something else"]
    if motion:
        scope.append(f"  motion: {list(motion)}")
    if element:
        scope.append(f"  element: {element}")
    if style:
        scope.append(f"  style: {list(style)}")
    srcs = "\n".join(f"  - id: {sid}\n    sha256: \"{sha or 'a' * 64}\"" for sid, sha in sources)
    return (f"---\nid: {eid}\ntype: rule\ntitle: {eid}\nscope:\n" + "\n".join(scope).replace("'", "") +
            f"\ntopic: {list(topic)}\n".replace("'", "") +
            "numbers:\n  - v: \"3 px\"\n    from: \"crop a.png\"\n    basis: measured\n"
            f"evidence:\n  - sheet: {sources[0][0]}\n    src: {src}\n    look: \"the thing\"\n"
            f"sources:\n{srcs}\nart: someone\nfailure_modes:\n  - it breaks\n---\n{body}\n")


@pytest.fixture
def mini(tmp_path):
    """A small library plus a fake analysis folder with two sheets."""
    root = tmp_path / "lib"
    (root / "data").mkdir(parents=True)
    (root / "methods").mkdir()
    (root / "entries").mkdir()
    for f in ("vocab.yaml", "checklists.yaml"):
        shutil.copy(LIB_ROOT / "data" / f, root / "data" / f)
    an = tmp_path / "analysis"
    (root / "data/config.yaml").write_text(f"analysis_root: {an}\n")
    (root / "methods/selection.yaml").write_text("rows: []\noverlays: []\n")
    for sid in ("references/a-png", "references/b-png"):
        d = an / sid
        (d / "crops").mkdir(parents=True)
        (d / "sheet.md").write_text(f"# {sid}\n3 px\n")
        Image.new("RGB", (60, 40), (200, 0, 0)).save(d / "crops/a.png")
    (an / "index.jsonl").write_text("\n".join(json.dumps({"id": s}) for s in ("references/a-png", "references/b-png")))

    def add(eid, body, **kw):
        p = root / "entries" / f"{eid}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(entry_text(eid, body, **kw))
    return root, an, add


def run(capsys, *argv):
    code = lib.main(list(argv))
    return code, capsys.readouterr().out


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ------------------------------------------------------------------ unit tests

def test_token_estimates():
    assert lib.tokens("x" * 23) == 10
    assert lib.image_tokens(750, 2) == 2


def test_range_fit():
    assert lib.range_fit(16, [10, 20]) == "in"
    assert lib.range_fit(25, [10, 20]) == "stretch"
    assert lib.range_fit(40, [10, 20]) == "out"
    assert lib.range_fit(None, [10, 20]) == "n/a"


def test_scope_gate_excludes_out_of_range_palette(mini, capsys):
    root, an, add = mini
    add("dither/dash-texture", "Cut dashes to make tone in two inks only.", colors=(2, 2), topic=("dither",))
    add("shading/bands", "Offset the bands toward the shadow side of the form.", colors=(9, 21))
    L = lib.Library(root)
    q = {"colors": 16, "size": None}
    assert not lib.assess(L, L.entries["dither/dash-texture"], q)["ok"]
    assert lib.assess(L, L.entries["shading/bands"], q)["ok"]
    stretched = lib.assess(L, L.entries["shading/bands"], {"colors": 28, "size": None})
    assert stretched["ok"] and stretched["notes"]
    assert not lib.assess(L, L.entries["shading/bands"], {"colors": 40, "size": None})["ok"]


def test_material_and_view_gates(mini):
    root, an, add = mini
    add("material/wood-grain", "Run grain lines along the plank length in two tones.", material=["wood"])
    add("view/iso-cube", "Draw iso edges with two-to-one pixel steps everywhere.", view=["isometric"])
    L = lib.Library(root)
    assert not lib.assess(L, L.entries["material/wood-grain"], {"material": ["metal"]})["ok"]
    assert lib.assess(L, L.entries["material/wood-grain"], {"material": ["wood", "metal"]})["ok"]
    assert not lib.assess(L, L.entries["view/iso-cube"], {"view": ["side"]})["ok"]
    assert lib.assess(L, L.entries["view/iso-cube"], {})["ok"]


def test_motion_entries_hidden_from_stills(mini):
    root, an, add = mini
    add("motion/run-contact", "Hold the contact pose for two frames of the cycle.", motion=["run"])
    L = lib.Library(root)
    e = L.entries["motion/run-contact"]
    assert not lib.assess(L, e, {})["ok"]
    assert lib.assess(L, e, {"motion": ["run"]})["ok"]
    assert not lib.assess(L, e, {"motion": ["walk"]})["ok"]


def test_gap_reported_for_unbacked_view(mini, capsys):
    root, an, add = mini
    add("shading/bands", "Offset the bands toward the shadow side of the form.")
    code, out = run(capsys, "--lib", str(root), "query", "--kind", "prop", "--view", "isometric", "--colors", "16")
    assert code == 0
    assert "GAP view=isometric" in out
    assert "shading/bands" in out


def test_budget_trims_the_plan(mini, capsys):
    root, an, add = mini
    for i in range(12):
        add(f"shading/rule-{i}", f"Rule number {i} says to place band {i} at a distinct offset value of {i}.",
            kind=["item"])
    L = lib.Library(root)
    full = lib.build_plan(L, {"kind": ["item"], "colors": 16, "size": (16, 16)}, 100000, 6)
    small = lib.build_plan(L, {"kind": ["item"], "colors": 16, "size": (16, 16)}, 600, 6)
    assert len(small["entries"]) < len(full["entries"])
    assert small["text_tokens"] <= 600


def _always(text: str) -> str:
    return text.replace("type: rule\n", "type: rule\nalways: true\ncheck: look at every mass of repeated parts\n")


def test_always_rules_head_every_plan_and_the_budget_never_cuts_them(mini, capsys):
    """A universal craft rule loads whatever the facets (a rule scoped to clouds did not stop a coral of
    copied spheres); only an explicit request of the user sets one aside, and the plan says so."""
    root, an, add = mini
    add("form/no-stamps", "Never repeat one primitive at one size to build a mass of parts.", colors=(2, 256), size=(8, 512),
        topic=("form",))
    p = root / "entries/form/no-stamps.md"
    p.write_text(_always(p.read_text()))
    for i in range(12):
        add(f"shading/rule-{i}", f"Rule number {i} says to place band {i} at a distinct offset value of {i}.",
            kind=["item"])
    L = lib.Library(root)
    for q in ({"kind": ["item"], "colors": 16, "size": (16, 16)},
              {"kind": ["scene"], "view": ["side"], "material": ["water"], "colors": 2000, "size": (4000, 4000)}):
        plan = lib.build_plan(L, q, 300, 6)                      # a budget too small for anything else
        assert plan["always"] == ["form/no-stamps"]
        assert plan["entries"][0][0] == "form/no-stamps" and "form/no-stamps" not in plan["dropped"]
        assert all("form/no-stamps" not in take for _, take in plan["decisions"])   # decisions stay facet-specific
    # a query for a part of a figure loads only that part's rules
    assert not lib.assess(L, L.entries["form/no-stamps"], {"element": ["eye"], "size": (12, 8)})["ok"]
    code, out = run(capsys, "--lib", str(root), "query", "--kind", "item", "--size", "16x16", "--colors", "16")
    assert code == 0
    head = out.split("ENTRIES")[0]
    assert "ALWAYS" in head and "explicit request of the user" in head and "form/no-stamps" in head
    assert "form/no-stamps" in out.split("NEXT")[1]
    code, out = run(capsys, "--lib", str(root), "show", "form/no-stamps")
    assert "[always]" in out and "SCOPE every piece" in out and "UNLESS the user explicitly asks for the opposite" in out
    code, _ = run(capsys, "--lib", str(root), "build", "--plugin")
    assert json.loads((root / "index.json").read_text())["entries"]["form/no-stamps"]["always"] is True
    assert "## always" in (root / "INDEX.md").read_text()


def test_check_refuses_an_always_rule_that_is_scoped_or_has_no_check(mini):
    root, an, add = mini
    add("form/scoped", "Vary the size of every cloud lobe by three to one at least.", material=["cloud"], topic=("form",))
    p = root / "entries/form/scoped.md"
    p.write_text(_always(p.read_text()))
    add("form/no-check", "Light the whole mass as one form before any of its parts.", topic=("form",))
    p = root / "entries/form/no-check.md"
    p.write_text(p.read_text().replace("type: rule\n", "type: rule\nalways: true\n"))
    errs, _ = lib.check_library(lib.Library(root))
    assert any("form/scoped" in e and "holds for every piece" in e for e in errs)
    assert any("form/no-check" in e and "needs a check" in e for e in errs)


def test_stale_lists_exactly_entries_from_touched_sheet(mini, capsys):
    root, an, add = mini
    sa, sb = an / "references/a-png/sheet.md", an / "references/b-png/sheet.md"
    add("x/from-a", "Rule taken from sheet a only, with its own words here.", sources=(("references/a-png", sha(sa)),))
    add("x/from-both", "Rule taken from both sheets, merged into one entry here.",
        sources=(("references/a-png", sha(sa)), ("references/b-png", sha(sb))))
    add("x/from-b", "Rule taken from sheet b only, with other words in it.", sources=(("references/b-png", sha(sb)),))
    code, out = run(capsys, "--lib", str(root), "stale")
    assert "stale: 0" in out
    sa.write_text(sa.read_text() + "changed\n")
    code, out = run(capsys, "--lib", str(root), "stale")
    flagged = {line.split()[1].rstrip(":") for line in out.splitlines() if line.startswith("STALE")}
    assert flagged == {"x/from-a", "x/from-both"}


def test_duplicate_rule_text_is_an_error(mini):
    root, an, add = mini
    body = "Place the darkest band one column in from the shadow edge of the form."
    add("a/one", body)
    add("b/two", body)
    errs, _ = lib.check_library(lib.Library(root))
    assert any("duplicated rule text" in e for e in errs)


def test_check_flags_missing_scope_and_caveat(mini):
    root, an, add = mini
    add("a/ok", "A valid rule with enough words to be a real sentence here.")
    p = root / "entries/a/bad.md"
    p.write_text(entry_text("a/bad", "Another rule with enough words to count as text.")
                 .replace("  not_for:\n    - something else\n", "")
                 .replace('from: "crop a.png"', 'from: "M: color.cool_share"'))
    errs, _ = lib.check_library(lib.Library(root))
    assert any("a/bad.md: scope.not_for is empty" in e for e in errs)
    assert any("needs a caveat" in e for e in errs)
    assert not any("a/ok.md" in e for e in errs)


def test_number_basis_is_required(mini):
    root, an, add = mini
    p = root / "entries/a/nobasis.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(entry_text("a/nobasis", "A rule whose number has no basis field at all here.").replace("    basis: measured\n", ""))
    errs, _ = lib.check_library(lib.Library(root))
    assert any("a/nobasis.md" in e and "basis" in e for e in errs)


def test_multi_source_entries_get_the_larger_cap(mini):
    root, an, add = mini
    long_body = "Keep this long rule body " + "with many extra words " * 36 + "to reach the cap."
    add("a/single", long_body)
    add("a/multi", long_body.replace("Keep", "Hold"), sources=(("references/a-png", None), ("references/b-png", None)))
    L = lib.Library(root)
    # check measures the shipped form (no pointers into the analysis folder)
    sizes = {i: lib.tokens(lib.render_entry(L, L.entries[i], shipped=True)) for i in ("a/single", "a/multi")}
    assert all(lib.ENTRY_MAX < s <= lib.MULTI_MAX for s in sizes.values()), sizes
    errs, _ = lib.check_library(L)
    assert any("a/single.md" in e and "cap" in e for e in errs)
    assert not any("a/multi.md" in e and "cap" in e for e in errs)


def test_implicit_style_reports_no_gap(mini, capsys):
    root, an, add = mini
    add("shading/bands", "Offset the bands toward the shadow side of the form.")
    code, out = run(capsys, "--lib", str(root), "query", "--kind", "item", "--style", "modern")
    assert "style=modern" not in out.split("COVERAGE")[1]
    code, out = run(capsys, "--lib", str(root), "query", "--kind", "item", "--style", "1-bit")
    assert "GAP style=1-bit" in out


def test_sections_prints_only_named_sections(mini, capsys):
    root, an, add = mini
    (an / "references/a-png/sheet.md").write_text("## 1. Intake\nskip me\n## 11. Lessons for generation\nkeep me\n")
    code, out = run(capsys, "--lib", str(root), "sections", "references/a-png", "11")
    assert "keep me" in out and "skip me" not in out


def test_check_resolves_part_crops(mini):
    root, an, add = mini
    part = an / "references/a-png/parts/page/crops"
    part.mkdir(parents=True)
    Image.new("RGB", (10, 10)).save(part / "card.png")
    add("a/part", "A rule whose crop lives under a part folder of the sheet.", src="crops/card.png")
    errs, _ = lib.check_library(lib.Library(root))
    assert not any("crop not found" in e for e in errs)


def test_opaque_ids_resolve_through_private_map(mini, capsys):
    root, an, add = mini
    (an / "ref-map.json").write_text(json.dumps({"ref-001": "references/a-png"}))
    sa = an / "references/a-png/sheet.md"
    add("a/opaque", "A rule whose sheet is named only by an opaque id.", sources=(("ref-001", sha(sa)),))
    errs, _ = lib.check_library(lib.Library(root))
    assert not [e for e in errs if "a/opaque" in e]
    code, out = run(capsys, "--lib", str(root), "stale")
    assert "STALE a/opaque" not in out
    code, out = run(capsys, "--lib", str(root), "sections", "ref-001", "1")
    assert code == 0


def test_unmapped_opaque_id_is_an_error(mini):
    root, an, add = mini
    add("a/lost", "A rule whose opaque id is missing from the map.", sources=(("ref-002", None),))
    errs, _ = lib.check_library(lib.Library(root))
    assert any("a/lost" in e and ("not in index.jsonl" in e or "crop not found" in e) for e in errs)


def make_zoom_crop(native: np.ndarray, box, f):
    """Mimic measure_art zoom: nearest upscale, grid lines, rulers 40 px left and 18 px top."""
    x, y, w, h = box
    sub = native[y:y + h, x:x + w]
    big = np.kron(sub[..., :3], np.ones((f, f, 1), dtype=np.uint8))
    big[::f, :, :] //= 2
    big[:, ::f, :] //= 2
    out = np.full((h * f + 18, w * f + 40, 3), 24, dtype=np.uint8)
    out[18:, 40:] = big
    return out


def test_locate_finds_zoom_crop_box():
    rng = np.random.default_rng(3)
    native = np.concatenate([rng.integers(0, 255, (16, 20, 3), dtype=np.uint8),
                             np.full((16, 20, 1), 255, np.uint8)], -1)
    crop = make_zoom_crop(native, (5, 4, 6, 5), 8)
    hit = lib.locate(crop, [("derived/native.png", native)])
    assert hit == ("derived/native.png", 5, 4, 6, 5, 8)


def test_view_writes_zoomed_grid(tmp_path, capsys):
    src = tmp_path / "s.png"
    Image.new("RGBA", (4, 3), (255, 0, 0, 255)).save(src)
    out = tmp_path / "v.png"
    code, text = run(capsys, "view", str(src), "--zoom", "10", "--grid", "--out", str(out))
    assert code == 0 and Image.open(out).size == (40, 30)


# ------------------------------------------------------------------ the real library

REQUESTS = {
    "barrel": ["--kind", "prop", "--view", "isometric", "--size", "32x32", "--colors", "16", "--material", "wood,metal"],
    "knight": ["--kind", "character", "--view", "side", "--size", "32x48", "--motion", "walk", "--style", "modern",
               "--material", "metal,cloth"],
    "forest": ["--kind", "scene", "--size", "240x135", "--material", "foliage,fire,smoke,sky", "--motion", "loop",
               "--light", "dusk"],
}


def test_real_library_passes_check():
    errs, _ = lib.check_library(lib.Library())
    assert errs == []


def test_real_library_always_rules_are_few_and_in_every_plan():
    L = lib.Library(use_overlays=False)
    always = sorted(i for i, e in L.entries.items() if e.get("always"))
    assert 1 <= len(always) <= lib.ALWAYS_MAX
    for name, argv in REQUESTS.items():
        code = lib.main(["--no-overlays", "query", *argv, "--json"])
        assert code == 0
    for q in ({"kind": ["icon"], "colors": 4, "size": (16, 16)}, {"kind": ["scene"], "material": ["water"], "colors": 60, "size": (320, 180)}):
        plan = lib.build_plan(L, q, 12000, 6)
        assert plan["always"] == always and plan["text_tokens"] <= 12000
        assert sum(t for i, t in plan["entries"] if i in always) <= 3200, "the always set stays a small share of a plan"


def test_real_library_ships_no_pointer():
    assert lib.check_shipped(lib.Library(use_overlays=False)) == []


def test_real_library_passes_check_without_the_analysis_folder(tmp_path):
    L = lib.Library(analysis=tmp_path / "none", use_overlays=False)
    assert not L.pointers
    errs, _ = lib.check_library(L)
    assert errs == []


# ------------------------------------------------------------------ shipped form and pointers

SHIPPED = """---
id: shading/shipped
type: rule
title: shipped
scope:
  kind: any
  view: any
  material: any
  colors: [9, 21]
  size: [8, 32]
  not_for:
    - something else
topic: [shading]
numbers:
  - v: "3 px"
    basis: measured
evidence:
  - look: "the thing"
sources: [ref-001]
failure_modes:
  - it breaks
---
Shade the item from the upper left in three clear steps.
"""


def shipped_lib(mini):
    root, an, add = mini
    (an / "ref-map.json").write_text(json.dumps({"ref-001": "references/a-png"}))
    (root / "data/config.yaml").rename(root / "data/config.local.yaml")   # a machine path stays out of the plugin
    f = root / "entries/shading/shipped.md"
    f.parent.mkdir(parents=True)
    f.write_text(SHIPPED)
    return root, an


def test_shipped_entry_works_without_the_analysis_folder(mini, capsys):
    root, an = shipped_lib(mini)
    none = str(root / "no-analysis")
    L = lib.Library(root, Path(none), use_overlays=False)
    assert not L.pointers and L.entries["shading/shipped"]["sources"] == [{"id": "ref-001"}]
    assert lib.check_library(L) == ([], [])
    assert lib.check_shipped(L) == []
    code, out = run(capsys, "--lib", str(root), "--analysis", none, "show", "shading/shipped")
    assert code == 0 and "SEE the thing" in out and "- 3 px\n" in out and "FROM" not in out and "ref-001" not in out
    code, out = run(capsys, "--lib", str(root), "--analysis", none, "query", "--kind", "item", "--size", "16x16",
                    "--colors", "12")
    assert code == 0 and "shading/shipped" in out and "assets/" not in out


def test_pointers_are_merged_from_the_analysis_folder(mini, capsys):
    root, an = shipped_lib(mini)
    sheet = an / "references/a-png/sheet.md"
    rec = {"art": "someone", "sources": [{"id": "ref-001", "sha256": sha(sheet), "sections": [11]}],
           "evidence": [{"sheet": "ref-001", "src": "crops/a.png"}], "numbers": ["crop a.png"]}
    (an / lib.POINTERS).write_text(json.dumps({"entries": {"shading/shipped": rec}}))
    L = lib.Library(root, use_overlays=False)
    e = L.entries["shading/shipped"]
    assert L.pointers and e["art"] == "someone" and e["evidence"][0]["src"] == "crops/a.png"
    assert e["numbers"][0]["from"] == "crop a.png" and e["sources"][0]["sha256"] == sha(sheet)
    assert lib.check_library(L) == ([], [])
    assert lib.check_shipped(L) == []                          # the files on disk still hold no pointer
    out = lib.render_entry(L, e)
    assert "[crop a.png]" in out and "FROM ref-001 (art: someone)" in out
    assert lib.render_entry(L, e, shipped=True) == lib.render_entry(lib.Library(root, root / "none", use_overlays=False),
                                                                    e, shipped=True)
    sheet.write_text("# changed\n")
    code, out = run(capsys, "--lib", str(root), "stale")
    assert "STALE shading/shipped" in out
    # a record that no longer matches its entry is an error, never a silent mismatch
    rec["evidence"] = []
    (an / lib.POINTERS).write_text(json.dumps({"entries": {"shading/shipped": rec, "shading/gone": rec}}))
    errs, _ = lib.check_library(lib.Library(root, use_overlays=False))
    assert any("1 evidence item(s) but 0" in x for x in errs) and any("shading/gone is not an entry" in x for x in errs)


def test_check_public_refuses_pointers_in_the_plugin_folder(mini, capsys):
    root, an, add = mini
    add("shading/inline", "Offset the bands toward the shadow side of the form.")
    errs = lib.check_shipped(lib.Library(root, use_overlays=False))
    assert len(errs) == 2 and "shading/inline.md" in errs[0] and "config.yaml" in errs[1]
    for word in ("art", "sheet", "src", "numbers.from", "sources as mappings"):
        assert word in errs[0]
    code, out = run(capsys, "--lib", str(root), "--no-overlays", "check")
    assert code == 0
    code, out = run(capsys, "--lib", str(root), "--no-overlays", "check", "--public")
    assert code == 1 and "belong in" in out and "analysis_root is a machine path" in out


@pytest.mark.parametrize("name", sorted(REQUESTS))
def test_test_requests_stay_in_budget(name, capsys):
    L = lib.Library()
    args = lib.argparse.Namespace(**{k: None for k in ("kind", "view", "material", "motion", "style", "topic",
                                                       "light", "method", "size", "colors")})
    it = iter(REQUESTS[name])
    for flag in it:
        setattr(args, flag[2:], next(it))
    q = lib.query_from_args(L, args)
    plan = lib.build_plan(L, q, lib.DEFAULT_BUDGET, lib.DEFAULT_IMAGES)
    assert plan["text_tokens"] <= lib.DEFAULT_BUDGET
    assert len(plan["images"]) <= lib.DEFAULT_IMAGES
    assert plan["entries"], "a test request returned no entries"
    if name == "barrel":
        # Phase B batch 1 added isometric sources (gold, crystal): the pilot's isometric gap is closed.
        assert not any("isometric" in g for g in plan["gaps"]), plan["gaps"]


# ------------------------------------------------------------------ overlays (user and project scopes)

def local_entry(scope_dir, rel, body, scope, **kw):
    """Write an overlay entry `local/<rel>` into a scope folder."""
    text = entry_text(f"local/{rel}", body, sources=(("piece/my-bat", None),), src="pieces/bat.png", **kw)
    text = text.replace("failure_modes:", f"origin: {scope}\nprovenance: {{kind: study, piece: bat.png, "
                        "date: 2026-12-04}\nfailure_modes:")
    p = scope_dir / "library" / "entries" / f"{rel}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def test_overlay_precedence_project_over_user_over_plugin(mini, tmp_path, capsys):
    root, an, add = mini
    add("shading/plugin-rule", "Shade the plugin way on every surface of the item.")
    user, proj = tmp_path / "u", tmp_path / "p" / ".pixel-art"
    local_entry(user, "shading/rim", "Rim light the way the user likes it here.", "user")
    local_entry(proj, "shading/rim", "Rim light the way this project needs it here.", "project")
    local_entry(user, "outline/soft", "Soften the outline where it meets the sky.", "user", topic=("outline",))
    L = lib.Library(root, an, overlays={"user": user, "project": proj})
    assert L.entries["local/shading/rim"]["_body"].startswith("Rim light the way this project")
    assert L.entries["local/shading/rim"]["_scope"] == "project"
    assert ("local/shading/rim", "project", "user") in L.shadowed
    assert L.overlay_counts() == {"user": 1, "project": 1}
    assert "shading/plugin-rule" in L.entries
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "--user-dir", str(user),
                    "--project-dir", str(proj), "query", "--kind", "item", "--size", "16x16", "--colors", "12")
    assert code == 0 and "local/shading/rim" in out and "shading/plugin-rule" in out
    assert "local rules: user 1, project 1" in out
    code, out = run(capsys, "--lib", str(root), "--user-dir", str(user), "--project-dir", str(proj),
                    "show", "local/shading/rim")
    assert "this project needs" in out and "local rule, project scope, study 2026-12-04" in out
    errs, _ = lib.check_library(L)
    assert errs == []


def test_overlay_disables_a_plugin_entry(mini, tmp_path, capsys):
    root, an, add = mini
    add("shading/hurt-me", "Band every surface with four steps of concentric light.")
    add("shading/keep-me", "Light every surface of the item from the upper left.")
    proj = tmp_path / "p" / ".pixel-art"
    (proj / "library").mkdir(parents=True)
    (proj / "library/disabled.yaml").write_text(
        "disabled:\n  - id: shading/hurt-me\n    reason: pillow shading on my knight\n    date: 2026-12-04\n"
        "  - id: shading/never-existed\n")
    L = lib.Library(root, an, overlays={"user": None, "project": proj})
    assert "shading/hurt-me" not in L.entries and L.disabled["shading/hurt-me"]["scope"] == "project"
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "--project-dir", str(proj),
                    "query", "--kind", "item", "--size", "16x16", "--colors", "12")
    assert "shading/keep-me" in out and "1. shading/hurt-me" not in out
    assert "disabled: shading/hurt-me (project)" in out
    code, out = run(capsys, "--lib", str(root), "--project-dir", str(proj), "show", "shading/hurt-me")
    assert code == 0 and "DISABLED in the project scope: pillow shading" in out
    _, warns = lib.check_library(L)
    assert any("shading/never-existed" in w for w in warns)


def test_overlay_schema_is_checked(mini, tmp_path):
    root, an, add = mini
    add("local/sneaky", "A plugin entry that pretends to be a local one here.")
    user = tmp_path / "u"
    p = local_entry(user, "shading/no-prov", "A local rule that forgot where it came from.", "user")
    p.write_text(p.read_text().replace("origin: user", "origin: project").replace("provenance: {kind: study, ", "provenance: {"))
    errs, _ = lib.check_library(lib.Library(root, an, overlays={"user": user, "project": None}))
    joined = "\n".join(errs)
    assert "plugin ids may not start with 'local/'" in joined
    assert "origin must be 'user'" in joined and "provenance needs kind" in joined


def test_overlays_survive_a_plugin_update(tmp_path, capsys):
    """Delete and recopy the plugin folder (what an update does): local rules are still returned,
    and nothing a user does writes into the plugin folder."""
    plugin = tmp_path / "cache" / "pixel-art-library"
    ignore = shutil.ignore_patterns("assets", "__pycache__", ".pytest_cache")
    shutil.copytree(LIB_ROOT, plugin, ignore=ignore)
    user = tmp_path / "data"
    local_entry(user, "shading/my-rule", "Keep the cape two steps darker than the armour.", "user",
                kind=("character",), size=(16, 64), colors=(4, 64))
    (user / "library/disabled.yaml").write_text("- id: aa/inner-step-pixel\n  reason: muddy outlines\n  date: 2026-12-04\n")
    before = sorted(p.relative_to(plugin).as_posix() for p in plugin.rglob("*"))
    args = ["--lib", str(plugin), "--user-dir", str(user), "--project-dir", str(tmp_path / "none")]
    q = ["query", "--kind", "character", "--size", "32x32", "--colors", "16", "--budget-tokens", "40000"]
    for _ in range(2):
        code, out = run(capsys, *args, *q)
        assert code == 0 and "local/shading/my-rule" in out and "disabled: aa/inner-step-pixel (user)" in out
        code, out = run(capsys, *args, "build")
        assert (user / "cache/library/index.json").exists()
        idx = json.loads((user / "cache/library/index.json").read_text())
        assert idx["entries"]["local/shading/my-rule"]["origin"] == "user" and "aa/inner-step-pixel" in idx["disabled"]
        assert sorted(p.relative_to(plugin).as_posix() for p in plugin.rglob("*")
                      if "__pycache__" not in p.parts) == before
        errs, warns = lib.check_library(lib.Library(plugin, tmp_path / "no-analysis",  # copy has no assets/
                                                   overlays={"user": user, "project": None}))
        assert errs == [] and any("recipe step 'aa/inner-step-pixel' is disabled" in w for w in warns)
        shutil.rmtree(plugin)
        shutil.copytree(LIB_ROOT, plugin, ignore=ignore)


# ------------------------------------------------------------------ writing your own rules (add, list, disable...)

def candidate(path, rel, body, scope="user", pieces=1, **kw):
    """A candidate entry file as the study flow writes it, outside any scope."""
    text = entry_text(f"local/{rel}", body, sources=(("study/my-sprite", None),), src="pieces/sprite.png", **kw)
    text = text.replace("failure_modes:", f"origin: {scope}\nprovenance: {{kind: study, piece: sprite.png, "
                        f"date: 2026-12-04, pieces: {pieces}}}\nfailure_modes:")
    path.write_text(text)
    return path


def scoped(root, an, user, proj):
    return ["--lib", str(root), "--analysis", str(an), "--user-dir", str(user), "--project-dir", str(proj)]


def test_add_writes_to_the_scope_and_query_returns_it(mini, tmp_path, capsys):
    root, an, add = mini
    add("shading/plugin-rule", "Light every plugin surface from the upper left corner of the item.")
    user, proj = tmp_path / "u", tmp_path / "p" / ".pixel-art"
    c = candidate(tmp_path / "c1.md", "palette/warm-shadow-hue", "Shift shadow hues 20 to 40 degrees toward blue "
                  "on warm materials of small sprites.", topic=("palette",), size=(24, 40), colors=(20, 64))
    plugin_before = sorted(p.as_posix() for p in root.rglob("*"))
    code, out = run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "user")
    assert code == 0 and "added local/palette/warm-shadow-hue" in out
    f = user / "library/entries/palette/warm-shadow-hue.md"
    assert f.is_file() and "origin: user" in f.read_text()
    assert sorted(p.as_posix() for p in root.rglob("*")) == plugin_before      # nothing in the plugin folder
    code, out = run(capsys, *scoped(root, an, user, proj), "query", "--kind", "character", "--size", "32x32",
                    "--colors", "40")
    assert "local/palette/warm-shadow-hue" in out
    code, out = run(capsys, *scoped(root, an, user, proj), "list")
    assert "local/palette/warm-shadow-hue  [user, study 2026-12-04, 1 piece]" in out
    assert "plugin 1, user 1, project 0" in out
    code, out = run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "user")
    assert code == 1                                                             # same id, no --replace


def test_add_refuses_a_near_duplicate_and_overrides_on_request(mini, tmp_path, capsys):
    root, an, add = mini
    body = "Keep the brightest ramp step only on the light source and its nearest rim pixels."
    add("light/plugin-reserve", body, topic=("light",))
    user, proj = tmp_path / "u", tmp_path / "p" / ".pixel-art"
    c = candidate(tmp_path / "c.md", "light/my-reserve", body.replace("nearest", "closest"), scope="project",
                  topic=("light",))
    code, out = run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "project")
    assert code == 1 and "NEAR-DUPLICATE" in out and not proj.exists()
    code, out = run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "project",
                    "--override", "light/plugin-reserve")
    assert code == 0 and "disabled light/plugin-reserve in the project scope" in out
    L = lib.Library(root, an, overlays={"user": user, "project": proj})
    assert "light/plugin-reserve" in L.disabled and "local/light/my-reserve" in L.entries
    assert "overrides light/plugin-reserve in the project scope" in L.entries["local/light/my-reserve"]["conflicts"]
    # a scope that does not overlap is not a duplicate
    c2 = candidate(tmp_path / "c2.md", "light/big-reserve", body, topic=("light",), size=(100, 200))
    code, out = run(capsys, *scoped(root, an, user, proj), "add", str(c2), "--scope", "user", "--dry-run")
    assert code == 0 and "dry run" in out


def test_add_rolls_back_on_schema_errors(mini, tmp_path, capsys):
    root, an, add = mini
    user, proj = tmp_path / "u", tmp_path / "p" / ".pixel-art"
    c = candidate(tmp_path / "bad.md", "shading/bad", "Shade it with numbers that have no basis at all here.")
    c.write_text(c.read_text().replace("    basis: measured\n", "").replace("pieces: 1", "pieces: 0"))
    code, out = run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "user")
    assert code == 1 and "needs basis" in out and "provenance.pieces" in out
    assert not (user / "library/entries/shading/bad.md").exists()
    c.write_text(c.read_text().replace("id: local/shading/bad", "id: shading/bad"))
    code, _ = run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "user")
    assert code == 1


def test_disable_enable_and_remove(mini, tmp_path, capsys):
    root, an, add = mini
    add("outline/plugin-line", "Draw a one pixel dark line around every actor in the frame.", topic=("outline",))
    user, proj = tmp_path / "u", tmp_path / "p" / ".pixel-art"
    args = scoped(root, an, user, proj)
    code, out = run(capsys, *args, "disable", "outline/plugin-line", "--scope", "user", "--reason", "my sprites are lineless")
    assert code == 0 and (user / "library/disabled.yaml").is_file()
    code, out = run(capsys, *args, "list", "--origin", "plugin")
    assert "DISABLED outline/plugin-line  [in user scope" in out and "my sprites are lineless" in out
    code, out = run(capsys, *args, "show", "outline/plugin-line")
    assert "DISABLED in the user scope" in out
    assert lib.main([*args, "enable", "outline/plugin-line", "--scope", "project"]) == 1
    assert "disabled in the user scope" in capsys.readouterr().err
    code, out = run(capsys, *args, "enable", "outline/plugin-line", "--scope", "user")
    assert code == 0 and "outline/plugin-line" in lib.Library(root, an, overlays={"user": user, "project": None}).entries
    c = candidate(tmp_path / "c.md", "outline/no-line", "Leave small sprites lineless and part them by value steps.",
                  topic=("outline",), size=(100, 140))
    assert run(capsys, *args, "add", str(c), "--scope", "user", "--override", "outline/plugin-line")[0] == 0
    code, out = run(capsys, *args, "remove", "local/outline/no-line", "--scope", "user")
    assert code == 0 and "stays disabled in the user scope" in out
    assert not (user / "library/entries/outline").exists()
    assert run(capsys, *args, "remove", "outline/plugin-line", "--scope", "user")[0] == 1   # plugin rules: disable


def test_export_strips_private_fields(mini, tmp_path, capsys):
    root, an, add = mini
    user, proj = tmp_path / "u", tmp_path / "p" / ".pixel-art"
    c = candidate(tmp_path / "c.md", "ramp/four-steps", "Use four steps per material ramp on 32 pixel props.",
                  topic=("ramp",))
    assert run(capsys, *scoped(root, an, user, proj), "add", str(c), "--scope", "user")[0] == 0
    out_dir = tmp_path / "export"
    code, out = run(capsys, *scoped(root, an, user, proj), "export", "--origin", "user", "--out", str(out_dir))
    assert code == 0 and "1 user rules" in out
    text = (out_dir / "ramp/four-steps.md").read_text()
    assert "id: ramp/four-steps" in text and "sprite.png" not in text and "my-sprite" not in text
    assert "origin:" not in text and "kind: study" in text
    assert run(capsys, *scoped(root, an, user, proj), "export", "--origin", "user", "--out", str(root / "entries"))[0] == 1


def test_mine_proposes_rules_behind_rejected_findings(mini, tmp_path, capsys):
    root, an, add = mini
    add("cluster/no-strays", "Remove single pixels that do not belong to any cluster of the piece.", topic=("cluster",))
    works = tmp_path / "works"
    for i, accepted in enumerate((False, False, True, False)):
        r = works / f"piece-{i}" / "rounds"
        r.mkdir(parents=True)
        finding = "F1 rule cluster/no-strays: a lone pixel on the cheek" if i < 3 else "F2 rule none: muddy cape"
        (r / "best.json").write_text(json.dumps({"best": 1, "history": [
            {"round": 2, "vs": 1, "votes": [1, 1], "accepted": accepted,
             "patches": [{"patch": "01-x.txt", "finding": finding}]}]}))
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "--user-dir", str(tmp_path / "u"),
                    "mine", str(works))
    assert code == 0 and "4 work folders" in out
    assert "cluster/no-strays: rejected 2, kept 1" in out and "PROPOSE (plugin) disable" in out
    assert "no rule id: kept 0, rejected 1" in out and not (tmp_path / "u").exists()


def test_local_rules_rank_above_plugin_rules_of_equal_fit(mini, tmp_path, capsys):
    root, an, add = mini
    for i in range(6):
        add(f"shading/plugin-{i}", f"Plugin rule number {i} about shading each surface in its own way {i}.")
    user = tmp_path / "u"
    local_entry(user, "shading/mine", "My own shading rule that the user studied from a piece.", "user")
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "--user-dir", str(user),
                    "--project-dir", str(tmp_path / "none"), "query", "--kind", "item", "--size", "16",
                    "--colors", "12", "--budget-tokens", "400")
    assert "1. local/shading/mine" in out and "local rule (user)" in out
    add("outline/late-decision", "An outline rule the checklist reaches late in the plan.", topic=("outline",))
    local_entry(user, "outline/mine", "My own outline rule from a studied piece of mine.", "user", topic=("outline",))
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "--user-dir", str(user),
                    "--project-dir", str(tmp_path / "none"), "query", "--kind", "item", "--size", "16",
                    "--colors", "12", "--budget-tokens", "500")
    loaded = out.split("over budget")[0]
    assert "local/outline/mine" in loaded and "local/shading/mine" in loaded


def test_query_and_show_without_assets(mini, capsys):
    """Crops do not ship: no broken path is printed, the look: text stands in."""
    root, an, add = mini
    add("shading/a-rule", "Shade the item from the upper left in three clear steps.")
    args = ["--lib", str(root), "--analysis", str(root / "no-analysis")]
    code, out = run(capsys, *args, "query", "--kind", "item", "--size", "16x16", "--colors", "12")
    assert code == 0 and "no image, use the description" in out and "assets/" not in out
    code, out = run(capsys, *args, "show", "shading/a-rule")
    assert code == 0 and "SEE (no image, use the description): the thing" in out


# ------------------------------------------------------------------ ASCII examples

def test_example_letters_rise_with_value_and_mark_background():
    a = np.zeros((6, 6, 4), dtype=np.uint8)
    a[..., :3], a[..., 3] = 200, 255              # light background
    a[2:4, 2:4, :3] = 20                          # dark block
    a[2, 2, :3] = 120                             # mid pixel
    a[0, 0, 3] = 0                                # one transparent pixel
    rows, legend, box = lib.example_from_image(Image.fromarray(a, "RGBA"))
    assert box == (0, 0, 6, 6)
    assert rows[0][0] == "." and rows[2][2:4] == "21" and rows[3][2:4] == "11" and rows[5] == "333333"
    words = {c: w for c, _, w in legend}
    assert "(background)" in words["3"] and words["."] == "transparent"


def test_show_appends_a_stored_example(mini, capsys, tmp_path):
    root, an, add = mini
    add("shading/x", "Shade it.")
    f = tmp_path / "_user_scope" / "library" / "examples" / "shading__x.txt"
    f.parent.mkdir(parents=True)
    f.write_text("EXAMPLE 1x1\n```\n1\n```\n")
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "show", "shading/x")
    assert code == 0 and "EXAMPLE 1x1" in out
    f.unlink()
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "show", "shading/x")
    assert "EXAMPLE" not in out


def rgba(h, w, colour):
    a = np.zeros((h, w, 4), dtype=np.uint8)
    a[..., :3], a[..., 3] = colour, 255
    return a


def test_panels_share_one_legend():
    a, b = rgba(4, 4, 200), rgba(4, 4, 200)
    a[1, 1, :3] = 20                               # dark only in panel 1
    b[2, 2, :3] = (230, 40, 40)                    # red only in panel 2
    panels, legend, box, merged = lib.example_grids([Image.fromarray(a, "RGBA"), Image.fromarray(b, "RGBA")])
    assert len(legend) == 3 and not merged
    bg = panels[0][0][0]
    assert panels[1][0][0] == bg                   # the shared light colour keeps its letter
    assert panels[0][1][1] == "1" and panels[1][2][2] not in (bg, "1")
    b[3, 3, :3] = 201                              # JPEG-like noise next to the background
    _, legend, _, _ = lib.example_grids([Image.fromarray(a, "RGBA"), Image.fromarray(b, "RGBA")])
    assert len(legend) == 4
    _, legend, _, merged = lib.example_grids([Image.fromarray(a, "RGBA"), Image.fromarray(b, "RGBA")],
                                             min_merge=0.02)
    assert len(legend) == 3 and merged


def test_steps_side_by_side_take_one_box_each():
    page = rgba(4, 10, 200)
    page[1, 1, :3] = 20                            # step 1 panel at x 0-4
    page[1, 6, :3] = 20                            # step 2 panel at x 5-9: the same spot...
    page[2, 7, :3] = 90                            # ...plus one new pixel
    im = Image.fromarray(page, "RGBA")
    panels, legend, box, _ = lib.example_grids([im, im], [(0, 0, 5, 4), (5, 0, 5, 4)])
    assert box == [(0, 0, 5, 4), (5, 0, 5, 4)]
    assert lib.diff_rows(panels[0], panels[1]) == ["-", "-", "--2", "-"]
    with pytest.raises(ValueError):
        lib.example_grids([im, im], [(0, 0, 5, 4), (5, 0, 4, 4)])


def test_diff_view_marks_only_changes_and_labels_panels():
    p1 = ["1111", "1221", "1111"]
    p2 = ["1111", "1231", "1113"]
    assert lib.diff_rows(p1, p2) == ["-", "--3", "---3"]
    labels = lib.panel_labels("frame", 2, frames=[3, 5], ms=[80, 120])
    assert labels == ["FRAME 3 (80 ms)", "FRAME 5 (120 ms)"]
    assert lib.panel_labels("step", 2) == ["STEP 1", "STEP 2"]
    assert lib.panel_labels("pair", 2) == ["WRONG", "RIGHT"]
    text = lib.format_example([p1, p2], [("1", 20, "gray"), ("2", 50, "gray"), ("3", 90, "gray")],
                              "rows 2-3, letter 3 appears", labels, diff=True)
    assert "SHOWS: rows 2-3, letter 3 appears" in text and "FRAME 5 (120 ms)\n-\n--3\n---3" in text
    b = lib.example_blocks(text)[0]
    assert b["caption"].startswith("rows 2-3") and len(b["panels"]) == 2 and b["panels"][1] == ["-", "--3", "---3"]


def example_lib(mini, frames=2):
    """A mini library with an opaque source id whose sheet has a native image and frames."""
    root, an, add = mini
    add("shading/x", "Shade it.")
    add("shading/y", "Shade it another way entirely.")
    (an / "ref-map.json").write_text(json.dumps({"ref-001": "references/a-png"}))
    d = an / "references/a-png"
    (d / "derived/frames").mkdir(parents=True)
    base = rgba(10, 10, 180)
    base[4:6, 4:6, :3] = 30
    Image.fromarray(base, "RGBA").save(d / "derived/native.png")
    for k in range(frames):
        f = base.copy()
        f[4 + k, 4, :3] = 250
        Image.fromarray(f, "RGBA").save(d / f"derived/frames/{k:03d}.png")
    rows = [[k, k, 1, k * 100, k, 100 + 20 * k, None, None] for k in range(frames)]
    (d / "metrics.json").write_text(json.dumps({"animation": {"frames": {
        "columns": ["frame", "source_frame", "source_frames", "start_ms", "distinct_id", "hold_ms",
                    "changed_share_vs_previous", "subject_box"], "rows": rows}}}))
    return root, an


def test_write_to_plugin_scope_records_provenance_and_recheck(mini, capsys):
    root, an = example_lib(mini)
    base = ["--lib", str(root), "--analysis", str(an), "example", "shading/x"]
    code, out = run(capsys, *base, "--source", "ref-001", "--image", "derived/frames", "--frames", "0,1",
                    "--kind", "frame", "--diff", "--box", "2,2,6,6", "--caption", "rows 3-4, letter 3 moves down",
                    "--write", "--scope", "plugin")
    assert code == 0 and "FRAME 0 (100 ms)" in out and "FRAME 1 (120 ms)" in out
    f = root / "examples" / "shading__x.txt"
    text = f.read_text()
    assert "SHOWS: rows 3-4" in text and "references" not in text and ".png" not in text
    assert not (root / "examples" / "index.json").exists()     # the record is kept in the analysis folder
    side = json.loads((an / lib.EXAMPLE_POINTERS).read_text())
    rec = side["shading/x"][0]
    assert rec["source"] == "ref-001" and rec["images"] == ["derived/frames"] and rec["frames"] == [0, 1]
    assert rec["box"] == [2, 2, 6, 6] and rec["ms"] == [100, 120] and rec["caption"].startswith("rows 3-4")
    # a second example, appended
    code, _ = run(capsys, *base, "--source", "ref-001", "--image", "derived/native.png", "--box", "3,3,4,4",
                  "--caption", "rows 2-3, the dark block", "--write", "--append", "--scope", "plugin")
    assert code == 0 and f.read_text().count("EXAMPLE ") == 2
    assert len(json.loads((an / lib.EXAMPLE_POINTERS).read_text())["shading/x"]) == 2
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "example", "all", "--check")
    assert code == 0 and "1 re-cut, 0 differ" in out
    f.write_text(text.replace("SHOWS:", "SHOWS: edited"))
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "example", "all", "--check")
    assert code == 1 and "DIFF" in out
    code, out = run(capsys, "--lib", str(root), "--analysis", str(an), "show", "shading/x")
    assert "SHOWS: edited" in out and "derived" not in out


def test_write_needs_a_caption_and_respects_the_token_cap(mini, capsys):
    root, an = example_lib(mini)
    base = ["--lib", str(root), "--analysis", str(an), "example", "shading/x", "--source", "ref-001",
            "--image", "derived/native.png", "--box", "0,0,10,10", "--scope", "plugin", "--write"]
    code, _ = run(capsys, *base)
    assert code == 1 and not (root / "examples" / "shading__x.txt").exists()
    long = "rows 1-10, " + "the dark block sits in the middle " * 6
    for _ in range(4):
        code, _ = run(capsys, *base, "--append", "--caption", long)
    assert code == 1                               # the fourth would pass the per-entry cap
    assert lib.tokens((root / "examples" / "shading__x.txt").read_text()) <= lib.EXAMPLE_TOKENS


def test_example_scope_precedence_project_user_plugin(mini, tmp_path, capsys):
    root, an = example_lib(mini)
    user, proj = tmp_path / "u", tmp_path / "p"
    for d, word in ((root / "examples", "PLUGIN"), (user / "library" / "examples", "USER"),
                    (proj / "library" / "examples", "PROJECT")):
        d.mkdir(parents=True)
        (d / "shading__x.txt").write_text(f"EXAMPLE 1x1 {word}\nSHOWS: row 1\n```\n1\n```\n")
    args = ["--lib", str(root), "--analysis", str(an), "--user-dir", str(user), "--project-dir", str(proj)]
    code, out = run(capsys, *args, "show", "shading/x")
    assert "PROJECT" in out and "USER" not in out and "PLUGIN" not in out
    (proj / "library" / "examples" / "shading__x.txt").unlink()
    code, out = run(capsys, *args, "show", "shading/x")
    assert "USER" in out and "PLUGIN" not in out
    code, _ = run(capsys, *args, "example", "shading/x", "--remove", "--scope", "user")
    code, out = run(capsys, *args, "show", "shading/x")
    assert "PLUGIN" in out


def test_example_from_a_studied_piece_stays_in_the_user_scope(mini, tmp_path, capsys):
    root, an = example_lib(mini)
    user, proj = tmp_path / "u", tmp_path / "p"
    (user / "library" / "pieces").mkdir(parents=True)
    (proj / "library").mkdir(parents=True)
    im = Image.new("RGB", (12, 12), (230, 230, 230))
    im.paste((20, 20, 20), (3, 3, 7, 7))
    im.save(user / "library" / "pieces" / "warm-knight.png")
    args = ["--lib", str(root), "--analysis", str(an), "--user-dir", str(user), "--project-dir", str(proj)]
    base = [*args, "example", "shading/x", "--piece", "warm-knight", "--box", "0,0,10,10",
            "--caption", "rows 4-7, the dark block", "--write"]
    for scope in ("project", "plugin"):
        code, _ = run(capsys, *base, "--scope", scope)
        assert code == 1
    assert not (proj / "library" / "examples").exists() and not (root / "examples" / "shading__x.txt").exists()
    code, _ = run(capsys, *base, "--scope", "user")
    assert code == 0
    ud = user / "library" / "examples"
    rec = json.loads((ud / "index.json").read_text())["shading/x"][0]
    assert rec["source"] == "piece:warm-knight" and rec["images"] == ["warm-knight.png"]
    code, out = run(capsys, *args, "example", "all", "--check")
    assert code == 0 and "1 re-cut, 0 differ" in out
    pd = proj / "library" / "examples"
    pd.mkdir(parents=True)
    shutil.copy(ud / "shading__x.txt", pd / "shading__x.txt")
    shutil.copy(ud / "index.json", pd / "index.json")
    L = lib.Library(root, an, overlays={"user": user, "project": proj})
    errs, _ = lib.check_examples(L)
    assert any("project:examples" in e and "user scope" in e for e in errs)
    assert not any(e.startswith("user:") for e in errs)


def test_check_enforces_what_examples_may_ship(mini, capsys):
    root, an = example_lib(mini)
    code, _ = run(capsys, "--lib", str(root), "--analysis", str(an), "example", "shading/x", "--source", "ref-001",
                  "--image", "derived/native.png", "--box", "3,3,4,4", "--caption", "rows 2-3, the dark block",
                  "--write", "--scope", "plugin")
    assert code == 0
    L = lib.Library(root, an, use_overlays=False)
    assert lib.check_examples(L) == ([], [])
    d = root / "examples"
    good = (d / "shading__x.txt").read_text()
    bad = {
        "shading__nope.txt": (good, "names no plugin entry"),
        "shading__y.txt": (good.replace("SHOWS: rows 2-3, the dark block", "SHOWS: from crops/a.png"), "file path"),
    }
    for name, (text, _) in bad.items():
        (d / name).write_text(text)
    records = an / lib.EXAMPLE_POINTERS
    side = json.loads(records.read_text())
    side["shading/y"] = side["shading/x"]
    records.write_text(json.dumps(side))
    errs, _ = lib.check_examples(lib.Library(root, an, use_overlays=False))
    assert any("shading__nope.txt: names no plugin entry" in e for e in errs)
    assert any("shading__y.txt: holds a file path" in e for e in errs)
    for name in bad:
        (d / name).unlink()
    records.write_text(json.dumps({"shading/x": side["shading/x"]}))
    cases = [
        (good.replace("SHOWS:", "SHOWS: colour #a1b2c3,"), "hex colour"),
        (good.replace("SHOWS: rows 2-3, the dark block\n", ""), "no SHOWS caption"),
        (good.replace("```\n", "```\n" + "1" * 33 + "\n", 1), "over 32 px"),
        (good + ("\n" + good) * 4, "tokens"),
    ]
    for text, msg in cases:
        (d / "shading__x.txt").write_text(text)
        errs, _ = lib.check_examples(lib.Library(root, an, use_overlays=False))
        assert any(msg in e for e in errs), (msg, errs)
    (d / "shading__x.txt").write_text(good)
    records.write_text(json.dumps({"shading/x": [{**side["shading/x"][0], "source": "references/a-png"}]}))
    errs, _ = lib.check_examples(lib.Library(root, an, use_overlays=False))
    assert any("opaque id" in e for e in errs)
    records.write_text(json.dumps({}))
    errs, _ = lib.check_examples(lib.Library(root, an, use_overlays=False))
    assert any("no record" in e for e in errs)
    records.unlink()                                           # an installed plugin: no records to check
    assert lib.check_examples(lib.Library(root, an, use_overlays=False)) == ([], [])


# ------------------------------------------------------------------ parts of a figure

def test_part_rules_are_listed_not_loaded_in_a_figure_query(mini):
    root, an, add = mini
    add("form/eye-lid", "Draw the upper lid as the darkest line.", size=(8, 24), kind=("character",),
        element="eye", style=("anime",), topic=("form",))
    add("shading/face-band", "Keep the face one flat with a band.", size=(40, 200), kind=("character",))
    L = lib.Library(root)
    fig = {"kind": ["character"], "size": (128, 128)}
    a = lib.assess(L, L.entries["form/eye-lid"], fig)
    assert a["ok"] and a["part"] == "eye" and any("--element eye" in n for n in a["notes"])
    plan = lib.build_plan(L, fig, 12000, 0)
    assert plan["parts"] == {"eye": ["form/eye-lid"]}
    assert "form/eye-lid" not in [i for i, _ in plan["entries"]]


def test_element_query_gates_on_the_part_size_and_drops_figure_rules(mini):
    root, an, add = mini
    add("form/eye-lid", "Draw the upper lid as the darkest line.", size=(8, 24), kind=("character",),
        element="eye", topic=("form",))
    add("shading/tiny-figure", "Two tones for a tiny figure.", size=(8, 32), kind=("character",))
    L = lib.Library(root)
    eye = {"kind": ["character"], "element": ["eye"], "size": (14, 9)}
    a = lib.assess(L, L.entries["form/eye-lid"], eye)
    assert a["ok"] and "element=eye" in a["specific"] and not a.get("part")
    assert not lib.assess(L, L.entries["shading/tiny-figure"], eye)["ok"]
    assert not lib.assess(L, L.entries["form/eye-lid"], {**eye, "size": (40, 30)})["ok"]
    assert not lib.assess(L, L.entries["form/eye-lid"], {**eye, "element": ["mouth"]})["ok"]
