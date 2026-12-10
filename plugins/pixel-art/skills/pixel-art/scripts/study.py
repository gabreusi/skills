#!/usr/bin/env python3
"""study.py: the measurements a study or a critique of one liked piece starts from.

    python scripts/study.py measure piece.png [more.png ...] [--json OUT]

For each image: the pixel grid (an upscaled image is brought back to 1x exactly, as `refs.py unscale`
does), the subject box and long side, colours before and after the near-duplicate merge
(`consolidate.merge`, the JND of the `near-dup` detector), the ramps (colours grouped by hue, steps,
lightness range and step, hue shift from dark to light), the outline (the contour's colours and how
much darker it is than the inside), the clusters (connected same-colour areas: count, median size,
single pixels) and the value spread. With several images it also prints, per measure, the range over
all of them: a rule a study proposes should hold on every piece it was measured on.

Every number is a property of the piece, not a verdict; the study turns some of them into scoped
rules. It never copies a pixel layout: rules describe techniques and numbers.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pixkit.color import srgb_to_oklab  # noqa: E402
from pixkit.consolidate import merge  # noqa: E402
from refs import find_scale  # noqa: E402

NEUTRAL_C = 0.035        # OKLab chroma under which a colour is grey (its own ramp)
HUE_GAP = 30.0           # degrees between sorted hues that start a new ramp
MIN_RAMP_SHARE = 0.02    # ramps under this share of the subject are listed as minor
N4 = ((0, 1), (1, 0), (0, -1), (-1, 0))


def load_1x(path):
    a = np.asarray(Image.open(path).convert("RGBA"))
    k, ox, oy = find_scale(a)
    if k > 1:
        H, W = a.shape[:2]
        h, w = (H - oy) // k, (W - ox) // k
        blocks = a[oy:oy + h * k, ox:ox + w * k].reshape(h, k, w, k, 4)
        ref = blocks[:, :1, :, :1]
        if np.all(blocks == ref):
            return np.ascontiguousarray(ref[:, 0, :, 0]), k
    return a, 1


def subject_mask(a):
    """Opaque pixels; on an opaque image, everything but the border colour connected to the border."""
    alpha = a[..., 3] > 0
    if not alpha.all():
        return alpha, "alpha"
    H, W = alpha.shape
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    cols, counts = np.unique(border.reshape(-1, 4), axis=0, return_counts=True)
    bg = cols[counts.argmax()]
    same = np.all(a == bg, axis=2)
    seen = np.zeros_like(same)
    q = deque((y, x) for y in range(H) for x in (0, W - 1) if same[y, x])
    q.extend((y, x) for x in range(W) for y in (0, H - 1) if same[y, x])
    for y, x in q:
        seen[y, x] = True
    while q:
        y, x = q.popleft()
        for dy, dx in N4:
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and same[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    return ~seen, "border colour #%02x%02x%02x keyed out" % tuple(bg[:3])


def components(idx, mask):
    """Sizes of 4-connected areas of one colour index inside the mask."""
    H, W = idx.shape
    seen = np.zeros_like(mask)
    sizes = []
    for y0 in range(H):
        for x0 in range(W):
            if not mask[y0, x0] or seen[y0, x0]:
                continue
            c, n = idx[y0, x0], 0
            seen[y0, x0] = True
            q = deque([(y0, x0)])
            while q:
                y, x = q.popleft()
                n += 1
                for dy, dx in N4:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx] and idx[ny, nx] == c:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            sizes.append(n)
    return sizes


def hue_deg(lab):
    return math.degrees(math.atan2(lab[2], lab[1])) % 360


def ramps_of(cols, counts, lab):
    total = counts.sum()
    chroma = np.hypot(lab[:, 1], lab[:, 2])
    groups = []
    neutral = [i for i in range(len(cols)) if chroma[i] < NEUTRAL_C]
    if neutral:
        groups.append(("grey", neutral))
    chrom = sorted((i for i in range(len(cols)) if chroma[i] >= NEUTRAL_C), key=lambda i: hue_deg(lab[i]))
    if chrom:
        hues = [hue_deg(lab[i]) for i in chrom]
        gaps = [(hues[(j + 1) % len(hues)] - hues[j]) % 360 for j in range(len(hues))]
        start = (int(np.argmax(gaps)) + 1) % len(hues) if len(hues) > 1 else 0
        order = chrom[start:] + chrom[:start]
        cur = [order[0]]
        for i in order[1:]:
            if (hue_deg(lab[i]) - hue_deg(lab[cur[-1]])) % 360 > HUE_GAP:
                groups.append(("hue", cur))
                cur = [i]
            else:
                cur.append(i)
        groups.append(("hue", cur))
    out = []
    for kind, g in groups:
        g = sorted(g, key=lambda i: lab[i, 0])
        L = [float(lab[i, 0]) for i in g]
        steps = np.diff(L) if len(L) > 1 else np.array([])
        mid = g[len(g) // 2]
        shift = 0.0
        if kind == "hue" and len(g) > 1:
            shift = ((hue_deg(lab[g[-1]]) - hue_deg(lab[g[0]]) + 180) % 360) - 180
        out.append({
            "hue": "grey" if kind == "grey" else round(hue_deg(lab[mid])),
            "steps": len(g), "share": round(float(counts[g].sum() / total), 3),
            "L": [round(L[0], 2), round(L[-1], 2)],
            "median_step_L": round(float(np.median(steps)), 3) if len(steps) else None,
            "hue_shift_dark_to_light": round(shift),
            "chroma_max": round(float(max(np.hypot(lab[i, 1], lab[i, 2]) for i in g)), 3),
            "colours": ["#%02x%02x%02x" % tuple(cols[i][:3]) for i in g],
        })
    return sorted(out, key=lambda r: -r["share"])


def measure(path):
    a, k = load_1x(path)
    mask, how = subject_mask(a)
    ys, xs = np.nonzero(mask)
    if not len(ys):
        raise SystemExit(f"{path}: no subject pixels")
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = a.copy()
    sub[~mask] = 0
    raw = len(np.unique(sub[mask].reshape(-1, 4), axis=0))
    merged, rep = merge(sub)
    flat = merged.reshape(-1, 4)
    cols, inv, counts = np.unique(flat[mask.ravel()], axis=0, return_inverse=True, return_counts=True)
    idx = np.full(mask.shape, -1, np.int64)
    idx[mask] = inv.ravel()
    lab = srgb_to_oklab(cols[:, :3].astype(float))
    Lpx = lab[idx[mask], 0]
    # outline: subject pixels touching the outside (4-neighbourhood, image border counts as outside)
    pad = np.pad(mask, 1)
    inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    contour = mask & ~inner
    interior = mask & inner
    c_idx, c_n = np.unique(idx[contour], return_counts=True)
    order = np.argsort(-c_n)
    top = [{"colour": "#%02x%02x%02x" % tuple(cols[c_idx[i]][:3]), "share": round(float(c_n[i] / c_n.sum()), 2),
            "L": round(float(lab[c_idx[i], 0]), 2)} for i in order[:3]]
    Lc = float(np.median(lab[idx[contour], 0]))
    Li = float(np.median(lab[idx[interior], 0])) if interior.any() else Lc
    sizes = components(idx, mask)
    single = sum(1 for s in sizes if s == 1)
    Lmin, Lmax = float(Lpx.min()), float(Lpx.max())
    dark_share = float((lab[idx[contour], 0] <= Lmin + 0.2 * (Lmax - Lmin)).mean())
    top_band = Lmin + 0.9 * (Lmax - Lmin)
    # light direction: lightness of the interior's left vs right half and top vs bottom half
    yi, xi = np.nonzero(interior)
    light = {}
    if len(yi) > 8:
        Li_px = lab[idx[yi, xi], 0]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        light = {"left_minus_right_L": round(float(Li_px[xi < cx].mean() - Li_px[xi >= cx].mean()), 3),
                 "top_minus_bottom_L": round(float(Li_px[yi < cy].mean() - Li_px[yi >= cy].mean()), 3)}
    return {
        "image": str(path), "grid": f"block {k}, brought to 1x" if k > 1 else "1x",
        "canvas": [int(a.shape[1]), int(a.shape[0])], "subject": {"box": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)],
                                                               "long_side": int(max(x1 - x0, y1 - y0)),
                                                               "pixels": int(mask.sum()), "found_by": how},
        "colours": {"raw": raw, "after_jnd_merge": rep["after"], "pixels_changed_by_merge": rep["pixels_changed"]},
        "ramps": ramps_of(cols, counts, lab),
        "outline": {"contour_pixels": int(contour.sum()), "top_colours": top,
                    "contour_minus_interior_L": round(Lc - Li, 3),
                    "contour_in_darkest_fifth": round(dark_share, 2),
                    "dark_outline": bool(dark_share >= 0.6 and Lc - Li <= -0.15)},
        "clusters": {"count": len(sizes), "median_size": float(np.median(sizes)),
                     "single_pixels": single, "single_per_100px": round(100 * single / mask.sum(), 1)},
        "value": {"L_range": [round(Lmin, 2), round(Lmax, 2)],
                  "share_in_top_tenth_of_range": round(float((Lpx >= top_band).mean()), 3), **light},
    }


def summary(m):
    s, c, o, cl, v = m["subject"], m["colours"], m["outline"], m["clusters"], m["value"]
    lines = [f"== {m['image']}",
             f"grid {m['grid']}; canvas {m['canvas'][0]}x{m['canvas'][1]}; subject {s['box'][2]}x{s['box'][3]} "
             f"(long side {s['long_side']}, {s['pixels']} px, {s['found_by']})",
             f"colours {c['raw']} raw, {c['after_jnd_merge']} after the JND merge ({c['pixels_changed_by_merge']} px changed)",
             "ramps (share, steps, L dark..light, median L step, hue shift dark->light, max chroma):"]
    for r in m["ramps"]:
        minor = "" if r["share"] >= MIN_RAMP_SHARE else "  (minor)"
        lines.append(f"  hue {r['hue']}: {r['share']:.0%}, {r['steps']} steps, L {r['L'][0]}..{r['L'][1]}, "
                     f"step {r['median_step_L']}, shift {r['hue_shift_dark_to_light']:+d} deg, C {r['chroma_max']}{minor}")
    tops = ", ".join(f"{t['colour']} {t['share']:.0%} (L {t['L']})" for t in o["top_colours"])
    lines.append(f"outline: {o['contour_pixels']} contour px; {tops}; contour - interior L {o['contour_minus_interior_L']:+}; "
                 f"{o['contour_in_darkest_fifth']:.0%} of the contour in the darkest fifth of L"
                 + ("; a dark outline" if o["dark_outline"] else "; no dark outline"))
    lines.append(f"clusters: {cl['count']}, median {cl['median_size']} px, {cl['single_pixels']} single pixels "
                 f"({cl['single_per_100px']} per 100 subject px)")
    lv = f"value: L {v['L_range'][0]}..{v['L_range'][1]}, {v['share_in_top_tenth_of_range']:.1%} in the top tenth"
    if "left_minus_right_L" in v:
        lv += f"; interior left-right {v['left_minus_right_L']:+}, top-bottom {v['top_minus_bottom_L']:+}"
    lines.append(lv)
    return "\n".join(lines)


def common(ms):
    """Per measure, the range over all pieces (what a rule measured on all of them may claim)."""
    def rng(vals):
        return f"{min(vals)}..{max(vals)}" if min(vals) != max(vals) else f"{min(vals)}"
    main = [max(m["ramps"], key=lambda r: r["share"]) for m in ms]
    return "\n".join([
        f"== all {len(ms)} pieces (ranges)",
        f"subject long side {rng([m['subject']['long_side'] for m in ms])}; colours after merge "
        f"{rng([m['colours']['after_jnd_merge'] for m in ms])}",
        f"largest ramp steps {rng([r['steps'] for r in main])}; its median L step "
        f"{rng([r['median_step_L'] or 0 for r in main])}; its hue shift {rng([r['hue_shift_dark_to_light'] for r in main])} deg",
        f"dark outline on {sum(m['outline']['dark_outline'] for m in ms)} of {len(ms)}; contour - interior L "
        f"{rng([m['outline']['contour_minus_interior_L'] for m in ms])}",
        f"single pixels per 100 px {rng([m['clusters']['single_per_100px'] for m in ms])}; median cluster "
        f"{rng([m['clusters']['median_size'] for m in ms])} px",
    ])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("images", nargs="+")
    m.add_argument("--json", help="also write every measure to this JSON file")
    a = ap.parse_args(argv)
    ms = [measure(p) for p in a.images]
    for x in ms:
        print(summary(x))
    if len(ms) > 1:
        print(common(ms))
    if a.json:
        Path(a.json).write_text(json.dumps(ms if len(ms) > 1 else ms[0], indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
