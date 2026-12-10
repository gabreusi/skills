"""Viewing helpers: nearest zoom, pixel grid with coordinate rulers, contact sheets, GIF."""
import numpy as np
from PIL import Image, ImageDraw

CHECK = ((58, 58, 64), (72, 72, 80))


def on_checker(im, cell=8):
    im = im.convert("RGBA")
    W, H = im.size
    bg = Image.new("RGBA", (W, H))
    px = np.zeros((H, W, 4), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    m = ((yy // cell + xx // cell) % 2).astype(bool)
    px[...] = (*CHECK[0], 255)
    px[m] = (*CHECK[1], 255)
    bg = Image.fromarray(px, "RGBA")
    bg.alpha_composite(im)
    return bg


def zoom(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def zoom_grid(im, z=8, every=8, crop=None, ruler=True):
    """Zoomed copy with a 1-px grid, a stronger line every `every` pixels and coordinate rulers.

    crop = (x, y, w, h) in source pixels; rulers keep the source coordinates.
    """
    x0 = y0 = 0
    if crop:
        x0, y0, w, h = crop
        im = im.crop((x0, y0, x0 + w, y0 + h))
    big = on_checker(zoom(im.convert("RGBA"), z), cell=z)
    W, H = big.size
    pad = 22 if ruler else 0
    canvas = Image.new("RGBA", (W + pad, H + pad), (30, 30, 34, 255))
    canvas.paste(big, (pad, pad))
    d = ImageDraw.Draw(canvas)
    if z >= 4:
        for i in range(im.width + 1):
            strong = (x0 + i) % every == 0
            d.line([(pad + i * z, pad), (pad + i * z, pad + H)], fill=(255, 60, 60, 200) if strong else (0, 0, 0, 70))
        for j in range(im.height + 1):
            strong = (y0 + j) % every == 0
            d.line([(pad, pad + j * z), (pad + W, pad + j * z)], fill=(255, 60, 60, 200) if strong else (0, 0, 0, 70))
    if ruler:
        for i in range(im.width):
            if (x0 + i) % every == 0:
                d.text((pad + i * z + 1, 4), str(x0 + i), fill=(230, 230, 230, 255))
        for j in range(im.height):
            if (y0 + j) % every == 0:
                d.text((1, pad + j * z + 1), str(y0 + j), fill=(230, 230, 230, 255))
    return canvas


def contact(frames, z=4, pad=4, bg=(40, 40, 46, 255), labels=True):
    w, h = frames[0].size
    sheet = Image.new("RGBA", (len(frames) * (w * z + pad) + pad, h * z + 2 * pad + (12 if labels else 0)), bg)
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(frames):
        x = pad + i * (w * z + pad)
        sheet.alpha_composite(on_checker(zoom(f, z), z), (x, pad))
        if labels:
            d.text((x, h * z + pad + 1), f"f{i}", fill=(220, 220, 220, 255))
    return sheet


def onion(frames, z=4):
    """All frames overlaid at 1/n opacity, to see drift of feet and pivot."""
    w, h = frames[0].size
    acc = np.zeros((h, w, 4), np.float64)
    for f in frames:
        acc += np.asarray(f.convert("RGBA"), np.float64) / len(frames)
    return on_checker(zoom(Image.fromarray(acc.astype(np.uint8), "RGBA"), z), z)


def save_gif(frames, durations, path, z=4):
    big = [on_checker(zoom(f, z), z).convert("RGB") for f in frames]
    big[0].save(path, save_all=True, append_images=big[1:], duration=durations, loop=0, disposal=2)


def sheet(images, labels=None, z=4, cols=6, pad=6, bg=(40, 40, 46, 255)):
    """A labelled contact sheet of candidates (seeds, variants) at one zoom, so the best one is
    picked by eye instead of accepting the first. images: PIL images or RGBA arrays."""
    ims = [Image.fromarray(np.asarray(i, np.uint8)) if not isinstance(i, Image.Image) else i for i in images]
    labels = [str(i) for i in range(len(ims))] if labels is None else [str(l) for l in labels]
    w = max(i.width for i in ims) * z
    h = max(i.height for i in ims) * z
    cols = max(1, min(cols, len(ims)))
    rows = (len(ims) + cols - 1) // cols
    out = Image.new("RGBA", (cols * (w + pad) + pad, rows * (h + pad + 12) + pad), bg)
    d = ImageDraw.Draw(out)
    for k, (im, lab) in enumerate(zip(ims, labels)):
        x = pad + (k % cols) * (w + pad)
        y = pad + (k // cols) * (h + pad + 12)
        out.alpha_composite(on_checker(zoom(im.convert("RGBA"), z), z), (x, y + 12))
        d.text((x, y), lab, fill=(230, 230, 230, 255))
    return out
