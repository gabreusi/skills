"""OKLab / OKLCh conversions (vectorised) and hex helpers."""
import numpy as np


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def rgb2hex(c):
    c = np.clip(np.round(np.asarray(c, dtype=np.float64)), 0, 255).astype(int)
    return "#%02x%02x%02x" % tuple(c[:3])


def _lin(c):
    c = np.asarray(c, dtype=np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _gam(c):
    c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(np.clip(c, 0, None), 1 / 2.4) - 0.055)
    return c * 255.0


def srgb_to_oklab(rgb):
    c = _lin(rgb)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], axis=-1)


def oklab_to_linear(lab):
    lab = np.asarray(lab, dtype=np.float64)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                     -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                     -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], axis=-1)


def oklab_to_srgb(lab):
    return np.clip(_gam(oklab_to_linear(lab)), 0, 255)


def oklch_to_srgb(L, C, h_deg):
    """sRGB for (L, C, h); chroma is reduced until the colour fits the gamut, L is kept."""
    hr = np.radians(h_deg)
    c = float(C)
    for _ in range(40):
        lin = oklab_to_linear([L, c * np.cos(hr), c * np.sin(hr)])
        if np.all(lin >= -1e-4) and np.all(lin <= 1 + 1e-4):
            break
        c *= 0.9
    return np.clip(_gam(np.clip(lin, 0, 1)), 0, 255)


def lightness(rgb):
    """OKLab L of an (..., 3) sRGB array."""
    return srgb_to_oklab(rgb)[..., 0]
