"""hand-grid / frame-by-frame: ASCII maps with a legend, mirroring, and dumping a layer back to ASCII.

    arr = from_ascii('''
        ..aa..
        .abba.
    ''', {"a": "metal.1", "b": "metal.3"}, roles)
    layer.paste(arr, x, y)

'.' and ' ' are empty. Rows must have equal length (checked). mirror="x" mirrors the given left
half (the last column is the centre and is not repeated when odd=True).
"""
import textwrap
import numpy as np

# One printable symbol per colour, shared by to_ascii, view.py --ascii and the patch tool (patch.py).
# '.' is transparent; '|', '#', ' ' and '+' are reserved by the patch format.
SYMBOLS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def rgba_hex(c):
    """'#rrggbbaa' of an RGBA tuple; every fully transparent pixel is '#00000000'."""
    c = tuple(int(v) for v in c)
    if len(c) == 3:
        c = c + (255,)
    if c[3] == 0:
        return "#00000000"
    return "#%02x%02x%02x%02x" % c


def parse_hex(h):
    """RGBA tuple from '#rrggbb' or '#rrggbbaa'."""
    h = h.strip().lstrip("#")
    if len(h) not in (6, 8) or any(ch not in "0123456789abcdefABCDEF" for ch in h):
        raise ValueError(f"not a colour: #{h}")
    c = tuple(int(h[i:i + 2], 16) for i in range(0, len(h), 2))
    return c if len(c) == 4 else c + (255,)


def from_ascii(text, legend, roles, mirror=None, odd=False):
    rows = [r.rstrip("\n") for r in textwrap.dedent(text).strip("\n").splitlines()]
    rows = [r.strip() for r in rows if r.strip()]
    widths = {len(r) for r in rows}
    if len(widths) != 1:
        bad = [(i, len(r)) for i, r in enumerate(rows) if len(r) != max(widths)]
        raise ValueError(f"ASCII rows differ in length: {sorted(widths)}; short rows (index, len): {bad[:6]}")
    ids = {".": 0, " ": 0}
    for ch, name in legend.items():
        ids[ch] = 0 if name in (None, ".") else roles.id(name)
    unknown = sorted({c for r in rows for c in r} - set(ids))
    if unknown:
        raise ValueError(f"characters without legend: {unknown}")
    arr = np.array([[ids[c] for c in r] for r in rows], dtype=np.int32)
    if mirror == "x":
        right = arr[:, ::-1][:, 1:] if odd else arr[:, ::-1]
        arr = np.concatenate([arr, right], axis=1)
    elif mirror == "y":
        bottom = arr[::-1][1:] if odd else arr[::-1]
        arr = np.concatenate([arr, bottom], axis=0)
    return arr


def to_ascii(buf, roles, legend=None, crop=None):
    """Dump a role buffer as ASCII with a legend, for hand editing (e.g. a traced layer).

    Returns (text, legend dict char -> role name). Characters are a-z, A-Z, 0-9 in role order.
    """
    if crop:
        x, y, w, h = crop
        buf = buf[y:y + h, x:x + w]
    used = [int(v) for v in np.unique(buf) if v > 0]
    chars = SYMBOLS
    if legend is None:
        legend = {chars[i]: roles.names[r] for i, r in enumerate(used)}
    inv = {roles.id(n): c for c, n in legend.items()}
    lines = ["".join(inv.get(int(v), ".") if v > 0 else "." for v in row) for row in buf]
    return "\n".join(lines), legend


def flip_x(arr):
    return np.asarray(arr)[:, ::-1].copy()


def shift(arr, dx=0, dy=0):
    """Move a sprite array inside its own box (for in-betweens and bobs); vacated cells empty."""
    out = np.zeros_like(arr)
    H, W = arr.shape
    ys, xs = np.nonzero(arr)
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < H) & (nx >= 0) & (nx < W)
    out[ny[ok], nx[ok]] = arr[ys[ok], xs[ok]]
    return out
