# Third-party notices

The MIT License in `LICENSE` does **not** relicense third-party data included in this plugin. Each palette in `skills/pixel-art/palettes/` keeps the origin and terms below, as recorded in its JSON file. "unverified" or "not specified" means no clear redistribution license was confirmed; listing it here does not grant one.

## Palettes

| Palette | Author or origin | Recorded license | Source |
|---|---|---|---|
| `atari2600-ntsc` | Bradford W. Mott, Stephen Anthony and the Stella Team | GPL-2.0 | [link](https://raw.githubusercontent.com/stella-emu/stella/8dd560091d22f9867cd9192880aa28570ed4d6db/src/common/PaletteHandler.cxx) |
| `c64-pepto` | Philip 'Pepto' Timmermann | unverified | [link](https://www.pepto.de/projects/colorvic/) |
| `cga1-high` | hardware fact (IBM CGA RGBI) | hardware factual codes; new numeric RGBI preview expansion | public hardware documentation |
| `db16` | Richard (DawnBringer) Fhager | Informal author permission: free use; not a named SPDX license | [link](https://pixeljoint.com/forum/forum_posts.asp?TID=12795) |
| `db32` | Richard 'DawnBringer' Fhager | not specified in consulted material | [link](https://pixeljoint.com/forum/forum_posts.asp?TID=16247) |
| `ega16` | hardware fact (IBM EGA default registers) | factual codes; generated table | public hardware documentation |
| `gameboy-green` | pixel-art skill (generated in OKLCH for this project) | CC0-1.0 (original to this skill) | palettes/gameboy-green.json |
| `gameboy` | hardware fact (4 shades) | factual data | [link](https://gbdev.io/pandocs/Palettes.html) |
| `md-db32` | Derived by pixel-art skill from DawnBringer 32 (Richard Fhager) | derivative of DB32: license not specified (unverified) | palettes/db32.json quantized with palette.quantize_rgb(bits=3) |
| `msx1` | Sean Young; color reconstruction credited to Raphael Nabet/MESS | unverified | [link](https://github.com/cbmeeks/TMS9918/blob/master/tms9918a.txt) |
| `nes` | Persune | MIT-0 | [link](https://raw.githubusercontent.com/Gumball2415/pally/9635e9b71505f969014c7efa15dca3ba35ade871/docs/NESDev/2C02G_U_wiki.pal) |
| `one-bit` | pixel-art skill | CC0-1.0 (original to this skill) | palettes/one-bit.json |
| `pce-db32` | Derived by pixel-art skill from DawnBringer 32 (Richard Fhager) | derivative of DB32: license not specified (unverified) | palettes/db32.json quantized with palette.quantize_rgb(bits=3) |
| `pico8` | Joseph White / Lexaloffle | unspecified | [link](https://www.lexaloffle.com/dl/docs/pico-8_manual.html) |
| `sms-db32` | Derived by pixel-art skill from DawnBringer 32 (Richard Fhager) | derivative of DB32: license not specified (unverified) | palettes/db32.json quantized with palette.quantize_rgb(bits=2) |
| `snes-db32` | Derived by pixel-art skill from DawnBringer 32 (Richard Fhager) | derivative of DB32: license not specified (unverified) | palettes/db32.json quantized with palette.quantize_rgb(bits=5) |
| `zx-spectrum` | hardware fact; representative levels 0/205/255 | factual codes; generated table | public hardware documentation |

## License texts

- **GPL-2.0**, applies to the `atari2600-ntsc` palette data taken from Stella: [palette-license-stella.txt](skills/pixel-art/research/palette-license-stella.txt). `styles/atari2600.json` and `examples/atari2600-rocket.yaml` use this palette.
- **MIT No Attribution**, Copyright 2024 Persune, for the `nes` palette: [palette-license-pally.txt](skills/pixel-art/research/palette-license-pally.txt).
