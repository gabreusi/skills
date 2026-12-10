"""ASCII patches: dump a box of an image as text, edit the text, write it back.

The model reads letters on a grid exactly, and single pixels in an image only at 32x or more
(DESIGN.md section 1). So local fixes go through text: `dump` writes the box (plus a
read-only margin) as one symbol per colour with a legend; the fixer edits symbols; `apply` checks
the patch against the image and writes the result. The before/after images are for the critic
and the owner, never for choosing pixels.

Format (v1):
    # pixel-art patch v1
    image: out/anvil-1x.png
    image-sha256: <sha256 of the RGBA pixels of the whole image>
    region-sha256: <sha256 of the box plus margin, before the edit>
    box: x,y,w,h            editable box
    margin: 2               read-only context around it (clipped at the image edge)
    frame: 0                optional: the animation frame of a Piece
    finding: <text>         optional: the critic finding this patch answers
    legend:
      . #00000000 transparent
      a #1a1c2cff 34 outline.0      symbol, RGBA, pixels in the region, role name if known
      + b #ffcc00ff 0 palette       '+': allowed by the palette, not present in the region
    grid:
    #     x 89|0123456789|01
    r    10 ab|cdefghijkl|mn        'r' rows are margin (read-only)
    e    12 ab|cdefghijkl|mn        on 'e' rows only the part between the bars may change

Persistent patches (manual pipeline): `Piece.apply_patches("patches")` applies every
`patches/*.txt` in name order as overrides before export, so a re-render keeps hand fixes. A patch
whose region changed since it was made is reported stale and skipped.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

import numpy as np

from .grid import SYMBOLS, parse_hex, rgba_hex

HEADER = "# pixel-art patch v1"
TRANSPARENT = "."
WARN_SHARE = 0.25


class PatchError(ValueError):
    """A patch that must not be applied (changed image, unknown symbol, edit outside the box...)."""


class TooManyColors(PatchError):
    pass


def as_rgba(arr):
    a = np.asarray(arr)
    if a.ndim != 3 or a.shape[2] not in (3, 4):
        raise ValueError("expected an (H, W, 3|4) image array")
    if a.shape[2] == 3:
        a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, a.dtype)], axis=2)
    a = a.astype(np.uint8).copy()
    a[a[..., 3] == 0] = 0                      # one transparent value: RGB under alpha 0 is not art
    return a


def pixels_sha(arr) -> str:
    a = as_rgba(arr)
    h = hashlib.sha256(f"{a.shape[1]}x{a.shape[0]}:".encode())
    h.update(a.tobytes())
    return h.hexdigest()


def region(shape, box, margin):
    """(x0, y0, x1, y1) of box + margin clipped to the image, and the box clipped too."""
    H, W = shape[:2]
    x, y, w, h = box
    if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > W or y + h > H:
        raise PatchError(f"box {x},{y},{w},{h} is not inside the {W}x{H} image")
    return max(0, x - margin), max(0, y - margin), min(W, x + w + margin), min(H, y + h + margin)


def region_sha(arr, box, margin) -> str:
    x0, y0, x1, y1 = region(np.shape(arr), box, margin)
    return pixels_sha(as_rgba(arr)[y0:y1, x0:x1])


@dataclass
class Patch:
    header: dict
    legend: dict                                   # symbol -> RGBA tuple
    rows: list = field(default_factory=list)       # (kind, y, left, mid, right)
    names: dict = field(default_factory=dict)      # symbol -> role or note

    @property
    def box(self):
        return tuple(int(v) for v in self.header["box"].split(","))

    @property
    def margin(self):
        return int(self.header.get("margin", 0))

    @property
    def frame(self):
        f = self.header.get("frame")
        return None if f in (None, "", "-") else int(f)


def dump(arr, box, margin=2, names=None, extras=(), meta=None, content=None):
    """Text of a patch for `box` of `arr`. `names` maps '#rrggbbaa' to a role name; `extras` are
    palette colours offered beside those present; `content` (same shape as arr) is written in the
    grid instead of arr (to save a computed edit as a persistent patch). Raises TooManyColors."""
    a = as_rgba(arr)
    show = a if content is None else as_rgba(content)
    names = names or {}
    x0, y0, x1, y1 = region(a.shape, box, margin)
    reg = show[y0:y1, x0:x1].reshape(-1, 4)
    keys, counts = [], {}
    for px in reg:
        k = rgba_hex(px)
        if k == "#00000000":
            continue
        if k not in counts:
            keys.append(k)
            counts[k] = 0
        counts[k] += 1
    if len(keys) > len(SYMBOLS):
        raise TooManyColors(f"the box and its margin hold {len(keys)} colours; the symbol set has "
                            f"{len(SYMBOLS)}. Consolidate first (scripts/consolidate.py merge), or use a smaller box.")
    sym = {k: SYMBOLS[i] for i, k in enumerate(keys)}
    extra_keys = [k for k in dict.fromkeys(rgba_hex(parse_hex(e) if isinstance(e, str) else e) for e in extras)
                  if k not in sym and k != "#00000000"]
    room = len(SYMBOLS) - len(keys)
    dropped = extra_keys[room:]
    for i, k in enumerate(extra_keys[:room]):
        sym[k] = SYMBOLS[len(keys) + i]
    x, y, w, h = box
    lines = [HEADER]
    for k, v in (meta or {}).items():
        if v not in (None, ""):
            lines.append(f"{k}: {str(v).splitlines()[0]}")
    lines += [f"image-sha256: {pixels_sha(a)}", f"region-sha256: {region_sha(a, box, margin)}",
              f"box: {x},{y},{w},{h}", f"margin: {margin}"]
    lines.append("legend:")
    lines.append(f"  {TRANSPARENT} #00000000 transparent")
    for k in keys:
        lines.append(f"  {sym[k]} {k} {counts[k]}" + (f" {names[k]}" if k in names else ""))
    for k in extra_keys[:room]:
        lines.append(f"  + {sym[k]} {k} 0 " + (names.get(k) or "palette"))
    if dropped:
        lines.append(f"# {len(dropped)} palette colours left out: no symbols left")
    lines.append("grid:")
    lw, rw = x - x0, x1 - (x + w)
    ruler = "".join(str(c % 10) for c in range(x0, x1))
    lines.append(f"#    x {ruler[:lw]}|{ruler[lw:lw + w]}|{ruler[lw + w:]}")
    for yy in range(y0, y1):
        row = "".join(TRANSPARENT if rgba_hex(px) == "#00000000" else sym[rgba_hex(px)] for px in show[yy, x0:x1])
        kind = "e" if y <= yy < y + h else "r"
        lines.append(f"{kind} {yy:4d} {row[:lw]}|{row[lw:lw + w]}|{row[lw + w:]}")
    return "\n".join(lines) + "\n"


def parse(text: str) -> Patch:
    lines = text.splitlines()
    if not lines or lines[0].strip() != HEADER:
        raise PatchError(f"not a patch: the first line must be {HEADER!r}")
    header, legend, names, rows = {}, {TRANSPARENT: (0, 0, 0, 0)}, {}, []
    part = "header"
    for n, line in enumerate(lines[1:], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.strip() == "legend:":
            part = "legend"
            continue
        if line.strip() == "grid:":
            part = "grid"
            continue
        if part == "header":
            k, _, v = line.partition(":")
            header[k.strip()] = v.strip()
        elif part == "legend":
            toks = line.split()
            if toks[0] == "+":
                toks = toks[1:]
            if len(toks) < 2:
                raise PatchError(f"line {n}: a legend line is 'symbol #rrggbbaa ...'")
            s, hx = toks[0], toks[1]
            if len(s) != 1 or s in "|# +":
                raise PatchError(f"line {n}: {s!r} cannot be a symbol")
            if s == TRANSPARENT:
                continue
            try:
                c = parse_hex(hx)
            except ValueError as e:
                raise PatchError(f"line {n}: {e}") from None
            if s in legend and legend[s] != c:
                raise PatchError(f"line {n}: symbol {s!r} is defined twice")
            legend[s] = c
            names[s] = " ".join(toks[3:])
        else:
            m = re.match(r"^([er])\s+(-?\d+) ([^|]*)\|([^|]*)\|([^|]*)$", line.rstrip())
            if not m:
                raise PatchError(f"line {n}: a grid row is '<e|r> <y> left|box|right'")
            rows.append((m.group(1), int(m.group(2)), m.group(3), m.group(4), m.group(5)))
    for k in ("image-sha256", "region-sha256", "box"):
        if k not in header:
            raise PatchError(f"header has no {k}")
    return Patch(header, legend, rows, names)


def decode(patch: Patch, shape):
    """The region as an RGBA array, after checking the grid's structure and symbols."""
    x0, y0, x1, y1 = region(shape, patch.box, patch.margin)
    x, y, w, h = patch.box
    lw, rw = x - x0, x1 - (x + w)
    if len(patch.rows) != y1 - y0:
        raise PatchError(f"the grid has {len(patch.rows)} rows; the region has {y1 - y0}")
    out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    for i, (kind, yy, left, mid, right) in enumerate(patch.rows):
        if yy != y0 + i:
            raise PatchError(f"grid row {i} is labelled y={yy}; expected y={y0 + i} (rows moved or deleted)")
        want = "e" if y <= yy < y + h else "r"
        if kind != want:
            raise PatchError(f"row y={yy} is marked {kind!r}; it must stay {want!r}")
        if (len(left), len(mid), len(right)) != (lw, w, rw):
            raise PatchError(f"row y={yy} has widths {len(left)}|{len(mid)}|{len(right)}; expected {lw}|{w}|{rw}")
        for j, ch in enumerate(left + mid + right):
            if ch not in patch.legend:
                raise PatchError(f"symbol {ch!r} at x={x0 + j}, y={yy} is not in the legend")
            out[i, j] = patch.legend[ch]
    return out


