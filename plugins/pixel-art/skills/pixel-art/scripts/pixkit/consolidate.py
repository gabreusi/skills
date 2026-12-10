"""Palette consolidation: merge colours the eye cannot tell apart, lock a palette for an asset set,
map an image onto it.

Merging keeps existing colours (the more frequent of two absorbs the other); it never invents a
colour, so the count never grows and an image with no pair closer than the threshold is returned
unchanged. The default threshold is the near-duplicate JND of `detect.near_dup`. A hard colour cap
is opt-in: capping a PixelLab sprite at 12 colours lost its face and beard (DESIGN.md section 1).
"""
from __future__ import annotations

import numpy as np

from .color import srgb_to_oklab
from .detect import NEAR_DUP_JND
from .grid import rgba_hex
from .patch import as_rgba

ALPHA_APART = 10.0          # added to the distance of colours with different alpha: never merged


def _hex(c):
    h = rgba_hex(c)
    return h[:7] if h.endswith("ff") else h


def colors_of(arr):
    """Unique non-transparent RGBA colours, their pixel counts, and each pixel's index (-1 = clear)."""
    a = as_rgba(arr)
    flat = a.reshape(-1, 4)
    opaque = flat[:, 3] > 0
    cols, inv, counts = np.unique(flat[opaque], axis=0, return_inverse=True, return_counts=True)
    idx = np.full(len(flat), -1, np.int64)
    idx[opaque] = inv.ravel()
    return cols, counts, idx.reshape(a.shape[:2])


def _lab(cols):
    lab = srgb_to_oklab(cols[:, :3].astype(float))
    return np.concatenate([lab, cols[:, 3:4].astype(float) / 255.0], axis=1)


def _pairs_below(lab, alive, thr, block=512):
    """(d, i, j) for alive i < j with distance < thr, sorted by d."""
    ids = np.array(sorted(alive))
    out = []
    for s in range(0, len(ids), block):
        a = ids[s:s + block]
        d = np.linalg.norm(lab[a, None, :3] - lab[None, ids, :3], axis=2)
        d += (lab[a, None, 3] != lab[None, ids, 3]) * ALPHA_APART
        ii, jj = np.nonzero(d < thr)
        for i, j in zip(ii, jj):
            if a[i] < ids[j]:
                out.append((float(d[i, j]), int(a[i]), int(ids[j])))
    out.sort()
    return out


def merge_plan(cols, counts, jnd=NEAR_DUP_JND, max_colors=None):
    """Greedy merge, closest pairs first; returns (target index per colour, merges list)."""
    lab = _lab(cols)
    n = len(cols)
    target = np.arange(n)
    weight = counts.astype(np.int64).copy()
    alive = set(range(n))
    merges = []

    def root(i):
        while target[i] != i:
            i = target[i]
        return i

    def run(thr, stop_at=None):
        for d, i, j in _pairs_below(lab, alive, thr):
            if stop_at is not None and len(alive) <= stop_at:
                return
            if i not in alive or j not in alive:
                continue
            keep, drop = (i, j) if weight[i] >= weight[j] else (j, i)
            merges.append({"d": d, "keep": _hex(cols[keep]), "drop": _hex(cols[drop]),
                           "keep_px": int(weight[keep]), "drop_px": int(weight[drop])})
            target[drop] = keep
            weight[keep] += weight[drop]
            alive.discard(drop)

    run(jnd)
    if max_colors:
        thr = jnd
        while len(alive) > max_colors and thr < 2.0:
            thr *= 1.5
            run(thr, stop_at=max_colors)
    return np.array([root(i) for i in range(n)]), merges


def merge(arr, jnd=NEAR_DUP_JND, max_colors=None):
    """Image with near-identical colours merged, and a report dict."""
    a = as_rgba(arr)
    cols, counts, idx = colors_of(a)
    if len(cols) == 0:
        return a, {"before": 0, "after": 0, "merges": [], "largest": None, "pixels_changed": 0}
    tgt, merges = merge_plan(cols, counts, jnd, max_colors)
    out = a.copy()
    m = idx >= 0
    out[m] = cols[tgt[idx[m]]]
    changed = int(np.any(out != a, axis=2).sum())
    return out, {"before": len(cols), "after": len(set(tgt.tolist())), "merges": merges,
                 "largest": max(merges, key=lambda r: r["d"]) if merges else None, "pixels_changed": changed}


def lock(arrays, jnd=NEAR_DUP_JND, max_colors=None):
    """One palette for a set of images: their colours pooled (counts summed) and merged."""
    pool = {}
    for arr in arrays:
        cols, counts, _ = colors_of(arr)
        for c, k in zip(map(tuple, cols.tolist()), counts.tolist()):
            pool[c] = pool.get(c, 0) + k
    if not pool:
        return [], {"before": 0, "after": 0, "merges": [], "largest": None}
    cols = np.array(list(pool), np.uint8)
    counts = np.array(list(pool.values()))
    tgt, merges = merge_plan(cols, counts, jnd, max_colors)
    keep = sorted(set(tgt.tolist()), key=lambda i: -counts[tgt == i].sum())
    palette = [_hex(cols[i]) for i in keep]
    return palette, {"before": len(cols), "after": len(palette), "merges": merges,
                     "largest": max(merges, key=lambda r: r["d"]) if merges else None}


def map_to_palette(arr, palette, l_weight=2.0):
    """Each colour to its nearest palette colour (OKLab, L weighted to keep values). Returns
    (image, report) with the distance of every colour that moved."""
    from .grid import parse_hex
    a = as_rgba(arr)
    pal = np.array([parse_hex(h) if isinstance(h, str) else tuple(h) for h in palette], np.uint8)
    cols, counts, idx = colors_of(a)
    if len(cols) == 0:
        return a, {"colors": 0, "moved": []}
    lc, lp = _lab(cols), _lab(pal)
    w = np.array([l_weight, 1.0, 1.0])
    d = np.linalg.norm((lc[:, None, :3] - lp[None, :, :3]) * w, axis=2)
    d += (lc[:, None, 3] != lp[None, :, 3]) * ALPHA_APART
    near = d.argmin(axis=1)
    dist = d[np.arange(len(cols)), near]
    out = a.copy()
    m = idx >= 0
    out[m] = pal[near[idx[m]]]
    moved = sorted(({"from": _hex(cols[i]), "to": _hex(pal[near[i]]), "d": float(dist[i]), "px": int(counts[i])}
                    for i in range(len(cols)) if dist[i] > 0), key=lambda r: -r["d"])
    return out, {"colors": len(cols), "after": len(set(near.tolist())), "moved": moved,
                 "pixels_changed": int(np.any(out != a, axis=2).sum())}
