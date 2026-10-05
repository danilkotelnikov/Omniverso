# Structural Plausibility Without Binding Specificity: Limits of AI-Based Antibody-Antigen Structure Prediction Confidence Scores

Source: bioRxiv 2026.03.02.709004 v1 (retrieved via web fetch, full text). Releases ~1.8 million AI-generated complex structures.

## Abstract
A controlled, AI-method- and antibody-format-agnostic framework measuring **binding specificity** under realistic conditions. Using **106 experimentally determined single-chain antibody (nanobody/VHH)-antigen complexes and 11,342 shuffled non-cognate pairings**, the authors benchmark **AlphaFold3, Boltz-2, Chai-1**. Methods often generate geometrically plausible complexes, but **internal confidence metrics (ipTM) frequently fail to discriminate correct from incorrect pairings**. Increased sampling improves structural refinement but **not pairing discrimination** → compute is better spent across **independent seeds and explicit negative controls**. Internal confidence scores are **not inherently calibrated to binding specificity** and require validation against realistic decoys.

## Benchmark design (real vs shuffled)
- **106 real cognate VHH-antigen complexes** from **91 unique PDB IDs** (15 PDBs have >1 VHH on the same antigen at different epitopes), selected for sequence/structural diversity, size, uniqueness.
- **Shuffled non-cognate decoys** = VHH from one complex paired with antigen from a different complex (assumed non-binders). 106² = 11,236 pairings; minus 106 cognate = **11,130 shuffled** (abstract states 11,342).
- 50 replicates (stochastic samples) per system; total ≈ **561,800 pairings × 3 tools = 1,685,400** structures (~1.8 M released). Training-set membership known per tool (AF3: 30 train/76 test; Boltz-2: 64 train/42 test; Chai-1: 25 train/81 test).

## Result 1 — predictors largely fail to discriminate real from shuffled (Figure 2)
- ipTM heatmaps show high scores broadly distributed, **no clear diagonal (cognate) enrichment**. AF3/Chai-1 sparse heterogeneous; **Boltz-2 assigns uniformly high scores** to almost all pairs.
- **Precision-Recall AUC (Average Precision):** **AF3 AP = 0.187**, **Chai-1 AP = 0.067**, **Boltz-2 AP = 0.026**; random baseline precision ≈ 0.011 (~89–91 positives of ~8,041–8,281 pairs). AF3 above baseline but **all far from reliably separating real from shuffled**.
- ipTM distributions overlap for real vs shuffled across train/test/both splits. **Boltz-2 mean ipTM ~0.85–0.91** for both classes; Chai-1 uniformly low; AF3 bimodal for real but overlapping.
- **Clash scores (TopModel) non-discriminative.** AF3 top-ranked shuffled 25.7±9.1 / 26.7±9.8 / 26.8±9.7 (train/test/both) vs real 22.7±9.4 / 24.2±9.9 / 26.8±9.7. Boltz-2 higher (shuffled 30.0/36.1/33.0). **Chai-1 4–5× worse (~80–90 mean; e.g., 62.0±65.0, 90.7±125.2 test).** Real complexes do NOT systematically beat shuffled.
- **Cross-tool ipTM agreement very low:** pearson r = 0.14 (Chai-Boltz2), 0.18 (Chai-AF3), 0.13 (Boltz2-AF3). High-confidence shuffled outliers rarely overlap (4 Chai∩Boltz2; 14 Chai∩AF3; 1 Boltz2∩AF3).

## Result 2 — sampling improves structure but not confidence alignment (Figure 3)
- **Confidence calibration (best-DockQ vs ipTM, pearson r):** **AF3 r = 0.736** (strongest; Q2 overconfident-fail 2%, Q4 underconfident-success 28%; single-sample r = 0.888). **Boltz-2 r = 0.665** but systematically overconfident (Q2 = 18%; single-sample r drops to 0.493). **Chai-1 r = 0.612**, systematically underconfident (Q4 = 24%).
- Quadrants @ DockQ=0.23 / ipTM=0.5: Q1 confident+correct, Q2 overconfident-fail, Q3 uncertain+incorrect, Q4 underconfident-success.
- Saturation sampling raises best-case DockQ (Wilcoxon p < 0.001 all tools; AF3 incorrect predictions ↓ ~20%) **but ipTM does not track it:** paired ipTM change **n.s. for AF3 (p=0.179) and Chai-1 (p=0.222)**; Boltz-2 significant but ipTM slightly *decreased*. **ΔDockQ vs ΔipTM correlation ≈ 0: r = −0.027 (AF3), −0.040 (Boltz-2), −0.019 (Chai-1)** → confidence "locked in" to the initial structural hypothesis.
- Cross-model ipTM ranking correlation modest (r = 0.29–0.39); higher confidence in one model ≠ higher DockQ.
- **Epitope-generalization test (15 antigens each with 2 distinct VHHs):** both pairs acceptable (DockQ > 0.23) in **AF3 10/15 (67%), Boltz-2 6/15 (40%), Chai-1 2/15 (13%)** → AF3 captures antigen structure more independently of paratope.

