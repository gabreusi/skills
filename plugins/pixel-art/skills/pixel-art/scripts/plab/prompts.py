"""Fill a PixelLab prompt template from the art direction, validate it, return the call.

Every PixelLab call the skill makes is built here (DESIGN.md section 12): the template names the
tool's structured parameters and the text fields; the art direction (the ```pixellab``` block of
`art-direction.md`) gives the values. The result is the exact tool name and arguments the session
passes to the MCP tool, plus the template name and version the call log records.

Checks (each an error unless noted):
- required text fields and parameters present; values inside the tool's enum or range;
- a text field over its word budget, or the main text over the size budget;
- a choice the tool takes as a parameter (view, direction, outline, shading, detail, size,
  background, palette, frames) said again in the text;
- quality noise from general image-model prompts ("masterpiece", "8k");
- artists, game titles and characters of existing games;
- the template's own rules (exclusive parameters, parameters that need another one);
- warnings: redundant words ("pixel art"), and the template's heuristic patterns.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

TEMPLATE_DIR = Path(__file__).resolve().parents[2] / "templates" / "pixellab"
FAMILIES = ("character", "animation", "object", "tileset", "image", "edit", "utility")


class FillError(ValueError):
    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("; ".join(self.problems))


def load_shared(tdir=None):
    return yaml.safe_load((Path(tdir or TEMPLATE_DIR) / "_shared.yaml").read_text())


def load_template(family, tdir=None):
    p = Path(tdir or TEMPLATE_DIR) / f"{family}.yaml"
    if not p.exists():
        raise FillError([f"no template {family!r}; families: {', '.join(FAMILIES)}"])
    t = yaml.safe_load(p.read_text())
    if t.get("family") != family or "version" not in t:
        raise FillError([f"{p}: family/version header missing"])
    return t


def read_direction(path, asset=None):
    """The ```pixellab``` block of an art-direction file (YAML). With `asset`, its sub-dict merged
    over the block's `common:` dict."""
    text = Path(path).read_text()
    m = re.search(r"```pixellab\s*\n(.*?)```", text, re.S)
    if not m:
        raise FillError([f"{path}: no ```pixellab``` block"])
    block = yaml.safe_load(m.group(1)) or {}
    if asset is None:
        return {k: v for k, v in block.items() if not isinstance(v, dict) or k in ("proportions",)}
    if asset not in block or not isinstance(block[asset], dict):
        raise FillError([f"{path}: no asset {asset!r} in the pixellab block ({', '.join(k for k, v in block.items() if isinstance(v, dict) and k != 'common')})"])
    return {**(block.get("common") or {}), **block[asset]}


def _words(s):
    return len(re.findall(r"[\w'-]+", s or ""))


def _check_value(name, spec, v, problems):
    if v is None:
        return None
    if "enum" in spec:
        allowed = spec["enum"]
        if v not in allowed and str(v) not in [str(a) for a in allowed]:
            problems.append(f"{name}={v!r} not one of {allowed}")
            return v
        return next(a for a in allowed if a == v or str(a) == str(v))
    t = spec.get("type")
    try:
        if t == "int":
            if isinstance(v, bool) or float(v) != int(float(v)):
                raise ValueError
            v = int(float(v))
        elif t == "float":
            v = float(v)
        elif t == "bool":
            if isinstance(v, str):
                if v.lower() not in ("true", "false", "yes", "no"):
                    raise ValueError
                v = v.lower() in ("true", "yes")
            v = bool(v)
        elif t == "str":
            v = str(v)
        elif t == "list":
            if isinstance(v, str):
                v = [s.strip() for s in v.split(",") if s.strip()]
            v = list(v)
            if "items" in spec:
                bad = [x for x in v if x not in spec["items"]]
                if bad:
                    problems.append(f"{name}: {bad} not in {spec['items']}")
    except (TypeError, ValueError):
        problems.append(f"{name}={v!r} is not a {t}")
        return v
    if t in ("int", "float"):
        if "min" in spec and v < spec["min"]:
            problems.append(f"{name}={v} below {spec['min']}")
        if "max" in spec and v > spec["max"]:
            problems.append(f"{name}={v} above {spec['max']}")
        if spec.get("multiple") and v % spec["multiple"]:
            problems.append(f"{name}={v} is not a multiple of {spec['multiple']} (pad the canvas, never rescale)")
    return v


