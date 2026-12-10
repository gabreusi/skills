"""index-buffer / vector-raster primitives: masks without anti-aliasing.

All functions return boolean masks of shape (H, W) (or draw into one) so the caller chooses roles.
Coordinates are in the layer's resolution (multiply by the layer scale for high-res layers).
Use these for man-made forms; organic forms belong to organic.py.
"""
import numpy as np


def canvas(H, W):
    return np.zeros((H, W), bool)


def polygon(H, W, pts):
    """Even-odd fill of a polygon, sampled at pixel centres."""
    pts = np.asarray(pts, dtype=np.float64)
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    inside = np.zeros((H, W), bool)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        cond = (y1 > yy) != (y2 > yy)
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = x1 + (yy - y1) * (x2 - x1) / (y2 - y1)
        inside ^= cond & (xx < xc)
    return inside


def rect(H, W, x, y, w, h):
    m = np.zeros((H, W), bool)
    m[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0)] = True
    return m


def ellipse(H, W, cx, cy, rx, ry):
    """For man-made round things only (wheels, coins, lenses). Organic forms: organic.blob."""
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0


def line(H, W, x0, y0, x1, y1, m=None):
    """Bresenham 1-px line (8-connected, no doubled corners)."""
    m = np.zeros((H, W), bool) if m is None else m
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        if 0 <= x0 < W and 0 <= y0 < H:
            m[y0, x0] = True
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return m


def polyline(H, W, pts, m=None):
    m = np.zeros((H, W), bool) if m is None else m
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        line(H, W, a, b, c, d, m)
    return m


def ramp_bands(mask, field, roles_ids, edges=None, seam=0.0, seed=0):
    """Fill `mask` with value bands of `field` (any float array, e.g. y or N.L).

    roles_ids: dark to light; edges: thresholds in field units (default: equal quantiles).
    seam: jitter amplitude of band boundaries (field units), for ragged seams instead of dither.
    Returns an int array of role ids (0 outside mask).
    """
    rng = np.random.default_rng(seed)
    f = field.astype(np.float64).copy()
    if seam:
        from .noise import value_noise
        f = f + seam * (value_noise(mask.shape, scale=3, seed=seed) - 0.5) * 2
    vals = f[mask]
    if edges is None:
        edges = np.quantile(vals, np.linspace(0, 1, len(roles_ids) + 1)[1:-1]) if vals.size else []
    k = np.searchsorted(np.asarray(edges), f)
    out = np.zeros(mask.shape, np.int32)
    out[mask] = np.asarray(roles_ids)[np.clip(k[mask], 0, len(roles_ids) - 1)]
    return out


def iso_box(H, W, x, y, w, d, h):
    """Masks (top, left, right) of an isometric box with 2:1 pixel lines.

    (x, y) is the top vertex of the top face; w and d are the footprint edge lengths in pixels
    along the two iso axes (x steps 2 per 1 y), h the height in pixels.
    """
    top = polygon(H, W, [(x, y), (x + 2 * w, y + w), (x + 2 * w - 2 * d, y + w + d), (x - 2 * d, y + d)])
    left = polygon(H, W, [(x - 2 * d, y + d), (x + 2 * w - 2 * d, y + w + d), (x + 2 * w - 2 * d, y + w + d + h), (x - 2 * d, y + d + h)])
    right = polygon(H, W, [(x + 2 * w - 2 * d, y + w + d), (x + 2 * w, y + w), (x + 2 * w, y + w + h), (x + 2 * w - 2 * d, y + w + d + h)])
    return top, left & ~top, right & ~top & ~left
