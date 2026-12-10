"""Side-view parallax scenes (ENV-05..07) with one shared light (LIT-01, VAL-15).

scene:
  frames: 16                 # demo scroll frames
  scroll: 2                  # px per frame of a speed-1 layer
  layers:                    # back to front; every layer is horizontally periodic in canvas width
    - {name: sky, generator: gradient, ramp: [i0, i1, ...], speed: [0, 1]}    # top -> bottom bands, dithered
    - {name: far, generator: ridge, material: far, base: 60, amplitude: 14, waves: [[1, 1.0], [3, .4]],
       seed: 2, speed: [1, 4]}
    - {name: ground, generator: ridge, material: grass, base: 96, amplitude: 4, waves: [[2, 1.0]],
       seed: 5, speed: [1, 1], flat: 0.6}
  sprites:                   # optional, drawn on top at frame 0; must share the scene light file
    - {spec: walk.yaml, at: [x, y], frame: 0}

ridge: altitude(x) = base - amplitude * sum(a * sin(2*pi*k*x/W + phase)); integer k keeps the
layer periodic, so the parallax wraps without a seam. Surface normals come from the ridge
slope (left-facing slopes catch an upper-left light), never from distance to the outline.
"""
import math

import numpy as np

from .errors import SpecError
from . import anim, dither, light as lightmod, outline as outlinemod, render as rendermod, spec as specmod

LAYER = {"name", "generator", "ramp", "material", "base", "amplitude", "waves", "seed", "speed", "flat",
         "dither", "outline", "notes"}


