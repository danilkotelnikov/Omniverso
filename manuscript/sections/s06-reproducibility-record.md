## Computational budget and derivations {#sec_s5}

The parameter counts of the base model, its compute per complex, the memory of the optimiser state and the rule that sets the number of updates are derived below. Coordinates are in nanometres inside the model and shards are in ångströms. {{SEC:sec_s4}} describes the code that these numbers come from.

**Parameter counts.** The counts come from building each network on the PyTorch meta device, which records shapes without allocating storage, and summing the tensor sizes. The reference configuration has width $w=768$, 12 heads of width 64, condition width 256, latent width 8, pair width $c=256$, 12 encoder and 12 decoder blocks and 14 denoiser blocks. A sequence block holds a modulation layer, two layer norms, a fused query-key-value map, an attention output map and a gated feed-forward pair of maps. A map from $a$ to $b$ numbers with a bias has $b(a+1)$ parameters, and a layer norm has $2w$. {{REF:tab_s6_block}} gives each group and its formula.

| Tensor group | Shape | Formula | Parameters per block |
|---|---|---|--:|
| Modulation, condition 256 to six vectors of 768 | 4608 by 256 and bias | $6w\,(256+1)$ | 1,184,256 |
| Two layer norms | 2 by (768 and 768) | $4w$ | 3,072 |
| Query, key, value | 2304 by 768 and bias | $3w\,(w+1)$ | 1,771,776 |
| Attention output | 768 by 768 and bias | $w\,(w+1)$ | 590,592 |
| Feed-forward in (value and gate) | 6144 by 768 and bias | $8w\,(w+1)$ | 4,724,736 |
| Feed-forward out | 768 by 3072 and bias | $w\,(4w+1)$ | 2,360,064 |
| **Block without pair path** | | sum | **10,634,496** |
| Pair bias (denoiser only) | 12 by 256, no bias | $12c$ | 3,072 |
| Pair update, layer norm | 256 and 256 | $2c$ | 512 |
| Pair update, 256 to 512 | 512 by 256 and bias | $2c\,(c+1)$ | 131,584 |
| Pair update, 512 to 256 | 256 by 512 and bias | $c\,(2c+1)$ | 131,328 |
| **Pair update** | | sum | **263,424** |

::: {custom-style="Table Caption"}
{{TAB:tab_s6_block}} Parameters per sequence block and per pair update. The encoder and decoder use the block without pair path. The denoiser adds the pair bias to every block and a pair update where the pair option asks for one.
:::

{{REF:tab_s6_modules}} adds the parts outside the blocks. The input map of the encoder reads a packet of 169 numbers per residue (111 centred coordinates, 37 atom flags and 21 residue categories); the decoder and the denoiser read 11 numbers, three coordinates and eight latent values. Each module has a map from the 256-wide sinusoidal residue index to 768. The encoder and decoder carry a learned constant condition of 256 numbers, and the denoiser derives its condition from two time encodings through two maps. The pair builder exists only in the denoiser. It maps 30 distance bins to 256 numbers, embeds 258 signed separations in 128 numbers and maps these to 256, and holds a two-row chain embedding of width 256.

| Part | Formula | Encoder | Decoder | Denoiser, every layer |
|---|---|--:|--:|--:|
| Blocks without pair path | $n_b\times 10{,}634{,}496$ | 127,613,952 | 127,613,952 | 148,882,944 |
| Pair bias | $14\times 3{,}072$ | 0 | 0 | 43,008 |
| Pair updates | $14\times 263{,}424$ | 0 | 0 | 3,687,936 |
| Input map | $768\,(n_{\mathrm{in}}+1)$ | 130,560 | 9,216 | 9,216 |
| Residue-index map | $768\times 257$ | 197,376 | 197,376 | 197,376 |
| Learned constant condition | 256 | 256 | 256 | 0 |
| Time maps, 512 to 256 and 256 to 256 | $131{,}328+65{,}792$ | 0 | 0 | 197,120 |
| Pair builder (bins 7,936; separation 33,024 and 33,024; chain 512) | sum | 0 | 0 | 74,496 |
| Final layer norm | $2w$ | 1,536 | 1,536 | 1,536 |
| Output heads | see caption | 6,152 | 101,508 | 8,459 |
| **Total** | | **127,949,832** | **127,923,844** | **153,102,091** |

