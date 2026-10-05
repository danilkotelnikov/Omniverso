# Biological rationale for the platform

Omniverso is a design specification for antibody and nanobody proposals against a registered antigen and a registered epitope. The biological question is where a candidate must bind and what must hold true of it before anyone spends bench time on it; each engine channel below exists to answer one part of that question, and each carries the evidence class its answer rests on. A candidate leaving the platform carries a computational proposal with its named uncertainties: no assay measurement, no efficacy claim, and no in-vivo statement — the platform holds none of those, and every number in this chapter comes from the local literature corpus, cited by number [1].

## 1. Why antibody and nanobody design

Immunoglobulins remain the class of biologic with the most predictable interface geometry. Their variable domains carry six complementarity-determining regions (CDRs) whose length distribution, canonical loop conformations and framework contacts are well characterised, which makes them tractable both as a generative target and as an object of computational scrutiny. Single-domain (VHH) antibodies from camelids are a subset with a further advantage for computational design: they fold as a single monomeric $\beta$-sandwich, they omit the VH/VL interface that dominates paired-Fv failure modes, and they retain the framework-conditioned CDR structure needed for epitope-directed design [1]. Paired Fv formats are not excluded from Omniverso; they are treated as a separate admission problem, because VH/VL pairing changes framework constraints, humanness metrics and the aggregation surface enough that a gate qualified on VHH cannot be inherited without new evidence [6,14].

Two properties of the antibody problem drive the entire engine design. First, biological function is decided at the interface, which is a small, structured contact patch between antibody CDRs and the antigen surface — a region rather than any single residue. Whatever the sequence, a useful antibody must bind the intended epitope with measurable affinity; a construct that binds the wrong epitope, or binds nothing at all, fails the campaign at admission. Second, developability failures are common: therapeutic candidates fail in preclinical development at rates high enough that reference distributions from clinical-stage antibodies have been curated to flag risky liabilities before wet-lab investment [14]. The platform therefore holds two obligations at all times: to make interface geometry causally driven by the registered antigen, and to keep developability liabilities visible from the first proposal.

## 2. Why an epitope-targeted formulation

The engine registers an epitope patch, not just an antigen, as the design target. That choice is biological as well as mathematical. A registered epitope means that success is defined against a small, provenanced set of antigen residues rather than the surface as a whole. Two practical consequences follow. Repeated wet-lab campaigns show that antibody displacement can be reversible, dose-dependent and driven by structurally adjacent or minimally overlapping epitopes; without epitope-level accounting, cross-blocking and binning results cannot be interpreted [7]. Epitope-conditioned benchmarks separate leakage from real generalisation by clustering the training data on epitope groups and antigen folds, so a model that has merely memorised framework-plus-antigen shortcuts fails on held-out epitope groups [8].

Two further biological facts constrain the epitope target. The apparent contact geometry can be masked by dynamic glycan shields on the antigen; grafting sampled glycan conformers to a supplied protein structure and reporting accessibility across the conformer ensemble is the source-backed way to assess whether a proposed epitope is even reachable [18]. And known-complex structure-prediction studies show that co-folded pose ranking is a distinct problem from pose recovery: the useful pose may be present in a multi-seed ensemble while being scored poorly by the ranker [12]. The engine therefore separates the generator from the pose-selecting judge and keeps them accountable to different endpoints ([[Engine/06 Complex Prediction]]).

## 3. Which biological question each engine channel answers

Each engine module answers one narrow biological question. This table is the map from a biological need to the engine chapter that carries the definition and the fixed-horizon acceptance test.

| Engine channel | Biological question answered | Primary source(s) | Owning chapter |
|---|---|---|---|
| Generative substrate | Which continuous state permits joint transport of $C\alpha$ geometry and per-residue latent identity, while a frozen decoder returns sequence and all-atom coordinates? | La-Proteina precedent for partially-latent flow | [[Engine/01 Generative Substrate]] |
| Antigen conditioning | Does the generated CDR pose actually depend on the target antigen surface, or is it a framework-only artefact? | CHIMERA-Bench epitope-group splits [8] | [[Engine/02 Antigen Conditioning]] |
| A-priori property steering | Can side-panel objectives (off-target, developability, humanness proxies) bend the sampler without breaking antigen-dependence? | Developability reference distributions [14]; PSR reagent as a generic polyspecificity readout [15] | [[Engine/03 A-Priori Property Steering]] |
| Interface-JEPA predictive layer | Does the representation predict contacts and complex structure well enough to gate downstream chemistry, without collapse under shuffle? | Cognate-vs-shuffled discrimination limits [11]; PSR endpoint [15] | [[Engine/04 Interface-JEPA Predictive Layer]] |
| Maturation and modification | Can affinity-maturation-like edits improve a starter candidate without violating a registered mutation budget or introducing new liabilities? | AbBiBench affinity-maturation tasks [13]; nucleotide SHM context [5]; humanness readout [4] | [[Engine/05 Maturation and Modification]] |
| Complex prediction | Which docked pose is defensible, and how much of the co-folding confidence signal can be trusted for cognate-vs-decoy discrimination? | Pose recovery vs. ranking [12]; FoldBench [9]; SNAC-DB [10]; confidence-vs-discrimination limits [11] | [[Engine/06 Complex Prediction]] |
| Cross-reactivity coverage-gap instrument | Which off-target relationships in the panel are pair-specific, and where does the panel not cover the specified risk space? | Epitope binning and displacement [7]; PSR generic polyspecificity [15] | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] |
| Immunoglobulin contract and nanobody constraints | Is the emitted sequence a legal immunoglobulin in the selected format, with a coherent IMGT numbering, canonical loop class assignment and cysteine ledger? | ANARCI numbering [2]; IgBLAST domain annotation [3]; VHH-specific framework facts [1]; ImmunoMatch pairing likelihoods [6] | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| Liability, immunogenicity and glycan channels | Does the candidate carry sequence liabilities, predicted MHC-II presentation load or glycan-occlusion hazards that would disqualify it before any assay is run? | Asn/Asp chemical liabilities [16]; variable-domain N-glycosylation biology [17]; GlycoSHIELD accessibility [18]; NetMHCIIpan 4.0/4.3 for MHC-II binding and presentation rank [19,20] | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |

