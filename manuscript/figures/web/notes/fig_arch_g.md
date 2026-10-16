# fig_arch_g (grammar rebuild, verdict C), 2026-10-16, revised after the Astra overclaim review

Page `web/figs/fig_arch_g.html`, plot layer `web/plots/fig_arch_g.py` (+ `.svg`), tables `web/tables/fig_arch.md`; build `web/out/fig_arch_g.{html,pdf,png}`, 178 x 125.6 mm. No new structure render was needed (no `render_fig_arch.py`): the two renders are existing assets, `anat__vhh` and `series__t1`.

## Message (one sentence)

The encoder produces eight latent values; decoding also uses three retained C-alpha coordinates per residue. (15 words; second caption sentence: the denoiser moves the 11-number state through one repeated block.)

## What each panel shows, from what data

| Panel | Shows | Data |
|---|---|---|
| a | One tensor route: input strip, encoder (stack of 12), latent strip, decoder (stack of 12), output strips. The three C-alpha rows are carried past the encoder to the decoder on a skip. At the left, beside the input, the deposited VHH labelled "Deposited reference: 1MEL A"; no arrow joins it to anything, and no arrow leaves the decoder outputs. | Input strip: the real atom37 packet of residues 2 to 12 of PDB 1MEL chain A (VHH, sequence VQLQASGGGSV; chain A has 132 residues, numbered 2 to 133, no alternate locations), read from files.rcsb.org with urllib into `scratch/webfig/fig_arch_g/1MEL.pdb`. 111 centred coordinates (nm), 37 atom-mask entries, 21 category entries (one-hot). Centring (revised): on the centroid of all present atoms of the whole chain A (all 132 residues), angstrom x 0.1, then the first 11 residues are drawn; the strip is a slice of the whole-chain tensor. The code centres the whole complex, so for the VHH-lysozyme complex the origin would sit about 1.5 nm from the VHH centroid used here; the figure uses the VHH alone as its object. Atom slot order is the AlphaFold atom37 order and category order is ARNDCQEGHILKMFPSTWYV, 20 = unknown (the shards fix only the C-alpha at slot 1 and categories 0 to 20; open point 3). Cells: rose = atom absent (value 0), deep rose = positive coordinate, grey = negative coordinate; mask and category: dark cell = 1. Output strips and latent strip are flat tints, no values (they would be model output). The render is `anat__vhh` (CDR loops up). |
| b | The denoiser: a toy interpolation frame and its 11-number state, distance tile, the two block times, three builder modules, the repeated block, two velocity heads, outputs 3 and 8. | Frame, labelled "Toy interpolation": `series__t1`, C-alpha spheres of 1MEL chain A at t_x = 0.4375 on the straight path from Gaussian noise (seed 7, sigma 7.95 A, as in `struct/ASSETS.md`); it is not model sampling and not the noise of a training batch. Distance tile: the 132 x 132 C-alpha distances of the same frame (the plot script repeats the noise rule of `render_assets.py`, group series, and prints sigma 7.95 A), binned to the nearest of the 30 centres 1 to 30 A as the denoiser does; three colour classes: up to 8.5 A (violet), up to 16.5 A (pale violet), beyond (white). Bars: t_x = 0.4375 and t_z = 0.0625 (values in the caption). The pair tile after the pair builder, the hidden stream and the condition strip are generic glyphs, not data. |
| c | One block expanded: hidden stream with two residual plus nodes, pair stream with its residual update and its bias into attention, gated feed-forward, condition bus through a modulation module. | Specification only (section 205, `code/training/models.py`); no data. |

Glyph code: rose = coordinates, periwinkle = latent, violet = pair, mid grey = hidden stream, light grey = discrete (mask, category, logits), grey cards = modules. Three hue families plus grey, no status band (the whole figure is the base model; the footnote says so). Glyph heights are schematic: 0.75 x sqrt(channels) mm for labelled tensors (111, 37, 21, 8, 3), fixed 5.5 mm for the hidden stream, 12 mm square for the pair tile; columns are residues (1.8 mm pitch, 11 residues drawn).

Counts kept and checked against section 205 and `code/training/models.py`: 169 = 111 + 37 + 21; decoder input 3 + 8 = 11 (in Table 1 and the caption; the figure shows the 3 and the 8 separately); flow state 11 = 3 + 8; depths x12 (encoder, decoder) and x14 (denoiser); width 768 and pair width 256 at the inputs of panel c.

## Claim boundary (in the figure, one line of 8 words)

"Base model, unconditional. No Omniverso output is shown."

The base model takes no antigen, hotspot or format token: none is drawn, and the footnote names the base model as unconditional. The two pictures and the two data glyphs carry their own source labels (reference render: "Deposited reference: 1MEL A"; frame: "Toy interpolation"); the input strip and the distance tile are computed from the 1MEL chain A coordinates (caption sentence: "Input strip: atom37 packet of residues 2 to 12 of PDB 1MEL chain A; distance tile: C-alpha distances of the toy frame"). The structure at the left of panel a is a reference beside the input, not a reconstruction, and nothing in the figure is the output of a trained network.

## Panel titles dropped (for the caption)

- a: "Autoencoder: 169 numbers per residue to 8 and back" (no object label kept)
- b: "Denoiser, 14 blocks, two heads" (the short bold object label "Denoiser" stays)
- c: "Sequence block, all three networks" (the dashed zoom lines from the card "Sequence block" identify c)

