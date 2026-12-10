"""Field algorithms on the index grid: flow, Voronoi facets, circle packing, iso-lines, erosion.

Every function returns a field, labels, a mask, points or polylines that the agent combines; none
returns a finished element. Sizes stay small (a piece is at most a few hundred pixels a side), so
the code is brute force numpy with no scipy.

    v = flow((64, 64), scale=16, seed=2)                       # (H, W, 2) unit vectors, divergence-free
    path = trace(v, (4, 40), steps=30)                          # a polyline that follows it
    cells = voronoi(mask, spacing=7, relax=2, seed=1)           # labels, seeds, borders
    nrm, per_cell = facet_normals(cells.labels, seed=1)         # one normal per face: a faceted rock
    circles = pack(mask, sizes=((1, 9, 11), (3, 5, 7), (8, 2.5, 4)), seed=3)   # (x, y, r) back to front
    lines = iso(height, [0.3, 0.5, 0.7])                         # [(level, (N, 2) x, y pixel path)]
    h2, info = erode(height, drops=4000, seed=1)                 # gullies; 96 px and up only
    acc, recv = drainage(h2, sea=0.2)                            # rivers on a top-down map

Coordinates: x right, y down (array rows), as everywhere in pixkit. Normals are (nx, ny, nz) in the
same frame with z toward the viewer, so a face turned up has ny < 0.
"""
from dataclasses import dataclass
import heapq
import numpy as np
from .noise import fractal, poisson
from .morph import distance


# ---------------------------------------------------------------- flow
def flow(shape, scale=16, seed=0, curl=True, octaves=2, turns=1.0):
    """A unit vector field (H, W, 2) of (dx, dy).

    curl=True: the curl of a noise potential, divergence-free (paths swirl and never pile up:
    hair, grass lean, water). curl=False: the angle is noise * turns full turns (paths may
    converge: wind, wood grain)."""
    H, W = shape
    if curl:
        psi = fractal((H + 2, W + 2), scale, octaves, seed) * scale
        gy, gx = np.gradient(psi)
        v = np.stack([gy, -gx], -1)[1:-1, 1:-1]
    else:
        a = fractal(shape, scale, octaves, seed) * 2 * np.pi * turns
        v = np.stack([np.cos(a), np.sin(a)], -1)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-9)


def _bilinear(f, x, y):
    H, W = f.shape[:2]
    x = min(max(x - 0.5, 0.0), W - 1.0)
    y = min(max(y - 0.5, 0.0), H - 1.0)
    x0, y0 = int(x), int(y)
    x1, y1 = min(x0 + 1, W - 1), min(y0 + 1, H - 1)
    tx, ty = x - x0, y - y0
    return ((f[y0, x0] * (1 - tx) + f[y0, x1] * tx) * (1 - ty)
            + (f[y1, x0] * (1 - tx) + f[y1, x1] * tx) * ty)


def trace(field, start, steps=32, step_len=1.0, sign=1.0, mask=None):
    """Follow a vector field from `start` (x, y) by midpoint steps; stops at the canvas edge or
    when leaving `mask`. Returns an (N, 2) float polyline of x, y. sign=-1 walks upstream."""
    H, W = field.shape[:2]
    x, y = float(start[0]), float(start[1])
    pts = [(x, y)]
    for _ in range(steps):
        d = _bilinear(field, x, y) * sign
        mx, my = x + d[0] * step_len / 2, y + d[1] * step_len / 2
        if not (0 <= mx < W and 0 <= my < H):
            break
        d = _bilinear(field, mx, my) * sign
        nx, ny = x + d[0] * step_len, y + d[1] * step_len
        if not (0 <= nx < W and 0 <= ny < H):
            break
        if mask is not None and not mask[int(ny), int(nx)]:
            break
        x, y = nx, ny
        pts.append((x, y))
    return np.asarray(pts, np.float64)


