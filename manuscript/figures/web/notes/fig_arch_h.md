# fig_arch_h (block pipeline in palette G), 2026-10-16

Page `web/figs/fig_arch_h.html`, plot layer `web/plots/fig_arch_h.py` (+ `.svg`), tables `web/tables/fig_arch.md` (Table 6 appended); build `web/out/fig_arch_h.G.{html,pdf,png}`, 178 x 163.3 mm. No new structure render: the two pictures are existing G assets, `anat__vhh` and `series__t1` (`struct/out_G/`, groups anat and series, already indexed). Built with `node build.mjs fig_arch_h 178 design_tokens_G.json`.

## Message (one sentence)

The base model is two networks in two stages: an autoencoder that squeezes each residue's 169 numbers into 8 (and keeps 3 coordinates for the decoder), and a denoiser that takes a noisy 11-number state and predicts how to move it through 14 repeated Sequence blocks, one of which is drawn in full.

## Ten-second test (PNG shrunk to 30 percent of its size, 1260 px wide)

A stranger says: "Two rows of boxes. The top row takes a protein's atom numbers, packs them into 8 numbers per residue and rebuilds the atoms. The bottom row takes a noisy copy of the protein and, through a big block repeated 14 times, outputs how the coordinates and the 8 numbers should move. The lower panel opens one block: attention and a feed-forward step on a stream of 768 numbers." That is the intended message. Two things a stranger may ask and the figure does not answer by itself: why the top row's "8 / residue" reappears as "8" in the bottom row (answered on the page by the dashed arrow and the note "training: frozen encoder latent of a structure, mixed with noise"). The pill colours are now named by the colour key at the foot of the page (atom positions, latent, pair, other data).

## What each panel shows, from what data

| Panel | Shows | Data |
|---|---|---|
| a Autoencoder (stage strip, 255,873,676 parameters) | Reading order 1 to 3. Step 1: the residue packet as three pills, "Atom positions 111", "Atom mask 37", "Residue type 21", 169 per residue; a left fan-in from the deposited reference, a right fan-in into the Encoder. Step 2: Encoder x12 (sub-line "compresses all residues", stack of offset copies = repeat). Latent pill "Latent", "8 / residue". Step 3: Decoder x12 (sub-line "rebuilds all residues"). Bypass from the atom-positions pill over the encoder to the decoder, labelled "3 coordinates kept". Outputs: "Atom positions 111" and "Residue scores 21". | Counts: section 205 and `code/training/models.py`: encoder input 111 + 37 + 21 = 169; latent 8; the decoder reads the centred C-alpha position (atom slot 1, 3 numbers) plus the latent (`atoms[:, :, 1]`, `Decoder.input = Linear(3 + latent_width)`), and returns 37 x 3 = 111 coordinates and 21 logits; 12 blocks each. Parameters: encoder 127,949,832 + decoder 127,923,844 = 255,873,676 (Table 3). Picture: `anat__vhh`, deposited VHH of PDB 1MEL chain A, CDR loops up, labelled "Deposited reference: 1MEL", 20.4 mm wide; it is an input reference, no arrow leaves the model towards it. |
| b Denoiser (stage strip, 153,102,091 parameters) | Reading order 4 to 8. Step 4: noised frame (picture, label "Noised 1MEL") to the split pill "Noisy state, 11 per residue" = 3 (pink, coordinates) + 8 (mint, latent), arrow "projected to 768". Step 5: C-alpha distance tile (label "C-alpha distances") to "Pair builder" (sub-line "distances, offsets, chain"), arrow "pair features, 256". A dashed grey arrow runs from the Latent pill of panel a to the 8 part of the noisy state with the note "training: frozen encoder latent of a structure, mixed with noise". Step 6: pill "Block times t_x, t_z" to "Time condition", arrow "condition, 256". Step 7: one tall "Sequence block x14" that all three arrows enter (stack of copies = repeat). Step 8: "Velocity heads, predict how to move", two output pills "Coordinate velocity 3" and "Latent velocity 8". Two dashed zoom lines from the Sequence block to panel c. | Picture `series__t1`: C-alpha spheres of 1MEL chain A at t_x = 0.4375 on the straight path from Gaussian noise (seed 7, noise 10 angstrom per coordinate), labelled "Noised 1MEL" on the page (the earlier label "Toy interpolation" was removed by the redaction below): the frame is on the straight path, drawn by the render script, and is not model sampling and not a training batch. Tile (`plots/fig_arch_h.py`): the 132 x 132 C-alpha distances of the same frame (same seed, same draws, same scale as `struct/render_assets.py` group series, so it is the distance map of the picture above it), each distance binned to the nearest of the 30 centres 1 to 30 angstrom as `FlowDenoiser` does; three classes, up to 8.5 angstrom (navy), 8.5 to 16.5 (pale lilac), beyond (white); shares 17.7, 47.7 and 34.6 percent. Counts: state 3 + 8 = 11, width 768, pair width 256, condition 256, 14 blocks, heads 768 to 3 and 768 to 8 (section 205; Tables 1 to 3). Parameters 153,102,091 (Table 3). The pill sizes are drawn from the numbers, not to scale (the 3 and 8 parts of the state are in proportion 3 : 8). |
| c One Sequence block, enlarged (pair update not drawn) | Hidden stream 768 runs straight through two residual additions; Attention reads it and receives the pair features as a bias ("pair bias"); Gated feed-forward reads it again; Modulation, driven by the condition, feeds both halves (shift, scale, gate); the stream leaves as "Updated stream". | Specification only (section 205, `SequenceBlock.forward` in `code/training/models.py`); no data. The block drawn is the denoiser's: encoder and decoder use it without the pair path (caption, Table 6). |

