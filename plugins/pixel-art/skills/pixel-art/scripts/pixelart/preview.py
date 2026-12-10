"""Review previews: integer nearest-neighbour only (FUN-08). Previews are never deliverables."""
import numpy as np
from PIL import Image, ImageDraw

from . import palette as pal, render

LIGHT_BG, DARK_BG = (236, 236, 228), (24, 24, 32)


def scale(image, k, ky=None):
    ky = ky or k
    return image.resize((image.width * k, image.height * ky), Image.NEAREST)


def checker(w, h, cell=4, a=(200, 200, 200), b=(160, 160, 160)):
    yy, xx = np.indices((h, w))
    arr = np.where((((xx // cell) + (yy // cell)) % 2)[..., None] == 0, a, b).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def on(bg, image):
    base = (checker(image.width, image.height) if bg == "checker"
            else Image.new("RGB", image.size, tuple(bg)))
    base.paste(image, (0, 0), image)
    return base


def grid(image, k, color=(0, 0, 0, 60)):
    out = image.convert("RGBA")
    over = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for x in range(0, out.width, k):
        d.line([(x, 0), (x, out.height)], fill=color)
    for y in range(0, out.height, k):
        d.line([(0, y), (out.width, y)], fill=color)
    return Image.alpha_composite(out, over)


def strip(colors, used, cell=12):
    img = Image.new("RGB", (cell * len(colors), cell + 4), (40, 40, 40))
    d = ImageDraw.Draw(img)
    for i, c in enumerate(colors):
        d.rectangle([i * cell, 0, (i + 1) * cell - 1, cell - 1], fill=tuple(c))
        if i in used:
            d.rectangle([i * cell, cell + 1, (i + 1) * cell - 1, cell + 3], fill=(255, 255, 255))
    return img


def build(asset, max_width=1600):
    """One review board: 1x/4x/8x, grid, light/dark/game backgrounds, palette, contact sheet."""
    s = asset.spec
    colors = asset.colors
    first = render.to_image(asset.frames[0], colors, "RGBA")
    w, h = first.size
    big = max(1, min(8, 512 // max(w, h)))
    mid = max(1, min(4, big))
    game = pal.rgb(s.get("background", "#202830"))
    panels = [("1x", on("checker", first)), (f"{mid}x", on("checker", scale(first, mid))),
              (f"{big}x grid", grid(on("checker", scale(first, big)), big))]
    panels += [(name, on(bg, scale(first, mid))) for name, bg in (("light", LIGHT_BG), ("dark", DARK_BG), ("game", game))]
    aspect = s.get("_profile", {}).get("pixel_aspect", {}).get("value")
    if aspect and aspect != [1, 1] and max(aspect) <= 64:
        ax, ay = aspect
        panels.append((f"PAR {ax}:{ay}", on("checker", scale(first, ax, ay)) if max(w * ax, h * ay) <= 1024
                       else on("checker", first)))
    used = set()
    for fr in asset.frames:
        used |= set(np.unique(fr.indices[fr.mask]).tolist())
    rows = [_row(panels)]
    rows.append(strip(colors, used))
    if len(asset.frames) > 1:
        cells = [(f"{i}:{fr.duration}ms", on("checker", scale(render.to_image(fr, colors, "RGBA"), mid)))
                 for i, fr in enumerate(asset.frames[:24])]
        per = max(1, max_width // (w * mid + 8))
        for k in range(0, len(cells), per):
            rows.append(_row(cells[k:k + per]))
    width = max(r.width for r in rows)
    out = Image.new("RGB", (width + 8, sum(r.height + 6 for r in rows) + 4), (52, 52, 60))
    y = 4
    for r in rows:
        out.paste(r, (4, y))
        y += r.height + 6
    return out


def _row(panels):
    gap, label_h = 8, 12
    width = sum(p.width for _, p in panels) + gap * (len(panels) - 1)
    height = max(p.height for _, p in panels) + label_h
    row = Image.new("RGB", (width, height), (52, 52, 60))
    d = ImageDraw.Draw(row)
    x = 0
    for label, p in panels:
        d.text((x, 0), label, fill=(230, 230, 230))
        row.paste(p, (x, label_h))
        x += p.width + gap
    return row


def tiled(image, nx=3, ny=3):
    out = Image.new("RGBA", (image.width * nx, image.height * ny))
    for j in range(ny):
        for i in range(nx):
            out.paste(image, (i * image.width, j * image.height))
    return out


def light_map(asset, k=8):
    """Debug view of frame 0: light level before quantization (black 0 -> white >=1) beside the
    final sprite, both on an 8x grid. Lets you see where `bias`, heightmap steps and volume
    bounds land before the ramp swallows the difference. None for kinds without light levels."""
    fr = asset.frames[0] if asset.frames else None
    if fr is None or fr.levels is None:
        return None
    level = (np.clip(fr.levels, 0, 1) * 255).astype(np.uint8)
    gray = np.stack([level] * 3 + [np.where(fr.mask, 255, 0).astype(np.uint8)], axis=-1)
    left = grid(on("checker", scale(Image.fromarray(gray, "RGBA"), k)), k)
    right = grid(on("checker", scale(render.to_image(fr, asset.colors, "RGBA"), k)), k)
    board = Image.new("RGB", (left.width * 2 + 8, left.height), (40, 40, 40))
    board.paste(left.convert("RGB"), (0, 0))
    board.paste(right.convert("RGB"), (left.width + 8, 0))
    return board
