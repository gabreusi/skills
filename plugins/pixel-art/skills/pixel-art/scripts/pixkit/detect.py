"""Anti-pattern detectors for any pixel-art PNG (used by scripts/check.py).

Each detector returns Flag(detector, level, box, message). A box is (x, y, w, h) in 1x pixels.
A detector's silence is necessary, not sufficient: the 1x look and the blind critic decide.
With a manifest (written by Piece.export) the detectors know the figure layer, emissive roles,
layers whose isolated pixels are intended, and smooth layers; without one they use fallbacks.
"""
import json
import os
from dataclasses import dataclass
import numpy as np
from PIL import Image
from .color import srgb_to_oklab
from .morph import label, dilate, erode, distance, neighbours_same, N8, shift


@dataclass
class Flag:
    detector: str
    level: str
    box: tuple
    message: str

    def line(self):
        x, y, w, h = self.box
        return f"{self.detector:<10} {self.level:<4} {x},{y},{w},{h}  {self.message}"


def _box(mask):
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return (0, 0, 0, 0)
    return (int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))


class Context:
    def __init__(self, rgba, manifest=None, base=".", kind=None, figure=None, ground=None):
        self.rgba = rgba
        self.H, self.W = rgba.shape[:2]
        self.opaque = rgba[..., 3] >= 128
        rgb = rgba[..., :3].astype(np.int64)
        key = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
        key = np.where(self.opaque, key, -1)
        u, inv = np.unique(key, return_inverse=True)
        inv = inv.reshape(key.shape)
        if u[0] == -1:
            self.ci = inv - 1
            u = u[1:]
        else:
            self.ci = inv
        self.colors = np.stack([(u >> 16) & 255, (u >> 8) & 255, u & 255], -1).astype(np.float64)
        self.lab = srgb_to_oklab(self.colors) if len(u) else np.zeros((0, 3))
        self.L = np.where(self.opaque, self.lab[np.clip(self.ci, 0, None), 0] if len(u) else 0, np.nan)
        self.manifest = manifest
        self.kind = kind
        self.ground = ground
        self.allow = np.zeros((self.H, self.W), bool)
        self.emissive = np.zeros((self.H, self.W), bool)
        self.figure = None
        self.smooth = []
        self.layer_masks = {}
        self.pools = np.zeros((self.H, self.W), bool)
        self.near_ok = set()
        if figure is not None:
            self.figure = figure
        if manifest:
            own = np.asarray(Image.open(os.path.join(base, manifest["owner"])))
            roles = None
            if os.path.exists(os.path.join(base, manifest.get("roles_buffer", ""))):
                roles = np.load(os.path.join(base, manifest["roles_buffer"]))
            role_tags = {r["id"]: set(r["tags"]) for r in manifest["roles"]}
            for L in manifest["layers"]:
                m = own == (L["index"] + 1)
                self.layer_masks[L["name"]] = m
                t = set(L["tags"])
                if "figure" in t:
                    self.figure = m if self.figure is None else (self.figure | m)
                if "allow_isolated" in t or "stars" in t:
                    self.allow |= m
                if "emissive" in t:
                    self.emissive |= m
                if "smooth" in t:
                    self.smooth.append((L["name"], m))
                if "pool" in t:
                    self.pools |= m
            self.allow |= own == manifest.get("override_owner", -1)
            if roles is not None:
                for rid, tags in role_tags.items():
                    if "emissive" in tags or "sky" in tags:
                        self.emissive |= roles == rid
                    if "pool" in tags:
                        self.pools |= roles == rid
                    if "allow_isolated" in tags:
                        self.allow |= roles == rid
            self.near_ok = {tuple(p) for p in manifest.get("near_ok", [])}
            if self.kind is None:
                self.kind = manifest.get("kind")
            if self.kind is None and manifest.get("background"):
                self.kind = "scene"

    @property
    def is_scene(self):
        if self.kind:
            return self.kind == "scene"
        return bool(self.opaque.all()) and self.W * self.H >= 48 * 48


