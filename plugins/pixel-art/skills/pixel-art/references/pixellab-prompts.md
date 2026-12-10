# Writing PixelLab calls: findings, templates, tests

What the templates in `templates/pixellab/` are built on. Each finding has an id, a label and its
source. Labels, strongest first: **official** (PixelLab's MCP tool guide or OpenAPI spec),
**enhancer output** (what PixelLab's own prompt enhancers write), **community** (forums, posts,
videos; weaker), **our test** (blind pair judgements in this project).

Sources, read 2026-12-04 (UTC):
- MCP tool guide `https://api.pixellab.ai/mcp/docs` ("Generated: 2026-12-04 13:11" from the server's
  tool definitions), the hosted server's tool names and parameters.
- REST v2 OpenAPI spec `https://api.pixellab.ai/v2/openapi.json` (OpenAPI 3.1.0, `info.version`
  "dev"; the docs page `.../v2/docs` is rendered by script and shows no text).
- `https://www.pixellab.ai/llms.txt` (generated from the live API on each deploy).
- Community: one web search (2026-12-04); no PixelLab-specific prompt guide came up.
Not read: the MCP server's live tool schemas (the server was not connected in this session; the
guide is generated from the same definitions), PixelLab's blog, Discord, videos.

Counts: official 18, enhancer output 0 (not run, see below), community 2, our test 0 run (plan below).

## Findings

**O1 official: descriptions are short noun phrases, subject first.** Every example in the guide
and spec: `'brave knight with shining armor'`, `'cute wizard with blue robes'`, `'wooden barrel'`,
`'ornate iron key'`, `'cyberpunk samurai'`, `'orange tabby cat standing on all four legs'`. None
has style words, quality words or "pixel art". (MCP guide: create_character, create_image_pixen,
create_1_direction_object; spec: create-character-v3 examples.)

**O2 official: appearance only in a character description.** Skeleton v3 spec: the description is
"What the character LOOKS like, as a noun phrase"; colours, clothing and held items belong there;
"pose, motion, style and background" do not.

**O3 official: view, direction, outline, shading, detail are parameters, and weak ones.** On
pixen and pixflux they are "weakly guiding"; on create_character outline and detail are "Soft hint.
Ignored in pro"; shading is "Ignored in pro and v3"; with a v3 reference image outline and detail
are ignored. They are still the place to say these choices (O4).

**O4 official: the v3 enhancer removes facing and background from the text.** Spec,
enhance-character-v3-prompt: the enhanced description "never mentions facing direction" and "never
describes a background". The model is tuned on text without them: they belong in parameters.

**O5 official: motion text is movement only.** animate_character `action_description`: "The
movement or pose only ... no locations or objects"; animate_image: "Describe movement, not
appearance"; skeleton v3 `action`: "The motion's short label: 'walk', 'run', 'attack'".

**O6 official: no negative prompt on the current tools.** `negative_description` exists only on
bitforge and the legacy inpaint; on pixflux it is "(Deprecated)". No MCP tool takes one.

**O7 official: prompt length scales with the canvas.** Spec, enhance-pixen-prompt: it "scales
detail to image_size (small images get short focused prompts, large images get rich detail)".
Hard limits: 2000 characters (character, edit, inpaint), 1000 (state edit, image animation), 500
(edit_image_pixen, animation enhancer action).

**O8 official: guidance and init strength.** `text_guidance_scale` 1-20, default 8, "higher = more
literal" (ignored in v3 and pro). pixflux `init_image_strength` is how much of the init image is
PRESERVED: 500 barely changes it, 300 subtle, 150 a real edit, about 50 composition only.

**O9 official: a v3 character is a south-facing sprite rotated.** create-character-v3 from text =
Pixen draws a south-facing sprite, then v3 rotates it; a reference image "must face STRAIGHT-ON,
toward the viewer, or a 3/4 view offsets every direction" and be 32-256 px a side.

