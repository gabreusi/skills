"""Adapters for methods that produce colours natively: pxl.py specs (parametric-spec) and SVG
(vector-raster). Both end as role layers so they combine with every other method."""
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from .color import rgb2hex

SVGNS = "http://www.w3.org/2000/svg"


def from_pxl(spec_path, piece, name, x=0, y=0, z=0, prefix=None, **layer_kw):
    """Render a pxl.py spec and paste it as a layer at (x, y). Each palette index it uses becomes a
    role `<prefix>.<index>` with the exact colour, so the spec's ramps stay intact."""
    from pixelart import render, spec as specmod
    s = specmod.load(spec_path)
    asset = render.render(s)
    pal = asset.colors
    prefix = prefix or name
    frames = asset.frames
    animated = len(frames) > 1 and piece.frames > 1
    L = piece.layer(name, z=z, method="parametric-spec", source=str(spec_path), animated=animated, **layer_kw)
    for fi, fr in enumerate(frames[:piece.frames] if animated else frames[:1]):
        idx = np.asarray(fr.indices)
        m = np.asarray(fr.mask, bool)
        arr = np.zeros(idx.shape, np.int32)
        for v in np.unique(idx[m]):
            rn = f"{prefix}.{int(v)}"
            if rn not in piece.roles.names:
                piece.roles.add(rn, 0, hex=rgb2hex(pal[int(v)]), tags={"spec"})
            arr[m & (idx == v)] = piece.roles.id(rn)
        L.paste(arr, x, y, frame=fi if animated else None)
    return L


def _key_colours(roles):
    """A distinct key colour per role id for crisp SVG rendering (decoded exactly afterwards)."""
    return {rid: ((rid >> 8) & 255, rid & 255, 200) for rid in range(1, len(roles.names))}


def from_svg(svg, piece, W=None, H=None, k=8, z0=10, group="hires"):
    """Render each top-level <g id=...> of an SVG as one layer at k x the canvas.

    Fills and strokes name roles as "@ramp.step" (e.g. fill="@skin.2"). Layer attributes:
    data-priority, data-mandatory="1", data-min-cov, data-z, data-tags="figure,emissive".
    Rendering uses shape-rendering crispEdges, so every pixel decodes to exactly one role.
    """
    text = open(svg).read() if os.path.exists(str(svg)) else str(svg)
    keys = _key_colours(piece.roles)
    def sub(m):
        rid = piece.roles.id(m.group(1))
        return "#%02x%02x%02x" % keys[rid]
    text = re.sub(r"@([A-Za-z0-9_\-]+\.[0-9]+|[A-Za-z0-9_\-]+)", lambda m: sub(m) if m.group(1) in piece.roles.names else m.group(0), text)
    ET.register_namespace("", SVGNS)
    root = ET.fromstring(text)
    root.set("shape-rendering", "crispEdges")
    W, H = W or piece.W, H or piece.H
    root.set("width", str(W * k)); root.set("height", str(H * k))
    if root.get("viewBox") is None:
        root.set("viewBox", f"0 0 {W} {H}")
    groups = [g for g in list(root) if g.tag == f"{{{SVGNS}}}g" and g.get("id")]
    inv = {v: rid for rid, v in keys.items()}
    tmp = tempfile.mkdtemp(prefix="pixkit-svg-")
    layers = []
    for i, g in enumerate(groups):
        for h in groups:
            if h is g:
                h.attrib.pop("display", None)
            else:
                h.set("display", "none")
        p = os.path.join(tmp, f"{i}.svg")
        ET.ElementTree(root).write(p)
        png = p[:-4] + ".png"
        subprocess.run(["rsvg-convert", p, "-w", str(W * k), "-h", str(H * k), "-o", png], check=True)
        a = np.asarray(Image.open(png).convert("RGBA"))
        buf = np.zeros(a.shape[:2], np.int32)
        on = a[..., 3] >= 128
        cols = a[..., :3][on]
        ids = np.array([inv.get(tuple(c), 0) for c in map(tuple, cols)], np.int32) if len(cols) else np.zeros(0, np.int32)
        buf[on] = ids
        tags = set(t for t in (g.get("data-tags") or "").split(",") if t)
        L = piece.layer(g.get("id"), z=float(g.get("data-z", z0 + i)), method="vector-raster", source=str(svg),
                        scale=k, tags=tags, priority=float(g.get("data-priority", 1)),
                        mandatory=g.get("data-mandatory") == "1", min_cov=float(g.get("data-min-cov", 0.2)), group=group)
        L.buf[:] = buf
        layers.append(L)
    return layers