# ---------------------------------------------------------------- repeat
def repeat(ctx, min_px=8, iou=0.9, count=3):
    """Near-identical silhouettes (flips included): identical pines, cloned rocks."""
    if ctx.kind == "tile":
        return []
    comps = []
    for c in range(len(ctx.colors)):
        lab, n = label(ctx.ci == c, conn=8)
        if n == 0:
            continue
        sizes = np.bincount(lab.reshape(-1))
        for i in np.nonzero(sizes >= min_px)[0]:
            if i == 0 or sizes[i] > 0.25 * ctx.W * ctx.H:
                continue
            m = lab == i
            x, y, w, h = _box(m)
            comps.append(((h, w), m[y:y + h, x:x + w], (x, y, w, h)))
    for name, m in ctx.layer_masks.items():
        lab, n = label(m, conn=8)
        sizes = np.bincount(lab.reshape(-1))
        for i in range(1, n + 1):
            if sizes[i] >= min_px * 2:
                mm = lab == i
                x, y, w, h = _box(mm)
                comps.append(((h, w), mm[y:y + h, x:x + w], (x, y, w, h)))
    flags, used = _repeat_profiles(ctx, count), set()
    by = {}
    for j, (hw, m, b) in enumerate(comps):
        by.setdefault(hw, []).append(j)
    for hw, js in by.items():
        if len(js) < count:
            continue
        for a in js:
            if a in used:
                continue
            grp = [a]
            for b in js:
                if b == a or b in used:
                    continue
                A, B = comps[a][1], comps[b][1]
                s = max((A & B).sum() / max((A | B).sum(), 1), (A & B[:, ::-1]).sum() / max((A | B[:, ::-1]).sum(), 1))
                if s >= iou:
                    grp.append(b)
            if len(grp) >= count:
                used.update(grp)
                boxes = [comps[g][2] for g in grp]
                xs = [b[0] for b in boxes]; ys = [b[1] for b in boxes]
                x0, y0 = min(xs), min(ys)
                x1 = max(b[0] + b[2] for b in boxes); y1 = max(b[1] + b[3] for b in boxes)
                where = " ".join(f"({b[0]},{b[1]})" for b in boxes[:8])
                flags.append(Flag("repeat", "WARN", (x0, y0, x1 - x0, y1 - y0),
                                  f"{len(grp)} near-identical {hw[1]}x{hw[0]} shapes at {where}: vary shape, size and value"))
    return flags


def _repeat_profiles(ctx, count=3, K=4, min_prom=3):
    """Identical peaks along the top edge of a mass (a treeline of cloned pines). Each peak's
    signature is its width at depths 0..K-1 below the tip; equal signatures are clones."""
    flags = []
    for c in range(len(ctx.colors)):
        lab, n = label(ctx.ci == c, conn=8)
        for i in range(1, n + 1):
            m = lab == i
            x, y, w, h = _box(m)
            if w < 24:
                continue
            sub = m[y:y + h, x:x + w]
            top = np.where(sub.any(0), sub.argmax(0), h).astype(int)
            sigs = {}
            peaks = [j for j in range(1, w - 1) if top[j] < top[j - 1] and top[j] <= top[j + 1]]
            for pi, j in enumerate(peaks):
                near = [q for q in peaks if q != j and abs(q - j) <= 2]
                if near:
                    continue          # a comb (dither edge), not a shape
                widths = []
                for k in range(K):
                    lo = j
                    while lo > 0 and top[lo - 1] <= top[j] + k:
                        lo -= 1
                    hi = j
                    while hi < w - 1 and top[hi + 1] <= top[j] + k:
                        hi += 1
                    widths.append(hi - lo + 1)
                left = top[max(0, j - 4):j]
                right = top[j + 1:j + 5]
                prom = min(left.max() if len(left) else 0, right.max() if len(right) else 0) - top[j]
                if prom < min_prom or widths[-1] >= w // 2 or widths[-1] == 1:
                    continue
                sigs.setdefault(tuple(widths), []).append(j)
            for key, js in sigs.items():
                if len(js) >= count:
                    where = " ".join(f"({x + j},{y + top[j]})" for j in js[:8])
                    flags.append(Flag("repeat", "WARN", (x + min(js) - key[-1], y, max(js) - min(js) + 2 * key[-1], h),
                                      f"{len(js)} identical peaks (widths {list(key)}) on one edge at {where}: vary shape, size and layer"))
    return flags


