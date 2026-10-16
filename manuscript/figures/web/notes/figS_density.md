# figS_density, design E (web kit)

Files: `web/figs/figS_density.html`, `web/plots/figS_density.py` (plot layer `web/plots/figS_density.svg`), build output `web/out/figS_density.{html,pdf,png}`.
Build: `py -3 -B manuscript/figures/web/plots/figS_density.py`, then from `manuscript/figures/web`: `node build.mjs figS_density 178 design_tokens_E.json`. Size 178 x 116.2 mm (alt 178 x 119 mm). `overflowingCards` empty, `errors` empty. PDF: one page, Arial plus KaTeX Main, Math Italic and Size3, no images.

## Dropped panel titles (for the caption)

| Panel | Title that was in the alt figure |
|---|---|
| a | Bridge noise and the score |
| b | Fokker–Planck cancellation |
| c | Divergence and log density |
| d | Two-probe Hutchinson trace |

## What changed against the alt figure

- Four plots in the plot layer, computed from the equations with the same seed (SEED 20261011) and the same call order as the alt script (bridge draws first, probes second), so the draws are the same. Asserts as in the alt: score 1.25, state 0.8, gamma 0.4, beta = -1 and 1, probes 8 and -6, mean 1 = tr J. Colours Okabe-Ito blue and vermillion, grey for the draws and runs.
- All equations through KaTeX at 7.5 pt: both lines of **a**, the three formulas under the boxes of **b** and its three equation lines, both lines of **c**, the Jacobian as a KaTeX bracket matrix, the probe values, the paired mean and `E[xi^T J xi] = tr(J) = 1`. Axis labels and in-plot labels with symbols (`gamma`, `log p_u - log p_0`, `contraction, beta = -1`, `expansion, beta = 1`, `master time u`, `probes N`, `mean of xi^T J xi`, `tr J`) are KaTeX too, set in the page. Tick numbers and the legend line samples are in the plot layer.
- Panel b: Velocity field, Transport PDE and Marginal are `indigo` (base model); Matched SDE and Same marginal are `full` (white, dashed); the legend is kit `legend()`, because both statuses occur without a band. In the alt the three solid boxes were blue; the grey of the original is not used.
- The legend of **a** (interpolant I, bridge draws, kernel) has its line samples in the plot layer and its words in the page.
- The plot of **d** keeps its alt position (axis bottom 2.5 mm above the axis of **c**), so the "probes N" label does not run into the closing note.

## Words

PyMuPDF word count of the PDF: alt 176, now 180. The four titles are gone (14 words); the count is higher because KaTeX splits formulas into more tokens than the mathtext of the alt (for instance `E[ζ ∣ q]` and the matrix cells). The text of the figure is the same.

## Not solved

Nothing in the figure. The audit trims listed in `alt/notes/figS_density.md` (second line of c, the "because" line in b, the three formula labels under the boxes of b) were not applied: they are the author's decision. Kit issues found on the way are in the report; the page carries the same local KaTeX style as `figS_ladder`. The PDF page is 178.14 x 116.42 mm (Chrome rounds to whole points).
