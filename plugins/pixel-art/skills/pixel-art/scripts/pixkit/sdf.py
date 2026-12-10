"""3d-prerender / heightmap-light: a small numpy SDF raymarcher for props, terrain blocks and the
mannequin. Orthographic camera, one key light (+ ambient, optional cast shadows), output per pixel:
material, N.L, depth. Units are target pixels; render at k times for the raster core.

    sc = Scene()
    sc.box((0, 6, 0), (8, 6, 5), "wood", round=1)
    sc.sphere((0, 16, 0), 4, "metal")
    res = sc.render(W=48, H=48, k=8, view="iso", anchor=(24, 34), light=(-1, 1.2, 0.8))
    hires = res.to_roles({"wood": roles.ramps["wood"], "metal": roles.ramps["metal"]})
    layer = piece.layer("crate", scale=8, method="3d-prerender"); layer.buf[:] = hires
    # or lit by the piece's one light (true normals and depth; lighting.py):
    lit = piece.layer("crate", scale=8, lit=True); lit.set_channels(res.to_channels({"wood": "wood"}, roles))

Views: "side" (yaw 0, the model faces +x), "front" (yaw -90), "three-quarter" (yaw -35, pitch 10),
"iso" (yaw 45, pitch 30: 2:1 pixel lines), or view=(yaw, pitch) in degrees.
Light is given in camera space: x right, y up, z toward the viewer ("top-left key" = (-1, 1, 0.7)).
"""
import numpy as np

VIEWS = {"side": (0, 0), "front": (-90, 0), "three-quarter": (-35, 10), "iso": (45, 30),
         "top-down": (0, 70), "back": (90, 0)}


def _rot(yaw, pitch):
    ps, pp = np.radians(yaw), np.radians(pitch)
    Ry = np.array([[np.cos(ps), 0, np.sin(ps)], [0, 1, 0], [-np.sin(ps), 0, np.cos(ps)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(pp), -np.sin(pp)], [0, np.sin(pp), np.cos(pp)]])
    return Rx @ Ry          # world -> camera


class Prim:
    def __init__(self, kind, mat, **p):
        self.kind, self.mat, self.p = kind, mat, p

    def sdf(self, P):
        p = self.p
        if self.kind == "sphere":
            return np.linalg.norm(P - p["c"], axis=-1) - p["r"]
        if self.kind == "ellipsoid":
            q = (P - p["c"]) / p["r"]
            k0 = np.linalg.norm(q, axis=-1)
            k1 = np.linalg.norm(q / p["r"], axis=-1)
            return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
        if self.kind == "capsule":
            a, b = p["a"], p["b"]
            ba = b - a
            t = np.clip(((P - a) @ ba) / max(ba @ ba, 1e-9), 0, 1)
            r = p["r1"] + (p["r2"] - p["r1"]) * t
            return np.linalg.norm(P - (a + t[..., None] * ba), axis=-1) - r
        if self.kind == "box":
            q = (P - p["c"]) @ p["R"]          # into the box frame
            d = np.abs(q) - (p["h"] - p["round"])
            out = np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0)
            return out - p["round"]
        if self.kind == "cylinder":          # vertical axis
            q = P - p["c"]
            d = np.stack([np.hypot(q[..., 0], q[..., 2]) - p["r"], np.abs(q[..., 1]) - p["h"]], -1)
            return np.minimum(d.max(-1), 0) + np.linalg.norm(np.maximum(d, 0), axis=-1)
        if self.kind == "plane":
            return P[..., 1] - p["y"]
        raise ValueError(self.kind)

    def bounds(self):
        p = self.p
        if self.kind in ("sphere",):
            r = p["r"]; return p["c"] - r, p["c"] + r
        if self.kind == "ellipsoid":
            r = np.max(p["r"]); return p["c"] - r, p["c"] + r
        if self.kind == "capsule":
            r = max(p["r1"], p["r2"])
            return np.minimum(p["a"], p["b"]) - r, np.maximum(p["a"], p["b"]) + r
        if self.kind == "box":
            r = np.linalg.norm(p["h"]); return p["c"] - r, p["c"] + r
        if self.kind == "cylinder":
            r = max(p["r"], p["h"]); return p["c"] - r, p["c"] + r
        return None


