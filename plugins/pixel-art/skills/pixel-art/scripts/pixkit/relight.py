"""Normals from finished art, and relighting through lighting.py (also for PixelLab output).

    ramps = ramps_from_manifest(manifest, rgba) or ramps_auto(rgba)     # colour -> (ramp, step)
    est = estimate(rgba, ramps)                                         # height, normals, material
    out = apply(rgba, ramps, Light(key=((1, -0.3, 0.6), "warm", 0.6)), est, variants={"warm": 25})

The estimate infers height from each pixel's ramp step inside each material region (a rounded
base from the region's shape, raised where the step is light and lowered where it is dark,
smoothed). It works on rounded forms and badly on small details, and refuses below 24 px.
"""
import numpy as np
from .color import srgb_to_oklab, rgb2hex
from .roles import Roles
from .shade import height_dome
from .morph import label
from . import lighting

MIN_SIZE = 24


def _colours(rgba):
    a = np.asarray(rgba)
    op = a[..., 3] >= 128
    key = np.where(op, (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2], -1)
    return op, key


def ramps_from_manifest(manifest, rgba):
    """{colour key: (ramp, step, n)} from a Piece manifest's roles (ramp variants map to their
    base ramp); colours of the image not in a ramp are left out (kept as they are)."""
    out = {}
    sizes = {}
    for r in manifest["roles"]:
        if r.get("ramp"):
            base = r["ramp"].split("@")[0]
            sizes[base] = max(sizes.get(base, 0), r["step"] + 1)
    for r in manifest["roles"]:
        if not r.get("ramp"):
            continue
        h = r["hex"].lstrip("#")
        k = int(h, 16)
        base = r["ramp"].split("@")[0]
        out[k] = (base, int(r["step"]), sizes[base])
    _, key = _colours(rgba)
    present = set(np.unique(key[key >= 0]).tolist())
    return {k: v for k, v in out.items() if k in present}


def ramps_auto(rgba, hue_tol=28.0, grey=0.035):
    """Group the image's colours into ramps by hue (greys together) and order each by OKLab L.
    A guess: check it with --ramps manifest.json when the piece came from pixkit."""
    _, key = _colours(rgba)
    ks = np.unique(key[key >= 0])
    if not len(ks):
        return {}
    rgb = np.stack([(ks >> 16) & 255, (ks >> 8) & 255, ks & 255], -1).astype(np.float64)
    lab = srgb_to_oklab(rgb)
    ch = np.hypot(lab[:, 1], lab[:, 2])
    hue = np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360
    n = len(ks)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            gi, gj = ch[i] < grey, ch[j] < grey
            dh = abs((hue[i] - hue[j] + 180) % 360 - 180)
            if (gi and gj) or (not gi and not gj and dh < hue_tol):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    out = {}
    for gi, (root, members) in enumerate(sorted(groups.items())):
        members.sort(key=lambda i: lab[i, 0])
        for step, i in enumerate(members):
            out[int(ks[i])] = (f"r{gi}", step, len(members))
    return out


def _pred_steps(level, n, ambient):
    """The step lighting.quantise picks for a default material (darkest kept for contact)."""
    if n >= 4:
        return np.clip(np.searchsorted(np.asarray(lighting.default_edges(n - 1, ambient)), level) + 1, 0, n - 1)
    return np.clip(np.searchsorted(np.asarray(lighting.default_edges(n, ambient)), level), 0, n - 1)


