# Methods tables for fig_arch (2026-10-16)

Content that left `figs/fig_arch_g.html` for the word limit (60 words, at most 6 per label). Every number below comes from `figures/out/fig_arch.counts.json` (meta-device build, asserted against Parameter Lock v2 by `figures/alt/src/fig_arch.py`), from `code/training/models.py`, `code/training/configs/reference_2gpu.json` and from section 205 of the manuscript. Suggested home: the Methods subsection "Architecture and parameter counts" (it already holds the table of totals) and Supplementary Section S5. The original panels d (parameters per module) and e (pair-update options) are Tables 3 and 4 here; section 205 still cites them as "panel d" and "panel e" of the figure and needs the two cross-references changed to these tables.

## Table 1. Tensors and sizes along the routes of the figure

| Route | Tensor | Numbers per residue | Where |
|---|---|---:|---|
| Autoencoder input | atom37 coordinates, 37 slots x 3, centred, nm | 111 | encoder |
| | atom mask | 37 | encoder |
| | residue category, one-hot | 21 | encoder |
| | packet (sum) | 169 | encoder |
| Autoencoder bottleneck | latent | 8 | encoder output, decoder input, denoiser state |
| C-alpha skip | centred C-alpha position (atom slot 1), nm | 3 | packet to decoder |
| Decoder input | C-alpha + latent | 3 + 8 = 11 | decoder |
| Decoder output | atom37 coordinates, 37 x 3, nm | 111 | outputs |
| | residue logits | 21 | outputs |
| Denoiser input | flow state: C-alpha coordinates (rose) + latent (periwinkle) | 3 + 8 = 11 | input projection |
| | block times t_x and t_z, each multiplied by 1,000 and encoded to width 256 | 2 x 256 = 512 | time condition |
| | pair features: 30 distance bins (centres 1 to 30 angstrom) to 256; signed index separation (258 embedding rows of width 128) to 256; chain flag (2 rows of width 256) | 30, 128, 256 to 256 | pair builder |
| Inside the block | hidden stream h | 768 | all three networks |
| | pair stream | 256 | denoiser only |
| | condition | 256 | all three networks (encoder and decoder: learned constant, initialised at zero) |
| Denoiser output | coordinate velocity | 3 | head 768 to 3 |
| | latent velocity | 8 | head 768 to 8 |

## Table 2. Settings of the networks (reference configuration)

| Setting | Encoder | Decoder | Denoiser |
|---|---|---|---|
| Blocks | 12 | 12 | 14 |
| Width | 768 | 768 | 768 |
| Attention heads (width 64 each) | 12 | 12 | 12 |
| Input projection | 169 to 768 | 11 to 768 | 11 to 768 |
| Residue-index encoding | sinusoidal 256 to 768 | same | same |
| Condition | learned constant, 256 | learned constant, 256 | time embedding, 256 |
| Pair stream | none | none | 256, pair update in every layer (default) |
| Pair bias into attention | zero | zero | one linear map, 256 to 12 heads (no bias term) |
| Modulation (adaptive layer norm) | 256 to 6 x 768: shift, scale and gate for attention, the same three for feed-forward | same | same |
| Attention | QKV 768 to 2304, output 768 to 768, gated residual (sigmoid gate) | same | same |
| Feed-forward | 768 to 6144, split into value and gate of 3072, SiLU of the gate times the value, 3072 to 768, gated residual | same | same |
| Dropout, triangle layers | none | none | none |
| Heads | latent 768 to 8 | coordinates 768 to 111, residue 768 to 21 | coordinates 768 to 3, latent 768 to 8 |
| Pair update (denoiser) | | | layer norm, 256 to 512, GELU, 512 to 256, residual |
| Precision | trunk BF16; coordinates, losses, optimiser, averaged weights FP32 | | |

## Table 3. Parameters per component (original panel d, with the per-tensor rows)

