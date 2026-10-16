# fig_landscape, design E (web kit)

Files: `web/figs/fig_landscape.html`, `web/plots/fig_landscape.py` (plot layer `web/plots/fig_landscape.svg`), build output `web/out/fig_landscape.{html,pdf,png}`.
Build: `py -3 -B manuscript/figures/web/plots/fig_landscape.py`, then from `manuscript/figures/web`: `node build.mjs fig_landscape 178 design_tokens_E.json`. Size 178 x 167.9 mm (alt 178 x 170 mm). `overflowingCards` empty, `errors` empty. PDF: one page, Arial regular and bold only, no images.

## Dropped panel titles (for the caption)

| Panel | Title that was in the alt figure |
|---|---|
| a | Published systems by family and first public date |
| b | Reported capabilities of 21 generators |
| c | Published compute |

## What changed against the alt figure

- The three data graphics are matplotlib in one transparent plot layer (178 mm wide, cropped to the used height). Data, ordering, marks, row numbering, colours (Okabe-Ito blue and sky blue, family grey for the structure-prediction dots) and every assert are those of `alt/src/fig_landscape.py`; the landscape file and the table `tab_103_compute` are read at run time. Lane bands and gridlines use neutral greys (#F3F3F3, #DADADA) instead of the cool greys of design D.
- The kit adds: panel letters, with a flask beside **a** (its marks read the laboratory test: filled, half, open) and a computer beside **c** (GPU-hours are computation); the legend texts of the marks in **a** and **b**; the three note lines under **b**; the annotations "undated, 2025" and "GPU-hours, log scale". Panel **b** has no marker: it mixes both kinds of column. The markers are not explained inside the figure; the caption should say "flask: laboratory test, computer: computation".
- Titles are gone, so the lanes start 2 mm higher, the matrix header is 3 mm shorter and the three panels are at least 6 mm apart (the year labels of **a** end 6 mm above the top of **b** and **c**). The row pitch of **c** is 6.88 mm so that its axis sits on the bottom rule of **b**, as in the alt.
- Positions of the page texts come from the JSON `LEG` printed by the plot script (x from the left, distance from the top edge). If the layout constants in `plots/fig_landscape.py` change, paste the new JSON into the page.

## Words

PyMuPDF word count of the PDF: alt 227, now 212. The difference is the three titles (15 words). No string was changed.

## Not solved

1. The mark legend of **a** and **b** is circles in data colour, which the kit `legend()` (family swatches) cannot draw. The circles are in the plot layer and the texts in the page; the pair has to move together.
2. The kit label has no background. The page texts that sit on a lane band or on gridlines (`undated, 2025`, `GPU-hours, log scale`) get their background from a local helper in the page.
3. Panel **a** and the legend text "Laboratory test:" call the marker meaning in words; the flask beside **a** is a second signal and needs the caption sentence above.
4. The PDF page is 178.14 x 167.89 mm (Chrome rounds to whole points).
