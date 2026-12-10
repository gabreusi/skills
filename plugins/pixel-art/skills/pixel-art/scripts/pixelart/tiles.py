"""Autotile terrain sets (ENV-03, ALG-13) rendered with the scene light (LIT-01).

tiles:
  scheme: blob47 | corner16      # blob47: 8-neighbour masks with diagonal pruning; corner16: 4 vertex terrains
  material: grass                # material of the terrain top (ramp dark -> light)
  edge_material: grass_edge      # optional: material for the bevel band
  edge_width: 2                  # bevel band in px (1..4)
  height: 3.0                    # bevel height in px (drives the lit/shadow lip)
  texture: {seed: 1, density: 0.12, amplitude: 1.0}   # periodic bumps; same in every tile
  variants: 2                    # extra full-interior tiles; only the interior texture changes
  columns: 8
  demo: {size: [12, 8], seed: 3, fill: 0.55}          # demo map built from the atlas

Each tile is rendered inside its 3x3 neighbourhood and cropped, so neighbouring tiles agree
pixel for pixel with a single global render. `check_seams` proves that from the atlas PNG (VAL-11).
"""
import json

import numpy as np

from .errors import SpecError
from . import dither, light as lightmod, outline as outlinemod, render as rendermod, spec as specmod

N, NE, E, SE, S, SW, W, NW = 1, 2, 4, 8, 16, 32, 64, 128
OFFS = {N: (0, -1), NE: (1, -1), E: (1, 0), SE: (1, 1), S: (0, 1), SW: (-1, 1), W: (-1, 0), NW: (-1, -1)}


def prune(mask):
    """ALG-13: a diagonal only counts when both adjacent cardinals are present."""
    for diag, (a, b) in ((NE, (N, E)), (SE, (S, E)), (SW, (S, W)), (NW, (N, W))):
        if not (mask & a and mask & b):
            mask &= ~diag
    return mask


def blob_masks():
    return sorted({prune(m) for m in range(256)})


def corner_masks():
    return list(range(16))  # bits: NW=1, NE=2, SE=4, SW=8 (vertex terrains)


def check(s):
    t = s["tiles"]
    specmod.keys(t, {"scheme", "material", "edge_material", "edge_width", "height", "texture", "variants",
                     "columns", "demo", "notes"}, "tiles")
    if t.get("scheme") not in ("blob47", "corner16"):
        raise SpecError("tiles.scheme must be blob47 or corner16")
    for k in ("material", "edge_material"):
        if k in t and t[k] not in s["materials"]:
            raise SpecError(f"tiles.{k}: unknown material {t[k]!r}")
    if "material" not in t:
        raise SpecError("tiles.material is required")
    t.setdefault("edge_width", 2)
    specmod.integer(t["edge_width"], "tiles.edge_width", 1, 4)
    t.setdefault("height", 3.)
    specmod.number(t["height"], "tiles.height", 0, 16)
    t.setdefault("texture", {})
    specmod.keys(t["texture"], {"seed", "density", "amplitude"}, "tiles.texture")
    t["texture"] = {"seed": 1, "density": .1, "amplitude": 1., **t["texture"]}
    t.setdefault("variants", 0)
    specmod.integer(t["variants"], "tiles.variants", 0, 8)
    t.setdefault("columns", 8)
    t.setdefault("demo", {})
    specmod.keys(t["demo"], {"size", "seed", "fill"}, "tiles.demo")
    t["demo"] = {"size": [12, 8], "seed": 3, "fill": .55, **t["demo"]}
    w, h = s["canvas"]
    if w != h or w < 8 or w % 4:
        raise SpecError("tileset canvas is the tile size: square, multiple of 4, >= 8 (Bayer period)")


