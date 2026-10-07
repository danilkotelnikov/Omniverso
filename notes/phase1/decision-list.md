# Omniverso decision list: data, models and splits (Phase 1, step 3)

Date: 2026-10-06. Status: proposal for the author. Nothing was downloaded. Nothing in the repository was changed. All results named here are computational.

## How to read this file

Three atlases feed it. Each claim carries a short tag that links to the file it came from.

| Tag | File |
|---|---|
| [A§n][A] | Structure atlas, section n (checked 2026-10-06) |
| [N§n][N] | Notes, `notes/research-findings.md`, section n (sequence, proteome and label atlas: sections 4.1 to 4.3) |
| [V§x][V] | Six-input novelty search, part x (searched 2026-10-06) |
| [P][P] | 25-antigen panel table, dates and resolutions verified against RCSB on 2026-10-06; the cx40, cx70 and grade columns come from an earlier worker and are not rechecked |
| [R§n][R] | Dataset registry in `documentation/Data curation & availability` |
| [PC§n][PC] | Preprocessing contract in `documentation/Data pre- and postprocessing` |
| [FS§n][FS] | `documentation/File system/01 Data plane and provenance.md` |
| [H§n][H] | `HANDOFF.md` |

Marks used in the tables.

- A row marked † rests on the earlier notes atlas (N§4.1 to N§4.3). The structure atlas did not recheck it. Rows without † were read on primary pages on 2026-10-06 in the structure atlas.
- Counts are retrieved from the file named. "Calc." marks arithmetic done here on retrieved numbers. "Assumed" marks a planning guess in the source.
- Weights-licence class. **A**: fine for commercial-capable weights. **NC**: a conservative reading forces non-commercial weights if the data enter training. **X**: barred from training. **X\***: no licence found, so all rights are reserved by default; barred until the owner gives written terms. A trailing **?** means the licence statement is missing or unverified, so the class is provisional.
- Decision words: use, use with conditions, eval-only, skip.

## Facts that stay open

These are not known. The text below does not assume them.

| Fact | Where it matters |
|---|---|
| Weights-licence policy (the author has not answered) | Section 2 offers three branches. The Section 1 table shows the class of each row, so any answer can be applied. |
| Google Cloud quota (GPU type, region), billing type, sign-up date ([H§1][H], [H§6][H]) | Competitor runs and judging in Phase 2. No data decision here depends on it. |
| GPU node: disk, network to the CPU node, scheduler, walltime, outbound internet, container support ([H§6][H]) | How training shards and profiling data reach the GPU node. |
| Free space on the CPU node (the author says about 2.5 TB, unverified) ([H§1][H]) | Section 6 compares the known sizes with this figure. |

## Section 1. Decision list

One table. Rows are sorted by role: training, prior, label, calibration, evaluation, reference. Abbreviations: **n/o** = size not obtained; **n/g** = no URL in the files. A licence quote appears only where an atlas quoted it. Size is the size to fetch, not the size on disk after unpacking.