def apply(arr, patch: Patch, check_image=True):
    """New image with the patch applied, and the changed pixel coordinates. Refuses (PatchError)
    when the image changed since the dump, a symbol is unknown or a change falls outside the box."""
    a = as_rgba(arr)
    if check_image and pixels_sha(a) != patch.header["image-sha256"]:
        raise PatchError("the image changed since this patch was dumped (image-sha256 differs); dump again")
    if region_sha(a, patch.box, patch.margin) != patch.header["region-sha256"]:
        raise PatchError("stale: the region under this patch changed since it was dumped")
    x0, y0, x1, y1 = region(a.shape, patch.box, patch.margin)
    new = decode(patch, a.shape)
    diff = np.any(new != a[y0:y1, x0:x1], axis=2)
    x, y, w, h = patch.box
    ys, xs = np.nonzero(diff)
    outside = [(int(xx + x0), int(yy + y0)) for yy, xx in zip(ys, xs)
               if not (x <= xx + x0 < x + w and y <= yy + y0 < y + h)]
    if outside:
        raise PatchError(f"{len(outside)} change(s) outside the editable box, e.g. at {outside[:4]}; "
                         "the margin is read-only")
    out = a.copy()
    out[y0:y1, x0:x1] = new
    return out, [(int(xx + x0), int(yy + y0)) for yy, xx in zip(ys, xs)]