# ---------------------------------------------------------------- voronoi
@dataclass
class Cells:
    labels: np.ndarray      # (H, W) int32, 0 outside the mask, 1..n cell ids
    seeds: np.ndarray       # (n, 2) float x, y of cell sites (after relaxation)
    borders: np.ndarray     # (H, W) bool, a 1-px 4-connected line where two cells meet

    @property
    def n(self):
        return len(self.seeds)

    def areas(self):
        return np.bincount(self.labels.reshape(-1), minlength=self.n + 1)[1:]


def _assign(px, seeds, weights):
    d = ((px[:, None, :] - seeds[None, :, :]) ** 2).sum(-1) - weights[None, :]
    return d.argmin(1)


def voronoi(mask, n=None, spacing=None, relax=2, seed=0, spread=0.0):
    """Cells inside a mask: sites by blue noise, nearest-site labels, `relax` Lloyd iterations
    (each site moves to its cell's centroid, evening the cells out).

    Give `n` (about how many cells) or `spacing` (pixels between sites). `spread` in [0, 1]
    makes a power diagram with random site weights so cells differ in size (a rock has a few big
    faces and several small ones; equal cells read as a tool). Returns Cells."""
    mask = np.asarray(mask, bool)
    ys, xs = np.nonzero(mask)
    if not len(xs):
        raise ValueError("voronoi: empty mask")
    area = len(xs)
    rng = np.random.default_rng(seed + 4001)
    if spacing is None:
        n = n or max(2, area // 40)
        spacing = max(1.5, np.sqrt(area / n) * 0.75)
    pts = poisson(mask.shape, spacing, seed=seed, mask=mask)
    if n is not None and len(pts) > n:
        pts = pts[np.sort(rng.choice(len(pts), n, replace=False))]
    if len(pts) == 0:
        pts = np.array([[xs.mean() + 0.5, ys.mean() + 0.5]])
    seeds = pts.astype(np.float64)
    weights = (rng.random(len(seeds)) * spread * spacing) ** 2 if spread else np.zeros(len(seeds))
    px = np.stack([xs + 0.5, ys + 0.5], -1)
    for it in range(relax + 1):
        lab = _assign(px, seeds, weights)
        used = np.unique(lab)
        cx = np.bincount(lab, px[:, 0], len(seeds))
        cy = np.bincount(lab, px[:, 1], len(seeds))
        cnt = np.bincount(lab, minlength=len(seeds))
        keep = cnt > 0
        if it < relax:
            seeds = np.stack([cx[keep] / cnt[keep], cy[keep] / cnt[keep]], -1)
            weights = weights[keep]
        else:
            remap = -np.ones(len(seeds), int)
            remap[used] = np.arange(len(used))
            lab = remap[lab]
            seeds = seeds[used]
    labels = np.zeros(mask.shape, np.int32)
    labels[ys, xs] = lab + 1
    b = np.zeros(mask.shape, bool)
    right = (labels[:, :-1] != labels[:, 1:]) & (labels[:, :-1] > 0) & (labels[:, 1:] > 0)
    down = (labels[:-1, :] != labels[1:, :]) & (labels[:-1, :] > 0) & (labels[1:, :] > 0)
    b[:, :-1] |= right
    b[:-1, :] |= down
    return Cells(labels, seeds, b)


def facet_normals(labels, seed=0, tilt=(15.0, 55.0), outward=0.7, up=0.35, center=None):
    """One normal per cell: the face geometry of a rock or crystal.

    Each face tilts away from the viewer by an angle drawn from `tilt` (degrees), toward an
    azimuth that blends a random direction with the direction from `center` (default: the
    labels' centroid) to the cell (`outward`), and pulls faces in the upper half toward facing
    up by `up` (tops of rocks catch the sky). Returns (normals (H, W, 3), per_cell (n+1, 3));
    per_cell[0] faces the viewer and fills pixels outside every cell."""
    labels = np.asarray(labels)
    n = int(labels.max())
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(labels > 0)
    if center is None:
        center = (xs.mean() + 0.5, ys.mean() + 0.5) if len(xs) else (0, 0)
    half = max(ys.max() - ys.min() + 1, 1) / 2 if len(ys) else 1
    cnt = np.bincount(labels.reshape(-1), minlength=n + 1).astype(np.float64)
    yy, xx = np.mgrid[0:labels.shape[0], 0:labels.shape[1]] + 0.5
    cx = np.bincount(labels.reshape(-1), xx.reshape(-1), n + 1) / np.maximum(cnt, 1)
    cy = np.bincount(labels.reshape(-1), yy.reshape(-1), n + 1) / np.maximum(cnt, 1)
    per = np.zeros((n + 1, 3))
    per[0] = (0, 0, 1)
    for i in range(1, n + 1):
        a = rng.uniform(0, 2 * np.pi)
        d = np.array([np.cos(a), np.sin(a)])
        o = np.array([cx[i] - center[0], cy[i] - center[1]])
        if np.linalg.norm(o) > 1e-6:
            d = (1 - outward) * d + outward * o / np.linalg.norm(o)
        high = np.clip((center[1] - cy[i]) / half, 0, 1)
        d = d + np.array([0.0, -1.0]) * up * high * 2
        d /= max(np.linalg.norm(d), 1e-9)
        t = np.radians(rng.uniform(*tilt))
        per[i] = (d[0] * np.sin(t), d[1] * np.sin(t), np.cos(t))
    return per[labels], per


# ---------------------------------------------------------------- packing
def pack(mask, sizes=((1, 8, 10), (3, 5, 7), (8, 2.5, 4)), seed=0, overlap=0.0, gap=0.0, tries=600):
    """Circles packed inside a mask with a size distribution.

    sizes: (count, r_min, r_max) per class, largest first: the default is one large, a few
    medium and many small (a cloud, a canopy, a pile of stones). `overlap` in [0, 1) lets
    neighbours overlap by that share of their radii (clouds want ~0.3 once painted as domes).
    A circle is placed only where it fits wholly inside the mask, so a class may come out with
    fewer circles than asked. Returns a list of (x, y, r) sorted back to front (top of the
    canvas first, as lobes further up sit behind)."""
    mask = np.asarray(mask, bool)
    H, W = mask.shape
    rng = np.random.default_rng(seed)
    d = distance(mask)
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    out = []
    for count, r0, r1 in sizes:
        for _ in range(int(count)):
            r = float(rng.uniform(r0, r1))
            cand = np.argwhere(d >= r * 0.92)
            if not len(cand):
                break
            placed = False
            for t in range(tries):
                y, x = cand[rng.integers(len(cand))]
                cx, cy = x + rng.random(), y + rng.random()
                if any(np.hypot(cx - a, cy - b) < (r + c) * (1 - overlap) + gap for a, b, c in out):
                    continue
                x0, x1 = int(max(cx - r - 1, 0)), int(min(cx + r + 2, W))
                y0, y1 = int(max(cy - r - 1, 0)), int(min(cy + r + 2, H))
                disk = (xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2 <= r * r
                if (disk & ~mask[y0:y1, x0:x1]).any() or cx - r < 0 or cy - r < 0 or cx + r > W or cy + r > H:
                    continue
                out.append((cx, cy, r))
                placed = True
                break
            if not placed:
                break
    out.sort(key=lambda c: c[1])
    return out


def disk(shape, x, y, r):
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    return (xx - x) ** 2 + (yy - y) ** 2 <= r * r


# ---------------------------------------------------------------- iso-lines
_EDGES = {  # marching squares: corner bits (tl=8, tr=4, br=2, bl=1) -> segments between edges
    1: [(3, 2)], 2: [(2, 1)], 3: [(3, 1)], 4: [(0, 1)], 5: [(3, 0), (2, 1)], 6: [(0, 2)], 7: [(3, 0)],
    8: [(3, 0)], 9: [(0, 2)], 10: [(0, 1), (3, 2)], 11: [(0, 1)], 12: [(3, 1)], 13: [(2, 1)], 14: [(3, 2)],
}


def _segments(f, level):
    H, W = f.shape
    tl, tr, br, bl = f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]
    code = (tl >= level) * 8 + (tr >= level) * 4 + (br >= level) * 2 + (bl >= level) * 1
    segs = []

    def point(y, x, e):
        def lerp(a, b):
            return 0.5 if a == b else float(np.clip((level - a) / (b - a), 0, 1))
        if e == 0:   # top edge
            return ("h", y, x), (x + lerp(f[y, x], f[y, x + 1]) + 0.5, y + 0.5)
        if e == 1:   # right edge
            return ("v", y, x + 1), (x + 1.5, y + lerp(f[y, x + 1], f[y + 1, x + 1]) + 0.5)
        if e == 2:   # bottom edge
            return ("h", y + 1, x), (x + lerp(f[y + 1, x], f[y + 1, x + 1]) + 0.5, y + 1.5)
        return ("v", y, x), (x + 0.5, y + lerp(f[y, x], f[y + 1, x]) + 0.5)

    for y, x in np.argwhere((code > 0) & (code < 15)):
        for a, b in _EDGES[int(code[y, x])]:
            segs.append((point(y, x, a), point(y, x, b)))
    return segs


def _chain(segs):
    adj = {}
    pos = {}
    for (ka, pa), (kb, pb) in segs:
        adj.setdefault(ka, []).append(kb)
        adj.setdefault(kb, []).append(ka)
        pos[ka], pos[kb] = pa, pb
    seen = set()
    lines = []
    starts = [k for k, v in adj.items() if len(v) == 1] + list(adj)
    for s in starts:
        if s in seen:
            continue
        path, cur, prev = [s], s, None
        seen.add(s)
        while True:
            nxt = [k for k in adj[cur] if k != prev and k not in seen]
            if not nxt:
                if prev is not None and s in adj[cur] and len(path) > 2:
                    path.append(s)        # closed loop
                break
            prev, cur = cur, nxt[0]
            seen.add(cur)
            path.append(cur)
        lines.append(np.array([pos[k] for k in path]))
    return lines


def _clean_path(pts, look=8):
    """Drop repeats, small loops and L-corners so a pixel path is a clean 8-connected 1-px line:
    when a later pixel (up to `look` steps on) touches an earlier one, the detour between them
    is cut, so the path never doubles up against itself."""
    out = []
    for p in pts:
        if not out or out[-1] != p:
            out.append(p)
    i = 0
    while i < len(out) - 2:
        far = None
        for j in range(min(len(out) - 1, i + look), i + 1, -1):
            if max(abs(out[i][0] - out[j][0]), abs(out[i][1] - out[j][1])) <= 1:
                far = j
                break
        if far is not None:
            del out[i + 1:far]
        i += 1
    changed = True
    while changed and len(out) > 2:
        changed = False
        i = 1
        while i < len(out) - 1:
            a, c = out[i - 1], out[i + 1]
            if max(abs(a[0] - c[0]), abs(a[1] - c[1])) <= 1:
                del out[i]
                changed = True
            else:
                i += 1
    return out


def pixel_path(poly):
    """A float polyline as an 8-connected 1-px pixel path with no doubled corners: (N, 2) int x, y."""
    pts = []
    poly = np.asarray(poly, np.float64)
    for (x0, y0), (x1, y1) in zip(poly[:-1], poly[1:]):
        a, b, c, d = int(np.floor(x0)), int(np.floor(y0)), int(np.floor(x1)), int(np.floor(y1))
        seg = _bresenham(a, b, c, d)
        pts += seg if not pts else seg[1:] if pts[-1] == seg[0] else seg
    if len(poly) == 1:
        pts = [(int(np.floor(poly[0, 0])), int(np.floor(poly[0, 1])))]
    # a jump between segments (rounding) is bridged
    full = []
    for p in pts:
        if full and max(abs(p[0] - full[-1][0]), abs(p[1] - full[-1][1])) > 1:
            full += _bresenham(*full[-1], *p)[1:]
        else:
            full.append(p)
    return np.asarray(_clean_path(full), np.int64).reshape(-1, 2)


def _bresenham(x0, y0, x1, y1):
    out = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        out.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def iso(field, levels, min_len=3):
    """Iso-lines of a field by marching squares, rasterised as 1-px 8-connected pixel paths with no
    doubled corners (strata on a cliff, contour bands, the rim of a puddle).
    Returns a list of (level, (N, 2) int array of x, y) in path order; shorter paths are dropped."""
    f = np.asarray(field, np.float64)
    H, W = f.shape
    out = []
    for lv in np.atleast_1d(levels):
        for poly in _chain(_segments(f, float(lv))):
            p = pixel_path(poly)
            p = p[(p[:, 0] >= 0) & (p[:, 0] < W) & (p[:, 1] >= 0) & (p[:, 1] < H)]
            if len(p) >= min_len:
                out.append((float(lv), p))
    return out


def path_mask(shape, paths):
    """Rasterise pixel paths (as from iso or pixel_path) into a boolean mask."""
    m = np.zeros(shape, bool)
    for p in paths:
        p = p[1] if isinstance(p, tuple) else p
        m[p[:, 1], p[:, 0]] = True
    return m


# ---------------------------------------------------------------- erosion
def _brush(radius, W):
    offs, w = [], []
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            d = np.hypot(dx, dy)
            if d < radius:
                offs.append(dy * W + dx)
                w.append(1 - d / radius)
    w = np.asarray(w)
    return np.asarray(offs, np.int64), w / w.sum()


def erode(height, drops=2000, seed=0, inertia=0.05, capacity=4.0, min_capacity=0.01, deposit=0.3,
          erosion=0.3, evaporate=0.02, gravity=4.0, radius=3, max_life=40, sea=None):
    """Droplet hydraulic erosion: each drop runs downhill with inertia, picks up material through a
    weighted brush while it is under capacity (speed x water x slope), and drops it where it slows
    or climbs. Carves gullies, fans and cliffs into a height field (any scale; 0..1 is typical).

    For cliffs, gullies and top-down maps of 96 px and up; below that the gullies are thinner than
    a pixel and the result reads as noise (overkill). Returns (new height, info) where info holds
    `eroded`, `deposited` and `carried` (material leaving the map); eroded = deposited + carried."""
    h = np.asarray(height, np.float64).copy()
    H, W = h.shape
    flat = h.reshape(-1)
    rng = np.random.default_rng(seed)
    offs, bw = _brush(radius, W)
    lo, hi = radius + 1, min(H, W) - radius - 2
    if hi <= lo:
        raise ValueError("erode: height field too small for the brush radius")
    eroded = deposited = carried = 0.0

    def grad(px, py):
        ix, iy = int(px), int(py)
        u, v = px - ix, py - iy
        i = iy * W + ix
        a, b, c, d = flat[i], flat[i + 1], flat[i + W], flat[i + W + 1]
        gx = (b - a) * (1 - v) + (d - c) * v
        gy = (c - a) * (1 - u) + (d - b) * u
        return gx, gy, a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v

    def put(px, py, amt):
        ix, iy = int(px), int(py)
        u, v = px - ix, py - iy
        i = iy * W + ix
        flat[i] += amt * (1 - u) * (1 - v)
        flat[i + 1] += amt * u * (1 - v)
        flat[i + W] += amt * (1 - u) * v
        flat[i + W + 1] += amt * u * v

    xs = lo + rng.random(drops) * (W - radius - 2 - lo)
    ys = lo + rng.random(drops) * (H - radius - 2 - lo)
    for k in range(drops):
        px, py = xs[k], ys[k]
        dx = dy = 0.0
        speed, water, sed = 1.0, 1.0, 0.0
        if sea is not None and grad(px, py)[2] < sea:
            continue
        for _ in range(max_life):
            gx, gy, h0 = grad(px, py)
            ox, oy = px, py
            dx = dx * inertia - gx * (1 - inertia)
            dy = dy * inertia - gy * (1 - inertia)
            ln = np.hypot(dx, dy)
            if ln < 1e-12:
                put(ox, oy, sed); deposited += sed; sed = 0.0
                break
            dx, dy = dx / ln, dy / ln
            px, py = px + dx, py + dy
            if not (lo <= px < W - radius - 2 and lo <= py < H - radius - 2):
                carried += sed
                sed = 0.0
                break
            dh = grad(px, py)[2] - h0
            if sea is not None and h0 + dh < sea:
                put(ox, oy, sed); deposited += sed; sed = 0.0
                break
            cap = max(-dh * speed * water * capacity, min_capacity)
            if sed > cap or dh > 0:
                amt = min(dh, sed) if dh > 0 else (sed - cap) * deposit
                sed -= amt
                deposited += amt
                put(ox, oy, amt)
            else:
                amt = min((cap - sed) * erosion, -dh)
                i = int(oy) * W + int(ox)
                idx = i + offs
                take = np.minimum(np.maximum(flat[idx], 0.0), amt * bw)
                flat[idx] -= take
                t = float(take.sum())
                sed += t
                eroded += t
            speed = np.sqrt(max(0.0, speed * speed - dh * gravity))
            water *= 1 - evaporate
        else:
            put(px, py, sed); deposited += sed; sed = 0.0
    return h, {"eroded": float(eroded), "deposited": float(deposited), "carried": float(carried)}


# ---------------------------------------------------------------- drainage
_N8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]