| Component | Encoder | Decoder | Denoiser (pair update every layer) |
|---|---:|---:|---:|
| Input projection (encoder 169 to 768; decoder and denoiser 11 to 768) | 130,560 | 9,216 | 9,216 |
| Residue-index projection, 256 to 768 | 197,376 | 197,376 | 197,376 |
| Learned constant condition, 256 (encoder and decoder only) | 256 | 256 | 0 |
| Time MLP, 512 to 256 | 0 | 0 | 131,328 |
| Time MLP, 256 to 256 | 0 | 0 | 65,792 |
| Separation embedding, 258 by 128 | 0 | 0 | 33,024 |
| Separation to pair, 128 to 256 | 0 | 0 | 33,024 |
| Chain embedding, 2 by 256 | 0 | 0 | 512 |
| Distance bins to pair, 30 to 256 | 0 | 0 | 7,936 |
| Block modulation, 256 to 4608 (six vectors of 768), per block 1,184,256 | 14,211,072 | 14,211,072 | 16,579,584 |
| Block LayerNorm before attention, 768 (per block 1,536) | 18,432 | 18,432 | 21,504 |
| Block QKV, 768 to 2304, per block 1,771,776 | 21,261,312 | 21,261,312 | 24,804,864 |
| Block attention output, 768 to 768, per block 590,592 | 7,087,104 | 7,087,104 | 8,268,288 |
| Block LayerNorm before feed-forward, 768 (per block 1,536) | 18,432 | 18,432 | 21,504 |
| Block feed-forward in, 768 to 6144, per block 4,724,736 | 56,696,832 | 56,696,832 | 66,146,304 |
| Block feed-forward out, 3072 to 768, per block 2,360,064 | 28,320,768 | 28,320,768 | 33,040,896 |
| Block pair bias, 256 to 12, no bias term (per block 3,072) | 0 | 0 | 43,008 |
| Pair update LayerNorm, 256 (per update 512) | 0 | 0 | 7,168 |
| Pair update 256 to 512 (per update 131,584) | 0 | 0 | 1,842,176 |
| Pair update 512 to 256 (per update 131,328) | 0 | 0 | 1,838,592 |
| Final LayerNorm of the trunk, 768 | 1,536 | 1,536 | 1,536 |
| Latent head, 768 to 8 (encoder output; denoiser latent velocity) | 6,152 | 0 | 6,152 |
| Coordinate head (decoder 768 to 111; denoiser velocity 768 to 3) | 0 | 85,359 | 2,307 |
| Residue head, 768 to 21 (decoder only) | 0 | 16,149 | 0 |
| **Total** | **127,949,832** | **127,923,844** | **153,102,091** |
| Autoencoder (encoder + decoder) | **255,873,676** (sum of both columns) | | |

A block without a pair path holds 10,634,496 parameters; the pair bias adds 3,072 and each pair update adds 263,424 (512 + 131,584 + 131,328).

| Group | Encoder | Decoder | Denoiser | Share of denoiser |
|---|---:|---:|---:|---:|
| Feed-forward | 85,017,600 | 85,017,600 | 99,187,200 | 64.79 percent |
| Attention | 28,348,416 | 28,348,416 | 33,073,152 | 21.60 percent |
| Modulation | 14,211,072 | 14,211,072 | 16,579,584 | 10.83 percent |
| Pair stream | 0 | 0 | 3,805,440 | 2.49 percent |
| Input layers | 328,192 | 206,848 | 403,712 | 0.26 percent |
| Norms and heads | 44,552 | 139,908 | 53,003 | 0.03 percent |
| **Total** | **127,949,832** | **127,923,844** | **153,102,091** | 100 percent |

## Table 4. Pair-update options (original panel e)

Layers are numbered 1 to 14. The default updates the pair stream in every layer; a faded 14-cell strip of these three rows was drawn in an earlier build of the figure and dropped for the word limit.

| Option | Layers with a pair update | Denoiser parameters | Change from every layer |
|---|---|---:|---:|
| every layer (default) | all 14 | 153,102,091 | 0 |
| every second layer | 2, 4, 6, 8, 10, 12, 14 | 151,258,123 | -1,843,968 |
| none | none | 149,414,155 | -3,687,936 |

With no update the pair features still bias attention in every layer. Decoder plus denoiser (the pair a sampler loads, default option): 281,025,935.

## Table 5. Text removed from the figure and where it goes

| Removed text (exact) | Origin | Goes to |
|---|---|---|
| Autoencoder: 169 numbers per residue to 8 and back | dropped panel title a | caption, first sentence |
| Denoiser, 14 blocks, two heads | dropped panel title b (the object label "Denoiser" stays) | caption |
| Sequence block, all three networks | dropped panel title c | caption: "The same block, without the pair path, forms the encoder and the decoder" |
| atom37 coordinates 37 x 3 = 111; atom mask 37; category 21 | packet labels | caption list (sizes of the three blocks of the input strip), Table 1 |
| centred C-alpha (atom index 1), 3 numbers | skip label | caption list |
| shard: angstrom x 0.1 to model: nanometre | arrow label | caption list; already in section 202 |
| flow state 3 + 8 = 11 | decoder sub-line | caption; Table 1 |
| Parameters: encoder 127,949,832 + decoder 127,923,844 = 255,873,676 | line under panel a | Table 3 |
| width 768, 12 heads (encoder, decoder); 12 heads of 64, no triangle layers (block) | module sub-lines | Table 2 |
| state, index; state, index, chain; block times | arrow labels into b | Table 1 |
| Input projection 11 to 768; Pair builder: distance bins, separation, chain flag to 256; Time condition: 2 x 256 to 256 | sub-lines | Tables 1 and 2 |
| 768; pair 256; cond 256 on the arrows into the block | arrow labels | Table 1 (the figure keeps 768 and 256 at the inputs of panel c) |
| Velocity head 768 to 3 coordinates; Velocity head 768 to 8 latent | sub-lines | Table 2 |
| Sequence stream h | label | caption: "h, the hidden stream of width 768" |
| QKV 768 to 2304, 12 heads of 64; output 768 to 768, gated residual | attention sub-lines | Table 2 |
| 768 to 6144 to 3072 to 768; SiLU gate, gated residual | feed-forward sub-lines | Table 2 |
| Pair update 256 to 512 to 256 | sub-line (the words "denoiser only" stay) | Table 2 |
| pair bias, 256 to 12 | arrow label | Table 2 |
| Modulation: condition 256 to 6 x 768; shift, scale, gate | sub-lines and bus labels | Table 2 |
| x 12 (encoder, decoder), x 14 (denoiser) | bracket in c | caption; the figure keeps x12 and x14 on panels a and b |
| t_x 0.4375 and t_z 0.0625 | values beside the time bars | caption: "Example state: t_x = 0.4375, t_z = 0.0625" |
| pair update by layer; every layer; every second; none | faded strips (built, then removed) | Table 4 |
| Pictures: PDB 1MEL chain A. | first sentence of the footnote | caption source sentence: "Input strip: atom37 packet of residues 2 to 12 of PDB 1MEL chain A; distance tile: C-alpha distances of the toy frame" |

