"""Colour roles: named ramp steps with a target OKLab L. Colours are derived from the value plan.

    roles = Roles()
    roles.ramp("skin", L=[0.35, 0.5, 0.65, 0.78], hue=50, chroma=0.08, hue_shift=-8)
    roles.add("eye", L=0.12, hue=260, chroma=0.02)
    roles.id("skin.2")  -> int id (0 is empty)

Before hues are chosen a ramp may omit hue/chroma: it renders grey from L (the value plan).
A fixed palette is applied last with `snap(hexes)`, which reports the L drift per role.
"""
import json
import numpy as np
from .color import oklch_to_srgb, hex2rgb, rgb2hex, srgb_to_oklab


class Roles:
    def __init__(self):
        self.names = [None]          # id 0 = empty
        self.info = [None]           # dict per role: L, hue, chroma, hex, ramp, step, tags
        self.ramps = {}              # ramp name -> list of ids, dark to light

    # ---- definition ----
    def add(self, name, L, hue=None, chroma=0.0, hex=None, tags=(), ramp=None, step=None):
        if name in self.names:
            raise ValueError(f"role exists: {name}")
        if hex is not None:
            L = float(srgb_to_oklab(hex2rgb(hex))[0])
        self.names.append(name)
        self.info.append({"L": float(L), "hue": hue, "chroma": float(chroma), "hex": hex,
                          "ramp": ramp, "step": step, "tags": set(tags)})
        return len(self.names) - 1

    def ramp(self, name, L, hue=None, chroma=0.0, hue_shift=0.0, chroma_curve=0.3, tags=()):
        """A ramp of len(L) steps named name.0 .. name.n-1 (dark to light).

        hue_shift: degrees added per step toward the light end (negative = warmer light for
        hues above ~60 deg, a common convention: shadows cooler, lights warmer).
        chroma_curve: chroma falls by this share at both ends of the ramp.
        """
        n = len(L)
        ids = []
        for i, l in enumerate(L):
            t = i / max(n - 1, 1)
            h = None if hue is None else hue + hue_shift * (i - (n - 1) / 2)
            c = chroma * (1 - chroma_curve * abs(2 * t - 1))
            ids.append(self.add(f"{name}.{i}", l, h, c, tags=tags, ramp=name, step=i))
        self.ramps[name] = ids
        return ids

    def variant(self, ramp, name, hue=None, hue_delta=0.0, chroma=None, chroma_scale=1.0, L_delta=0.0,
                toward=None):
        """A variant ramp `ramp@name` with the same values (L) as `ramp` and a moved hue or chroma:
        what a coloured light picks instead of tinting (lighting.py). Its roles count as colours
        like any other; keep variants few (a warm key, a cool sky or shadow).
        toward=(hue, degrees): move each hue that many degrees toward a target by the shorter way
        (warm light: toward=(60, 20); cool: toward=(250, 20)), whatever the ramp's own hue."""
        ids = self.ramps[ramp]
        L = [self.info[i]["L"] + L_delta for i in ids]
        h0 = [self.info[i]["hue"] for i in ids]
        c0 = [self.info[i]["chroma"] for i in ids]
        out = []
        vname = f"{ramp}@{name}"
        for k, l in enumerate(L):
            hk, ck = h0[k], c0[k]
            if hk is None and self.info[ids[k]]["hex"] is not None:     # a fixed colour: read its hue
                lab = srgb_to_oklab(np.asarray(hex2rgb(self.info[ids[k]]["hex"]), float))
                hk, ck = float(np.degrees(np.arctan2(lab[2], lab[1]))), float(np.hypot(lab[1], lab[2]))
            if toward is not None and hk is not None:
                gap = (toward[0] - hk + 180) % 360 - 180
                hk = hk + np.sign(gap) * min(abs(gap), toward[1])
            h = hue if hue is not None else (None if hk is None else hk + hue_delta)
            c = chroma if chroma is not None else ck * chroma_scale
            out.append(self.add(f"{vname}.{k}", l, h, c, tags=self.info[ids[k]]["tags"], ramp=vname, step=k))
        self.ramps[vname] = out
        return out

    def set_hue(self, ramp, hue, chroma, hue_shift=0.0, chroma_curve=0.3):
        """Assign hue and chroma to a ramp defined by value only (stage 4, after the value plan)."""
        ids = self.ramps[ramp]
        n = len(ids)
        for i, rid in enumerate(ids):
            t = i / max(n - 1, 1)
            self.info[rid]["hue"] = hue + hue_shift * (i - (n - 1) / 2)
            self.info[rid]["chroma"] = chroma * (1 - chroma_curve * abs(2 * t - 1))
            self.info[rid]["hex"] = None

    # ---- lookup ----
    def id(self, name):
        if isinstance(name, (int, np.integer)):
            return int(name)
        try:
            return self.names.index(name)
        except ValueError:
            raise KeyError(f"unknown role {name!r}; known: {', '.join(n for n in self.names[1:])}")

    def __len__(self):
        return len(self.names) - 1

    def tagged(self, tag):
        return [i for i in range(1, len(self.names)) if tag in self.info[i]["tags"]]

    def step(self, rid, delta):
        """The role `delta` steps lighter (+) or darker (-) in the same ramp, clamped."""
        rid = self.id(rid)
        r = self.info[rid]["ramp"]
        if r is None:
            return rid
        ids = self.ramps[r]
        k = min(max(ids.index(rid) + delta, 0), len(ids) - 1)
        return ids[k]

    # ---- colours ----
    def rgb(self, rid):
        i = self.info[rid]
        if i["hex"] is not None:
            return hex2rgb(i["hex"])
        if i["hue"] is None:
            return oklch_to_srgb(i["L"], 0.0, 0.0)
        return oklch_to_srgb(i["L"], i["chroma"], i["hue"])

    def table(self, mode="color"):
        """(n+1, 4) uint8 RGBA lookup; row 0 transparent. mode: color | value."""
        t = np.zeros((len(self.names), 4), dtype=np.uint8)
        for rid in range(1, len(self.names)):
            if mode == "value":
                c = oklch_to_srgb(self.info[rid]["L"], 0.0, 0.0)
            else:
                c = self.rgb(rid)
            t[rid, :3] = np.round(c).astype(np.uint8)
            t[rid, 3] = 255
        return t

    def snap(self, hexes, l_weight=2.0):
        """Snap every role to the nearest colour of a fixed palette (L weighted). Returns drift lines."""
        pal = np.array([hex2rgb(h) for h in hexes])
        lab = srgb_to_oklab(pal)
        report = []
        for rid in range(1, len(self.names)):
            c = srgb_to_oklab(self.rgb(rid))
            d = ((lab - c) ** 2 * np.array([l_weight, 1, 1])).sum(1)
            k = int(d.argmin())
            drift = float(lab[k, 0] - self.info[rid]["L"])
            self.info[rid]["hex"] = hexes[k]
            report.append(f"{self.names[rid]} -> {hexes[k]} dL={drift:+.3f}")
        return report

    def to_json(self):
        rows = []
        for rid in range(1, len(self.names)):
            i = self.info[rid]
            rows.append({"id": rid, "name": self.names[rid], "L": round(i["L"], 4),
                         "hex": rgb2hex(self.rgb(rid)), "ramp": i["ramp"], "step": i["step"],
                         "tags": sorted(i["tags"])})
        return rows

    def dumps(self):
        return json.dumps(self.to_json(), indent=1)
