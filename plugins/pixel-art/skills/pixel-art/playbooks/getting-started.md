# Playbook: getting started (one icon by hand, where the files went, the optional setup and config)

For a first session with the plugin. Nothing here needs an account: the skill draws by hand by default.

1. **One icon by hand.** "Make a 16 px potion icon" runs `icon-by-hand.md`. It ends with the report line
   `Made by hand by the pixel-art skill.`
2. **Where the files went** (show the user; `PY S/mode.py where` prints every place):
   - the finished piece, alone: `./pixel-art/potion.png` (the asset, 16 px) and `potion-32x.png` (a
     zoomed copy to look at and share). An animation gives its sprite sheet and a GIF instead;
   - the work folder, `./pixel-art-work/<date>-<slug>/` unless they named one: what is needed to change
     the piece later. `out/` (renders at 1x and zoomed), `rounds/` (every round), `final/` (the shipped
     round), `patches/` (local fixes, kept across re-renders), `brief.md`, `art-direction.md`,
     `state.md`. It keeps itself out of git (`pixel-art-work/.gitignore`);
   - settings and the user's own rules: user scope (the plugin's data folder) and project scope
     (`.pixel-art/`). Plugin updates never touch either.
3. **Next:** a sprite, a prop, a scene, an animation, tiles or a set (`INDEX.md`); "critique this"
   (`critique-a-piece.md`), "study this piece" (`study-a-piece.md`), "show my rules" (`my-library.md`).
4. **Setup and config, optional.** `pixel-art-setup` checks that the machine can draw, shows where
   files go and asks the few choices most people make: where finished pieces and work files go, extra
   formats (Aseprite, JPG, WebP), the default pipeline. `pixel-art-config` shows and changes any single
   setting later, for the user or for one project, and exports an older piece again in another format.
   Setup is also where PixelLab is connected, for those who want that option: the user adds the token in
   their own terminal with the line setup prints for their agent (`claude mcp add ...`, `codex mcp add ...`), restarts, then
   `pixel-art-setup check` (shows the credit balance). The skill never sees the token.
5. **One with PixelLab** (only if connected, and only when asked): "Make a 32 px potion icon with
   PixelLab" runs `object-pixellab.md`. PixelLab calls cost credits: the plan shows how many calls it will
   make against the cap (default 20 per request) before the first one. It ends with `Made with PixelLab,
   refined by the pixel-art skill.` Its work folder also holds `sources.md` (the calls and imported images).
