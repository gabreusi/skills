"""heightmap-light for whole pieces: lit layers resolved by one scene light on the native grid.

A lit layer stores material (its roles' ramp) and height, plus optional normal, emission, gloss,
occlusion and region channels; the piece's one Light turns them into ramp steps after the raster
core has reduced every layer to the target grid, so the terminator is decided on the final grid.

    roles.ramp("rock", L=[0.22, 0.36, 0.5, 0.64, 0.78], hue=250, chroma=0.03)
    roles.variant("rock", "warm", hue_delta=+35)          # rock@warm: same values, the key's hue
    piece.light = Light(key=((-1, -1, 1.2), "warm", 0.85), sky=(0.15, None))
    rock = piece.layer("rock", z=2, lit=True, shading="region")
    rock.fill_lit(mask, "rock", height=shade.height_dome(mask))       # or paint height with the brush
    rock.normal[...] = facet_normals; rock.region[...] = cells.labels  # faceted: one tone per face
    piece.export("out/")                                               # light resolved in native()

Light picks a step on a ramp and never multiplies RGB: a coloured key or sky light switches a
pixel to a variant ramp (`rock@warm`) with the same values, so the palette holds.
Coordinates: x right, y down, z toward the viewer; light directions point toward the light
((-1, -1, 1.2) = upper left, in front).

Computed light is for pieces of about 48 px and up and for scenes; on 16-32 px sprites each light
pixel is a decision and hand-drawing stays the method.
"""
from dataclasses import dataclass, field
import numpy as np

AMBIENT = 0.15


# ---------------------------------------------------------------- shared formula pieces
def unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def direct(normals, direction):
    """max(0, N.L): the key's Lambert term (shared with pixelart/light.py)."""
    return np.maximum(0, normals @ unit(direction))


def rim_term(normals, direction, intensity, power):
    facing = np.maximum(0, normals @ unit(direction))
    return intensity * (1 - np.clip(normals[..., 2], 0, 1)) ** power * facing


def blinn(normals, direction, power, intensity):
    """Blinn-Phong highlight with the viewer on +z."""
    half = unit(unit(direction) + [0, 0, 1])
    return np.maximum(0, normals @ half) ** power * intensity


def lambert_level(normals, direction, ambient=AMBIENT):
    """ambient + (1 - ambient) N.L, clipped: the level of shade.shade_mask and sdf renders."""
    L = np.asarray(direction, np.float64)
    L = L / np.linalg.norm(L)
    v = np.clip((normals * L).sum(-1), 0, 1)
    return ambient + (1 - ambient) * v


def default_edges(n, ambient=AMBIENT):
    """Even split of the lit range into n steps (shade_mask's default)."""
    return list(np.linspace(ambient + 0.12, 0.92, n + 1)[1:-1]) if n > 1 else []


