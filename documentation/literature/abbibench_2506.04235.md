# AbBiBench: A Benchmark for Antibody Binding Affinity Maturation and Design

## Abstract / core idea
AbBiBench (**A**nti**b**ody **Bi**nding **Bench**marking) is a benchmark for antibody binding-affinity maturation and design. **Key conceptual shift:** unlike prior evaluations that score antibodies *in isolation* (amino-acid recovery rate, structural RMSD to natural sequences), AbBiBench treats the **antibody–antigen (Ab–Ag) complex as the fundamental unit** and evaluates a design by how well a protein model scores the *full complex*. Rationale: antibodies arise via stochastic V(D)J recombination + somatic hypermutation, so sequence similarity to natural antibodies is a poor proxy for function; binding affinity is determined by the **structural integrity of the interface** (stable, well-packed, low-strain, high shape/chemical complementarity).

Curates **>184,500 experimental affinity measurements** across **14 antibodies** and **9 antigens** (influenza, lysozyme, HER2, VEGF, integrin, Ang2, SARS-CoV-2; heavy- and light-chain mutations). Systematically compares **15+ protein models** (masked LMs, autoregressive LMs, inverse-folding, diffusion generative, geometric graph models) by correlating model likelihood with experimental affinity. Demonstrates generative utility by redesigning antibody **F045-092** to gain binding to influenza **H1N1**, ranking variants by structural integrity + biophysics, then validating with **in vitro ELISA**.

**Headline finding:** **structure-conditioned inverse-folding models** (ESM-IF1, ProteinMPNN) outperform all others in both affinity correlation and generation — they encode the *entire* Ab–Ag complex as one global representation, capturing long-range interface interactions that local-structure-token models miss.

## How "editing"/affinity is scored (evaluation mechanism)

Two evaluation tasks; both feed the **mutant–antigen complex** as the input unit and read out the **likelihood of that complex**:

**Task 1 — Zero-shot affinity prediction.** Spearman correlation between model log-likelihood and experimental affinity (a high correlation ⇒ model assigns higher likelihood to stronger binders ⇒ can find affinity-enhancing mutations zero-shot). Also **5-fold precision@10** = fraction of top-10 ranked variants achieving ≥5-fold affinity improvement over WT. Two biophysics baselines: binding free energy **ΔG** and epitope **SASA** (reported as −ΔG, −SASA for consistent directionality; lower = stronger binding).

**Task 2 — Generate variants (F045-092 → H1N1).** F045-092 naturally binds influenza H3N2 hemagglutinin (HA) but fails on H1N1 (California2009) due to a steric barrier at the receptor-binding site; **no experimental F045–H1N1 structure exists** (novel, leakage-free). Structure predicted by **AlphaFold3**. Four representative models (**ESM-IF, SaProt, DiffAb, MEAN**) redesign the **CDR-H3** loop with **≤5 substitutions** (to keep H3N2 cross-reactivity), each producing **1,500 variants** from masked sequence + predicted complex. Only the heavy chain (vH) is mutated (highest diversity, CDR-H3 central to binding).

**Two-phase screening (the in-silico maturation pipeline):**
- *Phase 1* (no structure prediction needed): score all 1,500 variants/model by sequence plausibility (**AntiBERTy** likelihood) + **ΔG**; keep top 20%.
- *Phase 2*: build full Ab–Ag complexes with **AlphaFold3**; compute **pLDDT**, epitope **SASA**, and **ProteinMPNN** inverse-folding likelihood. Final candidates = **Pareto-optimal set across all five metrics**. Diversity assessed via AntiBERTy embeddings, cdrDist (sequence), cdrRMSD (CDR-H3 structure).

## Datasets (Table 1, 14 assays)
Antibody libraries built via phage/yeast display, deep mutational scanning or targeted positions; variant counts **67 → 65,535**. Affinity standardized: **−log Kd** or **log enrichment** (higher = stronger). Only datasets with ≥20 mutants kept. Examples: CR9114 vs H1N1 (4fqi_h1, HC 65,094) and H3N2 (4fqi_h3, HC 65,535); CR6261 vs H1N1/H9N2; AAYL49–52 vs Spike HR2; G6.31 vs VEGF (2fjg); D44.1 vs lysozyme (1mlc); trastuzumab vs HER2 (1n8z); AQC2 vs integrin-α-1 (1mhp); 5A12 vs Ang2 (5a12_ang2). **No leakage:** WT antibodies/antigens may appear in OAS/SAbDab, but the specific *mutant* complexes are in no known training corpus. Only 6 of 30 BindingGYM Ab–Ag pairs overlap.