# ---------------------------------------------------------------- void
def void(ctx, ratio=0.25, min_area=0.06):
    """Regions with far less detail than the piece's typical density."""
    H, W = ctx.H, ctx.W
    if W * H < 48 * 48:
        return []
    ci = np.where(ctx.opaque, ctx.ci, -2)
    e = np.zeros((H, W))
    e[:, :-1] += (ci[:, :-1] != ci[:, 1:])
    e[:-1, :] += (ci[:-1, :] != ci[1:, :])
    s = max(6, min(W, H) // 10)
    pad = np.pad(e, ((s // 2, s - s // 2), (s // 2, s - s // 2)), mode="edge")
    I = pad.cumsum(0).cumsum(1)
    I = np.pad(I, ((1, 0), (1, 0)))
    dens = (I[s:s + H, s:s + W] - I[:H, s:s + W] - I[s:s + H, :W] + I[:H, :W]) / (s * s)
    ref = dens[ctx.opaque].mean() if ctx.opaque.any() else 0
    if ref <= 0:
        return []
    low = (dens < ratio * ref) & ctx.opaque
    lab, n = label(low, conn=4)
    flags = []
    for i in range(1, n + 1):
        m = lab == i
        a = m.sum() / (W * H)
        if a >= min_area:
            flags.append(Flag("void", "WARN", _box(m), f"low detail ({dens[m].mean():.3f} vs {ref:.3f} edges/px) over {a:.0%} of the canvas: lower contrast instead of emptying, or explain (negative space)"))
    return flags


# ---------------------------------------------------------------- stray
def stray(ctx, plane=0.9, limit=12):
    """Single pixels inside flat planes (bubbles, specks): dirt unless they have a role."""
    H, W = ctx.H, ctx.W
    ci = np.where(ctx.opaque, ctx.ci, -1)
    same8 = neighbours_same(ci, 8)
    p = np.pad(ci, 2, constant_values=-3)
    hits = []
    cand = np.argwhere((same8 == 0) & ctx.opaque & ~ctx.allow)
    for y, x in cand:
        win = p[y:y + 5, x:x + 5].copy()
        win[2, 2] = -9
        ring = p[y + 1:y + 4, x + 1:x + 4].copy(); ring[1, 1] = -9
        vals, cnt = np.unique(ring[ring != -9], return_counts=True)
        if len(vals) != 1 or vals[0] < 0:
            continue
        share = (win == vals[0]).sum() / 24.0
        if share >= plane:
            hits.append((int(x), int(y)))
    flags = [Flag("stray", "WARN", (x, y, 1, 1), "isolated pixel inside a flat plane") for x, y in hits[:limit]]
    if len(hits) > limit:
        flags.append(Flag("stray", "WARN", _box(np.isin(np.arange(H * W).reshape(H, W), [y * W + x for x, y in hits])), f"{len(hits) - limit} more isolated pixels"))
    return flags


# ---------------------------------------------------------------- unlit
def _sources(ctx):
    if ctx.emissive.any():
        return ctx.emissive
    Lmax = np.nanmax(ctx.L)
    return ctx.opaque & (ctx.L >= Lmax - 0.03)


def unlit(ctx, reach=0.25, min_share=0.002, top=0.72):
    """Bright surfaces with no emissive (or sky) source near them. Scenes only."""
    if not ctx.is_scene:
        return []
    L = np.nan_to_num(ctx.L, nan=0)
    if ctx.manifest is None and L[ctx.opaque].mean() > 0.55:
        return []        # high-key daylight: light comes from everywhere
    src = _sources(ctx)
    lo, hi = np.nanmin(ctx.L), np.nanmax(ctx.L)
    bright = ctx.opaque & (L >= lo + top * (hi - lo)) & ~src
    lab, n = label(bright, conn=8)
    flags = []
    if not src.any():
        return flags
    sy, sx = np.nonzero(src)
    R = reach * np.hypot(ctx.W, ctx.H)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < max(4, min_share * ctx.W * ctx.H):
            continue
        ys, xs = np.nonzero(m)
        cy, cx = ys.mean(), xs.mean()
        d = np.sqrt((sy - cy) ** 2 + (sx - cx) ** 2).min()
        if d > R:
            flags.append(Flag("unlit", "WARN", _box(m), f"bright surface (L {L[m].mean():.2f}) {d:.0f}px from the nearest source: dim it or give it a visible source"))
    return flags


# ---------------------------------------------------------------- pool
def pool(ctx, ring_px=2):
    """A light pool darker than the ground it lights."""
    flags = []
    L = np.nan_to_num(ctx.L, nan=0)
    if ctx.pools.any():
        lab, n = label(ctx.pools, conn=8)
        for i in range(1, n + 1):
            m = lab == i
            ring = dilate(m, ring_px) & ~m & ctx.opaque & ~ctx.emissive & ~ctx.pools
            if ring.sum() and L[m].mean() < L[ring].mean():
                flags.append(Flag("pool", "WARN", _box(m), f"light pool L {L[m].mean():.2f} is darker than its ground L {L[ring].mean():.2f}"))
        return flags
    # fallback: a colour hugging a ground colour, with the hue of the scene's light, but darker
    src = _sources(ctx)
    if not src.any() or not ctx.is_scene:
        return flags
    sc = ctx.ci[src]
    s_lab = ctx.lab[np.bincount(sc[sc >= 0]).argmax()]
    s_h = np.degrees(np.arctan2(s_lab[2], s_lab[1]))
    for c in range(len(ctx.colors)):
        a = ctx.lab[c]
        C = np.hypot(a[1], a[2])
        if C < 0.04 or src[ctx.ci == c].any():
            continue
        h = np.degrees(np.arctan2(a[2], a[1]))
        if abs((h - s_h + 180) % 360 - 180) > 50:
            continue
        lab, n = label(ctx.ci == c, conn=8)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 4:
                continue
            ring = dilate(m, 1) & ~m & ctx.opaque & ~src
            if not ring.sum():
                continue
            vals, cnt = np.unique(ctx.ci[ring], return_counts=True)
            g = vals[cnt.argmax()]
            if cnt.max() / ring.sum() < 0.6:
                continue
            b = ctx.lab[g]
            if np.hypot(b[1], b[2]) + 0.02 > C:
                continue
            if a[0] < b[0] - 0.01:
                flags.append(Flag("pool", "WARN", _box(m), f"warm patch L {a[0]:.2f} darker than its ground L {b[0]:.2f}: a lit pool must be lighter"))
    return flags


# ---------------------------------------------------------------- separation
def separation(ctx, min_dl=0.09, ring_px=2):
    """Figure-to-ground value separation (OKLab L)."""
    fig = ctx.figure
    if fig is None or not fig.any():
        return []
    L = np.nan_to_num(ctx.L, nan=0)
    ring = dilate(fig, ring_px) & ~fig & ctx.opaque
    if not ring.any():
        if ctx.ground is None:
            return []
        gL = float(srgb_to_oklab(np.array(ctx.ground, np.float64))[0])
        dl = abs(L[fig].mean() - gL)
        if dl < min_dl:
            return [Flag("separation", "WARN", _box(fig), f"figure L {L[fig].mean():.2f} vs ground {gL:.2f}: dL {dl:.3f} < {min_dl}")]
        return []
    flags = []
    dl = abs(L[fig].mean() - L[ring].mean())
    if dl < min_dl:
        flags.append(Flag("separation", "WARN", _box(fig), f"figure mean L {L[fig].mean():.2f} vs ground {L[ring].mean():.2f}: dL {dl:.3f} < {min_dl}"))
    # local: pairs of pixels across the figure's edge
    low = np.zeros_like(fig)
    edge = np.zeros_like(fig)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        bnd = fig & ~shift(fig, -dy, -dx, True) & shift(ctx.opaque, -dy, -dx, False)
        low |= bnd & (np.abs(L - shift(L, -dy, -dx, 0.0)) < min_dl)
        edge |= bnd
    share = low.sum() / max(edge.sum(), 1)
    if share > 0.6:
        flags.append(Flag("separation", "WARN", _box(low), f"{share:.0%} of the figure's edge is within {min_dl} L of the ground: the silhouette merges"))
    return flags


# ---------------------------------------------------------------- jaggy
def _runs(vals):
    r, cur = [], 1
    for a, b in zip(vals[:-1], vals[1:]):
        if a == b:
            cur += 1
        else:
            r.append(cur); cur = 1
    r.append(cur)
    return r


def _profile_jags(seq, idx):
    """seq: edge positions along consecutive rows/cols (idx = their row/col). Yields jag indices."""
    out = []
    i = 0
    n = len(seq)
    while i < n - 1:
        j = i
        sgn = 0
        while j < n - 1:
            d = seq[j + 1] - seq[j]
            if abs(d) > 1 or (d != 0 and sgn != 0 and np.sign(d) != sgn) or idx[j + 1] != idx[j] + 1:
                break
            if d != 0:
                sgn = np.sign(d)
            j += 1
        if j - i >= 4 and sgn != 0:
            vals = seq[i:j + 1]
            runs = _runs(vals)
            starts = np.cumsum([0] + runs[:-1])
            for k in range(1, len(runs) - 1):
                a, b, c = runs[k - 1], runs[k], runs[k + 1]
                if (a >= b + 2 and c >= b + 2) or (a <= b - 2 and c <= b - 2 and b >= 3):
                    out.append(idx[i + starts[k]])
        i = max(j, i + 1)
    return out


def jaggies_in_mask(m):
    """Positions (x, y) of irregular stair runs on the edges of a mask."""
    pts = []
    H, W = m.shape
    rows = [y for y in range(H) if m[y].any()]
    cols = [x for x in range(W) if m[:, x].any()]
    if len(rows) >= 5:
        left = [int(np.argmax(m[y])) for y in rows]
        right = [int(W - 1 - np.argmax(m[y, ::-1])) for y in rows]
        for seq in (left, right):
            for y in _profile_jags(seq, rows):
                pts.append((seq[rows.index(y)], y))
    if len(cols) >= 5:
        top = [int(np.argmax(m[:, x])) for x in cols]
        bot = [int(H - 1 - np.argmax(m[::-1, x])) for x in cols]
        for seq in (top, bot):
            for x in _profile_jags(seq, cols):
                pts.append((x, seq[cols.index(x)]))
    return pts


def _thin(ci, c):
    m = ci == c
    blk = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]
    in2 = np.zeros_like(m)
    in2[:-1, :-1] |= blk; in2[1:, :-1] |= blk; in2[:-1, 1:] |= blk; in2[1:, 1:] |= blk
    return m & ~in2, m


def jaggy(ctx, limit=12):
    """Irregular stair runs on lines and silhouettes meant to be smooth or straight."""
    masks = []
    if not ctx.opaque.all():
        masks.append(("silhouette", ctx.opaque))
    if ctx.figure is not None:
        masks.append(("figure", ctx.figure))
    masks += ctx.smooth
    for c in range(len(ctx.colors)):
        thin, m = _thin(ctx.ci, c)
        if m.sum() < 8 or thin.sum() < 0.8 * m.sum():
            continue
        lab, n = label(m, 8)
        for i in range(1, n + 1):
            mm = lab == i
            if mm.sum() >= 8:
                masks.append((f"line #{''.join('%02x' % int(v) for v in ctx.colors[c])}", mm))
    flags = []
    for name, m in masks:
        pts = sorted(set(jaggies_in_mask(m)))
        for x, y in pts[:limit]:
            flags.append(Flag("jaggy", "WARN", (int(x) - 1, int(y) - 1, 3, 3), f"irregular stair run on {name}"))
        if len(pts) > limit:
            flags.append(Flag("jaggy", "WARN", _box(m), f"{len(pts) - limit} more on {name}"))
    return flags


# ---------------------------------------------------------------- double
def double(ctx, limit=12):
    """L-corner doubled pixels in 1-px lines (a pixel removable without breaking the line)."""
    flags = []
    hits = []
    H, W = ctx.H, ctx.W
    for c in range(len(ctx.colors)):
        thin, m = _thin(ctx.ci, c)
        if thin.sum() < 6 or thin.sum() < 0.85 * m.sum():
            continue          # only colours drawn as 1-px lines (outlines, line art)
        lab, n = label(m, 8)
        sizes = np.bincount(lab.reshape(-1))
        tl = np.bincount(lab[thin].reshape(-1), minlength=n + 1)
        for y, x in np.argwhere(thin):
            comp = lab[y, x]
            if sizes[comp] < 6 or tl[comp] < 0.85 * sizes[comp]:
                continue
            nb = [(y + dy, x + dx) for dy, dx in N8 if 0 <= y + dy < H and 0 <= x + dx < W and m[y + dy, x + dx]]
            if len(nb) < 2:
                continue
            # components among the neighbours with 8-adjacency
            seen, k = set(), 0
            for p in nb:
                if p in seen:
                    continue
                k += 1
                stack = [p]
                while stack:
                    q = stack.pop()
                    if q in seen:
                        continue
                    seen.add(q)
                    stack += [r for r in nb if r not in seen and abs(r[0] - q[0]) <= 1 and abs(r[1] - q[1]) <= 1]
            if k != 1:
                continue
            orth = [(y + dy, x + dx) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if (y + dy, x + dx) in nb]
            if len(orth) == 2 and orth[0][0] != orth[1][0] and orth[0][1] != orth[1][1]:
                straight = 0
                for (py, px) in orth:
                    dy, dx = py - y, px - x
                    if all(0 <= py + dy * s < H and 0 <= px + dx * s < W and m[py + dy * s, px + dx * s] for s in (1, 2)):
                        straight += 1
                if straight == 2:
                    continue        # a deliberate right angle
            hits.append((int(x), int(y)))
    for x, y in hits[:limit]:
        flags.append(Flag("double", "WARN", (x, y, 1, 1), "doubled pixel in a 1-px line (L-corner): remove it"))
    if len(hits) > limit:
        flags.append(Flag("double", "WARN", (0, 0, W, H), f"{len(hits) - limit} more doubled pixels"))
    return flags


# ---------------------------------------------------------------- near-dup
NEAR_DUP_JND = 0.025   # OKLab distance under which two flat colours read as one (also consolidate.py)


def near_dup(ctx, jnd=NEAR_DUP_JND):
    """Colours closer than a just-noticeable difference (OKLab distance)."""
    flags = []
    n = len(ctx.colors)
    counts = np.bincount(ctx.ci[ctx.ci >= 0], minlength=n)
    hexes = ["#" + "".join("%02x" % int(v) for v in c) for c in ctx.colors]
    for a in range(n):
        for b in range(a + 1, n):
            d = float(np.linalg.norm(ctx.lab[a] - ctx.lab[b]))
            if d < jnd and (hexes[a], hexes[b]) not in ctx.near_ok and (hexes[b], hexes[a]) not in ctx.near_ok:
                minor = a if counts[a] < counts[b] else b
                flags.append(Flag("near-dup", "WARN", _box(ctx.ci == minor),
                                  f"{hexes[a]} ({counts[a]} px) and {hexes[b]} ({counts[b]} px) differ by {d:.3f} OKLab: merge, or separate them"))
    return flags


# ---------------------------------------------------------------- pillow
def pillow(ctx, min_px=64, r_min=0.55, ring_share=0.5):
    """Shading concentric with the outline: dark on every side, light in the middle."""
    regions = []
    if not ctx.opaque.all():
        lab, n = label(ctx.opaque, 8)
        for i in range(1, n + 1):
            regions.append(("sprite", lab == i))
    if ctx.figure is not None:
        regions.append(("figure", ctx.figure))
    for name, m in ctx.layer_masks.items():
        if not m.all():
            regions.append((name, m))
    flags = []
    L = np.nan_to_num(ctx.L, nan=0)
    for name, m in regions:
        if m.sum() < min_px:
            continue
        inner = m.copy()
        e = m & ~erode(m, 1, 4)
        ev = ctx.ci[e]
        if len(ev) and np.bincount(ev[ev >= 0]).max() > 0.8 * len(ev):
            dark = ctx.lab[np.bincount(ev[ev >= 0]).argmax(), 0]
            if dark <= np.percentile(L[m], 20):
                inner = m & ~e         # drop a uniform dark outline ring
        if inner.sum() < min_px:
            continue
        d = distance(inner)
        v = L[inner]
        dv = d[inner]
        if v.std() < 1e-6 or dv.std() < 1e-6:
            continue
        r = float(np.corrcoef(np.minimum(dv, np.percentile(dv, 90)), v)[0, 1])
        ys, xs = np.nonzero(inner)
        cy, cx = ys.mean(), xs.mean()
        ring = (d[inner] <= 2)
        q = np.percentile(v, 30)
        ang = np.arctan2(ys - cy, xs - cx)
        shares = []
        for a0 in (-np.pi, -np.pi / 2, 0, np.pi / 2):
            sel = ring & (ang >= a0) & (ang < a0 + np.pi / 2)
            shares.append((v[sel] <= q).mean() if sel.any() else 0)
        if r >= r_min and min(shares) >= ring_share:
            flags.append(Flag("pillow", "WARN", _box(inner), f"{name}: value follows distance to the edge (r={r:.2f}) and is dark on all sides ({min(shares):.0%} min): shade from one light direction"))
    return flags


DETECTORS = {"repeat": repeat, "void": void, "stray": stray, "unlit": unlit, "pool": pool,
             "separation": separation, "jaggy": jaggy, "double": double, "near-dup": near_dup,
             "pillow": pillow}


def load_context(png, manifest=None, kind=None, figure=None, ground=None):
    rgba = np.asarray(Image.open(png).convert("RGBA"))
    man, base = None, "."
    if manifest:
        man = json.load(open(manifest))
        base = os.path.dirname(os.path.abspath(manifest))
    fig = None
    if figure:
        fig = np.asarray(Image.open(figure).convert("L")) > 127
    return Context(rgba, man, base, kind, fig, ground)


def run(ctx, only=None):
    flags = []
    for name, fn in DETECTORS.items():
        if only and name not in only:
            continue
        flags += fn(ctx)
    return flags