::: {custom-style="Table Caption"}
{{TAB:tab_s6_modules}} Parameters per module of the reference size. The block counts $n_b$ are 12, 12 and 14. Heads: encoder latent 768 to 8 (6,152); decoder coordinates 768 to 111 (85,359) and residues 768 to 21 (16,149); denoiser velocities 768 to 3 (2,307) and 768 to 8 (6,152). The autoencoder total is 127,949,832 plus 127,923,844, which is 255,873,676.
:::

The pair-update option changes only the third row. The default puts an update in all 14 layers, the second option in layers 2, 4, ..., 14 and the third in none. With $n_u$ updates the denoiser has $149{,}414{,}155+263{,}424\,n_u$ parameters: 153,102,091 for $n_u=14$, 151,258,123 for $n_u=7$ and 149,414,155 for $n_u=0$. The pair features bias attention in every layer in all three cases. The published Proteina-Complexa denoiser has about 159 M parameters [@didi2026scaling]; the default count is 5,897,909 below it, or 3.71 percent. The pair updates hold 3,687,936 of 153,102,091 parameters, or 2.4 percent.

**Compute per complex.** Only matrix products are counted, at two operations per weight (one multiplication and one addition); additions, normalisation, the softmax and the gates are not. For a complex of $L$ residues, a denoiser of $K=14$ blocks has the forward cost

$$F_{\mathrm{fwd}}=K\left[32\,w^{2}L+4\,w\,L^{2}+(8c^{2}+2ch)\,L^{2}\right],$$

with $h=12$ heads. The first term is the sequence maps: query, key and value ($3w^2$ weights), output ($w^2$), feed-forward in ($8w^2$) and out ($4w^2$), which is $16w^2$ weights at two operations each. The second is attention, $2L^2w$ for the scores and $2L^2w$ for the weighted sum. The third is the pair update, two maps of $2c^2$ weights each on $L^2$ pairs. The fourth is the projection of the pair representation to the attention bias. We estimate the matrix-product training work in checkpointed blocks as four times their forward work: one forward pass, one recomputed forward pass and a backward pass of twice the forward cost. Operations outside these blocks are not recomputed by block checkpointing. The denoiser estimates below exclude the frozen-encoder forward pass, which is evaluated for every batch in the reference configuration; its work is about 0.0715, 0.0968 and 0.1228 TFLOP at lengths 300, 400 and 500. The four terms give four-times-forward estimates of 3.006, 5.203 and 7.998 TFLOP per complex at lengths 300, 400 and 500.

Three further terms of the implemented network lie outside the formula. The pair builder applies a 30-to-256 map and a 128-to-256 map on each pair. The input, index and output maps and the time network act once per residue or once per complex. The modulation layers act once per complex and add $K\cdot2\cdot256\cdot6w=33{,}030{,}144$ operations per forward pass. The first two terms add 1.0 percent. Including the modulation gives four-times-forward estimates of 3.036, 5.256 and 8.079 TFLOP. The autoencoder has no pair path; its 24 blocks, input and output maps and modulation layers give the last rows of {{REF:tab_s6_flop}}. The script `code/tools/flop_derivation.py` reproduces the table except for the modulation term, which it leaves out; it therefore prints 5.255 where the table gives 5.256. The core of the denoiser calculation is

```python
def denoiser_terms(L, K=14, w=768, c=256, h=12):
    return {"sequence": K * 32 * w * w * L, "attention": K * 4 * w * L * L,
            "pair_update": K * 8 * c * c * L * L, "pair_bias": K * 2 * c * h * L * L}
for L in (300, 400, 500):
    print(L, round(4 * sum(denoiser_terms(L).values()) / 1e12, 3))   # 3.006 5.203 7.998
```