class Result:
    def __init__(self, mat, lam, depth, mats, k, shadow, normal=None, height=None):
        self.mat, self.lam, self.depth, self.mats, self.k, self.shadow = mat, lam, depth, mats, k, shadow
        self.normal, self.height = normal, height      # pixkit frame (x right, y down, z out)

    def to_channels(self, materials, roles):
        """Channels for a lit layer of scale k (L.set_channels): material (the first role of each
        sdf material's ramp; materials maps sdf material -> ramp name), height (camera-space z in
        target pixels, toward the viewer) and the true normals of the raymarch."""
        mat = np.zeros(self.mat.shape, np.int32)
        for mi, name in enumerate(self.mats):
            if name in materials:
                mat[self.mat == mi] = roles.ramps[materials[name]][0]
        hit = mat > 0
        return {"material": mat, "height": np.where(hit, self.height, 0.0),
                "normal": np.where(hit[..., None], self.normal, 0.0)}

    def mask(self, name=None):
        if name is None:
            return self.mat >= 0
        return self.mat == self.mats.index(name)

    def to_roles(self, ramps, edges=None, ambient=0.15):
        """Material -> ramp (list of role ids, dark to light); N.L split into the ramp's steps.
        edges: dict material -> thresholds, or one list for all."""
        out = np.zeros(self.mat.shape, np.int32)
        for mi, name in enumerate(self.mats):
            if name not in ramps:
                continue
            ids = np.asarray(ramps[name])
            n = len(ids)
            e = edges.get(name) if isinstance(edges, dict) else edges
            if e is None:
                e = list(np.linspace(ambient + 0.1, 0.9, n + 1)[1:-1])
            m = self.mat == mi
            k = np.searchsorted(np.asarray(e), self.lam[m])
            out[m] = ids[np.clip(k, 0, n - 1)]
        return out