def changed_share(patch: Patch, changed) -> float:
    _, _, w, h = patch.box
    return len(changed) / float(w * h)


# ---------------------------------------------------------------- operations that are not per pixel

def box_mask(shape, box=None, mask=None):
    m = np.zeros(shape[:2], bool)
    if box:
        x, y, w, h = box
        region(shape, box, 0)
        m[y:y + h, x:x + w] = True
    else:
        m[:] = True
    if mask is not None:
        m &= np.asarray(mask, bool)
    return m


def recolor(arr, src, dst, box=None, mask=None):
    """Colour `src` becomes `dst` inside the box and/or mask. Returns (image, changed count)."""
    a = as_rgba(arr)
    s, d = np.array(parse_hex(src) if isinstance(src, str) else src), np.array(parse_hex(dst) if isinstance(dst, str) else dst)
    hit = box_mask(a.shape, box, mask) & np.all(a == s, axis=2)
    out = a.copy()
    out[hit] = d
    return as_rgba(out), int(hit.sum())


def ramps_from_roles(roles_json):
    """Ramps (dark to light lists of RGBA) from a manifest's roles."""
    by = {}
    for r in roles_json:
        if r.get("ramp"):
            by.setdefault(r["ramp"], []).append((r["L"], parse_hex(r["hex"])))
    return {k: [c for _, c in sorted(v)] for k, v in by.items() if len(v) > 1}