| Term | Formula | 300 | 400 | 500 |
|---|---|--:|--:|--:|
| Denoiser sequence maps (GFLOP) | $32Kw^{2}L$ | 79.27 | 105.70 | 132.12 |
| Denoiser attention (GFLOP) | $4Kw\,L^{2}$ | 3.87 | 6.88 | 10.75 |
| Denoiser pair update (GFLOP) | $8Kc^{2}L^{2}$ | 660.60 | 1,174.41 | 1,835.01 |
| Denoiser pair bias (GFLOP) | $2Kch\,L^{2}$ | 7.74 | 13.76 | 21.50 |
| Denoiser forward cost $F_{\mathrm{fwd}}$ (GFLOP) | sum of the four rows above | 751.5 | 1,300.7 | 1,999.4 |
| Denoiser four-times-forward estimate (TFLOP) | $4F_{\mathrm{fwd}}$ | 3.006 | 5.203 | 7.998 |
| Pair builder (GFLOP) | $2\,(30+128)\,c\,L^{2}$ | 7.28 | 12.94 | 20.22 |
| Input, index and output maps, time network (GFLOP) | $2w\,(11+256+3+8)\,L+2\,(512\cdot256+256\cdot256)$ | 0.13 | 0.17 | 0.21 |
| Modulation layers (GFLOP) | $K\cdot2\cdot256\cdot6w$ | 0.033 | 0.033 | 0.033 |
| Denoiser four-times-forward estimate with the three rows above (TFLOP) | $4\times$ (forward cost plus the three rows) | 3.036 | 5.256 | 8.079 |
| Autoencoder forward cost (GFLOP) | $24\cdot32\,w^{2}L+24\cdot4\,w\,L^{2}$ plus input and output maps and modulation | 143.0 | 193.6 | 245.6 |
| Autoencoder four-times-forward estimate (TFLOP) | $4\times$ forward cost | 0.572 | 0.774 | 0.982 |

::: {custom-style="Table Caption"}
{{TAB:tab_s6_flop}} Floating-point operations per complex at padded lengths 300, 400 and 500 residues. The autoencoder input and output maps use the widths 169 (encoder packet), 256 (index encoding), 8 (latent), 11 (decoder input), 256, 111 and 21 (decoder outputs).
:::

**Optimiser state.** For each trainable parameter each card holds the FP32 value (4 bytes), the gradient (4 bytes) and the two Adam moments (8 bytes), which is 16 bytes. The moving average adds 4 bytes. The frozen encoder of the denoiser stage adds 4 bytes per parameter and nothing else, because it has no gradient or optimiser state. A checkpoint holds the parameters, the two moments and the average. With $P_{\mathrm{train}}$ trainable and $P_{\mathrm{frozen}}$ frozen parameters, the state on each card is $20\,P_{\mathrm{train}}+4\,P_{\mathrm{frozen}}$ bytes, and a run on $R$ ranks that holds $S$ bytes of shards in memory needs $R\,(S+20P_{\mathrm{train}}+4P_{\mathrm{frozen}})$ bytes of host memory. {{REF:tab_s6_bytes}} gives the figures at the reference size. Activations are not included.

| Quantity | Formula | Autoencoder stage | Denoiser stage |
|---|---|--:|--:|
| Trainable parameters $P_{\mathrm{train}}$ | {{REF:tab_s6_modules}} | 255,873,676 | 153,102,091 |
| Frozen parameters $P_{\mathrm{frozen}}$ | encoder | 0 | 127,949,832 |
| Weights, gradients and moments (bytes) | $16\,P_{\mathrm{train}}$ | 4,093,978,816 | 2,449,633,456 |
| Frozen encoder (bytes) | $4\,P_{\mathrm{frozen}}$ | 0 | 511,799,328 |
| Moving average (bytes) | $4\,P_{\mathrm{train}}$ | 1,023,494,704 | 612,408,364 |
| State per card (bytes) | $20\,P_{\mathrm{train}}+4\,P_{\mathrm{frozen}}$ | 5,117,473,520 | 3,573,841,148 |

::: {custom-style="Table Caption"}
{{TAB:tab_s6_bytes}} Memory of the optimiser state at the reference size, in bytes.
:::

**Update-count rule.** For allocated stage time $T_s$, set $N_s=\lfloor T_s/\bar t_s\rfloor$, where $\bar t_s=\frac13\sum_b t_{s,b}+c_s/I$. Here $t_{s,b}$ is the mean time of one complete update in length bucket $b$, $c_s$ is the time to write one checkpoint and $I=1{,}000$ is the checkpoint interval of the reference configuration. Compute each bucket mean from complete-update wall times after subtracting the corresponding `checkpoint_ms`, converting milliseconds to seconds. The supplied timing-summary means include checkpoint writes and must not be used directly. The term $c_s/I$ then adds the amortised checkpoint cost once. $N_s$ is calculated before launch and supplied through `--updates`. Multiplying the full forward matrix-product count, including modulation, by four gives estimates of 145.7, 252.3 and 387.8 TFLOP per update of 48 complexes at lengths 300, 400 and 500; these estimates exclude the frozen-encoder forward pass.
