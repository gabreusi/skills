"""One-pixel internal outlines; never enlarge the canvas (ALG-05, FUN-07)."""
import numpy as np


def edge(mask):
    """Opaque pixels that touch transparency (or the canvas border) in 4 directions."""
    p = np.pad(mask, 1)
    return mask & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])


def apply(indices, steps, mask, regions, materials, legend, config):
    """dark: fixed palette index. selout: one ramp step darker than the lit value, capped at
    the lower half of the material ramp, so lit edges stay softer than shadowed ones."""
    result = indices.copy()
    boundary = edge(mask)
    for char, name in legend.items():  # material opt-out: `outline: false`
        if materials[name].get("outline", True) is False:
            boundary &= regions != char
    if config["mode"] == "dark":
        result[boundary] = config["index"]
    elif config["mode"] == "selout":
        for char, name in legend.items():
            ramp = np.asarray(materials[name]["ramp"])
            cap = max(0, len(ramp) // 2 - 1)
            sel = boundary & (regions == char)
            result[sel] = ramp[np.clip(np.minimum(steps[sel] - 1, cap), 0, len(ramp) - 1)]
    return result