class Scene:
    def __init__(self):
        self.prims = []

    def add(self, kind, mat, **p):
        for key in ("c", "a", "b", "r", "h"):
            if key in p and not np.isscalar(p[key]):
                p[key] = np.asarray(p[key], np.float64)
        self.prims.append(Prim(kind, mat, **p))
        return self

    def sphere(self, c, r, mat):
        return self.add("sphere", mat, c=c, r=float(r))

    def ellipsoid(self, c, radii, mat):
        return self.add("ellipsoid", mat, c=c, r=np.asarray(radii, np.float64))

    def capsule(self, a, b, r1, mat, r2=None):
        return self.add("capsule", mat, a=a, b=b, r1=float(r1), r2=float(r1 if r2 is None else r2))

    def box(self, c, half, mat, round=0.0, yaw=0.0, roll=0.0):
        ys, rl = np.radians(yaw), np.radians(roll)
        Ry = np.array([[np.cos(ys), 0, np.sin(ys)], [0, 1, 0], [-np.sin(ys), 0, np.cos(ys)]])
        Rz = np.array([[np.cos(rl), -np.sin(rl), 0], [np.sin(rl), np.cos(rl), 0], [0, 0, 1]])
        return self.add("box", mat, c=c, h=np.asarray(half, np.float64), round=float(round), R=Ry @ Rz)

    def cylinder(self, c, r, half_h, mat):
        return self.add("cylinder", mat, c=c, r=float(r), h=float(half_h))

    def ground(self, mat, y=0.0):
        return self.add("plane", mat, y=float(y))

    def _eval(self, P):
        d = np.full(P.shape[:-1], np.inf)
        idx = np.full(P.shape[:-1], -1, np.int32)
        for i, pr in enumerate(self.prims):
            di = pr.sdf(P)
            take = di < d
            d = np.where(take, di, d)
            idx = np.where(take, i, idx)
        return d, idx

    def render(self, W, H, k=8, view="side", anchor=None, light=(-1.0, 1.0, 0.7), ambient=0.15,
               shadows=True, steps=96, far=400.0):
        yaw, pitch = VIEWS[view] if isinstance(view, str) else view
        R = _rot(yaw, pitch)
        Ri = R.T
        ax, ay = anchor if anchor is not None else (W / 2, H)
        Hh, Ww = H * k, W * k
        vv, uu = np.mgrid[0:Hh, 0:Ww]
        xc = (uu + 0.5) / k - ax
        yc = ay - (vv + 0.5) / k
        org_c = np.stack([xc, yc, np.full_like(xc, far)], -1)
        org = org_c @ Ri.T
        dirw = np.array([0.0, 0.0, -1.0]) @ Ri.T
        mats = []
        for pr in self.prims:
            if pr.mat not in mats:
                mats.append(pr.mat)
        t = np.zeros((Hh, Ww))
        hit = np.zeros((Hh, Ww), bool)
        alive = np.ones((Hh, Ww), bool)
        if not any(pr.kind == "plane" for pr in self.prims):
            alive[:] = False
            for pr in self.prims:          # cast rays only inside the projected bounds
                lo, hi = pr.bounds()
                corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
                cc = corners @ R.T
                u0 = int(max((cc[:, 0].min() + ax) * k - 2, 0)); u1 = int(min((cc[:, 0].max() + ax) * k + 3, Ww))
                v0 = int(max((ay - cc[:, 1].max()) * k - 2, 0)); v1 = int(min((ay - cc[:, 1].min()) * k + 3, Hh))
                if u0 < u1 and v0 < v1:
                    alive[v0:v1, u0:u1] = True
        eps = 0.02
        for _ in range(steps):
            if not alive.any():
                break
            P = org[alive] + t[alive][:, None] * dirw
            d, _ = self._eval(P)
            ta = t[alive] + d * 0.9
            h = d < eps
            gone = ta > 2 * far
            sub_hit = np.zeros_like(alive)
            sub_hit[alive] = h
            hit |= sub_hit
            t[alive] = ta
            dead = np.zeros_like(alive)
            dead[alive] = h | gone
            alive &= ~dead
        mat = np.full((Hh, Ww), -1, np.int32)
        lam = np.zeros((Hh, Ww))
        depth = np.full((Hh, Ww), np.inf)
        shadow = np.zeros((Hh, Ww), bool)
        normal = np.zeros((Hh, Ww, 3))
        height = np.zeros((Hh, Ww))
        if hit.any():
            P = org[hit] + t[hit][:, None] * dirw
            _, idx = self._eval(P)
            mat[hit] = [mats.index(self.prims[i].mat) for i in idx]
            e = 0.05
            n = np.stack([self._eval(P + np.array(o))[0] - self._eval(P - np.array(o))[0]
                          for o in ([e, 0, 0], [0, e, 0], [0, 0, e])], -1)
            n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
            Lw = np.asarray(light, np.float64) @ R      # camera -> world
            Lw /= np.linalg.norm(Lw)
            v = np.clip(n @ Lw, 0, 1)
            if shadows:
                sh = self._shadow(P + n * 0.3, Lw)
                v = np.where(sh, 0, v)
                shadow[hit] = sh
            lam[hit] = ambient + (1 - ambient) * v
            depth[hit] = t[hit]
            nc = n @ R.T                                  # world -> camera (x right, y up, z out)
            normal[hit] = nc * np.array([1.0, -1.0, 1.0])  # -> pixkit (y down)
            height[hit] = far - t[hit]
        return Result(mat, lam, depth, mats, k, shadow, normal, height)

    def _shadow(self, P, L, steps=48):
        t = np.full(len(P), 0.2)
        blocked = np.zeros(len(P), bool)
        alive = np.ones(len(P), bool)
        for _ in range(steps):
            if not alive.any():
                break
            Q = P[alive] + t[alive][:, None] * L
            d, _ = self._eval(Q)
            b = d < 0.01
            sub = np.zeros_like(alive); sub[alive] = b
            blocked |= sub
            t[alive] += np.maximum(d, 0.05)
            dead = np.zeros_like(alive); dead[alive] = b | (t[alive] > 200)
            alive &= ~dead
        return blocked
