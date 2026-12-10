"""Shapes from through-points, and light that follows a form.

A maker types a few points the outline must pass through; the curve between them is computed. That
is different from typing every vertex of a polygon (which comes out angular) or control points of a
Bezier curve (which the curve does not touch). All functions return boolean masks (H, W).
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

SS = 4  # supersampling: a pixel is set when at least half of it is covered


def spline(pts, closed=False, n=24):
    """Points along the smooth (Catmull-Rom) curve that passes through every point of `pts`."""
    p = np.asarray(pts, float)
    p = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(p[-2])
    return np.array(out)


def _cover(H, W, poly):
    big = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(big).polygon([(x * SS, y * SS) for x, y in poly], fill=255)
    return np.asarray(big, float).reshape(H, SS, W, SS).mean((1, 3)) / 255.0 >= 0.5


def shape(H, W, pts):
    """A smooth closed mass through the points, given in order around the outline (5-9 points; add
    one where the outline must turn). For hair masses, collars, sleeves, cloth."""
    return _cover(H, W, spline(pts, closed=True) + 0.5)


def ribbon(H, W, pts, w0=6.0, w1=1.0, mid=None):
    """A clean band along the smooth curve through the points, `w0` px wide at the first point and
    `w1` at the last (`mid`: the width halfway, for a band that swells). For straps, ribbons, stems."""
    c = spline(pts) + 0.5
    t = np.linspace(0, 1, len(c))
    w = w0 + (w1 - w0) * t if mid is None else np.where(t < 0.5, w0 + (mid - w0) * t * 2, mid + (w1 - mid) * (t - 0.5) * 2)
    d = np.gradient(c, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    return _cover(H, W, np.vstack([c + nrm * w[:, None] / 2, (c - nrm * w[:, None] / 2)[::-1]]))


def line(H, W, pts):
    """A 1-px line along the smooth curve through the points."""
    c = spline(pts)
    m = np.zeros((H, W), bool)
    m[np.clip(np.round(c[:, 1]).astype(int), 0, H - 1), np.clip(np.round(c[:, 0]).astype(int), 0, W - 1)] = True
    return m


def shift(mask, dx=0, dy=0):
    """The mask moved by (dx, dy); what leaves the canvas is lost."""
    out = np.zeros_like(mask)
    H, W = mask.shape
    ys, xs = np.nonzero(mask)
    ys, xs = ys + dy, xs + dx
    ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
    out[ys[ok], xs[ok]] = True
    return out


def grow(mask, n=1):
    """The mask grown by n px (4-neighbour steps)."""
    m = mask.copy()
    for _ in range(n):
        m = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    return m


def cast_down(caster, onto, dy=4, dx=0):
    """The shadow `caster` throws on the form under it: the caster moved down by `dy` (and `dx` away
    from the light), kept where it falls on `onto`. Chin on neck, fringe on forehead, collar on cloth."""
    return shift(caster, dx, dy) & onto & ~caster


def far_side(mask, light="left", width=4, up=1):
    """The band of a form that faces away from the light: within `width` px of its far edge. It
    follows the outline, unlike a straight split. light: "left" or "right" (where the light is)."""
    return mask & ~shift(mask, -(width if light == "left" else -width), -up)
