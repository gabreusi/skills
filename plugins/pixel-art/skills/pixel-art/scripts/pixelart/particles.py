"""Seeded particle emitters (FX-01). Age -> ramp step; positions snap to the integer grid.

particles:
  frames: 12                    # number of output frames
  durations: [40, 40, ...]      # optional ms per frame (default: top-level duration)
  emitters:
    - type: burst | stream      # burst: `count` at `start`; stream: `rate` per frame
      origin: [x, y]
      count: 20 / rate: 2
      start: 0                  # first frame the emitter is active
      stop: 99                  # stream only: last emitting frame
      speed: [min, max]         # px per frame
      angle: [min, max]         # degrees; 0 = right, -90 = up
      gravity: 0.0              # px per frame^2 (positive = down)
      drag: 1.0                 # velocity multiplier per frame
      life: [min, max]          # frames
      size: [start, end]        # disc radius in px; < 0.75 draws a single pixel
      ramp: [indices]           # young -> old (e.g. white, yellow, orange, red, smoke)
      lit: false                # true: discs get one step darker on the side away from the light
      jitter: 0                 # random px wobble per frame
"""
import math

import numpy as np

from .errors import SpecError
from . import light as lightmod, render as rendermod, spec as specmod

EMITTER = {"type", "origin", "count", "rate", "start", "stop", "speed", "angle", "gravity", "drag",
           "life", "size", "ramp", "lit", "jitter", "notes"}


def check(s):
    block = s["particles"]
    specmod.keys(block, {"frames", "durations", "emitters", "notes"}, "particles")
    specmod.integer(block.get("frames"), "particles.frames", 1, 240)
    if "durations" in block:
        if not isinstance(block["durations"], list) or len(block["durations"]) != block["frames"]:
            raise SpecError("particles.durations must list one duration (ms) per frame")
        for d in block["durations"]:
            specmod.integer(d, "particles.durations", 1, 655350)
    if not isinstance(block.get("emitters"), list) or not block["emitters"]:
        raise SpecError("particles.emitters must be a nonempty list")
    for i, e in enumerate(block["emitters"]):
        label = f"particles.emitters[{i}]"
        specmod.keys(e, EMITTER, label)
        if e.get("type") not in ("burst", "stream"):
            raise SpecError(f"{label}.type must be burst or stream")
        specmod.vector(e.get("origin"), 2, f"{label}.origin")
        for k, default in (("speed", [0, 1]), ("angle", [0, 360]), ("life", [4, 8]), ("size", [0, 0])):
            e.setdefault(k, default)
            specmod.vector(e[k], 2, f"{label}.{k}")
        if e["life"][0] < 1 or e["life"][1] < e["life"][0]:
            raise SpecError(f"{label}.life must be [min>=1, max>=min]")
        for k, default in (("gravity", 0.), ("drag", 1.), ("jitter", 0.), ("start", 0), ("stop", 10**6),
                           ("count", 10), ("rate", 1)):
            e.setdefault(k, default)
            specmod.number(e[k], f"{label}.{k}", 0 if k != "gravity" else -10)
        e.setdefault("lit", False)
        if not isinstance(e.get("ramp"), list) or not e["ramp"]:
            raise SpecError(f"{label}.ramp (young -> old palette indices) required")
        for idx in e["ramp"]:
            specmod._index(idx, s["_palette"], f"{label}.ramp")


def simulate(s):
    """Return per-frame lists of (x, y, radius, ramp, step, lit) with deterministic RNG."""
    block = s["particles"]
    n = block["frames"]
    live = []
    out = [[] for _ in range(n)]
    for ei, e in enumerate(block["emitters"]):
        rng = np.random.default_rng([s["seed"], ei])
        births = []
        if e["type"] == "burst":
            births = [int(e["start"])] * int(e["count"])
        else:
            for f in range(int(e["start"]), min(n, int(e["stop"]) + 1)):
                births += [f] * int(e["rate"])
        for born in births:
            ang = math.radians(rng.uniform(*e["angle"]))
            spd = rng.uniform(*e["speed"])
            life = int(rng.integers(int(e["life"][0]), int(e["life"][1]) + 1))
            live.append({"e": e, "born": born, "life": life, "x": float(e["origin"][0]), "y": float(e["origin"][1]),
                         "vx": spd * math.cos(ang), "vy": spd * math.sin(ang), "rng_j": rng.uniform(-1, 1, size=(life, 2))})
    for p in live:
        e = p["e"]
        x, y, vx, vy = p["x"], p["y"], p["vx"], p["vy"]
        for age in range(p["life"]):
            f = p["born"] + age
            if f >= n:
                break
            t = age / max(1, p["life"] - 1)
            radius = e["size"][0] + (e["size"][1] - e["size"][0]) * t
            step = min(len(e["ramp"]) - 1, int(t * len(e["ramp"])))
            jx, jy = p["rng_j"][age] * e["jitter"]
            out[f].append((x + jx, y + jy, radius, e["ramp"], step, e["lit"]))
            x, y = x + vx, y + vy
            vx, vy = vx * e["drag"], vy * e["drag"] + e["gravity"]
    return out


def rasterize(items, w, h, light_cfg):
    idx = np.zeros((h, w), int)
    mask = np.zeros((h, w), bool)
    singles = set()
    yy, xx = np.indices((h, w))
    ldir = lightmod.normalize(light_cfg["direction"])
    for x, y, r, ramp, step, lit in items:
        if r < .75:
            px, py = int(math.floor(x + .5)), int(math.floor(y + .5))
            if 0 <= px < w and 0 <= py < h:
                idx[py, px], mask[py, px] = ramp[step], True
                singles.add((px, py))
            continue
        cx, cy = math.floor(x) + .5, math.floor(y) + .5  # grid-snapped centre: no subpixel drift
        dx, dy = xx + .5 - cx, yy + .5 - cy
        disc = dx * dx + dy * dy <= r * r
        st = np.full((h, w), step)
        if lit:
            nz = np.sqrt(np.clip(1 - (dx * dx + dy * dy) / (r * r), 0, 1))
            n = np.stack([dx / r, dy / r, nz], -1)
            facing = n @ ldir
            st = np.where(facing < .35, np.minimum(step + 1, len(ramp) - 1), step)
        idx[disc] = np.asarray(ramp)[st[disc]]
        mask[disc] = True
    alone = {(px, py) for px, py in singles}
    return idx, mask, alone


def render(s):
    check(s)
    w, h = s["canvas"]
    frames = []
    for f, items in enumerate(simulate(s)):
        idx, mask, singles = rasterize(items, w, h, s["_light"])
        dur = s["particles"].get("durations", [s["duration"]] * s["particles"]["frames"])[f]
        fr = rendermod.Frame(idx, mask, dur, tuple(s["pivot"]), None, None, s)
        fr.intentional = singles  # single-pixel particles are declared sparks (ALG-12 exception)
        frames.append(fr)
    if "frames" in s:
        raise SpecError("particles use particles.frames; top-level frames patches are not allowed")
    return rendermod.Asset(s, frames, s["_palette"])
