"""Write an Aseprite file (.aseprite): RGBA, layers, frames with their durations, a palette, a tag.

Layout from the Aseprite file format specification (docs/ase-file-specs.md in the Aseprite
repository), read on 2026-12-10: a 128-byte header, then one frame after another, each a 16-byte
header and its chunks. Everything is little-endian. Chunks written: colour profile (0x2007, sRGB),
palette (0x2019), layers (0x2004, in the first frame, bottom layer first), tags (0x2018) and one
compressed image cel (0x2005, type 2: zlib over rows of R, G, B, A) per layer and frame that has
pixels, cropped to its pixels.

    write(path, [frame0, frame1], durations=[100, 100])                       # one layer
    write(path, layers=[("ground", [g0, g1]), ("figure", [f0, f1])], durations=[100, 100])

Frames are (H, W, 4) uint8 arrays. Only the standard library and numpy are used.
"""
from __future__ import annotations

import struct
import zlib

import numpy as np

MAGIC_FILE, MAGIC_FRAME = 0xA5E0, 0xF1FA
LAYER, CEL, PROFILE, TAGS, PALETTE = 0x2004, 0x2005, 0x2007, 0x2018, 0x2019
MAX_PALETTE = 256      # more colours than this: no palette chunk (optional above 8 bits per pixel)


def _string(text: str) -> bytes:
    raw = text.encode("utf-8")
    return struct.pack("<H", len(raw)) + raw


def _chunk(kind: int, data: bytes) -> bytes:
    return struct.pack("<IH", len(data) + 6, kind) + data          # the size counts its own 6 bytes


def _layer(name: str) -> bytes:
    # flags visible|editable, type 0 (image), child level 0, default w and h (ignored), blend 0
    # (normal), opacity 255, 3 reserved bytes, name
    return _chunk(LAYER, struct.pack("<HHHHHHB3x", 1 | 2, 0, 0, 0, 0, 0, 255) + _string(name))


def _cel(layer: int, rgba: np.ndarray) -> bytes | None:
    ys, xs = np.nonzero(rgba[..., 3])
    if not len(ys):
        return None
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    part = np.ascontiguousarray(rgba[y0:y1, x0:x1])
    # layer index, x, y, opacity, cel type 2 (compressed image), z-index 0, 5 reserved bytes, w, h
    head = struct.pack("<HhhBHh5xHH", layer, x0, y0, 255, 2, 0, x1 - x0, y1 - y0)
    return _chunk(CEL, head + zlib.compress(part.tobytes(), 9))


def _palette(colors) -> bytes:
    body = struct.pack("<III8x", len(colors), 0, len(colors) - 1)
    for r, g, b, a in colors:
        body += struct.pack("<HBBBB", 0, r, g, b, a)
    return _chunk(PALETTE, body)


def _tags(tags, nframes: int) -> bytes:
    body = struct.pack("<H8x", len(tags))
    for name, first, last in tags:
        # from, to, direction 0 (forward), repeat 0 (not set), 6 reserved, 3 deprecated colour bytes, 1 zero byte
        body += struct.pack("<HHBH6x3xx", first, min(last, nframes - 1), 0, 0) + _string(name)
    return _chunk(TAGS, body)


def colors_of(frames) -> list[tuple[int, int, int, int]]:
    """The distinct colours of the visible pixels, dark to light; transparent black first."""
    px = np.concatenate([np.asarray(f, np.uint8).reshape(-1, 4) for f in frames])
    cols = np.unique(px[px[:, 3] > 0], axis=0)
    lum = cols[:, :3].astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    return [(0, 0, 0, 0)] + [tuple(int(v) for v in c) for c in cols[np.argsort(lum, kind="stable")]]


