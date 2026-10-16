# fig_modules_1, design E (web kit)

Files: `web/figs/fig_modules_1.html`, `web/plots/fig_modules_1.py` (+ `.svg`), output `web/out/fig_modules_1.{html,pdf,png}`. 178 x 160.7 mm, 3 panels. Build check: `overflowingCards` empty, `errors` empty. PDF: one page, Arial regular, bold and italic only, no images, text 5.8 to 8 pt.

## Dropped panel titles (for the caption)

- a: Contact-plan antigen conditioning
- b: Interface-JEPA predicts masked latents
- c: Guided steps and particle resampling

The objects carry bold labels (Antigen structure, Visible interface context, masked native target), so no title was turned into an object label.

## Words

Alt figure 114 words in the PDF (122 in its note), this figure 108. Removed: the three titles and the legend entries "base model" and "full system". Added: the band names "Full system" (3 times) and "Base model" (2 times), which are the former legend words. "masked units" stays as a key beside its hatch swatch. Every other string is the alt string.

## What is built

- Chevron bands name the status: a has "Full system" over encoder to gate and "Base model" over the generator; b has one "Full system" band; c has "Base model" over the generator and "Full system" over the rest. No legend is needed. Boxes of the full system are white and dashed, the base-model generator is indigo, connectors are dashed between full-system parts and solid otherwise (as in the alt figure).
- Antigen art (a), VHH art twice (b, with the hatch mark of masked units at the `cdr_h2` anchor) come from `omni_art` with palette E, drawn in the plot layer, with a bold label under each. The art sits outside boxes because the plot layer lies under the HTML layer.
- BindCraft-style groups: the contact plan and epitope chemistry pair (a), the four heads (b). Both have no corner label because the alt text has no group name; the sentence "Pair binding and affinity: separate assay heads" stays under the heads.
- Pictograms (Tabler): transform, wave-sine, crystal-ball, arrows-diff, flag-check, trending-up, arrows-join-2.

## Suggested caption sentence for the legend

Indigo, base model; dashed outline, full system (the bands name the status); hatched square, masked units. The grey chevron is the full-system band.

## Not solved, requests

- `omni_art` has no mask overlay; the hatch is drawn by the page script at the anchor (same request as for the alt figure).
- The gate (dashed circle with a dot) and the weight dots are local helpers in the page; request `f.gate` and `f.dots` in the kit.
- Kit bug: `.fam-full` is dashed in `build.mjs` but `.card{border-style:solid}` in `kit.css` comes later and wins, so `fam:'full'` alone gives a solid outline (see `out/pipeline_E.png`). The page passes `dashed:true` for every full-system module.
- The matplotlib SVG hatch keeps the face colour inside the pattern, so the hatch is an unfilled patch over a separate pale tint.
- PDF page is 178.14 x 160.87 mm: Chrome rounds the page size up to 0.96 pt steps (the kit examples show the same).
