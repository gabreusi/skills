"""Strict YAML boundary (VAL-13). Unknown fields fail instead of being silently ignored.

`load(path)` returns a *resolved* spec: user fields plus private keys that start with
an underscore (`_palette`, `_profile`, `_light`, ...). Renderers only read resolved specs.
"""
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path

import yaml

from .errors import SpecError
from . import palette

TOP = set("""style mode canvas palette kind view light regions legend materials outline dither
overrides frames duration pivot loop allow_pivot_motion hardware repeat export warnings
intentional_pixels notes seed background review_thresholds color_budget hitbox particles
tiles scene name""".split())
FRAME = set("regions legend materials overrides duration pivot canvas palette intentional_pixels notes hitbox".split())
KINDS = ("sprite", "tile", "background", "effect", "particles", "scene", "tileset")
VIEWS = ("side", "top-down", "three-quarter", "isometric")
VOLUMES = ("sphere", "cylinder-x", "cylinder-y", "box", "flat", "heightmap")
DEFAULT_LIGHT = {"direction": [-1, -1, 1.5], "intensity": .8, "ambient": .2, "cast_shadow": False}


def keys(value, allowed, label):
    if not isinstance(value, dict):
        raise SpecError(f"{label} must be a mapping")
    unknown = set(value) - set(allowed)
    if unknown:
        raise SpecError(f"{label}: unknown fields {sorted(unknown)}")


def integer(value, label, minimum=None, maximum=None):
    if type(value) is not int or (minimum is not None and value < minimum) or (
            maximum is not None and value > maximum):
        raise SpecError(f"{label}: expected integer in {minimum}..{maximum}, got {value!r}")
    return value


def number(value, label, minimum=None, maximum=None):
    if type(value) not in (int, float) or not math.isfinite(value) or (
            minimum is not None and value < minimum) or (maximum is not None and value > maximum):
        raise SpecError(f"{label}: invalid finite number {value!r} (range {minimum}..{maximum})")
    return value


def vector(value, n, label, positive=False, integers=False):
    if not isinstance(value, (list, tuple)) or len(value) != n:
        raise SpecError(f"{label}: needs {n} values, got {value!r}")
    for c in value:
        (integer if integers else number)(c, label, 1 if positive else None)
    return list(value)


