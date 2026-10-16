# fig_training, design E (web kit)

Files: `web/figs/fig_training.html` (no plot layer: there is no data plot), build output `web/out/fig_training.{html,pdf,png}`.
Build, from `manuscript/figures/web`: `node build.mjs fig_training 178 design_tokens_E.json`. Size 178 x 66 mm (alt 178 x 69 mm). `overflowingCards` empty, `errors` empty. PDF: one page, Arial regular and bold, no images.

## Dropped panel titles (for the caption)

| Panel | Title that was in the alt figure |
|---|---|
| a | Microbatch × steps × 2 ranks = 48 |
| b | One distributed update |

Panel a keeps the bucket lines "Up to 300 residues: 8 × 3 × 2 = 48" (and 400, 500), so the formula is still read from the figure. Panel b reads as a flow without its title.

## What changed against the alt figure

- Grey module boxes for the steps and the cells, as in the alt. The cells (microbatch of 8, 6 or 4 complexes per rank) are the kit `chip` with a 0.5 pt grey outline, because a kit `module` does not fit in a 5 mm row. The width of a cell is proportional to its microbatch, so the three rows have the same length (24 samples per rank).
- Outcomes: "All finite:" is `mint` (alias ok), "Any not finite:" is `rose` (alias fail), as the alt had green and pink. Every box has text. No legend: every box belongs to the base model.
- Orthogonal split with a junction dot, as in the alt. The two notes ("Both ranks use one bucket per update.", "k = 3, 4 or 6; three skips in a row stop the run.") sit on one baseline.
- Page style: `.fig .card{padding:.9mm 2.2mm}` (see the report to the kit owner, item 3).

## Words

PyMuPDF word count of the PDF: alt 154, now 143. The difference is the two titles (11 words). No string was changed.

## Not solved

Nothing open. The PDF page is 178.14 x 66.29 mm (Chrome rounds to whole points); `build.mjs` asks for 178 x 66 mm.
