# BioPhi: A platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning

> Source: According to PubMed (PMCID PMC8837241, PMID 35133949). DOI: [10.1080/19420862.2021.2020203](https://doi.org/10.1080/19420862.2021.2020203). mAbs, 2022.

## Abstract / summary
Humanization of mouse antibody sequences remains a main route for therapeutic antibody development, yet it is manual, laborious, and expertise-dependent; existing humanness scores lack diversity, granularity, or interpretability. **BioPhi** is an open-source platform integrating two novel methods built on the **Observed Antibody Space (OAS)** repertoires: **Sapiens** (deep-learning humanization via masked language modeling) and **OASis** (a granular, interpretable humanness score from exact 9-mer peptide search). On an in-silico benchmark of **177 antibodies** Sapiens produced sequences at scale with results comparable to human experts. OASis separated human from non-human sequences with high accuracy and correlated with clinical immunogenicity.

## Methods

### OASis (humanness score)
- **Peptide database.** All overlapping **9-mer** peptides extracted from heavy/light variable regions in OAS, restricted to subjects with ≥10,000 redundant complete sequences. Heavy-chain peptides appearing in only one subject removed. Final database: **139,000,294 distinct peptides** across **118,713,869 sequences** from **231 subjects / 26 studies**. Stored as inverted index in SQLite (22 GB uncompressed; <1 ms/peptide single-threaded). Isotype composition: 38% IGHM, 21% IGHG, 14% IGHA, 4% IGHD, 0.02% IGHE, 23% bulk.
- **9-mer chosen** because 8-mers cannot predict MHC binding and 10-mers would yield an order-of-magnitude larger DB.
- **Human prevalence** of a peptide = % of OAS subjects containing it ≥ once. **OASis identity** of an antibody = fraction of its peptides passing a prevalence threshold. Four predefined thresholds: **loose (≥1% subjects), relaxed (≥10%), medium (≥50%), strict (≥90%)**.
- **OASis percentile** rescales identity to 0–100% using **544 therapeutic mAbs** from IMGT mAb DB (0% = least human, 100% = most human). Across loose→strict thresholds: median OASis percentile = **5–7% (murine), 37–40% (humanized), 80–81% (human)**.
- **Repertoire diversity vs germline.** Even requiring ubiquity (>80% of subjects), repertoires gave a **12-fold larger** sequence space (unique 9-mer "building blocks") than all human germline VDJ genes from IMGT Gene-DB.

### Sapiens (humanization model)
- **Architecture.** Transformer encoder (RoBERTa/fairseq): **4 layers, 8 attention heads, embedding dim 128, FFN dim 256, 568,857 tunable weights**. Separate heavy- and light-chain models.
- **Training.** Masked language modeling, 15% masking, label-smoothed cross-entropy (ε 0.1), 10% dropout. Trained on **20M heavy** (2011–2017 OAS studies) and **19,054,615 light** sequences. Heavy model: 700 epochs (166 at LR 1e-4, then LR 1e-3); light model: 300 epochs (LR 1e-4). Validation from 2018 studies; 2019 left out for future comparison. Uses **unaligned** sequences (no germline labels supplied).
- **Humanization mechanism.** Feed parental (murine) variable region → network outputs a position-by-residue probability matrix in one pass → take the most probable residue at each position, **except in CDRs** where parental residues are preserved (CDR defs: Kabat default; IMGT/Chothia/North supported). Iterations: Sapiens*1 … Sapiens*4.
- **Baselines.** Straight CDR graft (Kabat CDRs into nearest human germline — prioritizes humanness) and Vernier CDR graft (additionally back-mutates Vernier zones — prioritizes parental preservation). Released as the open-source `AbNumber` package.

## Benchmark results (numbers)

### Humanness classification (ROC AUC — separating human from non-human therapeutics)
- **OASis medium identity: 0.966 AUC**
- Z-score: 0.837; T20: 0.896; AbLSTM: 0.937; MG score: 0.959
- IgReconstruct: 0.967; **Germline content (baseline): 0.968**
- **Hu-mAb: 0.977** (best, narrow margin) — but Hu-mAb is neither granular nor interpretable, and IgReconstruct is not granular.
- Dataset: 198 human (positive) vs 229 humanized, 41 humanized/chimeric, 63 chimeric, 13 mouse, 6 caninized, 3 felinized (negative). OASis identity at 50% prevalence separates species (p < 1e-8). Two low-humanness human outliers: elipovimab (27%, anti-HIV) and navivumab (54%, anti-Influenza A) — long CDR3 + heavily mutated frameworks.

### Immunogenicity (ADA) prediction (217 therapeutics, Marks et al.)
- **OASis medium identity: R = −0.53, R² = 0.28**
- Germline content: R = −0.50, R² = 0.25
- **Hu-mAb: R = −0.58, R² = 0.34** (best). Adding MHC-II binding (netMHCIIpan 3.1) of non-human peptides **decreased** performance (R² = 0.01), so not pursued.

### Humanization vs experiment
- **25 experimentally validated parental-humanized pairs** (Marks et al.). **Sapiens*3** matched experimental humanness (**+34% absolute OASis increase**) while achieving **higher full-variable-region preservation (86% vs 80%)** and **equal Vernier-zone preservation (86%)**. Sapiens*1/*2/*3 achieved the highest humanizing-mutation precision (fraction shared with the experimental sequence).
- **Hu-mAb degraded OASis/T20** despite being optimized to match Hu-mAb scores: **224 non-human framework peptides** for Hu-mAb sequences vs **12** (experimental) vs **7** (Sapiens*3) — motivating separation of the humanization method from the humanness score.
- **152 reconstructed putative parental sequences** (from TheraSAbDab "-zumab" therapeutics; parental reconstruction by CDR-homology search against **169,870,516** non-human OAS sequences — 94.3% mouse, 2.5% rat, 1.8% rabbit, 0.8% rhesus, 0.7% camel). Reconstruction fidelity vs 22 known parents: **92% heavy / 93% light** identity; **65% heavy / 72% light** of mutated positions recovered (random baseline 5%).
  - **Automatic germline selection:** Sapiens*1 matched experimental humanness (**+30% absolute increase**) with higher preservation (89% vs 84% full VR; 89% vs 87% Vernier) and the highest shared-mutation fraction.
  - **Manual germline selection:** Vernier CDR grafting + Sapiens*1 gave the highest mutation overlap; in **8 cases Sapiens*1 differed by only one mutation** and in **1 case was identical** to the experimental sequence.
- **Throughput.** 152 antibodies humanized in **5.2 min** (8-core PC, web interface). CLI: OASis humanness for **1,000 antibodies in 14 min**; humanization of **1,000 antibodies in 2.3 min** (Sapiens without OASis).

### Attention analysis
Sapiens attention captures structure: framework regions 1–4 direct attention mostly within-region (3.8/3.7/4.4/15.0× higher); CDR2 directs attention to CDR1, CDR2, and DE loops (2.4/8.0/3.2× higher) — consistent with 3D loop proximity (visualized on pembrolizumab 5B8C).

## Limitations
- Deviation across antibodies is **substantial**; different methods win in different cases — motivating an arsenal of methods (enabled by the open platform).
- Definitive evaluation of reduced immunogenicity / preserved binding requires in-vitro/in-vivo assays; the benchmark is in-silico.
- Sapiens showed **no strong emergence of residue-residue contact signal** in attention (unlike MSA Transformer), only the CDR2→CDR1/DE pattern.
- Antibody humanization lacks a single "ground truth," complicating evaluation and improvement.

## References / acknowledgments (condensed)
Compared against Z-score, T20, HSC, MG score, AbLSTM, IgReconstruct, Hu-mAb. Built on OAS, IMGT Gene-DB / mAb DB, TheraSAbDab, ANARCI, netMHCIIpan 3.1, fairseq/RoBERTa, UMAP. Platform: open-source (BioPhi web + CLI; AbNumber package).
