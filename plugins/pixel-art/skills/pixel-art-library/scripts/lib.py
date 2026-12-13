#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10", "numpy>=1.26", "pyyaml>=6"]
# ///
"""Query tool of the pixel-art craft library.

Subcommands
  build                      rebuild index.json and INDEX.md (facet guide) from entry front matter
  query [facets] [--budget-tokens N] [--images N]
                             load plan: decisions, ranked entries, method guides, crops, token
                             estimate trimmed to the budget, and coverage gaps. --element eye (with
                             the eye's --size) queries a part of a figure: rules with scope.element
                             are measured on the part; in a whole-figure query they come with a note
  show ID...                 print entries (or methods/<id>) in their compact load form
  view IMAGE [--zoom N --grid --out PATH]
                             nearest-neighbour zoom with a pixel grid, for counting pixels
  check [--public]           schema, scope, duplicated text, size caps; --public also fails when the
                             plugin folder holds a pointer into the analysis folder
  gaps                       facet values with no or thin evidence

Maintenance (these need the analysis folder, which is not part of the plugin)
  stale                      entries whose source sheet changed since extraction (sha256)
  assets                     copy cited crops from the analysis folder into assets/ and cut 1x
                             native crops (box located automatically for measure_art zoom crops)
  trace ID...                for spot checks: each number's digits found in the source sheet
  sections SHEET NAME...     print only some sections of a sheet (extraction): 6 7 9 11 Evidence

Your own rules (user and project scopes; nothing here writes into the plugin folder
except `example --scope plugin`)
  list [--origin O] [--topic T]
                             entries by origin (local = user and project, the default; plugin; all)
                             and the disabled ones
  related FILE               entries of the merged library on the same decision as a candidate
                             entry (shared topic, overlapping scope), with their text similarity
  add FILE --scope S [--override ID] [--dry-run]
                             write a candidate `local/<topic>/<slug>` entry into scope S after the
                             schema and duplicate checks; --override disables ID in S in the same step
  disable ID --scope S --reason TEXT    switch an entry off in scope S (disabled.yaml)
  enable ID --scope S        undo a disable in scope S
  remove ID --scope S        delete a local entry of scope S
  export --origin S --out DIR
                             the scope's local entries as plugin-schema files for review upstream
                             (no `local/` prefix, provenance reduced to kind and date, paths removed)
  mine WORK... [--min N]     rules behind critic findings the pair judge rejected, across work
                             folders; proposes disabling or narrowing (prints commands, writes nothing)
  example ID [--source ref-NNN --image P [--image P | --frames N,N]] [--box x,y,w,h]
          [--kind still|step|frame|pair] [--diff] --caption TEXT [--write [--append] --scope S]
          example ID --remove --scope S;  example ID|all --check
                             an ASCII example of an entry: a small 1x crop as letters by value with a
                             legend (value and hue words) and a SHOWS caption; several images (tutorial
                             steps, animation frames) share one box and one legend, and --diff prints
                             unchanged pixels as '-'. --write stores it in scope S (plugin, user or
                             project; `show` prints the winning one: project, user, plugin) and records
                             where it was cut from (a user or project scope: examples/index.json in
                             that folder; the plugin: the analysis folder); --check re-cuts the stored
                             examples from those records. Only the value-letter text ships in the plugin.

`show` and `query` append one JSON line per call to the user scope's cache/lib-calls.jsonl when
that file exists (create it to start logging).

Overlays. `build`, `query`, `show` and `check` merge three scopes: the plugin's entries (this
folder, read-only at run time), the user scope and the project scope (folders found by
`../pixel-art/scripts/scopes.py`; override with --user-dir / --project-dir, or --no-overlays for
the plugin alone). A scope folder holds `library/entries/<topic>/<slug>.md` (ids `local/<topic>/
<slug>`, the plugin entry schema plus `origin` and `provenance`) and `library/disabled.yaml` (ids
switched off for that scope, each with a reason). For the same id, project beats user beats
plugin. Nothing is written into the plugin folder except by `build --plugin`, `assets`
and `example --scope plugin` (maintainers); the merged index goes to the user scope's cache/library/.

The library root is found from this file's real path. Token estimate: 1 token per 2.3 characters
of text, plus width*height/750 per image.

The analysis folder. A plugin entry ships as the rule, its scope, its numbers and a written `look:`
for each piece of evidence, and names its sources by opaque ids. The pointers behind them (sheet,
crop file, box, hash, where each number was read, the notes of a method guide) are maintenance
data: they live in POINTERS inside the analysis folder, which stays on the maintainer's machine,
and are merged into the entries when that file is found. The folder comes from --analysis, then
$PIXEL_ART_ANALYSIS, then data/config.local.yaml (git-ignored) or data/config.yaml. Without it
every command above the maintenance group works the same.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

LIB = Path(__file__).resolve().parent.parent
CHARS_PER_TOKEN = 2.3
IMG_PX_PER_TOKEN = 750
ENTRY_WARN, ENTRY_MAX = 350, 420          # one source
MULTI_WARN, MULTI_MAX = 400, 450          # two or more distinct sources (merged evidence)
BASIS = ("measured", "target", "guard")
DEFAULT_BUDGET, DEFAULT_IMAGES = 12000, 6
ENTRY_TYPES = ("rule", "anti-pattern", "recipe", "synthesis")
GATES = ("kind", "view", "material", "motion", "style")
GATE_WEIGHT = {"kind": 2, "view": 3, "material": 3, "motion": 3, "style": 1}
STRETCH = 1.5
SHEET_RE = re.compile(r"^((?!briefs/)[\w.\-]+/[\w.\-]+|ref-\d{3})$")   # a sheet folder, or its opaque id
REF_MAP = "ref-map.json"  # opaque id -> sheet folder; lives in the analysis root, never in the repo
POINTERS = "library-pointers.json"            # in the analysis root: what the entries' evidence points at
EXAMPLE_POINTERS = "library-examples.json"    # in the analysis root: where each plugin example was cut
EVIDENCE_POINTER_KEYS = ("sheet", "src", "box", "frame")
METHOD_POINTER_KEYS = ("votes", "sheets")
TEST_RE = re.compile(r"^briefs/[\w.\-]+$")
OVERLAY_PREFIX = "local/"                     # every overlay id starts with it; no plugin id does
OVERLAY_SRC_RE = re.compile(r"^(piece|study|critique|hand)/[\w.\-]+$")
PROVENANCE_KINDS = ("study", "critique", "manual", "import")
SCOPES = ("user", "project")
LOCAL_BOOST = 2.0                             # rank bonus of a local rule that fits the query
LOCAL_FIRST = 4                               # local rules loaded before the plugin's, at most
# An entry with `always: true` is a universal craft rule: it heads every load plan whatever the facets
# (a rule recorded for clouds did not stop a coral of copied spheres), and the budget never drops it.
# Only an explicit request of the user for the opposite sets one aside. The set stays small.
ALWAYS_MAX, ALWAYS_TOKENS = 12, 360           # most always rules in the plugin; rendered cap of one
ALWAYS_UNLESS = ("UNLESS the user explicitly asks for the opposite: do what they ask "
                 "and name this rule in your report")


def _scopes_module():
    """The plugin's shared scope resolver (skills/pixel-art/scripts/scopes.py)."""
    import importlib.util
    path = Path(__file__).resolve().parents[2] / "pixel-art" / "scripts" / "scopes.py"
    spec = importlib.util.spec_from_file_location("pixel_art_scopes", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- loading

def tokens(text: str) -> int:
    return int(round(len(text) / CHARS_PER_TOKEN))


def image_tokens(w: int, h: int) -> int:
    return int(round(w * h / IMG_PX_PER_TOKEN))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_front(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path}: no front matter")
    meta = yaml.safe_load(m.group(1)) or {}
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: front matter is not a mapping")
    return meta, m.group(2).strip()


def _source_ids(meta: dict) -> None:
    """`sources: [id, id]` (how a plugin entry ships) reads as `[{id: ...}, ...]`."""
    if isinstance(meta.get("sources"), list):
        meta["sources"] = [{"id": s} if isinstance(s, str) else s for s in meta["sources"]]


class Library:
    def __init__(self, root: Path = LIB, analysis: Path | None = None,
                 overlays: dict[str, Path | None] | None = None, use_overlays: bool = True):
        """`overlays` maps user / project to their scope folders; default: found by scopes.py."""
        self.root = Path(root).resolve()
        self.vocab = yaml.safe_load((self.root / "data/vocab.yaml").read_text())
        self.checklists = yaml.safe_load((self.root / "data/checklists.yaml").read_text())
        sel = self.root / "methods/selection.yaml"
        self.selection = yaml.safe_load(sel.read_text()) if sel.exists() else {"rows": []}
        self.analysis = analysis or self._analysis_root()
        rm = self.analysis / REF_MAP
        self.refmap: dict[str, str] = json.loads(rm.read_text()) if rm.exists() else {}
        self.errors: list[str] = []
        self.entries = self._load("entries")
        for e in self.entries.values():
            e["_scope"] = "plugin"
        self.methods = self._load("methods")
        self.pointers = self._merge_pointers()
        self.scopes: dict[str, Path | None] = {}
        self.shadowed: list[tuple[str, str, str]] = []      # (id, winning scope, losing scope)
        self.disabled: dict[str, dict] = {}                  # id -> {scope, reason, date, entry}
        self.disabled_unknown: list[tuple[str, str]] = []
        if use_overlays:
            if overlays is None:
                sc = _scopes_module().scope_dirs()
                overlays = {k: sc.get(k) for k in SCOPES}
            self.scopes = {k: (Path(v) if v else None) for k, v in overlays.items()}
            self._load_overlays()
        self.manifest = {}
        mf = self.root / "assets/manifest.json"
        if mf.exists():
            self.manifest = json.loads(mf.read_text())

    def _analysis_root(self) -> Path:
        env = os.environ.get("PIXEL_ART_ANALYSIS")
        if env:
            return Path(env).expanduser().resolve()
        for name in ("config.local.yaml", "config.yaml"):
            f = self.root / "data" / name
            cfg = (yaml.safe_load(f.read_text()) or {}) if f.is_file() else {}
            if cfg.get("analysis_root"):
                return Path(cfg["analysis_root"]).expanduser()
        return self.root / "analysis"            # not set: a folder an installed plugin does not have

    def _merge_pointers(self) -> bool:
        """Join the plugin's entries and method guides with their pointers into the analysis folder
        (POINTERS there), when this machine has them. Lists are matched by position."""
        f = self.analysis / POINTERS
        if not f.is_file():
            return False
        try:
            side = json.loads(f.read_text())
        except ValueError as exc:
            self.errors.append(f"{POINTERS}: {exc}")
            return False
        for eid, p in (side.get("entries") or {}).items():
            e = self.entries.get(eid)
            if e is None:
                self.errors.append(f"{POINTERS}: {eid} is not an entry")
                continue
            for key, into in (("evidence", e.get("evidence") or []), ("numbers", e.get("numbers") or [])):
                extra = p.get(key) or []
                if len(extra) != len(into):
                    self.errors.append(f"{e['_path']}: {len(into)} {key} item(s) but {len(extra)} in {POINTERS}")
                    continue
                for item, more in zip(into, extra):
                    item.update(more if key == "evidence" else ({"from": more} if more else {}))
            if p.get("sources"):
                e["sources"] = p["sources"]
            if p.get("art"):
                e["art"] = p["art"]
        for mid, p in (side.get("methods") or {}).items():
            if mid in self.methods:
                self.methods[mid].update(p)
            else:
                self.errors.append(f"{POINTERS}: {mid} is not a method guide")
        return True

    def _load(self, folder: str) -> dict[str, dict]:
        out = {}
        base = self.root / folder
        if not base.exists():
            return out
        for p in sorted(base.rglob("*.md")):
            if p.name in ("README.md", "INDEX.md"):
                continue
            try:
                meta, body = read_front(p)
            except Exception as exc:  # noqa: BLE001
                self.errors.append(f"{p.relative_to(self.root)}: {exc}")
                continue
            rel = p.relative_to(base).with_suffix("").as_posix()
            meta["_path"] = p.relative_to(self.root).as_posix()
            meta["_rel"] = rel
            meta["_body"] = body
            _source_ids(meta)
            key = meta.get("id", rel) if folder == "entries" else meta.get("id", p.stem)
            out[key] = meta
        return out

    def _load_overlays(self) -> None:
        for scope in SCOPES:
            d = self.scopes.get(scope)
            if not d:
                continue
            base = d / "library" / "entries"
            for p in sorted(base.rglob("*.md")) if base.is_dir() else []:
                try:
                    meta, body = read_front(p)
                except Exception as exc:  # noqa: BLE001
                    self.errors.append(f"{scope}:{p.relative_to(d)}: {exc}")
                    continue
                rel = p.relative_to(base).with_suffix("").as_posix()
                meta.update(_path=f"{scope}:library/entries/{rel}.md", _rel=OVERLAY_PREFIX + rel, _body=body,
                            _scope=scope, _file=str(p))
                _source_ids(meta)
                key = meta.get("id", OVERLAY_PREFIX + rel)
                if key in self.entries:
                    self.shadowed.append((key, scope, self.entries[key]["_scope"]))
                self.entries[key] = meta
        for scope in SCOPES:
            d = self.scopes.get(scope)
            f = d / "library" / "disabled.yaml" if d else None
            if not f or not f.is_file():
                continue
            raw = yaml.safe_load(f.read_text()) or []
            items = raw.get("disabled", []) if isinstance(raw, dict) else raw
            for it in items:
                it = {"id": it} if isinstance(it, str) else dict(it)
                eid = it.get("id")
                if eid in self.entries:
                    self.disabled[eid] = {"scope": scope, "reason": it.get("reason", ""), "date": it.get("date", ""),
                                          "entry": self.entries.pop(eid)}
                elif eid not in self.disabled:
                    self.disabled_unknown.append((scope, str(eid)))

    def overlay_counts(self) -> dict[str, int]:
        out = {s: 0 for s in SCOPES}
        for e in self.entries.values():
            if e.get("_scope") in out:
                out[e["_scope"]] += 1
        return out

    # -- vocabulary
    def canon(self, facet: str, value: str) -> str:
        v = str(value).strip().lower()
        spec = self.vocab.get(facet, {})
        return spec.get("aliases", {}).get(v, v)

    def values(self, facet: str) -> list[str]:
        return list(self.vocab.get(facet, {}).get("values", []))

    # -- paths
    def original(self, sid: str) -> str:
        """The sheet folder behind an opaque id (ref-NNN), or the id itself."""
        return self.refmap.get(sid, sid)

    def sheet_dir(self, sid: str) -> Path:
        return self.analysis / self.original(sid)

    def source_file(self, src: dict) -> Path:
        f = src.get("file")
        if f and f.startswith("skills:"):
            return self.root.parent / f[len("skills:"):]
        if f:
            return self.analysis / f
        return self.sheet_dir(src["id"]) / "sheet.md"

    def resolve_evidence(self, ev: dict) -> Path | None:
        base = self.sheet_dir(ev["sheet"])
        src = ev["src"]
        cands = [base / src]
        name = Path(src).name
        cands.append(base / "crops" / name)
        cands += sorted(base.glob(f"parts/*/crops/{name}"))
        cands += sorted(base.glob(f"parts/*/{src}"))
        for c in cands:
            if c.is_file():
                return c
        return None

    def asset_rel(self, ev: dict) -> str:
        return f"assets/{ev['sheet']}/{ev['src']}"

    def native_rel(self, ev: dict) -> tuple[str, list] | None:
        """The 1x crop beside a cited image and its box, when `assets` has built one."""
        box = ev.get("box") or (self.manifest.get(self.asset_rel(ev)) or {}).get("box")
        if not box:
            return None
        rel = native_name(ev, box)
        return (rel, box) if (self.root / rel).exists() else None


# ---------------------------------------------------------------- rendering

def fmt_range(r) -> str:
    return f"{r[0]}-{r[1]}" if isinstance(r, list) and len(r) == 2 else str(r)


def fmt_list(v) -> str:
    if v in (None, "any", []):
        return "any"
    return ", ".join(v) if isinstance(v, list) else str(v)


def render_entry(lib: Library, e: dict, natives: bool = True, shipped: bool = False) -> str:
    """The load form of an entry. `shipped` prints it as an installed plugin does, without the
    pointers into the analysis folder: the form the size caps and the plugin index measure."""
    local = e.get("_scope") in SCOPES
    shipped = shipped and not local
    s = e.get("scope", {})
    typ = "" if e.get("type", "rule") == "rule" else f" [{e['type']}]"
    if e.get("always"):
        typ += " [always]"
    scope = [f"{fmt_range(s.get('colors'))} colors", f"{fmt_range(s.get('size'))} px",
             f"view {fmt_list(s.get('view'))}", f"material {fmt_list(s.get('material'))}",
             f"kind {fmt_list(s.get('kind'))}"]
    for f in ("motion", "style", "element"):
        if s.get(f) not in (None, "any", []):
            scope.append(f"{f} {fmt_list(s.get(f))}")
    if s.get("element") not in (None, "any", []):
        scope[1] = f"{fmt_range(s.get('size'))} px ({fmt_list(s.get('element'))} size)"
    lines = [f"## {e['id']}{typ}", "SCOPE " + ("every piece: any kind, view, material, size and palette"
                                             if e.get("always") else "; ".join(scope))]
    nf = s.get("not_for") or []
    if nf:
        lines.append("NOT FOR " + "; ".join(nf))
    if e.get("always"):
        lines.append(ALWAYS_UNLESS)
    lines.append("DO " + e.get("_body", "").replace("\n", " "))
    if e.get("type") == "recipe" and e.get("steps"):
        lines.append("STEPS " + " > ".join(e["steps"]))
    if e.get("check"):
        lines.append("CHECK " + e["check"])
    for n in e.get("numbers") or []:
        cav = f" ({n['caveat']})" if n.get("caveat") else ""
        tag = "; ".join(t for t in (None if shipped else n.get("from"),
                                    n.get("basis") if n.get("basis") in ("target", "guard") else None) if t)
        lines.append(f"- {n.get('v')}" + (f" [{tag}]" if tag else "") + cav)
    for ev in e.get("evidence") or []:
        if local:                              # a local rule's image lives in its scope folder, if anywhere
            lines.append(f"SEE {e['_scope']}:{ev.get('src', '')}: {ev.get('look', '')}")
            continue
        if shipped or not ev.get("sheet"):     # no crop on this machine: the description is the evidence
            lines.append(f"SEE {ev.get('look', '')}")
            continue
        nat = lib.native_rel(ev) if natives else None
        extra = f" (1x box {','.join(map(str, nat[1]))})" if nat else ""
        # `natives=False` is the machine-independent form used for the size caps
        where = lib.asset_rel(ev) if not natives or (lib.root / lib.asset_rel(ev)).exists() \
            else "(no image, use the description)"
        lines.append(f"SEE {where}{extra}: {ev.get('look', '')}")
    fm = e.get("failure_modes") or []
    if fm:
        lines.append("FAILS " + " | ".join(fm))
    if e.get("conflicts"):
        lines.append("CONFLICT " + " | ".join(e["conflicts"]))
    srcs = ", ".join(dict.fromkeys(s_["id"] for s_ in e.get("sources") or []))
    if local:
        prov = e.get("provenance") or {}
        note = f"local rule, {e['_scope']} scope, {prov.get('kind', '?')} {prov.get('date', '')}".rstrip()
        lines.append(f"FROM {srcs} ({'art: ' + str(e['art']) + '; ' if e.get('art') else ''}{note})")
    elif e.get("art") and not shipped:
        lines.append(f"FROM {srcs} (art: {e['art']})")
    return "\n".join(lines) + "\n"


def render_method(m: dict, shipped: bool = False) -> str:
    """`shipped`: without the maintenance notes (votes, sheets), as an installed plugin prints it."""
    head = [f"# method {m['id']} ({m.get('status', '?')}): {m.get('title', '')}",
            f"BEST FOR {m.get('best_for', '?')}", f"FAILS FOR {m.get('fails_for', '?')}",
            f"TOOL {m.get('tool', '?')}" + (f" | votes: {m['votes']}" if m.get("votes") and not shipped else "")]
    if m.get("sheets") and not shipped:
        head.append("SHEETS " + ", ".join(m["sheets"]))
    return "\n".join(head) + "\n" + m.get("_body", "") + "\n"


# ---------------------------------------------------------------- query

def parse_size(v: str | None) -> tuple[int, int] | None:
    if not v:
        return None
    nums = [int(x) for x in re.findall(r"\d+", v)]
    if not nums:
        raise SystemExit(f"error: cannot read size {v!r}")
    return (max(nums), min(nums))


def range_fit(val: int | None, rng) -> str:
    if val is None or not isinstance(rng, list) or len(rng) != 2:
        return "n/a"
    lo, hi = rng
    if lo <= val <= hi:
        return "in"
    if lo / STRETCH <= val <= hi * STRETCH:
        return "stretch"
    return "out"


def entry_gate(e: dict, facet: str):
    v = (e.get("scope") or {}).get(facet)
    if v in (None, "any", []):
        return None
    return v if isinstance(v, list) else [v]


def assess(lib: Library, e: dict, q: dict) -> dict:
    """Gate and score one entry against a query. Returns {ok, score, notes, specific}."""
    notes, specific, score = [], [], 0.0
    # In a scene query, a material-specific rule of another kind (a campfire effect, a barrel prop)
    # is an element rule: its kind and size gates refer to the element, not to the canvas.
    element = bool("scene" in (q.get("kind") or []) and entry_gate(e, "kind") and "scene" not in entry_gate(e, "kind")
                   and set(entry_gate(e, "material") or []) & set(q.get("material") or []))
    # A rule measured on a part of a figure (scope.element: an eye) has the part's size in scope.size.
    part, qpart = entry_gate(e, "element"), q.get("element")
    if part and qpart and not set(part) & set(qpart):
        return {"ok": False, "why": f"element {','.join(part)} vs {','.join(qpart)}"}
    if qpart and not part:
        return {"ok": False, "why": f"not a {','.join(qpart)} rule (an element query loads only its part's rules)"}
    part_in_figure = bool(part and not qpart)
    if e.get("always"):                  # every piece, whatever its facets (a part query loads only its part's rules)
        return {"ok": True, "score": 0.0, "notes": ["always"], "specific": [], "part": None}
    if part and qpart:
        score += 3
        specific.append(f"element={','.join(sorted(set(part) & set(qpart)))}")
    for f in GATES:
        ev = entry_gate(e, f)
        qv = q.get(f)
        if f == "kind" and element:
            notes.append(f"element rule ({','.join(ev)}): its size applies to the element")
            continue
        if f == "motion":
            animated = [m for m in (ev or []) if m != "still"]
            if animated and not qv:
                return {"ok": False, "why": f"motion {','.join(animated)} (query is a still)"}
            if qv == ["still"] and animated and "still" not in (ev or []):
                return {"ok": False, "why": f"motion {','.join(animated)} (query is a still)"}
        if ev is None or not qv:
            continue
        hit = set(ev) & set(qv)
        if not hit:
            return {"ok": False, "why": f"{f} {','.join(ev)} vs {','.join(qv)}"}
        score += GATE_WEIGHT[f]
        specific.append(f"{f}={','.join(sorted(hit))}")
    sc = e.get("scope") or {}
    for key, val, label in (("colors", q.get("colors"), "colors"), ("size", (q.get("size") or (None,))[0], "size")):
        if element and key == "size":
            notes[-1] = f"element rule ({','.join(entry_gate(e, 'kind'))}, {fmt_range(sc.get('size'))} px): check its size against the element"
            continue
        if part_in_figure and key == "size":
            notes.append(f"{','.join(part)} rule, {fmt_range(sc.get('size'))} px is the {part[0]}'s size: "
                         f"query it alone with --element {part[0]} --size <its WxH>")
            continue
        fit = range_fit(val, sc.get(key))
        if fit == "out":
            return {"ok": False, "why": f"{label} {fmt_range(sc.get(key))} vs {val}"}
        if fit == "in":
            score += 1
        elif fit == "stretch":
            score -= 1
            notes.append(f"{label} stretched: {val} vs {fmt_range(sc.get(key))}")
    topics = set(e.get("topic") or [])
    if q.get("topic") and topics & set(q["topic"]):
        score += 2
    if q.get("light") and set(e.get("light") or []) & set(q["light"]):
        score += 1
    if q.get("method") and set(e.get("method") or []) & set(q["method"]):
        score += 1
    score += min(1.5, 0.5 * (len(e.get("sources") or []) - 1))
    if e.get("type") == "anti-pattern":
        score += 0.5
    if e.get("type") == "recipe":
        score += 2 if specific else -5
    if element or part_in_figure:
        score -= 0.5
    if e.get("_scope") in SCOPES:
        score += LOCAL_BOOST            # the user's own rules: what they asked the skill to apply
        notes.append(f"local rule ({e['_scope']})")
    return {"ok": True, "score": score, "notes": notes, "specific": specific, "part": part[0] if part_in_figure else None}


def pick_methods(lib: Library, q: dict) -> list[dict]:
    """First matching row of methods/selection.yaml, plus motion overlays."""
    size = (q.get("size") or (None,))[0]
    chosen = None
    for row in lib.selection.get("rows", []):
        w = row.get("when", {})
        if "kind" in w and (not q.get("kind") or not set(q["kind"]) & set(w["kind"])):
            continue
        if "size" in w and (size is None or range_fit(size, w["size"]) != "in"):
            continue
        if "style" in w and (not q.get("style") or not set(q["style"]) & set(w["style"])):
            continue
        if "colors" in w and (q.get("colors") is None or range_fit(q["colors"], w["colors"]) != "in"):
            continue
        chosen = row
        break
    out = []
    if chosen:
        out.append({"id": chosen["primary"], "role": "primary", "why": chosen.get("why", "")})
        for h in chosen.get("hybrids", []):
            out.append({"id": h, "role": "hybrid", "why": ""})
    for ov in lib.selection.get("overlays", []):
        w = ov.get("when", {})
        if "motion" in w and not (set(q.get("motion") or []) & set(w["motion"])):
            continue
        if "material" in w and not (set(q.get("material") or []) & set(w["material"])):
            continue
        if "kind" in w and not (set(q.get("kind") or []) & set(w["kind"])):
            continue
        for mid in ov["add"]:
            if mid not in [m["id"] for m in out]:
                out.append({"id": mid, "role": "overlay", "why": ov.get("why", "")})
    if q.get("method"):
        for mid in q["method"]:
            if mid not in [m["id"] for m in out]:
                out.insert(0, {"id": mid, "role": "requested", "why": ""})
    return out


def neighbours(lib: Library, q: dict, f: str, v: str) -> list[str]:
    """Entries that would fit if the piece had a neighbour value of this facet (adapt with care)."""
    out = []
    for nv in lib.vocab.get(f, {}).get("near", {}).get(v, []):
        q2 = dict(q, **{f: [nv]})
        ids = [eid for eid, e in lib.entries.items() if nv in (entry_gate(e, f) or []) and assess(lib, e, q2)["ok"]]
        if ids:
            out.append(f"{f}={nv}: " + ", ".join(ids[:4]) + (f" (+{len(ids) - 4})" if len(ids) > 4 else ""))
    return out


def coverage(lib: Library, q: dict, ok: dict) -> list[str]:
    """GAP and THIN lines for each requested facet value with little specific evidence."""
    lines = []
    for f in GATES:
        for v in q.get(f) or []:
            if (f == "motion" and v == "still") or v in lib.vocab.get(f, {}).get("implicit", []):
                continue
            spec = [eid for eid, e in lib.entries.items() if v in (entry_gate(e, f) or [])]
            fit = [eid for eid in spec if eid in ok]
            sheets = sorted({s["id"] for eid in fit for s in lib.entries[eid].get("sources") or []
                             if SHEET_RE.match(s["id"])})
            near = neighbours(lib, q, f, v)
            tail = ("; nearest (other scope, adapt): " + "; ".join(near)) if near else ""
            if not fit:
                why = "none in scope" if spec else "no entry"
                lines.append(f"GAP {f}={v}: {why} ({len(spec)} entries name it); general entries only{tail}")
            elif len(fit) < 3 or len(sheets) < 2:
                lines.append(f"THIN {f}={v}: {len(fit)} entries in scope from {len(sheets)} sheet(s) "
                             f"({', '.join(sheets) or 'tests only'}): {', '.join(fit[:5])}{tail}")
    for key, val in (("colors", q.get("colors")), ("size", (q.get("size") or (None,))[0])):
        if val is None:
            continue
        inside = [eid for eid in ok if range_fit(val, (lib.entries[eid].get("scope") or {}).get(key)) == "in"
                  and any(s for s in ok[eid]["specific"])]
        if not inside:
            lines.append(f"THIN {key}={val}: no facet-specific entry has {val} inside its measured range")
    return lines


def build_plan(lib: Library, q: dict, budget: int, max_images: int) -> dict:
    ok, excluded = {}, []
    for eid, e in lib.entries.items():
        a = assess(lib, e, q)
        if a["ok"]:
            ok[eid] = a
        else:
            excluded.append((eid, a["why"]))
    kinds = q.get("kind") or ["default"]
    decisions_spec = lib.checklists.get(kinds[0], lib.checklists["default"])
    # rules measured on a part (an eye) are not loaded in a whole-figure query: they are listed by part
    parts: dict[str, list[str]] = {}
    for i in sorted(ok, key=lambda i: (-ok[i]["score"], i)):
        if ok[i].get("part"):
            parts.setdefault(ok[i]["part"], []).append(i)
    order = sorted((i for i in ok if not ok[i].get("part")), key=lambda i: (-ok[i]["score"], i))
    # always rules head the plan and are never cut; they answer no decision (those are facet-specific)
    always = sorted(i for i in order if lib.entries[i].get("always"))
    order = [i for i in order if i not in always]
    # the user's own rules that fit come next (at most LOCAL_FIRST), so the budget does not cut them
    chosen: list[str] = always + [i for i in order if lib.entries[i].get("_scope") in SCOPES][:LOCAL_FIRST]
    decisions = []
    animated = bool([m for m in (q.get("motion") or []) if m != "still"])
    for d in decisions_spec:
        if d.get("if_motion") and not animated:
            continue
        groups = [(m, [m]) for m in (q.get("material") or [])] if d.get("per_material") else [(None, None)]
        if d.get("per_material") and not groups:
            continue
        for mat, mats in groups:
            cands = [i for i in order if set(lib.entries[i].get("topic") or []) & set(d["topics"])]
            def rank(i, topics=d["topics"]):  # entries whose main topic is the decision's first topic come first
                first = (lib.entries[i].get("topic") or [""])[0]
                return (topics.index(first) if first in topics else 99, -ok[i]["score"], i)
            cands.sort(key=rank)
            if mats:
                cands = [i for i in cands if set(mats) & set(entry_gate(lib.entries[i], "material") or [])]
            take = cands[:2 if mats else d.get("take", 3)]
            name = d["name"] + (f" ({mat})" if mat else "")
            decisions.append((name, take))
            for t in take:
                if t not in chosen:
                    chosen.append(t)
    for i in order:  # fill with facet-specific entries only, never loosely related ones
        if i not in chosen and ok[i]["specific"] and ok[i]["score"] >= 4:
            chosen.append(i)
    methods = []
    for m in pick_methods(lib, q):
        md = lib.methods.get(m["id"])
        m["path"] = md["_path"] if md else f"methods/{m['id']}.md (missing)"
        m["tokens"] = tokens(render_method(md)) if md else 0
        methods.append(m)
    used = 120 + sum(m["tokens"] for m in methods[:2])  # header plus primary and first hybrid
    plan_entries, dropped = [], []
    for i in chosen:
        t = tokens(render_entry(lib, lib.entries[i]))
        if used + t > budget and i not in always:
            dropped.append(i)
            continue
        used += t
        plan_entries.append((i, t))
    kept = {i for i, _ in plan_entries}
    decisions = [(n, [t for t in take if t in kept]) for n, take in decisions]
    images, img_tok = [], 0
    for i, _ in plan_entries:
        if len(images) >= max_images:
            break
        ev = (lib.entries[i].get("evidence") or [None])[0]
        if not ev or not ev.get("sheet"):
            continue
        rel = lib.asset_rel(ev)
        p = lib.root / rel
        if not p.exists():              # crops are optional: the look: text stands in
            continue
        w, h = Image.open(p).size
        if any(im[0] == rel for im in images):
            continue
        images.append((rel, w, h, image_tokens(w, h), i))
        img_tok += image_tokens(w, h)
    return {"ok": ok, "excluded": excluded, "decisions": decisions, "entries": plan_entries, "always": always,
            "dropped": dropped, "parts": parts, "methods": methods, "images": images, "text_tokens": used,
            "image_tokens": img_tok, "gaps": coverage(lib, q, ok)}


def print_plan(lib: Library, q: dict, plan: dict, budget: int, max_images: int) -> None:
    req = " ".join(f"{k}={','.join(map(str, v)) if isinstance(v, (list, tuple)) else v}"
                   for k, v in q.items() if v)
    print(f"LOAD PLAN  (paths relative to {lib.root})")
    print(f"request: {req}")
    print(f"budget: {budget} text tokens, {max_images} images; check each rule's SCOPE against your piece")
    oc = lib.overlay_counts()
    if any(oc.values()) or lib.disabled:
        dis = ", ".join(f"{i} ({d['scope']})" for i, d in sorted(lib.disabled.items())) or "none"
        print(f"local rules: user {oc['user']}, project {oc['project']}; disabled: {dis}")
    print()
    print("DECISIONS")
    for name, take in plan["decisions"]:
        print(f"  {name}: {', '.join(take) if take else 'GAP (decide from general craft; no entry)'}")
    if plan.get("always"):
        print("\nALWAYS  (every piece, whatever its facets. Only an explicit request of the user for the opposite "
              "sets one aside: then do what they ask and name the rule in your report)")
        for i, t in plan["entries"]:
            if i in plan["always"]:
                print(f"   - {i}  [{t} tok]  {lib.entries[i].get('title', '')}")
    print("\nENTRIES  (score, tokens, scope notes)")
    for n, (i, t) in enumerate([x for x in plan["entries"] if x[0] not in plan.get("always", [])], 1):
        a = plan["ok"][i]
        extra = "; ".join(a["specific"] + a["notes"])
        mark = "  +ascii example" if example_file(lib, i) else ""
        print(f"  {n:2}. {i}  [{a['score']:.1f}, {t} tok]  {extra}{mark}")
    if plan["dropped"]:
        print(f"  over budget, not loaded: {', '.join(plan['dropped'])}")
    if plan.get("parts"):
        print("\nPARTS  (rules measured on a part of the figure, not loaded here: query each part alone at its own size)")
        style = f" --style {','.join(q['style'])}" if q.get("style") else ""
        kind = f" --kind {','.join(q['kind'])}" if q.get("kind") else ""
        for part, ids in plan["parts"].items():
            print(f"  {part}: {', '.join(ids)}")
            print(f"    uv run {lib.root}/scripts/lib.py query{kind} --element {part} --size <{part} WxH>{style}")
    print("\nMETHODS  (load the primary; the rest on demand)")
    for m in plan["methods"]:
        print(f"  {m['role']:9} {m['id']:16} {m['path']}  {m['tokens']} tok  {m['why']}")
    print("\nIMAGES  (open at most these; any other crop on demand)")
    for rel, w, h, t, i in plan["images"]:
        print(f"  {rel}  {w}x{h}  ~{t} tok  for {i}")
    if not plan["images"]:
        print("  no image, use the description (each entry's SEE line)")
    print(f"\nTOTAL ~{plan['text_tokens']} text tokens + ~{plan['image_tokens']} image tokens "
          f"({len(plan['images'])} images)")
    print("\nCOVERAGE")
    for g in plan["gaps"] or ["ok: every requested facet has 3+ entries from 2+ sheets"]:
        print("  " + g)
    ex = plan["excluded"]
    scope_ex = [(i, w) for i, w in ex if not w.startswith(("kind", "motion"))] or ex
    print(f"\nEXCLUDED  {len(ex)} entries out of scope; e.g. "
          + "; ".join(f"{i} ({w})" for i, w in scope_ex[:4]))
    ids = " ".join([i for i, _ in plan["entries"]] + [f"methods/{m['id']}" for m in plan["methods"][:1]])
    print(f"\nNEXT  uv run {lib.root}/scripts/lib.py show {ids}")


def query_from_args(lib: Library, a) -> dict:
    def many(facet, raw):
        if not raw:
            return None
        vals = [lib.canon(facet, x) for x in raw.split(",") if x.strip()]
        bad = [v for v in vals if v not in lib.values(facet)]
        if bad:
            raise SystemExit(f"error: unknown {facet} {bad}; known: {', '.join(lib.values(facet))}")
        return vals
    light = many("light", a.light)
    mats = many("material", a.material) or []
    if set(mats) & {"fire", "emissive"} and "emissive" not in (light or []):
        light = (light or []) + ["emissive"]  # a fire or lamp in the piece means an emissive light setup
    return {"kind": many("kind", a.kind), "view": many("view", a.view),
            "material": many("material", a.material), "motion": many("motion", a.motion),
            "style": many("style", a.style), "topic": many("topic", a.topic), "light": light,
            "method": many("method", a.method), "element": many("element", getattr(a, "element", None)),
            "size": parse_size(a.size),
            "colors": int(a.colors) if a.colors else None}


# ---------------------------------------------------------------- check

def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.;:!?])\s+", text)
    out = []
    for p in parts:
        n = re.sub(r"[^a-z0-9 ]+", " ", p.lower())
        n = " ".join(n.split())
        if len(n.split()) >= 8:
            out.append(n)
    return out


