# BepiPred-3.0: Improved B-cell epitope prediction using protein language models

> Source: PubMed / PubMed Central (PMC9679979). DOI: [10.1002/pro.4497](https://doi.org/10.1002/pro.4497). Attribution per PubMed terms.

## Abstract

B-cell epitope prediction tools are of great medical and commercial interest due to their applications in vaccine development and disease diagnostics. The introduction of protein language models (LMs), trained on unprecedented large datasets of protein sequences and structures, taps into a powerful numeric representation that can be exploited to accurately predict local and global protein structural features from amino acid sequences only. BepiPred-3.0 is a **sequence-based** epitope prediction tool that, by exploiting LM embeddings, greatly improves prediction accuracy for both **linear and conformational** B-cell epitope prediction on several independent test sets. By carefully selecting additional input variables and an epitope residue annotation strategy, performance was further improved. The tool can predict epitopes across hundreds of sequences in minutes and is freely available as a web server and standalone package.

## Background / Motivation

- B-cell epitopes are split into **linear** (sequential) and **conformational** (discontinuous, brought together by folding). ~90% of B-cell epitopes are conformational, though most contain at least a few sequential residue stretches.
- Epitopes are typically in solvent-exposed regions; features such as hydrophobicity, secondary-structure propensity, protrusion indices, and local amino acid composition affect epitope likelihood.
- Structure-based tools generally outperform sequence-based tools, but structures are often unavailable. AlphaFold/AlphaFold-Multimer are accurate but computationally costly and limited for novel families.
- Protein LMs (here **ESM-2**) give numeric representations that capture signals between residues far apart in primary sequence — useful for discovering conformational epitopes.

## Methods

### Model architecture and features
- Core final model is a **Feed-Forward Neural Network (FFNN)** trained on **ESM-2 residue embeddings** (single-residue vector of size **1,280**; no sliding window applied).
- Compared encodings: sparse (size 21/residue), BLOSUM62 (size 21/residue; with 8 neighbors → 189-dim), and ESM-2 embeddings (1,280-dim).
- Architectures compared: Random Forest Classifier (RFC, baseline), FFNN, CNN, LSTM.
- Additional engineered inputs: **NetSurfP-3.0 predicted RSA** (relative solvent accessibility) and **protein sequence length**. Target = position-wise binary epitope/non-epitope labels.
- Training: 5-fold cross-validation, Adam optimizer, batches of 4 antigens, up to 75 epochs, early stopping on both validation cross-entropy and AUC. Final prediction is an **ensemble of the 5 fold models** (averaged probabilities for AUC; majority vote for threshold metrics). Default classification threshold = **0.1512**.

### Training data
- Epitope residues defined from antibody–antigen crystal structures: an antigen residue with ≥1 heavy atom **<4 Å** from any antibody heavy atom is labeled epitope.
- Datasets (resolution <3 Å, R-factor <0.3, PDB before 29 Sep 2021):
  - **BP2** (BepiPred-2.0 set): 776 antigens → 238 after epitope collapse at 95% identity → BP2HR 190 (70% redundancy reduction).
  - **BP3** (updated): 1,466 antigens → 603 (BP3) → BP3HR 398.
  - **BP3C50ID**: redundancy reduction at 50% identity + epitope collapse → **358 antigens, 5,011 epitope residues (ratio 0.134)**. This is the final training dataset.
- **Epitope collapse strategy**: epitopes from all sequences in an MMseqs2 cluster are grafted onto the cluster representative — significantly improved performance (p < 0.001).

### Test sets
- **TS1**: 5 antigens (from BepiPred-2.0 paper, re-annotated).
- **TS2**: 15 antigens.
- **IEDB external test set**: linear epitopes from IEDB mapped to source proteins; after removing >20% identity to training → **3,560 sequences, 8,818 epitope residues**.

## Benchmark Results (key numbers)

### Architecture / encoding comparison on TS2 (15 antigens, BP3C50ID training)
| Model | AUC | AUC10 | MCC | Recall | Precision | F1 | Accuracy |
|---|---|---|---|---|---|---|---|
| RFC (BLOSUM62) | 0.620 | 0.103 | 0.135 | 0.600 | 0.247 | 0.350 | 0.578 |
| FFNN (BLOSUM62) | 0.641 | 0.111 | 0.152 | 0.718 | 0.243 | 0.363 | 0.521 |
| **FFNN (ESM-2)** | **0.762** | **0.209** | 0.309 | 0.698 | 0.342 | 0.459 | 0.688 |
| CNN (ESM-2) | 0.758 | 0.178 | 0.304 | 0.623 | 0.360 | 0.457 | 0.718 |
| LSTM (ESM-2) | 0.756 | 0.178 | 0.288 | 0.560 | 0.367 | 0.443 | 0.733 |

- Switching BLOSUM62 → ESM-2 embeddings gave statistically significant AUC gains (**p < 0.001**) for FFNN, CNN, and LSTM. The simple FFNN on single-residue ESM-2 embeddings beat CNN/LSTM, indicating ESM-2 embeddings already encode sequence-neighborhood context.

### Feature engineering on TS2 (FFNN, ESM-2)
| Model | AUC | AUC10 | MCC |
|---|---|---|---|
| FFNN | 0.762 | 0.209 | 0.309 |
| FFNN (+ NetSurfP-3.0 RSA) | 0.770 | 0.205 | 0.310 |
| **FFNN (+ SeqLen)** — final | **0.771** | 0.196 | 0.332 |
| FFNN (+ RSA + SeqLen) | 0.774 | 0.199 | 0.327 |

- Adding sequence length improved AUC 0.762 → 0.771 (p = 0.010). The RSA + SeqLen combo (0.774) was marginally better but dropped due to compute cost; **+SeqLen** is the deployed web-server model. A negative Spearman correlation (−0.58) was found between antigen length and epitope-residue ratio.

### Benchmark vs predecessors (3 test sets)
| Model | AUC (TS1) | AUC (TS2) | AUC (IEDB) | Method |
|---|---|---|---|---|
| BepiPred-1.0 | 0.573 | — | — | HMM |
| BepiPred-2.0 | 0.596 | 0.668 | 0.523 | RFC |
| **BepiPred-3.0** | **0.738** | **0.771** | **0.663** | Protein LM |

- On TS1, AUC rises 0.57 → 0.60 → 0.74 across versions 1.0/2.0/3.0. BepiPred-3.0 gains ~10% (TS2) and ~14% (IEDB) AUC over 2.0. (Note: BepiPred-2.0 TS2 performance may be inflated by training overlap.)

### Benchmark vs structure-based tools (epitope3D 45-antigen test set, surface residues, RSA >15%)
| Model | AUC (surface only) |
|---|---|
| **BepiPred-3.0** | **0.71** (0.75 incl. non-surface) |
| Epitope3D | 0.59 |
| BepiPred-2.0 | 0.58 |
| Seppa-3.0 | 0.55 |
| Discotope-2.0 | 0.51 |
| Ellipro | 0.49 |

- Surprisingly, the sequence-based BepiPred-3.0 (AUC 0.71) **outperformed the structure-based epitope3D (0.59)** and other structure tools.

## Web server
- Input: protein sequence(s) in FASTA. User sets epitope threshold (default 0.1512) or top-N residue candidates. Outputs: FASTA with epitopes capitalized, a CSV of probabilities, and an interactive HTML GUI (limited to first 40 sequences) with a threshold slider. IEDB-style evaluation used a moving-average window of size 9 on probability outputs.

## Limitations / Discussion
- Performance (~75% AUC) is likely **underestimated** due to limited experimental antibody–antigen structures; many "false positives" may be unlabeled true epitopes (a positive-unlabeled, PU, learning problem).
- Future directions: structure-based embeddings (on solved or AlphaFold structures); encoding **antibody sequences together with the antigen** to predict antibody-specific epitopes (currently not done).
- NetSurfP-3.0 itself uses (earlier, ESM-1b) embeddings to predict RSA.
