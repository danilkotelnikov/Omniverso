# Accurate structure prediction of biomolecular interactions with AlphaFold 3

Source: Nature 2024, PMCID PMC11168924, DOI 10.1038/s41586-024-07487-w (retrieved via PubMed Central full text). Attribution: full text obtained from PubMed.

## Abstract
AlphaFold 2 spurred a revolution in protein structure and interaction modelling. AlphaFold 3 (AF3) introduces a substantially updated diffusion-based architecture capable of predicting the joint structure of complexes including proteins, nucleic acids, small molecules, ions and modified residues. AF3 shows substantially improved accuracy over many specialized tools: far greater accuracy for protein–ligand interactions vs state-of-the-art docking tools; much higher accuracy for protein–nucleic acid interactions vs nucleic-acid-specific predictors; and **substantially higher antibody–antigen prediction accuracy than AlphaFold-Multimer v.2.3**. High-accuracy modelling across biomolecular space is shown possible within a single unified deep-learning framework.

## Architecture and training (key changes from AF2)
- Large trunk evolving a pairwise representation followed by a structure module producing explicit atomic positions, but MSA processing is heavily de-emphasized. The AF2 **evoformer** is replaced by a simpler **MSA embedding block (4 blocks)** plus the **pairformer** (48 blocks) operating only on pair + single representations; the MSA representation is not retained.
- The AF2 structure module (operating on amino-acid frames and torsion angles) is replaced by a **diffusion module** that operates directly on raw atom coordinates, with no rotational frames or equivariant processing. Multiscale denoising: low noise → local stereochemistry; high noise → global structure. Generative diffusion produces a distribution of answers.
- **Cross-distillation** with AlphaFold-Multimer v2.3 predictions reduces hallucination (extended loops in disordered regions) — important since generative models hallucinate plausible structure in unstructured regions.
- Confidence heads: a diffusion "rollout" (mini-rollout) produces a full structure during training to train the confidence head, which predicts **pLDDT, PAE, and PDE (predicted distance error)**.
- Training: cutoff 30 Sept 2021 (PoseBusters model uses 30 Sept 2019 cutoff). Three stages: initial training (crop 384 tokens) + two fine-tuning stages (crops 640, 768). Fine-tuning gives an especially high uplift on protein–protein interfaces. Intrachain metrics reach 97% of max within first 20,000 steps; protein–protein interface LDDT passes the 97% bar only after 60,000 steps.

## Inference regime (critical for benchmarking comparison)
- Default: top confidence sample from **5 seeds × 5 diffusion samples = 25 samples**. Global ranking uses a mix of pTM and ipTM plus terms to reduce clashes and increase disorder; interface ranking uses a bespoke ipTM for the relevant chain pair.

## Accuracy across complex types — quantitative results
- **Protein–ligand (PoseBusters, 428 structures released 2021+):** success = % with pocket-aligned ligand RMSD < 2 Å. AF3 greatly outperforms classical docking (Vina, Fisher's exact p = 2.27 × 10⁻¹³) and blind docking RoseTTAFold All-Atom (p = 4.45 × 10⁻²) **even without using structural inputs**. PoseBusters model trained with 30 Sept 2019 cutoff. Chirality violation rate 4.4% in benchmark.
- **Protein–nucleic / RNA:** higher accuracy than RoseTTAFold2NA (structures < 1,000 residues). On 10 CASP15 RNA targets, higher average than RF2NA and AIchemy_RNA, but **did not reach** the best human-expert-aided submission AIchemy_RNA2.
- **Covalent modifications:** multi-residue glycans success (pocket RMSD < 2 Å) = **42.1%** (n=131 clusters); single-residue glycans = **46.1%** (n=167).
- **Protein–protein (DockQ > 0.23 success):** increased vs AlphaFold-Multimer v2.3 (paired Wilcoxon signed-rank p = 1.8 × 10⁻¹⁸). **Antibody–protein interaction prediction shows a marked improvement** (paired Wilcoxon signed-rank **p = 6.5 × 10⁻⁴**), with predictions top-ranked from **1,000 seeds** rather than the typical 5.
- Protein monomer LDDT improvement also significant (p = 1.7 × 10⁻³⁴). AF3 has similar MSA-depth dependence to AF-Multimer v2.3 (shallow MSAs → lower accuracy).

## Antibody–antigen — the key limitation for this capability
- A class of targets requiring a large number of predictions + ranking to reach highest accuracy: **antibody–antigen complexes** (similar to other recent work).
- For AF3, **top-ranked predictions keep improving with more model seeds, even up to 1,000** (Wilcoxon signed-rank between 5 and 1,000 seeds: **p = 2.0 × 10⁻⁵ for % correct** and **p = 0.009 for % very high accuracy**; ranking by protein–protein interface ipTM).
- This large improvement with many seeds is **NOT observed for other classes of molecules**. Using one diffusion sample per seed vs five does not change results significantly → **running more model seeds (not just more diffusion samples) is necessary for antibody score improvements**.
- Antibody–antigen evaluation set: low-homology recent PDB filtered to complexes with a protein chain in the two largest PDB chain clusters (representative of antibodies), ≤ 2,560 tokens, no unknown AAs → **71 antibody–antigen complexes, 166 antibody–antigen interfaces, 65 interface clusters**, for comparison vs relaxed AlphaFold-Multimer v2.3.

## Confidence calibration
- AF3 confidence measures well calibrated with accuracy (recent PDB eval set, no homology filtering, peptides included, cluster-weighted, top-ranked prediction only). Chain-pair **ipTM** plotted against protein–protein DockQ, protein–nucleic iLDDT, protein–ligand success; **pLDDT** plotted against a bespoke LDDT_to_polymer metric. DockQ and iLDDT highly correlated.

## Stated model limitations
1. **Stereochemistry:** outputs do not always respect chirality (4.4% violation rate even with a ranking penalty); occasional overlapping/clashing atoms, sometimes extreme in homomers (entire chains overlapping). Most remaining clashes occur for protein–nucleic complexes with > 100 nucleotides and > 2,000 total residues.
2. **Hallucinations:** diffusion introduces spurious structural order in disordered regions; hallucinated regions usually low confidence but lack AF2's ribbon-like appearance. Mitigated by AF2 distillation + a ranking term encouraging more solvent-accessible surface area.
3. **Dynamics:** predicts static PDB-like structures; multiple random seeds do NOT approximate the solution ensemble. E3 ubiquitin ligases: AF3 exclusively predicts the closed state for both holo and apo.
4. **Hard targets:** highest accuracy may need a large number of predictions + ranking (extra compute), most strongly for antibody–antigen complexes.

## Methods (selected)
- **Metrics:** DockQ, LDDT, pocket-aligned RMSD. iLDDT for nucleic–protein interfaces (inclusion radius 30 Å for nucleic acids vs 15 Å for proteins). DockQ success cutoff 0.23.
- **Recent PDB evaluation set:** 8,856 PDB complexes released 1 May 2022 – 12 Jan 2023, < 5,120 tokens; chains/interfaces scored separately then clustered. Low-homology subset: chains filtered if max sequence identity to training chains > 40%; peptide chains (< 16 residues) always filtered.
- Software: Python 3.11.7, NumPy, SciPy, RDKit 4.3.0, TM-align, PyMOL.

## Significance for an antibody design platform
AF3 is the strongest available co-folding oracle, but its own paper documents that antibody–antigen is the hardest interface class: accuracy requires up to 1,000 seeds, confidence/ranking is the bottleneck, and the model cannot represent binding dynamics — motivating an **independent specificity oracle** rather than reliance on a single co-folding confidence score.