## Models benchmarked (6 classes)
- **Masked LMs:** ESM-2, AntiBERTy (12-layer BERT, 57M OAS seqs), SaProt (ESM-2 + Foldseek structure tokens), ProSST (GVP encoder + disentangled attention), ESM-3 (multimodal sequence/structure/function tracks); antibody-specific: CurrAb (curriculum-fine-tuned ESM-2), AbLang, IgBlend.
- **Autoregressive LMs:** ProGen2 (up to 6.4B), ProtGPT2 (738M) — structure-agnostic comparisons.
- **Inverse folding:** ProteinMPNN (message-passing + autoregressive), ESM-IF1 (GVP encoder + Transformer decoder), **AntiFold** (ESM-IF1 fine-tuned on SAbDab/OAS antibodies).
- **Diffusion generative:** DiffAb (jointly diffuses CDR sequence+structure, conditioned on Ab–Ag framework), DiffAb_fixbb (fixed-backbone), AbDiffuser (full-atom + physical priors), IgDiff (de novo backbone + AbMPNN sequences).
- **Geometric/CDR imputation:** MEAN (E(3)-equivariant residue–atom graph, alternating message passing), dyMEAN (full-atom end-to-end + "shadow paratope" pose), plus MEAN_fixbb / dyMEAN_fixbb.

## Main results
**Task 1 (Fig. 3–4):** **inverse-folding models achieve the highest average Spearman correlation and highest 5-fold precision@10**. Models encoding the *full* Ab–Ag complex globally (ProteinMPNN, ESM-IF1) beat local-structure-token models (SaProt, ProSST, ESM-3). Pure autoregressive sequence models (ProGen2, ProtGPT2) are not competitive; shuffling chain order did not help. SaProt is best **non-inverse-folding** model (esp. precision@10).

**Antibody fine-tuning has mixed effects:** CurrAb improved over ESM-2 by **+0.074 Spearman** and **+0.067 precision@10** across datasets. But **AntiFold *deteriorated*** affinity correlation by **−0.097** and precision@10 by **−0.078** vs ESM-IF — suggesting limited gains from antibody-specific fine-tuning and possible **catastrophic forgetting**. (Caveat: AntiFold's own paper reports Spearman **0.427** on 1mlc; the discrepancy is because AntiFold scores log-likelihood of *CDR regions* with light+heavy variants, whereas AbBiBench excludes light-chain mutants and scores the *whole complex*.)

**Task 2 (F045-092 → H1N1):** After dedup, **4,967 unique variants** (DiffAb often regenerated WT sequence with altered structure ⇒ only 467 valid). Phase-1 mean ΔΔG: **ESM-IF −29.27**, **SaProt −20.79** (strong improvement, plausibility near WT −0.655); DiffAb plausible (−0.657) but **ΔΔG = +2.03** (no affinity gain); MEAN improved binding (ΔΔG = −13.95) but lower plausibility (−0.680) — a fitness/realism trade-off. Phase-1 top-20% kept 158/91/26 from ESM-IF/SaProt/MEAN. Phase-2: SaProt best ProteinMPNN LL (−1.406) and complex pLDDT (83.22); ESM-IF (−1.415, pLDDT 82.82). Diversity: MEAN tight isolated cluster; ESM-IF & SaProt broader. Structural closeness to WT: SaProt cdrRMSD 2.28 < ESM-IF 2.70 < MEAN 3.25; substitutions/CDR-H3: SaProt 2.98, MEAN 3.03, ESM-IF 3.75.

**In vitro (Fig. 6):** ELISA on **21 designed mutants** vs HA from A/California/2009 (H1). **All variants gave OD450 above detection threshold** (gain of H1 binding). **Greatest H1 affinity gain from ESM-IF designs**, confirming the in-silico ranking. Controls: WT F045-092 (H3-specific), 5J8 (H1-specific), FI6v3 (broadly neutralizing).

## Conclusion / limitations
Global structure-informed inverse-folding models (ESM-IF, ProteinMPNN) outperform other models for affinity maturation because they integrate interface structural context. The Pareto two-phase pipeline efficiently screens affinity-enhancing mutations across models. **Limitations:** no neutralization data yet; some benchmark datasets small. Future: add stability/immunogenicity/developability and functional (IC50) data.

Data: huggingface.co/datasets/AbBibench; code: github.com/MSBMI-SAFE/AbBiBench. References condensed.