## 4. What a candidate does and does not claim on leaving the platform

A candidate that passes the platform carries a strictly typed record. The engine channels contribute proxy scores, gate outcomes and a portfolio position; nothing in the record replaces an assay.

**What the candidate claims.** A VH-only, VHH or paired-Fv sequence that satisfies its format contract; a decoded all-atom object that passes the registered chemistry and stereochemistry gates; an IMGT-numbered variable domain with an admitted domain class from the format profile [2,3]; a canonical loop assignment consistent with the framework and CDR3 length distribution [1]; a pose-scored complex prediction under the pose judge [12,11]; a predicted MHC-II presentation load computed on the registered HLA panel [19,20]; sequence-liability calls under the registered motif catalogue and their structural refinements [16]; a glycan-occlusion decision under the registered scenario set [18]; a developability-descriptor triage against the reference distribution [14]; and a humanness score under the registered repertoire [4].

**What the candidate does not claim.** No binding affinity, no cognate specificity, no polyspecificity, no immunogenicity call, no aggregation prediction, no expression yield, no efficacy result and no pharmacokinetics inference is exported by the platform without an assay or a source-backed experimental endpoint on the same construct. A source-backed benchmark does not become an Omniverso result: benchmark maps such as FoldBench [9], SNAC-DB [10], AbBiBench [13] and CHIMERA-Bench [8] inform how the platform is evaluated; they never label a candidate as validated.

The contract also excludes derived claims that would silently substitute a proxy for an assay. Co-folding confidence and pose_score are proxies, not assay-family evidence [11]. Humanness and MHC-II presentation rank are proxies, not immunogenicity [4,19,20]. Contact calibration and EpiF1 are proxies, not binding affinity. The developability triage and PSR prediction are proxies, not developability decisions [14,15]. Each proxy carries its own admission scope; a claim outside that scope is quarantined.

## 5. Where the biology-facing evidence lives

Every claim above is drawn from a paper held in the local corpus at `literature/full-text/`. The claim-approval register at [[Data curation & availability/03 Claim approval]] records, for each biological proposition used by the engine, the local original, the exact locator inside that original, the scope, and the engine chapter that consumes it. Nothing in this chapter is asserted without such a record. A source without a resolvable identifier is cited as unavailable and the corresponding channel remains gated pending resolution.

## References

1. I J, S M. The Therapeutic Potential of Nanobodies. BioDrugs : clinical immunotherapeutics, biopharmaceuticals and gene therapy. 2020. doi:10.1007/s40259-019-00392-z PMC6985073 Local corpus: [PMC6985073.xml](../../literature/full-text/PMC6985073.xml).

2. J D, CM D. ANARCI: antigen receptor numbering and receptor classification. Bioinformatics (Oxford, England). 2016. doi:10.1093/bioinformatics/btv552 PMC4708101 Local corpus: [PMC4708101.xml](../../literature/full-text/PMC4708101.xml).

3. J Y, N M, TL M, JM O. IgBLAST: an immunoglobulin variable domain sequence analysis tool. Nucleic acids research. 2013. doi:10.1093/nar/gkt382 PMC3692102 Local corpus: [PMC3692102.xml](../../literature/full-text/PMC3692102.xml).

4. D P, J M, A W, V J, L F, D S, et al.. BioPhi: A platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning. mAbs. 2022. doi:10.1080/19420862.2021.2020203 PMC8837241 Local corpus: [PMC8837241.xml](../../literature/full-text/PMC8837241.xml).

5. Yaari G, Vander Heiden JA, Uduman M, Gadala-Maria D, Gupta N, Stern JNH, et al.. Models of Somatic Hypermutation Targeting and Substitution Based on Synonymous Mutations from High-Throughput Immunoglobulin Sequencing Data. Frontiers in Immunology. 2013. doi:10.3389/fimmu.2013.00358 Local corpus: [yaari-s5f-shm-targeting.md](../../literature/full-text/yaari-s5f-shm-targeting.md).

