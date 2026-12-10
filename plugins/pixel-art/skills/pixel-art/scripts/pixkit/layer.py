"""Layers of colour roles and the piece that composes them.

    piece = Piece(64, 64, roles, frames=1, name="lamp")
    bg = piece.layer("sky", z=0, method="procedural")
    bg.buf[:32] = roles.id("sky.2")
    fig = piece.layer("figure", z=5, method="reference-trace", scale=8, tags={"figure"}, mandatory=True)
    piece.override(10, 12, "skin.3")          # explicit per-pixel fix, applied last
    piece.export("out/")

A lit layer (lit=True) stores material (L.buf: any role of the material's ramp) and per-pixel
channels (height, normal, emission, gloss, occlusion, region); the piece's one `light` turns them
into ramp steps on the native grid (pixkit/lighting.py). A lit piece without `piece.light` raises.

A layer with scale k > 1 is drawn at k times the target and reduced by the raster core together
with the other layers of its `group` (weighted dominant vote). Layer buffers are full-canvas.
"""
import numpy as np
from . import raster
from .morph import edge, dilate, N4, shift

CHANNELS = {"height": (np.float64, ()), "normal": (np.float64, (3,)), "emission": (np.float64, ()),
            "gloss": (np.float64, ()), "occlusion": (np.float64, ()), "region": (np.int32, ())}