def shingles(text: str, k: int = 5) -> set:
    w = re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split()
    return {" ".join(w[i:i + k]) for i in range(max(0, len(w) - k + 1))}


def check_library(lib: Library) -> tuple[list[str], list[str]]:
    errs, warns = list(lib.errors), []
    index_ids = set()
    idx = lib.analysis / "index.jsonl"
    have_analysis = idx.exists()
    if have_analysis:
        for line in idx.read_text().splitlines():
            if line.strip():
                index_ids.add(json.loads(line)["id"])
    V = {f: set(lib.values(f)) for f in ("kind", "view", "material", "motion", "style", "topic", "light", "method", "element")}
    for scope, eid in lib.disabled_unknown:
        warns.append(f"{scope}:library/disabled.yaml: {eid} is not an entry (already removed or misspelt)")
    for eid, e in lib.entries.items():
        where = e["_path"]
        local = e.get("_scope") in SCOPES
        if eid != e["_rel"]:
            errs.append(f"{where}: id {eid!r} does not match its path {e['_rel']!r}")
        if not local and eid.startswith(OVERLAY_PREFIX):
            errs.append(f"{where}: plugin ids may not start with {OVERLAY_PREFIX!r} (reserved for local rules)")
        if local:
            if e.get("origin") != e["_scope"]:
                errs.append(f"{where}: origin must be {e['_scope']!r} (the scope it lives in), not {e.get('origin')!r}")
            prov = e.get("provenance")
            if not isinstance(prov, dict) or not prov.get("piece") or not prov.get("date") \
                    or prov.get("kind") not in PROVENANCE_KINDS:
                errs.append(f"{where}: provenance needs kind ({', '.join(PROVENANCE_KINDS)}), piece and date")
            elif "pieces" in prov and not (isinstance(prov["pieces"], int) and prov["pieces"] >= 1):
                errs.append(f"{where}: provenance.pieces is the number of pieces the rule held on (an integer >= 1)")
        # A plugin entry ships without its pointers into the analysis folder; they are checked
        # where they exist (merged from POINTERS, or written in the file before they are moved there).
        pointed = local or bool(e.get("art")) or any(k in item for item in e.get("evidence") or []
                                                      for k in EVIDENCE_POINTER_KEYS)
        if not local and lib.pointers and not pointed:
            warns.append(f"{where}: no pointers in {POINTERS} (sheet, crop and hash are not checked)")
        for k in ("id", "type", "title", "scope", "topic", "evidence", "sources") + (("art",) if pointed else ()):
            if not e.get(k):
                errs.append(f"{where}: missing {k}")
        if e.get("type") not in ENTRY_TYPES:
            errs.append(f"{where}: type {e.get('type')!r} not in {ENTRY_TYPES}")
        s = e.get("scope") or {}
        for k in ("colors", "size"):
            r = s.get(k)
            if not (isinstance(r, list) and len(r) == 2 and all(isinstance(x, int) for x in r) and r[0] <= r[1]):
                errs.append(f"{where}: scope.{k} must be [min, max] integers")
        for k in ("view", "material", "kind"):
            if k not in s:
                errs.append(f"{where}: scope.{k} missing (use a list or 'any')")
        if not s.get("not_for"):
            errs.append(f"{where}: scope.not_for is empty")
        for f in GATES:
            vals = entry_gate(e, f) or []
            for v in vals:
                if v not in V[f]:
                    errs.append(f"{where}: scope.{f} value {v!r} not in vocabulary")
        for v in entry_gate(e, "element") or []:
            if v not in V.get("element", []):
                errs.append(f"{where}: scope.element value {v!r} not in vocabulary")
        for f in ("topic", "light", "method"):
            for v in e.get(f) or []:
                if v not in V[f]:
                    errs.append(f"{where}: {f} value {v!r} not in vocabulary")
        if e.get("type") in ("rule", "synthesis") and not e.get("numbers"):
            errs.append(f"{where}: a {e.get('type')} needs at least one number")
        for n in e.get("numbers") or []:
            if not n.get("v") or (pointed and not n.get("from")):
                errs.append(f"{where}: every number needs v" + (" and from" if pointed else ""))
            if n.get("basis") not in BASIS:
                errs.append(f"{where}: number {str(n.get('v'))[:40]!r} needs basis: measured, target or guard")
            elif any(k in n.get("from", "") for k in lib.vocab.get("caveat_keys", [])) and not n.get("caveat"):
                errs.append(f"{where}: number from {n['from']!r} needs a caveat (cutoff or denominator, "
                            "a copied target would be unreachable without it)")
        if e.get("type") == "anti-pattern" and not e.get("check"):
            errs.append(f"{where}: an anti-pattern needs a check idea")
        if e.get("always"):
            if e["always"] is not True:
                errs.append(f"{where}: always must be true or absent")
            if any(entry_gate(e, f) for f in GATES + ("element",)):
                errs.append(f"{where}: an always rule holds for every piece: kind, view and material are 'any' "
                            "and it names no motion, style or element")
            if not e.get("check"):
                errs.append(f"{where}: an always rule needs a check (how to see the mistake on any subject)")
            t_always = tokens(render_entry(lib, e, natives=False, shipped=True))
            if t_always > ALWAYS_TOKENS:
                errs.append(f"{where}: {t_always} tokens rendered (an always rule loads in every plan: cap {ALWAYS_TOKENS})")
        if e.get("type") != "recipe" and not e.get("failure_modes"):
            errs.append(f"{where}: failure_modes is empty")
        if e.get("type") == "recipe":
            for st in e.get("steps") or []:
                if st in lib.disabled:
                    warns.append(f"{where}: recipe step {st!r} is disabled in the {lib.disabled[st]['scope']} scope")
                elif st not in lib.entries:
                    errs.append(f"{where}: recipe step {st!r} is not an entry")
        ev = e.get("evidence") or []
        if not 1 <= len(ev) <= 3:
            errs.append(f"{where}: evidence must list 1 to 3 crops")
        for item in ev:
            if not pointed:
                if not item.get("look"):
                    errs.append(f"{where}: evidence items need look")
                continue
            if not all(item.get(k) for k in ("sheet", "src", "look")):
                errs.append(f"{where}: evidence items need sheet, src and look")
                continue
            if "tmp/" in item["src"]:
                errs.append(f"{where}: evidence {item['src']} is in a sheet's scratch tmp/ folder; cite a crop")
            if local:
                f = Path(item["src"]).expanduser()
                f = f if f.is_absolute() else lib.scopes[e["_scope"]] / f
                if not f.exists():
                    warns.append(f"{where}: evidence image {item['src']} not found (the look: text stands in)")
            elif have_analysis and lib.resolve_evidence(item) is None and not (lib.root / lib.asset_rel(item)).exists():
                errs.append(f"{where}: crop not found: {item['sheet']}/{item['src']}")
        for src in e.get("sources") or []:
            sid = src.get("id", "")
            if local and OVERLAY_SRC_RE.match(sid):
                if src.get("sha256") and not re.fullmatch(r"[0-9a-f]{64}", str(src["sha256"])):
                    errs.append(f"{where}: source {sid} sha256 is not a hex digest")
                continue
            if not pointed:
                if not (SHEET_RE.match(sid) or TEST_RE.match(sid)):
                    errs.append(f"{where}: source id {sid!r} is neither a sheet nor briefs/<test>")
                continue
            if not re.fullmatch(r"[0-9a-f]{64}", str(src.get("sha256", ""))):
                errs.append(f"{where}: source {sid} needs a sha256")
            if SHEET_RE.match(sid):
                if have_analysis and lib.original(sid) not in index_ids:
                    errs.append(f"{where}: source {sid} not in index.jsonl")
            elif TEST_RE.match(sid):
                if not src.get("file"):
                    errs.append(f"{where}: test source {sid} needs a file")
            else:
                errs.append(f"{where}: source id {sid!r} is neither a sheet nor briefs/<test>"
                            + (" nor piece|study|critique|hand/<slug>" if local else ""))
            if have_analysis and src.get("file") and not lib.source_file(src).exists():
                errs.append(f"{where}: source file {src['file']} not found")
        body = e.get("_body", "")
        if not body:
            errs.append(f"{where}: empty rule text")
        bad = [k for k in ("failure_modes", "conflicts") if any(not isinstance(x, str) for x in e.get(k) or [])]
        bad += ["scope.not_for"] if any(not isinstance(x, str) for x in s.get("not_for") or []) else []
        if bad:
            errs.append(f"{where}: {', '.join(bad)} must be plain strings (quote text containing ': ')")
            continue
        # deterministic size: the shipped form of a plugin entry; a local rule without 1x-box
        # notes, plus a fixed allowance per evidence item
        t = tokens(render_entry(lib, e, natives=False, shipped=True)
                   + (" (1x box 000,000,00,00)" * len(e.get("evidence") or []) if local else ""))
        multi = len({s_.get("id") for s_ in e.get("sources") or []}) > 1
        warn_at, max_at = (MULTI_WARN, MULTI_MAX) if multi else (ENTRY_WARN, ENTRY_MAX)
        if t > max_at:
            errs.append(f"{where}: {t} tokens rendered (cap {max_at}); split the rule")
        elif t > warn_at:
            warns.append(f"{where}: {t} tokens rendered (target {warn_at})")
    n_always = [i for i, e in lib.entries.items() if e.get("always") and e.get("_scope") not in SCOPES]
    if len(n_always) > ALWAYS_MAX:
        errs.append(f"{len(n_always)} always rules in the plugin (cap {ALWAYS_MAX}: they load in every plan); "
                    "merge two or scope one")
    # one source of truth: no rule sentence in two places
    seen: dict[str, str] = {}
    for eid, e in lib.entries.items():
        for snt in sentences(e.get("_body", "")):
            if snt in seen and seen[snt] != eid:
                errs.append(f"duplicated rule text in {eid} and {seen[snt]}: {snt[:70]}...")
            seen[snt] = eid
    ids = list(lib.entries)
    sh = {i: shingles(lib.entries[i].get("_body", "")) for i in ids}
    for a_i in range(len(ids)):
        for b_i in range(a_i + 1, len(ids)):
            a, b = sh[ids[a_i]], sh[ids[b_i]]
            if a and b and len(a & b) / len(a | b) >= 0.45:
                warns.append(f"near-duplicate rules {ids[a_i]} and {ids[b_i]}: merge them or separate scopes")
    others = [lib.root / "SKILL.md", lib.root / "DESIGN.md"] + [lib.root / m["_path"] for m in lib.methods.values()]
    for p in others:
        if not p.exists():
            continue
        norm = " ".join(re.sub(r"[^a-z0-9 ]+", " ", p.read_text().lower()).split())
        for snt, eid in seen.items():
            if snt in norm:
                errs.append(f"{p.relative_to(lib.root)} copies rule text of {eid}; reference the id instead")
    for mid, m in lib.methods.items():
        where = m["_path"]
        for k in ("id", "title", "status", "tool", "best_for", "fails_for") + (("sheets",) if lib.pointers else ()):
            if not m.get(k):
                errs.append(f"{where}: missing {k}")
        if m.get("status") not in ("backed", "proposal"):
            errs.append(f"{where}: status must be backed or proposal")
        if mid not in V["method"]:
            errs.append(f"{where}: method id {mid!r} not in vocabulary")
        for sid in m.get("sheets") or []:
            if SHEET_RE.match(sid) and have_analysis and lib.original(sid) not in index_ids:
                errs.append(f"{where}: sheet {sid} not in index.jsonl")
        t = tokens(render_method(m))
        if t > 1100:
            warns.append(f"{where}: {t} tokens; method guides should stay under about 1000")
    for row in lib.selection.get("rows", []) + lib.selection.get("overlays", []):
        for mid in [row.get("primary")] + row.get("hybrids", []) + row.get("add", []):
            if mid and mid not in lib.methods:
                errs.append(f"methods/selection.yaml: method {mid!r} has no guide")
    for kind, decs in lib.checklists.items():
        for d in decs:
            for t in d["topics"]:
                if t not in V["topic"]:
                    errs.append(f"data/checklists.yaml: {kind}: topic {t!r} not in vocabulary")
    e2, w2 = check_examples(lib)
    return errs + e2, warns + w2