def texture(size, cfg, variant=0, margin=0):
    """Periodic bump heightmap of one tile. Variants only alter pixels >= margin from the border."""
    rng = np.random.default_rng([cfg["seed"], 0])
    hm = np.zeros((size, size))
    count = int(cfg["density"] * size * size)
    for x, y in rng.integers(0, size, size=(count, 2)):
        hm[y, x] += cfg["amplitude"]
        hm[(y + 1) % size, x] += cfg["amplitude"] * .5
    if variant:
        vr = np.random.default_rng([cfg["seed"], variant])
        inner = np.zeros_like(hm)
        for x, y in vr.integers(margin, size - margin, size=(max(1, count // 2), 2)):
            inner[y, x] += cfg["amplitude"]
        keep = np.zeros_like(hm, bool)
        keep[margin:size - margin, margin:size - margin] = True
        hm = np.where(keep, hm * .3 + inner, hm)
    return hm


def pixel_terrain(cells, size):
    """cells: 2D bool grid of terrain cells -> pixel mask."""
    return np.kron(cells.astype(int), np.ones((size, size), int)).astype(bool)


def corner_terrain(vertices, size):
    """vertices: (ny+1, nx+1) bool -> pixel mask, each pixel takes its nearest vertex."""
    ny, nx = vertices.shape[0] - 1, vertices.shape[1] - 1
    yy, xx = np.indices((ny * size, nx * size))
    vy = np.clip((yy + size // 2) // size, 0, ny)
    vx = np.clip((xx + size // 2) // size, 0, nx)
    return vertices[vy, vx]


def shade_field(s, terr, tex_full, region_mat_edge=True):
    """Global render of a terrain pixel mask (any size). Returns (indices, mask)."""
    t = s["tiles"]
    ew = t["edge_width"]
    dist = np.zeros(terr.shape, int)
    cur = terr.copy()
    k = 0
    while cur.any() and k < ew + 1:  # Chebyshev erosion
        k += 1
        dist[cur] = k
        p = np.pad(cur, 1)
        nb = np.ones_like(cur)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nb &= p[1 + dy:1 + dy + cur.shape[0], 1 + dx:1 + dx + cur.shape[1]]
        cur = cur & nb
    bevel = np.where(terr, np.minimum(dist, ew) / ew, 0) * t["height"]
    interior = terr & (dist > ew)
    hm = bevel + np.where(interior, tex_full, 0)
    dy_, dx_ = np.gradient(hm)
    normals = lightmod.normalize(np.stack([-dx_, -dy_, np.ones_like(hm)], -1))
    cfg = s["_light"]
    out = np.zeros(terr.shape, int)
    steps = np.zeros(terr.shape, int)
    regions = np.full(terr.shape, ".")
    band = terr & ~interior
    for name, sel in ((t["material"], interior if "edge_material" in t else terr),
                      (t.get("edge_material"), band if "edge_material" in t else None)):
        if name is None or sel is None:
            continue
        mat = s["materials"][name]
        level = lightmod.shade(normals, cfg, mat)
        st = dither.steps(level, len(mat["ramp"]), s["dither"])
        out[sel] = np.asarray(mat["ramp"])[st[sel]]
        steps[sel] = st[sel]
        regions[sel] = "T" if name == t["material"] else "E"
    legend = {"T": t["material"]}
    if "edge_material" in t:
        legend["E"] = t["edge_material"]
    out = outlinemod.apply(out, steps, terr, regions, s["materials"], legend, s["outline"])
    return out, terr


def tile_context(s, scheme, mask, variant=0):
    """Render one tile inside its neighbourhood; return the centre crop."""
    size = s["canvas"][0]
    tex = np.tile(texture(size, s["tiles"]["texture"]), (3, 3))
    if variant:
        tex[size:2 * size, size:2 * size] = texture(size, s["tiles"]["texture"], variant, s["tiles"]["edge_width"] + 2)
    if scheme == "blob47":
        cells = np.zeros((3, 3), bool)
        cells[1, 1] = True
        for bit, (dx, dy) in OFFS.items():
            if mask & bit:
                cells[1 + dy, 1 + dx] = True
        # pruned diagonals may still be terrain in the world; they cannot change the centre
        terr = pixel_terrain(cells, size)
    else:
        v = np.zeros((4, 4), bool)
        corners = {1: (1, 1), 2: (2, 1), 4: (2, 2), 8: (1, 2)}
        for bit, (vx, vy) in corners.items():
            v[vy, vx] = bool(mask & bit)
        for vy in range(4):  # outer vertices copy the nearest centre vertex (outside the crop reach)
            for vx in range(4):
                if (vx, vy) not in corners.values():
                    v[vy, vx] = v[min(max(vy, 1), 2), min(max(vx, 1), 2)]
        terr = corner_terrain(v, size)
    idx, m = shade_field(s, terr, tex)
    return idx[size:2 * size, size:2 * size], m[size:2 * size, size:2 * size]


def render(s):
    check(s)
    t = s["tiles"]
    size = s["canvas"][0]
    scheme = t["scheme"]
    masks = blob_masks() if scheme == "blob47" else corner_masks()
    entries = [(m, 0) for m in masks] + [(masks[-1], v) for v in range(1, t["variants"] + 1)]
    cols = t["columns"]
    rows = -(-len(entries) // cols)
    atlas_i = np.zeros((rows * size, cols * size), int)
    atlas_m = np.zeros((rows * size, cols * size), bool)
    mapping = {}
    for k, (m, var) in enumerate(entries):
        idx, mk = tile_context(s, scheme, m, var)
        x, y = (k % cols) * size, (k // cols) * size
        atlas_i[y:y + size, x:x + size], atlas_m[y:y + size, x:x + size] = idx, mk
        key = str(m) if not var else f"{m}:v{var}"
        mapping[key] = {"x": x, "y": y, "w": size, "h": size}
    frame = rendermod.Frame(atlas_i, atlas_m, s["duration"], (0, 0), None, None, s)
    asset = rendermod.Asset(s, [frame], s["_palette"])
    demo_i, demo_m, world = demo(s, mapping, atlas_i, atlas_m)
    meta = {"scheme": scheme, "tile": [size, size], "bits": ("N=1 NE=2 E=4 SE=8 S=16 SW=32 W=64 NW=128, "
            "diagonals pruned (ALG-13)" if scheme == "blob47" else "vertex terrains NW=1 NE=2 SE=4 SW=8"),
            "tiles": mapping, "light": s["_light_hash"]}
    name = s["name"]
    atlas_png = rendermod.encode(rendermod.to_image(frame, s["_palette"], s["export"]["mode"]))
    demo_png = rendermod.encode(rendermod.to_image(rendermod.Frame(demo_i, demo_m), s["_palette"], s["export"]["mode"]))
    asset.extra.update(expected_size=[cols * size, rows * size], mapping=mapping, world=world,
                       files={f"{name}-atlas.png": atlas_png, f"{name}-atlas.json": (json.dumps(meta, indent=1) + "\n").encode(),
                              f"{name}-demo.png": demo_png},
                       validate=[atlas_png], seam_check=lambda images: check_seams(s, images[0], mapping))
    return asset


def _lookup(scheme, world, x, y):
    if scheme == "blob47":
        m = 0
        for bit, (dx, dy) in OFFS.items():
            yy, xx = y + dy, x + dx
            if 0 <= yy < world.shape[0] and 0 <= xx < world.shape[1] and world[yy, xx]:
                m |= bit
        return str(prune(m))
    v = world  # vertices
    return str(int(v[y, x]) * 1 | int(v[y, x + 1]) * 2 | int(v[y + 1, x + 1]) * 4 | int(v[y + 1, x]) * 8)


def demo(s, mapping, atlas_i, atlas_m):
    """Seeded demo map assembled from atlas tiles (what a game engine would do)."""
    t = s["tiles"]
    size = s["canvas"][0]
    nx, ny = t["demo"]["size"]
    rng = np.random.default_rng(t["demo"]["seed"])
    if t["scheme"] == "blob47":
        world = rng.random((ny, nx)) < t["demo"]["fill"]
        world[0], world[-1], world[:, 0], world[:, -1] = False, False, False, False
    else:
        world = rng.random((ny + 1, nx + 1)) < t["demo"]["fill"]
    out_i = np.zeros((ny * size, nx * size), int)
    out_m = np.zeros((ny * size, nx * size), bool)
    for y in range(ny):
        for x in range(nx):
            if t["scheme"] == "blob47" and not world[y, x]:
                continue
            r = mapping[_lookup(t["scheme"], world, x, y)]
            out_i[y * size:(y + 1) * size, x * size:(x + 1) * size] = atlas_i[r["y"]:r["y"] + size, r["x"]:r["x"] + size]
            out_m[y * size:(y + 1) * size, x * size:(x + 1) * size] = atlas_m[r["y"]:r["y"] + size, r["x"]:r["x"] + size]
    return out_i, out_m, world


def check_seams(s, atlas_png, mapping):
    """VAL-11: every tile read back from the atlas PNG equals a global render of a world
    that contains it, for every neighbourhood. Returns list of (message, x, y)."""
    from .validate import decode
    rgba = decode(atlas_png)[0]
    colors = np.asarray(s["_palette"])
    size = s["canvas"][0]
    t = s["tiles"]
    tex = texture(size, t["texture"])
    problems = []
    if t["scheme"] == "blob47":
        worlds = []
        for m in range(256):
            cells = np.zeros((5, 5), bool)
            cells[2, 2] = True
            for bit, (dx, dy) in OFFS.items():
                if m & bit:
                    cells[2 + dy, 2 + dx] = True
            worlds.append((cells, (2, 2)))
    else:
        worlds = []
        rng = np.random.default_rng(0)
        for m in range(16):
            for _ in range(4):
                v = rng.random((6, 6)) < .5
                v[2, 2], v[2, 3], v[3, 3], v[3, 2] = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
                worlds.append((v, (2, 2)))
    for world, (cx, cy) in worlds:
        if t["scheme"] == "blob47":
            terr = pixel_terrain(world, size)
            ny, nx = world.shape
        else:
            terr = corner_terrain(world, size)
            ny, nx = world.shape[0] - 1, world.shape[1] - 1
        idx, m = shade_field(s, terr, np.tile(tex, (ny, nx)))
        key = _lookup(t["scheme"], world, cx, cy)
        r = mapping[key]
        tile = rgba[r["y"]:r["y"] + size, r["x"]:r["x"] + size]
        want_m = m[cy * size:(cy + 1) * size, cx * size:(cx + 1) * size]
        want_c = colors[idx[cy * size:(cy + 1) * size, cx * size:(cx + 1) * size]]
        got_m = tile[..., 3] > 0
        bad = (got_m != want_m) | (want_m & np.any(tile[..., :3] != want_c, -1))
        if bad.any():
            y, x = np.argwhere(bad)[0]
            problems.append((f"tile {key} differs from the global render of its neighbourhood "
                             f"({int(bad.sum())} px): seam", r["x"] + x, r["y"] + y))
            if len(problems) > 5:
                break
    return problems