Colour code (drawn as a colour key at the foot: atom positions, latent, pair, other data): pale pink, coordinates; pale mint, latent; pale lilac, pair features; cream, other numbers (mask, residue type, residue scores, hidden stream, block times, condition). Indigo with white bold names, tool blocks (the implemented base model); two indigo stage strips; cream step badges with black outline. Palette G names only (`palepink`, `palemint`, `palelilac`, `grey`, `indigo`) plus the two token greys `#0A0A0A` and `#777777`; the tile uses `RAMP` of `plots/pal.py`.

## Redaction of 2026-10-16

The author ordered that every line saying a figure is 'not an Omniverso result' (toy, illustration, hypothetical, chosen numbers, no Omniverso output) is deleted from the figures. Sources (PDB entries, tools) stay credited. Numbers that stay are provisional. The caption states what the picture shows. The statuses proposed, not implemented, implemented and designed stay. On this page the footnote is now 'Unconditional base model.' (the sentence 'No Omniverso output is shown.' is gone) and the picture label 'Toy interpolation' is 'Noised 1MEL'. The page names its pictures by source: 'Deposited reference: 1MEL' (the VHH of PDB 1MEL chain A) and 'Noised 1MEL' (a frame on the straight path from Gaussian noise to the deposited C-alpha atoms, seed 7). The caption states that the parameter counts belong to the specified networks, and that the page shows no trained weights.

The base model takes no antigen, hotspot or format token and none is drawn; the 1MEL picture is the VHH chain alone. The tile is derived from the noised frame by an arrow from its caption.

## Titles and text moved to the caption or to tables

Panel titles are the stage strips ("Autoencoder", "Denoiser") and the frame title "One Sequence block, enlarged"; no further title was dropped. Everything else that left the figure is listed with its destination in `tables/fig_arch.md`, Table 6 (the Pair update, the other pair-builder inputs, the sub-lines removed for the word limit, the source sentence for the pictures and the tile, the example times, the colour sentence, the training order, the encoder and decoder remark).

## Words, before and after

Alt 220; E page 201; `fig_arch_g` 60 (grammar of that day); this page 153 by `qa_fig.py` on 2026-10-16. The earlier count of 130 (limit of BRIEF-H for a block schematic) no longer holds: the colour key, the pair-builder sub-line, the latent unit, the frozen-encoder note and the panel c qualifier were added after it. The limit is exceeded by 23 words; the lead decides whether the page is accepted at 153 or whether the colour key (7 words) and the training note (10 words) go back to the caption.

## QA output (`py -3 -B manuscript/figures/web/qa_fig.py fig_arch_h.G`)

