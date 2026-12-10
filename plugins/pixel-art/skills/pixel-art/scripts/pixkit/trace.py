"""reference-trace: turn a reference (owner image, mannequin render, licensed photo) into the
proportion, pose and light of a layer. The trace supplies proportion, pose and light; every pixel
decision after the rebuild is the maker's (clean by hand in an override or an ASCII layer).

Pipeline (see references/trace.md): crop -> mask -> value bands (+ optional material parts)
-> fit to the target height at k times -> roles -> raster core -> hand cleanup -> score.
"""
import numpy as np
from PIL import Image
from .color import srgb_to_oklab
from .morph import label, fill_holes, largest, dilate, erode


def load(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im, np.float64)
    return a[..., :3], a[..., 3]


def crop(arr, box):
    x, y, w, h = box
    return arr[y:y + h, x:x + w]


def mask_alpha(alpha, thr=128):
    return alpha >= thr


def mask_polygon(shape, pts):
    from .draw import polygon
    return polygon(shape[0], shape[1], pts)


def mask_border(rgb, tol=0.08, open_px=1):
    """Subject = everything not connected to the border through colours close (OKLab) to the
    border's median colour. Good for photos on plain backgrounds and for renders."""
    lab = srgb_to_oklab(rgb)
    border = np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    ref = np.median(border, axis=0)
    near = np.linalg.norm(lab - ref, axis=-1) < tol
    lab_ids, n = label(near, conn=4)
    edge_ids = set(np.unique(np.concatenate([lab_ids[0], lab_ids[-1], lab_ids[:, 0], lab_ids[:, -1]])).tolist()) - {0}
    bg = np.isin(lab_ids, list(edge_ids))
    m = ~bg
    if open_px:
        m = dilate(erode(m, open_px), open_px)
    return fill_holes(largest(m))


def lightness(rgb):
    return srgb_to_oklab(rgb)[..., 0]


def mode_filter(lab_map, r=1):
    """Majority of each (2r+1)^2 window; removes speckle from band maps before downscaling."""
    H, W = lab_map.shape
    vals = np.unique(lab_map)
    best = np.zeros((H, W)); out = lab_map.copy()
    p = np.pad(lab_map, r, mode="edge")
    for v in vals:
        cnt = np.zeros((H, W))
        for dy in range(2 * r + 1):
            for dx in range(2 * r + 1):
                cnt += p[dy:dy + H, dx:dx + W] == v
        take = cnt > best
        out[take] = v
        best = np.maximum(best, cnt)
    return out


def bands(rgb, mask, n=4, smooth=1, edges=None):
    """Value bands 1..n (dark to light) inside the mask, by L quantiles (or given L edges)."""
    L = lightness(rgb)
    v = L[mask]
    if edges is None:
        edges = np.quantile(v, np.linspace(0, 1, n + 1)[1:-1]) if v.size else []
    b = np.searchsorted(np.asarray(edges), L) + 1
    b = np.where(mask, b, 0)
    if smooth:
        f = mode_filter(b, smooth)
        b = np.where(mask, np.where(f > 0, f, b), 0)
    return b.astype(np.int32), list(map(float, edges))


def parts(rgb, mask, k=3, seed=0, iters=20):
    """Material parts by k-means on OKLab chroma (a, b) and a little L: skin vs cloth vs hair.
    Returns labels 1..k (0 outside) and the centres."""
    lab = srgb_to_oklab(rgb)
    X = lab[mask] * np.array([0.5, 1.0, 1.0])
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), size=min(k, len(X)), replace=False)]
    for _ in range(iters):
        d = ((X[:, None, :] - C[None]) ** 2).sum(-1)
        a = d.argmin(1)
        for j in range(len(C)):
            if (a == j).any():
                C[j] = X[a == j].mean(0)
    out = np.zeros(mask.shape, np.int32)
    out[mask] = a + 1
    return out, C


def fit(arr, height, k=8, order="nearest"):
    """Resize a label map so the subject (the whole array) is `height` target pixels tall at k x."""
    H, W = arr.shape
    th = int(round(height * k))
    tw = max(1, int(round(W * th / H)))
    im = Image.fromarray(arr.astype(np.int32), "I")
    return np.asarray(im.resize((tw, th), Image.NEAREST), np.int32)


def to_roles(band_map, ramp_ids, part_map=None, part_ramps=None):
    """Band b (1..n) -> ramp_ids[b-1]; with parts, part p uses part_ramps[p] (list of role ids).
    Ramps shorter than the band count clamp to their ends."""
    out = np.zeros(band_map.shape, np.int32)
    on = band_map > 0
    if part_map is None:
        ids = np.asarray(ramp_ids)
        out[on] = ids[np.clip(band_map[on] - 1, 0, len(ids) - 1)]
        return out
    for p, ids in part_ramps.items():
        ids = np.asarray(ids)
        m = on & (part_map == p)
        out[m] = ids[np.clip(band_map[m] - 1, 0, len(ids) - 1)]
    return out


def coverage_mask(mask_hi, k, W, H, offset=(0, 0), thr=0.5):
    from .raster import _cells
    c = _cells(mask_hi.astype(np.int32), W, H, k, offset[0], offset[1], 0)
    return c.mean(-1) >= thr


def iou(a, b):
    a, b = a.astype(bool), b.astype(bool)
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 1.0
