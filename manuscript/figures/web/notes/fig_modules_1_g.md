# fig_modules_1_g, grammar rebuild (2026-10-16, revised after the overclaim read)

Files: `web/figs/fig_modules_1_g.html`, `web/plots/fig_modules_1_g.py` (+ `.svg`), `web/struct/render_fig_modules_1.py` (group `fm1`, output `struct/out/fm1__ins*.png`, `index.fm1.json`), `web/tables/fig_modules_1.md`, `web/tables/fig_modules_2.md`, this file. Output `web/out/fig_modules_1_g.{html,pdf,png}`, 178 x 149 mm, 4 panels (a to d). Verdict used: B, a numerical pictorial around real structure data.

Build: `py -3 -B manuscript/figures/web/plots/fig_modules_1_g.py`; `py -3 -B manuscript/figures/web/struct/run_cx.py manuscript/figures/web/struct/render_fig_modules_1.py fm1`; `py -3 -B manuscript/figures/web/struct/trim.py fm1`; from `figures/web`: `node build.mjs fig_modules_1_g 178 design_tokens_E.json`; from the repo root: `py -3 -B manuscript/figures/web/qa_fig.py fig_modules_1_g`. Five build and look rounds (E-size type, tags and key, new type ladder, box fixes, overclaim fixes).

## Message in one sentence

Contact plan, Interface-JEPA and a guided step are drawn on the residues of one deposited complex (PDB 1MEL) and on small computed sketches, and none of it is model output.

Lead sentence for the caption (19 words): "The contact plan, Interface-JEPA and a guided step are drawn on the residues of one deposited complex, PDB 1MEL." Suggested sentences of the figure note:

- **a.** Minimum heavy-atom distance between each VHH residue (chain A, columns) and each lysozyme residue (chain L, rows) of PDB 1MEL. The map covers the full chains. Cells at or below 4.5 Å are native contacts (55 residue pairs, 18 VHH residues, all inside CDR-H1, H2 and H3); the 24 epitope residues are marked on the antigen axis. These are native contacts of a deposited complex, not predicted contacts. The proposed contact plan of section 207 is a soft plan between movable antibody residues and the requested epitope residues; the map is neither that plan nor a prediction of it. The render shows the interface, with the contacting residues as sticks. The three loops H1, H2 and H3 carry the colours of the three illustrative blocks of panel b.
- **b, Interface-JEPA (illustration).** The strips share the antibody-residue axis of panel a. In the visible context the dashed gaps are the masked units. The strip "illustrative CDR mask" holds the three CDR loops as three target blocks; the manuscript fixes no masking scheme, and the choice of CDR loops is this figure's illustration. The online encoder and the predictor feed a placeholder glyph for the prediction (dashed); the target encoder, a moving average of the online encoder, passes no gradient and gives the target latent glyph (solid); the two are compared. The seven cells of each latent row are schematic: they are not 8 (the autoencoder latent per residue) and not 256 (the representation width of Table 207).
- **c, toy.** One guided step on a computed toy, drawn twice. The dot is the state. The black arrow is the capped guidance increment of section 208 only (h kappa alpha d, alpha = min(1, trust radius / ...)); the grey arrow is an illustrative base drift (a step of the learned field f_theta with an arbitrary length), drawn from the same point and not added to the black one. The dashed ellipse is the increment trust region, the set of increments whose norm in the decoder-feature metric G is at most the trust radius; the grey curves are utility contours. Left, the increment lies inside (alpha = 1). Right, the uncapped increment (dashed arrow) leaves the region and the cap shortens it to the boundary (alpha = 0.57 in this toy).
- **d, toy.** Eight weighted particles before and after a deterministic midpoint resampling illustration (cumulative weights against the midpoints (k + 0.5) / N_p, no random draw); disc area is weight, and lines join each new particle to its ancestor. In the toy the effective sample size is 2.96, below N_p / 2 = 4, the trigger of section 208. This is not the stratified scheme of section 208 and is not a run of it.

Check against section 208 (plot code vs text): the guided increment is "Delta_guide = h kappa alpha d" with "alpha = min(1, Delta_G / (h kappa sqrt(d^T G d) + eps))" and "the cap holds the metric norm of the increment at or below the trust radius Delta_G". The plot draws `d = G^-1 grad U`, `alpha = min(1, 1 / ||step||_G)` with epsilon neglected and Delta_G = 1, and asserts that the black arrow ends on the boundary of the ellipse when alpha < 1. The black arrow is therefore the capped guidance increment only. "The guided field adds a preconditioned utility direction to the learned master-time field f_theta", so the total step of the sampler would be the sum of the grey and black parts; the figure does not draw that sum. The word "illustrative" in the legend marks that the grey arrow has no length or direction taken from a model.

## What each panel shows, and from what data

