## Data tables {#sec_s2}

The public datasets considered for the full system are listed below with the licence class of each, together with the cut-off dates of published antibody-design systems, the candidate evaluation antigens and the rule for recording sources. The base model trains on protein structures (PDB entries, AlphaFold DB models and synthetic dimers). The antibody-specific sources belong to the full system. The Data section of the main text describes how such data are curated.

**Dataset roster.** {{REF:tab_s02_roster}} gives the content and size of each source, the class of its reported licence and its role. Counts were read from release pages and database records on 5 and 6 October 2026, or are the figures that a cited paper gives for its own dataset. Terms attach to the object and not to the article that describes it, so an article under CC BY does not make its dataset CC BY. Pretrain sets are unsupervised corpora. Train sets supply supervised tasks. Calibrate sets fix a threshold. Benchmarks are held out from training. Panels supply off-target or self background. References are consulted lists or annotation tables.

| Dataset | Content and count | Licence class (terms reported) | Role |
|---|---|---|---|
| PDB [@berman2000protein] | Dated mmCIF snapshot, first biological assembly per entry | Open (CC0 1.0) | pretrain, reference |
| AlphaFold DB v6, 2025-09-15 [@varadi2022alphafold] | 241,070,489 structures; human 23,586; mouse 21,452; rat 22,152 | Open (CC BY 4.0) | pretrain, panel |
| AlphaFold DB, Foldseek-clustered subset; TED domains [@lau2024ted] | About 3 M representatives; about 550 k after the pLDDT, length and coil filters; about 350 k after the β-sheet filter | Open (CC BY 4.0) | pretrain |
| Teddymer synthetic dimers [@didi2026scaling] | 3,556,223 clusters; 510,454 representatives after the interface filters | Non-commercial (CC BY-NC 4.0) | pretrain |
| PDB multimers, filtered [@didi2026scaling] | 45,856 structures | Open (CC0 1.0) | pretrain |
| SAbDab, 2026-09-30 [@dunbar2014sabdab; @capel2026sabdab2] | 22,548 structures from 11,667 PDB entries; 6,927 antibodies; 20,111 with antigen. ML set v0.2.0: 15,810 structures, 5,424 antibodies | Open (CC BY 4.0) | train |
| SNAC-DB [@gupta2026mlready] | 15,523 curated complexes; benchmark of 113 antibody-antigen and 101 VHH-antigen complexes | Reserved (training reserved by the authors) | benchmark |
| AbDb [@ferdous2018abdb]; AACDB | AbDb: about 10 to 11 k redundancy-free Fv structures; 866 antibody-antigen entries, 825 complexes at 4.0 Å. AACDB v1.0: 7,498 complexes | Restricted (academic or author terms) | pretrain, train |
| Chimera-Bench [@ahmed2026chimerabench] | 20,509 SAbDab entries; 9,171 after quality filters; 2,981 after deduplication at 95 percent identity and 80 percent coverage; 2,922 validated complexes | No licence found | benchmark |
| FoldBench [@xu2025benchmarking] | 1,522 assemblies in nine tasks, among them 172 antibody-antigen pairs | No licence found (article CC BY-NC-ND 4.0) | benchmark |
| Smorodina panel [@smorodina2026structural] | 106 cognate VHH-antigen complexes from 91 PDB entries | Preprint CC BY 4.0; terms of the structures not stated | benchmark, panel |
| Hitawala-Gray benchmark [@hitawala2025what] | 118 antibody-antigen and 70 nanobody-antigen complexes; boundary 2021-09-30; resolution below 2.8 Å; 95 percent identity filter | Open (CC BY 4.0 release label) | benchmark |
| OAS, unpaired [@olsen2022observed] | 2,428,152,691 sequences from 91 studies, 1.115 TB | Open (CC BY 4.0) | pretrain |
| OAS, paired [@olsen2022observed] | 3,087,576 pairs from 21 studies, 3.54 GB | Open (CC BY 4.0; per-study terms differ) | pretrain |
| ABodyBuilder2 OAS models; IgFold OAS models | About 1.5 M paired Fv models, 91.8 GB; 104,994 clusters plus 1,340,180 human models | Open (CC BY 4.0); Restricted (academic licence) | pretrain |
| CoV-AbDab, 2024-02-08 | 12,916 entries | Open (CC BY 4.0) | reference |
| Thera-SAbDab, 2025-03-18 [@raybould2020therasabdab]; PLAbDab, 2024-08-28 [@abanades2024patent]; PLAbDab-nano | 1,133 entries; 176,894 rows with 78,868 unique pairs; 4,913 sequences | No licence found | reference |
| INDI2; INDI1; PairedAbNGS | About 30 M NGS VHH with 2,768 nanobody-antigen complexes; 11,228,600 NGS VHH; 7,200,634 sequences (4,280,331 unique) | Non-commercial (INDI2, PairedAbNGS); no licence found (INDI1) | benchmark |
| iReceptor; NanoLAS; cAb-Rep | 5.9 B annotated sequences; derivative collections | Restricted (commercial users pay); no licence found | not used |
| IMGT/GENE-DB v3.1.43 | 12,912 genes, 18,271 alleles | Open (CC BY 4.0) | reference |
| IgBert, p-IgGen and AbNatiV2 corpora | 2.04 B unpaired plus 1.99 M paired; 1,800,545 paired; 20.2 M VHH | Open (CC BY 4.0, IgBert); not stated (p-IgGen); Non-commercial (CC BY-NC-SA 4.0, AbNatiV2) | pretrain, benchmark |
| UniProt 2026_03 | Swiss-Prot 575,748; TrEMBL 149,430,635; UniRef100, 90, 50: 221 M, 121 M, 38.8 M | Open (CC BY 4.0) | reference |
| Reference proteomes; Human Protein Atlas v25.1 | Human 147,520 proteins in 20,652 genes; cyno 23,292 genes; mouse 21,860; rat 21,471; 20,162 genes | Open (CC BY 4.0) | panel |
| SURFY; CSPA; OpenCell | 2,886; 1,492 human; 1,310 proteins | No-derivatives or share-alike (SURFY CC BY-NC-ND 4.0; OpenCell images CC BY-SA); CSPA not stated | panel |
| MSA databases | ColabFold uniref30_2302 about 103 GB, envdb_202108 about 118 GB; BFD about 292 GB; MGnify 2026_07 over 5.7 B | Open (CC BY 4.0; CC0) | reference |
| GlyConnect 2.6.0; GlyGen 2.11.1 | GlyGen: 27,052 human glyco-site rows | Open (CC BY 4.0), except UniCarbKB CC BY-NC-ND 3.0 and OMA CC BY-SA 2.5 inside GlyGen | reference |
| IEDB, 2026-09-28 | B-cell assays 1,692,919; T-cell 578,203; MHC ligand 6,258,853; class II rows 1,975,591; 5,888 BCR groups, 3,639 with PDB ids | Open (CC BY 4.0) | reference, train |
| HGNC; Ensembl Compara | Gene groups; paralogs | Open (CC0; unrestricted) | panel |
| SKEMPI 2.0, 2018-06-06 [@jankauskaite2019skempi] | 7,085 rows from 345 PDB entries; antibody-antigen 1,211 rows from 55 entries | Open (CC BY 4.0) | train, calibrate |
| AB-Bind [@sirin2016abbind]; AbBiBench [@zhao2025abbibench] | 1,101 mutants in 32 complexes; 184,500 rows in 14 sets for 9 antigens | No licence found (AB-Bind); Open (CC BY 4.0, AbBiBench) | benchmark |
| SAAINT-DB v20260827; PPB-Affinity | 11,695 PDB entries, 1,331 with affinity, 2,589 numeric KD rows; 12,062 rows, of which antibody-antigen 1,407 | Open (MIT, CC BY 4.0); PPB-Affinity CC BY 4.0 with 3,600 rows taken from PDBbind | train |
| PDBbind v2025 | 35,924 entries | Restricted (paid; bars redistribution) | not used |
| Phillips 2021; Engelhart 2022; Makowski 2022; Shanehsazzadeh 2023 | CR9114 65,091 variants and CR6261 1,812; 71,384 scFv (log10 nM); 4,000 labelled sequences; SPR KD of trastuzumab designs | Open (CC BY; BSD) | train |
| Mason 2021, Koenig 2017, Warszawski 2019, Adams 2016, Greaney and Starr escape maps | Enrichment or binary labels | Mixed; some none found | benchmark |
| Absolut! [@robert2022unconstrained] | 159 antigens, 6.9 M CDR-H3, 1.1 B structures, 72.3 GB | Non-commercial (data CC BY-NC 4.0) | benchmark |
| ANDD, 2026; Graphinity ddG | 48,683 sequences, 9,557 affinities (2,271 predicted); 942,723 FoldX plus 20,829 Flex labels (computed) | Open (CC BY 4.0) | train |
| AbAgym; ASD v2.0; AbRank | 323,752; 1,177,819; 381,713 rows | Non-commercial | benchmark |
| TAP and Jain 2017 [@raybould2019five; @jain2017biophysical] | Jain: 137 antibodies, 12 assays. TAP: five metrics over 242 clinical-stage therapeutics | No licence found | calibrate |
| GDPa1 (Ginkgo, v1.2) | 246 IgGs, 10 assays; GDPa3 80; GDPa5 160 VHH-Fc | Restricted (custom, gated) | train |
| Harvey 2022 PSR [@harvey2022silico]; Boughter 2020 | 65,147 low and 69,155 high first-round VHH; 1,053 Fv (529 polyreactive) | Open (CC BY 4.0; CC BY) | train |
| NanoMelt; NbThermo; TEMPRO | 640 VHH Tm; 564; 567 | Non-commercial (NanoMelt, CC BY-NC-SA 4.0); papers CC BY, repositories none | benchmark, train |
| Tsuboyama 2023 | About 776,000 stabilities | Open (CC BY 4.0) | train |
| NetMHCIIpan 4.3k; HLA Ligand Atlas | Over 650,000 points; 142,625 class II peptides | Restricted (internal research only); Open (CC BY 4.0) | benchmark; train |
| OASis DB [@prihoda2022biophi] | 139,000,294 9-mers, 231 subjects | Open (CC BY 4.0; code MIT) | train |
| Sapiens; AbLang2; AbNatiV | Released language models | Open (MIT; BSD-3); Non-commercial (AbNatiV) | reference |

