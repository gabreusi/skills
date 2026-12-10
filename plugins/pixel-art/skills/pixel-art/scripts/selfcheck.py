#!/usr/bin/env python3
"""selfcheck.py: read the rendered PNG back and test the piece's own rule list.

    python scripts/selfcheck.py out/lantern-1x.png --rules art-direction.md [--manifest out/manifest.json]
    python scripts/selfcheck.py out/lantern-1x.png --rules art-direction.md --ascii    # also print the image as letters

The rules are the piece's, written by the maker in a fenced block of art-direction.md that starts
with ```selfcheck (YAML). Every key is optional; only declared rules run:

    names: {ink: "#14101c", glass: ["#f0c060", "#e09a40"]}  # colour names (else the manifest's role names;
                                                            # a ramp name such as "glass" covers glass.0, glass.1...)
    max_colors: 12            # opaque colours in the image
    symmetry: {axis: x, same: [[lit, shade]]}   # left-right mirror of the silhouette and colours;
                                                # colours in one `same` group count as equal (light side)
    stray: {outline: ink, allow: [eye], lines: [grass, hair]}
                              # every pixel has a same-colour 4-neighbour (8 for the outline); a `lines`
                              # group is drawn as 1-px strokes (blades, strands, twigs): its pixels need
                              # an 8-neighbour from the same group, so diagonal strokes and a lit tip pass
    l_corners: ink            # no outline pixel with both a side and a vertical outline neighbour
    thin_band: {outline: ink, min_run: 4}       # no 1-px strip of one colour between two outline pixels
    lighter: [[glass, brass]] # mean OKLab L of the first group exceeds the second by >= 0.05
    brightest: flame          # the lightest colour of the image belongs to this group
    plates: ["#1e1e24", "#5a5a62", "#c8c8cc"]   # icon slots: contour pixels that merge with each plate
    margin: 1                 # empty pixels kept on every side of the subject

Prints `RULE LEVEL x,y,w,h message` lines like check.py, then a summary. Exit 0 = no flag.
Why: a short explicit rule list checked by a script that reads the PNG back caught the defects of a
small hand-drawn sprite in one session (DESIGN.md section 11); it costs no judge call.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from pixkit.color import srgb_to_oklab  # noqa: E402
from pixkit.grid import SYMBOLS  # noqa: E402

PLATE_DL = 0.06       # contour pixel closer than this in OKLab L to the plate merges with it
PLATE_SHARE = 0.3     # flag a plate when more than this share of the contour merges


def hexa(px):
    return "#%02x%02x%02x" % tuple(int(v) for v in px[:3])


def lum(h):
    """OKLab L of '#rrggbb'."""
    return float(srgb_to_oklab(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float))[0])


def read_rules(path):
    text = open(path).read()
    m = re.search(r"```selfcheck\s*\n(.*?)```", text, re.S)
    if not m:
        raise SystemExit(f"{path}: no ```selfcheck block; write the piece's rules there (see this script's help)")
    import yaml
    return yaml.safe_load(m.group(1)) or {}


def name_table(rules, manifest):
    """name -> set of hex colours; ramp names cover their steps."""
    table = {}
    if manifest:
        for r in json.load(open(manifest)).get("roles", []):
            table.setdefault(r["name"], set()).add(r["hex"].lower()[:7])
            table.setdefault(r["name"].split(".")[0], set()).add(r["hex"].lower()[:7])
    for k, v in (rules.get("names") or {}).items():
        vals = [v] if isinstance(v, str) else list(v)
        bad = [c for c in vals if not re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", str(c))]
        if bad:
            raise SystemExit(f"names: {k} -> {bad} is not a '#rrggbb' colour (a rule using it would match nothing)")
        table[k] = {c.lower()[:7] for c in vals}
    return table


class Ctx:
    def __init__(self, png, rules, manifest=None):
        a = np.asarray(Image.open(png).convert("RGBA"))
        self.H, self.W = a.shape[:2]
        self.opaque = a[..., 3] > 0
        self.hex = np.full((self.H, self.W), "", object)
        for y, x in zip(*np.nonzero(self.opaque)):
            self.hex[y, x] = hexa(a[y, x])
        self.colors = sorted(set(self.hex[self.opaque]))
        self.L = {c: lum(c) for c in self.colors}
        self.names = name_table(rules, manifest)

    def group(self, name):
        if isinstance(name, list):
            return set().union(*(self.group(n) for n in name))
        if name in self.names:
            return self.names[name]
        if isinstance(name, str) and name.startswith("#"):
            return {name.lower()[:7]}
        raise SystemExit(f"unknown colour name {name!r}: add it under `names:` or pass --manifest")

    def at(self, y, x):
        return self.hex[y, x] if 0 <= y < self.H and 0 <= x < self.W else ""


def flag(rule, x, y, w, h, msg, level="WARN"):
    return f"{rule:<11}{level:<5}{x},{y},{w},{h}  {msg}"


def r_max_colors(c, n):
    return [] if len(c.colors) <= n else [flag("max_colors", 0, 0, c.W, c.H, f"{len(c.colors)} colours, rule says at most {n}")]


def r_symmetry(c, spec):
    ys, xs = np.nonzero(c.opaque)
    cls = {}                                         # union of the `same` groups (groups sharing a colour merge)
    for g in (spec or {}).get("same", []):
        members = set(c.group(g))
        labels = {cls[h] for h in members if h in cls}
        label = min(labels) if labels else min(members)
        for h, l in list(cls.items()):
            if l in labels:
                cls[h] = label
        for h in members:
            cls[h] = label
    lo, hi = xs.min(), xs.max()
    out = []
    for y in range(c.H):
        for x in range(lo, hi + 1):
            m = lo + hi - x
            if m <= x:
                break
            a, b = cls.get(c.hex[y, x], c.hex[y, x]), cls.get(c.hex[y, m], c.hex[y, m])
            if a != b:
                out.append(flag("symmetry", x, y, 1, 1, f"differs from its mirror at {m},{y}"))
    return out


def r_stray(c, spec):
    spec = spec or {}
    ink = c.group(spec["outline"]) if spec.get("outline") else set()
    allow = c.group(spec.get("allow", [])) if spec.get("allow") else set()
    lines = [c.group(n) for n in (spec.get("lines") or [])]
    n8 = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    out = []
    for y, x in zip(*np.nonzero(c.opaque)):
        h = c.hex[y, x]
        if h in allow:
            continue
        stroke = next((g for g in lines if h in g), None)
        if stroke is not None:          # 1-px stroke: any step of its own group, diagonals included
            if not any(c.at(y + dy, x + dx) in stroke for dy, dx in n8):
                out.append(flag("stray", int(x), int(y), 1, 1, f"{h} has no neighbour of its stroke group"))
            continue
        nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if h in ink:
            nb += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        if not any(c.at(y + dy, x + dx) == h for dy, dx in nb):
            out.append(flag("stray", int(x), int(y), 1, 1, f"{h} has no same-colour neighbour"))
    return out


def r_l_corners(c, name):
    ink = c.group(name)
    out = []
    for y, x in zip(*np.nonzero(c.opaque)):
        if c.hex[y, x] not in ink:
            continue
        side = c.at(y, x - 1) in ink or c.at(y, x + 1) in ink
        vert = c.at(y - 1, x) in ink or c.at(y + 1, x) in ink
        if side and vert:
            out.append(flag("l_corners", int(x), int(y), 1, 1, "outline pixel doubles a corner"))
    return out


def r_thin_band(c, spec):
    ink, n = c.group(spec["outline"]), int(spec.get("min_run", 4))
    out = []
    for vertical in (True, False):
        outer, inner = (c.W, c.H) if vertical else (c.H, c.W)
        for i in range(outer):
            run, colour, start = 0, None, 0
            for j in range(inner + 1):
                y, x = (j, i) if vertical else (i, j)
                h = c.at(y, x) if j < inner else ""
                if h in ink:
                    h = ""
                if h:
                    a, b = (c.at(y, x - 1), c.at(y, x + 1)) if vertical else (c.at(y - 1, x), c.at(y + 1, x))
                    if not (a in ink and b in ink):
                        h = ""
                if h and h == colour:
                    run += 1
                    continue
                if run >= n:
                    x0, y0 = (i, start) if vertical else (start, i)
                    out.append(flag("thin_band", x0, y0, 1 if vertical else run, run if vertical else 1,
                                    f"1-px strip of {colour} between outlines, {run} px long"))
                run, colour, start = (1, h, j) if h else (0, None, j)
    return out


def r_lighter(c, pairs):
    out = []
    for a, b in pairs:
        la = [c.L[h] for h in c.group(a) if h in c.L]
        lb = [c.L[h] for h in c.group(b) if h in c.L]
        if not la or not lb:
            out.append(flag("lighter", 0, 0, c.W, c.H, f"{a} or {b} not present in the image"))
            continue
        wa = np.mean([c.L[h] for h in c.hex[c.opaque] if h in c.group(a)])
        wb = np.mean([c.L[h] for h in c.hex[c.opaque] if h in c.group(b)])
        if wa < wb + 0.05:
            out.append(flag("lighter", 0, 0, c.W, c.H, f"{a} (L {wa:.2f}) is not clearly lighter than {b} (L {wb:.2f})"))
    return out


def r_brightest(c, name):
    top = max(c.colors, key=lambda h: c.L[h])
    return [] if top in c.group(name) else [flag("brightest", 0, 0, c.W, c.H, f"lightest colour {top} is not {name}")]


def contour(c):
    o = c.opaque
    p = np.pad(o, 1)
    inner = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return o & ~inner


def r_plates(c, plates):
    edge = contour(c)
    hexes = c.hex[edge]
    out = []
    for pl in plates:
        lp = lum(pl)
        merged = np.mean([abs(c.L[h] - lp) < PLATE_DL for h in hexes])
        level = "WARN" if merged > PLATE_SHARE else "INFO"
        if level == "WARN":
            out.append(flag("plates", 0, 0, c.W, c.H, f"{merged:.0%} of the contour merges with plate {pl} (L {lp:.2f})", level))
    return out


def r_margin(c, n):
    ys, xs = np.nonzero(c.opaque)
    m = dict(left=xs.min(), top=ys.min(), right=c.W - 1 - xs.max(), bottom=c.H - 1 - ys.max())
    bad = {k: int(v) for k, v in m.items() if v < n}
    return [flag("margin", 0, 0, c.W, c.H, f"margin under {n}: {bad}")] if bad else []


RULES = {"max_colors": r_max_colors, "symmetry": r_symmetry, "stray": r_stray, "l_corners": r_l_corners,
         "thin_band": r_thin_band, "lighter": r_lighter, "brightest": r_brightest, "plates": r_plates,
         "margin": r_margin}


def ascii_image(c):
    sym = {h: SYMBOLS[i] for i, h in enumerate(c.colors[:len(SYMBOLS)])}
    rows = ["".join(sym.get(c.hex[y, x], "?") if c.opaque[y, x] else "." for x in range(c.W)) for y in range(c.H)]
    legend = "  ".join(f"{s}={h}" for h, s in sym.items())
    return "\n".join(f"{y:3d} {r}" for y, r in enumerate(rows)) + f"\nlegend: {legend}"


def run(png, rules, manifest=None):
    c = Ctx(png, rules, manifest)
    flags = {}
    for k, v in rules.items():
        if k == "names":
            continue
        if k not in RULES:
            raise SystemExit(f"unknown rule {k!r}; known: {', '.join(RULES)}")
        if v in (None, False):
            continue
        flags[k] = RULES[k](c, v if v is not True else None)
    return c, flags


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("png")
    ap.add_argument("--rules", required=True, help="art-direction.md (or any file) with a ```selfcheck block")
    ap.add_argument("--manifest", help="manifest.json for role names")
    ap.add_argument("--ascii", action="store_true", help="also print the whole image as letters")
    a = ap.parse_args(argv)
    rules = read_rules(a.rules)
    c, flags = run(a.png, rules, a.manifest)
    ys, xs = np.nonzero(c.opaque)
    print(f"selfcheck {a.png}: {c.W}x{c.H}, {len(c.colors)} colours, subject x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}")
    if a.ascii:
        print(ascii_image(c))
    n = 0
    for k, fl in flags.items():
        for line in fl[:12]:
            print(line)
        if len(fl) > 12:
            print(f"{k:<11}WARN  ... {len(fl) - 12} more")
        n += len(fl)
    print("summary: " + ", ".join(f"{k}={len(v)}" for k, v in flags.items()))
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