## Table 6. Text and content demoted from `fig_arch_h` (2026-10-16, palette G, block-pipeline rebuild)

`figs/fig_arch_h.html` has 130 words (limit 130). Tables 1 to 5 stay valid for everything the figure still draws. This table lists what the H version dropped relative to `fig_arch_g` (Table 5) and the caption sentences that must carry it. Sizes and counts are those of Tables 1 to 4.

| Dropped from the figure | Where it goes |
|---|---|
| Real atom37 packet strip of 1MEL chain A residues 2 to 12 (the `fig_arch_g` input glyph, with its sequence VQLQASGGGSV) | the three pills "Atom positions 111", "Atom mask 37", "Residue type 21" replace it; the strip and its colour code are described in `notes/fig_arch_g.md` |
| "Pair update, denoiser only" (the residual MLP 256 to 512 to 256 in front of the pair bias) | Table 2 (row "Pair update") and Table 4; caption sentence: "In the denoiser a residual update of the pair features precedes the pair bias in every layer." |
| Pair builder inputs other than distances: signed index separation (258 embedding rows of width 128, mapped to 256) and the chain flag (2 rows of width 256) | Table 1 (row "pair features"); caption sentence: "The pair builder also reads the separation along the chain and a same-chain flag." The figure shows only the distance tile |
| Pair builder sub-line "distances, spacing, chain flag" | Table 1; the figure keeps the name "Pair builder" and the arrow label "pair features, 256" |
| Time condition sub-line "two times to 256" | Table 1: each time is multiplied by 1,000 and encoded to width 256, the two encodings are joined to 512 and mapped by 512 to 256 to 256 |
| Sequence block sub-line "residues share information" and Gated feed-forward sub-line "updates each residue" | caption: "Each block lets residues exchange information (attention) and then updates each residue (gated feed-forward)" |
| Sizes of the zoom pills "Pair features 256" and "Condition 256" | the arrow labels of panel b carry them ("pair features, 256", "condition, 256") |
| "numbers" after the sizes of the pills (111, 37, 21, 8 of velocity, 3 of velocity) | the label "169 per residue" and the pill "Latent 8 numbers" fix the unit; caption: "Sizes are numbers per residue" |
| Chain letter in "Deposited reference: 1MEL" | caption: "Deposited reference: PDB 1MEL chain A (VHH, residues 2 to 133)" |
| Footnote sentence "Pictures: deposited 1MEL, toy interpolation." | caption source sentence: "The reference render is the deposited VHH of PDB 1MEL chain A. The toy frame is the straight interpolation at t_x = 0.4375 between Gaussian noise and the C-alpha atoms of the same chain (seed 7, noise 10 angstrom per coordinate, as in `struct/render_assets.py`), and the tile is the matrix of C-alpha distances of that frame, dark = near (up to 8.5 angstrom), pale lilac = 8.5 to 16.5 angstrom, white = beyond (plot script `plots/fig_arch_h.py`; share of cells 17.7 percent near, 47.7 percent middle, 34.6 percent beyond)" |
| Example block times t_x = 0.4375 and t_z = 0.0625 (bars in the G version) | caption: "Example times for the toy frame: t_x = 0.4375, t_z = 0.0625" |
| Meaning of t_x and t_z | caption: "t_x is the time of the coordinates, t_z the time of the latent" |
| Pill colours (no key in the figure, for the word limit) | caption: "pink, coordinates; mint, latent; lilac, pair features; cream, other numbers" |
| Training order of the two stages | caption: "The autoencoder is trained first and its encoder is then frozen; the denoiser learns on the latents that the frozen encoder returns. The decoder takes no part in the second stage (section 206)." |
| Encoder and decoder blocks have no pair path (pair bias is zero, condition is a learned constant) | caption: "The encoder and the decoder use the same block without the pair features; their condition is a learned constant." |