def check_shipped(lib: Library) -> list[str]:
    """`check --public`: the plugin folder holds no pointer into the analysis folder. Reads the
    files as they are on disk, before POINTERS is merged."""
    errs = []
    for p in sorted((lib.root / "entries").rglob("*.md")):
        try:
            meta, _ = read_front(p)
        except Exception:  # noqa: BLE001  (already reported by the schema check)
            continue
        found = ["art"] if "art" in meta else []
        found += sorted({k for ev in meta.get("evidence") or [] if isinstance(ev, dict)
                         for k in EVIDENCE_POINTER_KEYS if k in ev})
        if any("from" in n for n in meta.get("numbers") or [] if isinstance(n, dict)):
            found.append("numbers.from")
        if any(isinstance(src, dict) for src in meta.get("sources") or []):
            found.append("sources as mappings (ship the ids only)")
        if found:
            errs.append(f"{p.relative_to(lib.root)}: {', '.join(found)} belong in {POINTERS}")
    for p in sorted((lib.root / "methods").glob("*.md")):
        meta, _ = read_front(p)
        found = [k for k in METHOD_POINTER_KEYS if k in meta]
        if found:
            errs.append(f"{p.relative_to(lib.root)}: {', '.join(found)} belong in {POINTERS}")
    for row in lib.selection.get("rows", []) + lib.selection.get("overlays", []):
        if "evidence" in row:
            errs.append(f"methods/selection.yaml: row {row.get('when')}: evidence belongs in {POINTERS}")
    if (lib.root / "examples" / EXAMPLE_SIDECAR).exists():
        errs.append(f"examples/{EXAMPLE_SIDECAR}: plugin examples keep their records in the analysis "
                    f"folder ({EXAMPLE_POINTERS})")
    if (lib.root / "data" / "config.yaml").is_file():
        cfg = yaml.safe_load((lib.root / "data" / "config.yaml").read_text()) or {}
        if cfg.get("analysis_root"):
            errs.append("data/config.yaml: analysis_root is a machine path; set it in data/config.local.yaml")
    return errs