::: {custom-style="Table Caption"}
{{TAB:tab_s02_roster}} Dataset roster. Counts are numbers of entries, structures, sequences, rows or proteins as stated in the content column; storage sizes are in GB or TB. The licence class is the one reported by the source.
:::

**Licence classes.** The design admits CC0, CC BY 4.0, MIT, Apache 2.0 and public-domain data for weights that may be released. Non-commercial data are kept out of the lineage of released weights. The scores of a non-commercial scorer used as labels or as steering may fall outside the licence, and a head distilled from them does not. No-derivatives and share-alike sources are excluded. Sources with no licence found are public and keep all rights reserved, so they serve as references or for evaluation until written terms exist. Sources with custom, internal-research, paid or academic terms are excluded. A mixed collection is filtered by component. The licence labels are those the sources report and are not legal advice. The Omniverso code is under AGPL-3.0, which grants nothing on a weight file or on a dataset.

**Source records.** For each dataset, record its release, retrieval date, licence terms, inclusion criteria, deduplication rule and retained counts by split.

**Candidate evaluation antigens.** Candidate evaluation antigens are selected using the deposition-date and sequence-similarity criteria below. The resulting set distinguishes unseen antibody interfaces from antigens with homologues in a disclosed training set. A search of the PDB in October 2026 found 25 antigens that meet all of these conditions.