def _long_side(params):
    sides = []
    for k in ("width", "height", "size", "tile_size"):
        v = params.get(k)
        if isinstance(v, dict):
            sides += [v.get("width", 0), v.get("height", 0)]
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            sides.append(v)
    return max(sides) if sides else None


def _budget(shared, side):
    table = shared["words_by_size"]
    if side is None:
        return table[-1][1]
    for limit, words in table:
        if side <= limit:
            return words
    return table[-1][1]


def _cond(inputs, params, key, want):
    v = params.get(key, inputs.get(key))
    if key == "anim_mode":
        v = params.get("mode", inputs.get("anim_mode"))
    if key == "tileset_mode":
        v = params.get("mode", inputs.get("tileset_mode"))
    if want == "nonzero":
        try:
            return bool(v) and float(v) != 0
        except (TypeError, ValueError):
            return False
    return v == want


def _apply_rules(t, tool, inputs, params, texts, problems, notes):
    def has(k):
        return params.get(k) is not None or bool(texts.get(k))
    for r in t.get("rules", []):
        if r.get("tool") != tool:
            continue
        why = f" ({r['why']})" if r.get("why") else ""
        if "if_set" in r and any(has(k) for k in r["if_set"]):
            for k in r.get("drop", []):
                if params.pop(k, None) is not None:
                    notes.append(f"dropped {k}{why}")
        if "one_of_max" in r and sum(has(k) for k in r["one_of_max"]) > 1:
            problems.append(f"give at most one of {r['one_of_max']}{why}")
        if "one_of" in r and not any(has(k) for k in r["one_of"]):
            problems.append(f"needs one of {r['one_of']}{why}")
        if "exclusive" in r and all(has(k) for k in r["exclusive"]):
            problems.append(f"{' and '.join(r['exclusive'])} cannot be given together{why}")
        for k, dep in (r.get("needs") or {}).items():
            if has(k) and not has(dep):
                problems.append(f"{k} needs {dep}{why}")
        for k, conds in (r.get("only_with") or {}).items():
            if has(k) and not all(_cond(inputs, params, ck, cv) for ck, cv in conds.items()):
                problems.append(f"{k} only with {conds}{why}")
        for k in r.get("required_texts", []):
            if not texts.get(k):
                problems.append(f"text {k} is required")
        w, h = params.get("width"), params.get("height")
        if w and h:
            if r.get("area_max") and w * h > r["area_max"]:
                problems.append(f"area {w}x{h} above {r['area_max']} px")
            if r.get("area_min") and w * h < r["area_min"]:
                problems.append(f"area {w}x{h} below {r['area_min']} px")
            if r.get("square_below") and min(w, h) < r["square_below"] and w != h:
                problems.append(f"{w}x{h}: must be square below {r['square_below']} px")
            if r.get("transparent_area_max") and params.get("no_background") and w * h > r["transparent_area_max"]:
                problems.append(f"no_background refused above {r['transparent_area_max']} px of area")


def check_text(name, text, tool_params, shared, template=None):
    """Errors and warnings for one text parameter."""
    errors, warnings = [], []
    low = text.lower()
    for choice, spec in shared["choices"].items():
        if set(spec["params"]) & set(tool_params):
            for pat in spec["patterns"]:
                m = re.search(pat, low)
                if m:
                    errors.append(f"{name}: '{m.group(0)}' repeats the {choice} choice, which is a parameter of this tool: say it once, there")
                    break
    for pat in shared["noise"]:
        m = re.search(pat, low)
        if m:
            errors.append(f"{name}: '{m.group(0)}' is general image-model noise; PixelLab takes no quality words")
    for pat in shared["banned_patterns"]:
        m = re.search(pat, text)
        if m:
            errors.append(f"{name}: '{m.group(0)}' names an artist, a work or a style source: describe the thing itself")
    for term in shared["banned_terms"]:
        m = re.search(r"\b" + term + r"\b", low)
        if m:
            errors.append(f"{name}: '{m.group(0)}' is an existing game, franchise or character: the plugin never recreates them")
    for pat in shared["redundant"]:
        m = re.search(pat, low)
        if m:
            warnings.append(f"{name}: '{m.group(0)}' is redundant on a pixel-art model")
    for pat in ((template or {}).get("warn_patterns") or {}).get(name, []):
        m = re.search(pat, low)
        if m:
            warnings.append(f"{name}: '{m.group(0)}' looks like a location, an object or appearance; the motion text takes movement only")
    return errors, warnings