def drainage(height, sea=None):
    """Priority-flood drainage: pits are filled to their spill level, each cell drains to its
    steepest lower neighbour, and rain (1 per land cell) accumulates downstream.
    Returns (accumulation (H, W) float, receiver (H, W) int flat index or -1). Rivers are the
    cells whose accumulation passes a threshold; widen them with the brush by sqrt(accumulation)."""
    h = np.asarray(height, np.float64)
    H, W = h.shape
    F = h.copy()
    seen = np.zeros((H, W), bool)
    heap = []
    for y in range(H):
        for x in range(W):
            if x in (0, W - 1) or y in (0, H - 1):
                seen[y, x] = True
                heapq.heappush(heap, (F[y, x], y * W + x))
    order = []
    while heap:
        f, i = heapq.heappop(heap)
        order.append(i)
        cy, cx = divmod(i, W)
        for ox, oy in _N8:
            x, y = cx + ox, cy + oy
            if 0 <= x < W and 0 <= y < H and not seen[y, x]:
                seen[y, x] = True
                F[y, x] = max(h[y, x], f + 1e-6)
                heapq.heappush(heap, (F[y, x], y * W + x))
    recv = -np.ones(H * W, np.int64)
    Ff = F.reshape(-1)
    for i in range(H * W):
        cy, cx = divmod(i, W)
        best, bs = -1, 0.0
        for ox, oy in _N8:
            x, y = cx + ox, cy + oy
            if 0 <= x < W and 0 <= y < H:
                j = y * W + x
                drop = (Ff[i] - Ff[j]) / np.hypot(ox, oy)
                if drop > bs:
                    bs, best = drop, j
        recv[i] = best
    acc = (h.reshape(-1) >= sea).astype(np.float64) if sea is not None else np.ones(H * W)
    for i in reversed(order):
        r = recv[i]
        if r >= 0:
            acc[r] += acc[i]
    return acc.reshape(H, W), recv.reshape(H, W)
