"""sRGB / OKLab conversions, gamut-mapped OKLCH ramps and hardware words (ALG-02)."""
import json
from pathlib import Path
import numpy as np
from .errors import SpecError

ROOT = Path(__file__).resolve().parents[2]
M1 = np.array([[.4122214708,.5363325363,.0514459929],
               [.2119034982,.6806995451,.1073969566],
               [.0883024619,.2817188376,.6299787005]])
M2 = np.array([[.2104542553,.7936177850,-.0040720468],
               [1.9779984951,-2.4285922050,.4505937099],
               [.0259040371,.7827717662,-.8086757660]])


def rgb(value):
    if isinstance(value, str) and len(value) == 7 and value.startswith('#'):
        try:
            return tuple(int(value[i:i+2], 16) for i in (1,3,5))
        except ValueError:
            pass
    if isinstance(value, (list, tuple)) and len(value) == 3 and all(
            type(c) is int and 0 <= c <= 255 for c in value):
        return tuple(value)
    raise SpecError(f"Invalid RGB color: {value!r}")


def hexcolor(value):
    return '#' + ''.join(f'{int(c):02x}' for c in value)


def load(value, base=None):
    if isinstance(value, str):
        path = Path(base or ROOT) / value
        if not path.is_file():
            path = ROOT / 'palettes' / (value + '.json')
        try:
            data = json.loads(path.read_text())
            value = data['colors']
        except (OSError, ValueError, KeyError) as exc:
            raise SpecError(f"Cannot load palette {value}: {exc}") from exc
    if not isinstance(value, list) or not value:
        raise SpecError("palette must be an id or a nonempty RGB list")
    return [rgb(c) for c in value]


def to_oklab(colors):
    srgb = np.asarray(colors, dtype=np.float64) / 255
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb+.055)/1.055)**2.4)
    return np.cbrt(linear @ M1.T) @ M2.T


def _linear_from_lab(lab):
    return (np.asarray(lab) @ np.linalg.inv(M2).T)**3 @ np.linalg.inv(M1).T


def from_oklab(lab):
    linear = np.clip(_linear_from_lab(lab), 0, 1)
    srgb = np.where(linear <= .0031308, linear*12.92,
                    1.055*np.maximum(linear, 0)**(1/2.4)-.055)
    return np.floor(srgb*255+.5).astype(np.uint8)


def nearest(colors, fixed):
    """Stable ties choose the earliest palette entry; chunked to bound memory."""
    values = np.atleast_2d(to_oklab(colors)); target = to_oklab(fixed)
    result = []
    for chunk in np.array_split(values, max(1, (len(values)+255)//256)):
        result.extend(np.argmin(np.sum((chunk[:, None]-target[None])**2, axis=2), axis=1))
    return np.array(result, dtype=int)


def ramp(start, end, steps=4, hue_shift=0., chroma_curve=0., space='oklch'):
    if type(steps) is not int or not 2 <= steps <= 256 or space not in ('oklab','oklch'):
        raise SpecError('ramp needs 2..256 steps and space oklab/oklch')
    ends = to_oklab([rgb(start), rgb(end)]); result = []
    ca, cb = np.linalg.norm(ends[:,1:], axis=1)
    ha, hb = np.arctan2(ends[:,2], ends[:,1])
    delta = (hb-ha+np.pi) % (2*np.pi)-np.pi
    for t in np.linspace(0,1,steps):
        lab = ends[0]*(1-t)+ends[1]*t
        if space == 'oklch':
            h = ha+delta*t+np.deg2rad(hue_shift)*np.sin(np.pi*t)
            c = max(0., ca*(1-t)+cb*t+chroma_curve*np.sin(np.pi*t))
            lab[1:] = [c*np.cos(h), c*np.sin(h)]
        # Preserve L/hue, reduce chroma to sRGB gamut instead of RGB clipping.
        for _ in range(64):
            linear = _linear_from_lab(lab)
            if np.min(linear) >= -1e-7 and np.max(linear) <= 1+1e-7:
                break
            lab[1:] *= .94
        result.append(hexcolor(from_oklab(lab)))
    return result


def quantize_rgb(colors, bits):
    levels = 2**bits-1
    codes = np.floor(np.asarray(colors)*levels/255+.5).astype(int)
    return np.floor(codes*255/levels+.5).astype(np.uint8)


def pack(color, system):
    r,g,b = rgb(color)
    if system in ('snes','gameboy-color'):
        r,g,b = [int(v*31/255+.5) for v in (r,g,b)]
        return r | g<<5 | b<<10
    if system in ('mega-drive','pc-engine'):
        r,g,b = [int(v*7/255+.5) for v in (r,g,b)]
        return (r<<1 | g<<5 | b<<9) if system == 'mega-drive' else (g<<6 | r<<3 | b)
    if system in ('master-system','ega'):
        r,g,b = [int(v*3/255+.5) for v in (r,g,b)]
        if system == 'master-system':
            return r | g<<2 | b<<4
        return (r&1)<<5 | (g&1)<<4 | (b&1)<<3 | (r>>1)<<2 | (g>>1)<<1 | b>>1
    raise SpecError(f'Unsupported hardware encoding: {system}')


def export(colors, path):
    path = Path(path); colors = [rgb(c) for c in colors]
    if path.suffix == '.hex':
        data = '\n'.join(hexcolor(c)[1:] for c in colors)+'\n'
    elif path.suffix == '.gpl':
        data = 'GIMP Palette\nName: pixel-art\nColumns: 8\n#\n'+''.join(
            f'{r} {g} {b}\tcolor-{i}\n' for i,(r,g,b) in enumerate(colors))
    elif path.suffix == '.pal':
        data = 'JASC-PAL\n0100\n'+str(len(colors))+'\n'+''.join(
            f'{r} {g} {b}\n' for r,g,b in colors)
    else:
        raise SpecError('Palette output must be .hex, .gpl or JASC .pal')
    path.write_text(data)


def read_text(path):
    path = Path(path); lines = path.read_text().splitlines()
    if path.suffix == '.hex':
        return [rgb('#'+s.strip().lstrip('#')) for s in lines if s.strip()]
    if lines[:2] == ['JASC-PAL','0100']:
        count = int(lines[2]); colors = [rgb(list(map(int,s.split()))) for s in lines[3:]]
        if count != len(colors): raise SpecError('JASC-PAL count mismatch')
        return colors
    if lines and lines[0] == 'GIMP Palette':
        return [rgb(list(map(int,s.split()[:3]))) for s in lines[1:]
                if s.strip() and s.lstrip()[0].isdigit()]
    raise SpecError('Unknown palette text format')
