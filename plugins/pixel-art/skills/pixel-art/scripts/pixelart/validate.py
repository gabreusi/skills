"""Validator: reads real images (decoded PNG bytes) plus the resolved spec and profile.

ERROR ids (block delivery): VAL-01..VAL-15. WARN ids (justify in `warnings:` or fix):
ALG-06 jaggies, ALG-07 banding, ALG-08 pillow shading, ALG-09 contrast, ALG-10 palette
economy, ALG-11 ramp order, ALG-12 orphans, ENV-02/ENV-06 seams and depth, FMT-04 GIF timing.
Heuristics are triage, not proof of quality (rule ids: research/INDEX.md).
"""
import io

import numpy as np
from PIL import Image

from .errors import Diagnostic
from . import palette as pal

MAX_REPORTS = 6  # per rule, to keep reports readable


# ---------------------------------------------------------------- decoding
def decode(data_or_image):
    image = data_or_image
    if isinstance(data_or_image, (bytes, bytearray)):
        image = Image.open(io.BytesIO(data_or_image))
        image.load()
    plte = None
    if image.mode == "P":
        plte = bytes(image.getpalette() or [])
    rgba = np.asarray(image.convert("RGBA"))
    return rgba, plte, image.mode


class Report:
    def __init__(self):
        self.items = []
        self._count = {}

    def add(self, rule, message, *pos, x=None, y=None, frame=None):
        """add(rule, msg, [severity], [x, y, frame]) - severity is optional and must be a str."""
        pos = list(pos)
        severity = pos.pop(0) if pos and isinstance(pos[0], str) else "ERROR"
        if severity not in ("ERROR", "WARN"):
            raise ValueError(f"bad severity {severity!r}")
        pos += [0] * (3 - len(pos))
        x = pos[0] if x is None else x
        y = pos[1] if y is None else y
        frame = pos[2] if frame is None else frame
        n = self._count.get((rule, severity), 0)
        self._count[(rule, severity)] = n + 1
        if n < MAX_REPORTS:
            self.items.append(Diagnostic(rule, message, severity, int(x), int(y), int(frame)))
        elif n == MAX_REPORTS:
            self.items.append(Diagnostic(rule, "further occurrences suppressed", severity, 0, 0, int(frame)))


# ---------------------------------------------------------------- entry point
def validate(images, s=None, asset=None, profile=None, palette_colors=None):
    """images: list of PNG bytes or PIL images (one per frame). Returns list[Diagnostic]."""
    rep = Report()
    profile = profile or (s or {}).get("_profile", {})
    colors = palette_colors or (s or {}).get("_palette")
    decoded = [decode(im) for im in images]
    if not decoded:
        rep.add("VAL-13", "no image to validate")
        return rep.items
    rgbas = [d[0] for d in decoded]
    _frames_contract(rep, decoded, s, asset)
    _scale(rep, rgbas, s, asset)
    allow_alpha = profile.get("allow_partial_alpha", False)
    index_maps = []
    for f, rgba in enumerate(rgbas):
        alpha = rgba[..., 3]
        if not allow_alpha:
            bad = np.argwhere((alpha > 0) & (alpha < 255))
            if len(bad):
                y, x = bad[0]
                rep.add("VAL-02", f"{len(bad)} pixels with partial alpha (first a={alpha[y, x]})", x=x, y=y, frame=f)
        index_maps.append(_index_map(rep, rgba, colors, f))
    if s is not None and s.get("mode") == "strict":
        _strict(rep, index_maps, s, profile, colors)
    if asset is not None and "seam_check" in asset.extra:
        for msg, x, y in asset.extra["seam_check"](images):
            rep.add("VAL-11", msg, x=x, y=y)
    if asset is not None and "layer_check" in asset.extra:
        errors, warns = asset.extra["layer_check"]()
        for msg, x, y in errors:
            rep.add("VAL-11", msg, x=x, y=y)
        for msg, x, y in warns:
            rep.add("ENV-06", msg, "WARN", x, y)
    if s is not None:
        _repeat(rep, rgbas, s, asset)
        _light(rep, s, asset)
        _warnings(rep, index_maps, rgbas, s, asset, colors, profile)
    out = rep.items
    justified = (s or {}).get("warnings", {})
    return [Diagnostic(d.id, d.message, d.severity, d.x, d.y, d.frame,
                       justified.get(d.id, "") if d.severity == "WARN" else "") for d in out]


