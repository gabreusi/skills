"""Consistency across animation frames and across directions.

flicker   isolated changes in regions that do not move: a pixel that holds one colour in almost every
          frame and differs in one or two, while its neighbours hold still in that frame. In a
          video this reads as a twinkle. A fix applied to one frame only creates exactly this.
drift     colours of an image that no reference colour is within the JND of (OKLab 0.025): palette
          drift between the frames of a clip, or between directions of one character.
propagate a fix made on one frame (before -> after) copied to every other frame whose pixels around
          the fix are identical to the frame it was made on; frames where that area moves are
          reported, never patched blindly.
"""
from __future__ import annotations

import numpy as np

from pixkit.color import srgb_to_oklab
from pixkit.detect import NEAR_DUP_JND


def _ids(frames):
    """Per-pixel colour ids over all frames (transparent = -1), shape (n, h, w), and the colour table."""
    st = np.stack([np.asarray(f) for f in frames]).astype(np.uint8)
    n, h, w, _ = st.shape
    flat = st.reshape(-1, 4)
    opaque = flat[:, 3] > 0
    cols, inv = np.unique(flat[opaque], axis=0, return_inverse=True)
    ids = np.full(len(flat), -1, np.int64)
    ids[opaque] = inv.ravel()
    return ids.reshape(n, h, w), cols


def _mode(ids):
    n, h, w = ids.shape
    flat = ids.reshape(n, -1) + 1                       # -1 (clear) -> 0
    mode = np.zeros(flat.shape[1], np.int64)
    count = np.zeros(flat.shape[1], np.int64)
    for i in range(n):                                  # n is small (frames)
        c = (flat == flat[i]).sum(axis=0)
        better = c > count
        mode[better], count[better] = flat[i][better], c[better]
    return (mode - 1).reshape(h, w), count.reshape(h, w)


