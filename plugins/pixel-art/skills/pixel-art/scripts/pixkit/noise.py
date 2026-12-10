"""procedural: value noise, fractal noise, warped and ridged noise, point fields (seeded, deterministic).

    f = fractal((64, 64), scale=16, octaves=3, seed=1)      # soft masses, [0, 1]
    w = warp((64, 64), scale=16, amount=6, seed=1)          # the same, coordinates bent: rock and coast outlines
    r = ridged((64, 64), scale=24, octaves=4, seed=1)       # sharp crests: ridges, veins, strata
"""
import numpy as np


def value_noise(shape, scale=8, seed=0):
    """Smooth noise in [0, 1]; `scale` = feature size in pixels (rounded to an integer)."""
    H, W = shape
    scale = max(1, int(round(scale)))
    rng = np.random.default_rng(seed)
    gh, gw = H // scale + 3, W // scale + 3
    g = rng.random((gh, gw))
    yy, xx = np.mgrid[0:H, 0:W] / float(scale)
    y0, x0 = yy.astype(int), xx.astype(int)
    ty, tx = yy - y0, xx - x0
    ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
    a, b = g[y0, x0], g[y0, x0 + 1]
    c, d = g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fractal(shape, scale=16, octaves=3, seed=0, gain=0.5):
    scale = max(1, int(round(scale)))
    acc, amp, tot = np.zeros(shape), 1.0, 0.0
    for o in range(octaves):
        acc += amp * value_noise(shape, max(1, scale // (2 ** o)), seed + 101 * o)
        tot += amp
        amp *= gain
    return acc / tot


def _lattice(shape, scale, seed, pad):
    """A value-noise lattice wide enough for coordinates displaced up to `pad` pixels."""
    H, W = shape
    scale = max(1, int(round(scale)))
    rng = np.random.default_rng(seed)
    gh, gw = H // scale + 3, W // scale + 3
    core = rng.random((gh, gw))                 # the same lattice value_noise draws
    extra = int(np.ceil(pad / scale)) + 1
    g = rng.random((gh + 2 * extra, gw + 2 * extra))
    g[extra:extra + gh, extra:extra + gw] = core
    return g, extra


def _sample(g, extra, X, Y, scale):
    """Value noise of lattice `g` at float pixel coordinates (X, Y), smoothstep-interpolated."""
    gx = np.clip(X / float(scale) + extra, 0, g.shape[1] - 1.001)
    gy = np.clip(Y / float(scale) + extra, 0, g.shape[0] - 1.001)
    x0, y0 = gx.astype(int), gy.astype(int)
    tx, ty = gx - x0, gy - y0
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = g[y0, x0], g[y0, x0 + 1]
    c, d = g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def _fbm_at(shape, X, Y, scale, octaves, seed, gain, pad, fn=None):
    scale = max(1, int(round(scale)))
    acc, amp, tot, prev = np.zeros(X.shape), 1.0, 0.0, 1.0
    for o in range(octaves):
        sc = max(1, scale // (2 ** o))
        g, extra = _lattice(shape, sc, seed + 101 * o, pad)
        v = _sample(g, extra, X, Y, sc)
        if fn is not None:
            v, prev = fn(v, prev)
        acc += amp * v
        tot += amp
        amp *= gain
    return acc / tot


def warp(shape, scale=16, amount=4.0, octaves=3, seed=0, gain=0.5, warp_scale=None):
    """Domain-warped fractal noise in [0, 1]: the coordinates are displaced by a second fractal
    field (up to `amount` pixels) before sampling, so iso-lines curl and fray instead of
    following round lumps. Threshold it for a rock or island silhouette; band it for strata."""
    H, W = shape
    ws = warp_scale or scale
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    dx = (fractal(shape, ws, octaves, seed + 7001, gain) - 0.5) * 2 * amount
    dy = (fractal(shape, ws, octaves, seed + 7919, gain) - 0.5) * 2 * amount
    return _fbm_at(shape, xx + dx, yy + dy, scale, octaves, seed, gain, abs(amount) + 1)


def ridged(shape, scale=16, octaves=4, seed=0, gain=0.5, sharpness=2.0, warp_amount=0.0):
    """Ridged multifractal in [0, 1]: each octave is folded (1 - |2n - 1|) so crests form where
    the noise crosses its middle, sharpened, and weighted by the octave above it, so detail
    gathers on the crests. Mountain ridges, rock veins, cracked earth."""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    if warp_amount:
        xx = xx + (fractal(shape, scale, 2, seed + 7001) - 0.5) * 2 * warp_amount
        yy = yy + (fractal(shape, scale, 2, seed + 7919) - 0.5) * 2 * warp_amount

    def fold(v, prev):
        n = (1 - np.abs(2 * v - 1)) ** sharpness
        return n * prev, n

    return _fbm_at(shape, xx, yy, scale, octaves, seed, gain, abs(warp_amount) + 1, fold)


def noise1d(n, scale=8, seed=0):
    return value_noise((1, n), scale, seed)[0]


def poisson(shape, r, seed=0, mask=None, tries=30):
    """Blue-noise points at least r apart (Bridson), optionally inside a mask. Returns (N, 2) x, y."""
    H, W = shape
    rng = np.random.default_rng(seed)
    cell = r / np.sqrt(2)
    gw, gh = int(W / cell) + 1, int(H / cell) + 1
    grid = -np.ones((gh, gw), int)
    pts, active = [], []

    def ok(p):
        if not (0 <= p[0] < W and 0 <= p[1] < H):
            return False
        if mask is not None and not mask[int(p[1]), int(p[0])]:
            return False
        gx, gy = int(p[0] / cell), int(p[1] / cell)
        for yy in range(max(gy - 2, 0), min(gy + 3, gh)):
            for xx in range(max(gx - 2, 0), min(gx + 3, gw)):
                j = grid[yy, xx]
                if j >= 0 and (pts[j][0] - p[0]) ** 2 + (pts[j][1] - p[1]) ** 2 < r * r:
                    return False
        return True

    seeds = 0
    while not pts and seeds < 200:
        p = (rng.random() * W, rng.random() * H)
        seeds += 1
        if ok(p):
            pts.append(p); active.append(0); grid[int(p[1] / cell), int(p[0] / cell)] = 0
    while active:
        i = active[rng.integers(len(active))]
        found = False
        for _ in range(tries):
            a, d = rng.random() * 2 * np.pi, r * (1 + rng.random())
            p = (pts[i][0] + d * np.cos(a), pts[i][1] + d * np.sin(a))
            if ok(p):
                pts.append(p); active.append(len(pts) - 1)
                grid[int(p[1] / cell), int(p[0] / cell)] = len(pts) - 1
                found = True
                break
        if not found:
            active.remove(i)
    return np.array(pts).reshape(-1, 2)
