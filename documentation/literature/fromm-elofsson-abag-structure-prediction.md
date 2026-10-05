# Evaluating Deep Learning Based Structure Prediction Methods on Antibody-Antigen Complexes

Source: bioRxiv 2025.07.11.662141 v2 (retrieved via web fetch, full text). Code github.com/samuelfromm/abag-benchmark-set/; data DOI 10.5281/zenodo.17978681.

## Abstract
AlphaFold2 improved protein-complex prediction but is less accurate for interactions without coevolutionary signal (host-pathogen, antibody-antigen). Two strategies address this: massive sampling, and replacing the evoformer with the pairformer (AF3). The authors benchmark structure prediction on **unseen antibody-antigen complexes**. Increased sampling improves the chance of a correct model **roughly log-linearly**, but AlphaFold's internal quality estimates **often cannot identify the best predicted structure per target**, causing significant loss for the top-ranked vs best model. **The identification of the best model remains the central challenge.** AF3 outperforms AF2, Boltz-1, and Chai-1. AF3 performance **declines significantly for complexes lacking structural similarity to the training set** — it has to some extent learned to detect remote structural similarities.

## Dataset
- **110 antibody-antigen structures** with < 80% sequence identity to any training protein, built with a modified Antibody Antigen Dataset Maker (AADaM) from SAbDab (2024-10-23). Split at training cutoff **2021-09-30** into "before" and "after"/benchmark. X-ray/EM, resolution ≤ 3.5 Å; nonstandard residues excluded; structures missing >10% residues discarded. One of the 111 failed (HHblits) → final **110 complexes**.
- Redundancy: with full antibody sequences at 80% identity → 110 kept. If instead assessed on **concatenated CDR sequences** at 80% → 416 complexes retained (CDRs far more diverse). Max sequence identity for concatenated loops vs training = 72%; no antibody has all loops identical to a training antibody. Antigens: 15 found in training, 110 unique. Most antibodies ~50% max identity on concatenated loops.

## Methods (structure generation)
- **AF2.3 sampling variants** (5 methods, modifying AlphaFold 2.3.2, no relaxation, max template date 2021-09-30, weights v3, 40 predictions × 5 models = **200 models/method**): AlphaFold2.3 default; AF2.3-SubSampl-32-64; AF2.3-SubSampl-16-32; AF2.3-Dropout (AFsample idea); AF2.3-ColMask (AFsample2 idea, mask 15% MSA columns).
- **AF3, Chai-1, Boltz-1**: 40 random seeds × 5 models = **200 models/complex**.
- MSAs from AF2.3.2 pipeline (bfd_uniref_hits.a3m for AF3/Boltz-1; ColabFold --use-msa-server for Chai-1).
- **Scoring:** MMalign TM-score; **DockQ** for the Ab-Ag interface (multi-chain antigen merged to single chain → one DockQ/complex); ipSAE (PAE & distance cutoff 10 Å); pDockQ2; native confidence (ranking_confidence for AF, confidence_score Boltz-1, aggregate_score Chai-1).
- **Aligned Error (oracle) analysis:** defines **aeTM** and **aeiTM** = idealized pTM/ipTM computed from the *true* aligned error between a prediction and ground truth (= what ipTM would be with perfect PAE). aeRankConf = 0.2·aeTM + 0.8·aeiTM.

## Key quantitative results
### AF3 makes the best predictions
- With an oracle to pick the best of 200 models, **AF3 outperforms all others by some margin**; AF2, Chai-1, Boltz-1 similar at single model.
- Best-model DockQ rises **log-linearly** with sample size: **AF3 best-model mean DockQ goes from below 0.3 (1 sample) to above 0.5 (≈0.52) at 200 samples**. Similar for AF2 and Chai-1; smaller for Boltz-1.
- Using **different seeds yields greater structural diversity** than more diffusion samples from one seed.

### AF2.3-ColMask (AFsample2) most efficient sampler
- At 1 model, all variants ≈ or slightly worse than default AF2.3; **AF2.3-ColMask significantly worse at 1 model (DockQ 0.138 vs 0.163)** but **best of all as samples increase** (most aggressive noise).

### Large gap between best and top-ranked (the ranking bottleneck)
- Top-ranked DockQ rises far less with sampling than best-model DockQ.
- **AF3: top-ranked mean DockQ increases only from 0.29 to 0.37 (vs best 0.52).** For Boltz-1 and Chai-1, almost no improvement (0.12 → 0.14). → internal ranking cannot find the best generated model.
- Targets fall into three types: easy (most models correct), hard (few/no good models), intermediate (mixed) — AF3 simply has more easy targets. Variance highest for intermediate-difficulty targets.

### Has AF3 learned structure beyond training?
- Mean DockQ **significantly increases when a structurally similar Ab-Ag complex exists in AF3 training** (less so for Chai-1). But correlation between AbAG-DockQ and similarity is low: **Cc = 0.32 (complex search), 0.17 (interface)** → structural similarity is **neither necessary nor sufficient**. Example 8TQ7: AF3 spot-on while others bind wrong region; nearest training hit 6DDM has interface TM-score only 0.63 (AF3 may have learned domain orientation, not exact interface packing).

### Ranking of AF3 models
- Improved ranking would raise top-ranked mean DockQ **from 0.37 to 0.52**. Overall correlation ranking-confidence vs DockQ Cc = 0.80, but **per-target mean Cc = only 0.28**. Some targets (e.g., 7WVM) have near-identical bad DockQ but widely varying ranking confidence. pDockQ shows similar behavior. PconsDock correlates as well as ipTM but no better at per-target ranking.

### Aligned-Error (oracle) analysis — Table 1
- For measures based on **predicted PAE** (any choice): (i) top-ranked mean DockQ ≈ **0.35 vs best 0.54**; (ii) overall correlation with DockQ R > 0.7; (iii) **per-target correlation poor (< R > < 0.30)**.
- Using **idealized PAE (aeiTM/aeTM) solves all three**: selecting by aeiTM gives results close to the best possible, and per-target correlation jumps to **< R > = 0.70 vs overall R = 0.89**. Example 8HIT: a near-perfect (DockQ 0.690) and a poor (DockQ 0.040) model have **nearly identical predicted PAE matrices** (mae 1.03 overall / 1.37 inter-chain), while true AE matrices differ greatly (mae 13.24 / 19.53).
- **Conclusion:** the limiting factor for ipTM on Ab-Ag is **the accuracy of AlphaFold's predicted aligned error, not the ipTM formula itself**.

## Conclusions (stated)
(i) AF3 — but not Chai-1/Boltz-1 — consistently beats AF2; (ii) larger sampling → higher chance of ≥1 good model; (iii) **a crucial bottleneck persists in identifying the best model among those generated**; (iv) AF3 performance drops considerably for complexes without prior structural similarity to training (structural, not sequence, similarity), though similarity is neither sufficient nor necessary. An idealized ipTM (perfect PAE) achieves near-ideal per-target ranking.

## Significance for an antibody design platform
Directly grounds the **independent-oracle / ranking requirement**: even with 200 samples, the best Ab-Ag model exists but the native confidence cannot select it (top-ranked 0.37 vs best 0.52 for AF3); a perfect aligned-error oracle would recover almost all the gap — i.e., the missing piece is a **better discriminator**, not more sampling.
