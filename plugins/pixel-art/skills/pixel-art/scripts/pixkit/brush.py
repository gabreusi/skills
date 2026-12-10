"""stroke-organic: a brush engine. A brush deposits dabs along a polyline into an array: a role
buffer (paint colour), a boolean mask, or a lit layer's channels (paint height and material, and
let the scene light make the shading; pixkit/lighting.py).

    from pixkit.brush import Brush, stroke
    from pixkit import gesture
    b = Brush("round", size=5, pressure="out", seed=2)                 # tapers to the tip
    stroke(L.buf, gesture.arc((10, 60), (40, 20), bend=0.2), b, roles.id("bark.1"))
    stroke(L.buf, path, Brush("cluster", size=3, seed=4), roles.id("moss.2"), mode="lock")
    stroke(L.buf, gesture.flick((30, 60), -10, 7, seed=k), Brush("line", pressure="rise"),
           roles.ramps["grass"])                                       # dark root, lit tip
    stroke(height, path, Brush("round", size=9), 4.0, op="max", profile="dome")   # a lump of height

Tips: `round` (a disk), `flat` (a chisel of `size` x `thickness` at `angle` degrees, 0 =
horizontal), `cluster` (2-4 px hand-drawn clusters, rotated at random: native-resolution masses
and texture with no lone pixels), `line` (a 1-px 8-connected stroke with no doubled corners:
blades, strands, twigs, cracks; never use `cluster` for these, a cluster blade is a 2-px wedge).

Pressure is a curve over the stroke (t = 0 at the start, 1 at the end): "constant", "in"
(grows), "out" (tapers to the tip), "taper" (both ends), "rise" (0 to 1, for a line tip: dark
root, lit tip), "fall", a (start, end) pair, or a callable. It scales the dab size, the height
of a height dab, and picks the ramp step of a `line` tip painting a ramp (a list of role ids).

Modes: `paint`; `erase` (0); `lock` (alpha lock: only where the target already has content, or
inside `content=` if given; how a cloud is shaded); `over` (only where `over_of` (default the
target) equals one of the ids in `over=`: paint only over one role or material).
Ops for float targets (height): `set`, `max`, `add`; each stroke builds its own field first
(the max of its dabs), so dabs along one stroke never pile up.

Two scales. Above ~64 px: paint round or flat tips in a scale-k layer (k = 4..8) and let the
raster core reduce it. At native resolution: `cluster` tips for masses, the `line` tip for
strokes. Both end with trace.mode_filter (scale k) or despeckle and the detectors.
"""
import numpy as np
from .noise import noise1d

CLUSTERS = [  # hand-drawn clusters of 2-4 px, each 4-connected (no lone pixel inside a dab)
    ["##"], ["###"], ["##", "#."], ["##", "##"], ["###", ".#."], ["##.", ".##"], ["###", "#.."],
    [".#", "##", ".#"], ["#", "#"], ["##", ".#"],
]


def _cluster_masks():
    out = []
    for c in CLUSTERS:
        m = np.array([[ch == "#" for ch in row] for row in c])
        for k in range(4):
            r = np.rot90(m, k)
            for f in (r, r[:, ::-1]):
                if not any(np.array_equal(f, o) for o in out):
                    out.append(f)
    return out


_CLUSTERS = _cluster_masks()

PRESSURES = {
    "constant": lambda t: np.ones_like(t),
    "in": lambda t: 0.35 + 0.65 * np.clip(t / 0.4, 0, 1),
    "out": lambda t: 1 - 0.75 * t,
    "taper": lambda t: 0.3 + 0.7 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6,
    "rise": lambda t: t,
    "fall": lambda t: 1 - t,
}


class Brush:
    def __init__(self, tip="round", size=3.0, pressure="constant", spacing=None, scatter=0.0, seed=0,
                 angle=0.0, thickness=1.0, size_end=None, jitter=0.0, width_noise=0.0):
        """tip: round | flat | cluster | line. size: dab diameter (round), length (flat), the
        typical cluster extent (cluster); ignored by line. size_end: linear taper of size
        toward the end (as organic.stroke's w1). spacing: pixels between dabs (default 0.5 for
        round and flat, ~0.8 x size for cluster). scatter: random dab offset, in sizes. jitter:
        the path wanders sideways by smooth noise (in sizes); width_noise: smooth size noise."""
        if tip not in ("round", "flat", "cluster", "line"):
            raise ValueError(f"unknown tip {tip!r}")
        self.tip, self.size, self.pressure, self.seed = tip, float(size), pressure, seed
        self.spacing = spacing if spacing is not None else (max(1.0, 0.8 * size) if tip == "cluster" else 0.5)
        self.scatter, self.angle, self.thickness = scatter, angle, thickness
        self.size_end, self.jitter, self.width_noise = size_end, jitter, width_noise

    def p(self, t):
        pr = self.pressure
        if callable(pr):
            return np.asarray(pr(t), np.float64)
        if isinstance(pr, (tuple, list)):
            return pr[0] + (pr[1] - pr[0]) * t
        return PRESSURES[pr](t)


