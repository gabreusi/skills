"""Sprite sheets with Aseprite-style JSON (FMT-06), GIF (FMT-04/08) and APNG (FMT-05)."""
import io
import json

import numpy as np
from PIL import Image

from . import render, __version__


def sheet(asset, mode="P", columns=None):
    frames = asset.frames
    h, w = frames[0].mask.shape
    columns = columns or len(frames)
    rows = -(-len(frames) // columns)
    idx = np.zeros((rows * h, columns * w), int)
    mask = np.zeros((rows * h, columns * w), bool)
    entries = []
    name = asset.spec.get("name", "asset")
    for i, fr in enumerate(frames):
        x, y = (i % columns) * w, (i // columns) * h
        idx[y:y + h, x:x + w], mask[y:y + h, x:x + w] = fr.indices, fr.mask
        entries.append({"filename": f"{name} {i}.aseprite", "frame": {"x": x, "y": y, "w": w, "h": h},
                        "rotated": False, "trimmed": False,
                        "spriteSourceSize": {"x": 0, "y": 0, "w": w, "h": h},
                        "sourceSize": {"w": w, "h": h}, "duration": fr.duration})
    image = render.to_image(render.Frame(idx, mask), asset.colors, mode)
    slices = [{"name": "pivot", "color": "#0000ffff",
               "keys": [{"frame": i, "bounds": {"x": 0, "y": 0, "w": w, "h": h},
                         "pivot": {"x": int(fr.pivot[0]), "y": int(fr.pivot[1])}} for i, fr in enumerate(frames)]}]
    hb = asset.spec.get("hitbox")
    if hb:
        slices.append({"name": "hitbox", "color": "#ff0000ff",
                       "keys": [{"frame": 0, "bounds": {"x": hb[0], "y": hb[1], "w": hb[2], "h": hb[3]}}]})
    meta = {"app": "pixel-art skill pxl.py", "version": __version__, "image": f"{name}-sheet.png",
            "format": "I8" if mode == "P" else "RGBA8888", "size": {"w": columns * w, "h": rows * h},
            "scale": "1",
            "frameTags": [{"name": name, "from": 0, "to": len(frames) - 1,
                           "direction": "forward", "repeat": "0" if asset.spec.get("loop", True) else "1"}],
            "layers": [{"name": "art", "opacity": 255, "blendMode": "normal"}], "slices": slices,
            "x-pixel-art": {"loop": asset.spec.get("loop", True), "light": asset.spec.get("_light_hash"),
                            "pivot_convention": "pixel coordinates inside each frame"}}
    return image, {"frames": entries, "meta": meta}


def frame_images(asset, mode="P"):
    return [render.to_image(fr, asset.colors, mode) for fr in asset.frames]


def gif_bytes(asset):
    """Returns (bytes or None, problem). GIF stores centiseconds: refuse silent rounding."""
    durations = [fr.duration for fr in asset.frames]
    bad = [d for d in durations if d % 10]
    if bad:
        first = next(i for i, d in enumerate(durations) if d % 10)
        return None, (f"durations {bad} ms are not multiples of 10 ms (GIF centiseconds); APNG keeps them", first)
    if len(asset.colors) > 255:
        return None, "GIF needs <=255 colors plus transparency"
    images = frame_images(asset, "P")
    transparent = len(asset.colors)
    buf = io.BytesIO()
    params = dict(format="GIF", save_all=True, append_images=images[1:], duration=durations,
                  disposal=2, optimize=False, transparency=transparent)
    if asset.spec.get("loop", True):
        params["loop"] = 0
    images[0].save(buf, **params)
    problem = None
    if any(d < 20 for d in durations):
        problem = ("frames shorter than 20 ms are slowed down by many GIF viewers",
                   next(i for i, d in enumerate(durations) if d < 20))
    return buf.getvalue(), problem


def apng_bytes(asset):
    images = frame_images(asset, "RGBA")
    buf = io.BytesIO()
    params = dict(format="PNG", save_all=True, append_images=images[1:],
                  duration=[fr.duration for fr in asset.frames], disposal=1, blend=0,
                  optimize=False, compress_level=9, default_image=False)
    params["loop"] = 0 if asset.spec.get("loop", True) else 1
    images[0].save(buf, **params)
    return buf.getvalue()


def read_gif_durations(data):
    image = Image.open(io.BytesIO(data))
    out = []
    for i in range(getattr(image, "n_frames", 1)):
        image.seek(i)
        out.append(image.info.get("duration"))
    return out


def write_json(obj, path):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=False)
        fh.write("\n")