**O10 official: consistency tools.** One `character_id` carries every direction, animation and
state; `animation_group_id` adds directions to an animation; create_character has no seed (Pro
Flash tools have one, default 0); `style_character_id` / `style_object_id` copy a style across a
set (pro); `create_character_state` with `use_color_palette_from_reference`; `edit_image` applies
"the SAME edit" to several frames; `reduce_colors` puts frames sent together on ONE palette
("frames quantized in separate calls get separate palettes, which is the drift this tool exists to
prevent"); REST animate-with-text-v3 has `drift_threshold`, a colour de-flicker.

**O11 official: palettes.** `palette` (2-256 hex), `max_colors` (2-64), `palette_name` ("naming it
helps the look", needs `palette`); on create_character, create_topdown_tileset and animate_object
any palette setting needs `mode='pro'`; pixflux takes `color_image_*`. create_image_pixen takes none.

**O12 official: prices (generations).** pixen, pixflux, edit_image_pixen, standard tilesets,
isometric tile: 1. create_character v3 from a reference: ceil(w*h*8/65536) (128 px: 2); from text
2-9 by size (91-128 px: 3). Pro Flash character, 8 directions: 8 at 100-128 px.
animate_character: `template_action` and pixminimax 1 per direction for 4 or 8 frames; v3 about 4
per direction at 128 px; template mode 1 per direction up to about 92 px. inpaint_image 10;
inpaint_image_pro_flash 5 (up to 96 px) or 6 (100-208); reduce_colors, correct_pixelart 0.1. Failed
jobs are not charged; a job already generating is billed when cancelled.

**O13 official: walk and idle templates.** `template_action`: `walking` (8 frames, v3 or
pixminimax), `idle breathing` (8 frames, pixminimax only), running, punches, kicks. The motion is
written per direction; leave `action_description` and `frame_count` out. Spec frame counts: 4 for
simple loops, 8 for a standard walk or run, 16 for complex attacks.

**O14 official: tilesets take one short phrase per terrain.** `lower_description` 'ocean water',
`upper_description` 'sandy beach', `transition_description` 'wet sand with foam' (only with
`transition_size` > 0); chain sets with `lower_base_tile_id`; sidescroller with `base_tile_id`:
"describe the same body in lower_description". Tiles pro: number the tiles, "1). grass tile 2).
stone tile". Standard tilesets run an enhancer on the text (`enhance`, default true).

**O15 official: never feed upscaled pixel art.** "Upscaled pixel art confuses every one of these
models": unzoom first (`refs.py unscale` locally). Sizes must be multiples of 4 on pixen and Pro
Flash: pad with transparent pixels, never rescale.

**O16 official: edit and inpaint wording.** Edit: "What to change (e.g. 'give him a red cape',
'make the armor gold')". Inpaint: "What should appear in the masked area (e.g. 'a clean four-finger
hand holding a sword')"; mask white = regenerate, black = keep; inpaint_image_pro_flash keeps the
unmasked RGBA bytes exactly and refuses grey mask pixels. `edit_image_pro_flash`
`use_color_palette_correction` maps every output pixel to a colour already in the source.

**O17 official: inline base64 gets truncated.** "MCP clients routinely truncate large inline
base64": pass `image_url` (https, data: or `upload:<id>` from `get_upload_url`) for anything but a
tiny sprite.

**O18 official: what v3 cannot do.** v3 without a reference draws "a two-armed, two-legged figure
whatever this says"; animals need `template_id` (Pro Flash) or a reference. 8-direction object
references are unreliable for humanoids.

**C1 community (search summaries only, 2026-12-04; quillbot.com, dreamina.capcut.com, scbrown.github.io/pixelsrc):**
general AI pixel-art guides add the view ("side view"), "pixel art, clean outlines, limited
palette, hard edges" and a named console palette to the text. Each of these is a parameter on
PixelLab (O3, O11) or redundant on a pixel-art model: rejected for the templates, not tested.

**C2 community:** "more constraints, less invention"; sources disagree on prompt length. O7 is the
stronger evidence on length.

**Enhancer output: not run.** The three enhancers (`/v2/enhance-pixen-prompt`,
`/v2/enhance-character-v3-prompt`, `/v2/enhance-animation-v3-prompt`, about 0.05 generations each)
are REST endpoints, not MCP tools; calling them needs the token, which the skill never handles
(DESIGN.md 12.4). Two ways to get them later: the owner runs them in their own terminal with the
briefs in "our test" below, or, with the MCP server connected, `animate_image_pixminimax` with
`enhance_prompt: true` returns its rewritten motion text (animation only).

## What goes where, per tool family

| family (template) | parameters (never in the text) | text fields, in order | text never says |
|---|---|---|---|
| character | view, direction (south for the first frame), outline, detail, size, no_background, seed, n_directions, template_id, palette (pro flash) | subject, build, outfit with colours, props, condition | pose, motion, view, facing, background, style, quality words |
| animation | character_id, template_action or template_animation_id, mode, frame_count, directions | action (movement only); pixminimax: subject, initial_pose | appearance, location, objects, frame count, loop |
| object | size, view, n_directions, palette, seed | subject, material with colours, identifying parts, condition | view, background, size, style |
| tileset | tile_size, transition_size, mode, view (pro), shading, detail | lower, upper, transition: one short material phrase each | view, tile size, "seamless", "tileset" |
| image | width, height, view, direction, outline, shading, detail, no_background, seed, init image and strength, colour image | subject, other elements, light and mood | the parameters' choices, quality words |
| edit / inpaint | image, mask box or mask image, seed, palette correction | edit: the change (an instruction); inpaint: what the masked area shows (a noun phrase) | anything outside the change |

Description structure (template version 1): subject noun phrase first, then build, outfit with its
colours, held items, one condition clause; joined with commas; within the word budget for the
canvas (`_shared.yaml` `words_by_size`: 14 words up to 32 px, 26 to 64, 40 to 128, 60 above; from
O7, numbers to be tested). One character keeps one description, one `character_id`, and its
animations are queued on that id (O10).

Wording that fails or pulls a style we do not want (all refused by the filler): quality noise
("masterpiece", "8k", "best quality", "trending", "cinematic", "epic"); a parameter's choice in
words (O3, O4); "in the style of", "inspired by", "<Name>-style", existing games, franchises and
their characters (the plugin never recreates them). Warned, not refused: "pixel art", "sprite",
"retro", "16-bit style" (redundant on a pixel-art model); in a motion text, a location or an
object ("across the bridge").

## Our test (template against a plain line)

Design: two subjects, the knight (character template, `create_image_pixen` 128x128, view side,
direction south, outline single color black outline, detail medium detail, no background) and a
travel lantern (object template, `create_image_pixen` 64x64, same parameters); two seeds each (7
and 11); arm T = the filled template, arm P = `pixellab.py plain` with the brief's one line ("an
old, tired knight walking" / "a travel lantern"), the same parameters and seed. 8 calls, 8
generations. Each seed's pair goes to `pixel-art-judge` task `pair`, both orders, with the brief as
intent. The template change is kept for a subject only if T wins both orders on both seeds;
otherwise the template's text structure is marked "no better than plain" for that family and the
plain line is the default until a better template wins.

| subject | seed 7 | seed 11 | verdict |
|---|---|---|---|
| knight (character v1) | not run | not run | pending: PixelLab MCP not connected (2026-12-04) |
| lantern (object v1) | not run | not run | pending |

Until it runs, every template has `status: untested` and the call log records that status.