| Item | Version and date | Role | Decision | Conditions | Class | Size to fetch | Source URL | Confidence |
|---|---|---|---|---|---|---|---|---|
| PDB (wwPDB, RCSB, PDBe, PDBj) | Continuous; counts read 2026-10-06 after the 2026-09-30 release; 260,724 released entries | training | use | Freeze a dated snapshot. Name the split date field (deposit or release); the counts differ by 1.5 times. Re-run counts at the freeze date. Filters in Section 3. | A (CC0 1.0) | n/o for mmCIF only. The whole archive is "over 1TB". Registry reserves 120 GB (planning, not measured). | https://www.wwpdb.org/ftp/pdb-ftp-sites | Verified [A§1][A] |
| SAbDab2, with the SAbDab2-nano view | UI 2.1.1, API 2.1.4; read 2026-10-06; 22,548 instances, 11,667 PDB ids, 6,927 antibodies, 20,111 instances with antigen. Nano: SD-H 4,613, SD-L 89, VNAR 91 | training | use | Pin the weekly state: save the summary CSV once and record its hash. Antigen chains are assigned by proximity, so crystallisation partners can be listed as antigens. The set holds low-resolution entries, residue anomalies and pathogenic antibodies. | A (CC BY 4.0, paper and API document) | n/o (no size on the page) | https://sabdab.opig.stats.ox.ac.uk/about | Verified [A§2a][A] |
| SAbDab2 ML set | v0.2.0, Zenodo record 22019991, 2026-08-20; 15,810 structures, 8,796 PDB ids, 5,424 antibodies, 10,395 with antigen | training | use | Cropped Fv plus antigen, at most 3.5 A, non-pathogenic. Cluster split, not a date split. Protein-only antigen count not given: compute it. The preprint and Zenodo disagree on holo and apo counts (unresolved). Omniverso's own split rules the paper's test set. | A (CC BY 4.0, Zenodo metadata) | 889,347,536 bytes | https://zenodo.org/records/22019991 | Verified; README inside the archive unread [A§2c][A] |
| Teddymer | Files 2025-02-26, 2026-03-02, 2026-05-02; built on AFDB v4. 10,089,503 dimers, 3,556,223 clusters; training subset 510,454 representatives, 7,112,609 data points | training | use with conditions (Policy B or C only) | Filters: interface length above 10, interface pAE below 10, interface pLDDT above 70. Site licence: "All files are available under a Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)". NVIDIA ships commercially usable Proteina-Complexa weights trained on it; a third party needs written permission. Synthetic dimers: the interfaces are intra-chain contacts of predicted monomers. No antibody content. | NC | `teddymer.tar.gz` 20.5 GB (clusters, metadata, representatives). `teddymer_dimerpdbs.tar` 351.6 GB (coordinates). `teddb_afdb50.tar.gz` 59.5 GB. `teddb.tar.gz` 320.4 GB. | http://teddymer.foldseek.com/ | Verified [A§9][A] |
| AFDB-NVIDIA predicted dimers | In AFDB since 2026. 1,754,242 high-confidence homodimers (ipSAE-min at least 0.6, pLDDT-avg at least 70, clashes at most 10); 56,956 to about 80,000 high-confidence heterodimers (update 2026-05-19) | training | use with conditions | Licence for this subset is not stated; the AFDB-wide CC BY 4.0 is the likely cover. Confirm with afdbhelp@ebi.ac.uk. Similar-length dimers only, so no antibody-antigen signal. Check overlap with test antigens. | A? | `homodimer_metadata.csv` 5.6 GB; `heterodimer_metadata.csv` 2.3 GB; tar chunks and MSAs: total not read | https://ftp.ebi.ac.uk/pub/databases/alphafold/collaborations/nvda/README.txt | Partly verified [A§8c][A] |
| PDB multimers, filtered (Complexa recipe) | Complexa list: 45,856 ids; latest deposit 2024-08-02, latest release 2024-08-21 | training | use | Rebuild from PDB with Omniverso's own date cut. Complexa filter: binder 50 to 250 residues, target chain at least 50, resolution better than 5 A, then Boltz-2 refolding with ipAE at most 10, complex ipLDDT at least 0.8, ipTM at least 0.5. The Boltz-2 step is a teacher-derived filter. Omniverso count: to be measured. | A | In the PDB row | n/g | Verified [A§10b][A] |
| PINDER | Release 2024-02 (PDB as of 2024-01-29). Train 1,560,682 dimers in 42,220 clusters; PINDER-XL 1,955 clusters; PINDER-S 250; PINDER-AF2 180 | training | use with conditions | Take `index.parquet` and selected dimers, not the 1 TB tree. Dataset licence not found (code Apache-2.0): ask the maintainers in writing, or rebuild from PDB and AFDB. Dimers only; stops Feb 2024; interface-level clusters, not epitope-level. Antibody-containing dimer count not obtained. | X* | Archives 176.3 GB; complete tree about 1.04 TB; index n/o | https://github.com/pinder-org/pinder ; https://pinderdata.org/2024-02/ | Partly verified [A§7][A] |
| AFDB v6, general monomers | v6, changelog 2025-09-15; 241,070,489 structures; UniProt 2025_03 | training | use | Pick Foldseek cluster representatives with mean pLDDT at least 80 and length 32 to 256 (the Proteina-Complexa filter). Record v6. The FTP has no single archive of all 241 M structures, so the bulk route is not settled. | A (CC BY 4.0) | Per-proteome tars (see the reference rows). Full-set route n/o | https://alphafold.ebi.ac.uk/download | Verified [A§8a][A] |
| ABodyBuilder2 OAS models † | About 1.5 M paired Fv models | training | use with conditions | Teacher errors apply. Disclose as teacher-derived; no-teacher ablation (Section 3). | A (CC BY 4.0; code BSD-3) | 91.8 GB | n/g (Zenodo record 10280181 named in the notes) | Notes only [N§4.1][N] |
| IgFold OAS models † | 104,994 clusters plus 1,340,180 human | training | skip (quarantine) | JHU academic licence; data licence unstated. | X* | n/o | n/g | Notes only [N§4.1][N] |
| SNAC-DB | v2.1, 2026-06-01. 20,445 structures: 12,891 antibody complexes, 3,634 nanobody complexes, 2,838 unbound antibodies, 1,082 unbound nanobodies (includes TCR entries) | training | skip | "All other rights are reserved, including those for text and data mining, AI training and similar technologies." Academic, non-commercial use only. Rebuild a similar selection from PDB (CC0). Benchmark folder as a test reference only after written confirmation from Sanofi (patent.gos@sanofi.com). | X | 11,546,567,054 bytes (not proposed) | https://zenodo.org/records/20500158 | Verified [A§3][A] |
| AlphaFold 3 output, as labels or distillation targets | Terms last modified 2024-11-09 | training | skip | "must not use ... AlphaFold 3 output to train machine learning models ... for biomolecular structure prediction similar to AlphaFold 3." Ask Google whether a generative design model counts as "similar". | X | n/a | https://github.com/google-deepmind/alphafold3/blob/main/WEIGHTS_TERMS_OF_USE.md | Verified [A§10][A] |
| OAS unpaired † | 2,428,152,691 sequences, 91 studies; Briney 2019 plus Soto 2019 are 72%; camel 1.61 M | prior | use with conditions | Donor-capped, 95%-clustered subsample; prior and auxiliary loss only. Per-study licences unverified. Fetch by shard. | A (CC BY 4.0) | 1.115 TB (registry reserved 350 GB) | https://opig.stats.ox.ac.uk/webapps/oas/ (registry locator) | Notes only [N§4.1][N] |
| OAS paired † | 3,087,576 pairs, 21 studies; Jaffe 2022 is 45% | prior | use with conditions | Hold out whole donors. CDR-H3 80% check against SAbDab and CoV-AbDab. | A (CC BY 4.0) | 3.54 GB | https://opig.stats.ox.ac.uk/webapps/oas/ (registry locator) | Notes only [N§4.1][N] |
| IgBert and p-IgGen corpora † | IgBert: 2.04 B unpaired plus 1.99 M paired (Zenodo 10876909). p-IgGen: 1,800,545 paired (Zenodo 13880874) | prior | use with conditions | Frozen paired-Fv language model as encoder or likelihood score; small-weight product-of-experts term. The notes give CC BY 4.0 for IgBert data only. Weights licences and the p-IgGen data licence are not in the files. | A (IgBert data); A? (rest) | n/o | n/g | Notes only [N§4.1][N] |
| INDI1 † | 11,228,600 NGS VHH | prior | use with conditions | Licence unverified; check first. | A? | n/o | n/g | Notes only [N§4.1][N] |
| SKEMPI 2.0 † | 2018-06-06; 7,085 rows, 345 PDBs; antibody-antigen 1,211 rows, 55 PDBs | label | use | ddG head and calibration. | A (CC BY 4.0) | n/o | https://life.bsc.es/pid/skempi2 (registry locator) | Notes only [N§4.2][N] |
| SAAINT-DB | v20260827 (Zenodo 22134324); 11,695 PDBs, 1,331 with affinity, 2,589 numeric KD rows | label | use | Structure and affinity link. The counts are from the notes and were not re-read. | A (CC BY 4.0; repo MIT) | `processed_pdb_models_20260827.tar.gz` 1,783,577,188 bytes; `unprocessed_mmcifs_20260827.tar.gz` 4,101,681,583 bytes | https://zenodo.org/records/22134324 | Licence and sizes verified [A§11][A]; counts † [N§4.2][N] |
| PPB-Affinity † | 12,062 rows; antibody-antigen 1,407 | label | use with conditions | Drop the 3,600 rows taken from PDBbind. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| Phillips 2021 CR9114 and CR6261 † | CR9114 65,091 variants; CR6261 1,812 | label | use | Registry gives 65,094 for CR9114 (see 7c). | A (CC BY; repo MIT) | n/o | n/g | Notes only [N§4.2][N] |
| Engelhart 2022 AlphaSeq † | 71,384 scFv, log10 nM | label | use | | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| Makowski 2022; Shanehsazzadeh 2023 † | 4,000 labelled sequences; SPR KD of trastuzumab designs | label | use with conditions | The notes name no condition. | A (CC BY 4.0; BSD) | n/o | n/g | Notes only [N§4.2][N] |
| Harvey 2022 PSR † | 65,147 low and 69,155 high first-round VHH | label | use with conditions | Labels general polyreactivity of each sequence. It carries no label for a named off-target protein. | A (CC BY 4.0; repo MIT) | n/o (registry reserves 4 GB, planning) | https://doi.org/10.1038/s41467-022-35276-4 (registry locator) | Notes only [N§4.2][N] |
| Boughter 2020 † | 1,053 Fv (529 polyreactive) | label | use with conditions | The notes name no condition. | A (CC BY; repo MIT) | n/o | n/g | Notes only [N§4.2][N] |
| IEDB † | 2026-09-28. B-cell assays 1,692,919; T-cell 578,203; MHC ligand 6,258,853; class II rows 1,975,591; 5,888 BCR groups, 3,639 with PDB ids | label | use | Epitope annotation and a retrained MHC-II head. The IEDB machine-learning statement is unverified. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| HLA Ligand Atlas † | 142,625 class II peptides | label | use | | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| OASis DB † | 139,000,294 9-mers, 231 subjects | label | use | Human-only; penalises VHH. | A (CC BY 4.0; code MIT) | n/o (registry reserves 22 GB) | n/g | Notes only [N§4.2][N] |
| Sapiens, AbLang2 † | Models | label | use | Scorers. | A (MIT; BSD-3) | n/o | n/g | Notes only [N§4.2][N] |
| CoV-AbDab † | 2024-02-08; 12,916 entries | label | use with conditions | Leakage check against held-out sets. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.1][N] |
| ANDD † | 2026; 48,683 sequences, 9,557 affinities (2,271 predicted) | label | use with conditions | Flag the predicted rows. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| Graphinity ddG † | 942,723 FoldX labels plus 20,829 Flex labels | label | use with conditions | Computed, not measured. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| Tsuboyama 2023 † | About 776,000 stabilities | label | use with conditions | Generic stability prior. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| NbThermo † (TEMPRO is not used) | 564 (TEMPRO 567) | label | use (NbThermo data only) | TEMPRO repository has no licence. | A? | n/o | n/g | Notes only [N§4.2][N] |
| GDPa1 (Ginkgo) † | v1.2; 246 IgGs, 10 assays | label | use with conditions | Custom, gated licence. The notes say the terms bar sale, transfer or licensing. The LICENSE.md text and GDPa2.1 to 2.5 terms are unverified. | NC? | n/o | n/g | Notes only [N§4.2][N], [N§4.4][N] |
| Jain 2017 and TAP † | Jain: 137 mAbs, 12 assays. TAP bands revised 2025-02-24 | calibration | use with conditions | Re-implement the TAP metrics. Use Jain for calibration only. Jain SI licence unverified. | X* | n/o | https://doi.org/10.1073/pnas.1616408114 (registry locator) | Notes only [N§4.2][N] |
| Smorodina cognate and decoy panel | 106 cognate VHH-antigen complexes from 91 PDB entries; 11,342 decoys in the abstract against 11,130 by the registry's count | calibration | use with conditions | Registry row only; no atlas checked it. "CC BY 4.0 preprint label"; object terms unreviewed. The notes ask for a native complex plus two mismatched decoys per target. | A? | n/o (registry reserves 6 GB) | https://www.biorxiv.org/content/10.64898/2026.03.02.709004v1 | Registry only [R§1.2][R] |
| AbBiBench † | 184,500 rows (paper), 14 sets, 9 antigens; 71% CR9114 | calibration | eval-only (panels may calibrate) | The registry's Hugging Face id is wrong; the right id is not in the files. | A (CC BY 4.0) | n/o | n/g | Notes only [N§4.2][N] |
| CHIMERA-Bench | v1.0, repo pushed 2026-06-09. 2,922 complexes from 2,721 PDB structures; at most 4.0 A; epitope-group 2,338/292/292; antigen-fold 2,338/292/292; temporal 2,337/292/293 | evaluation | eval-only | The registry's partition rule removes its test members from training. Temporal cut date not read. | A (CC BY 4.0 by README badge and HF tag; code MIT) | Residue graphs 5.8 GB extra; base n/o | https://github.com/mansoor181/chimera-bench | Verified [A§11][A] |
| FoldBench and Hitawala-Gray | FoldBench: 1,522 assemblies, 172 Ab-Ag pairs. Hitawala-Gray: 118 Ab-Ag and 70 Nb-Ag complexes, boundary 2021-09-30 | evaluation | eval-only | Notes: FoldBench article CC BY-NC-ND, data unlicensed. Registry: article CC BY 4.0. Not settled (7c). Hitawala-Gray: CC BY 4.0 release label in the registry. | FoldBench X*; Hitawala-Gray A? | n/o | https://doi.org/10.1038/s41467-025-67127-3 ; https://zenodo.org/records/14722282 | Registry and notes only [R§1.1][R], [N§4.5][N] |
| AB-Bind † | 1,101 mutants, 32 complexes | evaluation | eval-only | No terms stated. | X* | n/o | n/g | Notes only [N§4.2][N] |
| Mason 2021, Koenig 2017, Warszawski 2019, Greaney and Starr escape maps † | Enrichment or binary labels (Adams 2016: skip) | evaluation | eval-only | Mixed licences, some none. Koenig licence unverified. | X* until checked | n/o | n/g | Notes only [N§4.2][N] |
| Absolut! † | 159 antigens, 6.9 M CDR-H3, 1.1 B structures | evaluation | eval-only | Data CC BY-NC 4.0; software licence restrictive; the GitHub repository has no licence. The registry plans an 80 GB slice for pretraining, which conflicts with this verdict (7c). | NC | 72.3 GB (not proposed) | https://doi.org/10.1038/s43588-022-00372-4 (registry locator) | Notes only [N§4.2][N] |
| AbAgym, ASD v2.0, AbRank † | 323,752; 1,177,819; 381,713 | evaluation | eval-only | Non-commercial. | NC | n/o | n/g | Notes only [N§4.2][N] |
| PairedAbNGS † | 7,200,634 sequences (4,280,331 unique) | evaluation | eval-only | Non-commercial organisations only. | NC | n/o | n/g | Notes only [N§4.1][N] |
| INDI2 † | 2026; about 30 M NGS VHH, 67,479 patent, 2,768 Nb-antigen complexes | evaluation | eval-only (a prior under Policy B) | Non-commercial organisations only. | NC | n/o | n/g | Notes only [N§4.1][N] |
| NanoMelt † | 640 VHH Tm | evaluation | eval-only | CC BY-NC-SA 4.0. | NC | n/o | n/g | Notes only [N§4.2][N] |
| AbNatiV and AbNatiV2 † | v2: 20.2 M VHH | evaluation | eval-only | CC BY-NC-SA 4.0. Scores may sit outside the licence; distilled heads do not. Zenodo record unverified. | NC | n/o | n/g | Notes only [N§4.1][N], [N§4.4][N] |
| NetMHCIIpan 4.3k † | Over 650,000 points | evaluation | eval-only | Internal research only. Ask DTU. | X* | n/o | n/g | Notes only [N§4.2][N] |
| Adaptyv competition data (EGFR, Nipah) † | Competition sets | evaluation | eval-only | ODbL is share-alike; the effect on weights is not settled. | A? | n/o | n/g | Notes only [N§4.2][N] |
| Competitor target lists and cut-offs † | Chai-2: 52 targets, cut-off 2021-09-30. RFantibody: 2NY7, 6M0J, 7LVW/7LUC, 5VLI, 6C0B/7ML7, 3DI3. Germinal: PD-L1, IL3, IL20, BHRF1. BoltzGen: nine PDB targets plus five named. Proteina-Complexa: 19 protein targets. mBER: 145 of 436 targets, list unpublished | evaluation | use for comparison | Sets the leakage margin of the 25-antigen panel. | n/a | n/a | n/g | Notes only [N§4.2][N] |
| Boltz-2 (judge, teacher) | MIT; PDB entries released before 2023-06-01 | evaluation | use | Judge and pseudo-complex teacher. Needs a second co-folder to avoid shared errors. | A (MIT) | Weights n/o | https://www.biorxiv.org/content/10.1101/2025.06.14.659707 | Verified [A§10][A] |
| Chai-1 (judge, second co-folder) | Apache-2.0; PDB release cut-off 2021-01-12 | evaluation | use | The repository README says Apache-2.0 for code and weights; the v2 report text still says non-commercial. The repository is newer. | A (Apache-2.0) | Weights n/o | https://github.com/chaidiscovery/chai-lab | Verified [A§10][A] |
| AlphaFold 3 (judge) | Cut-off 2021-09-30 | evaluation | eval-only | Non-commercial judge only, by or for non-commercial organisations. Its output must not train a model (see the training row). | NC | n/o | https://github.com/google-deepmind/alphafold3/blob/main/WEIGHTS_TERMS_OF_USE.md | Verified [A§10][A] |
| Competitor weights: Proteina-Complexa, La-Proteina, BoltzGen, RFantibody, Germinal | Complexa and La-Proteina: NVIDIA Open Model License, "Models are commercially usable." BoltzGen: MIT. RFantibody: MIT by README, RF2 cut-off 2023-01-13. Germinal: no weights; needs PyRosetta (academic licence) | evaluation | use as competitors | Not initial weights: the author trains from scratch. NVIDIA terms: Trustworthy AI terms; the licence ends if you sue over the Model. RFantibody weights rest on one README sentence. BoltzGen also pulls SolubleMPNN and ESMFold2 (33 GB; licence not checked). Germinal's pipeline limits commercial use. | A (NC for the Germinal pipeline) | n/o | https://github.com/NVIDIA-BioNeMo/Proteina-Complexa ; https://github.com/RosettaCommons/RFantibody ; https://huggingface.co/boltzgen/boltzgen-1 ; https://github.com/SantiagoMille/germinal | Verified [A§10][A] |
| AFDB Foldseek clusters v6 | Uploaded 2026-08-10 (file 2: 2026-03-27; file 6: 2026-03-28) | reference | use | File 5 dedupes and gives AFDB cluster exposure of test antigens. | A (CC BY 4.0) | File 5 1.9 GB; file 1 1.5 GB; file 2 47.6 MB; file 6 4.1 GB; file 7 1.7 GB | https://afdb-cluster.steineggerlab.workers.dev/ | Verified [A§8b][A] |
| AFDB human, mouse and rat archives v6 | 23,586; 21,452; 22,152 structures | reference | use | Self-proteome surfaces and profiling monomers. No macaque, rabbit, pig or dog archive exists. | A (CC BY 4.0) | 5,177,506,304; 3,782,078,976; 3,776,509,440 bytes | https://ftp.ebi.ac.uk/pub/databases/alphafold/ | Verified [A§8a][A] |
| UniProt 2026_03 † | Swiss-Prot 575,748; TrEMBL 149,430,635; UniRef100, 90, 50: 221 M, 121 M, 38.8 M | reference | use | | A (CC BY 4.0) | n/o | https://www.uniprot.org/help/license (licence page only) | Notes only [N§4.1][N] |
| Reference proteomes † | Human 147,520 proteins, 20,652 genes, 20,416 reviewed; cyno 23,292 genes; mouse 21,860; rat 21,471; rhesus, rabbit, pig, marmoset | reference | use | Self-proteome panel. The registry gives 147,506 human entries (7c). | A (CC BY 4.0) | Panel FASTA under 100 MB (notes, not measured) | https://www.uniprot.org/help/license (licence page only) | Notes only [N§4.1][N] |
| Human Protein Atlas v25.1 † | 20,162 genes | reference | use | The registry still labels it CC BY-SA 3.0. | A (CC BY 4.0) | n/o (registry reserves 10 GB) | https://www.proteinatlas.org/about/licence (registry locator) | Notes only [N§4.1][N] |
| HGNC and Ensembl Compara † | Gene groups; paralogs | reference | use | Paralog neighbours. | A (CC0; unrestricted) | n/o | n/g | Notes only [N§4.1][N] |
| IMGT/GENE-DB v3.1.43 † | 12,912 genes, 18,271 alleles | reference | use | Tools are licensed separately. | A (CC BY 4.0) | n/o | https://www.imgt.org/about/termsofuse.php (registry locator) | Notes only [N§4.1][N] |
| IMGT/3Dstructure-DB | Program 4.13.0 (2024-05-23); 9,429 entries; looks stale | reference | eval-only (reference) | IMGT numbering and domain annotation. Licence not re-read for this database. | A? | n/o | https://www.imgt.org/3Dstructure-DB/ | Partly [A§11][A] |
| MSA databases † | ColabFold uniref30_2302 about 103 GB; envdb_202108 about 118 GB; BFD about 292 GB; MGnify 2026_07 over 5.7 B | reference | use | MSAs for antigens and for the co-folding judges. Pin archive hashes. | A (CC BY 4.0 for ColabFold and BFD; CC0 for MGnify) | uniref30_2302 + envdb_202108: about 221 GB; BFD about 292 GB (not proposed) | https://github.com/sokrypton/ColabFold (registry locator) | Notes only [N§4.1][N] |
| GlyConnect 2.6.0 and GlyGen 2.11.1 † | GlyGen: 27,052 human glyco-site rows; 59,520 N-X-S/T sequons in 15,384 of 20,427 sequences (the notes' own count) | reference | use with conditions | Filter by source: leave out UniCarbKB (CC BY-NC-ND 3.0) and OMA (CC BY-SA 2.5). GlyTouCan and GlyConnect counts unverified. | A (CC BY 4.0 after the filter) | n/o | n/g | Notes only [N§4.1][N] |
| Thera-SAbDab | CSV modified 2025-03-18; 1,133 entries | reference | eval-only (contamination reference) | No licence on the search or about pages; all rights reserved. | X* | n/o | https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/therasabdab/search/ | Verified [A§2d][A] |
| PLAbDab and PLAbDab-nano | Files 2024-08-28/29 and 2025-10-22. Rows: 176,894, unique pairs 78,868, PDB-derived 12,778 †; nano 4,913 sequences, 4,457 VHH † | reference | eval-only (reference) | No data licence; code BSD-3. Contamination checks only, until OPIG gives written terms. Structures are ABodyBuilder2 predictions. | X* | `paired_sequences.csv.gz` 11,392,439 bytes; `unpaired_sequences.csv.gz` 43,960,421; `plabdab_models.tar.gz` 4,833,496,670; `plabdab_data.tar.gz` 5,045,787,915; nano: 351,559; 334,071; 17,702 | https://opig.stats.ox.ac.uk/webapps/plabdab/ ; https://opig.stats.ox.ac.uk/webapps/plabdab-nano/ | Sizes and licence verified [A§5][A]; row counts † [N§4.1][N] |
| AbDb and abYbank | Snapshot `abdb_20260930.zip`, modified 2026-10-03. Current counts n/o (2019 build: 5,025 antibodies, 1,924 non-redundant) | reference | eval-only (reference) | No licence found. `AbClusters.txt` is an independent redundancy list to check Omniverso's clustering. Adds no structures beyond SAbDab2. | X* | 4.2 GB | http://www.abybank.org/abdb/snapshots/ | Partly [A§4][A] |
| AACDB | v1.0, launched 2024-05-30; 7,498 entries; PDB entries up to Nov 2023 | reference | eval-only (reference) | No licence stated ("freely accessible" is access, not a licence). Annotation and epitope checks only. | X* | `complex_structure.zip` 837,125,827; `antibody_structure.zip` 386,148,064; `antigen_structure.zip` 454,464,398; `complex_fasta.zip` 5,785,862; `interacting_res_SASA.zip` 4,479,436; `interacting_res_distance.zip` 5,755,088 bytes | https://i.uestc.edu.cn/AACDB/download.html | Verified [A§6][A] |
| NAStructuralDB | mAbs 2026 | reference | skip | Terms not verified; the article is CC BY-NC. | X* | n/o | n/g | Partly [A§11][A] |
| SURFY, CSPA, OpenCell † | 2,886; 1,492 human; 1,310 | reference | SURFY eval-only (re-derive from UniProt); CSPA use with conditions; OpenCell skip | SURFY CC BY-NC-ND 4.0; CSPA none stated; OpenCell images CC BY-SA. | SURFY NC; CSPA X*; OpenCell skip | n/o | n/g | Notes only [N§4.1][N] |
| Proteina-Complexa PDB multimer id list | 45,856 ids | reference | use | Input for the 40 and 70 percent identity counts of the leakage audit. | A (Apache-2.0 repository) | 229 KB | https://raw.githubusercontent.com/NVIDIA-BioNeMo/Proteina-Complexa/dev/assets/data/pdb_multimer_ids.txt | Verified [A§10b][A] |
| iReceptor, NanoLAS, cAb-Rep, PDBbind v2025 † | iReceptor 5.9 B sequences (login); PDBbind 35,924 entries | reference | skip | iReceptor: commercial users pay since 2026-08-31. NanoLAS and cAb-Rep: derivative, no licence. PDBbind: paid, bars redistribution. | iReceptor NC; NanoLAS and cAb-Rep X*; PDBbind X | n/o | n/g | Notes only [N§4.1][N], [N§4.2][N] |

## Section 2. Weights-licence policy, three branches

The author has not chosen a policy. The answer is not needed to start Phase 1 downloads. Only the 351.6 GB Teddymer coordinate file and the non-commercial sequence and label sets depend on it. The 20.5 GB `teddymer.tar.gz` is needed first for the exposure audit under every branch. Reading it for an audit does not train a model. The download itself stays under CC BY-NC 4.0.

### Barred under every branch

Two items stay out whatever the author decides.

| Item | Why | Source |
|---|---|---|
| SNAC-DB | The licence reserves text and data mining and AI training and limits use to academic non-commercial work. A non-commercial weights release does not cure that. Rebuild a similar selection from PDB (CC0), or ask Sanofi in writing. | [A§3][A], [A§13][A] |
| AlphaFold 3 output | Its terms bar training a model "for biomolecular structure prediction similar to AlphaFold 3". AF3 can be a non-commercial judge only. Whether a generative design model counts as "similar" is a question for Google. | [A§10][A], [A§13][A] |

Sources with no licence (PLAbDab, PLAbDab-nano, Thera-SAbDab, AbDb, AACDB, the PINDER data) stay out of training until the owner gives written terms. NetMHCIIpan (internal research only) and PDBbind (paid, bars redistribution) stay out as well. These stay open. Section 7 lists the questions.

### Policy A: commercial-capable weights (recommended)

Every class A row in Section 1 stays in, with its stated conditions.

| Stays in | Rows |
|---|---|
| Structures | PDB, SAbDab2 and its ML set, AFDB v6 monomers, filtered PDB multimers, ABodyBuilder2 OAS models (teacher-derived, disclosed) |
| Sequences | OAS unpaired and paired, IgBert and p-IgGen once their weights licences are read |
| Labels | SKEMPI, SAAINT-DB, PPB-Affinity without the PDBbind rows, Phillips, Engelhart, Makowski, Shanehsazzadeh, Harvey, Boughter, IEDB, HLA Ligand Atlas, OASis, Sapiens, AbLang2, CoV-AbDab, ANDD, Graphinity, Tsuboyama, NbThermo |
| References | AFDB clusters and proteome archives, UniProt, reference proteomes, HPA, HGNC and Ensembl, IMGT, MSA databases, GlyGen and GlyConnect after the source filter |
| Waits for a licence answer | AFDB-NVIDIA dimers (A?), INDI1 (A?), p-IgGen data (A?) |
| Out (NC or X\*) | Teddymer, INDI2, PairedAbNGS, Absolut!, AbAgym, ASD v2.0, AbRank, NanoMelt, AbNatiV2, SURFY, GDPa1 (NC?), iReceptor, and the unlicensed sources above |

What the mixture loses.

- **Generic complexes.** Teddymer is out. It supplies 510,454 cluster representatives and 7,112,609 data points ([A§9][A]). Proteina-Complexa trained on Teddymer plus PDB multimers at 8:2. Its paper says that including Teddymer "dramatically boosts performance" in an ablation ([A§9][A]). The registry derives a loss of 4.1 times to 24 times in unique design successes when the corpus is withheld, by arithmetic on the paper's raw ablation values ([R§1.1][R]). The atlases did not recheck that range.
- **Substitutes for Teddymer under A.** (1) AFDB-NVIDIA predicted dimers, with 56,956 to about 80,000 high-confidence heterodimers and 1,754,242 homodimers ([A§8c][A]), once EMBL-EBI confirms the licence. (2) PDB multimers: Complexa kept 45,856 under its cut. (3) PINDER rebuilt from PDB and AFDB. (4) Teddymer-style domain pairs rebuilt from AFDB v6 and TED domain assignments, as the registry suggests ([R§1.1][R]). The licence of TED at its original source is in no file. The Teddymer site puts all files it hosts, which include the TED databases, under CC BY-NC 4.0. Not settled; reading the TED licence page would settle it.
- **VHH sequence depth.** INDI2 (about 30 M), PairedAbNGS and AbNatiV2 (20.2 M VHH) are out. What remains: camel sequences in OAS unpaired (1.61 M), INDI1 (11,228,600, licence unverified), 134,302 first-round VHH from Harvey 2022 (calc.: 65,147 plus 69,155) and the SAbDab2 single-domain structures.
- **Labels.** AbAgym, ASD v2.0 and AbRank were never training signal in the notes ([N§4.2][N]). The loss is small. NanoMelt scores can still be an eval-only comparison.

What the mixture gains. The weights fall in the same licence class as Boltz-2, Chai-1 and BoltzGen. Any lab or company can use them. No question to NVIDIA or the Steinegger lab is needed.

### Policy B: non-commercial weights allowed

Everything in Policy A stays. These rows are added.

| Added | What it brings |
|---|---|
| Teddymer | The Complexa recipe for the generic-complex stage: 510,454 representatives, 8:2 with PDB multimers |
| INDI2 | About 30 M NGS VHH, 67,479 patent sequences, 2,768 nanobody-antigen complexes |
| PairedAbNGS | 7,200,634 paired sequences (4,280,331 unique) |
| AbNatiV2 | 20.2 M VHH; a scorer for labels or steering. Scores may sit outside the licence; a head distilled from them does not. |
| Absolut! | 159 antigens, 6.9 M CDR-H3; the registry plans an 80 GB slice. Software licence is restrictive. |
| AbAgym, ASD v2.0, AbRank, NanoMelt | Larger mutation-effect label sets and 640 VHH melting temperatures |
| GDPa1 | 246 IgGs, 10 assays, if its gated terms allow it (text unverified) |

What the mixture gains. The Complexa stage-3 recipe at full strength, and VHH sequence depth about 19 times larger than camel OAS alone (calc.: 30 M against 1.61 M). What it loses. The weights cannot go into a commercial product. The SaaS part of the paper is in scope ([H§3][H]); whether a hosted service counts as commercial use of non-commercial weights is not settled in any file, and counsel would settle it. SNAC-DB and AF3 output stay barred even here.

### Policy C: A as the release line, plus an ablation

The release model trains on the Policy A mixture. The paper adds a with and without ablation of the one or two non-commercial datasets that matter most. The NC arm is research evidence; its weights are not released, or are released under non-commercial terms. That is the author's call.

| Ablation arm | Data | Why this one |
|---|---|---|
| A | Policy A mixture | Release line |
| A + Teddymer | A plus 510,454 representatives at the Complexa 8:2 mix | Only dataset with published evidence of a large effect: the Complexa ablation ([A§9][A]) |
| A + AFDB-NVIDIA dimers | A with the licence-checked substitute | Shows whether the substitute closes the gap, which decides whether Policy B is ever needed |
| A + INDI2 (second pick, optional) | A plus the VHH NGS set | Largest VHH sequence resource. No file shows that it helps a generator, so this pick is a guess |

Run the ablation at the 50 M scale of the scaling study at fixed GPU-hours ([N§2][N]). The cost per arm is to be measured after throughput profiling. The extra data for the Teddymer arm is the 351.6 GB coordinate file.

What it gains. The author sees what the NC data are worth before choosing a release licence. What it costs. One more training arm per dataset, and a decision on whether the NC arm's weights are released.

### Recommendation

Use Policy A as the release line, and add the Policy C Teddymer arm if compute allows after profiling. Policy A keeps the weights usable by anyone and avoids a licence question that only NVIDIA and the Steinegger lab can answer, and the ablation then shows what that choice costs.

## Section 3. Training mixture by stage

The stages follow the staged plan in [N§2][N]. The mixture below uses Policy A rows. Policy B and C swaps are marked. A count appears only if an atlas or the notes carry it. Every other count reads "to be measured at curation", and the measurement is named in the last table of this section.

### 3a. Stages

| Stage | Sources (Section 1 rows) | Target counts | Filters | Where the counts come from |
|---|---|---|---|---|
| 1. Encoder-decoder (trained first, then frozen) | AFDB v6 cluster representatives; PDB chains; Fv and VHH chains from SAbDab2 so the decoder sees CDR-H3 and VH/VL geometry | 100 to 200 k optimiser steps (guess). AFDB, PDB-chain and Fv chain counts: to be measured at curation (M1, M2, M5). | AFDB: mean pLDDT at least 80, length 32 to 256. PDB chains: length 50 to 256, at most 5.0 A, under 50% loops. Drop test components, entries deposited on or after the test cut-off, and buffer entries (Section 5). | Steps: Sol, [N§2][N]. Filters: Proteina-Complexa precedent, which fine-tuned its autoencoder on 110,976 PDB chains, [A§10b][A]. La-Proteina autoencoders cover proteins up to 512, 896 and 256 residues, [A§10b][A]. The notes say the decoder's training data are unstated in the specification ([N§1][N]). |
| 2. General flow on monomers | AFDB v6 cluster representatives (file 5 of the Foldseek clusters dedupes) | Unique monomers: to be measured at curation (M1). Exposures: a compute choice, set after profiling. Sol's guess for a 160 M denoiser without triangles is 36 to 57 M samples in 14 days and 77 to 121 M in 30 days. | Same AFDB filter as stage 1. Report Foldseek exposure of the 25 panel antigens and keep them in (proposal: competitors trained on AFDB too). Length cap: the profile uses crops of 300, 450 and 600, so the monomer length range is to be set after profiling. | La-Proteina trained on AFDB subsets of 344,508 and 46,942,694 structures, [A§10a][A]. Complexa pretrained 540,000 steps on 32 A100-80GB, [A§10b][A]. Exposure guess: [N§2][N]. |
| 3. Generic complexes | PDB multimers, filtered. Under A: AFDB-NVIDIA dimers once licensed. Under B or C: Teddymer. PINDER only after its licence is confirmed or after a rebuild from PDB and AFDB | Complexa: 45,856 PDB multimers and 510,454 Teddymer representatives (7,112,609 data points) at a mix of 8:2, 290,000 steps on 96 A100-80GB. Omniverso PDB-multimer count: to be measured (M3). AFDB-NVIDIA after filters: to be measured (M4). | PDB: binder 50 to 250 residues, target chain at least 50, resolution better than 5 A, Boltz-2 refolding with ipAE at most 10, ipLDDT at least 0.8, ipTM at least 0.5. Teddymer: interface length above 10, interface pAE below 10, interface pLDDT above 70. Send Ig-containing entries to stage 4 so they are not counted twice. Drop test components and panel-antigen clusters at A1 and A2. | [A§9][A], [A§10b][A]. AFDB-NVIDIA raw counts: [A§8c][A] (1,754,242 homodimers; 56,956 to about 80,000 heterodimers). PINDER: 1,560,682 dimers in 42,220 clusters, [A§7][A]. The Teddymer training-id list of Complexa was unreadable ([A§10b][A]). |
| 4. Antibody specialisation | SAbDab2 and its ML set; PDB Ig entries found with the atlas classifier ([A§1a][A]); SAAINT-DB for affinity links; optional pseudo-complexes (3b). Unbound Fv and VHH structures for geometry. | Sol's guess: 2 to 5 k independent Fv-antigen clusters, 0.5 to 1.5 k VHH-antigen clusters, 10 to 50 k filtered pseudo-complexes. Entry pools before the test cut-off are in the table below. Independent cluster counts: to be measured (M5). | IMGT numbering by ANARCI, alignment bit score at least 100. Occupancy at least 0.50, highest-occupancy altloc, reject any missing CDR residue, reject missing interface density. Resolution cap: 3.5 A or 4.0 A, the author decides (7c). Contact set at 4.5 A. Exclude TCR chains, crystallisation helpers (for example the anti-Fab nanobody in 9NCD) and entries with many unknown residues (SNAC-DB flags 13 above 25%). Require antibody-antigen contact: the atlas classifier does not check it. Cap per antibody and per antigen cluster: SAbDab2 has 22,548 instances for 6,927 antibodies, and one VHH sequence sits in 30 entries. | Guess: [N§2][N]. Filters: [PC§2][PC], [R§1.1][R], [A§1][A], [A§3][A], [A§12][A], [P][P]. |
| 5. Six-input features | Computed from the stage 3 and 4 structures and from the reference rows | No new training set. Each feature needs a coverage count: to be measured (M6). | See Section 4. | Section 4 |

Entry pools for stage 4 before the test cut-off (deposited before 2024-08-22, calc. as all-time minus on-or-after, from [A§1a][A]). Entries are not clusters, and the paired and VHH-like counts overlap.

| Pool | Entries | Of which at most 3.5 A |
|---|---|---|
| Ig + protein antigen | 6,896 | 5,400 |
| Paired + protein antigen | 4,959 | 3,806 |
| VHH-like + protein antigen | 1,580 | 1,333 |

The SAbDab2 ML set adds a cross-check: 8,230 paired structures with antigen and 2,083 single-domain heavy structures with antigen, over all dates ([A§2c][A]). Test removal and the cluster cap lower all of these numbers.

### 3b. Sequence data without structures

| Option | What | Counts | Cost | Disclosure and ablation |
|---|---|---|---|---|
| Sequence priors only | OAS paired and unpaired; IgBert as a frozen encoder or likelihood score; small-weight product-of-experts term; germline, pairing and CDR-length prior | OAS paired 3,087,576 pairs; unpaired 2,428,152,691 sequences before donor capping and 95% clustering; subsample size: to be measured (M7) | No folding cost | No teacher. Hold out whole donors. CDR-H3 80% check against SAbDab and CoV-AbDab ([N§4.1][N]). |
| Folded OAS Fv sample | Fold about 100 k Fv: about 10 k cluster-weighted, 70 k balanced by the square root of study size with Jaffe capped at 10%, 20 k diversity tails | About half of the paired set already has ABodyBuilder2 models ([N§4.1][N]) | 250 to 1,600 GPU-hours (unmeasured; ceiling near 3,000); pilot 1,000 Fv first. The cost in [N§2][N] is 140 to 640 A100-hours for 100 k monomers, so the two ranges differ (7c). | Teacher-derived supervision. Disclose teacher, version and filters. No-teacher ablation below. |
| Pseudo-complexes | 10 to 50 k predicted Fv-antigen complexes, filtered | Target: Sol's guess, [N§2][N]. Definition: the files give none. I read it as a predicted complex of a known binder and its antigen when no experimental complex exists. The author should confirm. | 200 to 1,700 A100-hours per seed per 100 k poses (guess); about 20 to 170 for 10 k and 100 to 850 for 50 k if cost scales linearly (calc.). The $300 credit suits a 2 to 20 k calibration tranche only ([N§2][N]). | Teacher: Boltz-2 (MIT) or Chai-1 (Apache-2.0). Never AF3. The judge must be a different co-folder from the teacher, with a hidden scorer and leave-one-scorer-out ([N§4.3][N]). Antigens of the test and panel clusters never enter. |

The no-teacher ablation trains the same recipe with three things removed: pseudo-complexes, folded OAS Fv and ABodyBuilder2 models, and the Boltz-2 refolding filter of stage 3. The paper reports the difference. The notes list the cheap checks for the likely failures: timing at both crop limits, an overfit test on 1 k structures for the decoder, same-noise antigen swaps, a nearest-neighbour leakage audit, a second co-folder, and a fixed-GPU-hour 50, 100 and 160 M pilot ([N§2][N]).

### 3c. Counts to be measured at curation

| Id | Quantity | Measurement |
|---|---|---|
| M1 | AFDB v6 monomers after the pLDDT and length filter | Count rows of Foldseek cluster file 2 with repLen 32 to 256 and repPlddt at least 80 (meaning of the column not checked); join file 5 to dedupe |
| M2 | PDB chains for the autoencoder fine-tune | Apply length 50 to 256, at most 5.0 A, under 50% loops to the frozen mmCIF snapshot |
| M3 | PDB multimers at Omniverso's cut | Run the Complexa recipe on the snapshot, with a count after each filter; Boltz-2 refolding cost not measured |
| M4 | AFDB-NVIDIA dimers after filters | Read `homodimer_metadata.csv` and `heterodimer_metadata.csv`; the README lists score columns only, so first check which Teddymer-style filters the columns allow |
| M5 | Independent Fv-antigen and VHH-antigen clusters; distinct VHH sequences | MMseqs2 at 40% identity and 80% coverage on antigen chains of the pre-cutoff pool, then count clusters with a paired entry and with a VHH entry; dedupe VHH sequences |
| M6 | Coverage of each of the six features | Count records where the feature can be computed (Section 4) |
| M7 | OAS subsample | Donor cap, then 95% clustering of the capped set, then count |
| M8 | Entries lost per quality filter | One counter per filter, at both resolution caps |
| M9 | Protein-only antigen count in the SAbDab2 ML set | Read from the shipped files or the SAbDab2 summary CSV |
| M10 | Training throughput | 300 to 500 optimiser steps at crop lengths 300, 450 and 600, with and without triangle updates ([N§2][N]) |

## Section 4. Data needed per input

The six inputs are the antigen, topology, physicochemistry, surroundings, paratope shape and self-proteome ([H§2][H]). The novelty search read Proteina-Complexa's input list in full ([V§A][V]). It finds that Complexa partly has inputs 1 to 4 and lacks inputs 5 and 6 ([V§A.3][V]). No system found has a dedicated channel for three or more of the six ([V§D.1][V]). Closed systems (Chai-2, Latent-X2, JAM-2, Origin-1) could hold more than they state.

| # | Input | What must be computed or supplied at training time | Source rows from Section 1 | What is missing | Prior art, from the novelty search |
|---|---|---|---|---|---|
| 1 | Antigen | Whole-antigen sequence and structure, an embedding of the whole antigen next to the epitope tokens, chain ids, and a crop rule for long antigens. Complexa crops to residues within 15 A of the binder, at least 50 target residues and at most 500 residues in total ([V§A.1][V]). | PDB, SAbDab2 (antigen chains), AFDB v6 (full-length model when the PDB construct is a fragment), UniProt, MSA databases if the model reads MSAs | A rule that maps PDB antigen chains to UniProt: no file names a source. The choice of frozen encoder for the embedding. | Prior art exists for a whole-antigen embedding in antibody sequence generation (Jamialahmadi 2024) and for whole-antigen structure input (RAAD, IgGM, AgForce). No direct prior art found for the embedding next to epitope tokens in a structure-generating VHH and Fv model. AgForce reports that five earlier architectures change little when the antigen is removed, so antigen-swap, epitope-shuffle and removal tests are part of the claim ([V§C.1][V]). |
| 2 | Topology | Fold class (CATH C, A, T) of the antigen, its domain architecture, and an antigen contact map as a channel beside the epitope. | PDB and SAbDab2 antigen structures; AFDB Foldseek clusters; CATH labels in the Teddymer files | CATH or TED labels for PDB antigen chains: no atlas names a source. The TED licence at its original source (the Teddymer site puts its hosted copy under CC BY-NC). Coverage for non-human antigens: 15 of the 25 panel antigens are named non-human in [P][P] (calc. from the titles). | Partly covered. Complexa has a CAT label embedding in a separate model fine-tuned on Teddymer only, shown at C level only. Whether its checkpoint is public is unverified: the README lists three checkpoints and TRAINING.md names `complexa_cat.ckpt`. FoldCraft and ConTact cover binder fold and interface contacts. No direct prior art found for antigen fold or domain architecture as an input to an antibody generator ([V§C.2][V]). |
| 3 | Physicochemistry | Per-residue charge, hydrophobicity, polarity, electrostatic potential and solvent accessibility of the antigen surface and epitope; glycan sites and occupancy. | Computed from PDB and AFDB structures. GlyGen 2.11.1 and GlyConnect 2.6.0 for glycosites, filtered by source. The N-X-S/T sequon scan: 59,520 sequons in 15,384 of 20,427 human sequences (the notes' own count, [N§4.1][N]). | The tool for the surface features: no atlas names one, so to be chosen. Glycan occupancy for non-human antigens, because the GlyGen figures are human. A held-out ablation that fixes structure and removes the channels. | Partly covered. Complexa has search-time rewards only (interface hydrophobicity, shape complementarity, hydrogen bonds; electrostatics off by default) and heavy-atom charge for ligand targets. RFD2-MI, SurfDesign, MaSIF and AbFlow carry surface or per-residue features for other tasks. No direct prior art found for antigen charge, hydrophobicity, electrostatics or glycans as inputs to an antibody generator ([V§C.3][V]). |
| 4 | Surroundings | A descriptor of the residue types around the epitope (a neighbourhood composition within a set radius), plus hotspot and avoid-this-patch flags. The epitope is the 4.5 A contact set. | PDB and SAbDab2 structures. IEDB epitope annotation as a cross-check (5,888 BCR groups, 3,639 with PDB ids). AACDB interface labels as an eval-only check. | The radius and the definition of the descriptor, which are the author's call. The rule for avoid flags. | Partly covered. Residue identity, hotspot flags and negative-region flags exist (RFD2-MI, BoltzGen). No direct prior art found for an explicit surroundings descriptor as a separate input ([V§C.4][V]). |
| 5 | Paratope shape | For each training complex, the true paratope shape as a label: CDR loop lengths, a canonical class per CDR, and a pocket or surface descriptor of the binding site. The user draws or picks the shape at inference. | SAbDab2 IMGT-numbered structures (22,548 instances); unbound Fv and VHH structures; ABodyBuilder2 OAS models (teacher-derived) for sequence-level priors; IMGT/GENE-DB | The definition of "shape": loop class or surface descriptor. No file names a canonical-class tool. VHH CDR-H3 coverage: 1,580 pre-cutoff VHH-like entries, with heavy repetition. A test that the generated paratope follows the requested shape. | Partly covered. Length and framework choice exist in several systems. ConformAb guides canonical classes (sequence only, no antigen). MIMOSA sets a motif-level template. No direct prior art found for a user-set 3D shape of the whole binding site ([V§C.5][V]). |
| 6 | Self-proteome | A host panel per campaign: human proteome, surface subset, orthologs, paralog neighbours of the antigen. At training time, a pair oracle or label that teaches what an off-target pair looks like. | UniProt reference proteomes, HPA v25.1, AFDB human, mouse and rat, HGNC and Ensembl Compara, GlyGen. Signal sources: see the table below. | The off-target signal itself. See the next table and the paragraph after it. | Prior art exists for generation-time off-target steering in small panels and for non-antibody binders: Odin-Multi, specificity-aware diffusion steering (arXiv 2610.00395), SOAPIA, RAAD. No direct prior art found for a proteome-scale panel as a generation-time input to an antibody generator ([V§C.6][V]). |

### 4a. Self-proteome input

The panel in the notes ([N§4.1][N]).

| Part | Size | Source row |
|---|---|---|
| Human genes | 20,652 (about 11.4 M residues) | Reference proteomes |
| Surface priority subset | About 5.9 k genes (GO plasma membrane 5,869; transmembrane 5,241) | Reference proteomes, HPA |
| Orthologs | Cyno 23,292, mouse 21,860, rat 21,471 genes (66,623 together, calc.; the notes say about 66.6 k) | Reference proteomes |
| Paralog neighbours | Ensembl Compara and HGNC groups, then MMseqs2 (E at most 1e-5, at least 30% identity over at least 70% of the domain; high risk 50% and 80%), same Pfam family, Foldseek TM at least 0.5 (high risk 0.65 plus an exposed patch). Record N_paralog with a digest-bound query. | HGNC and Ensembl, AFDB |
| Storage | FASTA under 100 MB; AFDB tars 5.18, 3.78 and 3.78 GB | AFDB archives |

Which dataset could teach an off-target signal.

| Candidate | What it gives | Status |
|---|---|---|
| mBER all-against-all phage screen | Over 10^8 interactions over 145 targets (1,153,241 designs); 145 screened of 436 targets, list unpublished | Access unconfirmed ([N§3][N], [V§C.6][V]). Licence and format unknown. |
| SEPIA | 26 M on-target and off-target measurements paired with designed VHH-epitope pairs | Access unconfirmed. Licence and format unknown. |
| Proteina-Complexa wet-lab panel | Cross-reactivity of designs across 127 targets by phage display | An assay readout. Data release not checked ([V§A.2][V]). |
| Smorodina cognate and decoy panel | 106 cognate VHH-antigen complexes, shuffled decoys | Registry row. Smorodina et al. report weak ipTM discrimination between cognate and shuffled pairs ([Benchmarking/05][B5]). |
| Harvey PSR and Boughter 2020 | General polyreactivity labels for VHH (134,302 first-round) and Fv (1,053) | Open and licensed class A. They label the general polyreactivity of each sequence. A named off-target protein carries no label. |
| Co-folding oracle (Boltz-2, Chai-1) | A computed pair score; needs no new data | Boltz-2 costs about 0.02 to 0.06 L4-hours per complex warm (low confidence, [N§2][N]). Over the 5.9 k surface subset that is 118 to 354 L4-hours for one design (calc.). A full-panel co-fold per design is out of reach, so a cheap retrieval step must come first. |

Not accessible yet: mBER and SEPIA, which are the only candidates found that carry experimental all-against-all data at the scale the claim needs. Until access is confirmed, a pair oracle can only be calibrated on Smorodina and on native complexes with mismatched decoys, where the co-folding signal is weak. Sol's caution applies: the output should be called a predicted off-target risk screen until it is shown to hold on held-out antigen families ([N§3][N]). No result here supports a claim of binding, specificity or safety.

## Section 5. Split design

The split combines a time rule with antigen clusters. The registry's four-axis rule becomes a sensitivity check. Each choice below names what it protects against. Every change to the specification is a proposal that waits for the author's approval, component by component (S1 to S4 below).

### 5a. The layers

| Layer | Rule | Protects against |
|---|---|---|
| 1. Test pool by time | PDB entries with an antibody chain and a protein antigen, deposited on or after 2024-08-22 | Training data of the competitors. Proteina-Complexa's list ends at deposit 2024-08-02 and release 2024-08-21. The other cut-offs are earlier: RFantibody 2023-01-13, Boltz-2 and BoltzGen 2023-06-01, Chai-1 2021-01-12, AlphaFold 3 2021-09-30 ([A§10a][A], [A§12][A]). The registry's T* of 2024-06-01 does not clear Complexa ([N§4.5][N]). |
| 2. Partition unit | Whole antigen clusters: MMseqs2 at 40% identity and 80% coverage on antigen chains (axis A1). A cluster sits in one partition only. | The same antigen, or a close homolog, reaching train and test through different antibodies |
| 3. Panel of 25 antigens | Drawn from the test pool. Their A1 and A2 components, and A3 components for antibody complexes, are removed from training, validation and calibration. | Headline comparison with competitors on antigens the model never saw |
| 4. Final test | PDB entries deposited after the model freeze date. Scored once. | Tuning to the test set, and any time overlap left in layers 1 to 3 ([R§5.4][R] asks for a prospective cohort) |
| 5. Validation | An antigen-cluster-disjoint slice of the pre-cutoff pool. The fraction is not in any file: to be set. | Model selection on the test set. The scaling study uses antigen-family-disjoint validation ([N§2][N]). |
| 6. Calibration | Native complexes and mismatched decoys, under the registry's partition rule: benchmark and temporal holdout first, then calibration, then training ([R§4][R]) | Calibration data reaching training |
| Buffer | Entries deposited before 2024-08-22 and released on or after it: out of training, out of test | A reader who applies either date field. See 5b. |

### 5b. Deposit date or release date

The atlas counts entries with an antibody chain and a protein antigen, released only ([A§12][A]). The counts differ by 1.5 times between the two rules.

| Rule | Ig + protein antigen | At most 3.5 A | VHH-like + protein antigen | At most 3.5 A | Distinct VHH sequences |
|---|---|---|---|---|---|
| Deposited on or after 2024-08-22 | 1,680 | 1,400 | 372 | 334 | 260 |
| Released on or after 2024-08-22 | 2,594 | 2,143 | 592 | 527 | 385 |
| Deposited on or after 2025-01-07 | 1,213 | 999 | 268 | 243 | 193 |
| Released on or after 2025-01-07 | 2,214 | 1,831 | 481 | 429 | not computed |
| Deposited 2025-01-07 to 2026-07-17 (panel window) | 1,205 | 993 | 268 | 243 | n/a |

The effect on the VHH pool.

- The deposit rule gives 372 VHH-like entries, but they hold only 260 distinct VHH sequences (70%, calc.). One sequence appears in 30 entries; the atlas thinks it is a GPCR chaperone nanobody. The number of independent antigen clusters is lower again and is to be measured (M5).
- The release rule gives 592 entries and 385 distinct sequences (65%, calc.). It adds 220 entries and 125 distinct sequences (calc.).
- The 914 extra Ig + protein antigen entries under the release rule were deposited before 2024-08-22 and released after it ([A§12][A]).

Proposal. Use the deposit date for the primary test. It is the stricter rule, it matches the field the registry already names, and the panel window uses it. Report the release-date pool as a secondary analysis when a VHH result needs more entries. Keep the 914 buffer entries out of training, so that training holds only entries released before the cut. The buffer costs 10.7% of the all-time Ig + protein antigen entries (914 of 8,576, calc.) and 220 VHH-like entries (calc.). The author may keep them in training instead; they are not a leak, but competitors could not see them, and the paper would have to say so. Independent clusters lost: to be measured.

Both rules clear Proteina-Complexa, because its last release is 2024-08-21 and any entry deposited on or after 2024-08-22 is released later still.

### 5c. Final test and panel

**New-PDB final test.** Entries deposited after the freeze date, with the freeze date set by the author, and released before the report date. The atlas read releases up to 2026-09-30 and deposits up to 2026-09-11 ([A§12][A]). Over 2024-08-22 to 2026-09-11 (about 24.7 months), 1,680 Ig + protein antigen entries and 372 VHH-like entries were deposited, which is at least 68 and 15 a month (calc.; a lower bound, because held entries are invisible). Six months of waiting would give about 400 and 90 entries before clustering (calc.).

**Panel of 25 antigens** ([N§4.3][N], [P][P]). The dates and resolutions were verified against RCSB on 2026-10-06. The cx40, cx70 and grade columns were not.

| Property | Value |
|---|---|
| Selection | Antibody or nanobody with a soluble protein antigen; at most 3.5 A; deposited 2025-01-07 to 2026-07-17; no earlier antibody complex on the same UniProt entry; no 40%-identical chain in a pre-cutoff Ig entry |
| Grades | A: 10 antigens, none at 40% in the Complexa list. B: 9. B-high: 6 (cx70 of 2 or more; the rule is not stated in the files, I infer it from the table) |
| Reference formats | 19 Fab entries (three with two Fabs: 9LEO, 9X0J, 21RN), 5 VHH, 1 scFv (calc. from [P][P]) |
| Report | All 25, and a run without B-high (19 antigens, calc.). Design both VHH and Fv arms on every epitope. |
| Comparison | IL-33, AZGP1, Leptin and Oncostatin M appear in Latent-Y, Origin-1 and Chai-2, so published hit rates can be compared |
| Scoring | A hidden scorer plus leave-one-scorer-out; bootstrap over antigens (about +/-18 points at n = 30; wider at n = 25, no figure in the files) |

Limits. B-grade antigens have homologs at 40 to 70% identity, so "held out" means an unseen antibody interface, not an unseen antigen. AFDB and Teddymer exposure is unchecked. Epitope-level checks are not run. The files do not say which cut-off "pre-cutoff" means in the selection rule, so the rule is rerun at the final split date (check 6 below). The 9NCD entry carries an anti-Fab nanobody (a crystallisation helper), which must not count as a VHH arm.

### 5d. The four-axis rule as a sensitivity check

The rule, as registered ([R§5.1][R], [PC§4][PC]).

| Axis | Object | Rule |
|---|---|---|
| A1 | Antigen sequence | MMseqs2, single-linkage, at least 40% identity at least 80% coverage |
| A2 | Antigen structure | Foldseek, TM-score at least 0.50 at least 80% coverage |
| A3 | Epitope | Jaccard of the 4.5 A contact set at least 0.30, single-linkage |
| A4 | CDR-H3 | MMseqs2 over IMGT 105 to 117, at least 80% identity at least 80% coverage, single-linkage |

The split runs over connected components of the union of the four graphs. The registry says a test component shares no group with training or calibration on any axis. The notes record the risk that this union collapses into one component. It was never tested ([N§1][N]). A4 at 80% CDR-H3 identity can chain antibodies across antigens, and A2 at TM 0.5 can chain folds.

Test it first on SAbDab2. It is CC BY 4.0, it has 6,927 antibodies and 16,800 protein-antigen instances (12,892 at most 3.5 A) ([A§2a][A]), and the ML set offers published cluster splits to compare with. Build the graphs in steps: A1 alone, A1 plus A2, plus A3, plus A4. For each step report the number of components, the share of records in the largest component, whether an 8:2 allocation by component is possible, and the sizes of VHH-only components.

- If the largest component holds more than the intended test share (about 20% under 8:2), no clean partition exists. The four-axis rule then acts as a filter only.
- Use A1 as the partition unit and A2 as an option. Apply A3 and A4 afterwards: drop every test record that has an A3 or A4 neighbour in training, and report the headline metrics on the full test set and on the survivors. The gap is the sensitivity.

### 5e. SAbDab2 ML split and how the two relate

| Property | SAbDab2 ML splits (v0.2.0) | Omniverso proposal |
|---|---|---|
| Unit | ab-split: antibody clusters on CDR-H3, CDR-H1/2/3 and CDR-L1/2/3 at 85%. ab-ag-split: antibody clusters at 95%, 100%, 100%, plus antigen clusters at 40% (proteins) or 80% (other polymers) | Antigen clusters at 40% and 80% coverage; four-axis union as the sensitivity check |
| Date control | None. The authors aim to avoid date-based splits. | Deposit date, with a buffer |
| Structure and epitope axes | None | A2 and A3 in the check |
| Allocation | About 8:2 of antibody instances | Test by date; validation by cluster slice |
| Identity definition | Identical residues in the covered span of the longer sequence | MMseqs2 identity with a coverage rule |
| Train and test sizes per split | In the shipped README, not read | To be measured |

The atlas notes that the 40% antigen clustering is looser than a 25 to 30% fold-level split, and that the ML split does not control time or sequence leakage against the PDB-wide date cut-off planned here ([A§2c][A]). The two designs are separate checks ([A§12][A]). Omniverso's split rules the paper's test. The ML split serves three jobs. It is the comparison case in the SAbDab2 test of 5d. Its test partition is checked for overlap with Omniverso's test and training sets. Metrics are reported on the intersection of the two test sets, because training on Omniverso's training set puts some ML test entries in training. Splits are backward compatible across versions and updated about every six months ([A§2c][A]).

CHIMERA-Bench offers epitope-group, antigen-fold and temporal splits (2,338/292/292; 2,338/292/292; 2,337/292/293) at 4.0 A. The file-system specification names it the evaluation standard ([FS§4][FS]). Its temporal cut date is not read. The registry's partition rule removes its test members from training, 292 per split.

### 5f. Checks the leakage audit must run

Run each check for every test record, for the panel and for the validation slice. Attach the output to the split manifest ([R§5.4][R]).

| # | Check | Detail |
|---|---|---|
| 1 | Nearest neighbour by sequence | MMseqs2 on antigen chains (40% with 80% coverage, and a looser run to see the tail), on CDR-H3 (80%), and on whole Fv, which the registry leaves out because frameworks dominate. Report the highest identity per test record. |
| 2 | Nearest neighbour by structure | Foldseek TM on antigen structures (0.50 with 80% coverage), and Foldseek-multimer on complexes |
| 3 | AFDB and Teddymer exposure of the 25 panel antigens | Foldseek against the AFDB v6 cluster set and the Teddymer representative database (`teddymer.tar.gz`). Teddymer is built on AFDB v4. The Complexa Teddymer id list is unreadable (a 133-byte placeholder), so exposure is measured against all of Teddymer, an upper bound for Complexa's actual set. Also check the AFDB-NVIDIA dimers. |
| 4 | Epitope-level overlap | iAlign interface similarity between each panel or test complex and each training complex, plus the A3 Jaccard check. PINDER used an iAlign log P-value of -9.0 for its time split ([A§7][A]); take that as a starting value and mark it as borrowed. |
| 5 | Identity counts to the Complexa list | Recount cx40 and cx70 for all 25 antigens against the 45,856 ids at 40% and 70%. The earlier worker's columns are not rechecked. Extend the count to the whole test pool. |
| 6 | Panel rule rerun | Rerun "no earlier antibody complex on the same UniProt entry" and "no 40%-identical chain in a pre-cutoff Ig entry" with the final split date |
| 7 | Competitor cut-offs | Check each test entry's deposit and release dates against the five cut-offs in 5a. Record both date fields for every entry. |
| 8 | Contamination lists | Compare test antibody sequences with Thera-SAbDab (1,133), CoV-AbDab (12,916), PLAbDab and PLAbDab-nano. |
| 9 | OAS donors and clones | Whole-donor holdout, and the CDR-H3 80% check against SAbDab and CoV-AbDab ([N§4.1][N]) |
| 10 | Teacher exposure | Antigens of pseudo-complexes and ABodyBuilder2 models against test clusters. Boltz-2 trained on PDB entries before 2023-06-01. |
| 11 | Channels the four axes miss | Interface-geometry clustering, encoder-pretraining overlap recorded per checkpoint, and group channels such as lineages, epitope families, mutational series, assay plates, MSA sources and retrieval databases ([R§5.4][R]) |
| 12 | Helpers and chaperones | Drop anti-Fab and anti-Fc helper chains and TCR chains from the VHH and Fv counts |
| 13 | Benchmark keys | Remove Chimera-Bench, FoldBench, Hitawala-Gray and Smorodina test keys from training, as the partition rule says |

### 5g. Specification changes proposed (each waits for approval)

| # | Component | Change |
|---|---|---|
| S1 | Registry §5.2, §5.4 (C1) and Preprocessing contract §5 | Replace T* = 2024-06-01 by 2024-08-22 on the deposit date. Say "on or after" in all three places; C1 now says "strictly after". |
| S2 | Registry §5.1 and Preprocessing contract §4 | Use A1 as the partition unit. Keep A2 to A4 as the sensitivity check. Make the final form depend on the SAbDab2 test. |
| S3 | Registry §5.3 | Add a validation slice and the buffer rule. No file gives a validation fraction. |
| S4 | Registry QC contract | Resolution cap: 4.0 A in the registry, 3.5 A in the atlas counts, the SAbDab2 ML set and the panel. The author picks one. |

## Section 6. Download list for the author's approval

Nothing was downloaded. The rows are in the order to approve. Destinations are folders on the CPU node, named after the registry's `data/<object>/<snapshot>/` layout ([R§9][R]); the node's own mount path is not in any file. Sizes are decimal (1 GB = 10^9 bytes) and are the figures the atlases give. A size marked "about" or given in GB is rounded by the source. **n/o** means the size was not obtained.

"Needed first" means the item blocks Phase 1 step 5 (curate, cluster, split, leakage audit) or step 6 (throughput profile) ([H§6][H]). "Later" means it is needed before training or in Phase 2.

### 6a. Needed first

| # | Name | Source URL | Size | Licence | Destination | Why it is needed in Phase 1 | Decision needed |
|---|---|---|---|---|---|---|---|
| 1 | RCSB metadata run: the read-only script in the atlas appendix, which calls the RCSB search and data APIs (about 4 minutes) and writes `ab_entries.json` | https://search.rcsb.org/rcsbsearch/v2/query ; https://data.rcsb.org/graphql | About 22 MB of output | CC0 1.0 (PDB data) | `data/pdb_meta/<run date>/` | Reproduces the antibody and nanobody counts at the freeze date and records both date fields of each entry | Run it on the CPU node? Needs outbound internet there, which the files do not state. |
| 2 | Tools for clustering and audit: MMseqs2 (planning pin 18-8cc5c), Foldseek (10-941cd33), iAlign | https://github.com/soedinglab/MMseqs2 ; https://github.com/steineggerlab/foldseek ; iAlign: n/g | n/o | MIT and GPL-3.0 (registry labels, not approved); iAlign: n/g | `tools/` | Axes A1 to A4 and checks 1 to 4 | Approve all three. iAlign's source must still be located. |
| 3 | PDB mmCIF size probe: `rsync` dry run with `-n --stats` against the RCSB module (no files written) | https://www.wwpdb.org/ftp/pdb-ftp-sites | A listing only | CC0 1.0 | none | The atlas could not size the mmCIF tree. This would settle the single largest unknown before item 4. The dry run is my proposal; the atlas gives only the full command. | Approve the dry run? |
| 4 | PDB mmCIF: `rsync.rcsb.org::ftp_data/structures/divided/mmCIF/` on port 33444, full tree or only the antibody entries and multimer assemblies | https://www.wwpdb.org/ftp/pdb-ftp-sites | n/o. The whole archive is "over 1TB"; registry reserves 120 GB (planning) | CC0 1.0 | `data/pdb/<snapshot>/` | Base for classification, contact sets, clustering and every structure stage | Approve after item 3. Full tree or subset? |
| 5 | Proteina-Complexa PDB multimer id list `pdb_multimer_ids.txt` | https://raw.githubusercontent.com/NVIDIA-BioNeMo/Proteina-Complexa/dev/assets/data/pdb_multimer_ids.txt | 229 KB | Apache-2.0 (repository) | `data/refs/complexa/` | Identity counts of check 5 | Approve. |
| 6 | SAbDab2 ML set v0.2.0 (`splits.tar.gz`, md5 `ada2fdd573418877d7eaa87afe92044e`) | https://zenodo.org/records/22019991 | 889,347,536 bytes | CC BY 4.0 | `data/sabdab2_ml/v0.2.0/` | Four-axis test and split comparison (5d, 5e); cropped Fv-antigen structures for profiling | Approve. |
| 7 | SAbDab2 summary CSV and IMGT-numbered structures | https://sabdab.opig.stats.ox.ac.uk/ | n/o (no size on the page; no download was triggered) | CC BY 4.0 | `data/sabdab2/<date>/` | Antibody and antigen annotation for all 22,548 instances; record the CSV hash | Approve. |
| 8 | AFDB Foldseek cluster files, v6: file 5 (`5-allmembers-repId-entryId-cluFlag-taxId.tsv.gz`) and file 2 (`2-repId_isDark_nMem_repLen_avgLen_repPlddt_avgPlddt_LCAtaxId.tsv.gz`) | https://afdb-cluster.steineggerlab.workers.dev/ | 1.9 GB and 47.6 MB | CC BY 4.0 | `data/afdb_clusters/v6/` | AFDB exposure of the 25 panel antigens (check 3) and the AFDB monomer counts (M1) | Approve. |
| 9 | AFDB human proteome v6 (`UP000005640_9606_HUMAN_v6.tar`) | https://ftp.ebi.ac.uk/pub/databases/alphafold/ | 5,177,506,304 bytes | CC BY 4.0 | `data/afdb/human_v6/` | Monomers of mixed length for the throughput profile (M10); human paralog neighbours of the panel antigens | Approve. |
| 10 | Teddymer `teddymer.tar.gz` (clusters, metadata, representative database) | https://teddymer.steineggerlab.workers.dev/foldseek/ | 20.5 GB | CC BY-NC 4.0 (site) | `data/teddymer/` | Teddymer exposure of the panel antigens (check 3); the stage 3 list under Policy B or C | Approve for audit use only. Training use waits for the policy answer. |

### 6b. Later, proposed

| # | Name | Source URL | Size | Licence | Destination | Why it is needed in Phase 1 | Decision needed |
|---|---|---|---|---|---|---|---|
| 11 | AFDB mouse and rat proteomes v6 | https://ftp.ebi.ac.uk/pub/databases/alphafold/ | 3,782,078,976 and 3,776,509,440 bytes | CC BY 4.0 | `data/afdb/` | Ortholog surfaces for the self-proteome panel | Approve later. No macaque, rabbit, pig or dog archive exists. |
| 12 | Reference proteomes (human, cyno, mouse, rat and others), HPA v25.1, HGNC, Ensembl Compara | https://www.uniprot.org/help/license (licence page only); other URLs n/g | Panel FASTA under 100 MB (notes, not measured); rest n/o | CC BY 4.0 (HPA: registry says CC BY-SA 3.0, notes say CC BY 4.0); CC0 and unrestricted for HGNC and Ensembl | `data/proteomes/` | Panel build and N_paralog | Approve later. Settle the HPA licence first. |
| 13 | AFDB-NVIDIA dimer metadata: `homodimer_metadata.csv`, `heterodimer_metadata.csv` | https://ftp.ebi.ac.uk/pub/databases/alphafold/collaborations/nvda/README.txt | 5.6 GB and 2.3 GB (chunks and MSAs not sized) | Not stated for this subset | `data/afdb_nvda/` | Count the dimers after filters (M4); Policy A substitute for Teddymer | Approve the metadata. Training use waits for EMBL-EBI's answer. |
| 14 | SAAINT-DB processed models, v20260827 | https://zenodo.org/records/22134324 | 1,783,577,188 bytes | CC BY 4.0 (MIT repository) | `data/saaint/20260827/` | Affinity links; recheck the notes' counts | Approve later. |
| 15 | OAS paired | https://opig.stats.ox.ac.uk/webapps/oas/ | 3.54 GB | CC BY 4.0 | `data/oas_paired/` | Sequence prior; donor holdout | Approve later. |
| 16 | Label and property sets: SKEMPI 2.0, PPB-Affinity, Phillips 2021, Engelhart 2022, Makowski 2022, Shanehsazzadeh 2023, Harvey 2022, Boughter 2020, IEDB, HLA Ligand Atlas, OASis DB, CoV-AbDab, ANDD, Graphinity, Tsuboyama 2023, NbThermo | Only two locators in the files: https://life.bsc.es/pid/skempi2 and https://doi.org/10.1038/s41467-022-35276-4; the rest n/g | n/o for each (registry reserves 6 GB for its whole affinity and assay group, planning) | CC BY 4.0 or similar; see Section 1 | `data/labels/` | Heads and calibration. Every one is a notes-only row, so each count needs a recheck. | Approve one at a time as each head is specified. |
| 17 | OAS unpaired, fetched by shard and subsampled (donor cap, 95% clustering) | https://opig.stats.ox.ac.uk/webapps/oas/ | 1.115 TB in full (registry reserved 350 GB) | CC BY 4.0; per-study terms unverified | `data/oas_unpaired/` | Sequence prior | Approve the shard plan. Raw shards need an author-run delete script after subsampling. |
| 18 | ABodyBuilder2 OAS models | Zenodo record 10280181 (id only in the notes) | 91.8 GB | CC BY 4.0 (code BSD-3) | `data/abb2_oas/` | Teacher-derived Fv models for stage 4 and the ablation | Optional. Approve later. |
| 19 | IgBert and p-IgGen corpora and weights | Zenodo records 10876909 and 13880874 (ids only in the notes) | n/o | CC BY 4.0 for IgBert data; weights and p-IgGen terms n/g | `data/lm/` | Frozen paired-Fv prior | Read the weights licences first. |
| 20 | ColabFold uniref30_2302 and envdb_202108 | https://github.com/sokrypton/ColabFold | About 103 GB and about 118 GB | CC BY 4.0 (pin archive hashes) | `data/msa_db/` | Per-antigen MSAs for co-folding judges and teachers | Approve before the judge pilot. |
| 21 | GlyGen 2.11.1 and GlyConnect 2.6.0 | n/g | n/o | CC BY 4.0, except UniCarbKB (CC BY-NC-ND 3.0) and OMA (CC BY-SA 2.5) | `data/glyco/` | Glycan channel of input 3 | Approve later; filter by source. |
| 22 | Judge and competitor weights: Boltz-2, Chai-1, BoltzGen, RFantibody, Proteina-Complexa, La-Proteina | https://github.com/chaidiscovery/chai-lab ; https://huggingface.co/boltzgen/boltzgen-1 ; https://github.com/RosettaCommons/RFantibody ; https://github.com/NVIDIA-BioNeMo/Proteina-Complexa ; https://github.com/NVIDIA-BioNeMo/la-proteina ; Boltz-2: Hugging Face `boltz-community/boltz-2` | n/o. BoltzGen also pulls ESMFold2 (33 GB; licence not checked). | MIT; Apache-2.0; MIT; MIT by README; NVIDIA Open Model License | GPU node, not the CPU node | Pseudo-complex pilot and Phase 2 runs | Approve in Phase 2. Needs the GPU node's network. |

### 6c. Later, conditional on the policy or a licence answer

| # | Name | Source URL | Size | Licence | Destination | Why | Decision needed |
|---|---|---|---|---|---|---|---|
| 23 | Teddymer coordinates `teddymer_dimerpdbs.tar` | https://teddymer.steineggerlab.workers.dev/foldseek/ | 351.6 GB | CC BY-NC 4.0 | `data/teddymer/` | Stage 3 under Policy B, and the Teddymer arm of Policy C | Only after the policy answer. |
| 24 | SAAINT-DB unprocessed mmCIFs | https://zenodo.org/records/22134324 | 4,101,681,583 bytes | CC BY 4.0 | `data/saaint/20260827/` | Only if the processed set lacks a field | Skip unless needed. |
| 25 | CHIMERA-Bench, residue graphs | https://github.com/mansoor181/chimera-bench | 5.8 GB extra; base n/o | CC BY 4.0 by README badge; code MIT | `data/chimera/` | Secondary evaluation split (5e) | Phase 2. |
| 26 | PINDER `index.parquet` and selected dimers | https://github.com/pinder-org/pinder | n/o (full tree about 1.04 TB; not proposed) | Dataset licence not found | `data/pinder/` | Optional stage 3 source and PINDER-AF2 check | Ask the maintainers first (Section 7). |
| 27 | PLAbDab and PLAbDab-nano CSV tables | https://opig.stats.ox.ac.uk/webapps/plabdab/ ; https://opig.stats.ox.ac.uk/webapps/plabdab-nano/ | 11,392,439 + 43,960,421 + 351,559 = 55,704,419 bytes | No data licence found | `data/plabdab/` | Contamination checks only (check 8) | Wait for OPIG's terms. |

### 6d. Totals of the known sizes

| Group | Known sum (decimal GB) | Rows with a size | Rows without a size |
|---|---|---|---|
| Needed first (6a) | 28.54 | 1, 5, 6, 8, 9, 10 | 2, 3, 4, 7 |
| Later, proposed (6b) | 1,448.58 (of which OAS unpaired 1,115) | 11, 13, 14, 15, 17, 18, 20 | 12, 16, 19, 21, 22 |
| Later, conditional (6c) | 361.56 | 23, 24, 25 (extra only), 27 | 26 |
| Later, all | 1,810.14 | | |
| All known sizes | 1,838.68 | | |
| All known sizes without OAS unpaired | 723.68 | | |

All sums are calc. from the atlas figures. "About" figures count at face value.

Against the CPU node (about 2.5 TB, unverified). The known sizes plus the PDB mmCIF tree reach 1,958.68 GB if the tree takes the registry's 120 GB reservation. If the tree were as large as the whole archive ("over 1TB"), the total would pass 2,838.68 GB (calc.). The mmCIF tree alone is smaller than the whole archive, so that figure is a ceiling and not an estimate. Scratch space for clustering is not counted, and the registry's own scratch plan assumed a 350 GB OAS archive. OAS unpaired is the lever: fetch it by shard, subsample, and keep only the subsample. Item 3 should be settled first, because it moves the total by about 1 TB.

### 6e. Not proposed (not counted above)

| Item | Size | Reason |
|---|---|---|
| SNAC-DB `SNAC-DataBase.zip` | 11,546,567,054 bytes | AI training reserved; barred |
| AbDb `abdb_20260930.zip` | 4.2 GB | No licence; adds nothing beyond SAbDab2. Optional redundancy list only. |
| AACDB six zip files | 1,693,758,675 bytes in total (calc.) | No licence; stops at November 2023 |
| PINDER complete tree | About 1.04 TB | Too large; use the index |
| Teddymer `teddb.tar.gz` and `teddb_afdb50.tar.gz` | 320.4 GB and 59.5 GB | Not needed to pick training dimers |
| PLAbDab model and data tars | 4,833,496,670 and 5,045,787,915 bytes | Predicted structures of unknown terms |
| BFD, Absolut!, AFDB Swiss-Prot archives | About 292 GB; 72.3 GB; 40.1 GB (CIF) | Not needed in Phase 1 |

## Section 7. Open items and owner questions

### 7a. Questions for dataset owners

Merged from the atlas list [A§14b][A] and the unverified items in the notes [N§4.5][N]. Items added by this synthesis are marked "added".

| # | Owner | Question |
|---|---|---|
| 1 | OPIG | Which licence applies to PLAbDab, PLAbDab-nano and Thera-SAbDab? |
| 2 | OPIG | Which per-study licences apply to the OAS studies? |
| 3 | OPIG | Why does the SAbDab2 ML preprint give 13,902 holo and 1,739 apo structures when Zenodo gives 10,280 with antigen and 5,361 without? |
| 4 | OPIG | How many ML structures carry a protein-only antigen, and what are the train and test sizes per split? |
| 5 | OPIG | What is the size of the full SAbDab2 download, and is the weekly state versioned so a paper can cite a frozen copy? |
| 6 | Sanofi | May SNAC-DB be used to evaluate a non-commercial academic model, and to train one? What are the terms for open weights? |
| 7 | Steinegger lab and NVIDIA | Which Teddymer licence applies to a third party that trains on its clusters and releases weights: CC BY-NC 4.0 on the site, or the CC BY 4.0 text in the Complexa repository? |
| 8 | Steinegger lab or EMBL-EBI (added) | Under which licence are the TED domain assignments available at their original source, for a Teddymer-style rebuild? |
| 9 | EMBL-EBI (AFDB) | Which licence covers the NVIDIA dimer sets? Is there a bulk route with checksums for all of v6? Is a v7 planned? |
| 10 | NVIDIA | Is the CAT-conditioned Proteina-Complexa checkpoint public, and can the Teddymer training-id list be shared? |
| 11 | PINDER maintainers | Which licence covers the dataset files (index, metadata, structures)? |
| 12 | Martin group (AbDb) | Which licence covers the snapshots, and what are the counts in `abdb_20260930.zip`? |
| 13 | UESTC (AACDB) | Which licence covers the data, and will it extend past November 2023? |
| 14 | Google DeepMind | Does the AF3 clause on training "biomolecular structure prediction" models cover a generative antibody design model? |
| 15 | IPD (RFantibody) | Does the MIT licence cover the weights on `files.ipd.uw.edu`, and what PDB cut-off applies to the RFdiffusion fine-tune? |
| 16 | Boltz team (BoltzGen) | What is the exact PDB cut-off and the antibody share of the training mix? |
| 17 | Germinal authors | Which training data and weights licences apply to AbMPNN and IgLM? |
| 18 | wwPDB | What is the current size of the mmCIF-only archive? (The rsync dry run in Section 6, item 3, would also answer it.) |
| 19 | mBER and SEPIA authors | Is the all-against-all data available, in what format, and under which licence? |
| 20 | DTU | May NetMHCIIpan 4.3k serve as an eval-only comparison, and under which terms? |
| 21 | Ginkgo | What does GDPa1 `LICENSE.md` say, and what are the GDPa2.1 to 2.5 terms? |
| 22 | INDI authors | What is the INDI1 licence? Does the author's institute count as a "non-commercial organisation" for INDI2? |
| 23 | Owners of Jain 2017 SI and Koenig 2017 | Which licence covers the supplementary data? |
| 24 | AbNatiV authors | Which licence record belongs to the AbNatiV2 Zenodo deposit? |
| 25 | Chimera-Bench authors | What is the temporal cut date, and where is the dataset licence blob? |
| 26 | Chai Discovery | Which PDB ids are the 52 Chai-2 benchmark targets? Only short names are public. |
| 27 | IEDB | Does IEDB state terms on machine-learning use? |
| 28 | Adaptyv | Does the ODbL share-alike clause reach trained weights? What do the design-competition rules say about entry caps? |

### 7b. The author's open questions

| # | Question |
|---|---|
| A1 | Which weights-licence policy: A, B or C? (Section 2) |
| A2 | Google Cloud: billing account type, sign-up date, GPU quota (type and region)? |
| A3 | GPU node: disk, network to the CPU node, scheduler, walltime, container support, outbound internet? |
| A4 | CPU node: free space (about 2.5 TB, unverified) and outbound internet? |
| A5 | Test rule: deposit date with a buffer (proposed), deposit date alone, or release date? (5b) |
| A6 | Resolution cap for training: 3.5 A or 4.0 A? (S4) |
| A7 | Approve, change or reject the specification changes S1 to S3? (5g) |
| A8 | Date of the model freeze for the final test, and whether the release model is retrained on all data after the paper's test? |
| A9 | Pseudo-complexes: is my reading of the definition right, which teacher, and is a 2 to 20 k tranche on the $300 credit wanted? (3b) |
| A10 | Policy C: is Teddymer the first ablation arm, what is the second (INDI2 or another), and are the NC arm's weights released? |
| A11 | Does the hosted SaaS count as commercial use of non-commercial weights? This needs counsel. |
| A12 | Does the author's institute count as a non-commercial organisation under the INDI2, PairedAbNGS and AF3 terms? |
| A13 | Enter the Anthropic x Adaptyv design competition (28 September to 31 October 2026)? Targets are set by the organisers and entries are capped ([N§4.2][N]). The project plan has no wet lab. |
| A14 | Ask Sanofi for the SNAC-DB benchmark folder as an academic test reference? |
| A15 | Approve author-run delete scripts for raw OAS shards after subsampling? Delete commands are blocked in the desktop session ([H§1][H]). |

### 7c. Where the files disagree

No file was picked silently. Each row says what to do next.

| # | Item | One file says | Another says | Next step |
|---|---|---|---|---|
| 1 | Test cut-off | Registry §5.2: T* = 2024-06-01 on the deposit date, "on or after". §5.4 C1: "strictly after" ([R§5.2][R], [R§5.4][R]) | Atlas and notes: Complexa needs 2024-08-22 or later ([A§12][A], [N§4.5][N]) | S1 |
| 2 | Resolution cap | Registry and preprocessing contract: at most 4.0 A ([PC§2][PC]) | Atlas counts, the SAbDab2 ML set and the panel: at most 3.5 A. Chimera-Bench: 4.0 A. | S4, A6 |
| 3 | SNAC-DB | Registry: finetune corpus, first in annotation precedence, 15,523 curated complexes ([R§1.1][R], [R§4][R]) | Atlas: AI training reserved; v2.1 holds 20,445 structures ([A§3][A]) | Drop it from the registry; change the precedence order |
| 4 | Absolut! | Registry: pretrain, 80 GB slice, article label CC BY 4.0, about 1 B binding pairs ([R§1.2][R], [R§3][R]) | Notes: data CC BY-NC 4.0, eval-only, 1.1 B structures, 72.3 GB ([N§4.2][N]) | Treat as NC; ask the author |
| 5 | FoldBench licence | Registry: article CC BY 4.0 ([R§3][R]) | Notes: article CC BY-NC-ND, data unlicensed ([N§4.5][N]) | Read the article's licence line |
| 6 | Registry licence labels | Registry §3: SAbDab, IMGT and OAS under academic-use or OPIG terms; HPA CC BY-SA 3.0; SKEMPI "academic" | Atlas and notes: SAbDab2 CC BY 4.0 ([A§2a][A]); IMGT, HPA and SKEMPI CC BY 4.0 ([N§4.5][N]) | Registry is stale; update it after approval |
| 7 | Registry counts | SAbDab 10,840; nano 2,246; OAS paired 2,000,000; OAS archive 350 GB; PLAbDab over 150,000 pairs; human 147,506 UniProt entries; CR9114 65,094 variants; 20,652 AlphaFold models | SAbDab2 22,548 instances; OAS paired 3,087,576; OAS 1.115 TB; PLAbDab 78,868 unique pairs; human 147,520 proteins; CR9114 65,091; AFDB human 23,586 ([A§2a][A], [N§4.5][N]) | Update the registry; recount the 147,506 against 147,520 |
| 8 | Storage | Registry: 2.3 TB RAID plus about 1 TB M.2 ([R§7][R]) | HANDOFF: about 2.5 TB free SSD, unverified ([H§1][H]) | A4; Section 6d |
| 9 | Cost to fold 100 k Fv | [N§2][N]: 140 to 640 A100-hours (guess) | [N§4.1][N]: 250 to 1,600 GPU-hours (unmeasured) | Pilot of 1,000 Fv |
| 10 | CHIMERA-Bench role | Atlas §13 lists "used in training: yes" | Atlas §11, notes and registry: evaluation only | Read the §13 row as a licence note |
| 11 | RFantibody cut-off | Notes: SAbDab to 2023-01-13 | Atlas: stated for RF2 and IgFold; the RFdiffusion fine-tune cut-off is not stated ([A§10b][A]) | Question 15 |
| 12 | BoltzGen cut-off | Notes: release to 2023-06-01 | Atlas: 2023-06-01 is Boltz-2's; BoltzGen names "June 2023" for diversity sets; appendix B.1 unread | Question 16 |
| 13 | SAbDab2 ML holo and apo | Preprint: 13,902 holo, 1,739 apo | Zenodo: 10,280 with antigen, 5,361 without | Question 3 |
| 14 | PINDER-AF2 pairs | README table: 127 AFDB pairs | README text: 131 | Read `index.parquet` |
| 15 | Complexa CAT checkpoint | README and model card: three checkpoints | TRAINING.md: `complexa_cat.ckpt`, and 384 wide with 24 layers against 768 wide with 14 layers in the paper ([V§A.1][V]) | Question 10 |
| 16 | Chai-1 licence | Technical report v2: non-commercial | Repository README: Apache-2.0 for code and weights ([A§10a][A]) | Use the repository; the repository is newer |
| 17 | Smorodina decoys | Abstract: 11,342 | Complete shuffle: 106 squared minus 106 is 11,130 ([R§1.2][R]) | Recount from the files |
| 18 | AbDb counts | Registry: about 10 to 11 k redundancy-free Fv structures; 866 Ab-Ag entries reducing to 825 | Atlas: current counts not obtained; the 2019 build lists 5,025 antibodies, 1,924 non-redundant ([A§4][A]) | Count after download, if the AbDb row is used |

The panel table in the notes and the verified CSV agree on dates, resolutions (to rounding), antigen lengths, cx counts and grades for all 25 rows ([N§4.3][N], [P][P]). They differ in one place: the notes list 9LEO (Langya G) with one Fab, and the CSV records two antibodies (its title names two Fabs). Not settled: the verification note covers dates and resolutions only. The RCSB entry page for 9LEO would settle it.

### 7d. Not settled, and what would settle it

| Item | What would settle it |
|---|---|
| mmCIF-only size of the PDB | The rsync dry run (Section 6, item 3) |
| Bulk route to all 241 M AFDB v6 structures | EMBL-EBI answer (question 9), or the Foldseek database list |
| Which Foldseek database to search for AFDB exposure | The atlases list cluster tables but no search database. Read the Foldseek database list, or search the cluster representatives. |
| The cut-off date inside the panel selection rule | Rerun the rule at the final split date (check 6) |
| The B versus B-high grade rule | Recount cx40 and cx70 (check 5), then read the cut-off from the new table |
| Access to mBER and SEPIA data | Question 19 |
| TED licence at its source | Question 8 |
| IgBert and p-IgGen weights licences | Read the Zenodo and model pages |
| Which Teddymer-style filters the AFDB-NVIDIA columns allow | The dimer-metadata CSV headers (M4) |
| Whether ODbL share-alike reaches weights | Question 28 and counsel |
| Whether a hosted service counts as commercial use of NC weights | Counsel (A11) |
| Chimera-Bench temporal cut date | Question 25 |
| GlyConnect and GlyTouCan counts | Recount at download ([N§4.5][N]) |
| Whether OAS-derived priors (the IgBert corpus, ABodyBuilder2 models) overlap the test antibodies | Checks 8 to 10 |

[A]: atlas-structures.md
[N]: ../research-findings.md
[V]: novelty-six-inputs.md
[P]: panel25-verified.csv
[R]: ../../documentation/Data%20curation%20&%20availability/00%20Dataset%20Registry.md
[PC]: ../../documentation/Data%20pre-%20and%20postprocessing/00%20Preprocessing%20contract.md
[FS]: ../../documentation/File%20system/01%20Data%20plane%20and%20provenance.md
[H]: ../../HANDOFF.md
[B5]: ../../documentation/Benchmarking/05%20External%20benchmarks.md
