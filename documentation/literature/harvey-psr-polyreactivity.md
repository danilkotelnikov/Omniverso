# The polyspecificity reagent (PSR) assay and sequence determinants of polyreactivity

> **SUBSTITUTION NOTICE.** The requested primary source — **Xu Y, Roach W, Sun T, et al., Protein Eng Des Sel. 2013;26(10):663–670** (the paper that introduced the PSR assay) — is **paywalled**: Oxford Academic serves only metadata + abstract, and PMC/Europe PMC are unreachable from this environment (reCAPTCHA / 403). **Only its abstract is reproduced below, and it is marked as such.** The full-text-verified primary source for this note is **Harvey et al., Nat Commun 2022**, which uses the same PSR assay, states its composition and readout in its Methods, and adds the CDR charge/hydrophobicity analysis. File named after the verified source.

## The original PSR assay — Xu et al. 2013 [ABSTRACT-ONLY, verbatim]

> "Low expression, poor solubility, and polyspecificity are significant obstacles that have impeded the development of antibodies discovered from *in vitro* display libraries. Current biophysical characterization tools that identify these '*developability*' problems are typically only applied after the discovery process, and thus limited to perhaps a few hundred candidates. We report a flow cytometric assay using a **polyspecificity reagent (PSR)** that allows for the identification and **counter selection** of polyspecific antibodies both during and after the selection process. The reported assay **correlates well with cross-interaction chromatography, a surrogate for antibody solubility, as well as a baculovirus particle enzyme-linked immunosorbent assay, a surrogate for *in vivo* clearance**."

Three things to take from this abstract and nothing more:
1. PSR is a **flow-cytometric** assay compatible with yeast display, usable *during* selection as a **counter-selection**, not merely as a post-hoc QC step — that is its distinguishing feature versus low-throughput biophysics.
2. It is **cross-validated against two orthogonal surrogates**: **cross-interaction chromatography (CIC)** for solubility and **baculovirus-particle (BVP) ELISA** for **in vivo clearance**.
3. It is framed explicitly as a **developability** filter.

**Not verifiable from this source:** the numeric correlation coefficients, the exact PSR composition used in 2013, and anything about **AC-SINS** (AC-SINS is *not* mentioned in the Xu abstract — do not cite this note for AC-SINS).

## PSR composition (Harvey et al. 2022, Methods)

The PSR is a **detergent-solubilised membrane-protein preparation**: a heterogeneous mixture of native membrane proteins and lipids presented as a single polyvalent bait.

- Source material: **"250 mL of Sf9 insect cells at a density of 4 × 10⁶ cells/mL were pelleted, washed in 100 mL PBS + 1% BSA followed by 30 mL Buffer B"** — the **membrane fraction** is isolated.
- Labelling: the membrane fraction was **"biotinylated with 200 μM NHS-LC-Biotin for three hours at 4 °C."**
- Solubilisation: **"diluted to 1 mg/mL in solubilization buffer … 1% DDM"** (n-dodecyl-β-D-maltoside).

The resulting reagent is a **biotinylated, DDM-solubilised Sf9 insect-cell membrane preparation**. Its heterogeneous composition provides a *generic* surface-chemistry challenge rather than a single defined target. Binding to this preparation is the assay's operational definition of polyspecificity.

## The readout

- **"5 × 10⁷ yeast cells were stained with 10% PSR in selection buffer for 1 hour at 4 °C"**, then co-stained with **"Alexafluor-647 conjugated anti-HA antibody to detect nanobody expression and Alexafluor-488 conjugated streptavidin … to detect biotinylated PSR positive cells."**
- Two-colour flow cytometry: the **anti-HA (647)** channel normalises for surface **expression level**; the **streptavidin (488)** channel reports **PSR bound**. The PSR score is the expression-normalised PSR-binding intensity, and it is treated as a **continuous** quantity (the paper reports Spearman correlations against it, not just binary calls).
- Because it is FACS-based, it scales to library-level throughput: the library was **"A yeast surface display library containing >2 × 10⁹ synthetic nanobody sequences."** Sorted, deep-sequenced pools: **65,147 unique low-polyreactivity and 69,155 unique high-polyreactivity sequences** in the first round, expanded to **1,221,800 low** and **1,058,842 high** unique clones.

