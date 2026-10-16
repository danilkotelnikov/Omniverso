# Design E figures: status (2026-10-12)

Nineteen figures (14 originals, three split in two or three) are rebuilt in design E with the web kit. Nothing replaces the originals (`figures/out`) or the earlier alternatives (`figures/alt`). Outputs: `web/out/<key>.{pdf,png,html}`; copies in the session folder `Omniverso figures (design E)`.

Checked for all 19 (PyMuPDF on the PDFs): one page, 178 mm wide, no raster images, fonts Arial and KaTeX only, smallest text 5.6 pt, `overflowingCards` and `errors` empty in the build.

| Key | Height mm | Words | Panels |
|---|---|---|---|
| fig_system | 132.7 | 116 | a art, b flow, c pipeline |
| fig_landscape | 167.9 | 212 | a timeline, b matrix, c compute |
| fig_arch | 151.3 | 201 | a autoencoder, b denoiser, c sequence block |
| fig_state | 133.7 | 96 | a masks, b data pipeline |
| fig_training | 66.3 | 143 | a buckets, b one update |
| fig_flow | 111.8 | 84 | a clocks, b train and sample |
| fig_modules_1 | 160.9 | 108 | contact plan, interface-JEPA, guided steps |
| fig_modules_2 | 152.4 | 123 | maturation, pose judging, portfolio |
| fig_evidence | 143.9 | 183 | a to d |
| figS_math_1 to 3 | 111 to 114 | 134, 235, 326 | primers, derivatives, moved panels |
| figS_density, guidance, ladder | 116, 102, 55 | 234, 210, 118 | |
| figS_risk_1, 2; figS_uot_1, 2 | 90 to 105 | 167 to 204 | |

Per-figure notes with the dropped panel titles (for the captions), word counts and open points: `web/notes/<key>.md`.

## Decisions pending (author)

1. Panel letters in split figures: fig_modules_2, figS_risk_2, figS_uot_2, figS_math_2 and 3 keep the letters of the original (d to f and so on). A figure of its own should restart at a. Renumbering changes the captions and cross-references.
2. fig_modules_2 panel d has a status legend instead of chevron bands, because its two statuses sit in different rows.
3. figS_math_3 is about 330 words, above the 350-word plate limit with its equations; panel d is the clean cut.
4. figS_math_2 gradient arrows are dashed as in the original, and dashed also means full system in design E; a different line style for gradients is proposed in `notes/figS_math_2.md`.
5. The art palette alone uses six families (mint, apricot, rose, periwinkle, indigo, violet), over the limit of four per figure; the CDR loops could use one family.
6. Panel titles are out of the figures; the captions must carry them. fig_arch panel b no longer names "Denoiser" inside the figure.
7. The antibody art uses two different antibodies (1MEL VHH, 1VFB Fv); it is schematic and is labelled schematic by the figure.

## Kit backlog (not done)

Right-hand bracket; weighted tensor segments; mixed text and maths in one label; rotation for equations; top-aligned tile layout; modules shorter than about 7 mm; chip stroke 0.4 pt (should be 0.5); `f.gate`, `f.tag`, `f.dots`; the build report misreads the size of text inside the inlined plot SVG (real sizes are fine); `omni_art` mask overlay; `interface_contact` should return the epitope anchor.

Fixed in the kit during this pass: KaTeX index-size selector for the installed version, dashed groups, dashed `full` family and legend swatches, zero-size KaTeX spacer text. KaTeX renders at 1.21 times the stated size by default; pages that need the stated size add `.fig .katex{font-size:1em}` (see `figs/figS_math_1.html`).

## Adoption

Adopting a figure means: copy the PNG into `figures/out` under the manuscript key, update `captions/<key>.md` (lead sentence, panel letters, dropped titles), the `{{IMG}}` and `{{FIG}}` references, and rebuild both Word files. Not done for any figure.
