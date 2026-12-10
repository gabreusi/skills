"""Binary morphology, labelling and distance in plain numpy (no scipy)."""
import numpy as np

N4 = [(0, 1), (0, -1), (1, 0), (-1, 0)]
N8 = N4 + [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def shift(a, dy, dx, fill=0):
    out = np.full_like(a, fill)
    H, W = a.shape[:2]
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    out[yd, xd] = a[ys, xs]
    return out


def dilate(m, n=1, conn=8):
    m = m.astype(bool)
    for _ in range(n):
        acc = m.copy()
        for dy, dx in (N8 if conn == 8 else N4):
            acc |= shift(m, dy, dx, False)
        m = acc
    return m


def erode(m, n=1, conn=8):
    return ~dilate(~m.astype(bool), n, conn)


def edge(m, conn=4):
    """Pixels of m with at least one neighbour outside m (the inner boundary ring)."""
    m = m.astype(bool)
    return m & ~erode(m, 1, conn)


def neighbours_same(buf, conn=8):
    """Count of neighbours with the same value as each pixel (out of canvas counts as different)."""
    cnt = np.zeros(buf.shape, dtype=np.int16)
    for dy, dx in (N8 if conn == 8 else N4):
        cnt += (shift(buf, dy, dx, -999999) == buf)
    return cnt


def label(m, conn=8):
    """Connected components of a boolean mask: (labels int32, count). Run-length union-find."""
    m = np.asarray(m, dtype=bool)
    H, W = m.shape
    parent = []

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    runs = []          # per row: list of (x0, x1, id)
    for y in range(H):
        row = m[y].astype(np.int8)
        d = np.diff(np.concatenate([[0], row, [0]]))
        starts = np.nonzero(d == 1)[0]
        ends = np.nonzero(d == -1)[0] - 1
        cur = []
        prev = runs[-1] if runs else []
        j = 0
        for x0, x1 in zip(starts.tolist(), ends.tolist()):
            rid = len(parent)
            parent.append(rid)
            lo, hi = (x0 - 1, x1 + 1) if conn == 8 else (x0, x1)
            while j < len(prev) and prev[j][1] < lo:
                j += 1
            k = j
            while k < len(prev) and prev[k][0] <= hi:
                a, b = find(rid), find(prev[k][2])
                if a != b:
                    parent[max(a, b)] = min(a, b)
                k += 1
            cur.append((x0, x1, rid))
        runs.append(cur)
    lab = np.zeros((H, W), dtype=np.int32)
    roots = {}
    for y, cur in enumerate(runs):
        for x0, x1, rid in cur:
            r = find(rid)
            if r not in roots:
                roots[r] = len(roots) + 1
            lab[y, x0:x1 + 1] = roots[r]
    return lab, len(roots)


def distance(m):
    """Approximate Euclidean distance from each True pixel to the nearest False pixel (chamfer 3-4)."""
    m = m.astype(bool)
    H, W = m.shape
    big = 10 ** 6
    d = np.where(m, big, 0).astype(np.int64)
    d = np.pad(d, 1, constant_values=0)
    for y in range(1, H + 1):
        row = d[y]
        up = d[y - 1]
        cand = np.minimum.reduce([row, up + 3, np.roll(up, 1) + 4, np.roll(up, -1) + 4])
        for x in range(1, W + 1):
            v = min(cand[x], row[x - 1] + 3)
            row[x] = v
        d[y] = row
    for y in range(H, 0, -1):
        row = d[y]
        dn = d[y + 1]
        cand = np.minimum.reduce([row, dn + 3, np.roll(dn, 1) + 4, np.roll(dn, -1) + 4])
        for x in range(W, 0, -1):
            v = min(cand[x], row[x + 1] + 3)
            row[x] = v
        d[y] = row
    return d[1:-1, 1:-1] / 3.0


def fill_holes(m):
    """Fill background regions not connected to the border."""
    m = m.astype(bool)
    bg = ~m
    lab, n = label(bg, conn=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
    keep = np.isin(lab, list(border - {0}))
    return m | (bg & ~keep)


def largest(m, conn=8):
    lab, n = label(m, conn)
    if n == 0:
        return m.astype(bool)
    counts = np.bincount(lab.reshape(-1))
    counts[0] = 0
    return lab == counts.argmax()


def edt(m):
    """Exact Euclidean distance from each True pixel centre to the nearest False pixel centre (the
    canvas edge counts as False just outside). Brute force in chunks: fine up to ~256 px a side."""
    m = np.asarray(m, bool)
    H, W = m.shape
    p = np.pad(m, 1)
    outside = ~p
    border = outside & dilate(p, 1, 8)
    by, bx = np.nonzero(border)
    out = np.zeros((H, W))
    ys, xs = np.nonzero(m)
    if not len(ys) or not len(by):
        return out
    by, bx = by - 1.0, bx - 1.0
    best = np.empty(len(ys))
    for i in range(0, len(ys), 2048):
        dy = ys[i:i + 2048, None] - by[None, :]
        dx = xs[i:i + 2048, None] - bx[None, :]
        best[i:i + 2048] = np.sqrt((dy * dy + dx * dx).min(1))
    out[ys, xs] = best
    return out