# ---------------------------------------------------------------- assets

def zoom_cells(img: np.ndarray, f: int) -> np.ndarray | None:
    """Cell-center samples of a measure_art zoom crop (rulers: 40 px left, 18 px top)."""
    H, W = img.shape[:2]
    if (W - 40) % f or (H - 18) % f:
        return None
    w, h = (W - 40) // f, (H - 18) // f
    if w < 1 or h < 1:
        return None
    ys = 18 + f * np.arange(h) + f // 2
    xs = 40 + f * np.arange(w) + f // 2
    return img[np.ix_(ys, xs)][..., :3].astype(np.int16)


def locate(crop: np.ndarray, natives: list[tuple[str, np.ndarray]], tol: int = 6):
    """Find where a zoom crop came from. Returns (name, x, y, w, h, factor) or None.

    Cell centers of the crop are matched against each native image: a few anchor cells give
    candidate offsets with whole-array comparisons, then the survivors are verified in full."""
    for f in range(64, 1, -1):
        cells = zoom_cells(crop, f)
        if cells is None:
            continue
        h, w = cells.shape[:2]
        anchors = sorted({(cy, cx) for cy in (0, h // 2, h - 1) for cx in (0, w // 2, w - 1)})
        for name, nat in natives:
            NH, NW = nat.shape[:2]
            if w > NW or h > NH:
                continue
            rgb = nat[..., :3].astype(np.int16)
            opaque = nat[..., 3] >= 128
            ny, nx = NH - h + 1, NW - w + 1
            cand = np.ones((ny, nx), bool)
            for cy, cx in anchors:
                win_rgb = rgb[cy:cy + ny, cx:cx + nx]
                win_op = opaque[cy:cy + ny, cx:cx + nx]
                cand &= (np.abs(win_rgb - cells[cy, cx]).max(-1) <= tol) | ~win_op
                if not cand.any():
                    break
            for y0, x0 in np.argwhere(cand)[:200]:
                op = opaque[y0:y0 + h, x0:x0 + w]
                if op.mean() < 0.2:
                    continue
                diff = np.abs(rgb[y0:y0 + h, x0:x0 + w] - cells).max(-1)
                if (diff[op] <= tol).mean() >= 0.97:
                    return name, int(x0), int(y0), int(w), int(h), f
    return None


def native_candidates(sheet_dir: Path, max_frames: int = 400) -> list[tuple[str, Path]]:
    c = [sheet_dir / "derived/native.png"] + sorted(sheet_dir.glob("parts/*/derived/native.png"))
    frames = sorted(sheet_dir.glob("derived/frames/*.png"))[:max_frames]
    frames += sorted(sheet_dir.glob("parts/*/derived/frames/*.png"))[:max_frames]
    return [(p.relative_to(sheet_dir).as_posix(), p) for p in c + frames if p.exists()]


def native_name(ev: dict, box) -> str:
    x, y, w, h = box
    return f"assets/{ev['sheet']}/native/{Path(ev['src']).stem}@{x}_{y}_{w}_{h}.png"


def one_x_source(ev: dict, src: Path, sheet_dir: Path) -> Path:
    """The 1x image a `box` refers to: the cited image itself when it is 1x, else a frame or native."""
    if "derived/" in ev["src"] or ev["sheet"].startswith("briefs/"):
        return src
    if "frame" in ev:
        return sheet_dir / f"derived/frames/{int(ev['frame']):03d}.png"
    return sheet_dir / "derived/native.png"


def cmd_assets(lib: Library, a) -> int:
    out = lib.root / "assets"
    out.mkdir(exist_ok=True)
    for old in out.iterdir():  # rebuild from scratch, keeping zoom views
        if old.name != "_views":
            shutil.rmtree(old) if old.is_dir() else old.unlink()
    manifest, missing, copied, cut = {}, [], 0, 0
    items = []
    for e in lib.entries.values():
        items += [ev for ev in e.get("evidence") or [] if ev.get("sheet") and e.get("_scope") == "plugin"]
    if not lib.pointers and not items:
        print(f"assets: no {POINTERS} in {lib.analysis}; the crops stay on the machine that has the "
              "analysis folder, and every command works without them", file=sys.stderr)
        return 1
    natives_cache: dict[str, list] = {}
    for ev in items:
        rel = lib.asset_rel(ev)
        src = lib.resolve_evidence(ev)
        if src is None:
            missing.append(f"{ev['sheet']}/{ev['src']}")
            continue
        sheet_dir = lib.sheet_dir(ev["sheet"])
        if rel not in manifest:
            dst = lib.root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
            manifest[rel] = {"source": str(src)}
            if "/derived/" not in "/" + ev["src"] and not ev["sheet"].startswith("briefs/"):
                if ev["sheet"] not in natives_cache:
                    natives_cache[ev["sheet"]] = [(n, np.asarray(Image.open(p).convert("RGBA")))
                                                  for n, p in native_candidates(sheet_dir)]
                hit = locate(np.asarray(Image.open(src).convert("RGBA")), natives_cache[ev["sheet"]])
                if hit:
                    of, x, y, w, h, f = hit
                    nrel = native_name(ev, [x, y, w, h])
                    (lib.root / nrel).parent.mkdir(parents=True, exist_ok=True)
                    Image.open(sheet_dir / of).convert("RGBA").crop((x, y, x + w, y + h)).save(lib.root / nrel)
                    manifest[rel].update({"box": [x, y, w, h], "of": of, "factor": f, "native": nrel})
                    cut += 1
        box = ev.get("box")
        if box:
            base = one_x_source(ev, src, sheet_dir)
            if base.exists():
                x, y, w, h = box
                nrel = native_name(ev, box)
                (lib.root / nrel).parent.mkdir(parents=True, exist_ok=True)
                Image.open(base).convert("RGBA").crop((x, y, x + w, y + h)).save(lib.root / nrel)
                cut += 1
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True))
    print(f"assets: {copied} files copied, {cut} 1x crops cut, {len(missing)} missing")
    for m in missing:
        print(f"  missing: {m}")
    return 1 if missing else 0


# ---------------------------------------------------------------- other commands

def cmd_build(lib: Library, a) -> int:
    if a.plugin:
        if lib.scopes:
            lib = Library(lib.root, lib.analysis, use_overlays=False)
        dest = lib.root
    else:
        dest = _scopes_module().cache_dir() / "library" if lib.scopes.get("user") is None \
            else lib.scopes["user"] / "cache" / "library"
        dest.mkdir(parents=True, exist_ok=True)
    idx = {"entries": {}, "methods": {}, "disabled": {i: {k: v for k, v in d.items() if k != "entry"}
                                                        for i, d in lib.disabled.items()}}
    for eid, e in lib.entries.items():
        idx["entries"][eid] = {
            "type": e.get("type"), "title": e.get("title"), "scope": e.get("scope"),
            "topic": e.get("topic"), "light": e.get("light"), "method": e.get("method"),
            "sources": [s["id"] for s in e.get("sources") or []],
            "tokens": tokens(render_entry(lib, e, shipped=bool(a.plugin))), "path": e["_path"],
            "origin": e.get("_scope", "plugin")}
        if e.get("always"):
            idx["entries"][eid]["always"] = True
    for mid, m in lib.methods.items():
        idx["methods"][mid] = {"title": m.get("title"), "status": m.get("status"), "tool": m.get("tool"),
                               "path": m["_path"], "tokens": tokens(render_method(m, shipped=bool(a.plugin)))}
    if a.plugin:
        del idx["disabled"]
        for v in idx["entries"].values():
            del v["origin"]
    (dest / "index.json").write_text(json.dumps(idx, indent=1, sort_keys=True, default=str) + "\n")
    lines = ["# Library index (generated by `lib.py build`; do not edit)", "",
             f"{len(lib.entries)} entries, {len(lib.methods)} method guides. Facet guides below list entry ids "
             "only; the rule text lives in each entry.", ""]
    ids = sorted(i for i, e in lib.entries.items() if e.get("always"))
    if ids:
        lines += ["## always", f"Loaded in every plan, whatever the facets ({len(ids)}): " + ", ".join(ids), ""]
    for f in GATES + ("topic", "light"):
        lines.append(f"## {f}")
        for v in lib.values(f):
            if f in GATES:
                ids = [i for i, e in lib.entries.items() if v in (entry_gate(e, f) or [])]
            else:
                ids = [i for i, e in lib.entries.items() if v in (e.get(f) or [])]
            if ids:
                lines.append(f"- **{v}** ({len(ids)}): " + ", ".join(sorted(ids)))
        lines.append("")
    lines.append("## methods")
    for mid, m in sorted(lib.methods.items()):
        lines.append(f"- **{mid}** ({m.get('status')}): {m.get('title')} -> `{m['_path']}`")
    if lib.disabled:
        lines += ["", "## disabled locally"] + [f"- {i} ({d['scope']}): {d['reason']}" for i, d in sorted(lib.disabled.items())]
    (dest / "INDEX.md").write_text("\n".join(lines) + "\n")
    oc = lib.overlay_counts()
    print(f"build: {len(lib.entries)} entries (local: user {oc['user']}, project {oc['project']}; "
          f"{len(lib.disabled)} disabled), {len(lib.methods)} methods -> {dest}/index.json, INDEX.md")
    return 0


# ---------------------------------------------------------------- ASCII examples
#
# An example is a value-letter grid of a small 1x crop that demonstrates one entry's technique.
# Files: examples/<id with / as __>.txt in the plugin (shipped), and library/examples/ in the user
# and project scopes (they add or override an entry's example; project beats user beats plugin).
# The record of where an example was cut (source id, image path, box, frames, caption) is kept
# apart from the text a maker reads: index.json beside the files in a user or project scope, and
# EXAMPLE_POINTERS in the analysis folder for the plugin's own examples.

EXAMPLE_CHARS = "123456789abcdefghijkmnopqrstuvwxyz"   # rises with value; no "l" (reads as 1)
EXAMPLE_MAX = 32                                       # longest side of an example panel, px
EXAMPLE_TOKENS = 400                                   # all example text of one entry
EXAMPLE_PANELS = 4                                     # panels of one sequence
EXAMPLE_SIDECAR = "index.json"
EXAMPLE_KINDS = ("still", "step", "frame", "pair")
HUE_WORDS = [(15, "crimson"), (45, "red"), (80, "orange"), (115, "yellow"), (150, "green"), (185, "teal"),
             (225, "cyan"), (280, "blue"), (320, "violet"), (350, "magenta"), (361, "crimson")]
GRID_ROW_RE = re.compile(r"^[1-9a-km-z.\-]+$")
EXAMPLE_PATH_RE = re.compile(r"(?:[\w.\-]+/)+[\w.\-]+\.\w{2,4}\b|~/|/home/|Downloads|"
                             r"\.(?:png|gif|jpe?g|webp|mp4)\b", re.I)
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b")
SOURCE_ID_RE = re.compile(r"^(ref-\d{3}|drawn|piece:[a-z0-9][a-z0-9-]*)$")


def example_name(eid: str) -> str:
    return eid.removesuffix(".md").removeprefix("entries/").replace("/", "__") + ".txt"


def example_dirs(lib: Library) -> list[tuple[str, Path]]:
    """Example folders from the lowest to the highest precedence: plugin, user, project."""
    out = [("plugin", lib.root / "examples")]
    for s in SCOPES:
        d = lib.scopes.get(s)
        if d:
            out.append((s, d / "library" / "examples"))
    return out


def pieces_dir(lib: Library) -> Path:
    """Where a study keeps the 1x copies of the user's studied pieces (private, user scope only)."""
    d = lib.scopes.get("user")
    if not d:
        raise OSError("no user scope folder")
    return d / "library" / "pieces"


def example_file(lib: Library, eid: str, scope: str | None = None) -> Path | None:
    """The example file that wins for an entry (project, user, plugin), or with `scope` the path
    in that scope (existing or not)."""
    eid = eid.removesuffix(".md").removeprefix("entries/")
    if eid.startswith(("methods/", "method:")):
        return None
    dirs = dict(example_dirs(lib))
    if scope:
        return dirs[scope] / example_name(eid) if scope in dirs else None
    for _, d in reversed(example_dirs(lib)):
        f = d / example_name(eid)
        if f.is_file():
            return f
    return None


def example_text(lib: Library, eid: str) -> str:
    f = example_file(lib, eid)
    return f.read_text() if f else ""


def oklab(rgb: np.ndarray) -> np.ndarray:
    c = np.asarray(rgb, dtype=float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(c @ m1.T) @ m2.T


def colour_word(lab) -> str:
    L, a, b = lab
    C, h = float(np.hypot(a, b)), float(np.degrees(np.arctan2(b, a)) % 360)
    if C < 0.03:
        return "gray"
    hue = next(w for lim, w in HUE_WORDS if h < lim)
    if 30 <= h < 95 and L < 0.6 and C < 0.14:
        hue = "brown"
    return ("dull " if C < 0.07 else "") + hue


def _merge_colours(lab: np.ndarray, max_colours: int, min_merge: float = 0.0) -> np.ndarray:
    """Group index per colour: near-identical colours (compressed or scaled sources) are merged
    with a rising OKLab threshold, from `min_merge`, until the groups fit the alphabet."""
    thr, groups = min_merge - 0.01, list(range(len(lab)))
    while len(set(groups)) > max_colours or thr < min_merge:
        thr += 0.01
        reps: list[int] = []
        groups = []
        for i in range(len(lab)):
            j = next((r for r in reps if np.linalg.norm(lab[i] - lab[r]) < thr), None)
            if j is None:
                reps.append(i)
                j = i
            groups.append(j)
    return np.array(groups, dtype=int)


def example_grids(images: list, box=None, size: int = 24, max_colours: int = len(EXAMPLE_CHARS),
                  min_merge: float = 0.0):
    """(panels, legend, box, merged) for one or more 1x images cut with one box and one legend, so a
    letter means the same colour in every panel. Colours rank by OKLab L; transparent is '.'.
    `box` may be a list of boxes of one size, one per image (steps laid out side by side on a page).
    Without a box: the size x size window with the most edges and colours over all panels."""
    arrs = [np.asarray(im.convert("RGBA")) for im in images]
    if box and isinstance(box[0], (list, tuple)):
        if len(box) != len(arrs) or len({tuple(b[2:]) for b in box}) != 1:
            raise ValueError("give one box per panel, all of one size")
        arrs = [a[y:y + h, x:x + w] for a, (x, y, w, h) in zip(arrs, box)]
    elif box:
        x, y, w, h = box
        arrs = [a[y:y + h, x:x + w] for a in arrs]
    if len({a.shape for a in arrs}) != 1:
        raise ValueError("panels differ in size; give one box inside all of them")
    st = np.stack(arrs)
    opaque = st[..., 3] >= 128
    g = np.full(st.shape[:3], -1, dtype=int)
    if opaque.any():
        cols, inv = np.unique(st[..., :3][opaque], axis=0, return_inverse=True)
        lab = oklab(cols)
        groups = _merge_colours(lab, max_colours, min_merge)
        g[opaque] = groups[inv.reshape(-1)]
    else:
        lab, groups = np.zeros((0, 3)), np.zeros(0, dtype=int)
    merged = len(set(groups.tolist())) < len(groups)
    if not box:
        _, H, W = g.shape
        w, h = min(W, size), min(H, size)
        edges = sum((np.diff(p, axis=1, prepend=p[:, :1]) != 0).astype(int) + (np.diff(p, axis=0, prepend=p[:1]) != 0)
                    for p in g)
        best, bx = -1, (0, 0)
        for yy in range(0, H - h + 1, 2):
            for xx in range(0, W - w + 1, 2):
                s = edges[yy:yy + h, xx:xx + w].sum() + 8 * len(np.unique(g[:, yy:yy + h, xx:xx + w]))
                if s > best:
                    best, bx = s, (xx, yy)
        box = (bx[0], bx[1], w, h)
        g = g[:, bx[1]:bx[1] + h, bx[0]:bx[0] + w]
    used = sorted({int(v) for v in np.unique(g) if v >= 0}, key=lambda i: lab[i][0])
    char = {u: EXAMPLE_CHARS[k] for k, u in enumerate(used)}
    panels = [["".join(char.get(int(v), ".") for v in row) for row in p] for p in g]
    first = g[0]
    border = np.concatenate([first[0], first[-1], first[:, 0], first[:, -1]])
    vals, counts = np.unique(border, return_counts=True)
    bg = int(vals[counts.argmax()]) if counts.max() > 0.5 * len(border) and vals[counts.argmax()] >= 0 else None
    legend = [(".", None, "transparent")] if (g < 0).any() else []
    legend += [(char[u], round(lab[u][0] * 100), colour_word(lab[u]) + (" (background)" if u == bg else ""))
               for u in used]
    box = [tuple(int(v) for v in b) for b in box] if isinstance(box[0], (list, tuple)) else tuple(int(v) for v in box)
    return panels, legend, box, merged


def example_from_image(im: Image.Image, box=None, size: int = 24, max_colours: int = len(EXAMPLE_CHARS)):
    """(text rows, legend, box) of one 1x image (see example_grids)."""
    panels, legend, box, _ = example_grids([im], box, size, max_colours)
    return panels[0], legend, box


def diff_rows(prev: list[str], cur: list[str]) -> list[str]:
    """Unchanged pixels as '-', changed ones as their letter; a row ends at its last change."""
    out = []
    for p, c in zip(prev, cur):
        out.append("".join("-" if a == b else b for a, b in zip(p, c)).rstrip("-") or "-")
    return out


def panel_labels(kind: str, n: int, frames: list[int] | None = None, ms: list | None = None,
                 labels: list[str] | None = None) -> list[str]:
    if labels:
        return labels
    if kind == "pair":
        return ["WRONG", "RIGHT"][:n] if n == 2 else [f"PANEL {i + 1}" for i in range(n)]
    if kind == "frame":
        nums = frames or list(range(1, n + 1))
        return [f"FRAME {k}" + (f" ({ms[i]} ms)" if ms and ms[i] else "") for i, k in enumerate(nums)]
    if kind == "step":
        return [f"STEP {i + 1}" for i in range(n)]
    return []


def format_example(panels: list[list[str]], legend, caption: str, labels: list[str] | None = None,
                   diff: bool = False) -> str:
    """One example block: header, SHOWS caption, legend, use line, the panels in one fence."""
    leg = "; ".join(f"{c} {w}" if L is None else f"{c} L{L} {w}" for c, L, w in legend)
    w, h = (len(panels[0][0]) if panels and panels[0] else 0), len(panels[0]) if panels else 0
    n = len(panels)
    head = f"EXAMPLE {w}x{h} px" + (f", {n} panels, one legend" if n > 1 else "")
    head += "; letters rise with L (OKLab 0-100); rows, cols from 1"
    if diff and n > 1:
        head += "; after panel 1, - = unchanged, rows end at their last change"
    body = []
    for i, rows in enumerate(panels):
        if labels and i < len(labels):
            body.append(labels[i])
        body += diff_rows(panels[i - 1], rows) if diff and i > 0 else rows
    return (f"{head}\nSHOWS: {caption.strip()}\nlegend: {leg}\n"
            "USE the pattern at your own size and palette, never these pixels.\n"
            "```\n" + "\n".join(body) + "\n```\n")


def example_blocks(text: str) -> list[dict]:
    """Parse an example file into blocks: {head, caption, panels: [[rows]]}."""
    blocks, cur, in_fence = [], None, False
    for line in text.splitlines():
        if line.startswith("EXAMPLE ") and not in_fence:
            cur = {"head": line, "caption": "", "panels": []}
            blocks.append(cur)
        elif cur is None:
            continue
        elif line.startswith("```"):
            in_fence = not in_fence
            if in_fence:
                cur["panels"].append([])
        elif in_fence:
            if GRID_ROW_RE.match(line):
                cur["panels"][-1].append(line)
            elif cur["panels"][-1]:
                cur["panels"].append([])             # a label line starts the next panel
        elif line.startswith("SHOWS:"):
            cur["caption"] = line[6:].strip()
    for b in blocks:
        b["panels"] = [p for p in b["panels"] if p]
    return blocks


def sidecar_file(lib: Library, d: Path) -> Path:
    """Where the records of the examples in folder `d` live."""
    return lib.analysis / EXAMPLE_POINTERS if d == lib.root / "examples" else d / EXAMPLE_SIDECAR


def check_examples(lib: Library) -> tuple[list[str], list[str]]:
    """Every example names an entry, panels within EXAMPLE_MAX px and EXAMPLE_PANELS, a SHOWS
    caption, no hex colours or file paths, the per-entry token cap; where the records of the
    plugin's examples are on this machine, each example has one, with opaque ids only."""
    errs, warns = [], []
    plugin_ids = {i for i, e in lib.entries.items() if e.get("_scope") == "plugin"} | \
                 {i for i, d in lib.disabled.items() if d["entry"].get("_scope") == "plugin"}
    names = {example_name(i): i for i in list(lib.entries) + list(lib.disabled)}
    folders = {part.lower() for v in lib.refmap.values() for part in Path(v).parts}
    for scope, d in example_dirs(lib):
        if not d.is_dir():
            continue
        side = {}
        sc = sidecar_file(lib, d)
        side_name = f"{scope}:{sc.name}" if scope == "plugin" else f"{scope}:examples/{sc.name}"
        if sc.is_file():
            try:
                side = json.loads(sc.read_text())
            except ValueError as exc:
                errs.append(f"{side_name}: {exc}")
        for f in sorted(d.glob("*.txt")):
            where = f"{scope}:examples/{f.name}"
            eid = names.get(f.name)
            if not eid or (scope == "plugin" and eid not in plugin_ids):
                errs.append(f"{where}: names no {'plugin ' if scope == 'plugin' else ''}entry")
            text = f.read_text()
            t = tokens(text)
            if t > EXAMPLE_TOKENS:
                errs.append(f"{where}: {t} tokens; an entry's examples stay within {EXAMPLE_TOKENS}")
            if HEX_RE.search(text):
                errs.append(f"{where}: holds a hex colour value")
            if EXAMPLE_PATH_RE.search(text):
                errs.append(f"{where}: holds a file path ({EXAMPLE_PATH_RE.search(text).group(0)})")
            blocks = example_blocks(text)
            if not blocks:
                errs.append(f"{where}: no EXAMPLE block")
            for k, b in enumerate(blocks, 1):
                if not b["caption"]:
                    errs.append(f"{where}: example {k} has no SHOWS caption")
                if len(b["panels"]) > EXAMPLE_PANELS:
                    errs.append(f"{where}: example {k} has {len(b['panels'])} panels (at most {EXAMPLE_PANELS})")
                for p in b["panels"]:
                    if len(p) > EXAMPLE_MAX or max(map(len, p)) > EXAMPLE_MAX:
                        errs.append(f"{where}: example {k} has a panel over {EXAMPLE_MAX} px")
                        break
            if scope == "plugin" and sc.is_file():
                recs = side.get(eid or "", [])
                if not recs:
                    errs.append(f"{where}: no record in {sc.name}")
                elif len(recs) != len(blocks):
                    errs.append(f"{where}: {len(blocks)} example(s) but {len(recs)} record(s) in {sc.name}")
        for eid, recs in side.items():
            if not (d / example_name(eid)).is_file():
                errs.append(f"{side_name}: {eid} has no example file")
            for r in recs:
                if not SOURCE_ID_RE.match(str(r.get("source", ""))):
                    errs.append(f"{side_name}: {eid}: source must be an opaque id")
                elif str(r["source"]).startswith("piece:") and scope != "user":
                    errs.append(f"{side_name}: {eid}: an example cut from a studied "
                                "piece stays in the user scope (DESIGN.md, No copies)")
                for img in r.get("images") or []:
                    parts = {p.lower() for p in Path(img).parts}
                    if Path(img).is_absolute() or ".." in parts or parts & folders:
                        errs.append(f"{side_name}: {eid}: image path must be "
                                    "relative to the sheet folder and must not name it")
    return errs, warns


def _frame_ms(frames_dir: Path, nums: list[int]) -> list:
    """Hold of each frame in ms from the metrics.json beside derived/ (analysis output)."""
    mf = frames_dir.parent.parent / "metrics.json"
    try:
        an = json.loads(mf.read_text())["animation"]["frames"]
        col = an["columns"].index("hold_ms")
        rows = {r[0]: r[col] for r in an["rows"]}
        return [rows.get(n) for n in nums]
    except (OSError, ValueError, KeyError, TypeError):
        return [None] * len(nums)


def example_sources(lib: Library, rec: dict) -> list[Path]:
    """1x image paths of a sidecar record (source id + images relative to the sheet folder; a studied
    piece's 1x copy lives in the user scope's library/pieces)."""
    if str(rec["source"]).startswith("piece:"):
        return [pieces_dir(lib) / p for p in rec["images"]]
    base = lib.sheet_dir(rec["source"])
    imgs = rec["images"]
    if rec.get("frames") is not None:
        return [base / imgs[0] / f"{int(n):03d}.png" for n in rec["frames"]]
    if rec.get("boxes") and len(imgs) == 1:
        return [base / imgs[0]] * len(rec["boxes"])
    return [base / p for p in imgs]


def render_record(lib: Library, rec: dict) -> tuple[str, bool]:
    """(example block, colours merged) for a sidecar record."""
    ims = [Image.open(p) for p in example_sources(lib, rec)]
    panels, legend, _, merged = example_grids(ims, rec.get("boxes") or rec.get("box"), min_merge=rec.get("merge", 0.0))
    labels = panel_labels(rec.get("kind", "still"), len(panels), rec.get("frames"), rec.get("ms"),
                          rec.get("labels"))
    return format_example(panels, legend, rec["caption"], labels, rec.get("diff", False)), merged


def _sidecar(lib: Library, d: Path) -> dict:
    f = sidecar_file(lib, d)
    return json.loads(f.read_text()) if f.is_file() else {}


def _write_sidecar(lib: Library, d: Path, side: dict) -> None:
    """One record per line, entries sorted, so a diff shows exactly which example changed."""
    out = sidecar_file(lib, d)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for k, (eid, recs) in enumerate(sorted(side.items())):
        body = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in recs)
        lines.append(f" {json.dumps(eid)}: [\n{body}\n ]" + ("," if k < len(side) - 1 else ""))
    out.write_text("{\n" + "\n".join(lines) + "\n}\n")


def cmd_example(lib: Library, a) -> int:
    e = lib.entries.get(a.id)
    if a.check:
        return _check_example_sources(lib, a.id)
    if not e:
        print(f"error: no entry {a.id}", file=sys.stderr)
        return 1
    scope = a.scope
    f = example_file(lib, a.id, scope)
    if not f:
        print(f"error: no {scope} scope folder", file=sys.stderr)
        return 1
    if a.remove:
        if f.is_file():
            f.unlink()
        side = _sidecar(lib, f.parent)
        if side.pop(a.id, None) is not None:
            _write_sidecar(lib, f.parent, side)
        print(f"removed {scope}:{f.name}")
        return 0
    boxes = [[int(v) for v in b.split(",")] for b in a.box or []]
    box = boxes[0] if len(boxes) == 1 else None
    frames = [int(v) for v in a.frames.split(",")] if a.frames else None
    rec: dict = {"kind": a.kind}
    if a.source:
        if not SOURCE_ID_RE.match(a.source) or a.source == "drawn":
            print("error: --source takes an opaque id (ref-NNN)", file=sys.stderr)
            return 1
        if not a.image:
            print("error: --source needs --image (paths relative to the sheet folder)", file=sys.stderr)
            return 1
        rec.update(source=a.source, images=a.image)
        if frames:
            rec.update(frames=frames, images=a.image[:1])
    elif a.piece:
        if scope != "user":
            print("error: an example cut from a studied piece goes to the user scope only (--scope user)",
                  file=sys.stderr)
            return 1
        rec.update(source=f"piece:{a.piece}", images=[f"{a.piece}.png"])
        if not SOURCE_ID_RE.match(rec["source"]):
            print("error: --piece takes the piece's slug (lowercase letters, digits, hyphens)", file=sys.stderr)
            return 1
    elif a.image:
        rec.update(source="drawn", images=[Path(p).name for p in a.image])
        paths = [Path(p).expanduser() for p in a.image]
    else:
        evs = e.get("evidence") or []
        if a.ev >= len(evs):
            print(f"error: {a.id} has {len(evs)} evidence item(s)", file=sys.stderr)
            return 1
        ev = evs[a.ev]
        if not ev.get("sheet"):
            print(f"error: {a.id} has no evidence pointer on this machine; give --image (a drawn example) "
                  "or --piece", file=sys.stderr)
            return 1
        m = lib.manifest.get(lib.asset_rel(ev)) or {}
        of = m.get("of") or ("derived/native.png" if ev.get("box") else None)
        nb = ev.get("box") or m.get("box")
        if not of or not nb:
            print(f"error: no 1x source for evidence {a.ev} ({ev.get('src')}); give --source and --image",
                  file=sys.stderr)
            return 1
        rec.update(source=ev["sheet"], images=[of])
        if box:
            box = [nb[0] + box[0], nb[1] + box[1], box[2], box[3]]
        else:
            box = list(nb)
    if rec.get("source") != "drawn":
        paths = example_sources(lib, rec)
    missing = [p for p in paths if not p.is_file()]
    if missing:
        print(f"error: missing image(s): {', '.join(p.name for p in missing)}", file=sys.stderr)
        return 1
    if len(boxes) > 1:
        if len(paths) == 1:
            paths = paths * len(boxes)
        box = boxes
    first = boxes[0] if boxes else box
    if first and max(first[2], first[3]) > EXAMPLE_MAX:
        print(f"error: box larger than {EXAMPLE_MAX} px", file=sys.stderr)
        return 1
    if len(paths) > EXAMPLE_PANELS:
        print(f"error: at most {EXAMPLE_PANELS} panels", file=sys.stderr)
        return 1
    if frames and a.kind == "frame":
        rec["ms"] = [int(v) for v in a.ms.split(",")] if a.ms else _frame_ms(paths[0].parent, frames)
    elif a.ms:
        rec["ms"] = [int(v) for v in a.ms.split(",")]
    ims = [Image.open(p) for p in paths]
    panels, legend, box, merged = example_grids(ims, box, size=a.size, min_merge=a.merge)
    if a.merge:
        rec["merge"] = a.merge
    rec.update({"boxes": [list(b) for b in box]} if len(boxes) > 1 else {"box": list(box)})
    rec.update(diff=a.diff, caption=a.caption or "(caption missing)", date=_today())
    if a.labels:
        rec["labels"] = a.labels.split(",")
    labels = panel_labels(a.kind, len(panels), frames, rec.get("ms"), rec.get("labels"))
    text = format_example(panels, legend, rec["caption"], labels, a.diff)
    old = f.read_text() if a.append and f.is_file() else ""
    full = (old.rstrip("\n") + "\n\n" if old else "") + text
    print(text)
    if merged:
        print("note: near-identical colours were merged to fit the alphabet; compare with the source",
              file=sys.stderr)
    print(f"(~{tokens(text)} tokens; entry total ~{tokens(full)} of {EXAMPLE_TOKENS})", file=sys.stderr)
    if a.write:
        if not a.caption:
            print("error: --write needs --caption (where in the grid the rule shows)", file=sys.stderr)
            return 1
        if tokens(full) > EXAMPLE_TOKENS:
            print(f"error: over {EXAMPLE_TOKENS} tokens for the entry; crop tighter or use --diff",
                  file=sys.stderr)
            return 1
        if scope == "plugin" and not lib.analysis.is_dir():
            print(f"error: the plugin's example records go to the analysis folder ({lib.analysis}), "
                  "which this machine does not have; write to --scope user or project", file=sys.stderr)
            return 1
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(full)
        side = _sidecar(lib, f.parent)
        side[a.id] = (side.get(a.id, []) if old else []) + [rec]
        _write_sidecar(lib, f.parent, side)
        print(f"wrote {scope}:{f.name}", file=sys.stderr)
    return 0


def _check_example_sources(lib: Library, which: str) -> int:
    """Re-cut every sidecar record (one entry, or `all`) and compare with the stored text."""
    bad = n = 0
    for scope, d in example_dirs(lib):
        side = _sidecar(lib, d)
        for eid, recs in side.items():
            if which not in ("all", eid):
                continue
            f = d / example_name(eid)
            try:
                text = "\n".join(render_record(lib, r)[0] for r in recs)
            except (OSError, KeyError, ValueError) as exc:
                print(f"SKIP  {scope}:{eid}: {exc}")
                continue
            n += 1
            if not f.is_file() or f.read_text() != text:
                bad += 1
                print(f"DIFF  {scope}:{eid}: stored text differs from a re-cut of its sources")
    print(f"example --check: {n} re-cut, {bad} differ")
    return 1 if bad else 0


def log_call(lib: Library, cmd: str, **data) -> None:
    """One JSON line per show/query call, only when the user scope's log file already exists."""
    d = lib.scopes.get("user")
    f = d / "cache" / "lib-calls.jsonl" if d else None
    if not f or not f.is_file():
        return
    import time
    rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "cmd": cmd, "cwd": os.getcwd(), **data}
    with f.open("a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")


