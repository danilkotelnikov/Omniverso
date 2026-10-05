# ABlooper: fast accurate antibody CDR loop structure prediction with accuracy estimation

> Source: PubMed / PubMed Central (PMC8963302). DOI: [10.1093/bioinformatics/btac016](https://doi.org/10.1093/bioinformatics/btac016). Attribution per PubMed terms.

## Abstract

Antibodies are central to the immune system and widely used as biotherapeutics; their antigen-binding function and structural variation concentrate in the six **complementarity-determining regions (CDRs)**, the most important and most variable being **CDR-H3**. ABlooper is an **end-to-end equivariant deep-learning** tool for CDR loop structure prediction that rapidly predicts CDR loop structure with high accuracy and provides a **confidence estimate** for each prediction. On the Rosetta Antibody Benchmark, ABlooper makes predictions with an average **CDR-H3 RMSD of 2.49 Å**, which drops to **2.05 Å** when considering only its 75% most confident predictions.

## Background / Motivation
- Overall antibody structure is similar and predictable; the hard part is the sequence-variable CDR loops, especially CDR-H3.
- Deep learning (AlphaFold2, RoseTTAFold) uses equivariant networks + attention to learn directly from atom coordinates. Antibody-specific tools: DeepH3 and the improved DeepAb (both predict inter-residue geometries fed into energy minimization).
- ABlooper instead **directly predicts loop atom coordinates** using **E(n)-Equivariant Graph Neural Networks (E(n)-EGNNs)**, chosen for speed and simplicity.

## Methods

### Model architecture and features
- **Five E(n)-EGNNs, each with 4 layers, trained in parallel.**
- Predicts positions of **N–Cα–C–Cβ backbone atoms** for all six CDR loops + two anchor residues per end.
- Input geometry: residues evenly spaced on a straight line between anchors (EGNNs need a starting geometry).
- Per-node features = **41-dimensional vector**: one-hot amino-acid type, atom type, which loop the residue belongs to, plus sinusoidal positional embeddings (distance to anchors).
- **Losses**: RMSD (structural similarity) + an L1 loss on inter-atom distances (5 terms: N–Cα, Cα–C, C–N, Cα–Cβ, etc.) to keep backbone distances physical.
- Each of the 5 EGNNs trained independently to minimize RMSD vs crystal; **outputs averaged** for the final prediction; L1 loss applied to the averaged structure.
- Two-phase training: (1) RMSD only, RAdam optimizer, until convergence; (2) add L1 loss (weight 1.0), Adam, early stopping.
- **Loop relaxation**: restrained energy minimization with AMBER14 force field + harmonic potential (spring constant 10 kcal/mol) keeping backbone near predicted positions; OpenMM Langevin integrator. Slight accuracy loss but ensures physical plausibility.

### Training data
- Extracted from **SAbDab** (PDB antibody structures), resolution better than 3.0 Å, no missing CDR backbone atoms; CDRs defined by **Chothia** numbering.
- **3,438 training structures** (sequence redundancy allowed in training to expose the model to identical sequences with different conformations); **100 validation** structures (random); test = **49 antibodies (Rosetta Antibody Benchmark, RAB)**. No identical CDR sequences shared across train/test/validation.
- Secondary test set: **114 antibodies (SAbDab Latest Structures, SLS)**, resolution <2.3 Å, CDR-H3 ≤20 residues (added to SAbDab Nov 8 2020 – May 24 2021).
- ABodyBuilder built framework models (excluding templates ≥99% identity); ABlooper remodels CDRs on those.

## Benchmark Results (mean CDR RMSD in Å)

### Rosetta Antibody Benchmark
| Method | CDR-H1 | CDR-H2 | CDR-H3 | CDR-L1 | CDR-L2 | CDR-L3 |
|---|---|---|---|---|---|---|
| AlphaFold2 | 0.84 | 0.99 | 2.87 | 0.53 | 0.49 | 0.95 |
| ABodyBuilder | 1.08 | 0.99 | 2.77 | 0.69 | 0.50 | 1.12 |
| DeepAb | 0.83 | 0.93 | **2.44** | 0.50 | 0.44 | 0.85 |
| **ABlooper** | 0.92 | 1.01 | **2.49** | 0.62 | 0.52 | 0.97 |
| ABlooper unrelaxed | 0.90 | 1.03 | 2.45 | 0.61 | 0.51 | 0.93 |

### SAbDab Latest Structures
| Method | CDR-H1 | CDR-H2 | CDR-H3 | CDR-L1 | CDR-L2 | CDR-L3 |
|---|---|---|---|---|---|---|
| ABodyBuilder | 1.24 | 1.07 | 3.25 | 0.88 | 0.57 | 1.03 |
| DeepAb | 1.00 | 0.82 | 2.49 | 0.59 | 0.45 | 0.90 |
| **ABlooper** | 1.14 | 0.97 | 2.72 | 0.74 | 0.55 | 1.04 |
| ABlooper unrelaxed | 1.14 | 0.99 | 2.66 | 0.73 | 0.54 | 1.01 |

- ABlooper beats homology-based ABodyBuilder on most CDRs (biggest gain on CDR-H3) and matches AlphaFold2 / DeepAb for all CDRs except CDR-H3, where **ABlooper and DeepAb outperform AlphaFold2**. (Caveat: AlphaFold2 likely saw some RAB structures in training; DeepAb may have seen SLS structures.)
- Little to no correlation between ABodyBuilder framework error and CDR prediction error.

### Confidence / accuracy estimation
- Because ABlooper predicts **five structures per loop**, the **average RMSD between the five predictions is a confidence measure**: agreement → likely correct; disagreement → likely inaccurate.
- Filtering: a **1.5 Å inter-prediction RMSD cut-off** on RAB reduces average CDR-H3 RMSD from **2.49 → 2.05 Å** while retaining ~75% of predictions. Filtering tends to (but not exclusively) remove longer CDR-H3 loops.

## Speed
- On an NVIDIA Tesla V100 GPU, **unrelaxed ABlooper predicts CDR backbone atoms for 100 structures in under 5 s**. Loop relaxation + side-chain prediction (the slowest steps) take ~10 s/structure.
- For comparison: DeepAb ~10 min/antibody (8-core CPU); AlphaFold2 ~3 h/antibody (20-core CPU).

## Discussion / Limitations
- ABlooper matches AlphaFold2/DeepAb accuracy on a far faster timescale and outperforms the SOTA homology method ABodyBuilder.
- It is unclear whether a high prediction-diversity score reflects genuine multiple conformations or underrepresentation of the loop sequence in SAbDab. Individual decoys for divergent predictions are expected to be unphysical (since only the averaged prediction is trained to be physical).
- With growing paired B-cell-receptor repertoire sequence data, fast tools like ABlooper enable structural studies at previously infeasible scales.