def read_yaml(path):
    try:
        data = yaml.safe_load(Path(path).read_text())
    except (OSError, yaml.YAMLError) as exc:
        raise SpecError(f"Cannot read YAML {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SpecError(f"{path}: expected a YAML mapping")
    return data


def load_profile(style):
    if not isinstance(style, str) or not style or "/" in style or "." in style:
        raise SpecError(f"Invalid style id {style!r}")
    try:
        return json.loads((palette.ROOT / "styles" / (style + ".json")).read_text())
    except (OSError, ValueError) as exc:
        raise SpecError(f"Unknown style: {style} (see styles/*.json)") from exc


def light_config(value, base):
    """Resolve inline light or {file: ...}. Returns (light, resolved path or None)."""
    path = None
    if isinstance(value, dict) and "file" in value:
        keys(value, {"file"}, "light reference")
        path = (Path(base) / value["file"]).resolve()
        if not path.is_file():
            raise SpecError(f"Light file not found: {path}", "VAL-15")
        value = read_yaml(path)
    keys(value, {"direction", "intensity", "ambient", "rim", "cast_shadow"}, "light")
    light = {**deepcopy(DEFAULT_LIGHT), **deepcopy(value)}
    vector(light["direction"], 3, "light.direction")
    if sum(c * c for c in light["direction"]) < 1e-12 or light["direction"][2] <= 0:
        raise SpecError("light.direction must be nonzero and point toward the viewer (z>0)")
    for key in ("intensity", "ambient"):
        number(light[key], f"light.{key}", 0, 1)
    if type(light["cast_shadow"]) is not bool:
        raise SpecError("light.cast_shadow must be true/false")
    if light.get("rim") is not None:
        keys(light["rim"], {"direction", "intensity", "power"}, "light.rim")
        rim = {"direction": [1, -1, .2], "intensity": .2, "power": 2, **light["rim"]}
        vector(rim["direction"], 3, "light.rim.direction")
        if sum(x * x for x in rim["direction"]) == 0:
            raise SpecError("light.rim.direction cannot be zero")
        number(rim["intensity"], "light.rim.intensity", 0, 1)
        number(rim["power"], "light.rim.power", .1, 128)
        light["rim"] = rim
    else:
        light.pop("rim", None)
    return light, path


def light_hash(light):
    return hashlib.sha256(json.dumps(light, sort_keys=True).encode()).hexdigest()[:16]


def load(path):
    path = Path(path).resolve()
    return prepare(read_yaml(path), path.parent, path)


def prepare(raw, base=None, path=None):
    base = Path(base or palette.ROOT)
    keys(raw, TOP, "spec")
    s = deepcopy(raw)
    for name in ("style", "canvas", "palette"):
        if name not in s:
            raise SpecError(f"Missing required field: {name}")
    profile = load_profile(s["style"])
    defaults = {"mode": "inspired", "kind": "sprite", "view": "three-quarter", "light": {},
                "outline": "selout", "dither": "none", "overrides": [], "duration": 100,
                "loop": True, "allow_pivot_motion": False, "hardware": {}, "repeat": [],
                "export": {"mode": "P", "scale": 1}, "warnings": {}, "intentional_pixels": [],
                "review_thresholds": {}, "background": profile.get("background", "#202830"),
                "name": Path(path).stem if path else "asset"}
    for k, v in defaults.items():
        s.setdefault(k, deepcopy(v))
    if s["mode"] not in ("inspired", "strict"):
        raise SpecError("mode must be strict or inspired")
    if s["mode"] == "strict" and not profile.get("modes", {}).get("strict", {}).get("supported", False):
        raise SpecError(f"Style {s['style']} has no verified strict profile; use mode: inspired")
    if s["kind"] not in KINDS:
        raise SpecError(f"Unknown kind {s['kind']!r}; expected one of {KINDS}")
    if s["view"] not in VIEWS:
        raise SpecError(f"Unknown view {s['view']!r}; expected one of {VIEWS}")
    w, h = vector(s["canvas"], 2, "canvas", positive=True, integers=True)
    if w * h > 4194304:
        raise SpecError("Canvas exceeds the 4,194,304-pixel safety budget")
    colors = palette.load(s["palette"], base)
    if len(colors) > 256:
        raise SpecError("Select at most 256 asset palette entries")
    s["_palette"], s["_profile"] = colors, profile
    s["_base"], s["_path"] = str(base), str(path or "")
    s["_light"], lp = light_config(s["light"], base)
    s["_light_path"] = str(lp) if lp else None
    s["_light_hash"] = light_hash(s["_light"])
    s.setdefault("pivot", [w // 2, h - 1])
    vector(s["pivot"], 2, "pivot", integers=True)
    integer(s["duration"], "duration", 1, 655350)
    for name in ("loop", "allow_pivot_motion"):
        if type(s[name]) is not bool:
            raise SpecError(f"{name}: must be true/false")
    s.setdefault("seed", 0)
    integer(s["seed"], "seed", 0, 2**32 - 1)
    if s["dither"] not in ("none", "bayer2", "bayer4"):
        raise SpecError("dither must be none, bayer2 or bayer4")
    if isinstance(s["outline"], str):
        s["outline"] = {"mode": s["outline"]}
    keys(s["outline"], {"mode", "index"}, "outline")
    s["outline"].setdefault("mode", "selout")
    if s["outline"]["mode"] not in ("none", "dark", "selout"):
        raise SpecError("outline must be none, dark or selout")
    s["outline"].setdefault("index", 0)
    _index(s["outline"]["index"], colors, "outline.index")
    keys(s["export"], {"mode", "scale"}, "export")
    s["export"].setdefault("mode", "P")
    s["export"].setdefault("scale", 1)
    if s["export"]["mode"] not in ("P", "RGBA"):
        raise SpecError("export.mode must be P or RGBA")
    if type(s["export"]["scale"]) is not int or s["export"]["scale"] != 1:
        raise SpecError("Asset export must be 1x; use preview for enlargements", "VAL-12")
    if not isinstance(s["repeat"], list) or any(x not in ("x", "y") for x in s["repeat"]):
        raise SpecError("repeat must list the axes x and/or y")
    if not isinstance(s["warnings"], dict) or any(
            not isinstance(k, str) or not isinstance(v, str) or len(v.strip()) < 12
            for k, v in s["warnings"].items()):
        raise SpecError("warnings maps rule IDs to a specific justification (>=12 chars)")
    palette.rgb(s["background"])
    keys(s["review_thresholds"], {"ramp_delta", "background_delta", "pillow_corr"}, "review_thresholds")
    for k, v in s["review_thresholds"].items():
        number(v, f"review_thresholds.{k}", 0, 1)
    if "color_budget" in s:
        integer(s["color_budget"], "color_budget", 1, 256)
    _points(s.get("intentional_pixels", []), w, h, "intentional_pixels")
    if "hitbox" in s:
        vector(s["hitbox"], 4, "hitbox", integers=True)
    _hardware(s)
    if s["kind"] in ("particles", "tileset", "scene") and "regions" not in s:
        block = {"particles": "particles", "tileset": "tiles", "scene": "scene"}[s["kind"]]
        if block not in s:
            raise SpecError(f"kind {s['kind']} requires a `{block}` block")
        _materials(s, colors)
    else:
        _regions(s)
    if "frames" in s:
        if not isinstance(s["frames"], list) or not s["frames"]:
            raise SpecError("frames must be a nonempty list")
        for frame in s["frames"]:
            keys(frame, FRAME, "frame")
    return s


def _index(index, colors, label):
    if type(index) is not int or not 0 <= index < len(colors):
        raise SpecError(f"{label}: palette index {index!r} out of range 0..{len(colors) - 1}", "VAL-01")


def _points(points, w, h, label):
    if not isinstance(points, list):
        raise SpecError(f"{label} must be a list of [x, y]")
    for xy in points:
        vector(xy, 2, label, integers=True)
        if not (0 <= xy[0] < w and 0 <= xy[1] < h):
            raise SpecError(f"{label}: {xy} outside canvas", x=xy[0], y=xy[1])


def _hardware(s):
    hw = s["hardware"]
    keys(hw, {"sprites", "palettes", "grid", "notes"}, "hardware")
    w, h = s["canvas"]
    for i, bank in enumerate(hw.get("palettes", [])):
        if not isinstance(bank, list) or not bank:
            raise SpecError(f"hardware.palettes[{i}] must be a list of palette indices")
        for index in bank:
            _index(index, s["_palette"], f"hardware.palettes[{i}]")
    for i, unit in enumerate(hw.get("sprites", [])):
        keys(unit, {"x", "y", "w", "h", "palette"}, f"hardware.sprites[{i}]")
        for k in ("x", "y", "w", "h"):
            integer(unit.get(k), f"hardware.sprites[{i}].{k}", 1 if k in "wh" else -256)
        unit.setdefault("palette", 0)
        integer(unit["palette"], f"hardware.sprites[{i}].palette", 0, max(0, len(hw.get("palettes", [[]])) - 1))
    if "grid" in hw:
        vector(hw["grid"], 2, "hardware.grid", positive=True, integers=True)


def _volume(vol, name, w, h):
    if isinstance(vol, str):
        vol = {"type": vol}
    keys(vol, {"type", "bounds", "heightmap", "height", "normal"}, f"{name}.volume")
    if vol.get("type") not in VOLUMES:
        raise SpecError(f"{name}: unknown volume {vol.get('type')!r}; expected one of {VOLUMES}")
    if "bounds" in vol:
        vector(vol["bounds"], 4, f"{name}.volume.bounds")
        if min(vol["bounds"][2:]) <= 0:
            raise SpecError(f"{name}: volume bounds width/height must be > 0")
    if "height" in vol:
        number(vol["height"], f"{name}.volume.height", 0)
    if "normal" in vol:
        vector(vol["normal"], 3, f"{name}.volume.normal")
        if sum(c * c for c in vol["normal"]) == 0:
            raise SpecError(f"{name}: volume normal cannot be zero")
    if vol["type"] == "heightmap":
        hm = vol.get("heightmap")
        if isinstance(hm, str):  # rows of digits 0-9, one char per pixel
            rows = hm.strip("\n").splitlines()
            if len(rows) != h or any(len(r) != w or not r.isdigit() for r in rows):
                raise SpecError(f"{name}: heightmap text must be {w}x{h} digits")
            hm = [[int(c) for c in r] for r in rows]
            vol["heightmap"] = hm
        if not isinstance(hm, list) or len(hm) != h or any(not isinstance(r, list) or len(r) != w for r in hm):
            raise SpecError(f"{name}: heightmap must match the full canvas {w}x{h}")
        for row in hm:
            for value in row:
                number(value, f"{name}.heightmap", 0)
    return vol


def _materials(s, colors):
    mats = s.get("materials", {})
    if not isinstance(mats, dict):
        raise SpecError("materials must be a mapping")
    w, h = s["canvas"]
    for name, mat in mats.items():
        keys(mat, {"ramp", "volume", "emission", "occlusion", "specular", "bias", "outline", "notes"},
             f"material {name}")
        if not isinstance(mat.get("outline", True), bool):
            raise SpecError(f"{name}.outline must be true or false (false = keep this material out of the outline)")
        if not isinstance(mat.get("ramp"), list) or not mat["ramp"]:
            raise SpecError(f"material {name}: nonempty ramp (palette indices, dark to light) required")
        for index in mat["ramp"]:
            _index(index, colors, f"material {name}.ramp")
        mat["volume"] = _volume(mat.get("volume", "flat"), f"material {name}", w, h)
        for prop in ("emission", "occlusion"):
            if prop in mat:
                number(mat[prop], f"{name}.{prop}", 0, 1)
        if "bias" in mat:  # local value: shifts the light level before quantization
            number(mat["bias"], f"{name}.bias", -1, 1)
        if "specular" in mat:
            keys(mat["specular"], {"intensity", "power"}, f"{name}.specular")
            mat["specular"].setdefault("intensity", .2)
            mat["specular"].setdefault("power", 16)
            number(mat["specular"]["intensity"], f"{name}.specular.intensity", 0, 1)
            number(mat["specular"]["power"], f"{name}.specular.power", 1, 128)
    s["materials"] = mats


def _regions(s):
    w, h = s["canvas"]
    colors = s["_palette"]
    for k in ("regions", "legend", "materials"):
        if k not in s:
            raise SpecError(f"Missing {k}")
    if not isinstance(s["regions"], str):
        raise SpecError("regions must be an ASCII text block")
    rows = s["regions"].strip("\n").splitlines()
    if len(rows) != h or any(len(row) != w for row in rows):
        bad = next((i for i, r in enumerate(rows) if len(r) != w), len(rows))
        raise SpecError(f"Region grid must be exactly {w}x{h}; got {len(rows)} rows, row {bad} wrong",
                        y=min(bad, h - 1))
    if any(ord(c) > 127 for row in rows for c in row):
        raise SpecError("regions must be ASCII")
    if not isinstance(s["legend"], dict) or any(
            not isinstance(c, str) or len(c) != 1 or c == "." for c in s["legend"]):
        raise SpecError("legend keys must be single non-dot characters")
    _materials(s, colors)
    if not s["materials"]:
        raise SpecError("materials must be a nonempty mapping")
    unknown = set("".join(rows)) - set(s["legend"]) - {"."}
    if unknown:
        raise SpecError(f"Undefined region characters: {sorted(unknown)}")
    missing = [n for n in s["legend"].values() if n not in s["materials"]]
    if missing:
        raise SpecError(f"Legend refers to undefined materials: {missing}")
    s["regions"] = "\n".join(rows)
    if not isinstance(s["overrides"], list):
        raise SpecError("overrides must be a list of [x, y, index]")
    for patch in s["overrides"]:
        vector(patch, 3, "override", integers=True)
        x, y, index = patch
        if not (0 <= x < w and 0 <= y < h):
            raise SpecError(f"Override {patch} outside canvas", x=x, y=y)
        if index != -1:  # -1 clears a pixel to transparency
            _index(index, colors, "override")
    if s["export"]["mode"] == "P" and len(colors) == 256:
        raise SpecError("P export with transparency needs <=255 palette colors; use RGBA")


def frames(s):
    """Expand `frames` patches into fully resolved per-frame specs (VAL-09/VAL-10)."""
    if "frames" not in s:
        return [s]
    raw = {k: deepcopy(v) for k, v in s.items() if not k.startswith("_") and k != "frames"}
    raw["light"] = {"file": s["_light_path"]} if s["_light_path"] else s["light"]
    result = []
    for index, patch in enumerate(s["frames"]):
        if "canvas" in patch and patch["canvas"] != s["canvas"]:
            raise SpecError("Frame canvas differs from the animation canvas", "VAL-09", frame=index)
        if "palette" in patch and palette.load(patch["palette"], s["_base"]) != s["_palette"]:
            raise SpecError("Frame palette differs from the animation palette", "VAL-09", frame=index)
        if patch.get("pivot", s["pivot"]) != s["pivot"] and not s["allow_pivot_motion"]:
            raise SpecError("Frame pivot moved without allow_pivot_motion: true", "VAL-10", frame=index)
        merged = {**deepcopy(raw), **deepcopy(patch)}
        if "materials" in patch:  # material patches merge per material, not wholesale
            merged["materials"] = {**deepcopy(raw.get("materials", {})), **deepcopy(patch["materials"])}
        if "overrides" in patch:  # frame overrides are applied after the top-level ones
            merged["overrides"] = deepcopy(raw.get("overrides", [])) + deepcopy(patch["overrides"])
        frame = prepare(merged, s["_base"], s["_path"] or None)
        frame["_frame"] = index
        result.append(frame)
    return result
