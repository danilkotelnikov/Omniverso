# fig_state_g (grammar rebuild, 2026-10-16; revised for the type ladder, the word limits and the overclaim review of the evening)

Page `web/figs/fig_state_g.html`, plot layer `web/plots/fig_state_g.py` (+ `.svg`), render script `web/struct/render_fig_state.py` (group `state`), moved content `web/tables/fig_state.md`. Canvas 178 x 104.4 mm. Build order: `run_cx.py render_fig_state.py state`, `trim.py state`, `plots/fig_state_g.py`, `node build.mjs fig_state_g 178 design_tokens_E.json`, `qa_fig.py fig_state_g`.

## Message (one sentence)

Three nested residue masks, d within e within m, are drawn as a chosen toy example on the real fold of one VHH (a) and on its residue axis (b), next to the residues of the deposited chain that have positive occupancy.

## What each panel shows, and from what data

- **a** Four renders of the same VHH in one view (CDR loops left, the c1 convention without the antigen): residues with positive occupancy, then m, e and d. A residue inside the set is opaque (framework rose, CDR loop darker rose: the cx_common colours of the other renders); a residue outside it is a transparent ghost (silhouette kept, fill 78 % transparent). Loop names H1, H2, H3 on the first render, leaders to the middle residue of each loop. Data: PDB 1MEL chain A, first copy (chain B deleted, chain L deleted for these views), solvent, ligands, ions and hydrogens deleted; flat style of `cx_common.py`; layers `state__cov`, `state__m`, `state__e`, `state__d`, same camera.
- **b** The residue axis of the same chain, 148 sequence positions to scale (0.817 mm per position). Top: the loops as chosen sequence-index spans (H1 26 to 32, H2 52 to 57, H3 99 to 122, the spans of ASSETS.md; framework elsewhere; positions 134 to 148 a dashed gap). Row 1: positive occupancy, read from the entry (solid where the occupancy is above 0, dashed gap elsewhere). Under one "Full system" band: rows m, e and d, solid where the residue is in the set, dashed gap where it is not. A separate chip line, "d ≤ e ≤ m" and "base model: e=d=m" (indigo swatch, no second band), says that the implemented base model sets the three masks equal. Strip fills are the design-E rose fill (framework) and rose edge (loops); no other hex.
- **Real counts from the entry (PDB 1MEL, mmCIF of the RCSB, chain A, entity sequence of 148 positions).** 132 positions have coordinate records in the file (positions 2 to 133). Of these, 5 (positions 73 to 77, DNAKN, framework 3) have occupancy 0 and are listed in `_pdbx_unobs_or_zero_occ_residues`; 127 have positive occupancy. 16 positions have no coordinates: position 1 and positions 134 to 148 (a C-terminal extension, GRYPYDVPDYGSGRA). Every residue of the three loops has positive occupancy. The 73 to 77 note is also in `assets/pdb/1MEL_CA.cif`. In the figure the 5 and the 16 are both dashed gaps of the row "positive occupancy: 127 of 148"; the split is caption text (below).
- **Masks m, e and d are chosen, not annotation, and belong to the toy schema of the full system.** m = positions 2 to 131 (130 residues); e = 27 to 31, 52 to 56 and 97 to 106 (5 + 5 + 10 = 20; the last run starts two residues before H3, as in the alt script); d = 28 to 29, 54 to 55 and 99 to 106 (2 + 2 + 8 = 12); d within e within m is asserted in both scripts. The counts 130, 20 and 12 are those of the manuscript text; the positions mimic the offsets of the alt script (three runs in the loops) on the real sequence. The sets are written to `struct/out/state.masks.json` by the render script and read by the plot script.

## Claim-boundary text (in the figure, one line, 14 words)

"PDB 1MEL. Chosen masks and illustrative loop spans, not IMGT annotation. No Omniverso output."

## Caption text (moved out of the figure, exact)

- "130 is a chosen mask size, not the deposited chain length."
- "The deposited chain A has 148 sequence positions: 127 have positive occupancy; 5 more (positions 73 to 77) have coordinate records at occupancy 0; 16 have no coordinates (position 1 and positions 134 to 148). In the row of positive occupancy the 21 positions without it are dashed gaps."
- "The loops are chosen sequence-index spans (H1 26 to 32, H2 52 to 57, H3 99 to 122), not IMGT regions; no IMGT numbering was run for 1MEL."
- "Transparent residues in a and dashed gaps in b lie outside the set."
- "PDB 1MEL (camel VHH cAb-Lys3), chain A, first copy."
- "The masks m, e and d are chosen for this example with the counts of the text; they are not annotation of 1MEL. The implemented base model sets e = d = m (section 202); the three different masks belong to the full system."
- Names: "m assembled residues", "e transported residues", "d sequence-design residues" are on the rows; the card titles of a are the letters and "positive occupancy".
- Caption lead (20 words): "Nested residue masks d, e and m on one VHH, PDB 1MEL chain A: structure (a) and sequence axis (b)."

## Type, words, colours (limits of the evening)

- Type: panel letters 9 pt bold; card titles and the status band 7.5 pt bold; labels 7 pt; tick labels, axis title and the footnote 6.5 pt; symbols m, e, d and the relation 8.4 pt. PDF check: sizes 6.5, 7.0, 7.5, 8.4, 9.0 pt only; Arial, Arial Bold, Arial Italic, Arial Bold Italic only.
- Words: 60 in the PDF text, of which 2 are panel letters and 4 are tick numbers, so 54 besides ticks and letters; no label above 6 words (the chip line is 3 words); the footnote is 14 words.
- Colours: ink #111111, sub #444444, guide #777777 (leaders), line #222222 and full-system edge #555555 (strip outlines, dashes), rose fill #F6B9C8 and rose edge #C24E6E (strips), family names `full` (band) and `indigo` (chip swatch); structures in cx_common colours. No new hex.