class Layer:
    def __init__(self, piece, name, z=0, method="index-buffer", source=None, scale=1, tags=(),
                 priority=1.0, mandatory=False, min_cov=0.2, group="hires", animated=False,
                 outline=None, symmetric=False, lit=False, shading="smooth", terminator="clean", seed=0):
        self.piece, self.name, self.z, self.method, self.source = piece, name, z, method, source
        self.scale, self.tags, self.priority = scale, set(tags), priority
        self.mandatory, self.min_cov, self.group, self.symmetric = mandatory, min_cov, group, symmetric
        self.outline = outline          # None | dict(mode="inner"|"outer", role=name|None (selout))
        shape = (piece.H * scale, piece.W * scale)
        self.buf = [np.zeros(shape, np.int32) for _ in range(piece.frames)] if animated else np.zeros(shape, np.int32)
        self.lit, self.shading, self.terminator, self.seed = lit, shading, terminator, seed
        self.stack = True               # lit: its height sits on what is under it (scene pass)
        if shading not in ("smooth", "region", "raw"):
            raise ValueError(f"shading must be smooth, region or raw, not {shading!r}")
        if terminator not in ("clean", "toothed"):
            raise ValueError(f"terminator must be clean or toothed, not {terminator!r}")
        self.channels = {}
        if lit:
            for ch, (dt, extra) in CHANNELS.items():
                mk = lambda: np.zeros(shape + extra, dt)
                self.channels[ch] = [mk() for _ in range(piece.frames)] if animated else mk()

    @property
    def animated(self):
        return isinstance(self.buf, list)

    def frame(self, i=0):
        return self.buf[i] if self.animated else self.buf

    def animate(self):
        """Turn a static layer into per-frame copies (to edit frames separately)."""
        if not self.animated:
            self.buf = [self.buf.copy() for _ in range(self.piece.frames)]
            for ch, a in self.channels.items():
                self.channels[ch] = [a.copy() for _ in range(self.piece.frames)]
        return self

    # ---- lit channels (lit=True) ----
    def ch(self, name, frame=0):
        """A lit channel of one frame: height, normal, emission, gloss, occlusion, region."""
        if not self.lit:
            raise ValueError(f"layer {self.name!r} is not lit (piece.layer(..., lit=True))")
        a = self.channels[name]
        return a[frame] if isinstance(a, list) else a

    height = property(lambda self: self.ch("height"))
    normal = property(lambda self: self.ch("normal"))
    emission = property(lambda self: self.ch("emission"))
    gloss = property(lambda self: self.ch("gloss"))
    occlusion = property(lambda self: self.ch("occlusion"))
    region = property(lambda self: self.ch("region"))

    def fill_lit(self, mask, material, height=None, normal=None, emission=None, gloss=None,
                 occlusion=None, region=None, frame=None):
        """Set material (a ramp name or any of its roles) inside `mask`, and any channel given
        (a scalar, a full-size array, or for normal an (x, y, z) vector)."""
        if not self.lit:
            raise ValueError(f"layer {self.name!r} is not lit")
        roles = self.piece.roles
        rid = roles.ramps[material][0] if material in roles.ramps else self.r(material)
        mask = np.asarray(mask, bool)
        for i in self._frames(frame):
            self.frame(i)[mask] = rid
            for name, val in (("height", height), ("normal", normal), ("emission", emission),
                              ("gloss", gloss), ("occlusion", occlusion), ("region", region)):
                if val is None:
                    continue
                c = self.ch(name, i)
                v = np.asarray(val)
                if name == "normal" and v.shape == (3,):
                    c[mask] = v / max(np.linalg.norm(v), 1e-12)
                else:
                    c[mask] = v[mask] if v.shape[:2] == mask.shape else v
        return self

    def set_channels(self, ch, frame=None):
        """Load a dict from sdf Result.to_channels (material, height, normal) into this layer."""
        for i in self._frames(frame):
            m = ch["material"] > 0
            self.frame(i)[m] = ch["material"][m]
            for name in ("height", "normal"):
                if name in ch:
                    self.ch(name, i)[m] = ch[name][m]
        return self

    def r(self, name):
        return self.piece.roles.id(name)

    def stroke(self, polyline, brush, role, mode="paint", over=None, frame=None, content=None):
        """Paint one brush stroke (pixkit/brush.py) in this layer's resolution. role: a name, an
        id, or a list of names (a ramp for the `line` tip, picked by pressure); over: role
        name(s) the stroke may touch; content: a mask for mode="lock" (a clip mask) instead of
        the layer's own pixels. Returns the mask of changed pixels (last frame)."""
        from .brush import stroke
        val = [self.r(n) for n in role] if isinstance(role, (list, tuple)) else (0 if role in (0, None) else self.r(role))
        ov = None if over is None else [self.r(n) for n in (over if isinstance(over, (list, tuple)) else [over])]
        mode = "over" if ov is not None and mode == "paint" else mode
        done = None
        for i in self._frames(frame):
            done = stroke(self.frame(i), polyline, brush, val, mode=mode, over=ov, content=content)
        return done

    def fill(self, mask, role, frame=None):
        rid = self.r(role)
        for i in self._frames(frame):
            self.frame(i)[mask] = rid

    def paste(self, arr, x, y, frame=None, transparent=0):
        """Paste a small role array with its top-left at (x, y) in this layer's resolution."""
        arr = np.asarray(arr)
        h, w = arr.shape
        for i in self._frames(frame):
            b = self.frame(i)
            H, W = b.shape
            x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
            if x0 >= x1 or y0 >= y1:
                continue
            sub = arr[y0 - y:y1 - y, x0 - x:x1 - x]
            region = b[y0:y1, x0:x1]
            region[sub != transparent] = sub[sub != transparent]

    def _frames(self, frame):
        if frame is None:
            return range(self.piece.frames) if self.animated else [0]
        return [frame]


