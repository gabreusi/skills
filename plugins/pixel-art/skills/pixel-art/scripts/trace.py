#!/usr/bin/env python3
"""trace.py: the reference-trace method, step by step, each step writing PNGs to look at.

  prep IMG --out DIR [--crop x,y,w,h] [--mask border|alpha|poly] [--poly "x,y x,y ..."]
           [--tol 0.08] [--bands 4] [--parts 3]
      crop, mask, value bands (and material parts) of a reference -> DIR/trace.npz + PNGs.
      grid.png shows the crop with rulers: read key points and polygon vertices from it.
  fit DIR --height H [--k 8]
      the bands rebuilt at the target height (1x, 8x grid) and the target-size mask (fit-mask.png).
  mannequin --pose pose.json --height 80 --heads 6.5 --size 96x96 --anchor 48,92 [--view side]
           [--k 6] --out DIR
      renders the code mannequin as a licence-free reference (ref.png grey, ref-1x.png reduced,
      joints.png overlay, keys.json in target pixels). Pose keys: see pixkit/mannequin.py.
  score OUT_MASK REF_MASK
      silhouette IoU after aligning bounding boxes (pose drift during cleanup). Aim >= 0.75.

In make.py use the API: pixkit.trace (load_npz, fit, to_roles) and Layer(scale=k) + the raster core.
Store references and everything derived from them in the test folder, never in the repo.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from pixkit import trace  # noqa: E402
from pixkit.imaging import zoom_grid, zoom  # noqa: E402


def save_mask(m, path):
    Image.fromarray((m * 255).astype(np.uint8), "L").save(path)


def save_bands(b, n, path):
    g = np.where(b > 0, 40 + (b - 1) * (200 // max(n - 1, 1)), 0).astype(np.uint8)
    a = (b > 0).astype(np.uint8) * 255
    Image.fromarray(np.stack([g, g, g, a], -1), "RGBA").save(path)


def cmd_prep(a):
    rgb, alpha = trace.load(a.img)
    if a.crop:
        box = tuple(int(v) for v in a.crop.split(","))
        rgb, alpha = trace.crop(rgb, box), trace.crop(alpha, box)
    os.makedirs(a.out, exist_ok=True)
    Image.fromarray(rgb.astype(np.uint8)).save(os.path.join(a.out, "crop.png"))
    every = max(8, (max(rgb.shape[:2]) // 16) // 8 * 8)
    z = max(1, min(8, 800 // max(rgb.shape[:2])))
    zoom_grid(Image.fromarray(rgb.astype(np.uint8)), z, every).save(os.path.join(a.out, "grid.png"))
    if a.mask == "alpha":
        m = trace.mask_alpha(alpha)
    elif a.mask == "poly":
        pts = [tuple(float(v) for v in p.split(",")) for p in a.poly.split()]
        m = trace.mask_polygon(rgb.shape[:2], pts)
    else:
        m = trace.mask_border(rgb, a.tol)
    save_mask(m, os.path.join(a.out, "mask.png"))
    b, edges = trace.bands(rgb, m, a.bands, smooth=a.smooth)
    save_bands(b, a.bands, os.path.join(a.out, "bands.png"))
    parts = np.zeros_like(b)
    if a.parts:
        parts, _ = trace.parts(rgb, m, a.parts)
        pal = np.array([[0, 0, 0, 0], [230, 90, 70, 255], [70, 140, 230, 255], [90, 200, 110, 255],
                        [220, 200, 60, 255], [180, 90, 200, 255], [240, 240, 240, 255]], np.uint8)
        Image.fromarray(pal[np.clip(parts, 0, 6)], "RGBA").save(os.path.join(a.out, "parts.png"))
    np.savez_compressed(os.path.join(a.out, "trace.npz"), mask=m, bands=b, parts=parts, edges=np.array(edges))
    ys, xs = np.nonzero(m)
    print(f"prep: {rgb.shape[1]}x{rgb.shape[0]} crop, subject bbox {xs.min()},{ys.min()},{xs.max()-xs.min()+1},{ys.max()-ys.min()+1}, "
          f"{a.bands} bands at L {', '.join(f'{e:.2f}' for e in edges)}; files in {a.out}")


def cmd_fit(a):
    d = np.load(os.path.join(a.dir, "trace.npz"))
    m, b = d["mask"], d["bands"]
    ys, xs = np.nonzero(m)
    b = b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    hi = trace.fit(b, a.height, a.k)
    W, H = hi.shape[1] // a.k, hi.shape[0] // a.k
    hi = hi[:H * a.k, :W * a.k]
    from pixkit import raster
    out = raster.downscale_roles(hi, a.k, W, H)
    n = int(b.max())
    save_bands(out, n, os.path.join(a.dir, "fit-1x.png"))
    zoom_grid(Image.open(os.path.join(a.dir, "fit-1x.png")), 8).save(os.path.join(a.dir, "fit-8x.png"))
    save_mask(out > 0, os.path.join(a.dir, "fit-mask.png"))
    np.save(os.path.join(a.dir, f"fit-h{a.height}-k{a.k}.npy"), hi)
    print(f"fit: {W}x{H} at 1x (k={a.k}); fit-1x.png, fit-8x.png, fit-mask.png, fit-h{a.height}-k{a.k}.npy (hi-res bands for make.py)")


def cmd_mannequin(a):
    from pixkit.mannequin import Mannequin
    from pixkit.roles import Roles
    from pixkit import raster
    pose = json.load(open(a.pose)) if os.path.exists(a.pose) else json.loads(a.pose)
    W, H = (int(v) for v in a.size.split("x"))
    ax, ay = (float(v) for v in a.anchor.split(","))
    man = Mannequin(a.height, a.heads, a.build)
    sc, J = man.scene(pose)
    light = tuple(float(v) for v in a.light.split(","))
    res = sc.render(W, H, k=a.k, view=a.view, anchor=(ax, ay), light=light)
    os.makedirs(a.out, exist_ok=True)
    g = np.where(res.mask(), np.clip(res.lam * 255, 0, 255), 0).astype(np.uint8)
    Image.fromarray(np.stack([g, g, g, res.mask().astype(np.uint8) * 255], -1), "RGBA").save(os.path.join(a.out, "ref.png"))
    r = Roles(); ids = r.ramp("v", [0.25, 0.45, 0.65, 0.85])
    hi = res.to_roles({m: ids for m in res.mats})
    out = raster.downscale_roles(hi, a.k, W, H)
    t = r.table("value")
    im = Image.fromarray(t[out], "RGBA")
    im.save(os.path.join(a.out, "ref-1x.png"))
    keys = Mannequin.project(J, a.view, (ax, ay))
    big = zoom(im, 8).convert("RGBA")
    d = ImageDraw.Draw(big)
    for name, (x, y) in keys.items():
        d.ellipse([x * 8 - 3, y * 8 - 3, x * 8 + 3, y * 8 + 3], fill=(255, 60, 60, 255))
        d.text((x * 8 + 4, y * 8 - 4), name, fill=(255, 220, 80, 255))
    big.save(os.path.join(a.out, "joints.png"))
    zoom_grid(im, 8).save(os.path.join(a.out, "ref-8x.png"))
    json.dump(keys, open(os.path.join(a.out, "keys.json"), "w"), indent=1)
    print(f"mannequin: {W}x{H}, height {a.height}px, {a.heads} heads, view {a.view}; ref.png ref-1x.png ref-8x.png joints.png keys.json in {a.out}")


def cmd_score(a):
    A = np.asarray(Image.open(a.out_mask).convert("L")) > 127
    B = np.asarray(Image.open(a.ref_mask).convert("L")) > 127

    def tight(m):
        ys, xs = np.nonzero(m)
        return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    A, B = tight(A), tight(B)
    H, W = max(A.shape[0], B.shape[0]), max(A.shape[1], B.shape[1])
    pa = np.zeros((H, W), bool); pa[:A.shape[0], :A.shape[1]] = A
    pb = np.zeros((H, W), bool); pb[H - B.shape[0]:, :B.shape[1]] = B     # align feet (bottom-left)
    pa2 = np.zeros((H, W), bool); pa2[H - A.shape[0]:, :A.shape[1]] = A
    s = trace.iou(pa2, pb)
    print(f"score: silhouette IoU {s:.2f} (sizes {A.shape[1]}x{A.shape[0]} vs {B.shape[1]}x{B.shape[0]}); below 0.75 = pose drift")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep"); p.add_argument("img"); p.add_argument("--out", required=True)
    p.add_argument("--crop"); p.add_argument("--mask", default="border", choices=["border", "alpha", "poly"])
    p.add_argument("--poly"); p.add_argument("--tol", type=float, default=0.08)
    p.add_argument("--bands", type=int, default=4); p.add_argument("--parts", type=int, default=0)
    p.add_argument("--smooth", type=int, default=1)
    f = sub.add_parser("fit"); f.add_argument("dir"); f.add_argument("--height", type=int, required=True)
    f.add_argument("--k", type=int, default=8)
    m = sub.add_parser("mannequin"); m.add_argument("--pose", required=True); m.add_argument("--height", type=float, required=True)
    m.add_argument("--heads", type=float, default=6.5); m.add_argument("--build", type=float, default=1.0)
    m.add_argument("--size", required=True); m.add_argument("--anchor", required=True)
    m.add_argument("--view", default="side"); m.add_argument("--k", type=int, default=6)
    m.add_argument("--light", default="-1,1,0.7"); m.add_argument("--out", required=True)
    s = sub.add_parser("score"); s.add_argument("out_mask"); s.add_argument("ref_mask")
    a = ap.parse_args(argv)
    {"prep": cmd_prep, "fit": cmd_fit, "mannequin": cmd_mannequin, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