- The entry is an antibody or nanobody complex with a soluble protein antigen, at a resolution of at most 3.5 Å.
- It was deposited from 2025-01-07 to 2026-07-17, which is after the cut-offs of Chai-2, RFantibody, BoltzGen and Proteina-Complexa in {{REF:tab_s02_cutoffs}} and after the temporal cut-off $T^\ast$ (main text, Materials and Methods, Data).
- No earlier antibody complex exists on the same UniProt entry.
- No chain has 40 percent identity to a chain of an immunoglobulin entry deposited earlier.

The grade follows the training list of Proteina-Complexa. Grade A means that no entry of the list has 40 percent identity to the antigen. Grade B means at least one entry does. Grade B-high marks the grade B antigens with two or more entries at 70 percent identity. The pair after a grade B antigen gives its entries at 40 and at 70 percent identity.

- **Grade A (10).** CD30 (13HA, Fab); oncostatin M (9VWO, VHH); Rel of *C. tepidum* (9S6K, VHH); measles H (9Q1Z, Fab); B7-H3 (9LY5, Fab); GITR (9P8X, Fab); Langya G (9LEO, Fab); canine IL-31 (9UK5, Fab); Kasokero L endonuclease (9UZB, Fab); *P. vivax* CSS-PTRAMP (9NSD, VHH).
- **Grade B (9).** IL-33 (9X0J, two Fabs; 1/1); AZGP1 (13BR, Fab; 1/1); CCHFV nucleoprotein (9ZMQ, Fab; 1/0); CbpE (12QJ, Fab; 2/0); mouse IZUMO1 (9MYL, Fab; 3/0); leptin (9PUO, Fab; 1/1); macaque VWF (9QRV, Fab; 2/1); Ara h 9 (9NCD, Fab; 4/0); cathepsin D1 of *S. mansoni* (9RXI, VHH; 8/0).
- **Grade B-high (6).** CD44 HABD (32NZ, scFv; 2/2); SARS-CoV-2 nsp14 (9TH6, VHH; 6/6); CEACAM1 (23VF, Fab; 17/16); HCMV assemblin (9Y7M, Fab; 9/9); mouse MPO (21RN, two Fabs; 25/25); heparanase (9S8W, Fab; 16/16).