## Words, before and after

Alt 220; E page 201; first G build 121 (type 5.8 to 6.8 pt); previous build 59; this build 60 by `qa_fig.py` (fitz words in the PDF: 3 panel letters, 8 in the footnote, 49 in the drawing; the 11-letter sequence counts as one word because the letters sit at a 1.8 mm pitch; at 2.0 mm or wider the PDF text extractor splits it into letters). The review added "Deposited reference: 1MEL A" (4) and "Toy interpolation" (2) and the footnote lost "Pictures: PDB 1MEL chain A." (5). No box or label has more than 4 words; the longest are "Pair update, denoiser only" and "Deposited reference: 1MEL A".

## Content that moved out of the figure

Exact text and destinations are in `web/tables/fig_arch.md`, Table 5 (all removed strings), with the settings in Table 2, tensor sizes in Table 1, parameter counts in Tables 3 and 4. Caption items to write: first sentence (message above); colour sentence "rose, coordinates; periwinkle, latent; violet, pair; grey, hidden stream, mask, category and logits"; sizes of the three input blocks (coordinates 111, mask 37, category 21, 169 in all); "the decoder reads 3 + 8 = 11 numbers"; "the same block without the pair path forms the encoder and the decoder; x12 in the encoder and the decoder, x14 in the denoiser"; example state "t_x = 0.4375, t_z = 0.0625"; the distance tile shows the 30 distance bins of the frame, dark violet near; centred C-alpha at atom slot 1 and the unit change (shards in angstrom, model in nm) as one caption sentence each; the source sentence for the input strip and the tile (see claim boundary). The removed footnote text "Pictures: PDB 1MEL chain A." goes into that source sentence.

## QA output (`py -3 -B manuscript/figures/web/qa_fig.py fig_arch_g`)

ink 12.2 %, empty cells 16.2 %, longest empty band 2.9 %, largest blank rectangle 4.4 %, smallest type 6.5 pt (6.55 in the PDF), smallest raster 20.9 mm (renders 20.9 and 22.0 mm), 60 words, one page, 178.1 x 125.6 mm, fonts Arial, Arial Bold, Arial Italic only; all marks ok. No two text boxes overlap (fitz word boxes). `overflowingCards` empty, page errors empty. Colours: every hex in the page and in the plot SVG is a design-E value (checked by script). Type sizes in the PDF: 6.55, 7, 7.5, 8.4, 9 pt.

Grammar marks that need a reason:
- Box area per word (rule 3, 60 mm2): 42 to 111 mm2 (Pair update 42, Pair builder 62, Time condition 67, Sequence block 67, Velocity heads 70, Encoder and Decoder 75, Gated feed-forward 84, Pair-biased attention 101, Modulation 100, Input 111). The cards are as small as the 7.5 pt bold text allows; the 60 mm2 mark was set for 6.2 pt type and cannot hold with the new ladder.
- Pair tile and condition strip are 12 mm on the long side (the glyph minimum); latent, state and velocity strips are 19.8 mm.
- White space: a void of about 44 x 28 mm remains at the lower left of panel b (below the hidden-stream route), 4.4 % of the area; under the 6 % mark. A faded 14-cell strip of the pair-update options filled it in an earlier build and cost 7 words; it was removed for the word limit and sits in Table 4 and in the caption items.
- The word count is at the limit (60 of 60); any added label needs another to go.

## Kit requests and local helpers

Local in the page: type-ladder override (`.fig .letter b` 9 pt, `.fig .card .t` 7.5 pt, `.fig .card .s` 7 pt; the kit CSS is still on the old ladder); `strip`, `tile`, `stateStrip` (residue strip with column separators, pair tile), `card` with a stack of offset cards for repeats (grammar rule 6), raw SVG rect and line helpers. In the plot layer: cells as compound paths (one path per colour class, no seams). Kit requests: a `f.strip` and `f.stack` helper, a stacked-card option in `f.module`, and the type ladder in `kit.css`. A 6.5 pt CSS size comes out at 6.495 pt in the PDF and fails a 6.5 pt mark; use 6.55 for the floor.

## Open points

1. Section 205 ("Parameter counts") cites "panel d of fig_arch" and "Panel e"; those panels are now Tables 3 and 4 of `tables/fig_arch.md` (they were already not drawn in the E version). The two cross-references need changing; not done here (sections are out of bounds).
2. The example time pair (t_x = 0.4375, t_z = 0.0625) and the frame come from the master-clock frame u = 0.25 of fig_flow, but the base model draws no sample. Here they stand only as one valid pair of training times on the straight path (training draws t_x and t_z independently and uniformly); the caption should say "example state" or "toy interpolation", not "step of sampling".
3. The atom37 slot order and the category order are the AlphaFold ones; the manuscript and `SPECIFICATION.md` fix only slot 1 = C-alpha and categories 0 to 20. If the shards use another order, only the row pattern of the input strip changes.
4. Glyph heights are schematic (stated above); the thin latent strip is not 8/169 of the packet in height. The caption should not claim scale.
5. The reference render beside the input can be removed without touching the rest; it costs 4 words.
6. The strip of 11 residues is the beginning of one chain; the figure does not say that the model reads whole complexes (up to 500 residues in a batch). Caption item.
