"""Construction sheets: how artists build a subject, as data a maker places on a canvas.

A sheet is one YAML file (template: templates/construction-sheet.yaml) that restates, from several
drawing tutorials or references, how a subject is constructed: one unit, the steps in drawing order,
the landmarks things are placed from, the shape facts that separate it from its look-alikes, its
variants, its light, the mistakes to avoid. Every number is a named value with a basis: `sourced`
(two or more independent sources state it), `choice` (the sources do not, with the reason) or
`derived` (arithmetic on other values). Steps, landmarks and guides refer to values by name, so a
sheet can be drawn as guides alone (`draw`, `sketch`) and placed in pixels (`Sheet.place`) without
the maker computing a proportion.

  s = sheet.load("human-body-front")                    # plugin, user and project scopes; later wins
  lm = s.place(unit_px=9, origin=(32, 4), variants=("heavy",))    # landmark name -> (x, y) in pixels
  lm = sheet.load("isometric-solids").place(1, (24, 42), ("w=20", "h=9"))   # a value set for this one piece
  sheet.draw(s, unit_px=9, origin=(32, 4), canvas=(64, 80), over=final_rgb).save("check-4x.png")

A sheet may be drawn on another (`base:`): a garment sheet uses the body sheet's landmarks.
Why: ../../../../DESIGN.md section 15. Lookup, checker and sketch commands: scripts/construction.py.
"""
from __future__ import annotations

import ast
import operator
import re
from pathlib import Path

import yaml

AREAS = ("body", "clothing", "landscape", "object")
BASES = ("sourced", "choice", "derived")
KINDS = ("line", "hline", "vline", "circle", "ellipse", "box", "poly", "curve")
TONES = {"lit": (247, 240, 208), "mid": (208, 206, 198), "dark": (156, 156, 164), "cast": (122, 122, 132)}   # where light falls, on closed guides
FREE_LITERALS = (0, 1, 2)                  # a sign, a mirror, a half: structure, not a proportion
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
_PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
_URL = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|net|org|io|art|edu|info|blog|tv|uk|de|jp|fr|br)\b|(?<![\w.])@\w{3,}", re.I)


class SheetError(ValueError):
    pass


def number(v) -> float:
    """A value as written in a sheet: a number, or a fraction such as "2/3"."""
    if isinstance(v, bool) or v is None:
        raise SheetError(f"not a number: {v!r}")
    if isinstance(v, (int, float)):
        return float(v)
    m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*", str(v))
    try:
        return float(m[1]) / float(m[2]) if m else float(str(v))
    except (ValueError, ZeroDivisionError):
        raise SheetError(f"not a number: {v!r}") from None


def _parse(expr):
    try:
        return ast.parse(str(expr).strip(), mode="eval").body
    except SyntaxError:
        raise SheetError(f"cannot read the expression {expr!r}") from None


def refs(expr):
    """(value names, landmark names, numeric literals) an expression uses."""
    vals, lms, lits = set(), set(), []
    for n in ast.walk(_parse(expr)):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
            lms.add(n.value.id)
        elif isinstance(n, ast.Constant):
            lits.append(n.value)
    for n in ast.walk(_parse(expr)):
        if isinstance(n, ast.Name) and n.id not in lms:
            vals.add(n.id)
    return vals, lms, lits


def evaluate(expr, value, landmark) -> float:
    """Arithmetic on names: `a`, `a.x`, `a.y`, numbers, + - * / and brackets, nothing else."""
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return float(n.value)
        if isinstance(n, ast.Name):
            return value(n.id)
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.attr in ("x", "y"):
            return landmark(n.value.id)[1 if n.attr == "y" else 0]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -ev(n.operand) if isinstance(n.op, ast.USub) else ev(n.operand)
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            try:
                return _OPS[type(n.op)](ev(n.left), ev(n.right))
            except ZeroDivisionError:
                raise SheetError(f"division by zero in {expr!r}") from None
        raise SheetError(f"expression {expr!r}: only names, name.x, name.y, numbers and + - * / are allowed")
    return ev(_parse(expr))


def fmt(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) >= 0.0005 else "0"