def to_bytes(frames=None, durations=None, layers=None, tags=None) -> bytes:
    """`frames`: the composed frames, written as one layer; or `layers`: [(name, [frame, ...])],
    bottom layer first, each with one RGBA array per frame. `durations`: ms per frame (default 100).
    `tags`: [(name, first frame, last frame)]."""
    if layers is None:
        layers = [("Layer 1", frames)]
    layers = [(str(name), [np.asarray(f, np.uint8) for f in fs]) for name, fs in layers]
    n = len(layers[0][1])
    if not n or any(len(fs) != n for _, fs in layers):
        raise ValueError("every layer needs one image per frame, and at least one frame")
    h, w = layers[0][1][0].shape[:2]
    if any(f.shape != (h, w, 4) for _, fs in layers for f in fs):
        raise ValueError("every frame of every layer must be one (H, W, 4) size")
    if max(w, h) > 65535 or n > 65535:
        raise ValueError("too large for the format: sizes and frame counts are 16-bit")
    durations = [int(d) for d in (durations or [100] * n)]
    if len(durations) != n:
        raise ValueError(f"{len(durations)} durations for {n} frames")
    colors = colors_of([f for _, fs in layers for f in fs])
    out = []
    for i in range(n):
        chunks = []
        if i == 0:
            chunks.append(_chunk(PROFILE, struct.pack("<HHI8x", 1, 0, 0)))         # sRGB, no fixed gamma
            if len(colors) <= MAX_PALETTE:
                chunks.append(_palette(colors))
            chunks += [_layer(name) for name, _ in layers]
            if tags:
                chunks.append(_tags(tags, n))
        for li, (_, fs) in enumerate(layers):
            cel = _cel(li, fs[i])
            if cel:
                chunks.append(cel)
        body = b"".join(chunks)
        count = len(chunks)
        # frame size, magic, old chunk count (0xFFFF: use the new one), duration, 2 reserved, new chunk count
        out.append(struct.pack("<IHHH2xI", len(body) + 16, MAGIC_FRAME, min(count, 0xFFFF), durations[i], count) + body)
    body = b"".join(out)
    ncolors = len(colors) if len(colors) <= MAX_PALETTE else 0
    # file size, magic, frames, w, h, depth 32 (RGBA), flags 1 (layer opacity is valid), speed (deprecated),
    # two zero DWORDs, transparent index + 3 ignored, colour count, pixel ratio 1:1, grid x, y, w, h, 84 reserved
    head = struct.pack("<IHHHHHIHIIB3xHBBhhHH84x", 128 + len(body), MAGIC_FILE, n, w, h, 32, 1, durations[0],
                       0, 0, 0, ncolors, 1, 1, 0, 0, 16, 16)
    assert len(head) == 128
    return head + body


def write(path, frames=None, durations=None, layers=None, tags=None) -> int:
    data = to_bytes(frames, durations, layers, tags)
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


def read(path) -> dict:
    """A reader for what `write` produces (tests, and the doctor's round trip): size, durations, layer
    names, tags, palette, and per frame the image of each layer and their composition."""
    data = open(path, "rb").read()
    size, magic, n, w, h, depth, flags = struct.unpack_from("<IHHHHHI", data, 0)
    if magic != MAGIC_FILE or size != len(data) or depth != 32:
        raise ValueError(f"{path}: not an RGBA Aseprite file written whole (magic {magic:#x}, size {size} of {len(data)})")
    pos, names, durations, cels, palette, tags = 128, [], [], [], [], []
    for i in range(n):
        fsize, fmagic, old, ms, new = struct.unpack_from("<IHHH2xI", data, pos)
        if fmagic != MAGIC_FRAME:
            raise ValueError(f"{path}: frame {i} has a bad magic number")
        durations.append(ms)
        cels.append({})
        q = pos + 16
        for _ in range(new or old):
            csize, kind = struct.unpack_from("<IH", data, q)
            d = data[q + 6:q + csize]
            if kind == LAYER:
                ln = struct.unpack_from("<H", d, 16)[0]
                names.append(d[18:18 + ln].decode("utf-8"))
            elif kind == CEL:
                li, x, y, _op, ctype = struct.unpack_from("<HhhBH", d, 0)
                cw, ch = struct.unpack_from("<HH", d, 16)
                px = np.frombuffer(zlib.decompress(d[20:]), np.uint8).reshape(ch, cw, 4)
                im = np.zeros((h, w, 4), np.uint8)
                im[y:y + ch, x:x + cw] = px
                cels[i][li] = im
            elif kind == PALETTE:
                count = struct.unpack_from("<I", d, 0)[0]
                palette = [struct.unpack_from("<BBBB", d, 20 + 6 * k + 2) for k in range(count)]
            elif kind == TAGS:
                t, off = struct.unpack_from("<H", d, 0)[0], 10
                for _ in range(t):
                    first, last = struct.unpack_from("<HH", d, off)
                    ln = struct.unpack_from("<H", d, off + 17)[0]
                    tags.append((d[off + 19:off + 19 + ln].decode("utf-8"), first, last))
                    off += 19 + ln
            q += csize
        pos += fsize
    frames = []
    for fc in cels:
        comp = np.zeros((h, w, 4), np.uint8)
        for li in sorted(fc):
            m = fc[li][..., 3] > 0
            comp[m] = fc[li][m]
        frames.append(comp)
    return {"size": (w, h), "durations": durations, "layers": names, "tags": tags, "palette": palette,
            "cels": cels, "frames": frames}
