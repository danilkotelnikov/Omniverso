# AbLang: an antibody language model for completing antibody sequences

> Source: According to PubMed (PMCID PMC9710568, PMID 36699403). DOI: [10.1093/bioadv/vbac046](https://doi.org/10.1093/bioadv/vbac046). Bioinformatics Advances, 2022.

## Abstract / summary
General protein language models summarize sequence semantics into representations useful for predictive methods, but an antibody-specific model may be more powerful for antibody-specific problems such as restoring residues lost to sequencing errors. **AbLang** is a language model trained on antibody sequences in the **Observed Antibody Space (OAS)**. It restores missing residues better than IMGT germlines or the general protein LM **ESM-1b**, does **not require knowledge of the germline**, and is **~7× faster than ESM-1b**. A key motivation: **>40% of OAS sequences are missing the first 15 amino acids** (~80% are missing >1 residue at the N-terminus; ~1% contain ≥1 ambiguous residue).

## Method / architecture
- Two AbLang models trained separately: **one for heavy, one for light chains**. Each consists of **AbRep** (creates representations) + **AbHead** (predicts per-position amino-acid likelihoods).
- Implemented in **PyTorch 1.8.1**, inspired by HuggingFace Transformers 3.0.2. **AbRep follows RoBERTa** but uses a learned positional embedding (max length 160): **12 transformer blocks, 12 attention heads each, inner hidden size 3072, hidden size 768**. AbRep yields **res-codings (768 values per residue)**. **AbHead** follows RoBERTa's head model (hidden size 768).
- **Masked-language-modeling training.** Per sequence, 1–25% of residues selected; of these 80% masked, 10% randomly mutated, 10% unchanged. Heavy model: **20 epochs, batch size 8192**. Light model: **40 epochs, batch size 4096**. Adam optimizer, linear warm-up over 5% of steps, peak LR **0.0002**, cosine LR decay, weight decay 0.01, dropout/layer-norm rate 0.1.

## Representations (3 kinds)
1. **res-codings** — 768 values per residue (residue-specific predictions).
2. **seq-codings** — 768 values per sequence (mean of res-codings; fixed length, no alignment needed; for sequence-specific predictions).
3. **Per-position amino-acid likelihoods** (from AbHead) — for engineering / residue restoration.

t-SNE of AbLang vs ESM-1b seq-codings (10,000 naïve + 10,000 memory B-cell sequences): both separate by V-gene family, but AbLang forms **finer/smaller clusters**, shows clearer naïve-vs-memory separation, and orders memory B cells by gradual mutation increase (suggesting AbLang encodes mutation order).

## Datasets
- All sequences seen **≥3 times** in OAS (as of **October 2021**) downloaded; heavy & light clustered separately by identical CDR3 then by 70% identity over the whole sequence with **Linclust** (longest sequence kept per cluster).
- Training sets: **14,126,724 heavy** and **187,068 light** sequences. Evaluation sets: **100,000 heavy** and **50,000 light**.
- Test set for restoration: 100 complete sequences for each of **20 heavy and 42 light** human V alleles → **2,000 heavy + 4,200 light** sequences.

## Benchmark results (numbers)

### Restoring N-terminus residues (positions 1–30 masked, IMGT numbering via ANARCI)
- **IMGT germlines and AbLang ≈ comparable**, both restoring the **first 15 positions** with ~**96% (light)** and ~**98% (heavy)** accuracy.
- **ESM-1b far worse: 54% (light) and 64% (heavy)**.
- AbLang needs no germline knowledge (IMGT method requires correct germline determination).

### Restoring randomly scattered missing residues (1, 5, or 10 masked in the V-region)
- **AbLang is more accurate than both IMGT germlines and ESM-1b** for heavy and light chains.
- **Speed:** AbLang processes **100 sequences in 6.5 s** vs **ESM-1b's 44.9 s** (4 cores, Intel Core i7-10700) — ~7× faster.

### Restoring an unknown number of N-terminus residues (ANARCI length vs AbLang first-residue likelihood)
- Tested N-terminus lengths from 8 shorter to 2 longer than ANARCI's standard length (accounts for indels and CDR1 length 5–12).
- If the first 15 positions are missing, **ANARCI-given length is correct for only 1 heavy sequence and 21.3% of light chains**.
- **Restoring once with AbLang → correct residue count for 98.7% (light) and 97.6% (heavy)**.
- **Restoring twice → 99.1% (light) and 99.9% (heavy)**.
- ANARCI is highly inaccurate when ≥9 residues missing (cannot account for indels, e.g., the common deletion at position 10).

## Discussion / significance
- Accurate N-terminus restoration **more than doubles** usable antibody sequence data (sequences with missing residues are usually discarded; ~80% of OAS data is missing ≥1 N-terminal residue).
- Beating the IMGT-germline baseline (which predicts the unmutated sequence) implies predictions are **input-sequence-specific**, not just the most-common residue.
- ESM-1b struggles with longer end regions (more combinatorial possibilities, no antibody-specific context) but beats the IMGT baseline on random single residues — useful for restoring a few residues in general proteins.

## Limitations
- t-SNE observations (germline / cell type / mutation-order encoding) are **only indicative**; future work needed.
- Paper demonstrates one use case (residue restoration); broader antibody discovery/design applications left to future work.

## References / acknowledgments (condensed)
Built on / compared to OAS, IMGT/GENE-DB germlines, ESM-1b (general protein LM), RoBERTa, Linclust, ANARCI, t-SNE. AbLang released as a freely available Python package.