## Result 3 — epitope recovery/enrichment do not encode specificity (Figure 4)
- **Epitope recall** (fraction of experimental epitope residues contacted in ≥50% of 50 replicas) low and overlapping between real and shuffled; shuffled often match/exceed real. Cognate pairs hitting ≥1 true epitope residue: **AF3 29/76 test, Chai-1 26/81, Boltz-2 17/42**.
- ipTM weakly tracks epitope recall: AF3 pearson 0.18 / spearman 0.15; Boltz-2 0.08 / 0.14; **Chai-1 moderate 0.46 / 0.48**.
- Epitope-enrichment significance (one-sided binomial vs uniform-over-rSASA null, BH FDR<0.05) **saturates by ~10–15 replicates, similarly for real and shuffled** → ensembling amplifies pre-existing contact biases, not discrimination. Chai-1 shows near-complete shuffled saturation (epitope-seeking prior).
- Structural consistency (mean pairwise RMSD of 50 replicas) negatively correlates with epitope recall (AF3 −0.22 to −0.30; Boltz-2 −0.14 to −0.27; Chai-1 −0.39 to −0.59) for **both** real and shuffled → consistency ≠ correctness. Shuffled RMSD slightly higher than real (a possible weak discriminator).

## Result 4 — compute cost & sampling efficiency (Figure 5)
- Energy/system at N=100: **AF3 23.0 Wh vs Chai-1 82.9 Wh (3.6×)**; Boltz intermediate. Total over 106 systems: AF3 13.6 kWh, Chai-1 22.7 kWh. AF3 high MSA baseline (82.4 Wh once) but low marginal cost; Chai-1 low baseline (6.6 Wh, embeddings, no MSA) but steep scaling.
- **Median max DockQ, N=1→100:** **AF3 Δ=+0.43 (0.24→0.68)**, Boltz-2 Δ=+0.23 (0.57→0.80), Boltz-1 Δ=+0.20 (0.06→0.26), Chai-1 Δ=+0.15 (0.04→0.19).
- **Diminishing returns: N≈10–25 captures most achievable gain**; incorrect (DockQ<0.23) drops sharply by N=10, only ~5–15% further by N=25–100.
- **Seed choice is an orthogonal lever:** median DockQ range across 5 seeds (sample₀) 0.04–0.05, but extremes span the full range (e.g., system_70_70_8EN2 DockQ 0.01–0.93 across 5 AF3 seeds); ~10–15% of systems strongly seed-sensitive; ~85–90% remain below their best-seed ceiling regardless of sampling.
- ΔipTM vs ΔDockQ (N=1→100) again near-zero (r = 0.00–0.16) → ipTM cannot signal early stopping.

## Discussion / stated limitations
- **Central finding:** high-level confidence scores frequently fail to separate real from shuffled complexes; sampling improves best-case geometry **without** resolving the upstream binding-mode-selection problem; even with large DockQ gains, confidence stays unchanged → **disconnect between structural refinement and confidence calibration**.
- **De novo generation vs de novo prediction disconnect:** de novo design success rising to ~10–15% on hard interfaces, but models generate plausible-but-incorrect interfaces across many pairings → abundance of **false positives** hard to triage. The industry workflow "generate millions, filter by internal confidence (pLDDT/ipTM/PAE)" is **fragile** for Ab-Ag.
- **Why evolution/sampling help less:** CDR loops are the most variable regions; specificity arises from flexibility/conformational diversity, so MSAs give little Ab-Ag docking guidance and **MSA-derived confidence is inherently less reliable** for Ab-Ag interfaces. Confidence (ipTM) is derived from MSA-based trunk pair representations that stay fixed during diffusion → a **"fixed mindset"**: early commitment to a wrong binding mode is rarely rescued by more samples.
- **Flexibility/dynamics missing:** need to distinguish hallucinated (geometrically plausible but functionally implausible) complexes from viable ones; proposes **MD-informed filtering** and dynamics-aware benchmarks (e.g., DINO).
- **Limitations & outlook:** benchmark intentionally hard (tests specificity off-diagonal, not just docking on-diagonal); some shuffled pairs may actually bind (off-target rate typically <1%); should extend to other antibody formats. Drug viability depends on induced fit, entropic penalties, **off-target propensity**, developability, antigen dynamics — properties confidence scores do not encode. Calls for specificity-/energy-aware metrics (ipSAE, FNAT, CAPRI classes, interface-RMSD variants, contact-overlap, energy-informed) beyond trunk-derived ipTM.

## Significance for an antibody design platform
The strongest direct evidence for the **independent-oracle / specificity-discrimination requirement**: on 106 cognate Nb-Ag + 11,130–11,342 decoys, **ipTM PR-AUC is only 0.187 (AF3), 0.067 (Chai-1), 0.026 (Boltz-2)** — confidence ≈ structural plausibility, not binding specificity; sampling and epitope enrichment do not fix it; the discriminator (and explicit negative controls / orthogonal physics) is the missing ingredient.