Current output (2026-10-16): ink 29.0 %, empty cells 8.8 %, longest empty band 1.9 %, blank rectangle 3.0 %, smallest type 6.5 pt, smallest render 20.4 mm (both renders), words 153, size 178.1 x 163.3 mm; all marks ok. The earlier record (ink 28.4 %, 130 words, blank rectangle 4.7 %) is superseded. Type sizes in the PDF at the last full check: 6.55, 7, 7.5, 8.4, 9 pt; fonts Arial, Arial Bold, Arial Italic only (not re-checked after the last edits).

Grammar marks that need a reason:
- White space: the Sequence block is a tall navy slab (24 x 54.5 mm) so that the three lane arrows enter it straight; its inside is empty by design (its job is told by the zoom below). Free regions of 65 x 22 mm at the right of the top of panel b and of 38 x 15 mm at the lower right of panel c stay under the 6 % mark; no decoration was added to fill them.
- Box area per word (old rule 3, 60 mm2): not applicable to the H grammar; the tool blocks are larger than text needs because they are the saturated objects of the Fig. 8 grammar.
- Colour-vision rule: pale pink coordinates and pale mint latent are never the only difference between two things; each pill carries its name and size, and the split pill carries "3" and "8".

## Kit requests and local helpers

Local in the page: the type-ladder override of the kit CSS (letters 9 pt, group title 7.5 pt bold ink, pill line height 1.22, pill and stage sub-captions 6.55 pt because a CSS 6.5 pt comes out at 6.49 pt in the PDF); `strip()` (stage strip with two lines: name bold, parameter count plain; it uses `<i>` for the second line because `.stage span` in the kit CSS also matches a nested span and would rotate it again); the split state pill (two abutting `f.pill` with half-rounded corners and two text labels on top). Notes on the kit: `f.pill` does not parse `$..$` maths in `sub` (I pass `MS()` output); `f.tool` with `repeat` draws the stack copies down and to the right (the arrow into the bypass must end at the front block); `f.stage` takes only one text span. No kit file was edited.

## Open points

Still open:

1. Section 205 ("Parameter counts") still cites "panel d of fig_arch" and "Panel e"; these are Tables 3 and 4 of `tables/fig_arch.md`. The reference "{{REF:fig_arch}}a to c" matches panels a (autoencoder), b (denoiser) and c (enlarged block). Sections are out of bounds for the figure workspace.
2. `struct/ASSETS.md` and `notes/fig_arch_g.md` give the noise of the series renders as about 7.95 angstrom; `struct/render_assets.py` (group series) and the G index use 10.0 angstrom (the N(0, I) in nm of the code). The tile follows the render (10 angstrom). The ASSETS sentence is stale.
3. Both stage strips are indigo (implemented base model). If the lead wants distinct stage hues, the two `strip()` calls take another family (`purple`, `maroon`, white text) and nothing else changes.
4. The page is at 153 words, above the 130 of BRIEF-H (see Words).

From REVIEW-H1 (section 1), for the caption or the manuscript text, not drawn:

5. The caption states the unit: the sizes on the page are numbers per residue (the input pills say 169 per residue and the latent says 8 / residue; the state, velocity and output pills carry no unit). The encoder and the decoder read all residues in context (full self-attention over residues, no pair features), so the latent of a residue depends on the whole complex.
6. The Noisy state's picture shows only the 3 coordinate numbers per residue; the 8 latent numbers have no picture. The caption says so.
7. The pair builder sums three terms in the code (binned C-alpha distance, separation along the chain, same-chain flag; `models.py:324-328`). The page shows the distance tile and the sub-line "distances, offsets, chain". The caption names the three terms.
8. Panel c omits the pair update. In the reference configuration (`pair_option: "every_layer"`) every one of the 14 denoiser blocks updates the pair features before attention. The panel title says "pair update not drawn"; the caption states it and the encoder and decoder use the block without pair features.
9. The training note describes a convex interpolation, not an addition: the latent state is (1 - t_z) times the clean latent plus t_z times noise, and the encoder is frozen. The caption gives the formula (section 205 line 51; section 206 line 3).
10. The caption states that 255,873,676 and 153,102,091 are parameter counts of the specified networks built without weights; no trained weights exist (HANDOFF.md). The base model draws no sample: the sampler and the master clock belong to the full system (section 205 line 5), and the page no longer shows a sampling line.
11. `tables/fig_arch.md` Table 6 still says 'no key in the figure' and keeps the dropped footnote sentence; re-sync Table 6 with the page.
