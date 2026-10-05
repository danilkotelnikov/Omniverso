# Biological claim-to-source crosswalk

This chapter is a lookup table: for every biological proposition Omniverso relies on, name the local source that argues it and the engine channel that consumes it. The table is derived from [[Data curation & availability/03 Claim approval]] and does not restate the mathematical or engineering contract; those live in the owning Engine chapter.

The crosswalk is the answer to the delta report's open item: which paper argues which claim. A row here is admissible only if the source is held locally in `literature/full-text/` and its exact locator appears in the claim-approval register.

## 1. Format and canonical structure

| Biological proposition | Local source | Engine channel that consumes it |
|---|---|---|
| Camelid VHH domains fold as single-domain $\beta$-sandwich immunoglobulins with source-scoped framework profiles and interloop disulfide patterns. | [1] | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| ANARCI classifies variable-domain type from the highest-scoring HMM alignment and renders five numbering schemes including IMGT. | [2] | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]], [[Engine/05 Maturation and Modification]] |
| IgBLAST aligns immunoglobulin sequences to germline V, D and J databases and reports domain annotations under its input and database configuration. | [3] | [[Engine/05 Maturation and Modification]], [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| ImmunoMatch estimates cognate heavy/light pairing likelihood in its training and donor-held-out datasets. | [6] | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |

## 2. Repertoire, humanness and maturation

| Biological proposition | Local source | Engine channel that consumes it |
|---|---|---|
| Somatic hypermutation targeting and substitution can be modelled from five-nucleotide sequence context. | [5] | [[Engine/05 Maturation and Modification]] |
| BioPhi/OASis scores sequence humanness against observed human antibody repertoires and reports humanisation experiments under its datasets and scoring procedure. | [4] | [[Engine/05 Maturation and Modification]], [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| AbBiBench evaluates mutation-affinity ranking across named antibody-antigen systems and preserves complex context in its benchmark design. | [13] | [[Engine/05 Maturation and Modification]] |

## 3. Interface geometry and epitope selection

| Biological proposition | Local source | Engine channel that consumes it |
|---|---|---|
| Antibody displacement in binning experiments is reversible, dose-dependent and can be driven by structurally adjacent or minimally overlapping epitopes. | [7] | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] |
| CHIMERA-Bench defines an epitope-conditioned antibody-design benchmark with curated epitope/paratope annotations and cluster-separated epitope-group, antigen-fold and temporal splits. | [8] | [[Engine/02 Antigen Conditioning]], [[Engine/06 Complex Prediction]] |
| FoldBench defines a low-homology structure benchmark whose antibody-antigen arm holds 172 pairs; source-reported pose-ranking failures increase as sampling expands. | [9] | [[Engine/06 Complex Prediction]] |
| SNAC-DB provides a curated antibody and nanobody complex dataset with independent Foldseek-Multimer clustering. | [10] | [[Engine/06 Complex Prediction]], [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] |
| Multi-seed antibody-antigen structure prediction can contain a useful pose while ranking that pose poorly; pose-selection must be measured separately from pose recovery. | [12] | [[Engine/06 Complex Prediction]] |
| Co-folding confidence scores show weak discrimination between cognate and shuffled VHH-antigen pairs in the reported benchmark. | [11] | [[Engine/06 Complex Prediction]], [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] |

## 4. Developability, liabilities and immunogenicity proxies

| Biological proposition | Local source | Engine channel that consumes it |
|---|---|---|
| TAP evaluates five sequence- and structure-derived attributes against reference distributions from clinical-stage therapeutic antibodies. | [14] | [[Engine/03 A-Priori Property Steering]], [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |
| The PSR assay measures generic polyreactivity against a heterogeneous solubilised membrane preparation and supports a candidate-level polyspecificity endpoint. | [15] | [[Engine/03 A-Priori Property Steering]], [[Engine/04 Interface-JEPA Predictive Layer]], [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] |
| Asn/Asp sequence motifs mark candidate chemical-liability sites; observed modification depends materially on structural context and stress conditions. | [16] | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |
| Variable-domain N-linked sequons can arise during somatic hypermutation; their effect depends on position, glycan occupancy and antibody context. | [17] | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |
| GlycoSHIELD grafts sampled glycan conformers to a supplied structure and reports accessibility over the enumerated conformer ensemble. | [18] | [[Engine/02 Antigen Conditioning]], [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |
| NetMHCIIpan predicts peptide-MHC-II binding or presentation rank with an internal binding core, and supports pan-allelic HLA-DR/DP/DQ modelling under version-specific training and thresholds. | [19,20] | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |

## 5. Exclusion register

The following classes of proposition are deliberately absent from this crosswalk and MUST NOT enter it via any Omniverso emitted record:

1. Binding affinity, cognate specificity or off-target polyspecificity of an Omniverso-designed candidate. Only a wet-lab assay carries that evidence.
2. Immunogenicity in humans. MHC-II rank is a proxy; immunogenicity is an assay-family claim.
3. Aggregation, expression yield or pharmacokinetics of an Omniverso-designed candidate.
4. Efficacy against any indication.
5. Anything claimed by a benchmark on Omniverso's behalf; a benchmark result is a source-reported fact about the benchmark, not about Omniverso.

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