def normals_from_height(h, inside=None):
    """Normals (x right, y down, z out) from a height field. With `inside`, differences use only
    pixels inside (the edge is replicated), so a flat slab has flat normals up to its rim."""
    h = np.asarray(h, np.float64)
    if inside is None:
        gy, gx = np.gradient(h)
    else:
        m = np.asarray(inside, bool)
        gx, gy = np.zeros_like(h), np.zeros_like(h)
        for axis, g in ((1, gx), (0, gy)):
            fwd = np.roll(h, -1, axis)
            bwd = np.roll(h, 1, axis)
            mf = np.roll(m, -1, axis)
            mb = np.roll(m, 1, axis)
            if axis == 1:
                mf[:, -1] = False; mb[:, 0] = False
            else:
                mf[-1, :] = False; mb[0, :] = False
            f = np.where(mf, fwd, h)
            b = np.where(mb, bwd, h)
            span = mf.astype(float) + mb.astype(float)
            g[...] = np.where(span > 0, (f - b) / np.maximum(span, 1), 0.0)
    n = np.stack([-gx, -gy, np.ones_like(h)], axis=-1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


# ---------------------------------------------------------------- the light
@dataclass
class Point:  # noqa: D101 (documented below)
    """A point light: position (x, y) in native pixels and height z above the surface; `radius`
    is where its light ends; `steps` how many flat bands its falloff is cut into; `shift` a ramp
    variant (e.g. "warm") for the pixels it lights where it outshines the key; `reserve`
    keeps the brightest step of lit ramps for emitters (light/emissive-reserve): paint the lamp
    itself in its own layer with that step, or give its lit pixels emission >= 0.5."""
    x: float
    y: float
    z: float = 6.0
    radius: float = 24.0
    intensity: float = 0.6
    steps: int = 3
    shift: str = None
    reserve: bool = True            # keep the top step of every lit ramp for emitters


@dataclass
class Material:
    """Per-ramp options. half_lambert: softer wrap (leaves, cloth, clouds). edges: level
    thresholds (len = steps - 1) on the normalised level in [0, 1] (ambient alone is ambient /
    max(1, total); full key on a facing surface is 1); giving edges hands you every step, so the
    contact rule is off. highlight: the step specular pixels take (default the top).
    contact: on ramps of 4+ steps the darkest step is kept for contact and painted occlusion
    (shading/darkest-step-only-at-occlusion); the key's shadow side bottoms out one step above
    it. Faceted forms that need every step for faces: contact=False."""
    half_lambert: bool = False
    edges: list = None
    highlight: int = None
    contact: bool = True


class Light:
    def __init__(self, key=((-1.0, -1.0, 1.2), None, 0.85), sky=(0.0, None), rim=None, points=(),
                 ambient=AMBIENT, shadows=True, occlusion=0.0, bounce=0.0, shadow_shift=None):
        """key: (direction, ramp-variant shift or None, intensity). sky: (intensity, shift): light
        from above on up-facing normals (light/sky-color-on-up-faces). rim: (direction, intensity,
        power) or None. points: [Point]. shadows: cast shadows between lit layers. occlusion:
        strength of the height-based crevice darkening. bounce: strength of light thrown back
        from the surface below onto shadow sides. shadow_shift: ramp variant for cast shadows
        (light/tinted-cast-shadow)."""
        if isinstance(key, dict):
            key = (key["direction"], key.get("shift"), key.get("intensity", 1 - ambient))
        if np.isscalar(key[0]):                    # a bare direction
            key = (key,)
        key = tuple(key)
        d = key[0]
        shift = key[1] if len(key) > 1 else None
        intensity = key[2] if len(key) > 2 else 1 - ambient
        if np.asarray(d, float).shape != (3,) or not np.any(d):
            raise ValueError("Light key direction must be a nonzero (x, y, z) vector")
        self.key_dir = unit(d)
        self.key_shift = shift
        self.key_int = float(intensity)
        self.sky_int, self.sky_shift = (float(sky[0]), sky[1]) if sky else (0.0, None)
        self.rim = rim
        self.points = [p if isinstance(p, Point) else Point(**p) for p in points]
        self.ambient = float(ambient)
        self.shadows, self.occlusion, self.bounce = shadows, float(occlusion), float(bounce)
        self.shadow_shift = shadow_shift

    @property
    def top(self):
        """Full light: the level is divided by this. The sum of the terms, never below 1, so a
        dim light (a night key, ambient only) stays dim instead of being stretched to white."""
        t = self.ambient + self.key_int + self.sky_int
        if self.rim:
            t += self.rim[1]
        return max(t, 1.0)

    def describe(self):
        return {"key": [list(map(float, self.key_dir)), self.key_shift, self.key_int],
                "sky": [self.sky_int, self.sky_shift], "rim": self.rim, "ambient": self.ambient,
                "points": [p.__dict__ for p in self.points], "shadows": self.shadows,
                "occlusion": self.occlusion, "bounce": self.bounce, "shadow_shift": self.shadow_shift}


# ---------------------------------------------------------------- ramps
def base_ramp(roles, rid):
    r = roles.info[int(rid)]["ramp"]
    return None if r is None else r.split("@")[0]


def ramp_ids(roles, ramp, shift=None):
    if shift and f"{ramp}@{shift}" in roles.ramps:
        return roles.ramps[f"{ramp}@{shift}"]
    return roles.ramps[ramp]


# ---------------------------------------------------------------- resolution of one frame
@dataclass
class LitInput:
    """One lit layer on the native grid."""
    name: str
    z: float
    material: np.ndarray            # role ids (any step of the material's ramp), 0 = empty
    height: np.ndarray
    normal: np.ndarray              # (H, W, 3); zero vectors = derive from height
    emission: np.ndarray
    gloss: np.ndarray
    occlusion: np.ndarray
    region: np.ndarray
    shading: str = "smooth"         # smooth | region | raw
    terminator: str = "clean"       # clean | toothed
    seed: int = 0
    extra: dict = field(default_factory=dict)


def layer_normals(li):
    m = li.material > 0
    n = normals_from_height(li.height, inside=m)
    given = np.linalg.norm(li.normal, axis=-1) > 1e-6
    if given.any():
        n = np.where(given[..., None], unit(li.normal), n)
    return n


def point_terms(points, n, height, shape):
    """Point lights on a lit layer: falloff cut into `steps` flat bands by distance (light/spill-
    flat-bands-crossed-by-structure), times a wrapped N.L toward the light so structure crosses
    the bands. Returns (total contribution, the variant of the strongest light per pixel)."""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    total = np.zeros(shape)
    best = np.zeros(shape)
    var = np.full(shape, "", object)
    for p in points:
        dx, dy, dz = p.x - xx, p.y - yy, p.z - height
        f = np.clip(1 - np.hypot(dx, dy) / max(p.radius, 1e-6), 0, 1)
        fq = np.ceil(f * p.steps) / max(p.steps, 1)
        Lv = unit(np.stack([dx, dy, dz], -1))
        nl = np.clip((n * Lv).sum(-1), 0, 1)
        c = p.intensity * fq * (0.4 + 0.6 * nl)
        total += c
        if p.shift:
            var[(c > best) & (c > 0)] = p.shift
        best = np.maximum(best, c)
    return total, var


def levels(li, light, mats, roles, shadow=None, occ_extra=None, bounce=None, point=None):
    """Per-pixel level in [0, 1] for one lit layer, and the terms used to choose ramp variants."""
    m = li.material > 0
    n = layer_normals(li)
    half = np.zeros(m.shape, bool)
    for rid in np.unique(li.material[m]):
        if mats.get(base_ramp(roles, rid), Material()).half_lambert:
            half |= li.material == rid
    nl = n @ light.key_dir
    lam = np.where(half, (0.5 * nl + 0.5) ** 2, np.maximum(nl, 0))
    lit = 1.0 - (shadow.astype(float) if shadow is not None else 0.0)
    key = light.key_int * lam * lit
    sky = light.sky_int * (0.5 - 0.5 * n[..., 1])
    occ = np.clip(li.occlusion + (occ_extra if occ_extra is not None else 0.0), 0, 1)
    bounced = np.zeros(m.shape, bool)
    bl = 0.0
    if bounce is not None:                          # the shadow side, facing down, over a surface
        bl = bounce * np.clip(0.3 + n[..., 1], 0, 1) * (key < 0.15 * light.key_int)
        bounced = (bl > 0.02) & m
        bl = np.where(bounced, bl, 0.0)
    indirect = (light.ambient + sky + bl) * (1 - occ)
    level = indirect + key * (1 - 0.5 * occ)
    if light.rim:
        d, inten, power = light.rim
        level = level + rim_term(n, d, inten, power)
    level = level / light.top
    pts, pvar = 0.0, None
    points = li.extra.get("points") or []
    if points:
        pts, pvar = point_terms(points, n, li.height, m.shape)
        pvar = np.where(m & (pts * light.top > key), pvar, "")
    level = np.clip(level + pts + li.emission, 0, 1)
    return np.where(m, level, 0.0), {"key": key, "sky": sky, "lam": lam, "n": n, "lit": lit,
                                     "bounced": bounced, "point_var": pvar}


def _smooth(level, groups, mode, region):
    out = level.copy()
    if mode == "raw":
        return out
    if mode == "region" and region is not None and (region > 0).any():
        keys = groups * (int(region.max()) + 1) + region
        sel = (groups > 0) & (region > 0)
        k = keys[sel]
        u, inv = np.unique(k, return_inverse=True)
        mean = np.bincount(inv, level[sel]) / np.bincount(inv)
        out[sel] = mean[inv]
        rest = (groups > 0) & ~sel
        if rest.any():
            out[rest] = _box(level, groups)[rest]
        return out
    return _box(level, groups)


def _box(level, groups):
    """3x3 mean of the level over pixels of the same group (layer + ramp)."""
    H, W = level.shape
    acc = np.zeros((H, W))
    cnt = np.zeros((H, W))
    pl = np.pad(level, 1)
    pg = np.pad(groups, 1)
    for dy in range(3):
        for dx in range(3):
            same = pg[dy:dy + H, dx:dx + W] == groups
            acc += np.where(same, pl[dy:dy + H, dx:dx + W], 0)
            cnt += same
    return np.where(groups > 0, acc / np.maximum(cnt, 1), 0)


def quantise(level, groups, group_ramp, mats, light):
    """Step index per pixel from the level, with each ramp's thresholds."""
    steps = np.zeros(level.shape, np.int32)
    for g, (ramp, n) in group_ramp.items():
        sel = groups == g
        mt = mats.get(ramp, Material())
        e = mt.edges
        lo = 0
        if e is None:
            a = light.ambient / light.top
            if mt.contact and n >= 4:
                e = default_edges(n - 1, a)     # the darkest step is kept for contact
                lo = 1
            else:
                e = default_edges(n, a)
        steps[sel] = np.clip(np.searchsorted(np.asarray(e), level[sel]) + lo, 0, n - 1)
    return steps


def clean(steps, groups, max_iter=8, protect=None):
    """The terminator pass: a pixel whose step has no 4-neighbour with the same step (a lone pixel
    on a band edge) or that is a 1-px sliver between two equal neighbours takes the neighbours'
    step; only neighbours of the same group (layer + ramp) count. Repeats until stable."""
    H, W = steps.shape
    s = steps.copy()
    inside = groups > 0
    for _ in range(max_iter):
        ps = np.pad(s, 1, constant_values=-1)
        pg = np.pad(groups, 1, constant_values=0)
        nbs, same_g = [], []
        for dy, dx in ((0, 1), (1, 0), (1, 2), (2, 1)):
            nbs.append(ps[dy:dy + H, dx:dx + W])
            same_g.append(pg[dy:dy + H, dx:dx + W] == groups)
        nbs = np.stack(nbs)                       # up, left, right, down
        same_g = np.stack(same_g)
        valid = same_g & inside
        eq = (nbs == s) & valid
        lone = inside & ~eq.any(0) & valid.any(0)
        up, left, right, down = nbs
        vu, vl, vr, vd = valid
        sliver_v = vu & vd & (up == down) & (up != s)
        sliver_h = vl & vr & (left == right) & (left != s)
        sliver = inside & (sliver_v | sliver_h) & ~lone
        fix = lone | sliver
        if protect is not None:
            fix &= ~protect
        if not fix.any():
            break
        new = s.copy()
        for y, x in zip(*np.nonzero(fix)):
            if sliver[y, x] and not lone[y, x]:
                new[y, x] = up[y, x] if sliver_v[y, x] else left[y, x]
                continue
            vals = [int(nbs[k, y, x]) for k in range(4) if valid[k, y, x]]
            u, c = np.unique(vals, return_counts=True)
            best = u[c == c.max()]
            new[y, x] = int(best[np.argmin(np.abs(best - s[y, x]))])
        s = new
    return s


def toothed(steps, groups, seed=0, every=4):
    """The sparse toothed terminator (shading/toothed-terminator-sparse), on request only: along
    each boundary where a step meets the step below it, every ~`every` pixels one lit pixel
    bites into the dark side as a 2-px tooth."""
    rng = np.random.default_rng(seed)
    H, W = steps.shape
    s = steps.copy()
    count = 0
    for y in range(H - 1):
        for x in range(W):
            g = groups[y, x]
            if g == 0 or groups[y + 1, x] != g:
                continue
            if s[y + 1, x] == s[y, x] - 1 and y + 2 < H and groups[y + 2, x] == g and s[y + 2, x] == s[y + 1, x]:
                count += 1
                if count % every == 0 and rng.random() < 0.8:
                    s[y + 1, x] = s[y, x]
                    if x + 1 < W and groups[y + 1, x + 1] == g and s[y + 1, x + 1] == s[y, x] - 1:
                        s[y + 1, x + 1] = s[y, x]
    return s


def specular(li, light, n, lit, groups, steps, group_ramp, mats):
    """Highlight pixels under the gloss budget: per connected group, the top `budget` pixels of a
    Blinn-Phong lobe take the highlight step; budget grows with gloss (size and count)."""
    from .morph import label
    g = li.gloss
    if not (g > 0).any():
        return steps
    s = steps.copy()
    power = 4 + 60 * np.clip(g, 0, 1)
    half = unit(light.key_dir + np.array([0, 0, 1.0]))
    sp = np.where(lit > 0, np.maximum(0, n @ half) ** power * g, 0)
    for gid, (ramp, nsteps) in group_ramp.items():
        sel = (groups == gid) & (g > 0)
        if not sel.any():
            continue
        lab, k = label(sel, 4)
        hstep = mats.get(ramp, Material()).highlight
        hstep = nsteps - 1 if hstep is None else hstep
        for i in range(1, k + 1):
            part = lab == i
            area = part.sum()
            gm = float(g[part].mean())
            budget = int(max(2, round(gm * np.sqrt(area) * 0.6)))
            vals = sp[part]
            if vals.max() < 0.3:
                continue
            order = np.argsort(-vals)[:budget]
            ys, xs = np.nonzero(part)
            pick = np.zeros(part.shape, bool)
            pick[ys[order], xs[order]] = True
            pick &= sp >= 0.3
            lab2, k2 = label(pick, 4)
            if k2 > 1:                                  # one highlight cluster per part
                sizes = np.bincount(lab2.reshape(-1))[1:]
                pick = lab2 == (1 + int(sizes.argmax()))
            if pick.sum() >= 2:
                s[pick] = hstep
    return s


def resolve(inputs, light, roles, mats, shape, scene=None):
    """Role buffers for the lit layers of one frame. inputs: [LitInput]; scene: per-layer dicts
    from scene_pass (shadow, contact, occlusion, bounce source, reserve)."""
    out = {}
    scene = scene or {}
    reserve = bool(scene.get("_reserve"))
    for li in inputs:
        m = li.material > 0
        buf = np.zeros(shape, np.int32)
        if not m.any():
            out[li.name] = buf
            continue
        sc = scene.get(li.name, {})
        sh = sc.get("shadow")
        lv, t = levels(li, light, mats, roles, sh, sc.get("occlusion"), sc.get("bounce_src"))
        # groups: one per ramp present in the layer
        groups = np.zeros(shape, np.int32)
        group_ramp = {}
        bases = {}
        for rid in np.unique(li.material[m]):
            b = base_ramp(roles, rid)
            if b is None:
                raise ValueError(f"lit layer {li.name!r}: role {roles.names[rid]!r} is not in a ramp")
            bases.setdefault(b, []).append(rid)
        for gi, (b, rids) in enumerate(sorted(bases.items()), start=1):
            groups[np.isin(li.material, rids)] = gi
            group_ramp[gi] = (b, len(roles.ramps[b]))
        lv = _smooth(lv, groups, li.shading, li.region)
        steps = quantise(lv, groups, group_ramp, mats, light)
        keyshare = t["key"] / max(light.key_int, 1e-9)
        keylit = (keyshare > 0.15) & m
        contact = sc.get("contact")
        for gi, (b, n) in group_ramp.items():
            sel = groups == gi
            mt = mats.get(b, Material())
            usable = n - (1 if (mt.contact and n >= 4 and mt.edges is None) else 0)
            if reserve and usable >= 4:             # the top step is kept for emitters (only when
                cap = sel & (li.emission < 0.5)     # at least 3 lighting steps remain)
                steps[cap] = np.minimum(steps[cap], n - 2)
            if t["bounced"].any():                  # bounce never lifts above the lit side
                lit_steps = steps[sel & keylit]
                if lit_steps.size:
                    b_sel = sel & t["bounced"]
                    steps[b_sel] = np.minimum(steps[b_sel], int(lit_steps.min()))
            if mt.contact and n >= 4 and mt.edges is None:
                deep = sel & ~keylit & (li.occlusion >= 0.5)      # painted occlusion only
                if contact is not None:
                    deep |= sel & contact
                steps[deep] = 0
        if li.terminator == "toothed":
            steps = toothed(steps, groups, li.seed)
        else:
            steps = clean(steps, groups)
        steps = specular(li, light, t["n"], t["lit"], groups, steps, group_ramp, mats)
        # ramp variant per pixel: lit by the key, shadow side facing the sky, cast shadow, bounce,
        # point light; a variant applies only where the roles define `ramp@variant`
        variant = np.full(shape, "", object)
        if light.key_shift:                         # the key's hue on the lit planes (upper steps)
            top_half = np.zeros(shape, bool)
            for gi, (b, n) in group_ramp.items():
                top_half |= (groups == gi) & (steps >= (n + 1) // 2)
            variant[keylit & top_half] = light.key_shift
        if light.sky_shift:
            variant[~keylit & (t["n"][..., 1] < -0.35) & m] = light.sky_shift
        if light.shadow_shift and sh is not None:
            variant[sh & m] = light.shadow_shift
        if t["bounced"].any() and sc.get("bounce_name") is not None:
            bn = sc["bounce_name"]
            variant[t["bounced"]] = bn[t["bounced"]]
        if t["point_var"] is not None:
            pv = t["point_var"]
            variant[pv != ""] = pv[pv != ""]
        extra = li.extra.get("variant")
        if extra is not None:
            variant[extra != ""] = extra[extra != ""]
        for gi, (b, n) in group_ramp.items():
            sel = groups == gi
            for v in np.unique(variant[sel]):
                ids = np.asarray(ramp_ids(roles, b, v or None))
                w = sel & (variant == v)
                buf[w] = ids[np.clip(steps[w], 0, len(ids) - 1)]
        if len(np.unique(buf[m])) > 1 and len(np.unique(variant[m])) > 1:   # variant edges
            hl = steps == np.max(steps) if (li.gloss > 0).any() else None
            buf = np.where(m, clean(buf, groups, protect=hl), 0).astype(np.int32)
        out[li.name] = buf
        if li.name in scene:
            scene[li.name]["normal"] = np.where(m[..., None], t["n"], 0.0)
    return out


def normal_map(normals, alpha=None, convention="gl"):
    """Encode normals (x right, y down, z out) as a tangent-space normal map, RGBA uint8.
    convention "gl" (OpenGL, green = up; what Godot and Unity state for materials) or "dx"
    (DirectX, green = down)."""
    if convention not in ("gl", "dx"):
        raise ValueError("convention must be gl or dx")
    n = unit(normals)
    g = -n[..., 1] if convention == "gl" else n[..., 1]
    rgb = np.stack([n[..., 0], g, n[..., 2]], -1) * 0.5 + 0.5
    out = np.zeros(normals.shape[:2] + (4,), np.uint8)
    out[..., :3] = np.round(np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    out[..., 3] = 255 if alpha is None else np.where(alpha, 255, 0)
    return out


# ---------------------------------------------------------------- the scene pass
def cast_shadow(heights, mask, direction, steps=False):
    """March from each pixel of `mask` toward the light over a height field (native pixels): a
    pixel is in shadow when some pixel on the way stands higher than the ray. Vectorised; the
    same result as the per-pixel loop of pixelart/light.py. With steps=True also returns the
    march distance of the first blocker (0 = lit): small distances are contact."""
    h, w = heights.shape
    result = np.zeros((h, w), bool)
    first = np.zeros((h, w), np.int32)
    lx, ly, lz = unit(direction)
    planar = max(abs(lx), abs(ly))
    if planar < 1e-8:
        return (result, first) if steps else result
    sx, sy, sz = lx / planar, ly / planar, lz / planar
    ys, xs = np.nonzero(mask)
    base = heights[ys, xs]
    alive = np.ones(len(ys), bool)
    hit = np.zeros(len(ys), bool)
    at = np.zeros(len(ys), np.int32)
    for step in range(1, max(w, h) * 2 + 1):
        xx = np.floor(xs + sx * step + .5).astype(int)
        yy = np.floor(ys + sy * step + .5).astype(int)
        alive &= (xx >= 0) & (xx < w) & (yy >= 0) & (yy < h)
        live = alive & ~hit
        if not live.any():
            break
        i = np.nonzero(live)[0]
        blk = mask[yy[i], xx[i]] & (heights[yy[i], xx[i]] > base[i] + sz * step + .05)
        hit[i[blk]] = True
        at[i[blk]] = step
    result[ys, xs] = hit
    first[ys, xs] = at
    return (result, first) if steps else result


_DIRS8 = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def occlusion(heights, mask, radius=4):
    """Cheap horizon occlusion on the native grid: in 8 directions, the steepest rise of the
    height within `radius` pixels; the mean over directions of that rise (as 1 - cos of its
    angle). Zero on open flat ground; high in crevices, at rock feet and under overhangs."""
    H, W = heights.shape
    occ = np.zeros((H, W))
    ph = np.pad(heights, radius, mode="edge")
    pm = np.pad(mask, radius)
    for dx, dy in _DIRS8:
        best = np.zeros((H, W))
        for r in range(1, radius + 1):
            ox, oy = dx * r, dy * r
            nb = ph[radius + oy:radius + oy + H, radius + ox:radius + ox + W]
            nm = pm[radius + oy:radius + oy + H, radius + ox:radius + ox + W]
            slope = np.where(nm, (nb - heights) / (r * np.hypot(dx, dy)), 0)
            best = np.maximum(best, slope)
        occ += 1 - 1 / np.sqrt(1 + best * best)
    return np.where(mask, occ / len(_DIRS8), 0.0)


def scene_pass(inputs, light, roles, shape, bounce_reach=6, contact_px=2):
    """Stack the lit layers by z into one height and owner buffer, then derive per layer: cast
    shadow (and contact), horizon occlusion and the bounce source below each pixel."""
    order = sorted(inputs, key=lambda l: l.z)
    Hc = np.zeros(shape)
    own = np.full(shape, -1, np.int32)
    for i, li in enumerate(order):
        m = li.material > 0
        Hc = np.where(m, (Hc if li.extra.get("stack", True) else 0.0) + li.height, Hc)
        own[m] = i
    anyl = own >= 0
    out = {"_height": Hc, "_owner": own}
    if light.shadows:
        sh, first = cast_shadow(Hc, anyl, light.key_dir, steps=True)
    else:
        sh, first = np.zeros(shape, bool), np.zeros(shape, np.int32)
    occ = np.clip(occlusion(Hc, anyl) * light.occlusion, 0, 0.35) if light.occlusion else None
    # bounce: the first pixel of another lit layer below (screen +y) within reach
    src = np.full(shape, -1, np.int32)
    dist = np.zeros(shape, np.int32)
    if light.bounce:
        for r in range(bounce_reach, 0, -1):
            below = np.full(shape, -1, np.int32)
            below[:-r] = own[r:]
            hit = anyl & (below >= 0) & (below != own)
            src[hit] = below[hit]
            dist[hit] = r
    canon = {}
    for i, li in enumerate(order):
        m = own == i
        ramp = None
        mm = li.material > 0
        if mm.any():
            vals, cnt = np.unique(li.material[mm], return_counts=True)
            ramp = base_ramp(roles, vals[cnt.argmax()])
        canon[i] = ramp
    for i, li in enumerate(order):
        m = own == i
        d = {"shadow": sh & m, "contact": sh & m & (first <= contact_px),
             "occlusion": None if occ is None else np.where(m, occ, 0.0)}
        if light.bounce:
            b = m & (src >= 0) & (src != i)
            amt = np.where(b, light.bounce * (1 - (dist - 1) / bounce_reach), 0.0)
            names = np.full(shape, "", object)
            for j in np.unique(src[b]):
                if canon.get(int(j)):
                    names[b & (src == j)] = canon[int(j)]
            d["bounce_src"] = amt
            d["bounce_name"] = names
        out[li.name] = d
    out["_reserve"] = any(getattr(p, "reserve", True) for p in light.points)
    return out


def render(inputs, light, roles, mats, shape, piece=None, frame=0, native=None):
    """Resolve one frame's lit layers (Piece.native calls this): the scene pass across layers,
    then each layer's levels, steps and ramps."""
    for li in inputs:
        li.extra["points"] = light.points
    sc = scene_pass(inputs, light, roles, shape)
    if piece is not None:
        piece.lit_scene = getattr(piece, "lit_scene", None) or {}
        piece.lit_scene[frame] = sc
    return resolve(inputs, light, roles, mats, shape, sc)
