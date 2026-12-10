# Playbook: an 8-direction character with idle and walk cycles, for a game or a video (PixelLab)

An option: only when the user asked for PixelLab (SKILL.md sections 0 and 9). By hand: `animation-by-hand.md`.
PixelLab draws; the skill directs, keeps the cap, imports, refines and exports. Every PixelLab call is
built by `pixellab.py fill` and logged by `pixellab.py log`; the session passes the `arguments` of the
filled call to the MCP tool unchanged. `S` = this skill folder, `PY` = its Python (SKILL.md section 2),
`W` = the work folder, `T` = `mcp__pixellab__` (the tool prefix in this session).

1. **Mode**: `PY S/scripts/mode.py resolve --tools yes --request pixellab` when the user said "with
   PixelLab" (without `--request` when it is their saved mode). Not `pixellab`: this playbook does not
   apply; follow the resolver (ask, or `animation-by-hand.md`). Never switch silently.
2. **Direction**: write `W/art-direction.md` (template) with a ```` ```pixellab ```` block: `common`
   (size, view, outline, detail), the character (`subject`, `build`, `outfit` with colours, `props`,
   `condition`, `seed`), and one sub-block per clip (`template_action: walking`, `idle breathing`).
   Decide with the library, not by habit: view by use (side-scroller: `side`, n_directions 2 on Pro
   Flash; RPG or video turnaround: `low top-down` or `side` with 8), outline (a video at 1-2x: black
   outline reads), size (64-128 for video; 128 costs 3 generations from text, 2 from a reference).
   Fields are appearance only: no pose, view, facing, background or style (references/pixellab-prompts.md).
3. **Plan and cap**: write `W/plan.yaml` (one line per tool: count, size or canvas, directions, why),
   `PY S/scripts/pixellab.py plan W W/plan.yaml`. Call `T get_balance` and record it:
   `pixellab.py balance W --usd .. --generations .. --when before`. Exit 3 = over the cap: show the
   plan and ask; a yes is `pixellab.py approve W --cap N --note "<their words>"`.
4. **First frame** (seeded, cheap, south-facing): for 2 seeds, `pixellab.py fill character --direction
   W/art-direction.md --asset <name> --tool create_image_pixen --set seed=<s> --out W/calls/NN-first-s<s>.json`;
   `pixellab.py budget W`; call `T create_image_pixen` with the arguments; `T get_image(job_id)` until
   done; download its URL with `curl -sS -o` into W (no token needed: the id is the key);
   `pixellab.py import W <file> --as <name>-first-s<s>-1x.png --call ... --job ...`;
   `pixellab.py log W <call> --job .. --out out/<name>-first-s<s>-1x.png`.
   Pick by looking at both at 1x and 4x (a blind read or a pair judgement only when the user asks). Look at the
   face and hands at 32x (`view.py --tiles 16`). A content defect there (face, hand, extra finger) is
   fixed now, once, by step 8's inpaint, before it is rotated into 8 directions.
5. **Rotations**: `fill character --tool create_character --set reference_url=<the frame's https URL
   from get_image, or upload:<id> from T get_upload_url if it was edited>`; budget; call; poll
   `T get_character`; download `/mcp/characters/<id>/download` (ZIP); `pixellab.py import-zip W <zip>
   --name <name> --call ..`; log with every rotation as `--out`.
6. **Clips**: put the `character_id` in the clip blocks; `fill animation --asset walk` (and `idle`);
   `pixellab.py budget W --next 8`; call `T animate_character`; `T wait_for_jobs`; download the ZIP
   again and `import-zip` (rotations already imported are skipped); log. A missing direction: add it
   with `animation_group_id`, never by a new clip (it would move differently).
7. **Consistency, before**: per clip `PY S/scripts/frames.py flicker 'W/out/<name>-walking-<dir>-f*-1x.png'`,
   across directions `frames.py drift 'W/out/<name>-*-1x.png' --ref W/out/<name>-south-1x.png`, and
   per clip against its first frame. Keep the numbers in `W/consistency.md`.
8. **Refine, one direction per unit** (SKILL.md section 4): `pixellab.py stage W --name <name>-<dir>
   --rotation W/out/<name>-<dir>-1x.png --frames 'W/out/<name>-walking-<dir>-f*-1x.png'`; in the unit,
   `rounds.py snapshot U 1 --name <name>-<dir> --base` (the raw import is the first best).
   - Colours: one `consolidate.py lock` over every rotation and frame of the character (JND only),
     then `consolidate.py map` each image onto it: one palette for the set, so frames cannot drift.
     It is a round of its own: compare before and after yourself (in pairs by the judge when the user
     asked for it): a JND merge can fuse dark shades that carry a form
     (offline run 2026-12-05: 1 win, 1 loss, 1 tie).
   - Your own look at the rotation and the clip's contact sheet (the critic's `refine` task when the
     user asked for the judge). Pixel-level findings (a stray or
     lost cluster, a broken outline, a wrong light pixel): `patch.py dump/apply` on the rotation, then
     `frames.py propagate --before <unit raw> --after <unit fixed> --frames <unit frames>`: a fix in a
     region that does not move goes to every frame; frames where it moves are listed and left alone.
   - Content findings (face, hand, anatomy): never by hand. `fill edit --tool inpaint_image_pro_flash
     --set change="<what the masked area must show>" --set image_url=.. --set mask_x=.. ...` on the
     rotation; for a defect that repeats on frames, `--tool edit_image` with all the frames (the same
     edit on each). Import the result as a new out file, not over raw.
   - After each change `frames.py flicker` on the clip: the count must not grow; if it grows, the
     round is rejected without a judge.
   - `rounds.py snapshot` each round. With the judge asked for: `pair` (both orders, intent text from
     `state.md`), `decide`; at most 2 rounds.
9. **Ship and export**: `rounds.py ship U --no-export` per direction (a unit is not the piece), then
   `frames.py export --clip walk-<dir>='U/final/...-f*-1x.png' ... --clip rotations='W/final-rotations/*-1x.png'
   --base <name> --scale <k the user picks, default 4> --ms 100 --out W/export`. 8 walk frames at 100 ms
   is a 0.8 s cycle; at 30 fps each art frame is held 3 video frames (`timing.json`). Last,
   `export.py W --bundle W/export` copies that folder to the export folder as `<slug>/`: what the user gets.
10. **Report**: calls (`pixellab.py count W`: every call names a template), balance before and after
   (`T get_balance`, `pixellab.py balance --when after`), per direction the pair verdicts raw vs shipped,
   flicker and drift before and after, the export folder, the contact sheet
   (`frames.py contact W/contact-raw-vs-refined-4x.png --row raw='W/raw/<name>-*-1x.png' --row refined=..`),
   and the resolver's line: `Made with PixelLab, refined by the pixel-art skill.`

Costs (MCP guide, 2026-12-04): first frames 1 each; rotations from a 128 px reference 2; walk
(`template_action`, pixminimax) 1 per direction; idle the same; inpaint Pro Flash 6 at 100-208 px.
An 8-direction character with walk and idle at 128 px: about 2 + 1 + 8 + 8 = 19 calls.