def _index_map(rep, rgba, colors, f):
    """Map opaque RGB to palette index (first match); -1 transparent; VAL-01 for strangers."""
    h, w = rgba.shape[:2]
    out = np.full((h, w), -1, int)
    opaque = rgba[..., 3] > 0
    if colors is None:
        uniq = {tuple(c) for c in rgba[opaque][:, :3]}
        colors = sorted(uniq)
    lut = {}
    for i, c in enumerate(colors):
        lut.setdefault(tuple(int(v) for v in c), i)
    codes = rgba[..., 0].astype(np.int64) << 16 | rgba[..., 1].astype(np.int64) << 8 | rgba[..., 2]
    for code in np.unique(codes[opaque]):
        rgb = (int(code) >> 16, (int(code) >> 8) & 255, int(code) & 255)
        sel = opaque & (codes == code)
        if rgb in lut:
            out[sel] = lut[rgb]
        else:
            y, x = np.argwhere(sel)[0]
            rep.add("VAL-01", f"color {pal.hexcolor(rgb)} not in asset palette ({int(sel.sum())} px)", x=x, y=y, frame=f)
    return out


# ---------------------------------------------------------------- frames and scale
def _frames_contract(rep, decoded, s, asset):
    h0, w0 = decoded[0][0].shape[:2]
    for f, (rgba, plte, mode) in enumerate(decoded):
        if rgba.shape[:2] != (h0, w0):
            rep.add("VAL-09", f"frame size {rgba.shape[1]}x{rgba.shape[0]} differs from {w0}x{h0}", frame=f)
        if mode != decoded[0][2]:
            rep.add("VAL-09", f"frame mode {mode} differs from {decoded[0][2]}", frame=f)
        elif plte is not None and plte != decoded[0][1]:
            rep.add("VAL-09", "indexed palette (PLTE) differs from frame 0", frame=f)
    if asset is not None and s is not None and s["kind"] in ("sprite", "effect", "particles"):
        p0 = tuple(s["pivot"])
        for f, fr in enumerate(asset.frames):
            if tuple(fr.pivot) != p0 and not s.get("allow_pivot_motion"):
                rep.add("VAL-10", f"pivot {fr.pivot} differs from {p0} without allow_pivot_motion",
                        x=fr.pivot[0], y=fr.pivot[1], frame=f)


def _upscaled(rgba):
    """Smallest k>=2 such that the image is made of uniform kxk blocks (a nearest upscale)."""
    h, w = rgba.shape[:2]
    for k in range(2, 9):
        if h % k or w % k or h // k < 2 or w // k < 2:
            continue
        small = rgba[::k, ::k]
        if np.array_equal(np.repeat(np.repeat(small, k, 0), k, 1), rgba):
            return k
    return None


def _scale(rep, rgbas, s, asset):
    expected = None
    if asset is not None and "expected_size" in asset.extra:
        expected = tuple(asset.extra["expected_size"])
    elif s is not None and s["kind"] not in ("tileset",):
        expected = tuple(s["canvas"])
    for f, rgba in enumerate(rgbas):
        h, w = rgba.shape[:2]
        if expected and (w, h) != expected:
            kx, ky = w / expected[0], h / expected[1]
            rep.add("VAL-12", f"image {w}x{h} is not the native {expected[0]}x{expected[1]} grid "
                              f"(factor {kx:.3g}x{ky:.3g}; non-integer factors create mixels)", frame=f)
        opaque = rgba[..., 3] > 0
        if opaque.sum() >= 16:
            k = _upscaled(rgba)
            if k:
                rep.add("VAL-12", f"image is a {k}x nearest-neighbour upscale; export at 1x", frame=f)
        if f > 0:
            break