def estimate(rgba, ramps, light_dir=(-1.0, -1.0, 1.2), relief=1.0, smooth=1, ambient=lighting.AMBIENT):
    """Height and normals per pixel from ramp steps, assuming the art was lit from `light_dir`.
    Each material region gets a rounded base (shade.height_dome, profile round); where a pixel's
    step is lighter than that base would give under the light, its normal tilts toward the light,
    where darker, away (about 14 degrees x relief per step). Returns a dict: material (ramp per
    pixel, '' = none), step, n, height, normal, region labels, warnings."""
    a = np.asarray(rgba)
    H, W = a.shape[:2]
    if min(H, W) < MIN_SIZE:
        raise ValueError(f"estimate refuses images under {MIN_SIZE} px a side ({W}x{H}): at that size "
                         "each light pixel is a decision; relight by hand (light/relight-by-recolor)")
    op, key = _colours(a)
    mat = np.full((H, W), "", object)
    step = np.zeros((H, W), np.int32)
    nsteps = np.ones((H, W), np.int32)
    for k, (r, s, n) in ramps.items():
        sel = key == k
        mat[sel], step[sel], nsteps[sel] = r, s, n
    inside = op & (mat != "")
    height = np.zeros((H, W))
    region = np.zeros((H, W), np.int32)
    nxt = 1
    warnings = ["estimate: works on rounded forms; small details and hard planes come out soft"]
    for r in sorted(set(mat[inside].tolist())):
        lab, cnt = label(mat == r, 4)
        for i in range(1, cnt + 1):
            m = lab == i
            region[m] = nxt
            nxt += 1
            if m.sum() < 12:
                warnings.append(f"region of {r} with {int(m.sum())} px: too small to estimate, left flat")
                continue
            height[m] = height_dome(m, profile="round")[m]
    n0 = lighting.normals_from_height(height, inside=inside)
    L = lighting.unit(light_dir)
    pred = np.zeros((H, W), np.int32)
    for nn in np.unique(nsteps[inside]):
        sel = inside & (nsteps == nn)
        pred[sel] = _pred_steps(lighting.lambert_level(n0, L, ambient)[sel], int(nn), ambient)
    diff = np.where(inside, step - pred, 0).astype(float)
    for _ in range(smooth):
        diff = np.where(inside, lighting._box(diff, region), 0.0)
    t = L - (n0 @ L)[..., None] * n0                    # toward the light, tangent to the surface
    t = lighting.unit(t)
    ang = np.radians(14.0 * relief) * diff
    normal = lighting.unit(n0 * np.cos(ang)[..., None] + t * np.sin(ang)[..., None])
    normal[~inside] = (0, 0, 1)
    return {"material": mat, "step": step, "n": nsteps, "height": height, "normal": normal,
            "region": region, "warnings": warnings}


def apply(rgba, ramps, light, est=None, manifest=None, variants=None, shading="smooth"):
    """Re-quantise a piece under a new light: every pixel in a ramp gets the step (and ramp
    variant) the light picks; pixels outside ramps keep their colour. `variants` {"warm": hue
    delta, or (target hue, degrees)} builds ramp@warm variants for a coloured light (new colours,
    on purpose).
    Returns (RGBA uint8, the Roles used)."""
    a = np.asarray(rgba).copy()
    H, W = a.shape[:2]
    est = est or estimate(a, ramps)
    _, key = _colours(a)
    roles = Roles()
    by_ramp = {}
    for k, (r, s, n) in ramps.items():
        by_ramp.setdefault(r, {})[s] = k
    for r, steps in sorted(by_ramp.items()):
        n = max(steps) + 1
        hexes = []
        for s in range(n):
            k = steps.get(s, steps[min(steps, key=lambda q: abs(q - s))])
            hexes.append(rgb2hex(((k >> 16) & 255, (k >> 8) & 255, k & 255)))
        ids = [roles.add(f"{r}.{s}", 0, hex=hexes[s], ramp=r, step=s) for s in range(n)]
        roles.ramps[r] = ids
        for vname, v in (variants or {}).items():
            if isinstance(v, (tuple, list)):
                roles.variant(r, vname, toward=tuple(v), chroma_scale=1.15)
            else:
                roles.variant(r, vname, hue_delta=v)
    material = np.zeros((H, W), np.int32)
    for r in by_ramp:
        material[est["material"] == r] = roles.ramps[r][0]
    z = np.zeros((H, W))
    li = lighting.LitInput("piece", 0, material, est["height"], est["normal"], z, z, z,
                           est["region"], shading, "clean", 0, {"stack": True})
    buf = lighting.render([li], light, roles, {}, (H, W))["piece"]
    table = roles.table()
    sel = buf > 0
    a[sel] = table[buf[sel]]
    return a, roles


PRESETS = {
    "day": dict(key=((-1.0, -1.0, 1.2), None, 0.85), sky=(0.1, None)),
    "dusk": dict(key=((1.0, -0.25, 0.55), "warm", 0.6), sky=(0.08, None), ambient=0.12),
    "night": dict(key=((-0.6, -1.0, 0.9), "cool", 0.3), ambient=0.1),
    "torch": dict(key=((0.0, -1.0, 1.0), None, 0.0), ambient=0.08),
    "magic": dict(key=((0.0, -1.0, 1.0), None, 0.0), ambient=0.08),
}
WARM, COOL, MAGIC = (60.0, 25.0), (250.0, 30.0), (300.0, 60.0)     # (target hue, degrees moved)
PRESET_VARIANTS = {"dusk": {"warm": WARM}, "night": {"cool": COOL}, "torch": {"warm": WARM},
                   "magic": {"cool": MAGIC}}