def ramps_from_colors(colors, ab_max=0.035):
    """Infer ramps from a set of colours: colours whose OKLab hue/chroma (a, b) lie within ab_max
    of each other are linked; each linked group sorted by L is one ramp."""
    from .color import srgb_to_oklab
    cols = []
    for c in colors:
        c = tuple(int(v) for v in c)
        c = c if len(c) == 4 else c + (255,)
        if c[3] and c not in cols:
            cols.append(c)
    if not cols:
        return {}
    lab = srgb_to_oklab(np.array([c[:3] for c in cols], float))
    parent = list(range(len(cols)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            if np.hypot(*(lab[i, 1:] - lab[j, 1:])) < ab_max:
                parent[root(i)] = root(j)
    groups = {}
    for i in range(len(cols)):
        groups.setdefault(root(i), []).append(i)
    ramps = {}
    for n, idx in enumerate(sorted(groups.values(), key=lambda g: -len(g))):
        if len(idx) > 1:
            ramps[f"ramp{n}"] = [cols[i] for i in sorted(idx, key=lambda i: lab[i, 0])]
    return ramps


def ramp_shift(arr, steps, ramps, box=None, mask=None):
    """Move every pixel in the box/mask `steps` along its ramp (positive = lighter), clamped at the
    ramp's ends. Returns (image, changed count, colours that are in no ramp)."""
    a = as_rgba(arr)
    m = box_mask(a.shape, box, mask)
    step_of = {}
    for ramp in ramps.values():
        for i, c in enumerate(ramp):
            step_of[tuple(c)] = (ramp, i)
    out = a.copy()
    changed, unmapped = 0, set()
    for yy, xx in zip(*np.nonzero(m)):
        c = tuple(int(v) for v in a[yy, xx])
        if c[3] == 0:
            continue
        if c not in step_of:
            unmapped.add(rgba_hex(c))
            continue
        ramp, i = step_of[c]
        j = min(len(ramp) - 1, max(0, i + steps))
        if j != i:
            out[yy, xx] = ramp[j]
            changed += 1
    return out, changed, sorted(unmapped)


# ---------------------------------------------------------------- persistent patches on a Piece

def apply_to_piece(piece, folder, log=print):
    """Apply patches/*.txt (name order) to a Piece as overrides. Each patch is checked against the
    composed render at its point in the sequence; a changed region is reported stale and skipped.
    Returns [(file name, status, changed pixels)]."""
    import os
    files = sorted(f for f in os.listdir(folder) if f.endswith(".txt")) if os.path.isdir(folder) else []
    table = piece.roles.table("color")
    lookup = {rgba_hex(table[r]): r for r in range(1, len(table))}
    lookup["#00000000"] = 0
    report = []
    for f in files:
        with open(os.path.join(folder, f)) as fh:
            p = parse(fh.read())
        frame = p.frame or 0
        comp, _ = piece.compose(frame)
        img = table[comp]
        try:
            _, changed = apply(img, p, check_image=False)
        except PatchError as e:
            status = "stale" if str(e).startswith("stale") else f"refused: {e}"
            report.append((f, status, 0))
            log(f"patch {f}: {status}")
            continue
        x0, y0, _, _ = region(img.shape, p.box, p.margin)
        new = decode(p, img.shape)
        for (xx, yy) in changed:
            k = rgba_hex(new[yy - y0, xx - x0])
            if k not in lookup:
                raise PatchError(f"patch {f}: colour {k} at {xx},{yy} is not a role of this piece; add a role")
            piece.override(xx, yy, lookup[k], p.frame if piece.frames > 1 else None)
        report.append((f, "applied", len(changed)))
        log(f"patch {f}: applied, {len(changed)} px")
    return report