def cmd_query(lib: Library, a) -> int:
    q = query_from_args(lib, a)
    plan = build_plan(lib, q, a.budget_tokens, a.images)
    log_call(lib, "query", query=q, budget=a.budget_tokens,
             entries=[i for i, _ in plan["entries"]], dropped=plan["dropped"])
    if a.json:
        print(json.dumps({k: v for k, v in plan.items() if k != "ok"}, indent=1, default=str))
    else:
        print_plan(lib, q, plan, a.budget_tokens, a.images)
    return 0


def cmd_show(lib: Library, a) -> int:
    total = 0
    for ident in a.ids:
        ident = ident.removesuffix(".md").removeprefix("entries/")
        if ident.startswith("methods/") or ident.startswith("method:"):
            mid = ident.split("/", 1)[-1].split(":", 1)[-1]
            m = lib.methods.get(mid)
            if not m:
                print(f"error: no method {mid}", file=sys.stderr)
                return 1
            text = render_method(m)
        else:
            e = lib.entries.get(ident)
            if not e and ident in lib.disabled:
                d = lib.disabled[ident]
                print(f"## {ident} DISABLED in the {d['scope']} scope: {d['reason'] or 'no reason given'}\n")
                continue
            if not e:
                print(f"error: no entry {ident}", file=sys.stderr)
                return 1
            text = render_entry(lib, e)
            ex = example_text(lib, ident)
            if ex:
                text += ex
        total += tokens(text)
        print(text)
    log_call(lib, "show", ids=a.ids, examples=[i for i in a.ids if example_file(lib, i)])
    print(f"(~{total} tokens)", file=sys.stderr)
    return 0


