"""Export a piece: 1x and zoomed PNGs, values, silhouette, per-layer views, manifest for check.py."""
import json
import os
import numpy as np
from PIL import Image
from .imaging import zoom, zoom_grid, contact, onion, save_gif, on_checker


def to_image(comp, table):
    return Image.fromarray(table[comp], "RGBA")


def export_piece(piece, outdir, z=4, maps=False, convention="gl"):
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(os.path.join(outdir, "layers"), exist_ok=True)
    n = piece.name
    color = piece.roles.table("color")
    value = piece.roles.table("value")
    files = []
    frames_c, frames_v = [], []
    owners = []
    for f in range(piece.frames):
        comp, owner = piece.compose(f)
        frames_c.append(to_image(comp, color))
        frames_v.append(to_image(comp, value))
        owners.append(owner)
        if f == 0:
            comp0 = comp

    def save(im, name):
        p = os.path.join(outdir, name)
        im.save(p)
        files.append(name)
        return p

    save(frames_c[0], f"{n}-1x.png")
    save(zoom(frames_c[0], z), f"{n}-{z}x.png")
    save(zoom_grid(frames_c[0], 8), f"{n}-8x-grid.png")
    save(zoom(frames_v[0], z), f"{n}-values-{z}x.png")
    sil = Image.fromarray(np.where(comp0 > 0, 0, 255).astype(np.uint8), "L")
    if piece.background is None:
        save(zoom(sil, z), f"{n}-silhouette-{z}x.png")
    if piece.frames > 1:
        W, H = piece.W, piece.H
        strip = Image.new("RGBA", (W * piece.frames, H))
        for i, fr in enumerate(frames_c):
            strip.paste(fr, (i * W, 0))
            fr.save(os.path.join(outdir, f"{n}-f{i}-1x.png"))
            # which layer shows each pixel of this frame (export.py: the layers of the Aseprite file)
            Image.fromarray((owners[i] + 1).astype(np.uint8), "L").save(os.path.join(outdir, f"{n}-f{i}-owner.png"))
        save(strip, f"{n}-sheet-1x.png")
        save(contact(frames_c, z), f"{n}-contact-{z}x.png")
        save(contact(frames_v, z), f"{n}-contact-values-{z}x.png")
        save(onion(frames_c, z), f"{n}-onion-{z}x.png")
        save_gif(frames_c, piece.durations, os.path.join(outdir, f"{n}.gif"), z)
        files.append(f"{n}.gif")
    # per-layer masks and views (frame 0) for check.py and for looking at one element alone
    layers = []
    order = sorted(range(len(piece.layers)), key=lambda i: piece.layers[i].z)
    for i in order:
        L = piece.layers[i]
        b = piece._native[0][L.name]
        m = b > 0
        Image.fromarray((m * 255).astype(np.uint8), "L").save(os.path.join(outdir, "layers", f"{L.name}-mask.png"))
        zoom(to_image(b, color), z).save(os.path.join(outdir, "layers", f"{L.name}-{z}x.png"))
        ys, xs = np.nonzero(m)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)] if m.any() else None
        layers.append({"index": i, "name": L.name, "z": L.z, "method": L.method, "source": L.source,
                       "scale": L.scale, "tags": sorted(L.tags), "mask": f"layers/{L.name}-mask.png",
                       "bbox": bbox, "pixels": int(m.sum()), "lit": bool(getattr(L, "lit", False))})
    Image.fromarray((owners[0] + 1).astype(np.uint8), "L").save(os.path.join(outdir, f"{n}-owner.png"))
    np.save(os.path.join(outdir, f"{n}-roles.npy"), comp0)
    used = sorted(set(int(v) for v in np.unique(comp0) if v > 0))
    manifest = {
        "name": n, "size": [piece.W, piece.H], "frames": piece.frames, "durations": piece.durations,
        "image": f"{n}-1x.png", "owner": f"{n}-owner.png", "roles_buffer": f"{n}-roles.npy",
        "background": piece.background, "kind": piece.kind, "near_ok": piece.near_ok, "layers": layers, "override_owner": len(piece.layers) + 1,
        "roles": piece.roles.to_json(), "roles_used": used, "colors_used": len(used),
        "overrides": len(piece.overrides), "raster_offsets": {k: list(v) for k, v in piece.offsets.items()},
        "methods": sorted({L.method for L in piece.layers}),
        "light": piece.light.describe() if getattr(piece, "light", None) is not None else None,
        "files": files,
    }
    if maps:
        nm, em = piece.maps(0, convention)
        save(Image.fromarray(nm, "RGBA"), f"{n}_n.png")
        if (em > 0).any():
            save(Image.fromarray(np.round(np.clip(em, 0, 1) * 255).astype(np.uint8), "L"), f"{n}_e.png")
        manifest["maps"] = {"normal": f"{n}_n.png", "convention": convention,
                            "emission": f"{n}_e.png" if (em > 0).any() else None}
        manifest["files"] = files
    with open(os.path.join(outdir, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    return manifest