# ---------------------------------------------------------------- strict hardware
def _colors(index_map, x=0, y=0, w=None, h=None):
    sub = index_map[y:y + h if h else None, x:x + w if w else None]
    return set(int(v) for v in np.unique(sub) if v >= 0), bool((sub < 0).any())


def _strict(rep, index_maps, s, profile, colors):
    st = profile.get("modes", {}).get("strict", {})
    hw = dict(s.get("hardware", {}))
    first = {}
    for i, c in enumerate(colors):
        first.setdefault(tuple(c), i)
    canon = [first[tuple(c)] for c in colors]  # duplicate RGB entries (NES blacks) share one index
    if hw.get("palettes"):
        hw["palettes"] = [[canon[i] for i in bank] for bank in hw["palettes"]]
    used = set()
    for m in index_maps:
        used |= _colors(m)[0]
    # VAL-14: representability in the hardware colour space
    space = st.get("color_space")
    if space:
        if space["type"] == "table":
            table = {pal.rgb(c) for c in pal.load(space["palette"])}
            for i in sorted(used):
                if tuple(colors[i]) not in table:
                    rep.add("VAL-14", f"palette index {i} {pal.hexcolor(colors[i])} is not a {space['palette']} hardware color")
        elif space["type"] == "bits":
            for i in sorted(used):
                c = np.array(colors[i])
                if not np.array_equal(pal.quantize_rgb(c, space["bits"]), c):
                    rep.add("VAL-14", f"index {i} {pal.hexcolor(colors[i])} not representable in "
                                      f"RGB{space['bits'] * 3 // 3}{space['bits']}{space['bits']} canonical levels")
    budget = st.get("max_colors")
    if budget and len(used) > budget:
        rep.add("VAL-03", f"{len(used)} opaque colors used; strict profile allows {budget}")
    kind = s["kind"]
    sprite = st.get("sprite")
    if sprite and kind in ("sprite", "effect", "particles"):
        _strict_sprites(rep, index_maps, s, sprite, hw)
    tile = st.get("tile")
    if tile and kind in ("tile", "background", "tileset", "scene"):
        _strict_tiles(rep, index_maps, s, tile, st.get("attribute"))
    attr = st.get("attribute")
    if attr and attr.get("applies_to_all_kinds"):
        _strict_attributes(rep, index_maps, attr)
    line = st.get("line_colors")
    if line:
        for f, m in enumerate(index_maps):
            for y in range(m.shape[0]):
                n = len(_colors(m, 0, y, None, 1)[0])
                if n > line:
                    rep.add("VAL-06", f"row has {n} colors; profile allows {line} per line", y=y, frame=f)


