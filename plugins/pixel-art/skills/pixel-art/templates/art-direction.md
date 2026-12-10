# Art direction: <title>

## Brief, as given
<copy of brief.md, or the one line>

## Defaults taken (fields the brief left open)
- use / size / palette / view / motion / display scale / references: <value> - <why>

## Concept
<1 sentence for an item or icon, 1 paragraph for a character, 3-4 for a scene: what the eye must read
first, mood. Then the decisions it implies: what is seen, what is left out.>
Variants considered: <3-4 one-liners>; chosen: <which> because <reason>.

## Light and value plan
- sources: <each lit surface and its visible source>
- key: <low/mid/high>; value bands: figure <L>, ground <L>, separation <dL >= 0.09>

## Rules (checked by scripts/selfcheck.py; write them before drawing)
<one line per rule in words, then the same rules as data>
```selfcheck
names: {ink: "#000000"}        # or role names from out/manifest.json (--manifest); ramp names cover their steps
max_colors: 16
stray: {outline: ink}          # add lines: [grass, hair] for colours drawn as 1-px strokes
# symmetry: {axis: x, same: [[lit, shade]]}
# l_corners: ink
# thin_band: {outline: ink, min_run: 4}
# lighter: [[glass, brass]]
# brightest: flame
# plates: ["#1e1e24", "#5a5a62", "#c8c8cc"]
# margin: 1
```

## Elements (z low to high)
| z | element | size | method (library query) | form source | source file |
|---|---|---|---|---|---|

Form source: where each element's shape comes from (a user image, a reference render, a library
construction rule, a hand grid). For a figure's body from about 33 px, typed coordinates are not a source.

Mandatory elements (at most 3 at 32 px or less): <list>

## Roles
<ramp: L steps, hue, chroma; why>

## Check flags explained
| detector or rule | location | why it stays |
|---|---|---|

## Rounds
| round | what | verdict |
|---|---|---|

## Open defects
<defects still open after the last round, for the owner>

## Decisions without library evidence
<GAP/THIN facets and what was decided from general craft>

## PixelLab calls (delete this section unless the user asked for PixelLab; read by scripts/pixellab.py fill, templates/pixellab/*.yaml)
Appearance fields only (no pose, view, facing, background, style or quality words); choices the tool
takes as parameters go in the parameter keys. One sub-block per asset or clip, `common` shared.
```pixellab
common: {size: 64, view: low top-down, outline: single color black outline, detail: medium detail}
hero:
  subject: <noun phrase, 1-6 words>
  build: <age, body, proportions>
  outfit: <clothes and armour with their colours>
  props: <held items>
  condition: <state that shows on the body>
  seed: 1
walk: {character_id: <from create_character>, template_action: walking, directions: [south, east, north, west]}
```
