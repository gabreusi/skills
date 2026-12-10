"""plab: the PixelLab pipeline's local side (DESIGN.md section 12).

prompts  fill and validate a prompt template into one tool call
calls    cost estimates, the call cap, the call log in sources.md, balance notes
ingest   import PixelLab output into the work folder (keying, sidecars, ZIP layouts)
motion   frame-to-frame flicker, palette drift, propagation of a static-region fix
video    numbered frames, sprite sheets with Aseprite JSON, GIF previews, contact sheets

Nothing here reads, stores or prints a PixelLab token, and nothing here calls PixelLab: the
session calls the MCP tools with the arguments `prompts.fill` returns.
"""