def _strict_sprites(rep, index_maps, s, cfg, hw):
    units = hw.get("sprites")
    w, h = s["canvas"]
    if not units:
        sw, sh = cfg["sizes"][0]
        hint = [{"x": x, "y": y, "w": sw, "h": sh, "palette": 0} for y in range(0, h, sh) for x in range(0, w, sw)][:4]
        rep.add("VAL-08", f"strict sprite needs hardware.sprites (OBJ units). e.g. {hint}")
        return
    banks = hw.get("palettes")
    if not banks:
        rep.add("VAL-14", "strict sprite needs hardware.palettes (banks of palette indices)")
        banks = []
    if len(banks) > cfg["banks"]:
        rep.add("VAL-14", f"{len(banks)} palette banks declared; hardware has {cfg['banks']}")
    for b, bank in enumerate(banks):
        if len(bank) > cfg["colors"]:
            rep.add("VAL-14", f"bank {b} has {len(bank)} opaque colors; limit {cfg['colors']}")
    sizes = [tuple(x) for x in cfg["sizes"]]
    seen = {(u["w"], u["h"]) for u in units}
    if cfg.get("size_global") and len(seen) > 1:
        rep.add("VAL-07", f"hardware uses one global sprite size; spec mixes {sorted(seen)}")
    if cfg.get("size_pair") and len(seen) > 2:
        rep.add("VAL-07", f"hardware selects two sizes per frame; spec uses {sorted(seen)}")
    if len(units) > cfg.get("total", 10**9):
        rep.add("VAL-08", f"{len(units)} OBJ units exceed the {cfg['total']} available")
    for f, m in enumerate(index_maps):
        covered = np.zeros(m.shape, bool)
        for i, u in enumerate(units):
            if (u["w"], u["h"]) not in sizes:
                rep.add("VAL-07", f"unit {i} size {u['w']}x{u['h']} not in {sizes}", u["x"], u["y"], f)
            x0, y0 = max(u["x"], 0), max(u["y"], 0)
            sub = m[y0:u["y"] + u["h"], x0:u["x"] + u["w"]]
            covered[y0:u["y"] + u["h"], x0:u["x"] + u["w"]] = True
            cols = set(int(v) for v in np.unique(sub) if v >= 0)
            if len(cols) > cfg["colors"]:
                rep.add("VAL-03", f"unit {i} uses {len(cols)} opaque colors; limit {cfg['colors']}", u["x"], u["y"], f)
            if banks and u["palette"] < len(banks) and not cols <= set(banks[u["palette"]]):
                extra = sorted(cols - set(banks[u["palette"]]))
                rep.add("VAL-14", f"unit {i} uses indices {extra} outside bank {u['palette']}", u["x"], u["y"], f)
            if cfg.get("line_colors"):
                for yy in range(sub.shape[0]):
                    n = len(set(int(v) for v in np.unique(sub[yy]) if v >= 0))
                    if n > cfg["line_colors"]:
                        rep.add("VAL-06", f"unit {i} row has {n} colors; one color register per line",
                                u["x"], y0 + yy, f)
        stray = (m >= 0) & ~covered
        if stray.any():
            y, x = np.argwhere(stray)[0]
            rep.add("VAL-07", f"{int(stray.sum())} opaque pixels outside every OBJ unit", x, y, f)
        rows = m.shape[0]
        for y in range(rows):
            hit = [u for u in units if u["y"] <= y < u["y"] + u["h"]]
            if len(hit) > cfg.get("per_scanline", 10**9):
                rep.add("VAL-08", f"{len(hit)} OBJ units on scanline; limit {cfg['per_scanline']}", 0, y, f)
            slivers = sum(-(-u["w"] // 8) for u in hit)
            if slivers > cfg.get("slivers_per_scanline", 10**9):
                rep.add("VAL-08", f"{slivers} 8px slivers on scanline; limit {cfg['slivers_per_scanline']}", 0, y, f)


def _strict_tiles(rep, index_maps, s, tile, attr):
    tw, th = tile["size"]
    for f, m in enumerate(index_maps):
        h, w = m.shape
        if w % tw or h % th:
            rep.add("VAL-07", f"{w}x{h} is not aligned to the {tw}x{th} tile grid", frame=f)
        for y in range(0, h - h % th, th):
            for x in range(0, w - w % tw, tw):
                cols, transp = _colors(m, x, y, tw, th)
                n = len(cols) + (1 if transp and tile.get("count_transparent", True) else 0)
                if n > tile["colors"]:
                    rep.add("VAL-04", f"tile uses {n} colors (incl. transparent/backdrop); limit {tile['colors']}", x, y, f)
    if attr:
        _strict_attributes(rep, index_maps, attr)


def _strict_attributes(rep, index_maps, attr):
    aw, ah = attr["size"]
    groups = [set(g) for g in attr.get("groups", [])]
    free = set(attr.get("group_free", []))
    for f, m in enumerate(index_maps):
        h, w = m.shape
        for y in range(0, h, ah):
            for x in range(0, w, aw):
                cols, transp = _colors(m, x, y, aw, ah)
                n = len(cols) + (1 if transp and attr.get("count_transparent", True) else 0)
                if n > attr["colors"]:
                    cw, ch = min(aw, w - x), min(ah, h - y)
                    clip = f" (clipped to {cw}x{ch} by the canvas)" if (cw, ch) != (aw, ah) else ""
                    rep.add("VAL-05", f"attribute area {aw}x{ah} at ({x},{y}){clip} uses {n} colors"
                                      f"{' (incl. transparent/backdrop)' if transp and attr.get('count_transparent', True) else ''}"
                                      f"; limit {attr['colors']}", x, y, f)
                if groups:
                    fixed = cols - free
                    if fixed and not any(fixed <= g for g in groups):
                        rep.add("VAL-05", f"cell mixes colors {sorted(fixed)} from different BRIGHT groups", x, y, f)


# ---------------------------------------------------------------- seams and light
def _repeat(rep, rgbas, s, asset):
    axes = s.get("repeat") or []
    if not axes or s["kind"] in ("tileset", "scene"):
        return
    rgba = rgbas[0]
    a = rgba[..., 3]
    if "x" in axes and not np.array_equal(a[:, 0] > 0, a[:, -1] > 0):
        y = int(np.argmax((a[:, 0] > 0) != (a[:, -1] > 0)))
        rep.add("VAL-11", "repeat x: left/right edge coverage differs (hole at the seam)", 0, y)
    if "y" in axes and not np.array_equal(a[0] > 0, a[-1] > 0):
        x = int(np.argmax((a[0] > 0) != (a[-1] > 0)))
        rep.add("VAL-11", "repeat y: top/bottom edge coverage differs (hole at the seam)", x, 0)
    if "regions" in s:
        from . import render
        h, w = rgba.shape[:2]
        regions = render.region_grid(s["regions"])
        n = 5  # 5x5 periodic copies; the inner 3x3 are free of canvas-border effects
        tiled = np.tile(regions, (n, n))
        sub = {**s, "regions": "\n".join("".join(r) for r in tiled), "canvas": [n * w, n * h],
               "overrides": [], "materials": render._tile_materials(s["materials"], (h, w), n)}
        idx, mask = render.buffers(sub, tiled)[:2]
        cell = lambda i, j: (idx[j * h:(j + 1) * h, i * w:(i + 1) * w], mask[j * h:(j + 1) * h, i * w:(i + 1) * w])
        ref = cell(2, 2)
        for j in (1, 2, 3):
            for i in (1, 2, 3):
                ci, cm = cell(i, j)
                if not (np.array_equal(ci, ref[0]) and np.array_equal(cm, ref[1])):
                    y, x = np.argwhere((ci != ref[0]) | (cm != ref[1]))[0]
                    rep.add("VAL-11", f"lighting/volume is not periodic: copy ({i},{j}) of a repeat differs "
                                      "(use flat/heightmap volumes or explicit per-tile bounds)", x, y)
                    return


def _light(rep, s, asset):
    if asset is None:
        return
    paths = asset.extra.get("light_refs")
    if paths:
        ref = (s.get("_light_path"), s["_light_hash"])
        for name, path, digest in paths:
            if digest != ref[1] or path != ref[0]:
                rep.add("VAL-15", f"component {name} uses light {path or 'inline'} ({digest}); "
                                  f"scene uses {ref[0] or 'inline'} ({ref[1]})")


# ---------------------------------------------------------------- heuristics (WARN)
def _lab(colors):
    return pal.to_oklab(colors) if colors is not None and len(colors) else np.zeros((0, 3))


def _warnings(rep, index_maps, rgbas, s, asset, colors, profile):
    lab = _lab(colors)
    L = lab[:, 0] if len(lab) else np.zeros(0)
    thr = {"ramp_delta": .04, "background_delta": .12, "pillow_corr": .75, **s.get("review_thresholds", {})}
    kind = s["kind"]
    # ALG-11 / ALG-09 on declared ramps
    for name, mat in s.get("materials", {}).items():
        ramp = mat["ramp"]
        for a, b in zip(ramp, ramp[1:]):
            d = L[b] - L[a]
            if d <= 0:
                rep.add("ALG-11", f"material {name}: ramp not ordered dark->light ({a}->{b}, dL={d:+.3f})", "WARN")
            elif d < thr["ramp_delta"]:
                rep.add("ALG-09", f"material {name}: ramp steps {a}->{b} differ by dL={d:.3f} < {thr['ramp_delta']}", "WARN")
    used = set()
    for m in index_maps:
        used |= set(int(v) for v in np.unique(m) if v >= 0)
    # ALG-10 palette economy
    budget = s.get("color_budget") or profile.get("modes", {}).get(s["mode"], {}).get("color_budget")
    if budget and len(used) > budget:
        rep.add("ALG-10", f"{len(used)} colors used; budget {budget}", "WARN")
    ul = sorted(used)
    for i, a in enumerate(ul):
        for b in ul[i + 1:]:
            if np.linalg.norm(lab[a] - lab[b]) < .03:
                rep.add("ALG-10", f"indices {a} and {b} are near-duplicates (dE OKLab<0.03)", "WARN")
    intentional = {tuple(p) for p in s.get("intentional_pixels", [])}
    frames = asset.frames if asset is not None else [None] * len(index_maps)
    for f, m in enumerate(index_maps):
        fr = frames[f] if f < len(frames) else None
        mask = m >= 0
        extra_ok = set(getattr(fr, "intentional", None) or ()) if fr is not None else set()
        _orphans(rep, mask, intentional | extra_ok, f)
        if kind in ("sprite", "effect"):
            _jaggies(rep, mask, f)
            _banding(rep, m, L, f)
            if fr is not None and fr.regions is not None and fr.regions.shape == m.shape:
                _pillow(rep, m, L, fr.regions, s, thr["pillow_corr"], f)
            if mask.any():
                bg = pal.to_oklab([pal.rgb(s["background"])])[0, 0]
                med = float(np.median(L[m[mask]]))
                if abs(med - bg) < thr["background_delta"]:
                    rep.add("ALG-09", f"median sprite L {med:.2f} vs background {bg:.2f} (< {thr['background_delta']})",
                            "WARN", frame=f)
        if f >= 7 and kind == "particles":
            break


def _orphans(rep, mask, intentional, f):
    p = np.pad(mask, 1)
    n = sum(np.roll(np.roll(p, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)[1:-1, 1:-1]
    for y, x in np.argwhere(mask & (n == 0)):
        if (int(x), int(y)) not in intentional:
            rep.add("ALG-12", "orphan pixel (no opaque 8-neighbour); mark in intentional_pixels if it is a glint",
                    "WARN", x, y, f)


def _profiles(mask):
    """Silhouette edge profiles: (label, positions along axis, offset per position)."""
    out = []
    for axis, label in ((1, "row"), (0, "col")):
        m = mask if axis == 1 else mask.T
        rows = np.where(m.any(1))[0]
        if len(rows) < 3:
            continue
        first = np.array([np.argmax(m[r]) for r in rows])
        last = np.array([len(m[r]) - 1 - np.argmax(m[r][::-1]) for r in rows])
        out += [(label, rows, first), (label, rows, last)]
    return out


def _runs_from_profile(p):
    d = np.diff(p)
    runs, pos, i = [], [], 0
    while i < len(d):
        j = i
        sign = np.sign(d[i])
        if sign == 0:
            i += 1
            continue
        while j + 1 < len(d) and np.sign(d[j + 1]) in (0, sign) and (abs(d[j + 1]) <= 1) == (abs(d[i]) <= 1):
            j += 1
        seg = d[i:j + 1]
        if np.all(np.abs(seg) >= 1) and np.any(np.abs(seg) > 1):
            r = list(np.abs(seg))
            runs.append(r[1:-1])
        else:  # steep: lengths between unit steps
            idx = np.where(seg != 0)[0]
            r = list(np.diff(idx))
            runs.append(r)
        pos.append(i)
        i = j + 1
    return runs, pos


def _jaggies(rep, mask, f):
    for label, lines, p in _profiles(mask):
        runs, pos = _runs_from_profile(p)
        for r, start in zip(runs, pos):
            for k in range(len(r) - 3):
                win = r[k:k + 4]
                mono = all(a <= b for a, b in zip(win, win[1:])) or all(a >= b for a, b in zip(win, win[1:]))
                if max(win) - min(win) > 1 and not mono:
                    at = int(lines[min(start + k, len(lines) - 1)])
                    xy = (int(p[min(start + k, len(p) - 1)]), at) if label == "row" else (at, int(p[min(start + k, len(p) - 1)]))
                    rep.add("ALG-06", f"irregular edge steps {list(map(int, win))} along {label}s", "WARN", *xy, f)
                    break


def _banding(rep, m, L, f):
    """Thin (1px) mid-tone runs between two different tones repeating with a shift on >=3 lines."""
    for transpose in (False, True):
        g = m.T if transpose else m
        found = {}
        for y in range(g.shape[0]):
            row = g[y]
            for x in range(1, g.shape[1] - 1):
                a, b, c = row[x - 1], row[x], row[x + 1]
                if min(a, b, c) < 0 or len({a, b, c}) < 3:
                    continue
                if min(L[a], L[c]) < L[b] < max(L[a], L[c]):
                    found[(y, x)] = (a, b, c)
        reported = set()
        for (y, x), trip in sorted(found.items()):
            if (y, x) in reported:
                continue
            for dx in (-1, 1):
                chain = [(y, x)]
                while (chain[-1][0] + 1, chain[-1][1] + dx) in found and found[(chain[-1][0] + 1, chain[-1][1] + dx)] == trip:
                    chain.append((chain[-1][0] + 1, chain[-1][1] + dx))
                if len(chain) >= 3:
                    reported |= set(chain)
                    xx, yy = (y, x) if transpose else (x, y)
                    rep.add("ALG-07", f"1px band of index {int(trip[1])} parallel to {int(trip[0])}|{int(trip[2])} "
                                      f"for {len(chain)} lines", "WARN", xx, yy, f)
                    break


def _distance(mask):
    """Manhattan distance to the nearest transparent pixel (outside counts as transparent)."""
    d = np.zeros(mask.shape, int)
    cur = mask.copy()
    k = 0
    while cur.any():
        k += 1
        d[cur] = k
        p = np.pad(cur, 1)
        cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return d


def _pillow(rep, m, L, regions, s, limit, f):
    mask = m >= 0
    dist = _distance(mask)
    lx, ly, _ = pal_np_normalize(s["_light"]["direction"])
    yy, xx = np.indices(mask.shape)
    proj = -(xx * lx + yy * ly)
    for char, name in s.get("legend", {}).items():
        sel = (regions == char) & mask & (dist > 1)
        if sel.sum() < 16:
            continue
        lum = L[m[sel]]
        if lum.std() < 1e-6 or dist[sel].std() < 1e-6:
            continue
        c_edge = np.corrcoef(dist[sel], lum)[0, 1]
        c_light = abs(np.corrcoef(proj[sel], lum)[0, 1]) if proj[sel].std() > 0 else 0
        if c_edge > limit and c_edge > c_light + .2:
            y, x = np.argwhere(sel)[0]
            rep.add("ALG-08", f"material {name}: light follows the silhouette (corr edge {c_edge:.2f} vs "
                              f"light {c_light:.2f}) - possible pillow shading", "WARN", x, y, f)


def pal_np_normalize(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def summary(diags):
    errors = [d for d in diags if d.severity == "ERROR"]
    warns = [d for d in diags if d.severity == "WARN"]
    open_warns = [d for d in warns if not d.justification]
    status = "rejected" if errors else ("needs-justification" if open_warns else "ok")
    return {"status": status, "errors": len(errors), "warnings": len(warns), "unjustified": len(open_warns)}


def format_report(diags):
    lines = []
    for d in diags:
        tag = d.severity if not d.justification else "WARN(justified)"
        lines.append(f"{tag:16} {d.id:8} frame {d.frame} ({d.x},{d.y}) {d.message}")
    return "\n".join(lines) if lines else "no findings"
