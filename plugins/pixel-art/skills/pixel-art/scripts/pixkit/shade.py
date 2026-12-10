"""Directional shading of a flat mask (heightmap-light): a pseudo-height from the mask, normals,
N.L against one light, then ramp steps. Avoids pillow shading: the light has a direction, so the
dark band does not follow the whole outline.

    roles_ids = roles.ramps["slime"]           # dark to light
    buf = shade_mask(mask, roles_ids, light=(-1, -1, 1.2))

For a lit layer, height_dome(mask) is the plain-mask height producer: L.fill_lit(mask, "slime",
height=height_dome(mask)) and the piece's light does the rest (pixkit/lighting.py).
"""
import numpy as np
from .morph import distance


def height_dome(mask, power=0.6, height=None, profile="power", smooth=2):
    """A height field rising from the mask's edge. profile="power": (d/max)^power x max on the
    chamfer distance (shade_mask's dome: a conical peak). profile="round": a spherical section
    over the exact distance, smoothed `smooth` times inside the mask, flat at the top and
    without the medial-axis crease: the producer for lit lumps, slimes and cloud lobes."""
    if profile == "round":
        from .morph import edt
        m = np.asarray(mask, bool)
        d = edt(m)
        for _ in range(smooth):
            acc = np.zeros_like(d)
            cnt = np.zeros_like(d)
            pd, pm = np.pad(d, 1), np.pad(m, 1)
            H, W = d.shape
            for dy in range(3):
                for dx in range(3):
                    acc += np.where(pm[dy:dy + H, dx:dx + W], pd[dy:dy + H, dx:dx + W], 0)
                    cnt += pm[dy:dy + H, dx:dx + W]
            d = np.where(m, acc / np.maximum(cnt, 1), 0)
        r = d.max() if d.max() > 0 else 1
        h = np.sqrt(np.clip(2 * r * d - d * d, 0, None))
        if height is not None:
            h = h / r * height
        return np.where(m, h, 0.0)
    d = distance(mask)
    m = d.max() if d.max() > 0 else 1
    h = (d / m) ** power
    if height is not None:
        h = h * height
    return h * m


def normals(h):
    from .lighting import normals_from_height
    return normals_from_height(h)


def lambert(mask, light=(-1.0, -1.0, 1.2), height=None, ambient=0.15, power=0.6):
    """N.L in [0, 1] inside the mask. `height` overrides the dome (any float array)."""
    from .lighting import lambert_level
    h = height_dome(mask, power) if height is None else height
    return np.where(mask, lambert_level(normals(h), light, ambient), 0.0)


def shade_mask(mask, roles_ids, light=(-1.0, -1.0, 1.2), height=None, edges=None, ambient=0.15,
               power=0.6, seam=0.0, seed=0):
    """Ramp steps from N.L; edges are N.L thresholds (default: even split of the lit range).
    One mask, its own light: for whole pieces use lit layers and piece.light (lighting.py)."""
    from .draw import ramp_bands
    from .lighting import default_edges
    v = lambert(mask, light, height, ambient, power)
    n = len(roles_ids)
    if edges is None:
        edges = default_edges(n, ambient)
    return ramp_bands(mask, v, roles_ids, edges=edges, seam=seam, seed=seed)