class Piece:
    def __init__(self, W, H, roles, frames=1, name="piece", durations=None, background=None, kind=None):
        self.W, self.H, self.roles, self.frames, self.name = W, H, roles, frames, name
        self.kind = kind                       # scene | sprite | tile (detectors use it)
        self.near_ok = []                      # [["#hex", "#hex"], ...] near-duplicate colours kept on purpose
        self.durations = durations or [100] * frames
        self.background = background          # role name painted under everything at export, or None
        self.layers = []
        self.overrides = []                    # (x, y, role id, frame or None)
        self.offsets = {}                      # raster group -> fixed offset (animation)
        self.light = None                      # lighting.Light: required once a layer is lit
        self.materials = {}                    # ramp name -> lighting.Material options
        self.lit_channels = None               # per frame {lit layer: native channels} after native()
        self._native = None

    def layer(self, name, **kw):
        if any(l.name == name for l in self.layers):
            raise ValueError(f"layer exists: {name}")
        L = Layer(self, name, **kw)
        self.layers.append(L)
        self._native = None
        return L

    def get(self, name):
        return next(l for l in self.layers if l.name == name)

    def material(self, ramp, **opts):
        """Options for a lit material (lighting.Material): half_lambert, edges, highlight, contact."""
        from .lighting import Material
        if ramp not in self.roles.ramps:
            raise KeyError(f"unknown ramp {ramp!r}")
        self.materials[ramp] = Material(**opts)
        return self.materials[ramp]

    def _canon(self):
        """Role id -> the first id of its base ramp (the material a lit layer votes with)."""
        from .lighting import base_ramp
        t = np.arange(len(self.roles.names), dtype=np.int32)
        for rid in range(1, len(self.roles.names)):
            b = base_ramp(self.roles, rid)
            if b is not None:
                t[rid] = self.roles.ramps[b][0]
        return t

    def override(self, x, y, role, frame=None):
        rid = 0 if role in (0, None, ".") else self.roles.id(role)
        self.overrides.append((int(x), int(y), rid, frame))

    # ---- native buffers ----
    def native(self, search=True):
        """Per-frame list of {layer name: native buffer}, raster groups reduced, lit layers
        resolved by the piece's light on the native grid, outlines applied."""
        lit = [L for L in self.layers if L.lit]
        if lit and self.light is None:
            raise ValueError(f"lit layers {[L.name for L in lit]} need piece.light = lighting.Light(...); "
                             "one light per piece is what makes the elements agree")
        canon = self._canon() if lit else None
        out = [dict() for _ in range(self.frames)]
        chans = [dict() for _ in range(self.frames)]
        groups = {}
        for L in self.layers:
            if L.scale == 1:
                for f in range(self.frames):
                    out[f][L.name] = L.frame(f).copy()
                    if L.lit:
                        chans[f][L.name] = {c: L.ch(c, f).copy() for c in L.channels}
            else:
                groups.setdefault((L.group, L.scale), []).append(L)
        for (g, k), Ls in groups.items():
            Ls = sorted(Ls, key=lambda l: l.z)
            kw = dict(priority=[l.priority for l in Ls], mandatory=[l.mandatory for l in Ls],
                      min_cov=[l.min_cov for l in Ls])
            sym = any(l.symmetric for l in Ls)
            prev = None
            off = self.offsets.get(g)
            for f in range(self.frames):
                hires = [canon[l.frame(f)] if l.lit else l.frame(f) for l in Ls]
                if off is None and search:
                    bufs, own, info = raster.search(hires, k, self.W, self.H, symmetric=sym, **kw)
                    off = tuple(info["offset"])
                    self.offsets[g] = off
                else:
                    bufs, own, info = raster.reduce(hires, k, self.W, self.H, offset=off or (0, 0),
                                                    prev=prev, **kw)
                comp = np.zeros((self.H, self.W), np.int32)
                for b in bufs:
                    comp[b > 0] = b[b > 0]
                prev = comp if self.frames > 1 else None
                for l, b, h in zip(Ls, bufs, hires):
                    out[f][l.name] = b
                    if l.lit:
                        o = off or (0, 0)
                        chans[f][l.name] = {c: raster.reduce_channel(l.ch(c, f), h, b, k, self.W, self.H, o,
                                                                     "mode" if c == "region" else "mean")
                                            for c in l.channels}
        if lit:
            self._light_frames(out, chans)
        for f in range(self.frames):
            for L in self.layers:
                if L.outline:
                    out[f][L.name] = self._outline(out[f][L.name], L.outline)
        self._native = out
        return out

    def _light_frames(self, out, chans):
        from . import lighting
        self.lit_channels = chans
        for f in range(self.frames):
            inputs = []
            for L in self.layers:
                if not L.lit:
                    continue
                c = chans[f][L.name]
                inputs.append(lighting.LitInput(L.name, L.z, out[f][L.name], c["height"], c["normal"],
                                                c["emission"], c["gloss"], c["occlusion"], c["region"],
                                                L.shading, L.terminator, L.seed, {"stack": L.stack}))
            res = lighting.render(inputs, self.light, self.roles, self.materials, (self.H, self.W), self, f, out[f])
            for name, b in res.items():
                out[f][name] = b

    def _outline(self, b, spec):
        m = b > 0
        mode, role = spec.get("mode", "inner"), spec.get("role")
        b = b.copy()
        if mode == "inner":
            e = edge(m, 4)
            if spec.get("only_against_empty", True):
                # only the ring that touches outside the layer
                e = m & dilate(~m, 1, 4)
            if role:
                b[e] = self.roles.id(role)
            else:
                for y, x in zip(*np.nonzero(e)):
                    b[y, x] = self.roles.step(int(b[y, x]), -spec.get("steps", 1))
        else:
            ring = dilate(m, 1, 4) & ~m
            if role:
                b[ring] = self.roles.id(role)
            else:
                for y, x in zip(*np.nonzero(ring)):
                    vals = [b[y + dy, x + dx] for dy, dx in N4
                            if 0 <= y + dy < b.shape[0] and 0 <= x + dx < b.shape[1] and b[y + dy, x + dx] > 0]
                    b[y, x] = self.roles.step(int(vals[0]), -spec.get("steps", 2))
        return b

    def compose(self, frame=0, native=None):
        """Composed role buffer and owner map (index into self.layers sorted by z, -1 = none)."""
        native = native or self._native or self.native()
        order = sorted(range(len(self.layers)), key=lambda i: self.layers[i].z)
        comp = np.zeros((self.H, self.W), np.int32)
        owner = np.full((self.H, self.W), -1, np.int32)
        if self.background:
            comp[:] = self.roles.id(self.background)
        for i in order:
            b = native[frame][self.layers[i].name]
            comp[b > 0] = b[b > 0]
            owner[b > 0] = i
        for x, y, rid, f in self.overrides:
            if f is None or f == frame:
                if 0 <= x < self.W and 0 <= y < self.H:
                    comp[y, x] = rid
                    owner[y, x] = len(self.layers) if rid else -1   # len(layers) = override layer
        return comp, owner

    def apply_patches(self, folder="patches", search=True, log=print):
        """Apply the hand patches in `folder` (patch.py dump/apply format) as overrides, in name
        order; a patch whose region changed since it was made is reported stale and skipped."""
        from .patch import apply_to_piece
        self.native(search=search)
        return apply_to_piece(self, folder, log)

    def export(self, outdir, zoom=4, search=True, maps=False, convention="gl"):
        """maps=True also writes <name>_n.png (tangent-space normal map at 1x, OpenGL convention
        by default, convention="dx" flips green) and <name>_e.png (emission) if any is set."""
        from .export import export_piece
        self.native(search=search)
        return export_piece(self, outdir, zoom, maps=maps, convention=convention)

    def maps(self, frame=0, convention="gl"):
        """(normal map RGBA, emission (H, W) float) of one frame: lit layers give the normals the
        light used; unlit pixels face the viewer."""
        from .lighting import normal_map
        native = self._native or self.native()
        n = np.zeros((self.H, self.W, 3))
        n[..., 2] = 1
        em = np.zeros((self.H, self.W))
        scene = (getattr(self, "lit_scene", None) or {}).get(frame, {})
        chans = (self.lit_channels or [{}] * self.frames)[frame] if self.lit_channels else {}
        for L in sorted(self.layers, key=lambda l: l.z):
            b = native[frame][L.name]
            m = b > 0
            if L.lit and L.name in scene and "normal" in scene[L.name]:
                n[m] = scene[L.name]["normal"][m]
                em[m] = chans[L.name]["emission"][m] if L.name in chans else 0
            else:
                n[m] = (0, 0, 1)
                em[m] = 0
        comp, _ = self.compose(frame, native)
        return normal_map(n, comp > 0, convention), em
