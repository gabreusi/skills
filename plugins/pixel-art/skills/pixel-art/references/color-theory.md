# Colour theory, applied

Metrics in OKLab (L from 0 to 1). `python scripts/pxl.py palette show <id> --sort` lists the index, L,
chroma (C) and hue (h) of every colour of a palette.

## Value before hue

- **COL-01 / ALG-11 (WARN).** Ramps are lists of indices **from dark to light**, with strictly rising L.
  The validator warns when a step does not get lighter.
- **COL-02 / ALG-09 (WARN).** 3 to 5 steps per material (styles of 2-4 colours, such as NES, Game Boy,
  1-bit and Atari, use 1-2 steps: the validator only measures dL between existing steps and does not
  require 3); neighbouring steps differ by dL >= 0.04 (`review_thresholds.ramp_delta`). A step that is
  almost equal adds no form.
- Test in grey: if the sprite does not read without colour, the problem is value, not hue.

## Hue shift and saturation

- **COL-04 Hue shift is a contextual choice.** Under warm light the shadow leans cool or purple and the
  highlight warm or yellow. It is not a law: monochrome, Game Boy, 1-bit and blue light are exceptions.
- A hue-shifted ramp, then fitted to a fixed palette:
  ```bash
  python scripts/pxl.py palette ramp --start "#2a1a3a" --end "#f0d890" --steps 4 --hue-shift 25
  python scripts/pxl.py palette fit db32 --start "#2a1a3a" --end "#f0d890" --steps 4 --hue-shift 25
  ```
  `fit` returns the nearest palette indices in OKLab (ALG-02) and warns when two steps collapse into
  the same index.
- **COL-05** Mid-tones are usually the most saturated (`--chroma` adds chroma in the middle of the
  ramp). Pick one main harmony (analogous for unity, complementary for focus).

## Local colour, light and bounce

- Local colour = the material's ramp. Light colour = where the top of the ramp leans (warm or cool).
- Bounce light (LIT-04): the shadow side may get one step pulled toward the colour of the surroundings,
  with `overrides` or a region of its own, never with a colour outside the palette.
- A material's `bias` (-1 to 1) shifts the light level before quantising. Use it for "this thing is
  darker" without another ramp, for example limbs on the far side with `bias: -0.25`.

## Small, shared palettes

- **COL-06 / ALG-10 (WARN).** Starting budget: 4-8 colours for an icon, 8-16 for a character, 16-32 for a
  scene. Declare `color_budget` in the spec or take the profile's (`modes.inspired.color_budget`). The
  validator also warns when two used colours are almost equal (OKLab dE < 0.03).
- Share ramps between materials (the cloth's shadow is the leather's mid-tone, and so on). All assets
  of a scene use the same palette (scenes require it).
- Closed palette (VAL-01, ERROR): every opaque pixel is a colour of `palette`.

## Contrast for gameplay

- **COL-03 / ALG-09 (WARN).** The sprite's median L differs from the target ground (`background`) by
  >= 0.12. Characters and hazards stand out from the setting; far layers have less contrast (ENV-06).
- **COL-08 Do not rely on colour alone.** Tell hazard, team and item apart by shape or pattern too. The
  skill does not simulate colour blindness: say in the report that only the grey check was done.

## Colour spaces

- **COL-07** Distances and ramps in OKLab/OKLCH, because encoded RGB is not perceptual and linear RGB
  ramps go grey in the middle. Light mixing in linear RGB. The conversion is sRGB -> linear -> OKLab.
- Hardware: `palette convert <id> --system snes|mega-drive|master-system|pc-engine|ega|gameboy-color`
  writes the colour words. The palettes `snes-db32`, `md-db32`, `sms-db32` and `pce-db32` are already
  quantised to the canonical levels (VAL-14).

## Bundled palettes (source and licence in `palettes/*.json` and `THIRD_PARTY_NOTICES.md`)

| id | colours | use |
|---|---|---|
| `db16`, `db32` | 16/32 | general modern (DawnBringer; no licence stated: credit the author) |
| `nes` | 64 | NES (Pally, MIT-0) |
| `gameboy`, `gameboy-green` | 4 | canonical DMG grey / a green original to this plugin |
| `pico8` | 16 | PICO-8 (licence not specified) |
| `atari2600-ntsc` | 128 | TIA NTSC (Stella, GPL-2.0) |
| `zx-spectrum`, `msx1`, `c64-pepto`, `cga1-high`, `ega16` | 15/15/16/4/16 | 8-bit computers (representative RGB) |
| `snes-db32`, `md-db32`, `sms-db32`, `pce-db32` | 32/32/22/32 | DB32 quantised to the hardware |
| `one-bit` | 2 | 1-bit (original to this plugin) |

**COL-09** Credit and licence are separate fields; no licence does not mean public domain.
