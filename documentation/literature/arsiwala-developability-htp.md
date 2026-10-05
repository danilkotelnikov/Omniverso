# A high-throughput platform for biophysical antibody developability assessment to enable AI/ML model training (PROPHET-Ab)

> Source: According to PubMed (PMCID PMC12674332, PMID 41328470). DOI: [10.1080/19420862.2025.2593055](https://doi.org/10.1080/19420862.2025.2593055). mAbs, 2025.

## Abstract / summary
Therapeutic antibodies need both high-affinity/specific binding and suitable **developability** (thermostability, solubility, viscosity, polyreactivity, etc.) for manufacturing, formulation, and safety. Binding is now routinely engineerable and ML-designable, but **developability models lag, largely because training data are scarce**. Ginkgo's **PROPHET-Ab** is a high-throughput (HT), automated platform that optimizes and automates known developability assays into an integrated data-analytics pipeline producing AI/ML-ready "tidy data." The paper reports **246 antibodies** (106 approved, 135 clinical-stage, 5 preregistration/withdrawn) across **a panel of 10 developability assays**, demonstrates an **XGBoost classifier** that predicts similarity to approved antibodies better than conventional warning-threshold flags, and shows predictive models **improve with more training data**. Validated throughput: **1,000s of antibodies per week**.

## Platform (PROPHET-Ab)
- Compatible formats: IgGs, antibody-drug conjugates, multispecifics, **VHHs, VHH-Fc**, minibinders, Fabs, scFvs; affinity tags Fc/His/StrepII.
- Transient expression in **CHO or HEK** cells; capture by Protein A / Ni-NTA / StrepTactin.
- Output in "tidy data" format with full raw data + metadata; supported by a LIMS for end-to-end sample tracking (design → production/purification → automated acquisition → processing → storage/reporting).

## Test set / sequence characteristics
- **246 benchmark antibodies**; native IgG subclass retained, all grafted on human IgG frameworks. Subclasses: **IgG1 (169), IgG2 (31), IgG4 (46)**. Light chains: **kappa (217), lambda (29)**. Non-standard formats grafted onto IgG1.
- Clinical status (as of Feb 2025): **106 approved**, Phase III (39), II (80), I (13), and 8 preclinical/withdrawn/other.
- Compared throughout to the **Jain et al. dataset** (and Makowski et al., Kraft et al.); good agreement with these lower-throughput methods.

## The 10 developability assays / properties measured
1. **Expression titer** (mostly HEK293F): avg ~200 µg/mL or greater (range 0–800 µg/mL), independent of subclass.
2. **% purity (LC+HC)** by reduced denaturing capillary electrophoresis (**rCE-SDS**).
3. **% monomer** (after Protein A) by **SEC**.
4. **Thermostability (T_on, T_m)** by **DSF** and **nanoDSF**.
5. **Hydrophobicity** by **HIC** and standup monolayer affinity chromatography (**SMAC**).
6. **Heparin binding** by heparin affinity chromatography (**HAC**).
7. **Self-association** by affinity-capture self-interaction nanoparticle spectroscopy (**AC-SINS**) and **DLS-kD**.
8. **Polyreactivity** by bead-based polyspecificity particle (**PSP**) method against CHO solubilized membrane proteins (**CHO SMP**) and ovalbumin (**Ova**).

## Key results (with numbers)

### Property clustering (Spearman correlations; Fig with correlation matrix + dendrogram)
Three high/moderate clusters:
- **HIC ↔ SMAC: ρ = 0.78** (both probe hydrophobic-matrix association).
- **Polyreactivity CHO SMP ↔ Ova: ρ = 0.76**.
- **AC-SINS ↔ DLS-kD: ρ = −0.90 (pH 6.0), −0.79 (pH 7.4)**.
Polyreactivity + AC-SINS clusters group together (0.57 to 0.37); HIC/SMAC group with HAC (−0.47, −0.25). Weakly/uncorrelated: % monomer ↔ titer (0.41); purity not correlated.

### Purity / aggregation depend on IgG isotype
- SEC: IgG1s and IgG2s generally **>95% monomer (97.4 ± 2.3%)**; **IgG4s significantly lower (90.2 ± 3.1%)** — consistent with IgG4's known aggregation/fragmentation. rCE-SDS confirms high overall purity; some IgG1/2 kappa & lambda show fragmentation tails.

### Thermostability
- IgG4s show **lower median T_on and T_m** than IgG1/IgG2. T_on (≈ CH2 unfolding) consistent across subclasses; T_m (Fab + CH3) variable, some IgG4 kappa notably higher.
- **nanoDSF vs dye-based DSF** (subset of 174 IgGs): nanoDSF consistently reports **higher melting temperatures** (dye-based DSF underestimates true stability via hydrophobic-dye-facilitated unfolding). Weak correlation of T_on/T_m with Jain et al.'s Fab T_m (full-length IgG cannot deconvolute Fab/CH2/CH3 transitions; different buffer/ramp rates).

### HT chromatography assays vs prior methods (run times ~5–10 min)
- **HIC**: ρ = **0.97** (n = 133) vs Jain dataset → hydrophobicity is largely a function of variable regions (CDRs), subclass-independent.
- **SMAC**: ρ = **0.91** (n = 133) vs Jain; improved method adds a second wash, resolving "sticky" mAbs (lirilumab, glembatumumab, eldelumab) that co-eluted in the old method; >2× faster.
- HIC/SMAC validation ladder (30 IgGs): correlations **0.99, 0.96** between short- and long-run-time methods.
- **HAC** (>3× faster): good correlation for IgG1s; weaker for IgG2/IgG4 (Jain grafted all onto IgG1; charge/glycosylation differences in constant regions affect retention).

### Self-association (AC-SINS as HT surrogate for DLS-kD)
- AC-SINS (0.025 mg/mL) for all 246 IgGs; DLS-kD (1–10 mg/mL) for 10 IgGs. Lower Δλmax (less self-association) in histidine/arginine pH 6.0 vs PBS pH 7.4 (electrostatic repulsion + arginine + polysorbate-80 shielding).
- AC-SINS (pH 7.4) vs Jain: ρ = **0.88** (n = 133). Strong positive AC-SINS ↔ DLS-kD correlations at both pH 7.4 (n = 8) and pH 6.0 (n = 5) — AC-SINS proposed as rapid HT surrogate (DLS-kD needs much more material and is low-throughput).

### Polyreactivity (CHO SMP vs Ova)
- Good CHO SMP ↔ Ova agreement; compared for **n = 197** antibodies (vs Makowski's original n = 32). Ova works as a proxy for CHO SMP in initial screening. Bead-based method needs **≤15 µg/mL** antibody, is automatable (1,000s samples/day), works with VHH-Fc/multispecifics.
- Ginkgo vs Makowski (27 common antibodies): **ρ = 0.86 (CHO), 0.90 (Ova)** → minimal Fc effect, polyreactive regions predominantly in CDRs. Poor alignment with Jain's proprietary **yeast-based** polyreactivity data (methodology differences).

### Expression host sensitivity (HEK vs CHO, 20 IgGs)
Strong correlations (host-robust): **HIC R = 0.99, AC-SINS pH 6.0 R = 0.96, PR Score CHO R = 0.89, T_m R = 0.77, % monomer R = 0.75, T_on R = 0.71, AC-SINS pH 7.4 R = 0.68**. Weak: **titer R = 0.51** (HEK293 vs CHO secretory-pathway differences). Self-interaction/stability properties largely host-independent → HEK convenient for early screening, CHO for later production.

### Updated developability warning thresholds
Updated Jain-style thresholds using **106 approved antibodies** at the **90th percentile** of each assay histogram (2,000 bootstrap samples). New thresholds lie within the margin of error of earlier ones but with **tighter standard deviations**. Flag count decreases only slightly across clinical stages (much less pronounced than Jain et al.) and does not vary substantively over 2000–2015. Limitations of flags: binary oversimplification, arbitrary 90th-percentile cutoffs, no target/indication context, limited predictive power.

### ML classifier (approved vs not-approved)
- **XGBoost** chosen after grid search (vs LightGBM, RandomForest, Logistic Ridge, SVC, KNN, AdaBoost). **20 models, 80:20 train:test, bootstrapped**; compared to 20 shuffled-label null models. Features: HIC RT, SMAC RT, HAC RT, PR Ova, PR CHO, SEC %Monomer, AC-SINS pH 6, AC-SINS pH 7.4, T_on, T_m, Titer. Restricted to **106 approved + 91 not-approved** (excluding in-development).
- Mean "developability score": **approved 0.60 vs not-approved 0.49 (p = 3.5e-5)**; shuffled model shows no discrimination. Lowest-scoring antibodies up to **20% more likely not-approved**; highest-scoring up to **15% more likely approved**.
- **Median AUPRC = 0.63 (true labels) vs 0.56 (shuffled)** — ML beats the flag-based approach.
- Best XGBoost hyperparameters: max_depth 25, learning_rate 0.25, n_estimators 200, subsample 0.8, reg_alpha 0.1, reg_lambda 0.1.

### Predictive regression models + data-scaling
- pLM embeddings (**ESM-2**, 8M–650M params) + Ridge linear regression; one-hot ANARCI-numbered (AHo) sequences as baseline. pLM embeddings **outperform baseline**, but parameter count did **not** meaningfully/consistently improve performance.
- IgG isotype (one-hot) had a meaningful effect, most notably on **SEC % monomer and T_m**.
- Antibody-paired pLMs **AbLang-2 (45M)** and **IgBert (420M)**: AbLang-2 marginally beat ESM-2; neither meaningfully improved performance, nor did larger size.
- **Data-size simulation:** Spearman correlation distribution **consistently increased with training-set size**; coefficients (gain in Spearman per +100 datapoints) support that additional data on the order generated here yields meaningful predictive gains. Embeddings reduced to 50 PCA dims (RBF kernel); 5-fold CV with mmseqs2 sequence-cluster + subclass stratification.

## Conclusions / significance
- One of the **largest publicly available developability datasets** with the most biophysical parameters (246 IgGs × 10 assays).
- HT methods correlate well with established lower-throughput methods, validating accuracy. AC-SINS, Ova, and HEK expression are proposed as practical early-stage HT surrogates.
- PROPHET-Ab addresses the data bottleneck (data-related issues were 3 of the top 4 barriers to AI/ML adoption in biopharma R&D; nonstandard formatting was the greatest unmet need), enabling a "virtuous cycle": more data → better models → applied to new molecules.

## Limitations
- Cannot reliably **deconvolute Fab/CH2/CH3 T_m** from full-length IgG nanoDSF/DSF — Fab T_m remains a gap (future deconvolution work).
- Flag/threshold approach oversimplifies and lacks predictive power; thresholds arbitrary and training-data-dependent.
- Some correlations (AC-SINS↔DLS-kD, polyreactivity validations) rest on **small sample sizes** (n = 5–8 for DLS-kD).
- Titer is host-sensitive and poorly correlated across HEK/CHO.
- Predictive modeling is a **proof-of-concept**; only embedding model and dataset size explored, preliminarily.

## Methods (condensed)
Expression in Expi293F (batches 1–4: 246/80/5/5 IgGs) or ExpiCHO (batch 5: 20 IgGs); single-step Protein A purification; standardized to 0.25 mg/mL in sodium citrate/HEPES pH 6.0. Assays: Valita Titer (FP), LabChip GXII rCE-SDS, SUPR-DSF nanoDSF + CFX Opus SYPRO-Orange DSF (25–95°C ramps), Waters XBridge SEC, Sepax Zenix SMAC, Sepax butyl-NP5 HIC, POROS Heparin HAC, bead-based PR (CHO SMP + Ova, flow cytometry iQue3, normalized to elotuzumab/dalotuzumab/ixekizumab references), AC-SINS (gold nanoparticles, anti-Fc 80:20), DLS-kD (Dyna Pro III, 6-point concentration curve). Analysis in R/Spotfire/Prism + Python (scikit-learn, xgboost, PyTorch/Lightning, HuggingFace). Code on GitHub. Builds on Jain et al., Makowski et al., Kraft et al., Connolly et al., Kingsbury et al., Mieczkowski et al., Shehata et al.
