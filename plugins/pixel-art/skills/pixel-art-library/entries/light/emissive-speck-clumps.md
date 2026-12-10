---
id: light/emissive-speck-clumps
type: rule
title: Place night lights as warm core pixels with a 3-step falloff, clumped along a coast or road
scope:
  kind: [scene]
  view: any
  material: [emissive]
  colors: [12, 42]
  size: [127, 720]
  not_for:
    - day sides; uniform random scatter
topic: [light, detail-density]
light: [emissive, night]
method: [procedural, hand-grid]
numbers:
  - v: "core L .75 gold; 1-3 neighbours L .46; 1-2 at L .30"
    basis: measured
  - v: "clumps along a 1-D curve, night side only"
    basis: guard
  - v: "city: 1-px windows at 2-px pitch in rows; pale warm/cyan/white/pink 60/20/15/5"
    basis: measured
evidence:
  - look: "gold cores ringed by rose and brown"
  - look: "pale window rows on slate towers"
sources: [ref-045, ref-013]
conflicts:
  - "ref-013 windows are lone pixels with no falloff"
failure_modes:
  - "Evenly scattered lights read as noise."
---
Put one warm core pixel per light, dimmer pixels round it, and string the clumps along a coast, road or building rows.