## Panel titles dropped (for the caption)

E page: a "Three nested masks (schematic)", b "Data pipeline: source bytes to shards". The new figure has no panel titles.

## Words before and after

Alt 100, E page 94, first G draft 113, now 54 besides ticks and letters. Strings changed: "CDR1, CDR2, CDR3" of the E page are drawn as the loop names H1, H2, H3; the relation "d, e, m with a precedes-or-equal sign" is written "d ≤ e ≤ m" because that sign is not in Arial (the text defines it as an entry-by-entry comparison of 0/1 masks, which is what ≤ means there); the legend "base model / full system" became one "Full system" band plus the chip "base model: e=d=m" (review: the implemented base model has e = d = m, so m must not sit under a base-model band).

## Content that moved out of the figure

- The data pipeline (eight steps, exact text, status bands and order) is in `web/tables/fig_state.md`, suggested place a table under the first paragraph of section 204. Reason: a linear chain of 8 named steps without a drawn object fails the drop test; the paragraph already says it in words; the manuscript gives no counts per split, so no split bar can be drawn; T* is drawn in `fig_evidence` b.
- The caption lines above; E-page strings "padding lies outside m", "framework" and the axis title "sequence index of chain A" (the figure keeps "sequence index").

## QA

`qa_fig.py fig_state_g`: ink 15.3 % (ok), empty cells 6.2 % (ok), longest empty band 3.5 % (ok), blank rectangle 5.5 % (ok, close to the 6 % mark), type 6.5 pt (ok), smallest render 37.3 mm (ok), words 60, size 178.1 x 104.4 mm. PDF: one page, Arial family only, no text span overlaps (checked on the PDF), `overflowingCards` empty, page errors none. Builds and looks: six rounds (first draft; spacing and word count; loop leaders; zoomed crops; the evening type ladder, word limits and E-only colours; the overclaim fixes: one band, chip line, "positive occupancy", new footnote).

## Kit requests and local helpers

- The sign "precedes or equals" (U+2AAF) has no Arial glyph; either keep "≤" or give `MS()` a drawn symbol.
- Local CSS in the page overrides the kit sizes until `kit.css` carries the new ladder: `.fig .letter b` 9 pt, `.fig .state .st` 7.5 pt, `.fig .band b` 7.5 pt, `.fig .band span` 6.5 pt. Remove it when the kit is updated.
- Stacking: the page sets `.plots{z-index:3}` so the strips lie above the band; a kit option for layer order would remove that line.
- Local helpers in the page: `line()` (a hairline leader) and a hand-made `.sw fam-indigo` swatch for the chip line (the kit legend takes plain text only). No kit file was changed.

## Open points for the author and for the caption

1. **n_m = 130 is not the count of 1MEL.** The text (section 202) says panel b draws masks with n_m = 130, n_e = 20, n_d = 12, which are the illustrative counts of the alt script (IMGT 128 positions plus two insertions). The real chain has 132 positions with coordinate records and 127 at positive occupancy. I kept 130 as the author's number and chose m = positions 2 to 131; positions 132 and 133 (the last two residues, SS) and position 1 lie outside m, and the five occupancy-0 residues (73 to 77) lie inside m as drawn (the text allows modelled gaps in pretraining rows). Options: keep as drawn with the caption line "130 is a chosen mask size, not the deposited chain length", or change the text to real counts.
2. **Regions are chosen sequence-index spans, not IMGT.** The loops are the spans of ASSETS.md (H1 26 to 32, H2 52 to 57, H3 99 to 122; Chothia-like), so the renders of every figure match. No IMGT numbering (ANARCII or ANARCI) was run for 1MEL, and the figure does not label the spans IMGT.
3. **Cross-references in the text are stale.** Section 202 says "a to c draws the residue packet, the masks and the coordinate profiles" and "fig_state c shows the first two counts" (D = 1,427 and 1,430); section 203 says "fig_state, panel b" for the masks (correct for this figure). The residue packet is in fig_arch a, and the coordinate profiles have no panel. `{{IMG:fig_state}}` stands in section 204 under the data-pipeline paragraph, but the figure no longer shows the pipeline; the image tag should move to section 202 (after "Masks and the state schema"), and section 204 should carry the table instead. I did not edit sections.
4. **ASSETS.md needs a row** (not edited, outside my write list): group `state`, entry 1MEL, chain A, first copy (chain B deleted; chain L deleted for the views), solvent, ligands, ions, hydrogens deleted; numbering = label_seq_id = author number = chain.residues[k - 1]; loops H1 26 to 32, H2 52 to 57, H3 99 to 122 (chosen spans); layers cov (positive occupancy), m, e, d, same camera, residues outside the set at transparency 78 %; masks from `struct/out/state.masks.json`; the masks are chosen, not annotation.
5. **Colour match.** The flat renders show framework about #FFD7E8 and loops about #E15A80 (ChimeraX flat lighting brightens the nominal rose #F6B9C8 and #C24E6E); the strips use the nominal E values, as the swatches of the other figures do. A remap of the E values will move the strips but not the PNG renders.
6. **Reading to guard against**: the picture does not show which residues a trained model would transport or redesign, and the 1MEL positions are not a CDR-design recommendation. The footnote says so in 14 words; the caption lines above carry the rest.