def check(s):
    sc = s["scene"]
    specmod.keys(sc, {"frames", "scroll", "layers", "sprites", "notes"}, "scene")
    sc.setdefault("frames", 1)
    sc.setdefault("scroll", 1)
    specmod.integer(sc["frames"], "scene.frames", 1, 240)
    specmod.integer(sc["scroll"], "scene.scroll", 0, 64)
    if not isinstance(sc.get("layers"), list) or not sc["layers"]:
        raise SpecError("scene.layers must be a nonempty list")
    for i, layer in enumerate(sc["layers"]):
        label = f"scene.layers[{i}]"
        specmod.keys(layer, LAYER, label)
        layer.setdefault("name", f"layer{i}")
        layer.setdefault("speed", [1, 1])
        specmod.vector(layer["speed"], 2, f"{label}.speed", integers=True)
        if layer["speed"][1] < 1:
            raise SpecError(f"{label}.speed denominator must be >= 1")
        if layer.get("generator") == "gradient":
            if not isinstance(layer.get("ramp"), list) or len(layer["ramp"]) < 2:
                raise SpecError(f"{label}: gradient needs ramp with >= 2 indices")
            for idx in layer["ramp"]:
                specmod._index(idx, s["_palette"], f"{label}.ramp")
        elif layer.get("generator") == "ridge":
            if layer.get("material") not in s["materials"]:
                raise SpecError(f"{label}: ridge needs a material defined in materials")
            for k, default in (("base", s["canvas"][1] // 2), ("amplitude", 8), ("seed", i), ("flat", 0.)):
                layer.setdefault(k, default)
                specmod.number(layer[k], f"{label}.{k}", 0)
            layer.setdefault("waves", [[1, 1.], [2, .5]])
            for wv in layer["waves"]:
                specmod.vector(wv, 2, f"{label}.waves item")
                if type(wv[0]) is not int or wv[0] < 1:
                    raise SpecError(f"{label}: wave frequency must be an integer >= 1 (periodicity)")
        else:
            raise SpecError(f"{label}.generator must be gradient or ridge")
    for i, sp in enumerate(sc.get("sprites", [])):
        specmod.keys(sp, {"spec", "at", "frame"}, f"scene.sprites[{i}]")
        specmod.vector(sp.get("at"), 2, f"scene.sprites[{i}].at", integers=True)


def ridge_profile(layer, xs, period):
    """Altitude at pixel centres xs; integer wave numbers keep it periodic in `period`."""
    rng = np.random.default_rng(int(layer["seed"]))
    x = np.asarray(xs, float) + .5
    total = np.zeros(len(x))
    norm = sum(abs(a) for _, a in layer["waves"]) or 1
    for k, a in layer["waves"]:
        total += a * np.sin(2 * math.pi * k * x / period + rng.uniform(0, 2 * math.pi))
    total /= norm
    flat = layer.get("flat", 0)
    if flat:
        total = np.sign(total) * np.maximum(np.abs(total) - flat, 0) / max(1e-9, 1 - flat)
    return layer["base"] - layer["amplitude"] * total


def render_layer(s, layer, width=None):
    """Render [0, width) of a horizontally periodic layer. Lighting and outline are computed
    with one period of margin on each side, so the canvas edge is never mistaken for a
    silhouette edge (that would draw a seam when the layer wraps)."""
    period = s["canvas"][0]
    w = width or period
    h = s["canvas"][1]
    if layer["generator"] == "gradient":  # ramp is listed top -> bottom
        yy = np.indices((h, w))[0]
        ramp = layer["ramp"]
        st = dither.steps(yy / max(1, h - 1), len(ramp), layer.get("dither", s["dither"]))
        return np.asarray(ramp)[st], np.ones((h, w), bool)
    xs = np.arange(-period, w + period)
    W = len(xs)
    yy = np.indices((h, W))[0]
    alt = ridge_profile(layer, xs, period)
    slope = (ridge_profile(layer, xs + 1, period) - ridge_profile(layer, xs - 1, period)) / 2
    mask = yy >= np.floor(alt)[None, :]
    nx = np.repeat(slope[None, :], h, 0)
    depth = np.clip((yy - alt[None, :]) / 10, 0, 1)
    normals = lightmod.normalize(np.stack([nx * (1 - .7 * depth), -.6 * (1 - depth), np.ones((h, W))], -1))
    mat = s["materials"][layer["material"]]
    level = lightmod.shade(normals, s["_light"], mat)
    st = dither.steps(level, len(mat["ramp"]), layer.get("dither", "none"), origin=(-period % 4, 0))
    idx = np.asarray(mat["ramp"])[st]
    regions = np.where(mask, "R", ".")
    mode = layer.get("outline", s["outline"]["mode"])
    idx = outlinemod.apply(idx, st, mask, regions, s["materials"], {"R": layer["material"]},
                           {**s["outline"], "mode": mode})
    # the bottom canvas edge is not a silhouette edge either: restore the unoutlined bottom row
    idx[-1] = np.asarray(mat["ramp"])[st[-1]]
    idx, mask = idx[:, period:period + w], mask[:, period:period + w]
    return np.where(mask, idx, 0), mask


def render(s):
    check(s)
    sc = s["scene"]
    w, h = s["canvas"]
    layers = [(layer, *render_layer(s, layer)) for layer in sc["layers"]]
    sprites, refs = [], []
    for sp in sc.get("sprites", []):
        from pathlib import Path
        child = specmod.load(Path(s["_base"]) / sp["spec"])
        refs.append((sp["spec"], child["_light_path"], child["_light_hash"]))
        if child["_palette"] != s["_palette"]:
            raise SpecError(f"scene sprite {sp['spec']} uses a different palette", "VAL-01")
        a = rendermod.render(child)
        sprites.append((a.frames[sp.get("frame", 0) % len(a.frames)], sp["at"], a))
    frames = []
    for f in range(sc["frames"]):
        idx = np.zeros((h, w), int)
        mask = np.zeros((h, w), bool)
        for layer, li, lm in layers:
            num, den = layer["speed"]
            off = (f * sc["scroll"] * num // den) % w
            li, lm = np.roll(li, -off, 1), np.roll(lm, -off, 1)
            idx[lm], mask[lm] = li[lm], True
        for fr, (x, y), a in sprites:
            if len(a.frames) > 1:
                fr = a.frames[f % len(a.frames)]
            px, py = x - fr.pivot[0], y - fr.pivot[1]
            sh, sw = fr.mask.shape
            sub = (slice(max(py, 0), min(py + sh, h)), slice(max(px, 0), min(px + sw, w)))
            src = (slice(sub[0].start - py, sub[0].stop - py), slice(sub[1].start - px, sub[1].stop - px))
            m = fr.mask[src]
            idx[sub][m] = fr.indices[src][m]
            mask[sub] |= m
        frames.append(rendermod.Frame(idx, mask, s["duration"], (0, 0), None, None, s))
    asset = rendermod.Asset(s, frames, s["_palette"])
    name = s["name"]
    files = {f"{name}.png": rendermod.encode(rendermod.to_image(frames[0], s["_palette"], s["export"]["mode"]))}
    for k, (layer, li, lm) in enumerate(layers):
        files[f"{name}-layer{k}-{layer['name']}.png"] = rendermod.encode(
            rendermod.to_image(rendermod.Frame(li, lm), s["_palette"], s["export"]["mode"]))
    if len(frames) > 1:
        gif, problem = anim.gif_bytes(asset)
        if gif:
            files[f"{name}-parallax.gif"] = gif
        if problem:
            asset.extra.setdefault("notes", []).append(problem)
    asset.extra.update(files=files, validate=[files[f"{name}.png"]], light_refs=refs, layers=layers,
                       layer_check=lambda: layer_problems(s, layers))
    return asset


def layer_problems(s, layers):
    """ENV-07: each layer wraps (render at 2W repeats exactly). ENV-06: depth by contrast."""
    from . import palette as pal
    errors, warns = [], []
    L = pal.to_oklab(s["_palette"])[:, 0]
    contrast = []
    for k, (layer, li, lm) in enumerate(layers):
        if layer["generator"] == "ridge":
            wide_i, wide_m = render_layer(s, layer, 2 * s["canvas"][0])
            w = s["canvas"][0]
            if not (np.array_equal(wide_i[:, :w], wide_i[:, w:]) and np.array_equal(wide_m[:, :w], wide_m[:, w:])):
                errors.append((f"layer {layer['name']} is not periodic in the canvas width (parallax seam)", 0, 0))
            vals = L[li[lm]]
            contrast.append((k, layer["name"], float(vals.max() - vals.min()) if vals.size else 0.))
    for (k0, n0, c0), (k1, n1, c1) in zip(contrast, contrast[1:]):
        if c0 > c1 + .02:
            warns.append((f"far layer {n0} has more value contrast ({c0:.2f}) than nearer {n1} ({c1:.2f})", 0, 0))
    return errors, warns
