"""Raster core: reduce high-resolution role layers to the target grid by weighted dominant vote.

Port of the earlier redo's pxr.py (dominant-colour vote, semantic layer priorities, mandatory
layers, sub-pixel offset search for stills, temporal stability for animation) to role buffers.
No automatic light accents or dither: the earlier redo measured them with no gain.
"""
import numpy as np


def _cells(a, W, H, k, ox, oy, fill):
    p = np.pad(a, ((k, k), (k, k)), constant_values=fill)
    p = p[k - oy:k - oy + H * k, k - ox:k - ox + W * k]
    return p.reshape(H, k, W, k).swapaxes(1, 2).reshape(H, W, k * k)


def reduce(hires, k, W, H, priority=None, mandatory=None, min_cov=None, offset=(0, 0),
           alpha_thr=0.5, prev=None, margin=0.15):
    """Reduce a group of high-res role layers (bottom to top) to native size.

    hires: list of (H*k, W*k) int arrays of role ids (0 empty).
    Returns (per-layer native buffers, owner map (-1 empty), shares info dict).
    """
    m = len(hires)
    priority = np.asarray(priority if priority is not None else [1.0] * m, dtype=np.float64)
    mandatory = np.asarray(mandatory if mandatory is not None else [False] * m)
    min_cov = np.asarray(min_cov if min_cov is not None else [0.2] * m, dtype=np.float64)
    role = np.zeros_like(hires[0])
    owner = np.full(hires[0].shape, -1, dtype=np.int32)
    for i, h in enumerate(hires):
        on = h > 0
        role[on] = h[on]
        owner[on] = i
    ox, oy = offset
    R = _cells(role, W, H, k, ox, oy, 0)
    O = _cells(owner, W, H, k, ox, oy, -1)
    n = k * k
    on = R > 0
    cov = on.sum(-1) / n
    # mandatory or high-priority layers force a cell opaque above their min coverage
    force = np.zeros((H, W), bool)
    for i in range(m):
        if mandatory[i] or priority[i] > 1:
            force |= ((O == i).sum(-1) / n) >= min_cov[i]
    keep = (cov >= alpha_thr) | force
    nroles = int(role.max()) + 1
    w = np.where(on, priority[np.clip(O, 0, None)], 0.0)
    cell = np.arange(H * W).reshape(H, W)[..., None].repeat(n, -1)
    votes = np.bincount((cell * nroles + R).reshape(-1), weights=w.reshape(-1),
                        minlength=H * W * nroles).reshape(H, W, nroles)
    votes[..., 0] = 0
    win = votes.argmax(-1)
    tot = votes.sum(-1)
    if prev is not None:
        pv = np.take_along_axis(votes, np.clip(prev, 0, None)[..., None], -1)[..., 0]
        hold = (prev > 0) & (prev != win) & keep & (pv >= votes.max(-1) - margin * np.maximum(tot, 1e-9))
        win = np.where(hold, prev, win)
    win = np.where(keep, win, 0)
    # owner of each cell = the layer that contributed most votes for the winning role
    lw = np.zeros((H, W, m))
    for i in range(m):
        lw[..., i] = ((O == i) & (R == win[..., None]) & on).sum(-1) * priority[i]
    own = np.where(win > 0, lw.argmax(-1), -1)
    out = []
    for i in range(m):
        b = np.where(own == i, win, 0).astype(np.int32)
        out.append(b)
    info = {"offset": [int(ox), int(oy)], "coverage": cov, "present": sorted(set(own[own >= 0].tolist()))}
    return out, own, info


def isolated_count(buf):
    from .morph import neighbours_same
    return int(((buf > 0) & (neighbours_same(buf, 4) == 0)).sum())


def mirror_score(buf):
    o = buf > 0
    if not o.any():
        return 1.0
    return float((buf == buf[:, ::-1])[o | o[:, ::-1]].mean())


def search(hires, k, W, H, symmetric=False, **kw):
    """Try sub-pixel offsets; score = mandatory layers present, symmetry, few isolated pixels."""
    steps = sorted({0, k // 4, k // 2, 3 * k // 4})
    mand = kw.get("mandatory") or [False] * len(hires)
    best = None
    for ox in steps:
        for oy in steps:
            out, own, info = reduce(hires, k, W, H, offset=(ox, oy), **kw)
            comp = np.zeros((H, W), np.int32)
            for b in out:
                comp[b > 0] = b[b > 0]
            score = 10 * sum(1 for i, mnd in enumerate(mand) if mnd and i in info["present"])
            score += 5 * mirror_score(comp) if symmetric else 0
            score -= 0.2 * isolated_count(comp)
            if best is None or score > best[0] + 1e-9:
                best = (score, out, own, info)
    return best[1], best[2], best[3]


def downscale_roles(hires, k, W, H, offset=(0, 0)):
    """Single-layer shortcut: dominant role per cell (alpha by coverage)."""
    out, _, _ = reduce([hires], k, W, H, offset=offset)
    return out[0]


def reduce_channel(chan, mat, win, k, W, H, offset=(0, 0), mode="mean"):
    """Reduce one lit channel of a scale-k layer to native size: per cell, the mean (or, for
    labels, the most common value) over the subpixels whose material equals the cell's winning
    material `win` (native). chan: (H*k, W*k) or (H*k, W*k, c); mat: the layer's hires
    material buffer (same ids as the vote). Cells the layer did not win come out 0."""
    ox, oy = offset
    M = _cells(mat, W, H, k, ox, oy, 0)
    sel = (M == win[..., None]) & (win > 0)[..., None]
    cnt = sel.sum(-1)
    chan = np.asarray(chan)
    if chan.ndim == 3:
        return np.stack([reduce_channel(chan[..., c], mat, win, k, W, H, offset, mode)
                         for c in range(chan.shape[-1])], -1)
    C = _cells(chan, W, H, k, ox, oy, 0)
    if mode == "mean":
        return np.where(cnt > 0, (C * sel).sum(-1) / np.maximum(cnt, 1), 0.0)
    best = np.zeros((H, W), chan.dtype)
    bestc = np.zeros((H, W), np.int64)
    for u in np.unique(C[sel]):
        c = ((C == u) & sel).sum(-1)
        take = c > bestc
        best[take] = u
        bestc[take] = c[take]
    return best
