# Styles and platforms (parametric-spec method)

Each style has a profile in `styles/<id>.json`, read by `pxl.py validate`. "8-bit" and "16-bit" are
eras, not specifications: pick a profile.

- `mode: inspired` (default): look, palette and colour budget; memory and scanline limits do not apply.
  Too many colours is WARN ALG-10. The palette is free: `style: nes` with `palette: db16` passes without
  a warning (it is "inspired"); for the console's colours, use the profile's palette.
- `mode: strict`: the hardware's real limits become ERRORs (VAL-03..08, VAL-14). Sprites need
  `hardware.sprites` (OBJ units) and `hardware.palettes` (banks); for `tile`/`background` the `hardware`
  block is ignored and the profile's tile and attribute grid applies.
- Unverified data is listed under `unverified` in the profile. A profile without `strict.supported`
  refuses `mode: strict`.

## Contents
NES · Game Boy · Game Boy Color · Master System · SNES · Mega Drive · PC Engine · PICO-8 · Atari 2600 ·
ZX Spectrum · C64 · MSX · CGA/EGA · 1-bit · modern

---
**NES** (`nes`, palette `nes`, 256x240, PAR 8:7). Look: a visible 8x8 grid, black outline, 2-3-tone
shading, saturated colours. Strict: OBJ 8x8 or 8x16 (one global size), **3 colours + transparent per
OBJ**, 4 sprite banks, 8 OBJ per scanline, 64 in all; background 4 colours per tile, 16x16 attribute
(HW-NES-01..05). Common mistakes: a 4th colour inside an OBJ, a long gradient, a colour outside the
2C02 table. Not modelled: overlapping OBJ to add colours (each pixel counts in every OBJ covering it, so
overlap fails VAL-03/14; split the sprite into non-overlapping OBJ, one bank per part). Transparency
and the backdrop colour do not count toward an OBJ: `hardware.palettes` lists only each bank's 3 opaque
colours. Example: `examples/nes-slime.yaml`.

**Game Boy** (`gameboy`, palette `gameboy-green` or `gameboy`, 160x144). Look: 4 shades, high contrast,
light ground. Strict: OBJ 8x8/8x16, **3 opaque shades per OBJ** (index 0 is transparent), 2 OBJ
palettes, 10 OBJ per line (HW-GB-01..06). Tip: keep one shade for the ground and use the other 3 on the
sprite. Example: `examples/gameboy-mushroom.yaml`.

**Game Boy Color** (`gameboy-color`, RGB555). Strict: 3 colours per OBJ, 8 OBJ palettes and 8
background palettes, an 8x8 background attribute (HW-GB-04).

**Master System** (`master-system`, palette `sms-db32`, RGB222 = 64 colours). Look: lighter and more
saturated than the NES, less outline. Strict: 15 colours per sprite in one bank, 8 per scanline
(HW-SMS-01..05). Example: `examples/sms-bricks.yaml`.

**SNES** (`snes`, palette `snes-db32`, 256x224, RGB555). Look: rich hue-shifted ramps, selout, parallax
layers. Strict (Mode 1, 4bpp): 15 colours + transparent per OBJ, 8 banks, two OBJ sizes per frame (an
8/16 pair), 32 OBJ and 34 8-px slices per line (HW-SNES-01..05). Examples: `walk-cycle`,
`tileset-grass`, `parallax-hills`.

**Mega Drive** (`mega-drive`, palette `md-db32`, 320x224, RGB333). Look: high contrast, dark saturated
ramps, a sharp dark outline. Strict: 4 shared palettes of 15 colours, sprites of 8 to 32 px in steps of
8, 20 per line (HW-MD-01..05). Pixel aspect not verified. Example: `examples/md-impact.yaml`.

**PC Engine** (`pc-engine`): `inspired` only. Sprites of 16/32 px, 16 palettes of 15 colours
(HW-PCE-*). The scanline limit by width is not modelled.

**PICO-8** (`pico8`, 128x128, 16 fixed colours). Look: sprites from 8x8 to 16x16, short ramps that
cross hues (for example red -> orange -> yellow, HW-P8-05). Strict: the 16 colours only. Example:
`examples/pico8-explosion.yaml`.

**Atari 2600** (`atari2600`, palette `atari2600-ntsc`). Look: 8-px-wide silhouettes, **one colour per
line** (horizontal bands), no shading within a line. Strict: an 8-px-wide unit, 1 colour per line, 2
players per line (HW-ATA-01..05). In the spec, use one material per line to satisfy the rule. Example:
`examples/atari2600-rocket.yaml`.

**ZX Spectrum** (`zx-spectrum`, 256x192). Look: 2 colours (INK/PAPER) per 8x8 cell, shared BRIGHT.
Strict: at most 2 colours per cell; do not mix normal (indices 1-7) and bright (8-14) colours in a cell;
black (0) serves both groups (HW-ZX-01..05). Design the form in 8x8 blocks to avoid attribute clash.
Example: `examples/zx-key.yaml`.

**C64** (`c64`, palette `c64-pepto`, 160x200 logical). A multicolour pixel is double width: draw on the
logical grid; the preview applies PAR 2:1. `inspired` only (HW-C64-*); values from Pepto's colodore
model (checked), no licence stated by the source.

**MSX1** (`msx`, palette `msx1`). Strict: 2 colours per 8x1 segment on every layer (HW-MSX-01).
Monochrome sprites and 4 per line are not modelled (stack sprites in layers for colour).

**CGA / EGA** (`cga`, `ega`). CGA: black, cyan, magenta and white; dithering for extra tones (HW-CGA-*).
EGA: 16 of the 64 RGB222 colours (HW-EGA-*).

**1-bit** (`one-bit`). Two inks; form from silhouette, outline and dither pattern (HW-1BIT-01). Strict:
at most 2 colours. Example: `examples/one-bit-ghost.yaml`.

**Modern** (`modern`, palette `db32`). Free of hardware, but requires a 1x grid, binary alpha and a
closed palette (HW-MOD-01). Starting budget: 24 colours. Example: `examples/potion.yaml`.

## Defaults when the request does not say
The nearest profile in `inspired`; 16x16 for objects and 32x32 for characters; light from the upper
left; `selout`; no dithering. State the defaults used in the report.

## Reading a profile
```json
"modes": {"strict": {"supported": true, "color_space": {"type": "table", "palette": "nes"},
  "sprite": {"sizes": [[8, 8], [8, 16]], "size_global": true, "colors": 3, "banks": 4, "per_scanline": 8},
  "tile": {"size": [8, 8], "colors": 4}, "attribute": {"size": [16, 16], "colors": 4}},
 "inspired": {"color_budget": 12}}
```
`look` and `common_mistakes` summarise the look; `sources` name where the hardware facts come from.