class Sheet:
    def __init__(self, raw: dict, path: Path | None = None, scope: str = "", base: "Sheet | None" = None):
        if not isinstance(raw, dict):
            raise SheetError(f"{path or 'sheet'}: not a mapping")
        self.raw, self.path, self.scope, self.base = raw, path, scope, base
        self.subject = str(raw.get("subject", ""))
        self.title = str(raw.get("title", self.subject))
        self.area = raw.get("area")
        self.unit = raw.get("unit") or (base.unit if base else {})
        self.frame = raw.get("frame") or (base.frame if base else {})

    # ------------------------------------------------------------------ pieces of the sheet
    @property
    def y_up(self) -> bool:
        return str((self.frame or {}).get("y", "down")).lower() == "up"

    @property
    def steps(self) -> list:
        return list(self.raw.get("steps") or [])

    def variant_specs(self) -> dict:
        """name -> (spec, owner sheet); the base's variants first."""
        out = dict(self.base.variant_specs()) if self.base else {}
        for v in self.raw.get("variants") or []:
            out[str(v.get("name"))] = (v, self)
        return out

    def defs(self, variants=()) -> dict:
        """Value name -> its definition, the base's first, then this sheet's, then the variants' sets."""
        d = dict(self.base.defs()) if self.base else {}
        d.update(self.raw.get("values") or {})
        specs = self.variant_specs()
        for name in variants:
            if "=" in name:                                       # "w=20": a value set for this one piece
                k, v = (x.strip() for x in name.split("=", 1))
                if k not in d:
                    raise SheetError(f"{self.subject}: no value named {k!r} to set")
                d[k] = dict(d[k] or {}, value=number(v), basis="choice", why="set for this piece")
                d[k].pop("from", None)
                continue
            if name not in specs:
                raise SheetError(f"{self.subject}: no variant {name!r}; there are: {', '.join(specs) or 'none'}")
            d.update(specs[name][0].get("set") or {})
        return d

    def values(self, variants=()) -> dict:
        """Every value as a number, in units, with the variants applied."""
        d, out, busy = self.defs(variants), {}, set()

        def get(name):
            if name in out:
                return out[name]
            if name not in d:
                raise SheetError(f"{self.subject}: no value named {name!r}")
            if name in busy:
                raise SheetError(f"{self.subject}: value {name!r} is defined through itself")
            busy.add(name)
            spec = d[name] or {}
            if spec.get("basis") == "derived" or ("from" in spec and "value" not in spec):
                v = evaluate(spec.get("from"), get, lambda n: _no_landmark(self, n))
            else:
                v = number(spec.get("value"))
            busy.discard(name)
            out[name] = v
            return v
        for name in d:
            get(name)
        return out

    def landmark_defs(self) -> dict:
        """Landmark name -> (definition, owner sheet), the base's first."""
        d = dict(self.base.landmark_defs()) if self.base else {}
        for k, v in (self.raw.get("landmarks") or {}).items():
            d[k] = (v or {}, self)
        return d

    def landmarks(self, variants=()) -> dict:
        """Landmark name -> (x, y) in units. A landmark with `mirror: true` gives `name_l` (viewer's
        left, x negative), `name_r`, and `name` (the right one)."""
        vals, d, out, busy = self.values(variants), self.landmark_defs(), {}, set()

        def value(name):
            if name in vals:
                return vals[name]
            hint = " (a landmark: write %s.x or %s.y)" % (name, name) if name in d or name[:-2] in d else ""
            raise SheetError(f"{self.subject}: no value named {name!r}{hint}")

        def get(name):
            key = name
            side = 0
            if name not in d and name[-2:] in ("_l", "_r") and name[:-2] in d and d[name[:-2]][0].get("mirror"):
                key, side = name[:-2], -1 if name.endswith("_l") else 1
            if key not in d:
                raise SheetError(f"{self.subject}: no landmark named {name!r}")
            if key not in out:
                if key in busy:
                    raise SheetError(f"{self.subject}: landmark {key!r} is placed from itself")
                busy.add(key)
                spec = d[key][0]
                out[key] = (evaluate(spec.get("x", 0), value, get), evaluate(spec.get("y", 0), value, get))
                busy.discard(key)
            x, y = out[key]
            return (-x, y) if side < 0 else (x, y)
        res = {}
        for k, (spec, _) in d.items():
            p = get(k)
            if spec.get("mirror"):
                res[k + "_l"], res[k + "_r"] = (-p[0], p[1]), p
            res[k] = p
        return res

    def guides(self, variants=()) -> list:
        """The guides as resolved shapes in units: dicts with id, kind (line, circle, ellipse, box,
        poly, curve), pts, rx, ry, closed, label, step (index of the step that draws it, or None),
        own (False for a base sheet's guide)."""
        vals, lms = self.values(variants), self.landmarks(variants)
        xs = [p[0] for p in lms.values()] or [0.0]
        ys = [p[1] for p in lms.values()] or [0.0]
        ext = (min(xs), max(xs), min(ys), max(ys))
        step_of, out = {}, []
        for i, st in enumerate(self.steps):
            for g in st.get("guides") or []:
                step_of.setdefault(g, i)
        for g, owner in self.guide_specs():
            if not self.shown(g, owner, variants):                # a guide drawn for some variants only ("default": none active)
                continue
            for r in self._resolve(g, vals, lms, ext, step_of if owner is self else {}):
                out.append(r if owner is self else dict(r, own=False, step=None))
        return out

    def shown(self, spec, owner, variants=()) -> bool:
        """Whether a guide or landmark with an `only` list belongs to the variants asked for."""
        if not spec.get("only") and not spec.get("except"):
            return True
        own = {n for n, (_, o) in self.variant_specs().items() if o is owner}
        active = {v for v in variants if v in own} or {"default"}                             # "name=value" items are not variants
        if active & set(spec.get("except") or []):
            return False
        return not spec.get("only") or bool(active & set(spec["only"]))

    def guide_specs(self) -> list:
        """[(guide as written, owner sheet)], the base's first."""
        return (self.base.guide_specs() if self.base else []) + [(g, self) for g in self.raw.get("guides") or []]

    def _resolve(self, g, vals, lms, ext, step_of):
        value = lambda n: vals[n] if n in vals else _missing(self, n)
        lm = lambda n: lms[n] if n in lms else _missing(self, n, "landmark")
        ev = lambda e: evaluate(e, value, lm)

        def pt(p):
            if isinstance(p, str):
                return lm(p)
            if isinstance(p, (list, tuple)) and len(p) == 2:
                return (ev(p[0]), ev(p[1]))
            raise SheetError(f"{self.subject}: guide {g.get('id')!r}: a point is a landmark name or [x, y], not {p!r}")
        kind = next((k for k in KINDS if k in g), None)
        if kind is None:
            raise SheetError(f"{self.subject}: guide {g.get('id')!r} has none of {', '.join(KINDS)}")
        a = g[kind]
        r = dict(id=g.get("id"), kind=kind, label=g.get("label"), closed=bool(g.get("closed", kind == "box") or g.get("fill")), rx=0.0, ry=0.0,
                 step=step_of.get(g.get("id")), own=True, fill=g.get("fill"))
        if kind == "hline":
            x0, x1 = (ev(g["span"][0]), ev(g["span"][1])) if g.get("span") else (ext[0], ext[1])
            r.update(kind="line", pts=[(x0, ev(a)), (x1, ev(a))])
        elif kind == "vline":
            y0, y1 = (ev(g["span"][0]), ev(g["span"][1])) if g.get("span") else (ext[2], ext[3])
            r.update(kind="line", pts=[(ev(a), y0), (ev(a), y1)])
        elif kind in ("circle", "ellipse"):
            if not isinstance(a, (list, tuple)) or len(a) != (2 if kind == "circle" else 3):
                raise SheetError(f"{self.subject}: guide {g.get('id')!r}: {kind} is [centre, r]" + (" or [centre, rx, ry]" if kind == "ellipse" else ""))
            r.update(kind="ellipse", pts=[pt(a[0])], rx=abs(ev(a[1])), ry=abs(ev(a[-1])))
        else:
            if not isinstance(a, (list, tuple)) or len(a) < 2:
                raise SheetError(f"{self.subject}: guide {g.get('id')!r}: {kind} needs two or more points")
            r.update(pts=[pt(p) for p in a])
        res = [r]
        if g.get("mirror"):
            res.append(dict(r, pts=[(-x, y) for x, y in r["pts"]], label=None))
        return res

    def place(self, unit_px: float, origin=(0.0, 0.0), variants=()) -> dict:
        """Landmark name -> (x, y) in canvas pixels, for a unit of `unit_px` pixels and the frame's
        origin at `origin`. A pixel's centre is at +0.5: round or floor as the part needs."""
        sy = -1.0 if self.y_up else 1.0
        return {k: (origin[0] + x * unit_px, origin[1] + sy * y * unit_px) for k, (x, y) in self.landmarks(variants).items()}

    def fill(self, text, variants=()) -> str:
        """Prose with its {value} placeholders replaced by the numbers."""
        vals = self.values(variants)
        return _PLACEHOLDER.sub(lambda m: fmt(vals[m[1]]) if m[1] in vals else m[0], str(text))


