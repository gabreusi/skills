"""Pure render: regions -> normals -> light -> ramp steps -> dither -> outline -> overrides.

Every asset kind renders to an `Asset` (index buffers + binary masks + timing). Encoding to
PNG happens in `encode`, and the validator re-reads the encoded bytes (VAL-01, FMT-01).
"""
from dataclasses import dataclass, field
import io

import numpy as np
from PIL import Image

from . import light, dither, outline, spec as specmod


@dataclass
class Frame:
    indices: np.ndarray            # (h, w) palette indices
    mask: np.ndarray               # (h, w) bool, True = opaque
    duration: int = 100            # ms
    pivot: tuple = (0, 0)
    regions: np.ndarray = None     # (h, w) region chars, for heuristics
    levels: np.ndarray = None      # (h, w) light level 0..1 before quantization
    spec: dict = None              # resolved spec of this frame


@dataclass
class Asset:
    spec: dict
    frames: list
    colors: list
    extra: dict = field(default_factory=dict)


def region_grid(text):
    return np.array([list(row) for row in text.splitlines()])


def buffers(s, regions=None, periodic=False):
    """Render one resolved region spec. `periodic` lights a 3x3 tiled copy (seam test)."""
    regions = region_grid(s["regions"]) if regions is None else regions
    if periodic:
        tiled = np.tile(regions, (3, 3))
        sub = {**s, "regions": "\n".join("".join(r) for r in tiled), "canvas": [tiled.shape[1], tiled.shape[0]],
               "overrides": [], "materials": _tile_materials(s["materials"], regions.shape)}
        big = buffers(sub, tiled, periodic=False)
        h, w = regions.shape
        crop = tuple(a[h:2 * h, w:2 * w] if a is not None else None for a in big[:5])
        indices, mask = crop[0].copy(), crop[1].copy()
        _overrides(indices, mask, s["overrides"])
        return (indices, mask) + crop[2:]
    mask = regions != "."
    h, w = mask.shape
    normals = np.zeros((h, w, 3))
    normals[..., 2] = 1
    heights = np.zeros((h, w))
    for char, name in s["legend"].items():
        region = regions == char
        n, z = light.normals(region, s["materials"][name]["volume"])
        normals[region], heights[region] = n[region], z[region]
    cfg = s["_light"]
    shadow = light.shadow_mask(heights, mask, cfg["direction"]) if cfg["cast_shadow"] else None
    indices = np.zeros((h, w), int)
    steps = np.zeros((h, w), int)
    levels = np.zeros((h, w))
    for char, name in s["legend"].items():
        region = regions == char
        material = s["materials"][name]
        level = light.shade(normals, cfg, material, shadow)
        st = dither.steps(level, len(material["ramp"]), s["dither"])
        steps[region] = st[region]
        indices[region] = np.asarray(material["ramp"])[st[region]]
        levels[region] = level[region]
    indices = outline.apply(indices, steps, mask, regions, s["materials"], s["legend"], s["outline"])
    _overrides(indices, mask, s["overrides"])
    return indices, mask, regions, levels, heights


def _tile_materials(materials, shape, n=3):
    """Explicit bounds/heightmaps refer to one tile; repeat them for an n x n periodic context."""
    h, w = shape
    out = {}
    for name, mat in materials.items():
        vol = dict(mat["volume"])
        if vol["type"] == "heightmap":
            vol["heightmap"] = np.tile(np.asarray(vol["heightmap"], float), (n, n)).tolist()
        elif "bounds" in vol:
            x, y, bw, bh = vol["bounds"]
            vol["bounds"] = [x + w * (n // 2), y + h * (n // 2), bw, bh]
        out[name] = {**mat, "volume": vol}
    return out


def _overrides(indices, mask, overrides):
    for x, y, index in overrides:
        if index == -1:
            mask[y, x] = False
            indices[y, x] = 0
        else:
            indices[y, x] = index
            mask[y, x] = True


def render_regions(s):
    frames = []
    for fs in specmod.frames(s):
        indices, mask, regions, levels, _ = buffers(fs, periodic=bool(fs["repeat"]))
        frames.append(Frame(indices, mask, fs["duration"], tuple(fs["pivot"]), regions, levels, fs))
    return Asset(s, frames, s["_palette"])


def render(s):
    kind = s["kind"]
    if kind == "particles":
        from . import particles
        return particles.render(s)
    if kind == "tileset":
        from . import tiles
        return tiles.render(s)
    if kind == "scene":
        from . import scene
        return scene.render(s)
    return render_regions(s)


def to_image(frame, colors, mode="P"):
    indices, mask = frame.indices, frame.mask
    if mode == "RGBA":
        rgba = np.zeros((*mask.shape, 4), np.uint8)
        rgba[..., :3] = np.array(colors, np.uint8)[indices]
        rgba[..., 3] = mask.astype(np.uint8) * 255
        rgba[~mask, :3] = 0
        return Image.fromarray(rgba, "RGBA")
    transparent = len(colors) if len(colors) < 256 else None
    data = indices.astype(np.uint8)
    if transparent is not None:
        data[~mask] = transparent
    image = Image.fromarray(data, "L").convert("P")
    flat = [int(c) for color in colors for c in color]
    if transparent is not None:
        flat += [0, 0, 0]
    image.putpalette(flat + [0] * (768 - len(flat)))
    if transparent is not None and (~mask).any():
        image.info["transparency"] = transparent
    return image


def encode(image):
    """Deterministic PNG bytes: fixed compression, no metadata chunks (FMT-03)."""
    buf = io.BytesIO()
    params = {"format": "PNG", "optimize": False, "compress_level": 9}
    if image.mode == "P" and "transparency" in image.info:
        params["transparency"] = image.info["transparency"]
    image.save(buf, **params)
    return buf.getvalue()


def save_png(image, path):
    data = encode(image)
    with open(path, "wb") as fh:
        fh.write(data)
    return data