def resample(pts, step=0.5):
    """A polyline resampled at `step` pixels: (points (N, 2), t in [0, 1] per point)."""
    pts = np.asarray(pts, np.float64).reshape(-1, 2)
    if len(pts) == 1:
        return pts.copy(), np.zeros(1)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    L = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, L[-1] + 1e-9, step)
    return np.stack([np.interp(t, L, pts[:, 0]), np.interp(t, L, pts[:, 1])], -1), t / max(L[-1], 1e-9)


def dabs(polyline, brush):
    """Dab centres and sizes along a polyline: (points (N, 2), size (N,), pressure (N,), t (N,))."""
    p, t = resample(polyline, brush.spacing)
    n = len(p)
    if n < 2:
        return p, np.full(n, brush.size), brush.p(t), t
    if brush.jitter:
        d = np.gradient(p, axis=0)
        nrm = np.stack([-d[:, 1], d[:, 0]], -1)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        off = (noise1d(n, scale=max(4, n // 6), seed=brush.seed) - 0.5) * 2 * brush.jitter * max(brush.size, 1)
        off[0] = off[0] * 0.3
        p = p + nrm * off[:, None]
    wn = 1 + (noise1d(n, scale=max(3, n // 8), seed=brush.seed + 7) - 0.5) * 2 * brush.width_noise
    end = brush.size if brush.size_end is None else brush.size_end
    pr = brush.p(t)
    size = (brush.size + (end - brush.size) * t) * wn * pr
    if brush.scatter:
        rng = np.random.default_rng(brush.seed + 13)
        p = p + rng.normal(0, brush.scatter, (n, 2)) * size[:, None]
    return p, size, pr, t


def _dab_field(shape, polyline, brush, profile):
    """The stroke's own coverage (bool) and profile field (max over dabs of profile x pressure)."""
    H, W = shape
    cov = np.zeros((H, W), bool)
    prof = np.zeros((H, W))
    p, size, pr, t = dabs(polyline, brush)
    if brush.tip == "cluster":
        rng = np.random.default_rng(brush.seed + 29)
        for (x, y), s in zip(p, size):
            c = _CLUSTERS[rng.integers(len(_CLUSTERS))]
            if s < 2.5 and c.sum() > 3:
                c = _CLUSTERS[rng.integers(4)]
            h, w = c.shape
            x0, y0 = int(np.floor(x)) - w // 2, int(np.floor(y)) - h // 2
            ys, xs = np.nonzero(c)
            ys, xs = ys + y0, xs + x0
            ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
            if ok.sum() >= 2:
                cov[ys[ok], xs[ok]] = True
        prof[cov] = 1.0
        return cov, prof, None
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    n = len(p)
    every = 2 if (n > 400 and brush.tip == "round") else 1
    ca, sa = np.cos(np.radians(brush.angle)), np.sin(np.radians(brush.angle))
    for (x, y), w, a in zip(p[::every], size[::every], pr[::every]):
        r = max(w / 2.0, 0.5)
        if brush.tip == "flat":
            r = max(r, brush.thickness / 2 + 0.5)
        x0, x1 = int(max(x - r - 1, 0)), int(min(x + r + 2, W))
        y0, y1 = int(max(y - r - 1, 0)), int(min(y + r + 2, H))
        if x0 >= x1 or y0 >= y1:
            continue
        dx, dy = xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y
        if brush.tip == "flat":
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            hw, ht = max(w / 2.0, 0.5), max(brush.thickness / 2.0, 0.5)
            sub = (np.abs(u) <= hw) & (np.abs(v) <= ht)
            q = np.clip(1 - (u / hw) ** 2, 0, 1) if profile == "dome" else np.ones_like(u)
        else:
            d2 = dx * dx + dy * dy
            sub = d2 <= r * r
            q = np.sqrt(np.clip(1 - d2 / (r * r), 0, 1)) if profile == "dome" else np.ones_like(d2)
        cov[y0:y1, x0:x1] |= sub
        prof[y0:y1, x0:x1] = np.maximum(prof[y0:y1, x0:x1], np.where(sub, q * max(float(a), 0.0), 0))
    return cov, prof, None


def line_pixels(polyline, brush):
    """The `line` tip: an 8-connected 1-px path with no doubled corners, and its pressure per
    pixel. Returns ((N, 2) int x, y, pressure (N,))."""
    from .fields import pixel_path
    p, size, pr, t = dabs(polyline, brush)
    px = pixel_path(p) if len(p) > 1 else np.floor(p).astype(np.int64)
    if not len(px):
        return px, np.zeros(0)
    # pressure per pixel by arc position
    seg = np.hypot(*np.diff(px, axis=0).T) if len(px) > 1 else np.zeros(0)
    s = np.concatenate([[0], np.cumsum(seg)])
    s = s / max(s[-1], 1e-9)
    return px, np.interp(s, t if len(t) > 1 else [0, 1], pr if len(pr) > 1 else [pr[0], pr[0]])


def _allowed(target, mode, over, over_of, content):
    if mode == "lock":
        return (content if content is not None else (target != 0)).astype(bool)
    if mode == "over" or over is not None:
        src = target if over_of is None else over_of
        return np.isin(src, np.atleast_1d(over))
    return None


def stroke(target, polyline, brush, value=1, mode="paint", op="set", profile="dome", over=None,
           over_of=None, content=None):
    """Deposit one stroke into `target` in place; returns the boolean mask of pixels it changed.

    value: a role id (int buffer), True (mask), a height (float array; scaled by the profile and
    pressure), or for the `line` tip a ramp (list of ids, dark to light) picked by pressure.
    mode: paint | erase | lock | over (see the module doc). op (float targets): set | max | add."""
    if mode not in ("paint", "erase", "lock", "over"):
        raise ValueError(f"unknown mode {mode!r}")
    H, W = target.shape[:2]
    allow = _allowed(target, mode, over, over_of, content)
    is_float = np.issubdtype(target.dtype, np.floating)
    if brush.tip == "line":
        px, pr = line_pixels(polyline, brush)
        ok = (px[:, 0] >= 0) & (px[:, 0] < W) & (px[:, 1] >= 0) & (px[:, 1] < H) if len(px) else np.zeros(0, bool)
        if allow is not None and len(px):
            ok[ok] = allow[px[ok, 1], px[ok, 0]]
        if len(px) > 1:
            ok = _min_runs(ok, 2)                     # a clipped piece of one pixel would stand alone
        px, pr = px[ok], pr[ok]
        done = np.zeros((H, W), bool)
        if not len(px):
            return done
        if mode == "erase":
            target[px[:, 1], px[:, 0]] = 0
        elif isinstance(value, (list, tuple, np.ndarray)) and not is_float:
            ids = np.asarray(value)
            k = np.clip(np.round(np.clip(pr, 0, 1) * (len(ids) - 1)).astype(int), 0, len(ids) - 1)
            target[px[:, 1], px[:, 0]] = ids[k]
        elif is_float:
            v = float(value) * np.clip(pr, 0, None)
            cur = target[px[:, 1], px[:, 0]]
            target[px[:, 1], px[:, 0]] = {"set": v, "max": np.maximum(cur, v), "add": cur + v}[op]
        else:
            target[px[:, 1], px[:, 0]] = value
        done[px[:, 1], px[:, 0]] = True
        return done
    cov, prof, _ = _dab_field((H, W), polyline, brush, profile)
    if allow is not None:
        if brush.tip == "cluster":
            cov = _drop_lone(cov & allow)
        else:
            cov &= allow
    if mode == "erase":
        target[cov] = 0
    elif is_float:
        v = np.where(cov, prof * float(value), 0.0)
        if op == "set":
            target[cov] = v[cov]
        elif op == "max":
            target[cov] = np.maximum(target[cov], v[cov])
        elif op == "add":
            target[cov] = target[cov] + v[cov]
        else:
            raise ValueError(f"unknown op {op!r}")
    else:
        target[cov] = value
    return cov


def _min_runs(flags, n):
    out = flags.copy()
    i = 0
    while i < len(flags):
        if flags[i]:
            j = i
            while j < len(flags) and flags[j]:
                j += 1
            if j - i < n:
                out[i:j] = False
            i = j
        else:
            i += 1
    return out


def _drop_lone(m):
    """Pixels of a mask with no 4-neighbour in it are dropped (a clipped cluster never leaves one)."""
    from .morph import shift
    nb = shift(m, 0, 1, False) | shift(m, 0, -1, False) | shift(m, 1, 0, False) | shift(m, -1, 0, False)
    return m & nb


def despeckle(buf, region=None, keep=()):
    """Lone pixels (no 4-neighbour of the same value) take the most common value among their four
    neighbours. `region` limits the pass (e.g. the dilated area a stroke touched); values in
    `keep` are left alone (intended 1-px marks: eyes, blade tips, stars). Returns the count fixed."""
    from .morph import neighbours_same, N4
    lone = (neighbours_same(buf, 4) == 0) & (buf != 0)
    if region is not None:
        lone &= region
    if keep:
        lone &= ~np.isin(buf, list(keep))
    H, W = buf.shape
    n = 0
    for y, x in zip(*np.nonzero(lone)):
        vals = [int(buf[y + dy, x + dx]) for dy, dx in N4 if 0 <= y + dy < H and 0 <= x + dx < W]
        if not vals:
            continue
        u, c = np.unique(vals, return_counts=True)
        buf[y, x] = u[c.argmax()]
        n += 1
    return n