## Relationship to CDR charge and hydrophobicity (the substantive result)

**Charge, not hydrophobicity, is the dominant sequence determinant** in this dataset:

- **"Net charge of antibody complementarity-determining regions is a key predictor of specificity."**
- **"Acidic residues in CDRs 2 and 3 are characteristic of low polyreactivity clones."**
- **"The presence of arginine residues across all CDRs, and lysine, tryptophan, or tyrosine in CDR3 specifically contribute to higher polyreactivity."**
- **"There is a modest but statistically significant correlation between PSR staining of the index set and nanobody isoelectric point."** High **pI** tracks with polyreactivity; concretely, **"AT118i4h32 is highly polyreactive in the PSR assay and has a high pI value (9.6)."**
- **"hydrophobicity, as described by the hydrophobicity index, is not strongly predictive of polyreactivity"** — **AUC = 0.57**, i.e. barely above chance.
- **Position matters more than composition:** **"low polyreactivity clones tolerate arginine in positions 30 and 38 of CDR1."** A blanket "remove all Arg" rule is wrong; the same residue is tolerated or penalised depending on position.

**Direct clinical-behaviour statement (verbatim):** **"PSR binding correlates with poor pharmacokinetics, a liability that is often discovered in late-stage clinical development."** And the engineering benchmark used: reducing a nanobody's polyreactivity brought it **"close to that of the clinically approved nanobody drug Cablivi."**

## Model performance (for context on how predictable polyreactivity is from sequence)

- Binary classification (low vs high polyreactivity) from CDR sequence: **AUC 0.85 (one-hot logistic regression), 0.83 (3-mer logistic regression), 0.84 (RNN)**; with the expanded dataset **0.83 / 0.83 / 0.84**.
- Quantitative prediction against measured PSR: **Spearman ρ = 0.77 and 0.79**, improving to **0.87 / 0.86 / 0.88 / 0.88** with more data.
- Abstract: **"over 90% of predicted substitutions successfully reduced polyreactivity"** across three independent nanobody scaffolds, and the method reduced polyreactivity of an **angiotensin II type I receptor** antagonist nanobody **"without compromising its functional properties."**

## Limitations

- The models were trained on **nanobody (VHH) CDRs from a single synthetic library** mimicking llama repertoires; transfer to **conventional heavy/light paired antibodies** is explicitly future work.
- Position-dependent effects sometimes **contradict** the aggregate trend (some Arg substitutions *reduced* polyreactivity) — aggregate charge heuristics are lossy.
- PSR is a **surrogate**: it measures binding to one particular solubilised-membrane preparation (Sf9 insect membranes here), not to the full human off-target proteome. A PSR-clean binder is not thereby proven specific in vivo.
- The clinical linkage in this note rests on (a) Harvey's statement that PSR binding correlates with poor PK and (b) Xu's abstract-level claim of correlation with a BVP-ELISA clearance surrogate. **No numeric PSR-vs-clinical-outcome correlation coefficient was verifiable here.**

## Supported use

PSR is a **biotinylated, DDM-solubilised Sf9 insect-cell membrane preparation** used as a generic polyvalent bait. Its **two-colour FACS** readout (anti-HA for display level and streptavidin fluorophore for bound PSR) gives an expression-normalised, continuous polyreactivity score at library scale (>2 × 10⁹ clones). Xu 2013 validates the assay at abstract level against **CIC** (solubility surrogate) and **BVP ELISA** (in-vivo-clearance surrogate); Harvey 2022 reports that **"PSR binding correlates with poor pharmacokinetics."** In the Harvey dataset, polyreactivity is associated with **CDR net positive charge and high pI** (Arg across all CDRs; Lys, Trp, and Tyr in CDR3 increase it; acidic residues in CDR2/CDR3 reduce it). Bulk hydrophobicity has AUC 0.57, and position-specific effects support learned position-aware models (AUC ~0.85, ρ ~0.88) over residue-count heuristics.
