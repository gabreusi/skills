---
id: detail-density/concentrate-detail-at-focus
type: rule
title: Within one figure, spend highlights and features on the focal part; the rest gets base and shade
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [11, 69]
  size: [28, 300]
  not_for:
    - symmetric front-view icons with no near side
topic: [detail-density, depth]
method: [hand-grid, parametric-spec]
numbers:
  - v: "near leg gets #9badb7 highlights; far leg base and one light"
    basis: measured
  - v: "features on the front third; rear half 2-3 flat bands"
    basis: measured
  - v: "bust: eyes 9-10 colors in 28x12 px, whole face 20"
    basis: measured
evidence:
  - look: "highlights on the near (left) leg only"
sources: [ref-115, ref-018, ref-024]
failure_modes:
  - "Highlights spread over every limb flatten the figure."
---
Give the head and the near limbs the highlights, extra colors and small features; leave far limbs and the rear of the body at base plus one shade.