6. Guo D, Dunn-Walters DK, Fraternali F, Ng JCF. ImmunoMatch learns and predicts cognate pairing of heavy and light immunoglobulin chains. Nature Methods. 2026. doi:10.1038/s41592-025-02913-x Local corpus: [immunomatch-vh-vl-pairing.md](../../literature/full-text/immunomatch-vh-vl-pairing.md).

7. YN A, AY Y, I N, D S, A M, W M, et al.. Antibodies Targeting Closely Adjacent or Minimally Overlapping Epitopes Can Displace One Another. PloS one. 2017. doi:10.1371/journal.pone.0169535 PMC5218414 Local corpus: [PMC5218414.xml](../../literature/full-text/PMC5218414.xml).

8. Ahmed M, Taj N, Khan IU, Venkateswara H, Patterson M. CHIMERA-Bench: A Benchmark Dataset for Epitope-Specific Antibody Design. 2026. arXiv:2603.13431 Local corpus: [chimera-bench_2603.13431.md](../../literature/full-text/chimera-bench_2603.13431.md).

9. Author list recorded in local corpus header. FoldBench: A low-homology structure benchmark. Local corpus: [foldbench.md](../../literature/full-text/foldbench.md). Note: locally held preprint; external DOI could not be verified in this build.

10. Author list recorded in local corpus header. SNAC-DB: A structural nanobody and antibody complex database. doi:10.5281/zenodo.15870002 Local corpus: [snac-db.md](../../literature/full-text/snac-db.md). Note: locally held preprint; external DOI could not be verified in this build.

11. Author list recorded in local corpus header. Discriminating cognate and shuffled antibody-antigen pairs by ipTM. Local corpus: [smorodina-iptm-cognate-discrimination.md](../../literature/full-text/smorodina-iptm-cognate-discrimination.md). Note: locally held preprint; external DOI could not be verified in this build.

12. Author list recorded in local corpus header. Antibody-antigen structure prediction: pose recovery vs pose ranking. doi:10.5281/zenodo.17978681 Local corpus: [fromm-elofsson-abag-structure-prediction.md](../../literature/full-text/fromm-elofsson-abag-structure-prediction.md). Note: locally held preprint; external DOI could not be verified in this build.

13. Zhao X, Tang Y, Singh A, Cantu VJ, An K, Lee J, et al.. AbBiBench: A Benchmark for Antibody Binding Affinity Maturation and Design. 2025. arXiv:2506.04235 Local corpus: [abbibench_2506.04235.md](../../literature/full-text/abbibench_2506.04235.md).

14. MIJ R, C M, K K, B T, J N, AP L, et al.. Five computational developability guidelines for therapeutic antibody profiling. Proceedings of the National Academy of Sciences of the United States of America. 2019. doi:10.1073/pnas.1810576116 PMC6410772 Local corpus: [PMC6410772.xml](../../literature/full-text/PMC6410772.xml).

15. Author list recorded in local corpus header. Polyreactivity assay reagent for antibody profiling. Local corpus: [harvey-psr-polyreactivity.md](../../literature/full-text/harvey-psr-polyreactivity.md). Note: locally held preprint; external DOI could not be verified in this build.

16. Sydow JF, Lipsmeier F, Larraillet V, Hilger M, Mautz B, Mølhøj M, et al.. Structure-Based Prediction of Asparagine and Aspartate Degradation Sites in Antibody Variable Regions. PLoS ONE. 2014. doi:10.1371/journal.pone.0100736 Local corpus: [sydow-asn-asp-degradation-sites.md](../../literature/full-text/sydow-asn-asp-degradation-sites.md).

17. FS B, NIL D, P OH, KA S, S K, MA B, et al.. Adaptive antibody diversification through N-linked glycosylation of the immunoglobulin variable region. Proceedings of the National Academy of Sciences of the United States of America. 2018. doi:10.1073/pnas.1711720115 PMC5828577 Local corpus: [PMC5828577.html](../../literature/full-text/PMC5828577.html).

18. Author list recorded in local corpus header. GlycoSHIELD: grafting sampled glycan conformers onto protein structures. Local corpus: [glycoshield-preprint.md](../../literature/full-text/glycoshield-preprint.md). Note: locally held preprint; external DOI could not be verified in this build.

19. B R, B A, S P, B P, M N. NetMHCpan-4.1 and NetMHCIIpan-4.0: improved predictions of MHC antigen presentation by concurrent motif deconvolution and integration of MS MHC eluted ligand data. Nucleic acids research. 2020. doi:10.1093/nar/gkaa379 PMC7319546 Local corpus: [PMC7319546.xml](../../literature/full-text/PMC7319546.xml).

20. JB N, S K, H Y, MGD K, P B, WH H, et al.. Accurate prediction of HLA class II antigen presentation across all loci using tailored data acquisition and refined machine learning. Science advances. 2023. doi:10.1126/sciadv.adj6367 PMC10672173 Local corpus: [PMC10672173.xml](../../literature/full-text/PMC10672173.xml).

