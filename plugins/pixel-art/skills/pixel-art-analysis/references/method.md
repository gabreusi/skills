# Why the analysis is ordered this way

Background for judgment calls and for maintainers. Each method below shaped a step of SKILL.md; when a case does not fit a step, keep the method's purpose.

## Contents
- Art criticism frameworks
- Composition and perception
- Pixel craft
- Process reconstruction
- Why measurements come from a tool
- Sources

## Art criticism frameworks

- **Feldman's four stages: description, analysis, interpretation, judgment.** Description records what is visible without opinion; analysis relates the parts (elements and principles); interpretation proposes meaning from the first two; judgment comes last. A first-impression verdict is an opinion, not criticism. Steps 5 to 12 follow this order.
- **Broudy's aesthetic scanning.** Look for sensory properties (color, value, texture), formal properties (unity, balance, rhythm, variation), technical properties (how it was made) and expressive properties (mood, feeling). Used as a coverage check: sections 4 to 6 are sensory and formal, 9 technical, 8 expressive.
- **Panofsky's three levels.** Pre-iconographic description (natural subject: objects, figures, events), iconographic analysis (conventional subject: recognizing a character, a franchise, a genre convention), iconological interpretation (intrinsic meaning: the attitude or mood of a culture and moment). He stressed that the levels merge in practice. Section 8 walks them in order.
- **Barrett's principles of interpretation.** Artworks are about something and call for interpretation; interpretations are persuasive arguments; some are better than others; the object of interpretation is the work, not the artist; good interpretations invite further looking. Hence "the piece reads as ..." with evidence, and process claims kept as hypotheses.
- **Visual Thinking Strategies.** "What's going on? What do you see that makes you say that? What more can we find?" builds evidence-based claims. The evidence tags [M], [O], [I], [S] make that question answerable for every sentence.

## Composition and perception

- **Formal analysis** treats the description as an argument built from visual evidence: line, shape, color, value, texture, space, and how they are arranged (balance, emphasis, movement, rhythm, unity).
- **Notan and value structure.** A two-value (and three-value) reduction shows the light and dark masses that carry a composition; the area of greatest value contrast tends to become the focal point. `notan.png` and `squint.png` support this reading.
- **Visual weight and balance (Arnheim).** Size, darkness, saturation, isolation and position give elements weight; balance is a state of tension between forces, not symmetry. There is no exact measure of visual weight, so report positions and contrasts and argue from them.
- **Eye path.** Lines, directional shapes and gaze lead the eye; many elements pointing one way send the eye there.
- **Gestalt.** Proximity, similarity, continuity and closure explain how a few pixels read as a whole shape, which is central to detail economy in pixel art.
- **Shape language.** Circles read soft and friendly, squares stable, triangles dynamic or threatening. These are conventions, useful as hypotheses. The silhouette test (fill the subject solid) checks readability.

## Pixel craft

Clusters versus noise, orphan pixels, line slopes and jaggies, banding, pillow shading, manual anti-aliasing against a known background, dithering types (ordered, checkerboard transitions, stylized texture, noise), outline policies (black, colored, selective), hue-shifted ramps, color budgets, readability at 1x and consistent pixel scale. Definitions follow the `pixel-art` skill's references (`fundamentals.md`, `color-theory.md`, `lighting-shading.md`, `animation.md`), which cite their own sources.

## Process reconstruction

Technical art history reconstructs how a painting was made from physical traces: underdrawings seen in infrared, revisions (pentimenti) under the final paint, the relation between drawing and paint. Readings stay contested and are argued from evidence. In pixel art the traces are pixel-level: cluster shapes, where AA sits, dither regularity, exact repeats and mirroring, resampling marks, consistency of light across frames. Process videos and editor screenshots are direct evidence. Known production paths include hand placement, drawing over references, downscaling paintings, and 3D pre-rendering (Dead Cells rendered 3D models to low-resolution sprites with normal maps).

## Why measurements come from a tool

Vision-language models undercount and misjudge fine detail: counting benchmarks report low accuracy on fine-grained and dense scenes, and models perceive small shapes as if blurred. Exact palettes, pixel sizes and element sizes therefore come from `measure_art.py`. Its grid recovery follows established pixel-art scale detection (color-run GCD, edge-profile periodicity) adapted to lossy and resampled uploads.

## Sources

Consulted 2026-12-01; summaries are our own.
- Feldman's model: https://www2.gvsu.edu/hipshean/resources/Feldman's%20Model%20Crit.pdf
- Broudy, aesthetic scanning: https://files.ascd.org/staticfiles/ascd/pdf/journals/ed_lead/el_197711_broudy.pdf
- Panofsky's levels (data model of iconology): https://arxiv.org/pdf/2106.12967
- Barrett's principles of interpretation: https://mylo.utas.edu.au/d2l/lor/viewer/viewFile.d2lfile/6607/107979,1/Handouts/Encounters/BARRETT%E2%80%99S%20PRINCIPLES%20OF%20INTERPRETATION.pdf
- Project Zero, What Makes You Say That: https://pz.harvard.edu/sites/default/files/What%20Makes%20You%20Say%20That_1.pdf
- Visual analysis guide (Duke): https://twp.duke.edu/sites/twp.duke.edu/files/file-attachments/visual-analysis.original.pdf
- Value structure: https://faculty.gvsu.edu/KEISTERD/design_principles_art/value_structure.html
- Visual weight and direction: https://www.smashingmagazine.com/2014/12/design-principles-visual-weight-direction/
- Arnheim, Art and Visual Perception (contents): https://www.jstor.org/stable/jj.8501070
- Shape language (Walt Disney Family Museum): https://waltdisney.org/sites/default/files/2020-04/T&T_ShapeLang_v9.pdf
- Pontormo's revisions (Getty): https://www.getty.edu/news/conservation-work-reveals-the-hidden-revisions-of-pontormo-italian-renaissance-master/
- Counting in VLMs (PairTally): https://arxiv.org/html/2509.13939v1
- Vision language models are blind: https://arxiv.org/html/2407.06581v1
- Pixel-art scale detection: https://socket.dev/pypi/package/unfake and https://www.github.com/0x09/resdet
- Dead Cells character pipeline: https://80.lv/articles/case-study-dead-cells-character-art-pipeline
- Dithering for pixel artists: https://pixelparmesan.com/dithering-for-pixel-artists