Homologues at 40 to 70 percent identity exist for the grade B antigens, so "held out" means an unseen antibody interface and not an unseen antigen.

**Cut-off dates of published systems.** A published result is comparable with another only if the training and test dates are known. {{REF:tab_s02_cutoffs}} gives the targets and dates reported for published systems. Every comparison with these systems uses published numbers only and states that the panels are not matched.

| System | Benchmark targets | Cut-off or boundary |
|---|---|---|
| Chai-2 [@chaidiscovery2025zeroshot] | 52 targets | PDB date cut-off 2021-09-30 (exclusive); targets with a SAbDab antigen at 70 percent identity or more over 80 percent of the query were excluded |
| RFantibody [@bennett2026atomically] | HIV Env 2NY7; RBD 6M0J; RSV-F 7LVW and 7LUC; HA 5VLI; TcdB 6C0B and 7ML7; IL-7Rα 3DI3 | SAbDab release to 2023-01-13 |
| Germinal [@millefragoso2026efficient] | PD-L1, IL3, IL20, BHRF1 | Not reported |
| BoltzGen [@stark2025boltzgen] | 3QKG, 1G13, 1JQD, 2PNY, 7AAH, 3APU, 2A1X, 3CH4, 1NB0, and PD-L1, TNF, IL-7Rα, PDGFRβ, insulin receptor | Training cut-off 2023-06-01 |
| Proteina-Complexa [@didi2026scaling] | 19 protein targets; no antibody task | Last training deposit 2024-08-02, from the released training list |
| mBER [@swanson2025mber] | 145 screened of 436 targets; list unpublished | Not reported |
| SNAC-DB benchmark [@gupta2026mlready] | 113 antibody-antigen and 101 VHH-antigen complexes | PDB deposits up to 2025-03-31 |
| Hitawala-Gray benchmark [@hitawala2025what] | 118 antibody-antigen and 70 nanobody-antigen complexes | Boundary 2021-09-30 |

::: {custom-style="Table Caption"}
{{TAB:tab_s02_cutoffs}} Targets and cut-off dates of published systems, as the cited sources report them. Dates are calendar dates. The temporal cut-off of Omniverso is $T^\ast$ = 2025-01-01.
:::

The date $T^\ast$ is later than the cut-offs of Chai-2, RFantibody, BoltzGen and Proteina-Complexa and earlier than the end of the SNAC-DB window. It therefore controls overlap with the disclosed training sets of those four systems, and supports no other claim.