def cmd_view(lib: Library, a) -> int:
    p = Path(a.image)
    if not p.is_absolute() and not p.exists():
        p = lib.root / a.image
    im = Image.open(p).convert("RGBA")
    z = a.zoom or max(1, 640 // max(im.size))
    big = im.resize((im.width * z, im.height * z), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (40, 40, 40, 255))
    bg.alpha_composite(big)
    if a.grid and z >= 4:
        d = ImageDraw.Draw(bg, "RGBA")
        for x in range(0, big.width + 1, z):
            d.line([(x, 0), (x, big.height)], fill=(0, 0, 0, 90) if (x // z) % 8 else (255, 60, 60, 160))
        for y in range(0, big.height + 1, z):
            d.line([(0, y), (big.width, y)], fill=(0, 0, 0, 90) if (y // z) % 8 else (255, 60, 60, 160))
    out = Path(a.out) if a.out else _scopes_module().cache_dir() / "views" / f"{p.stem}-z{z}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out)
    print(f"{out}  {big.width}x{big.height}  zoom {z}  ~{image_tokens(big.width, big.height)} tok"
          + ("  grid every px, red every 8" if a.grid and z >= 4 else ""))
    return 0


def cmd_stale(lib: Library, a) -> int:
    n = 0
    items = [(eid, e) for eid, e in lib.entries.items()] + [(f"methods/{k}", m) for k, m in lib.methods.items()]
    for eid, e in items:
        for src in e.get("sources") or []:
            if "sha256" not in src:
                continue
            p = lib.source_file(src)
            if not p.exists():
                print(f"STALE {eid}: {src['id']} missing ({p})")
                n += 1
            elif sha256(p) != src["sha256"]:
                print(f"STALE {eid}: {src['id']} changed since extraction")
                n += 1
    print(f"stale: {n} source references changed or missing")
    return 0


def cmd_check(lib: Library, a) -> int:
    errs, warns = check_library(lib)
    if getattr(a, "public", False):
        errs += check_shipped(lib)
    for w in warns:
        print("WARN  " + w)
    for e in errs:
        print("ERROR " + e)
    print(f"check: {len(lib.entries)} entries, {len(lib.methods)} methods, {len(errs)} errors, {len(warns)} warnings")
    return 1 if errs else 0


def cmd_gaps(lib: Library, a) -> int:
    for f in GATES:
        for v in lib.values(f):
            if v in lib.vocab.get(f, {}).get("implicit", []):
                continue
            ids = [i for i, e in lib.entries.items() if v in (entry_gate(e, f) or [])]
            sheets = {s["id"] for i in ids for s in lib.entries[i].get("sources") or [] if SHEET_RE.match(s["id"])}
            if len(ids) < 3 or len(sheets) < 2:
                state = "NONE" if not ids else "THIN"
                print(f"{state:4} {f}={v}: {len(ids)} entries, {len(sheets)} sheets")
    return 0


def cmd_trace(lib: Library, a) -> int:
    for ident in a.ids:
        e = lib.entries.get(ident)
        if not e:
            print(f"no entry {ident}")
            continue
        texts = {}
        for src in e.get("sources") or []:
            p = lib.source_file(src)
            if p.exists():
                texts[src["id"]] = p.read_text()
            mj = lib.sheet_dir(src["id"]) / "metrics.json"
            if mj.exists():
                texts[src["id"] + ":metrics"] = mj.read_text()
        print(f"== {ident}")
        for n in e.get("numbers") or []:
            toks = re.findall(r"#[0-9a-fA-F]{6}|\d+(?:\.\d+)?", n["v"])
            found = {t: [k for k, tx in texts.items() if t.lower() in tx.lower()] for t in toks}
            miss = [t for t, ks in found.items() if not ks]
            print(f"  {'OK  ' if not miss else 'MISS'} {n['v'][:90]}" + (f"  missing: {miss}" if miss else ""))
        for ev in e.get("evidence") or []:
            if not ev.get("sheet"):
                print(f"  ----  no pointer on this machine: {ev.get('look', '')[:60]}")
                continue
            print(f"  {'OK  ' if lib.resolve_evidence(ev) else 'MISS'} crop {ev['sheet']}/{ev['src']}")
    return 0


def cmd_sections(lib: Library, a) -> int:
    """Print only the named sections of a sheet (for extraction): e.g. 6 7 9 11 Evidence."""
    p = lib.sheet_dir(a.sheet) / "sheet.md"
    text = p.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^(## .*)$", text)
    want = [w.rstrip(".") for w in a.names]
    for i in range(1, len(parts), 2):
        head = parts[i][3:]
        if any(head == w or head.startswith(w + ".") or head.startswith(w + " ") for w in want):
            print(parts[i])
            print(parts[i + 1].strip() + "\n")
    print(f"sha256 {sha256(p)}", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- your own rules (overlays)

DUP_SIMILARITY = 0.5   # word-set Jaccard of two rule texts at or above which a candidate is a near-duplicate
RELATED_SHOWN = 8
_STOP = set("a an the of in on at to and or for with by from is are be as it its this that than then each "
            "every no not one two any all only more less into per".split())
LOCAL_ID_RE = re.compile(r"^local/([a-z0-9][a-z0-9-]*)/([a-z0-9][a-z0-9-]*)$")


def _words(text: str) -> set:
    return {w for w in re.sub(r"[^a-z0-9 ]+", " ", str(text).lower()).split() if w not in _STOP and len(w) > 2}


def similarity(a: str, b: str) -> float:
    A, B = _words(a), _words(b)
    return len(A & B) / len(A | B) if A and B else 0.0


def _ranges_overlap(r1, r2) -> bool:
    if not (isinstance(r1, list) and isinstance(r2, list) and len(r1) == 2 and len(r2) == 2):
        return True
    return r1[0] <= r2[1] and r2[0] <= r1[1]


def related(lib: Library, cand: dict, exclude: str | None = None) -> list[tuple[str, float, str]]:
    """Entries on the same decision as `cand`: a shared topic and an overlapping scope (size, colours,
    kind, view, material). Returns (id, text similarity, origin), most similar first."""
    cs = cand.get("scope") or {}
    topics = set(cand.get("topic") or [])
    text = f"{cand.get('title', '')} {cand.get('_body', '')}"
    out = []
    for eid, e in lib.entries.items():
        if eid == exclude or not topics & set(e.get("topic") or []):
            continue
        s = e.get("scope") or {}
        if not (_ranges_overlap(cs.get("size"), s.get("size")) and _ranges_overlap(cs.get("colors"), s.get("colors"))):
            continue
        if any(entry_gate(cand, f) and entry_gate(e, f) and not set(entry_gate(cand, f)) & set(entry_gate(e, f))
               for f in ("kind", "view", "material")):
            continue
        sim = similarity(text, f"{e.get('title', '')} {e.get('_body', '')}")
        out.append((eid, round(sim, 2), e.get("_scope", "plugin")))
    return sorted(out, key=lambda t: (-t[1], t[0]))


def _write_scope(lib: Library, scope: str) -> Path:
    """The folder a write to `scope` goes to (created if needed). Never the plugin folder."""
    if not lib.scopes:
        raise SystemExit("error: --no-overlays reads the plugin alone; writes need a user or project scope")
    d = lib.scopes.get(scope)
    if d is None:
        sc = _scopes_module()
        d = sc.project_root() / sc.PROJECT_FOLDER if scope == "project" else sc.user_dir()[0]
        print(f"{scope} scope: creating {d}")
    d = Path(d).resolve()
    if d == lib.root or lib.root in d.parents:
        raise SystemExit(f"error: refusing to write inside the plugin folder ({d})")
    lib.scopes[scope] = d
    return d


def _disabled_file(d: Path) -> Path:
    return d / "library" / "disabled.yaml"


def _read_disabled(f: Path) -> list[dict]:
    if not f.is_file():
        return []
    raw = yaml.safe_load(f.read_text()) or []
    items = raw.get("disabled", []) if isinstance(raw, dict) else raw
    return [{"id": it} if isinstance(it, str) else dict(it) for it in items]


def _write_disabled(f: Path, items: list[dict]) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(yaml.safe_dump([{k: str(v) if k == "date" else v for k, v in it.items()} for it in items],
                                sort_keys=False, allow_unicode=True, width=100))


def _today() -> str:
    import datetime
    return datetime.date.today().isoformat()


def _front_text(front: dict, body: str) -> str:
    return "---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=100) + "---\n" + body.strip() + "\n"


def _print_related(rel: list, override: str | None = None) -> None:
    if not rel:
        print("related: none (no entry shares a topic and an overlapping scope)")
        return
    print(f"related: {len(rel)} entries share a topic and an overlapping scope; most similar:")
    for eid, sim, origin in rel[:RELATED_SHOWN]:
        mark = "  NEAR-DUPLICATE" if sim >= DUP_SIMILARITY and eid != override else ""
        print(f"  {sim:.2f}  {eid} ({origin}){mark}")


def cmd_related(lib: Library, a) -> int:
    meta, body = read_front(Path(a.file))
    meta["_body"] = body
    _print_related(related(lib, meta, exclude=meta.get("id")))
    return 0


def cmd_add(lib: Library, a) -> int:
    src = Path(a.file)
    front, body = read_front(src)
    eid = str(front.get("id", ""))
    m = LOCAL_ID_RE.match(eid)
    if not m:
        print(f"error: id {eid!r} must be local/<topic>/<slug> (lower case letters, digits, hyphens)", file=sys.stderr)
        return 1
    if front.get("origin") not in (None, a.scope):
        print(f"error: origin {front['origin']!r} does not match --scope {a.scope}", file=sys.stderr)
        return 1
    front["origin"] = a.scope
    prov = front.get("provenance") or {}
    if isinstance(prov, dict) and prov.get("date") is not None:
        prov["date"] = str(prov["date"])
    cur = lib.entries.get(eid)
    if cur and cur.get("_scope") == a.scope and not a.replace:
        print(f"error: {eid} already exists in the {a.scope} scope; pass --replace to overwrite it", file=sys.stderr)
        return 1
    cand = dict(front, _body=body)
    rel = related(lib, cand, exclude=eid)
    _print_related(rel, a.override)
    if a.override:
        if a.override == eid or a.override not in lib.entries:
            print(f"error: --override {a.override}: not an active entry of the merged library", file=sys.stderr)
            return 1
        print(f"overrides {a.override} ({lib.entries[a.override].get('_scope', 'plugin')}): "
              f"{lib.entries[a.override].get('title', '')}")
    dups = [r for r in rel if r[1] >= DUP_SIMILARITY and r[0] != a.override]
    if dups:
        ids = ", ".join(d[0] for d in dups)
        print(f"refused: near-duplicate of {ids}. Either give the candidate a scope that does not overlap that "
              "rule's (size, colours, kind, view, material), or replace it in this scope: a local rule of this "
              "scope by its own id with --replace, any other rule with --override <id>.", file=sys.stderr)
        return 1
    if a.dry_run:
        print("dry run: nothing written")
        return 0
    d = _write_scope(lib, a.scope)
    dest = d / "library" / "entries" / m.group(1) / f"{m.group(2)}.md"
    dis_f = _disabled_file(d)
    dis_before = dis_f.read_text() if dis_f.is_file() else None
    old = dest.read_text() if dest.is_file() else None
    if a.override:
        conf = list(front.get("conflicts") or [])
        note = f"overrides {a.override} in the {a.scope} scope"
        if note not in conf:
            front["conflicts"] = conf + [note]
        items = [it for it in _read_disabled(dis_f) if it.get("id") != a.override]
        items.append({"id": a.override, "reason": f"overridden by {eid}", "date": _today()})
        _write_disabled(dis_f, items)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(_front_text(front, body))
    errs, warns = check_library(Library(lib.root, lib.analysis, overlays=dict(lib.scopes)))
    where = f"{a.scope}:library/entries/{m.group(1)}/{m.group(2)}.md"
    mine_e = [e for e in errs if where in e or eid in e]
    mine_w = [w for w in warns if where in w or eid in w]
    for w in mine_w:
        print("WARN  " + w)
    if mine_e:
        for e in mine_e:
            print("ERROR " + e)
        if old is None:
            dest.unlink()
        else:
            dest.write_text(old)
        if a.override:
            if dis_before is None:
                dis_f.unlink(missing_ok=True)
            else:
                dis_f.write_text(dis_before)
        print(f"add: refused, {len(mine_e)} schema errors; nothing written", file=sys.stderr)
        return 1
    print(f"added {eid} -> {dest}" + (f"; disabled {a.override} in the {a.scope} scope" if a.override else ""))
    print(f"check: {len(errs)} errors in the merged library ({len(mine_e)} in this entry)")
    return 0


def cmd_list(lib: Library, a) -> int:
    origin = a.origin or "local"
    want = {"local": set(SCOPES), "all": {"plugin", *SCOPES}}.get(origin, {origin})
    n = 0
    for eid, e in sorted(lib.entries.items()):
        sc = e.get("_scope", "plugin")
        if sc not in want or (a.topic and a.topic not in (e.get("topic") or [])):
            continue
        s = e.get("scope") or {}
        tag = sc
        if sc in SCOPES:
            prov = e.get("provenance") or {}
            pieces = prov.get("pieces")
            tag += f", {prov.get('kind', '?')} {prov.get('date', '')}" + (f", {pieces} piece{'s' * (pieces != 1)}" if pieces else "")
        print(f"{eid}  [{tag}]  {fmt_range(s.get('size'))} px, {fmt_range(s.get('colors'))} colours, "
              f"view {fmt_list(s.get('view'))}: {e.get('title', '')}")
        n += 1
    nd = 0
    for eid, d in sorted(lib.disabled.items()):
        if origin in ("plugin", "local", "all") or d["scope"] == origin:
            print(f"DISABLED {eid}  [in {d['scope']} scope, {d.get('date', '')}]  {d.get('reason') or 'no reason given'}")
            nd += 1
    counts = lib.overlay_counts()
    plugin_n = sum(1 for e in lib.entries.values() if e.get("_scope", "plugin") == "plugin")
    print(f"list: {n} shown; plugin {plugin_n}, user {counts['user']}, project {counts['project']}, disabled {len(lib.disabled)}")
    for scope in SCOPES:
        print(f"  {scope} scope: {lib.scopes.get(scope) or 'none'}")
    return 0


def cmd_disable(lib: Library, a) -> int:
    if a.id not in lib.entries:
        where = lib.disabled.get(a.id)
        msg = f"already disabled in the {where['scope']} scope" if where else "no such entry"
        print(f"error: {a.id}: {msg}", file=sys.stderr)
        return 0 if where and where["scope"] == a.scope else 1
    e = lib.entries[a.id]
    if e.get("_scope") == a.scope:
        print(f"note: {a.id} is a local rule of the {a.scope} scope; `remove` deletes it instead")
    d = _write_scope(lib, a.scope)
    f = _disabled_file(d)
    items = [it for it in _read_disabled(f) if it.get("id") != a.id]
    items.append({"id": a.id, "reason": a.reason, "date": _today()})
    _write_disabled(f, items)
    print(f"disabled {a.id} ({e.get('_scope', 'plugin')}) in the {a.scope} scope -> {f}")
    return 0


def cmd_enable(lib: Library, a) -> int:
    d = lib.scopes.get(a.scope)
    f = _disabled_file(d) if d else None
    items = _read_disabled(f) if f else []
    keep = [it for it in items if it.get("id") != a.id]
    if len(keep) == len(items):
        where = lib.disabled.get(a.id)
        hint = f"; it is disabled in the {where['scope']} scope" if where else ""
        print(f"error: {a.id} is not disabled in the {a.scope} scope{hint}", file=sys.stderr)
        return 1
    _write_disabled(f, keep)
    print(f"enabled {a.id} in the {a.scope} scope")
    return 0


def cmd_remove(lib: Library, a) -> int:
    m = LOCAL_ID_RE.match(a.id)
    d = lib.scopes.get(a.scope)
    if not m:
        print(f"error: {a.id}: only local/<topic>/<slug> rules can be removed; disable a plugin rule instead",
              file=sys.stderr)
        return 1
    f = d / "library" / "entries" / m.group(1) / f"{m.group(2)}.md" if d else None
    if not f or not f.is_file():
        print(f"error: {a.id} is not a rule of the {a.scope} scope ({d or 'no such scope'})", file=sys.stderr)
        return 1
    meta, _ = read_front(f)
    f.unlink()
    for parent in (f.parent, f.parent.parent):
        if parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
    print(f"removed {a.id} from the {a.scope} scope ({f})")
    for c in meta.get("conflicts") or []:
        mo = re.match(r"overrides (\S+)", str(c))
        if mo:
            print(f"note: {mo.group(1)} stays disabled in the {a.scope} scope (this rule overrode it); "
                  f"restore it with: lib.py enable {mo.group(1)} --scope {a.scope}")
    for eid, e in lib.entries.items():
        if a.id in (e.get("steps") or []):
            print(f"warning: recipe {eid} lists {a.id} as a step")
    return 0


def cmd_export(lib: Library, a) -> int:
    out = Path(a.out).expanduser().resolve()
    if out == lib.root or lib.root in out.parents:
        print("error: export writes for review outside the plugin folder; a maintainer moves reviewed files in",
              file=sys.stderr)
        return 1
    n = 0
    for eid, e in sorted(lib.entries.items()):
        if e.get("_scope") != a.origin:
            continue
        front = {k: v for k, v in e.items() if not k.startswith("_") and k not in ("origin", "provenance")}
        front["id"] = eid[len(OVERLAY_PREFIX):]
        prov = e.get("provenance") or {}
        front["provenance"] = {k: (str(prov[k]) if k == "date" else prov[k]) for k in ("kind", "date", "pieces") if k in prov}
        front["evidence"] = [{"sheet": "TODO", "src": "TODO", "look": ev.get("look", "")} for ev in e.get("evidence") or []]
        front["sources"] = [{"id": f"TODO-{i + 1}", "was": str(s.get("id", "")).split("/")[0]}
                            for i, s in enumerate(e.get("sources") or [])]
        front["conflicts"] = [c for c in front.get("conflicts") or [] if not str(c).startswith("overrides ")] or None
        if front["conflicts"] is None:
            del front["conflicts"]
        dest = out / f"{front['id']}.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(_front_text(front, e.get("_body", "")))
        n += 1
    print(f"export: {n} {a.origin} rules -> {out}. Piece paths, file names and hashes are left out; a maintainer "
          "fills each TODO (a crop and a source) and runs `check` before moving a file into entries/.")
    return 0


def _rounds_files(paths: list[str]) -> list[Path]:
    found = []
    for p in paths:
        p = Path(p).expanduser()
        if (p / "rounds" / "best.json").is_file():
            found.append(p / "rounds" / "best.json")
        elif p.is_dir():
            found += sorted(q for q in p.glob("**/rounds/best.json") if len(q.relative_to(p).parts) <= 6)
    return found


def cmd_mine(lib: Library, a) -> int:
    ids = set(lib.entries) | set(lib.disabled)
    idre = re.compile(r"[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)+")
    stats: dict[str, dict[str, list[str]]] = {}
    norule = {"kept": 0, "rejected": 0}
    files = _rounds_files(a.works)
    for bj in files:
        work = bj.parent.parent
        for h in (json.loads(bj.read_text()).get("history") or []):
            verdict = "kept" if h.get("accepted") else "rejected"
            for p in h.get("patches") or []:
                text = str(p.get("finding", ""))
                hit = [t for t in dict.fromkeys(idre.findall(text)) if t in ids]
                if not hit:
                    norule[verdict] += 1
                for t in hit:
                    stats.setdefault(t, {"kept": [], "rejected": []})[verdict].append(
                        f"{work.name} r{h.get('round')}: {text[:80]}")
    print(f"mine: {len(files)} work folders with judged rounds")
    props = 0
    for rid, s in sorted(stats.items(), key=lambda kv: -len(kv[1]["rejected"])):
        k, r = len(s["kept"]), len(s["rejected"])
        print(f"  {rid}: rejected {r}, kept {k}")
        for line in s["rejected"][:4]:
            print(f"    rejected  {line}")
        if r >= a.min and r > k:
            props += 1
            state = "disabled already" if rid in lib.disabled else lib.entries[rid].get("_scope", "plugin")
            print(f"  PROPOSE ({state}) disable: lib.py disable {rid} --scope user --reason "
                  f"\"pair judge rejected fixes made under it {r} times, kept {k}\"")
            print(f"           or narrow it: a local rule with the scope where it held, added with --override {rid}")
    print(f"findings with no rule id: kept {norule['kept']}, rejected {norule['rejected']} "
          "(fixes logged before the fixer recorded the rule id carry none)")
    print(f"mine: {props} proposals (at least {a.min} rejections and more rejected than kept); nothing was written")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lib", help="library root (tests); default: the folder above this script")
    ap.add_argument("--analysis", help="analysis folder with index.jsonl and the sheets")
    ap.add_argument("--user-dir", help="user scope folder (default: found by scopes.py)")
    ap.add_argument("--project-dir", help="project scope folder, the .pixel-art folder itself")
    ap.add_argument("--no-overlays", action="store_true", help="the plugin's entries alone")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--plugin", action="store_true",
                   help="maintainers: plugin entries only, written into the plugin folder")
    q = sub.add_parser("query")
    for f in ("kind", "view", "material", "motion", "style", "topic", "light", "method", "size", "colors", "element"):
        q.add_argument(f"--{f}")
    q.add_argument("--budget-tokens", type=int, default=DEFAULT_BUDGET)
    q.add_argument("--images", type=int, default=DEFAULT_IMAGES)
    q.add_argument("--json", action="store_true")
    s = sub.add_parser("show")
    s.add_argument("ids", nargs="+")
    v = sub.add_parser("view")
    v.add_argument("image")
    v.add_argument("--zoom", type=int)
    v.add_argument("--grid", action="store_true")
    v.add_argument("--out")
    sub.add_parser("stale")
    ck = sub.add_parser("check")
    ck.add_argument("--public", action="store_true",
                    help="also fail when the plugin folder holds a pointer into the analysis folder")
    sub.add_parser("assets")
    sub.add_parser("gaps")
    sc = sub.add_parser("sections")
    sc.add_argument("sheet")
    sc.add_argument("names", nargs="+")
    t = sub.add_parser("trace")
    t.add_argument("ids", nargs="+")
    ls = sub.add_parser("list")
    ls.add_argument("--origin", choices=("local", "user", "project", "plugin", "all"))
    ls.add_argument("--topic")
    rl = sub.add_parser("related")
    rl.add_argument("file")
    ad = sub.add_parser("add")
    ad.add_argument("file")
    ad.add_argument("--scope", choices=SCOPES, required=True)
    ad.add_argument("--override", help="an entry this rule replaces in the scope (it is disabled there)")
    ad.add_argument("--replace", action="store_true", help="overwrite a local rule of the same id in the scope")
    ad.add_argument("--dry-run", action="store_true")
    di = sub.add_parser("disable")
    di.add_argument("id")
    di.add_argument("--scope", choices=SCOPES, required=True)
    di.add_argument("--reason", required=True)
    en = sub.add_parser("enable")
    en.add_argument("id")
    en.add_argument("--scope", choices=SCOPES, required=True)
    rm = sub.add_parser("remove")
    rm.add_argument("id")
    rm.add_argument("--scope", choices=SCOPES, required=True)
    ex = sub.add_parser("export")
    ex.add_argument("--origin", choices=SCOPES, required=True)
    ex.add_argument("--out", required=True)
    mi = sub.add_parser("mine")
    mi.add_argument("works", nargs="+", help="work folders, or folders holding several")
    mi.add_argument("--min", type=int, default=2)
    eg = sub.add_parser("example")
    eg.add_argument("id", help="entry id (with --check: an entry id or `all`)")
    eg.add_argument("--source", help="opaque sheet id (ref-NNN); --image paths are then relative to its folder")
    eg.add_argument("--piece", help="slug of a studied piece: cut from its 1x copy in the user scope's "
                    "library/pieces (user scope only)")
    eg.add_argument("--image", action="append",
                    help="a 1x image; repeat for steps; with --frames, the frames folder (derived/frames)")
    eg.add_argument("--frames", help="frame numbers N,N,... in the --image folder (one panel each)")
    eg.add_argument("--ms", help="panel durations in ms (default for frames: the holds in metrics.json)")
    eg.add_argument("--kind", choices=EXAMPLE_KINDS, default="still",
                    help="panel labels: step = STEP n, frame = FRAME n (ms), pair = WRONG / RIGHT")
    eg.add_argument("--labels", help="comma list of panel labels (overrides --kind)")
    eg.add_argument("--diff", action="store_true", help="after the first panel, unchanged pixels print as -")
    eg.add_argument("--caption", help="SHOWS line: rows, columns and letters where the rule shows")
    eg.add_argument("--ev", type=int, default=0, help="without --source: which evidence item's 1x crop")
    eg.add_argument("--box", action="append",
                    help="x,y,w,h inside the image(s); repeat for one box per panel (steps side by side on "
                         "a page, all of one size); default: the busiest --size window")
    eg.add_argument("--size", type=int, default=24, help="window side when no box is given")
    eg.add_argument("--merge", type=float, default=0.0,
                    help="merge colours closer than this OKLab distance (JPEG noise; e.g. 0.03)")
    eg.add_argument("--scope", choices=("plugin",) + SCOPES, default="user",
                    help="where --write / --remove act (plugin: maintainers, shipped)")
    eg.add_argument("--write", action="store_true")
    eg.add_argument("--append", action="store_true", help="with --write: add a second example to the entry")
    eg.add_argument("--remove", action="store_true")
    eg.add_argument("--check", action="store_true",
                    help="re-cut stored examples from their sidecar records and report any that changed")
    a = ap.parse_args(argv)
    overlays = None
    if a.user_dir or a.project_dir:
        sc = _scopes_module().scope_dirs()
        overlays = {"user": Path(a.user_dir).expanduser() if a.user_dir else sc["user"],
                    "project": Path(a.project_dir).expanduser() if a.project_dir else sc["project"]}
    lib = Library(Path(a.lib) if a.lib else LIB, Path(a.analysis).expanduser().resolve() if a.analysis else None,
                  overlays=overlays, use_overlays=not a.no_overlays)
    return {"build": cmd_build, "query": cmd_query, "show": cmd_show, "view": cmd_view, "stale": cmd_stale,
            "check": cmd_check, "assets": cmd_assets, "gaps": cmd_gaps, "trace": cmd_trace,
            "sections": cmd_sections, "list": cmd_list, "related": cmd_related, "add": cmd_add,
            "disable": cmd_disable, "enable": cmd_enable, "remove": cmd_remove, "export": cmd_export,
            "mine": cmd_mine, "example": cmd_example}[a.cmd](lib, a)


if __name__ == "__main__":
    sys.exit(main())