| Panel | Content | Data |
|---|---|---|
| a, map | 127 x 132 cells, full chains | PDB 1MEL (RCSB entry, cached by ChimeraX as `Downloads/ChimeraX/PDB/1mel.cif`). Chain A, VHH, residues 2 to 133 present (132); chain L, lysozyme, residues 1 to 127 present (127); first copy only (chains B and M ignored); protein residues only, hydrogens and solvent ignored. Cell value: minimum distance over all heavy-atom pairs of the two residues. Contact and epitope threshold 4.5 Å as in `struct/ASSETS.md`. Computed: 55 contact cells, 24 epitope residues (equals the ASSETS count), 18 contacting VHH residues. The script asserts both counts and that every contacting VHH residue lies in H1, H2 or H3 |
| a, columns | CDR-H1, H2, H3 | residues 26 to 32, 52 to 57, 99 to 122 (sequence index; equal to the deposited numbering for this chain), as in ASSETS |
| a, render | interface close-up | `render_fig_modules_1.py`, group `fm1`: ChimeraX flat style from `cx_common`, same orientation as group `c1` (antigen left, VHH right, CDR3 faces the antigen). Loops H1, H2, H3 coloured as in the strips; sticks for the 18 contacting VHH residues (loop colour) and the 24 epitope residues (apricot) |
| b, strips and glyphs | context, illustrative CDR mask, latent glyphs | the same residue axis as the map; the glyphs (rows H1, H2, H3, seven cells each) are drawings of a tensor with a schematic cell count, not data |
| c | two sketches | toy: utility `U` an anisotropic Gaussian, decoder metric `G` with semi-axes 14 and 4.6 (trust radius 1 in the G-norm), `d = G^-1 grad U`, `alpha = min(1, 1 / ||step||_G)`; step norms 0.72 and 1.75 give alpha = 1 and 0.571 |
| d | eight particles | toy weights (0.50, 0.04, 0.02, 0.28, 0.03, 0.06, 0.04, 0.03); ESS = 1 / sum of squares = 2.96; midpoint resampling gives offspring counts (4, 0, 0, 3, 0, 0, 1, 0) |

## Claim boundary (grammar rule 15)

Figure footnote (14 words): "PDB 1MEL native contacts, not predicted. Masks and sketches are illustrations. No Omniverso output." Local labels: "Native distance, Å" (title of the colour key in a, which keeps the quantity and the unit), "illustrative CDR mask" and "prediction placeholder" (b), "Toy" (c and d; the legends say "guidance" and "resample"). The status band "Full system designed" now sits between panel a and panels b to d and covers b, c and d only; panel a is a measurement on a deposited structure and is not a designed module. Further boundaries for the caption: the target blocks (the three CDR loops) are an illustration, because section 207 fixes no masking scheme; the sketches in c and d are computed toys with invented parameters, not results; nothing is a prediction, a benchmark or evidence of function.

## Panel titles dropped from the figure (for the caption)

a: Contact-plan antigen conditioning. b: Interface-JEPA predicts masked latents. c: Guided steps and particle resampling (in the rebuild c is the guided step and d the particles). Panel letters a, b, c of the E page become a, b, c, d. The local labels above replace the titles inside the figure.

## Words and type

Design E page: 108 words in the PDF. Rebuild: 83 tokens in the PDF = 59 labels + 14 footnote + 6 tick numbers (50, 100, 50, 100, 4.5, 20) + 4 panel letters. At most 3 words per label, 2 per arrow. Words added by the review (local labels, longer legend names) were paid for by dropping "state" (twice), "weighted", "resampled", the panel label "Native distances" (the key title "Native distance, Å" carries it and keeps the unit) and "masked units" from the predictor box; the local labels of c and d are the single word "Toy". Type: PDF fonts Arial regular, bold and italic only; sizes 9 (letters), 7.5 bold (box names, antigen, VHH, "Full system"), 7 (labels), 6.5 (ticks, key numbers, footnote, "designed"); the smallest is 6.49 pt. `build.mjs` prints `textPt` 4.88 for the plot layer; that is the known misreading of text inside the inlined plot SVG, the PDF has no text under 6.49 pt. The kit still has the old sizes, so the page overrides letter, card title and band sizes in a page-local `<style>` block.

## Colours (all from design E or Okabe-Ito)

Design-E values: apricot fill `#F8CC98` and edge `#C9772A` (map ramp and contacts, epitope comb, epitope sticks in the render), mint edge `#2F8F78` and rose edge `#C24E6E` (label text "antigen" and "VHH"), grey fill `#EEEEEE` and edge `#6B6B6B`, rule grey `#8A8A8A`, guide `#777777`, sub `#444444`, ink `#111111`, violet edge `#7B4FC4` (block H2). Okabe-Ito: sky blue `#56B4E9` (block H1), blue `#0072B2` (block H3). Four hue families (apricot; mint and rose in the render; the blue-violet block family counted as one) plus grey. The block colours are set in `plots/fig_modules_1_g.py` (`BLOCK`), in the page (`BLOCK`) and in `struct/render_fig_modules_1.py` (`BLOCK`); if the remap changes them, change the three dictionaries together and re-render group `fm1`. Colour is never alone: map and render carry H1, H2, H3 in text; the strips and latent rows rely on order and position. A colour-vision check (CIELAB distance, Machado matrices) gives for sky-violet, sky-blue and violet-blue distances of 65, 26 and 48 for normal vision and, in the worst case (deuteranopia), 29, 25 and 10; the violet and blue blocks are then close, and the names H2 and H3 and the order carry the difference.