def flicker(frames, max_odd=None, min_still_neighbours=6):
    """Isolated changes in still regions. Returns a report dict; `events` lists (frame, x, y)."""
    if len(frames) < 3:
        return {"frames": len(frames), "events": 0, "visible": 0, "per_frame": [], "boxes": [], "still_px": None,
                "note": "fewer than 3 frames: nothing to compare"}
    ids, cols = _ids(frames)
    n, h, w = ids.shape
    max_odd = max_odd or max(1, n // 4)
    mode, count = _mode(ids)
    lab = srgb_to_oklab(cols[:, :3].astype(float)) if len(cols) else np.zeros((0, 3))
    on_mode = ids == mode[None]                         # (n, h, w)
    pad = np.pad(on_mode, ((0, 0), (1, 1), (1, 1)), constant_values=True)
    still = np.zeros((n, h, w), np.int64)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                still += pad[:, 1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
    stable = (count >= n - max_odd) & (count < n)
    ev = (~on_mode) & stable[None] & (still >= min_still_neighbours)
    fs, ys, xs = np.nonzero(ev)
    visible = 0
    per_frame = [0] * n
    events = []
    for f, y, x in zip(fs.tolist(), ys.tolist(), xs.tolist()):
        a, b = ids[f, y, x], mode[y, x]
        if a < 0 or b < 0:
            vis = True                                  # appears or disappears
        else:
            vis = float(np.linalg.norm(lab[a] - lab[b])) >= NEAR_DUP_JND
        visible += vis
        per_frame[f] += 1
        events.append((f, x, y, bool(vis)))
    boxes = _clusters(events)
    return {"frames": n, "still_px": int((count == n).sum()), "events": len(events), "visible": int(visible),
            "per_frame": per_frame, "boxes": boxes, "max_odd": max_odd, "list": events[:200]}


def _clusters(events, gap=2):
    """Group events of one frame into boxes (x, y, w, h)."""
    out = []
    by_f = {}
    for f, x, y, _ in events:
        by_f.setdefault(f, []).append((x, y))
    for f, pts in sorted(by_f.items()):
        pts = sorted(pts)
        groups = []
        for x, y in pts:
            for g in groups:
                if g[0] - gap <= x <= g[2] + gap and g[1] - gap <= y <= g[3] + gap:
                    g[0], g[1], g[2], g[3] = min(g[0], x), min(g[1], y), max(g[2], x), max(g[3], y)
                    g[4] += 1
                    break
            else:
                groups.append([x, y, x, y, 1])
        for g in groups:
            out.append({"frame": f, "box": [g[0], g[1], g[2] - g[0] + 1, g[3] - g[1] + 1], "px": g[4]})
    return out


def _palette(arr):
    a = np.asarray(arr)
    m = a[..., 3] > 0
    cols, counts = np.unique(a[m].reshape(-1, 4), axis=0, return_counts=True)
    return cols, counts


def drift(images, ref=None, jnd=NEAR_DUP_JND):
    """Per image: colours farther than the JND from every reference colour. `ref` is an image array
    or a list of hex/RGB colours; default the first image."""
    if ref is None:
        ref_cols = _palette(images[0])[0][:, :3]
    elif isinstance(ref, (list, tuple)) and ref and isinstance(ref[0], str):
        ref_cols = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in ref], np.uint8)
    elif isinstance(ref, (list, tuple)):
        ref_cols = np.array(ref, np.uint8)[:, :3]
    else:
        ref_cols = _palette(ref)[0][:, :3]
    rlab = srgb_to_oklab(ref_cols.astype(float))
    rows = []
    union = set()
    for im in images:
        cols, counts = _palette(im)
        union |= {tuple(c) for c in cols.tolist()}
        if not len(cols):
            rows.append({"colors": 0, "new_colors": 0, "new_px_share": 0.0, "max_d": 0.0, "worst": []})
            continue
        lab = srgb_to_oklab(cols[:, :3].astype(float))
        d = np.linalg.norm(lab[:, None] - rlab[None], axis=2).min(axis=1)
        far = d > jnd
        worst = sorted(((float(d[i]), "#%02x%02x%02x" % tuple(cols[i][:3]), int(counts[i])) for i in np.nonzero(far)[0]), reverse=True)[:5]
        rows.append({"colors": int(len(cols)), "new_colors": int(far.sum()),
                     "new_px_share": round(float(counts[far].sum() / counts.sum()), 4),
                     "max_d": round(float(d.max()), 4), "worst": worst})
    return {"reference_colors": int(len(ref_cols)), "union_colors": len(union), "images": rows,
            "mean_new_px_share": round(float(np.mean([r["new_px_share"] for r in rows])), 4) if rows else 0.0}


def propagate(before, after, others, margin=1):
    """Copy the before->after change into each frame of `others` whose area around the change equals
    `before` there. Returns (new frames, report list)."""
    b, a = np.asarray(before), np.asarray(after)
    if b.shape != a.shape:
        raise ValueError("before and after differ in size")
    diff = np.any(a != b, axis=2)
    if not diff.any():
        return [np.asarray(o).copy() for o in others], [{"frame": i, "applied": False, "why": "no change to copy"} for i in range(len(others))]
    ys, xs = np.nonzero(diff)
    y0, y1 = max(0, ys.min() - margin), min(b.shape[0], ys.max() + margin + 1)
    x0, x1 = max(0, xs.min() - margin), min(b.shape[1], xs.max() + margin + 1)
    out, rep = [], []
    for i, o in enumerate(others):
        o = np.asarray(o).copy()
        if o.shape != b.shape:
            out.append(o)
            rep.append({"frame": i, "applied": False, "why": "other size"})
            continue
        if np.array_equal(o[y0:y1, x0:x1], b[y0:y1, x0:x1]):
            o[diff] = a[diff]
            rep.append({"frame": i, "applied": True, "px": int(diff.sum())})
        else:
            changed = int(np.any(o[y0:y1, x0:x1] != b[y0:y1, x0:x1], axis=2).sum())
            rep.append({"frame": i, "applied": False, "why": f"area moves in this frame ({changed} px differ): fix it on its own or leave it"})
        out.append(o)
    return out, rep