def _missing(sheet, name, what="value"):
    raise SheetError(f"{sheet.subject}: no {what} named {name!r}")


def _no_landmark(sheet, name):
    raise SheetError(f"{sheet.subject}: a value cannot be measured from the landmark {name!r}; values come first")


# ---------------------------------------------------------------------- finding and loading
def plugin_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "constructions"


def scope_dirs(env=None, cwd=None) -> list:
    """[(scope, folder)] in reading order: plugin, user, project. A later scope wins for one subject."""
    import scopes
    out = [("plugin", plugin_dir()), ("user", scopes.user_dir(env)[0] / "constructions")]
    p = scopes.project_dir(env, cwd)
    if p is not None:
        out.append(("project", p / "constructions"))
    return out


def paths(env=None, cwd=None) -> dict:
    """subject -> (scope, path) of every sheet there is."""
    out = {}
    for scope, d in scope_dirs(env, cwd):
        if d.is_dir():
            for p in sorted(d.glob("*.yaml")):
                out[p.stem] = (scope, p)
    return out


def load(subject_or_path, env=None, cwd=None, _seen=()) -> Sheet:
    """A sheet by subject (searched in the scopes) or by file path, with its base sheet loaded."""
    p = Path(str(subject_or_path))
    scope = "file"
    if not (p.suffix == ".yaml" and p.is_file()):
        found = paths(env, cwd).get(str(subject_or_path))
        if found is None:
            raise SheetError(f"no construction sheet for {subject_or_path!r}")
        scope, p = found
    try:
        raw = yaml.safe_load(p.read_text())
    except yaml.YAMLError as e:
        raise SheetError(f"{p}: not valid YAML: {e}") from None
    if not isinstance(raw, dict):
        raise SheetError(f"{p}: not a mapping")
    base = None
    if raw.get("base"):
        if raw["base"] in _seen or raw["base"] == raw.get("subject"):
            raise SheetError(f"{p}: base sheets form a loop at {raw['base']!r}")
        sibling = p.with_name(f"{raw['base']}.yaml")
        base = load(sibling if sibling.is_file() else raw["base"], env, cwd, _seen + (raw.get("subject"),))
    return Sheet(raw, p, scope, base)


# ---------------------------------------------------------------------- the checker
_TOP = ("sheet", "subject", "title", "area", "aliases", "default", "code", "base", "covers", "not_covered", "unit", "frame", "values",
        "steps", "landmarks", "guides", "shape_facts", "variants", "light", "mistakes", "disagreements", "sources", "owner_notes", "rules")
_VALUE_KEYS = ("value", "from", "basis", "sources", "why", "is")
_PROSE_HELP = "write the number as a named value and refer to it as {name}"


def _digits(text) -> bool:
    return bool(re.search(r"\d", _PLACEHOLDER.sub("", str(text))))


