---
id: composition/sky-ground-value-split
type: rule
title: Split a landscape into a light sky family and a dark ground family
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 78]
  size: [86, 405]
  not_for:
    - night scenes, where the light family drops to L 0.3-0.5
topic: [composition, palette, depth]
light: [dusk, diffuse]
method: [parametric-spec, procedural]
numbers:
  - v: "sky and clouds above L 0.75, ground below 0.45; target under 5% of pixels in L 0.5-0.7 (measured under 3%)"
    basis: target
evidence:
  - look: "2-value map: all sky light, ground one dark shape"
sources: [ref-014, ref-033, ref-026]
failure_modes:
  - "Mid values merge sky and ground."
conflicts:
  - "ref-033 is looser: at least 25% above L 0.8, 40% below 0.4"
  - "ref-026: sky .6-.87, ground .2-.4, horizon band .4-.6"
---
Keep the middle values nearly empty and model every form inside its own family, so the sky never competes with the ground.