def call_hash(tool, args):
    blob = json.dumps({"tool": tool, "args": args}, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def fill(family, inputs, tool=None, tdir=None, word_budgets=True):
    """Build one call. `inputs`: the art-direction block (fields and parameter values) with any
    overrides already merged. Returns a dict: tool, arguments (what the MCP tool receives),
    texts, template, template_version, template_status, hash, warnings, notes. Raises FillError."""
    t = load_template(family, tdir)
    shared = load_shared(tdir)
    tools = t["tools"]
    tool = tool or inputs.get("tool") or next(iter(tools))
    if tool not in tools:
        raise FillError([f"template {family} has no tool {tool!r}; it has {list(tools)}"])
    spec = tools[tool]
    problems, warnings, notes = [], [], []
    fields = t.get("fields", {})
    for f, fs in fields.items():
        v = inputs.get(f)
        if v is not None and not isinstance(v, str):
            problems.append(f"field {f} must be text")
        elif v and word_budgets and fs.get("max_words") and _words(v) > fs["max_words"]:
            problems.append(f"field {f}: {_words(v)} words, budget {fs['max_words']} ({fs.get('help', '')})")
    texts = {}
    for pname, order in (spec.get("texts") or {}).items():
        parts = [str(inputs[f]).strip().rstrip(".,; ") for f in order if inputs.get(f)]
        if parts:
            texts[pname] = ", ".join(parts)
    main = next(iter(spec.get("texts") or {}), None)
    if main == "description" and family in ("character", "object", "image"):
        for f, fs in fields.items():
            if fs.get("required") and not inputs.get(f):
                problems.append(f"field {f} is required ({fs.get('help', '')})")
    params = {}
    for pname, ps in (spec.get("params") or {}).items():
        v = inputs.get(pname, inputs.get(ps.get("from", pname)))
        if v is None:
            v = ps.get("default")
        v = _check_value(pname, ps, v, problems)
        if v is None:
            if ps.get("required"):
                problems.append(f"parameter {pname} is required (from {ps.get('from', pname)!r})")
            continue
        params[pname] = v
    for k, v in list(texts.items()) + [(k, v) for k, v in params.items() if isinstance(v, str)]:
        if re.search(r"<[^<>]{2,}>", v):
            problems.append(f"{k}: placeholder left unfilled: {re.search(r'<[^<>]{2,}>', v).group(0)}")
    _apply_rules(t, tool, inputs, params, texts, problems, notes)
    side = _long_side(params) or _long_side({"size": inputs.get("size")} if isinstance(inputs.get("size"), int) else {})
    budget = _budget(shared, side)
    if word_budgets and main and texts.get(main) and _words(texts[main]) > budget:
        problems.append(f"{main}: {_words(texts[main])} words, budget {budget} at {side} px (small images take short prompts)")
    for pname, text in texts.items():
        e, w = check_text(pname, text, list(spec.get("params") or {}), shared, t)
        problems += e
        warnings += w
    if problems:
        raise FillError(problems)
    args = {**texts, **params}
    return {"tool": tool, "arguments": args, "texts": texts, "template": family,
            "template_version": t["version"], "template_status": t.get("status", "untested"),
            "hash": call_hash(tool, args), "warnings": warnings, "notes": notes}


def plain(family, line, inputs, tool=None, tdir=None):
    """The control arm of the template test: the same parameters, the text replaced by one plain
    line in the first field, word budgets off (every other check still runs)."""
    t = load_template(family, tdir)
    blank = {k: v for k, v in inputs.items() if k not in t.get("fields", {})}
    blank[t.get("description_order", ["subject"])[0]] = line
    c = fill(family, blank, tool, tdir, word_budgets=False)
    c["template"] = f"{family}-plain"
    return c