def check(sheet: Sheet, banned=()) -> tuple:
    """(errors, warnings) of one sheet against the template: required fields, every number a named
    value with a basis, every step drawn by a guide or a landmark, no URL or credit. `banned`: names
    from the private source index that must not appear in the sheet."""
    E, Wn = [], []
    raw = sheet.raw
    err = E.append

    def keys(where, item, allowed):
        """A comma inside a one-line {...} mapping splits its text into stray keys: catch them."""
        if isinstance(item, dict):
            for k in item:
                if k not in allowed:
                    err(f"{where}: unknown key {str(k)[:40]!r} (text with a comma or a colon inside {{...}} must be quoted)")
    keys("sheet", raw, _TOP)
    for i, st in enumerate(raw.get("steps") or [], 1):
        keys(f"steps[{i}]", st, ("do", "guides", "landmarks", "no_guide", "sources"))
    for k, v in (raw.get("landmarks") or {}).items():
        keys(f"landmarks.{k}", v, ("x", "y", "is", "mirror", "only", "except"))
    for g in raw.get("guides") or []:
        keys(f"guides.{g.get('id') if isinstance(g, dict) else g}", g, KINDS + ("id", "label", "mirror", "closed", "span", "fill", "only", "except"))
    for k, v in (raw.get("values") or {}).items():
        keys(f"values.{k}", v, _VALUE_KEYS)
    for i, x in enumerate(raw.get("shape_facts") or [], 1):
        keys(f"shape_facts[{i}]", x, ("fact", "against", "sources"))
    for v in raw.get("variants") or []:
        keys(f"variants.{v.get('name') if isinstance(v, dict) else v}", v, ("name", "changes", "set"))
        for k, s_ in ((v.get("set") or {}) if isinstance(v, dict) else {}).items():
            keys(f"variants.{v.get('name')}.set.{k}", s_, _VALUE_KEYS)
    for i, x in enumerate(raw.get("disagreements") or [], 1):
        keys(f"disagreements[{i}]", x, ("about", "readings", "took", "why"))
        for r in (x.get("readings") or []) if isinstance(x, dict) else []:
            keys(f"disagreements[{i}].readings", r, ("reading", "sources"))
    keys("covers", raw.get("covers"), ("views", "sizes", "styles"))
    for key in ("not_covered", "light", "mistakes", "aliases"):
        for i, x in enumerate(raw.get(key) or [], 1):
            if not isinstance(x, str):
                err(f"{key}[{i}]: a line of text (quote it if it holds a colon)")

    def need(key, kind, least=1):
        v = raw.get(key)
        if v is None or not isinstance(v, kind) or (hasattr(v, "__len__") and len(v) < least):
            err(f"{key}: required" + (f", at least {least}" if least > 1 else ""))
            return None
        return v
    for key in ("subject", "title", "default"):
        need(key, str)
    if raw.get("subject") and not re.fullmatch(r"[a-z][a-z0-9-]*", str(raw["subject"])):
        err("subject: lower-case words joined by hyphens")
    if sheet.path is not None and sheet.path.suffix == ".yaml" and raw.get("subject") and sheet.path.stem != raw["subject"]:
        Wn.append(f"file name {sheet.path.name} is not <subject>.yaml")
    if raw.get("area") not in AREAS:
        err(f"area: one of {', '.join(AREAS)}")
    need("aliases", list)
    cov = need("covers", dict) or {}
    for k in ("views", "sizes", "styles"):
        if not cov.get(k):
            err(f"covers.{k}: required")
    need("not_covered", list)
    if raw.get("base") and sheet.base is None:
        err(f"base: sheet {raw['base']!r} not found")
    if sheet.base is None:
        unit = need("unit", dict) or {}
        if not (unit.get("name") and unit.get("is")):
            err("unit: needs `name` and `is` (what one unit measures on the subject)")
        fr = need("frame", dict) or {}
        if not fr.get("origin") or str(fr.get("y", "")).lower() not in ("up", "down"):
            err("frame: needs `origin` (where x = 0, y = 0 lies on the subject) and `y: up` or `y: down`")
    elif raw.get("unit") or raw.get("frame"):
        err("unit, frame: a sheet with a base uses the base's; remove them")
    src = need("sources", dict, 2) or {}
    for sid, kind in src.items():
        if not re.fullmatch(r"s\d+", str(sid)):
            err(f"sources.{sid}: ids are s1, s2, ...")
        if len(str(kind).split()) < 3:
            err(f"sources.{sid}: say what kind of source it is in a few words (never its name or address)")

    # values: every number has a basis
    vals = need("values", dict) or {}
    base_defs = sheet.base.defs() if sheet.base else {}
    base_lms = sheet.base.landmark_defs() if sheet.base else {}

    def check_value(where, name, spec, known):
        if not isinstance(spec, dict):
            err(f"{where}.{name}: a mapping with value or from, basis, and sources or why"); return
        b = spec.get("basis")
        if b not in BASES:
            err(f"{where}.{name}: basis is one of {', '.join(BASES)}"); return
        if b == "derived":
            if "from" not in spec:
                err(f"{where}.{name}: a derived value needs `from` (arithmetic on other values)"); return
            try:
                vn, ln, lits = refs(spec["from"])
            except SheetError as e:
                err(f"{where}.{name}: {e}"); return
            for n in vn - set(known):
                err(f"{where}.{name}: `from` uses {n!r}, which is not a value")
            if ln:
                err(f"{where}.{name}: `from` uses a landmark; values come before landmarks")
            for lit in lits:
                if lit not in FREE_LITERALS:
                    err(f"{where}.{name}: the number {lit} in `from` has no basis; make it a named value")
        else:
            try:
                number(spec.get("value"))
            except SheetError as e:
                err(f"{where}.{name}: {e}")
            ids = spec.get("sources") or []
            for s in ids:
                if s not in src:
                    err(f"{where}.{name}: source {s!r} is not listed under sources")
            if b == "sourced" and len(set(ids)) < 2:
                err(f"{where}.{name}: `sourced` needs two or more sources; with one or none it is a `choice` with a `why`")
            if b == "choice" and not str(spec.get("why") or "").strip():
                err(f"{where}.{name}: a choice needs `why`")
        if not str(spec.get("is") or "").strip() and where == "values":
            err(f"{where}.{name}: needs `is` (what it measures)")
    for name, spec in vals.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", str(name)):
            err(f"values.{name}: names are lower-case with underscores")
        if name in base_defs:
            err(f"values.{name}: already a value of the base sheet {sheet.base.subject}; change it in a variant's `set`")
        check_value("values", name, spec, {**base_defs, **vals})
    all_vals = {**base_defs, **vals}

    # landmarks
    lms = need("landmarks", dict, 1 if sheet.base else 3) or {}
    lm_names = set(base_lms) | set(lms)
    for k in list(lm_names):
        spec = (lms.get(k) or (base_lms[k][0] if k in base_lms else {})) or {}
        if spec.get("mirror"):
            lm_names |= {k + "_l", k + "_r"}

    def check_expr(where, expr):
        try:
            vn, ln, lits = refs(expr)
        except SheetError as e:
            err(f"{where}: {e}"); return
        for n in vn:
            if n not in all_vals:
                err(f"{where}: {n!r} is not a value" + (" (a landmark: write %s.x or %s.y)" % (n, n) if n in lm_names else ""))
        for n in ln:
            if n not in lm_names:
                err(f"{where}: {n!r} is not a landmark")
        for lit in lits:
            if lit not in FREE_LITERALS:
                err(f"{where}: the number {lit} has no basis; make it a named value (only 0, 1 and 2 are free)")
    for name, spec in lms.items():
        spec = spec or {}
        if not re.fullmatch(r"[a-z][a-z0-9_]*", str(name)):
            err(f"landmarks.{name}: names are lower-case with underscores")
        if name in base_lms:
            err(f"landmarks.{name}: already a landmark of the base sheet")
        if name in all_vals:
            err(f"landmarks.{name}: also the name of a value; rename one")
        if not str(spec.get("is") or "").strip():
            err(f"landmarks.{name}: needs `is` (what a maker places from it)")
        for v in (spec.get("only") or []) + (spec.get("except") or []):
            if v != "default" and v not in [x.get("name") for x in raw.get("variants") or [] if isinstance(x, dict)]:
                err(f"landmarks.{name}: only/except: {v!r} is not a variant of this sheet (or `default`)")
        for ax in ("x", "y"):
            if ax not in spec:
                err(f"landmarks.{name}: needs {ax}")
            else:
                check_expr(f"landmarks.{name}.{ax}", spec[ax])

    # guides
    guides = need("guides", list) or []
    ids = set()
    for i, g in enumerate(guides):
        gid = g.get("id") if isinstance(g, dict) else None
        if not gid:
            err(f"guides[{i}]: needs an id"); continue
        if gid in ids:
            err(f"guides.{gid}: id used twice")
        ids.add(gid)
        kind = next((k for k in KINDS if k in g), None)
        if kind is None:
            err(f"guides.{gid}: one of {', '.join(KINDS)}"); continue
        a = g[kind]
        exprs, pts = [], []
        if kind in ("hline", "vline"):
            exprs = [a] + list(g.get("span") or [])
        elif kind in ("circle", "ellipse"):
            if isinstance(a, list) and len(a) == (2 if kind == "circle" else 3):
                pts, exprs = [a[0]], list(a[1:])
            else:
                err(f"guides.{gid}: circle is [centre, r], ellipse is [centre, rx, ry]")
        elif isinstance(a, list) and len(a) >= 2:
            pts = a
        else:
            err(f"guides.{gid}: {kind} needs two or more points")
        for p in pts:
            if isinstance(p, str):
                if p not in lm_names:
                    err(f"guides.{gid}: {p!r} is not a landmark")
            elif isinstance(p, list) and len(p) == 2:
                exprs += p
            else:
                err(f"guides.{gid}: a point is a landmark name or [x, y]")
        for e_ in exprs:
            check_expr(f"guides.{gid}", e_)
        if g.get("fill") is not None and (g["fill"] not in TONES or kind in ("line", "hline", "vline")):
            err(f"guides.{gid}: fill is one of {', '.join(TONES)}, on a closed shape (box, poly, circle, ellipse, curve)")
        for v in (g.get("only") or []) + (g.get("except") or []):
            if v != "default" and v not in [x.get("name") for x in raw.get("variants") or [] if isinstance(x, dict)]:
                err(f"guides.{gid}: only/except: {v!r} is not a variant of this sheet (or `default`)")

    # steps: each one is drawn
    steps = need("steps", list, 3) or []
    used, bare = set(), 0
    for i, st in enumerate(steps, 1):
        if not isinstance(st, dict) or not str(st.get("do") or "").strip():
            err(f"steps[{i}]: needs `do`"); continue
        gs, ls = st.get("guides") or [], st.get("landmarks") or []
        for g in gs:
            if g not in ids:
                err(f"steps[{i}]: guide {g!r} does not exist")
        for l_ in ls:
            if l_ not in lm_names:
                err(f"steps[{i}]: landmark {l_!r} does not exist")
        used |= set(gs)
        for s_ in st.get("sources") or []:
            if s_ not in src:
                err(f"steps[{i}]: source {s_!r} is not listed under sources")
        if not gs and not ls:
            bare += 1
            if not str(st.get("no_guide") or "").strip():
                err(f"steps[{i}]: names no guide and no landmark; draw it as a guide, or say why not in `no_guide`")
    if steps and bare * 2 > len(steps):
        err("steps: more than half cannot be drawn as guides; this is advice, not yet a construction")
    for g in sorted(ids - used):
        Wn.append(f"guides.{g}: no step draws it")

    # shape facts, variants, light, mistakes, disagreements
    facts = need("shape_facts", list, 2) or []
    for i, f in enumerate(facts, 1):
        if not (isinstance(f, dict) and str(f.get("fact") or "").strip() and str(f.get("against") or "").strip()):
            err(f"shape_facts[{i}]: needs `fact` and `against` (the look-alike it rules out)")
        for s_ in (f.get("sources") or []) if isinstance(f, dict) else []:
            if s_ not in src:
                err(f"shape_facts[{i}]: source {s_!r} is not listed under sources")
    variants = need("variants", list) or []
    for i, v in enumerate(variants, 1):
        if not (isinstance(v, dict) and v.get("name") and str(v.get("changes") or "").strip()):
            err(f"variants[{i}]: needs `name` and `changes`"); continue
        for name, spec in (v.get("set") or {}).items():
            if name not in all_vals:
                err(f"variants.{v['name']}.set.{name}: not a value of this sheet or its base")
            check_value(f"variants.{v['name']}.set", name, spec, all_vals)
        if not v.get("set"):
            Wn.append(f"variants.{v['name']}: sets no value, so its sketch equals the default")
    light = need("light", list) or []
    if len(light) > 4:
        err("light: at most four lines (how it is lit, what its surface does)")
    need("mistakes", list, 2)
    if "disagreements" not in raw or not isinstance(raw.get("disagreements"), list):
        err("disagreements: required; an empty list when the sources agree on every stated value")
    for i, d in enumerate(raw.get("disagreements") or [], 1):
        if not isinstance(d, dict) or not all(str(d.get(k) or "").strip() for k in ("about", "took", "why")):
            err(f"disagreements[{i}]: needs `about`, `readings`, `took`, `why`"); continue
        rd = d.get("readings") or []
        if len(rd) < 2 or not all(isinstance(r, dict) and r.get("reading") and r.get("sources") for r in rd):
            err(f"disagreements[{i}]: two or more readings, each with `reading` and `sources`")
        for r in rd:
            for s in (r.get("sources") or []) if isinstance(r, dict) else []:
                if s not in src:
                    err(f"disagreements[{i}]: source {s!r} is not listed under sources")
    backed = sum(1 for st in steps if isinstance(st, dict) and len(set(st.get("sources") or [])) >= 2)
    if not any((s or {}).get("basis") == "sourced" for s in vals.values()):
        if backed:
            Wn.append(f"no number is `sourced`: the sources give the form ({backed} steps drawn by two or more of them) and every size is a choice")
        elif not sheet.base:
            Wn.append("no value is `sourced` and no step names two sources: the sheet rests on choices alone")

    # craft rules of the library that finish this subject: ids that exist
    lib = Path(__file__).resolve().parents[3] / "pixel-art-library" / "entries"
    for rid in raw.get("rules") or []:
        if not isinstance(rid, str) or not re.fullmatch(r"(local/)?[a-z0-9-]+/[a-z0-9-]+", rid):
            err(f"rules: {rid!r} is not a library id (<topic>/<slug>)")
        elif lib.is_dir() and not rid.startswith("local/") and not (lib / f"{rid}.md").is_file():
            err(f"rules: {rid!r} is not an entry of the rule library")
    if "rules" not in raw and not sheet.base:
        Wn.append("rules: none listed; say which library rules finish this subject's surface, edge and light (`rules: []` when none fits)")

    # prose: numbers only through {value}
    prose = [("default", raw.get("default")), ("covers.sizes", cov.get("sizes"))]
    prose += [(f"covers.{k}", x) for k in ("views", "styles") for x in (cov.get(k) or []) if isinstance(cov.get(k), list)]
    prose += [(f"not_covered[{i}]", x) for i, x in enumerate(raw.get("not_covered") or [], 1)]
    prose += [(f"steps[{i}].do", s.get("do")) for i, s in enumerate(steps, 1) if isinstance(s, dict)]
    prose += [(f"landmarks.{k}.is", (v or {}).get("is")) for k, v in lms.items()]
    prose += [(f"shape_facts[{i}]", f"{f.get('fact')} {f.get('against')}") for i, f in enumerate(facts, 1) if isinstance(f, dict)]
    prose += [(f"variants.{v.get('name')}.changes", v.get("changes")) for v in variants if isinstance(v, dict)]
    prose += [(f"light[{i}]", x) for i, x in enumerate(light, 1)] + [(f"mistakes[{i}]", x) for i, x in enumerate(raw.get("mistakes") or [], 1)]
    for where, text in prose:
        if text is None:
            continue
        if _digits(text):
            err(f"{where}: a number in prose; {_PROSE_HELP}")
        for m in _PLACEHOLDER.finditer(str(text)):
            if m[1] not in all_vals:
                err(f"{where}: {{{m[1]}}} is not a value")

    # nothing that credits or locates a source
    text = sheet.path.read_text() if sheet.path is not None and sheet.path.is_file() else yaml.safe_dump(raw)
    for m in _URL.finditer(text):
        err(f"an address or handle in the sheet ({m[0]!r}): sources go to the private index, never here")
    low = text.lower()
    for name in banned:
        n = str(name).strip().lower()
        if len(n) >= 4 and re.search(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", low):
            err(f"a source's name in the sheet ({name!r}): no author, site or title in a sheet")

    # it must resolve and draw, for the default and for every variant
    if not E:
        try:
            for v in [()] + [(n,) for n in sheet.variant_specs()]:
                for g in sheet.guides(v):
                    for x, y in g["pts"]:
                        if not (abs(x) < 1e6 and abs(y) < 1e6):
                            err(f"guides.{g['id']}: a point is out of range")
        except (SheetError, KeyError, TypeError, ZeroDivisionError) as e:
            err(str(e))
    return E, Wn


def basis_counts(sheet: Sheet) -> dict:
    """How many of the sheet's own values, its variants' included, rest on sources, on a choice, on arithmetic."""
    n = dict.fromkeys(BASES, 0)
    specs = list((sheet.raw.get("values") or {}).values())
    for v in sheet.raw.get("variants") or []:
        specs += list((v.get("set") or {}).values())
    for s in specs:
        if isinstance(s, dict) and s.get("basis") in n:
            n[s["basis"]] += 1
    return n


# ---------------------------------------------------------------------- the sheet as text
def text(sheet: Sheet, variants=(), defects=()) -> str:
    """The whole sheet in a fixed layout, numbers filled in: what a maker reads before drawing."""
    raw, f = sheet.raw, lambda t: sheet.fill(t, variants)
    u = sheet.unit.get("name", "unit")
    vals, lms, defs = sheet.values(variants), sheet.landmarks(variants), sheet.defs(variants)
    cov = raw.get("covers") or {}
    L = [f"CONSTRUCTION SHEET {sheet.subject}: {sheet.title}   [{sheet.scope or 'file'} scope; "
         + (f"code: {raw['code']}" if raw.get("code") else "sheet only, no code") + "]",
         f"AREA {sheet.area}. DEFAULT: {f(raw.get('default', ''))}" + (f". VARIANT SHOWN: {', '.join(variants)}" if variants else ""),
         f"COVERS views: {', '.join(map(str, cov.get('views') or []))}; sizes: {f(cov.get('sizes', ''))}; styles: {', '.join(map(str, cov.get('styles') or []))}",
         "NOT COVERED: " + "; ".join(f(x) for x in raw.get("not_covered") or []),
         f"UNIT {u} = {sheet.unit.get('is', '')}",
         f"FRAME origin: {sheet.frame.get('origin', '')}; x to the viewer's right, y {'up' if sheet.y_up else 'down'}; all numbers below are in {u}"]
    if sheet.base:
        L.append(f"DRAWN ON the sheet {sheet.base.subject} (its landmarks are listed below; its steps: `construction.py show {sheet.base.subject}`)")
    L.append("\nSTEPS, in drawing order. The guides are scaffolding: place parts from them, then draw the subject's own forms over them and erase them. "
             "A guide's circle, ellipse or straight line painted as it stands is the commonest way a piece comes out artificial.")
    for i, st in enumerate(sheet.steps, 1):
        tail = ", ".join((st.get("guides") or []) + (st.get("landmarks") or []))
        L.append(f" {i}. {f(st.get('do', ''))}" + (f"  [{tail}]" if tail else f"  [not drawn: {st.get('no_guide', '')}]")
                 + (f"  (sources {', '.join(st['sources'])})" if st.get("sources") else ""))
    L.append(f"\nLANDMARKS (x, y in {u}): place every part from these")
    ldefs = sheet.landmark_defs()
    for k, (spec, owner) in ldefs.items():
        x, y = lms[k]
        mirror = f" (mirrored: {k}_l at x = {fmt(-x)}, {k}_r at x = {fmt(x)})" if spec.get("mirror") else ""
        if not sheet.shown(spec, owner, variants):
            continue
        L.append(f" {k:<16} {fmt(x):>7} {fmt(y):>7}  {f(spec.get('is', ''))}{mirror}" + (f"  (only: {', '.join(spec['only'])})" if spec.get("only") else "")
                 + ("" if owner is sheet else f"  [{owner.subject}]"))
    L.append("\nSHAPE FACTS (what makes it itself; check each against the silhouette, the subject cut out alone)")
    L += [f" - {f(x.get('fact'))}  (against: {f(x.get('against'))})" + (f"  (sources {', '.join(x['sources'])})" if x.get("sources") else "")
          for x in raw.get("shape_facts") or []]
    L.append("\nVARIANTS (pass with --variant; what changes from the default)")
    for name, (v, owner) in sheet.variant_specs().items():
        sets = ", ".join(f"{k} = {fmt(number(s['value'])) if 'value' in s else s.get('from')}" for k, s in (v.get("set") or {}).items())
        L.append(f" - {name}: {owner.fill(v.get('changes', ''), (name,))}" + (f"  [{sets}]" if sets else ""))
    L.append("\nLIGHT AND SURFACE")
    L += [f" - {f(x)}" for x in raw.get("light") or []]
    L.append("\nMISTAKES the sources warn about")
    L += [f" - {f(x)}" for x in raw.get("mistakes") or []]
    n = basis_counts(sheet)
    rules = list(raw.get("rules") or []) + [r for r in ((sheet.base.raw.get("rules") or []) if sheet.base else []) if r not in (raw.get("rules") or [])]
    if rules:
        L.append("\nCRAFT RULES that finish this subject (surface, edge, light at the pixel): the sheet stops at form, so read these before drawing, "
                 "each against its SCOPE and NOT FOR:\n  cd <skill>/../pixel-art-library && uv run scripts/lib.py show " + " ".join(rules))
    L.append(f"\nVALUES (in {u}): {n['sourced']} sourced (two or more sources state it), {n['choice']} chosen (they do not), {n['derived']} derived (arithmetic)")
    for k, spec in defs.items():
        b = spec.get("basis")
        note = f"sources {', '.join(spec.get('sources') or [])}" if b == "sourced" else (f"CHOICE: {spec.get('why', '')}" if b == "choice" else f"= {spec.get('from')}")
        L.append(f" {k:<18} {fmt(vals[k]):>7}  {spec.get('is', '')}  ({note})")
    dis = raw.get("disagreements") or []
    L.append("\nWHERE SOURCES DISAGREE" + ("" if dis else ": nowhere, on what they state"))
    for d in dis:
        rd = "; ".join(f"{r.get('reading')} ({', '.join(r.get('sources') or [])})" for r in d.get("readings") or [])
        L.append(f" - {d.get('about')}: {rd}. Took: {d.get('took')}. Why: {d.get('why')}")
    L.append(f"\nSOURCES: {len(raw.get('sources') or {})} read, restated; no text or picture kept. " + "; ".join(f"{k}: {v}" for k, v in (raw.get("sources") or {}).items()))
    if raw.get("owner_notes"):
        L.append("\nOWNER'S NOTES (what the owner's verdicts and edits of pieces drawn from this sheet showed)")
        L += [f" - {x}" for x in raw["owner_notes"]]
    if defects:
        L.append("\nOPEN DEFECTS reported by makers (fields that could not be applied)")
        L += [f" - {d}" for d in defects]
    L.append(f"\nPIXELS: `construction.py landmarks {sheet.subject} --unit-px N --origin X,Y [--variant a,b] [--set value=number,...]` prints these landmarks on your canvas "
             f"(--set gives one of the VALUES above your piece's own number: a width, a height, a head count); "
             f"`construction.py sketch {sheet.subject} --out guide.png` draws the guides (add --unit-px, --origin, --canvas WxH, --over PIECE.png to lay them over a piece). "
             f"In make.py: `from pixkit import sheet; lm = sheet.load(\"{sheet.subject}\").place(unit_px, origin, (\"<variant>\", \"<value>=<number>\"))`. "
             f"A field you cannot apply: `construction.py defect {sheet.subject} \"<field>: <what failed>\"`.")
    return "\n".join(L)


# ---------------------------------------------------------------------- the construction sketch
_STEP_COLOURS = [(200, 40, 40), (40, 90, 200), (40, 150, 60), (150, 40, 160), (200, 110, 0), (20, 130, 130), (120, 90, 30), (90, 90, 200)]


def _spline(pts, closed, n=10):
    if len(pts) < 3:
        return pts
    P = list(pts)
    ext = [P[-1]] + P + [P[0], P[1]] if closed else [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for t in (j / n for j in range(n)):
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    out.append(ext[-2] if not closed else out[0])
    return out


def _font(size=11):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def draw(sheet: Sheet, variants=(), unit_px=None, origin=None, canvas=None, zoom=4, over=None, upto=None, size=(380, 460), labels=True):
    """The construction sketch: guides and landmarks alone, as a PIL image. Free (fitted to `size`)
    or, with `unit_px`, `origin` and `canvas` (W, H), on the piece's own pixels at `zoom`, optionally
    over a finished piece (`over`: an image or array) to check it. `upto`: only the steps up to that
    index, the last one in colour. For looking only; never part of the art."""
    from PIL import Image, ImageDraw
    guides, lms = sheet.guides(variants), sheet.landmarks(variants)
    sy = -1.0 if sheet.y_up else 1.0
    if unit_px is not None:
        ox, oy = origin or (0, 0)
        W, H = canvas or (64, 64)
        if over is not None:
            import numpy as np
            a = np.asarray(Image.open(over).convert("RGB") if isinstance(over, (str, Path)) else over)[..., :3].astype(float)
            W, H = a.shape[1], a.shape[0]
            im = Image.fromarray((a * 0.45 + 255 * 0.55).astype("uint8")).resize((W * zoom, H * zoom), Image.NEAREST)
        else:
            im = Image.new("RGB", (W * zoom, H * zoom), (238, 238, 234))
        T = lambda p: ((ox + p[0] * unit_px) * zoom, (oy + sy * p[1] * unit_px) * zoom)
        k = unit_px * zoom
    else:
        pts = [p for g in guides for p in g["pts"]] + list(lms.values())
        for g in guides:
            if g["kind"] == "ellipse":
                c = g["pts"][0]
                pts += [(c[0] - g["rx"], c[1] - g["ry"]), (c[0] + g["rx"], c[1] + g["ry"])]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
        y0, y1 = min(sy * p[1] for p in pts), max(sy * p[1] for p in pts)
        mx, my = 46, 22
        k = min((size[0] - 2 * mx) / max(x1 - x0, 1e-6), (size[1] - 2 * my) / max(y1 - y0, 1e-6))
        offx = (size[0] - k * (x1 - x0)) / 2 - k * x0
        offy = (size[1] - k * (y1 - y0)) / 2 - k * y0
        im = Image.new("RGB", size, (250, 249, 245))
        T = lambda p: (offx + p[0] * k, offy + sy * p[1] * k)
    d = ImageDraw.Draw(im)
    font = _font()
    step_lms = {}
    for i, st in enumerate(sheet.steps):
        for name in st.get("landmarks") or []:
            step_lms.setdefault(name, i)

    def colour(step, own):
        if not own:
            return (165, 165, 165), 1
        if upto is not None:
            return (_STEP_COLOURS[step % len(_STEP_COLOURS)], 2) if step == upto else ((150, 160, 180), 1)
        return _STEP_COLOURS[(step or 0) % len(_STEP_COLOURS)], 2 if step is not None else 1
    hidden = lambda g: upto is not None and g["own"] and (g["step"] is None or g["step"] > upto)

    def outline(g):
        pts = g["pts"]
        if g["kind"] == "box":
            (ax, ay), (bx, by) = pts[0], pts[1]
            pts = [(ax, ay), (bx, ay), (bx, by), (ax, by)]
        if g["kind"] == "curve":
            pts = _spline(pts, g["closed"])
        return [T(p) for p in pts]
    for g in guides:                                              # tones first, under every line; never over a piece
        if g.get("fill") and not hidden(g) and over is None:
            if g["kind"] == "ellipse":
                cx, cy = T(g["pts"][0])
                d.ellipse([cx - g["rx"] * k, cy - g["ry"] * k, cx + g["rx"] * k, cy + g["ry"] * k], fill=TONES[g["fill"]])
            else:
                d.polygon(outline(g), fill=TONES[g["fill"]])
    for g in sorted(guides, key=lambda g: (g["own"], g["step"] == upto if upto is not None else 0)):
        if hidden(g):
            continue
        col, w = colour(g["step"], g["own"])
        if g["kind"] == "ellipse":
            cx, cy = T(g["pts"][0])
            d.ellipse([cx - g["rx"] * k, cy - g["ry"] * k, cx + g["rx"] * k, cy + g["ry"] * k], outline=col, width=w)
            at = (cx + g["rx"] * k * 0.7, cy - g["ry"] * k * 0.7 - 12)
        else:
            sp = outline(g)
            if g["closed"] and g["kind"] != "curve":
                sp.append(sp[0])
            d.line(sp, fill=col, width=w, joint="curve")
            at = (sp[0][0] + 3, sp[0][1] - 12)
        if labels and g["label"] and (g["own"] or upto is None):
            d.text(at, str(g["label"]), fill=col, font=font)
    ldefs = sheet.landmark_defs()
    for name, (spec, owner) in ldefs.items():
        own = owner is sheet
        if not sheet.shown(spec, owner, variants) or (upto is not None and own and step_lms.get(name, len(sheet.steps)) > upto and name in step_lms):
            continue
        for key in ((name + "_l", name + "_r") if spec.get("mirror") else (name,)):
            x, y = T(lms[key])
            col = (190, 70, 0) if own else (140, 140, 140)
            d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=col, width=2 if own else 1)
            if labels and (own or upto is None) and not key.endswith("_l"):
                d.text((x + 5, y - 6), name, fill=col, font=font)
    return im


def sketch(sheet: Sheet, variants=None, steps=False, size=(380, 460), per_row=5):
    """One image for looking at a sheet without any maker run: a panel per variant (the default
    first), the guides alone; with `steps`, a first row that builds the default step by step."""
    from PIL import Image, ImageDraw
    rows = []
    if steps:                                                     # built step by step: the default, or the one variant asked for
        sv = tuple(variants[0].split(",")) if variants is not None and len(variants) == 1 else ()
        drawn = {g["step"] for g in sheet.guides(sv) if g["own"]}
        ldefs = sheet.landmark_defs()
        for i, st in enumerate(sheet.steps):                      # a step whose guides belong to another variant draws nothing here
            if any(n in ldefs and sheet.shown(ldefs[n][0], ldefs[n][1], sv) for n in st.get("landmarks") or []):
                drawn.add(i)
        rows.append([(f"step {i + 1}" + (f" ({', '.join(sv)})" if sv else ""), draw(sheet, sv, upto=i, size=size, labels=False))
                     for i, st in enumerate(sheet.steps) if i in drawn])
    names = list(sheet.variant_specs()) if variants is None else list(variants)
    own = {n for n, (_, o) in sheet.variant_specs().items() if o is sheet}
    names = [n for n in names if n in own] or names if variants is None else names
    rows.append([("default: " + str(sheet.raw.get("default", ""))[:52], draw(sheet, (), size=size))]
                + [(n, draw(sheet, tuple(n.split(",")), size=size, labels=False)) for n in names])
    cells = []
    for r in rows:
        for i in range(0, len(r), per_row):
            cells.append(r[i:i + per_row])
    cap, head = 18, 26
    W = max(len(r) for r in cells) * size[0]
    out = Image.new("RGB", (W, head + len(cells) * (size[1] + cap)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    d.text((8, 6), f"{sheet.subject}: {sheet.title}. Unit: {sheet.unit.get('name', '')} = {sheet.unit.get('is', '')}"[:int(W / 6.2)], fill=(0, 0, 0), font=_font(12))
    for j, r in enumerate(cells):
        for i, (name, im) in enumerate(r):
            x, y = i * size[0], head + j * (size[1] + cap)
            d.text((x + 8, y + 2), name, fill=(60, 60, 60), font=_font(12))
            out.paste(im, (x, y + cap))
    return out
