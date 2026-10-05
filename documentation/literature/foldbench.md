# Benchmarking all-atom biomolecular structure prediction with FoldBench

Source: Nature Communications 2025, DOI 10.1038/s41467-025-67127-3 (retrieved via web fetch of the Nature article HTML, full text).

## Abstract / overview
FoldBench is a unified, low-homology benchmark of **1522 biological assemblies** spanning **nine prediction tasks** across proteins, nucleic acids, ligands, and diverse interfaces. Five recent all-atom predictors are evaluated: **AlphaFold 3, Boltz-1, Chai-1, HelixFold 3, and Protenix**. Performance dependence on training-set and ligand similarity is quantified, and strengths/failure modes mapped. **AlphaFold 3 leads overall, yet antibody-antigen complexes, allosteric protein-ligand systems, and nucleic acids remain challenging.**

## Dataset construction (anti-leakage)
- Bioassemblies from PDB deposited **after 2023-01-13** (AF3 validation cutoff) and **before 2024-11-01**; high sequence/structural similarity to training set removed → low-homology benchmark.
- Composition: **334 protein monomers, 15 RNA monomers, 14 DNA monomers**, and 6 interface types: **279 protein-protein, 172 antibody-antigen, 558 protein-ligand, 70 protein-RNA, 330 protein-DNA, 51 protein-peptide**. 69.8% of complexes have ≤2 polymer chains; most < 1,000 tokens.
- Predictions generated with **5 × 5 sampling (5 seeds × 5 samples), 10 recycles**. Evaluation via OpenStructure; DockQ success = ratio with DockQ ≥ 0.23.

## Protein-ligand co-folding
- Success = LRMSD < 2 Å **and** LDDT-PLI > 0.8. AF3 = **64.9%** on full 558-target set (runner-up Boltz-1 ~10% lower). "Unseen protein" subset (76 targets, <40% seq id): AF3 = **69.0%**. "Unseen ligand" subset (482 targets, <0.50 Tanimoto): AF3 = **64.3%**.
- Ligand pocket LDDT (LDDT-LP) generally > 0.8 for all methods. **Ligand similarity is the decisive limiting factor**, not protein modeling difficulty; models rely substantially on memorized binding modes (limited generalization to unseen ligands).
- AF3 provides the best prediction for ~40% of targets under both ranking-score and best-scored selection.
- Allosteric sites are a major failure mode (PDB 8FNY ADP allosteric pocket: only 2 of AF3's 25 samples accurate, and ranking scores cannot pick them; CDK2 7RWF: all models place ligand in the orthosteric ATP site, LRMSD mostly > 10 Å).

## Protein-protein (279 low-homology targets, TM-score < 0.5 to training)
- Cumulative DockQ AUC: **AF3 0.59**, Boltz-1 0.53, Chai-1 0.53, Protenix 0.52, HelixFold 3 0.50.
- At DockQ ≥ 0.23: **AF3 = 72.9% success**, > 4 pp higher than runner-up **Chai-1 (68.5%)**.
- Heteromeric interfaces (n=84) score higher mean DockQ than homomeric (n=195) — opposite to AF-Multimer.
- AF3 can model conformational change: domain-swapped homodimer 8DPA predicted and ranked correctly; other models fail.

## Antibody-antigen (172 pairs: 123 antibodies, 46 nanobodies, 3 scFvs) — KEY NUMBERS
- Cumulative DockQ distribution: **AF3 success rate dropped to 47.9%** (vs 72.9% on general protein-protein), **while other methods exhibited over 60% failure rate**. AF3 leads at most cutoffs (**AUC = 0.36**, beating second-best Protenix by 0.13).
- **DockQ success rate by # samples:** AF3 success **gradually increases with more samples**; other models fluctuate or decline — increasing samples without robust ranking yields ineffective sampling. Full re-execution with diverse seeds beats single-backbone multi-diffusion under "oracle" selection but better predictions are not guaranteed to be selected by ranking.
- **Standard antibodies (n=123):** most models ≤40% success; **only AF3 exceeds 40% (45.4%)**; others average ~30%. High-quality docking: **AF3 13.4%** highest; **Boltz-1 just 0.8%**.
- **Nanobodies (n=46):** **AF3 = 53.3% overall success with 33.3% high-quality**; Boltz-1 and Protenix also substantially higher; **Chai-1 20.9%, HelixFold 3 26.2%**. Reduced inter-chain complexity favors accurate loop modeling.
- **scFv (n=3, 7UA2/8PMZ/8R4U):** AF3 succeeds on 2/3; all other models fail all.
- **CDR H3 case study (nanobody-phospholipase A2, PDB 8PIH):** Sample 1 H3 RMSD 0.17 Å → DockQ 0.96; Sample 2 H3 RMSD 3.07 Å → DockQ 0.03. Strong anti-correlation: DockQ decreases as H3 RMSD increases over 25 samples.

## Nucleic acids
- RNA/DNA monomer LDDT typically 0.2–0.6, far below protein monomers (up to 0.88). AF3 best: **LDDT 0.53 DNA, 0.61 RNA**; Protenix 0.44/0.59; Chai-1 0.46/0.49; HelixFold 3 0.55 RNA but 0.29 DNA (G-quadruplex failures).
- Large/flexible RNA (7ZJ4 len 374; 9G7C len 224): all models fail global architecture (high LDDT but RMSD ~20 Å → local elements captured, tertiary fold unsolved). G/C-rich (8UTG, 21 nt G-quadruplex) hard.
- Protein-DNA: **AF3 79.2%** success. Protein-RNA: **AF3 62.3%** (all models drop in high-quality fraction). Data scarcity (nucleic acids ~8% of ~237,000 PDB entries as of May 2025) the primary cause.

## Discussion / stated limitations
- AF3 consistently outperforms across all metrics and categories. Protein-protein gap to Boltz-1/Chai-1 not statistically significant; **HelixFold 3 strongest on protein-peptide (89.5% success)** → method choice should be task-guided.
- **All models exhibit memorization**; performance declines in data-scarce domains (nucleic acids, cyclic peptides, allosteric sites).
- **Antibody-antigen remains challenging:** near-native CDR-H3 is **often necessary but not sufficient**; success also needs correct paratope-epitope registration and other CDR contributions. CDR flexibility undermines confidence calibration — **per-sample confidence scores do not reliably identify near-native conformations**. Accurate Ab-Ag prediction needs **both diverse conformational sampling and reliable ranking**.
- Future directions: larger/more diverse training data, self-distillation data synthesis, better scoring/ranking functions (e.g., reinforcement learning).

## Significance for an antibody design platform
FoldBench is the headline external benchmark establishing that **antibody-antigen is the worst interface class for every co-folding model (>50% failure even for the best, AF3 at 47.9% success)**, that CDR-H3 accuracy gates docking but is not sufficient, and that **confidence scores do not select near-native poses** — direct evidence for an independent oracle and explicit ranking improvement.