## Content moved out of the figure

All moved text is in `tables/fig_modules_1.md` (numbered lists with the exact E-page strings, now also the strings dropped in this revision). fig_modules_2 is demoted to `tables/fig_modules_2.md` (a contract table with inputs, operations, outputs and implementation status, quoted from sections 201, 209, 210, 211 and 212, and the exact E-page strings of panels d, e, f); it is not drawn.

## QA output

```
figure            ink %  cells %  band %  blank %  type pt  render mm  words  size mm
fig_modules_1_g    12.6      8.8     2.4      3.2      6.5       66.0     83  178.1 x 149.2
                     ok       ok      ok       ok       ok         ok
renders mm 66.0, 79.9
```

`overflowingCards` empty, `errors` empty. The two embedded rasters are the map (66 mm, cells repeated 6 x 6 so that no viewer smooths a cell edge) and the render (79.9 mm). Mark that needs a reason: box area per word. Online encoder and target encoder have 15 x 7.6 mm for 2 words (57 mm2 per word, ok); "predictor" has 16.5 x 7.6 mm for one word (125 mm2 per word, over the mark of 60). The word needs 14 mm at 7.5 pt bold, so a single-word box cannot be smaller than about 80 mm2; it is kept at the width of the box row. PDF page 178.14 x 149.2 mm (Chrome page rounding, as for all pages).

## Kit requests and local helpers

- Type ladder as kit variables: letter 9 pt, card title 7.5 pt, band 7.5 and 6.5 pt (the page overrides with `.fig .letter b`, `.fig .card .t`, `.fig .band b` and `span`).
- `f.state` has a white fill, so it hides plot-layer content under it; the frames of c and d and their legends are drawn in the plot layer, the frame of the render is `f.state`. A `fill:false` option would remove the workaround.
- `f.tag` (small white box with a coloured outline and a bold name, plus a leader to an anchor and a dot): written as a local helper `tag` in the page.
- `.plots image{image-rendering:pixelated}` in the page keeps cell edges of the map crisp in the PNG; in the PDF the map is an embedded image whose cells are repeated 6 x 6.
- `f.module` box padding is reset after creation (`style.padding`) because the kit padding does not fit a 7.6 mm box with two lines at 7.5 pt.

## Open points

1. The masking scheme is an illustration. Section 207 names no scheme, and the E page hatched one CDR-H2 loop. The rebuild masks the three CDR loops as three target blocks, labelled "illustrative CDR mask". All 18 contacting VHH residues of 1MEL lie in those loops, so the visible context contains no contacting residue; a milder mask is a one-line change of `CDR` and `BLOCK` in the three scripts. The picture does not show that Interface-JEPA masks CDR loops.
2. The map holds distances of full chains; the proposed contact plan of section 207 is a soft weight in [0, 1] between movable antibody residues and the requested epitope residues. The figure says "native" and "not predicted", and the caption must not call the map the plan.
3. The guided-step toy and the particle toy use invented parameters (printed by the plot script). No toy number is printed in the figure; the caption suggestion gives alpha = 0.57 and ESS = 2.96 and can drop them.
4. The status band covers panels b to d (solved after the review). If the author wants the status of panel a stated, the caption can say "deposited structure".
5. The CIF is read from the ChimeraX download cache (`Downloads/ChimeraX/PDB/1mel.cif`) because `figures/assets/pdb` holds C-alpha files only. The script tries `figures/assets/pdb/1MEL.cif` first; copying the entry there makes the plot layer reproducible.
6. Lines for `struct/ASSETS.md` (not edited, outside my write list): group `fm1`, layer `ins`: 1MEL interface close-up (chains A and L, first copy), cartoon with sticks for the 18 contacting VHH residues (H1 29 to 32, H2 53, 54, 55, 57, H3 101 to 108, 111, 118) and the 24 epitope residues; loops H1, H2, H3 in `#56B4E9`, `#7B4FC4`, `#0072B2`; anchors `cdr_h1`, `cdr_h2`, `cdr_h3`, `epitope`, `antigen`, `vhh` in `fm1.anchors.json`. Contacts are heavy atoms within 4.5 Å of the other chain.
7. The overclaim read (grammar rule 25) was done; the fresh-eyes visual pass and the author's look are still to do.
8. The 1MEL VHH and the interface render are cut by the camera at the right edge of the frame; the frame is drawn so that the cut reads as a window.
