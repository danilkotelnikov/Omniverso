# Structure dataset atlas (Phase 1, step 1)

Run date: 2026-10-06. Every count below is "checked 2026-10-06" unless it says otherwise, with a link to the page it was read from. Scope: structures only. Sequence, proteome and label datasets are in `notes/research-findings.md` sections 4.1 and 4.2 and are not redone here.

Status: complete (all eleven resource groups covered). Firecrawl credits used: 37 (see Appendix B). No dataset, structure archive or model weights were downloaded, and nothing in the repository was edited.

## Findings that change the training mixture or the split

1. **Two sources are out for training.** SNAC-DB: "All other rights are reserved, including those for text and data mining, AI training and similar technologies." AlphaFold 3 output: "must not use ... AlphaFold 3 output to train machine learning models ... for biomolecular structure prediction similar to AlphaFold 3." (sections 3, 10, 13)
2. **Teddymer is CC BY-NC 4.0** on its own page, yet NVIDIA ships commercially usable Proteina-Complexa weights trained on it. A third party needs written permission. The new AFDB-NVIDIA predicted dimers (CC BY 4.0 probably, licence not stated for the subset) may replace it. (sections 8c, 9)
3. **The 2024-08-22 cut-off matches Proteina-Complexa.** Its last training entry was deposited 2024-08-02 and released 2024-08-21 (read from its PDB id list). Entries with an antibody chain and a protein antigen: 1,680 deposited on or after 2024-08-22 and 2,594 released on or after it; VHH-like: 372 and 592, but only 260 distinct VHH sequences in the 372. For 2025-01-07: 1,213 and 268. (sections 1a, 12)
4. **SAbDab2 is the clean base.** CC BY 4.0, 22,548 instances in 11,667 PDB ids and 6,927 antibodies (live API, unchanged from the note); ML set v0.2.0 has 15,810 structures, an 889 MB file, and a cluster split (not a date split) at 85% on CDRs (antibody only) or 95/100/100% plus 40% on protein antigens. (section 2)
5. **No data licence exists** for PLAbDab, PLAbDab-nano, Thera-SAbDab, AbDb, AACDB or the PINDER data (code is BSD-3 or Apache-2.0 where it has a licence). Treat them as reference only. PINDER is 1.04 TB for dimers up to Feb 2024. (sections 4 to 7)
6. **AFDB v6** (241,070,489 structures, CC BY 4.0, commercial use allowed) and the v6 Foldseek cluster files (CC BY 4.0, updated 2026-08-10) are usable without restriction. Human, mouse and rat archives: 5.18, 3.78 and 3.78 GB. (section 8)
7. **Weights terms of the competitors**: La-Proteina, Proteina-Complexa (NVIDIA Open Model License), BoltzGen, Boltz-2 (MIT), Chai-1 (Apache-2.0) and RFantibody (MIT, README) allow commercial use. AlphaFold 3 does not. Germinal depends on PyRosetta ("academic license required"). (section 10)


---

## 1. PDB (wwPDB; RCSB PDB, PDBe, PDBj)

| Field | Entry |
|---|---|
| Release / version | Continuous. New and changed entries go live every Wednesday 00:00 UTC at all four sites ([wwPDB archive downloads](https://www.wwpdb.org/ftp/pdb-ftp-sites)). Counts below read on 2026-10-06 01:31 UTC (a Tuesday), so they are the state after the 2026-09-30 release. |
| What it holds | All experimental macromolecular structures (X-ray, cryo-EM, NMR, others). Coordinates in PDBx/mmCIF, PDB and PDBML. |
| Total entries | **260,724** released entries ([RCSB search API](https://search.rcsb.org/rcsbsearch/v2/query), text query `rcsb_entry_info.structure_determination_methodology exists`, `return_counts`; the same number came from `rcsb_accession_info.initial_release_date exists`). The RCSB statistics page is a script page and shows no number in static text ([rcsb.org/stats/summary](https://www.rcsb.org/stats/summary)). |
| All entries by deposit date | Deposited on or after 2024-08-22: 24,879. On or after 2025-01-07: 18,332 (RCSB search API, `rcsb_accession_info.deposit_date greater_or_equal`). |
| Antibody or nanobody chain | About 12.0 k entries. Definition and sensitivity are in section 1a. |
| Format | PDBx/mmCIF (recommended), legacy PDB, PDBML. FTP is deprecated since 2024-11-01; use https or rsync ([wwPDB](https://www.wwpdb.org/ftp/pdb-ftp-sites)). |
| Bulk download | `rsync -rlpt -v -z --delete --port=33444 rsync.rcsb.org::ftp_data/structures/divided/mmCIF/ ./mmCIF` (RCSB). Same tree at PDBe (`rsync.ebi.ac.uk::pub/databases/pdb/data/structures/divided/mmCIF/`) and PDBj (`ftp.pdbj.org::ftp_data/structures/divided/mmCIF/`) ([wwPDB](https://www.wwpdb.org/ftp/pdb-ftp-sites)). Mirrors: wwPDB, RCSB (US), PDBe (UK), PDBj (Japan); yearly snapshots at `s3://pdbsnapshots/` and snapshots.pdbj.org. |
| Size | The page says: "The PDB archive is quite large, requiring over 1TB of storage" ([wwPDB](https://www.wwpdb.org/ftp/pdb-ftp-sites)). That is the whole archive (all formats and experimental data). **mmCIF-only size: not obtained.** The `/all/mmCIF/` index is cut at 2,000 files, and summing the `divided/` tree needs about 1,300 directory requests, which I did not run (no bulk crawl). Measure after download with `du -sh`. |
| Licence | CC0 1.0. Exact text: "Data files contained in the PDB archive are available under the CC0 1.0 Universal (CC0 1.0) Public Domain Dedication." Authors should be attributed "where possible" ([wwPDB usage policy](https://www.wwpdb.org/about/usage-policies)). No licence limit on training or on weights. |
| Redundancy, leakage, quality | Many entries per protein. One antibody can appear in dozens of entries (SAbDab2 collapses 11,667 PDB ids into 6,927 unique antibodies; see section 2). Release lag matters for a time split: 1,954 antibody-chain entries were deposited on or after 2024-08-22, but 3,035 were released on or after that date, because entries deposited earlier were released later (section 1a). Held entries are invisible until release, so a deposit-date test set grows after today. Some "antibody" chains are crystallisation chaperones (Fab, nanobody, Fc fusions) and not binders of the protein of interest. Polyclonal cryo-EM maps carry Fab models with unknown residues (poly-X). |
| Who trained on it | All competitors and base models in section 10. |
| Verdict | **Use** (core source). Condition: state which date field the split uses (deposit or release; the counts differ by a factor of 1.5, section 12) and re-run the counts at the freeze date. |
| Confidence | Verified on primary pages (wwPDB policy and FTP page, live RCSB search API). Antibody counts are my own query definitions, not an RCSB category. |

### 1a. Antibody and nanobody entries in the PDB (RCSB search API plus per-entry sequence check)

RCSB has no "antibody" field. I used two layers. Both were run in a remote sandbox on 2026-10-06 (about 01:30 to 01:45 UTC); nothing was downloaded to the repository. Firecrawl can also run the single queries: a GET to `https://search.rcsb.org/rcsbsearch/v2/query?json=<url-encoded JSON>` returned 24,879 (deposited on or after 2024-08-22, all entries) and 1,909 (heavy motif and deposited on or after 2024-08-22), identical to the sandbox.

**Layer 1, one RCSB query (rerunnable).** A sequence-motif search for the heavy-chain framework 4 (FR4) pattern, anchored on a cysteine 5 to 40 residues upstream. It finds VH, VHH, Fab heavy chains and scFv.

```
POST https://search.rcsb.org/rcsbsearch/v2/query
{"query":{"type":"terminal","service":"seqmotif","parameters":{
   "value":"C.{5,40}[WR]G.G[TAISVNM].[VLIAMS][TISVA][VI]",
   "pattern_type":"regex","sequence_type":"protein"}},
 "return_type":"entry","request_options":{"return_counts":true}}
```

Add a deposit-date limit by wrapping it in a group with
`{"type":"terminal","service":"text","parameters":{"attribute":"rcsb_accession_info.deposit_date","operator":"greater_or_equal","value":"2024-08-22T00:00:00Z"}}`.
For the light chain use `C.{5,40}F[GA].G[TSAQ].[LVAM][EDTVSA][IVLM]`. T-cell receptors also match the light-chain pattern, so I use the heavy-chain count as the clean headline.

| RCSB query result (2026-10-06) | Entries |
|---|---|
| Heavy-chain FR4 motif (VH, VHH, Fab-H, scFv) | 11,540 |
| Light-chain FR4 motif (includes some TCR chains) | 10,130 |
| Heavy or light | 12,642 |
| Heavy and light | 9,028 |
| Heavy motif, deposited on or after 2024-08-22 | 1,909 (released on or after: 2,942) |
| Heavy or light, deposited on or after 2024-08-22 | 2,033 (released on or after: 3,161) |
| Heavy motif, deposited on or after 2025-01-07 | 1,398 (released on or after: 2,519) |
| Heavy or light, deposited on or after 2025-01-07 | 1,488 (released on or after: 2,683) |

An earlier, stricter FR4 pattern gave 10,867 heavy entries, so the headline moves by about 6% with the pattern. Treat the counts as +/- 5%.

**Layer 2, per-entry classification (script below, section "Appendix A").** I took the 13,427 entries that match the heavy or light motif or an antibody-like name, fetched entity sequences from the RCSB data API (GraphQL), and classified each entity. Rules: Ig-like if it matches the heavy or light FR4 motif and is not named TCR or MHC; paired if an entry has a heavy and a light entity (or one scFv entity); VHH-like if a heavy entity has no CH1, is at most 170 residues long, and either has a camelid-like FR2 (`W[FYGL]R[QE]..G[KQR][EQG][RC][EDQ]`) or the entry has no light chain; protein antigen if another protein entity is at least 50 residues long and is not named like an antibody, protein A or G, Fc or a chaperone. Peptide antigens (8 to 49 residues) are counted apart. The script does not check that the antibody touches the antigen.

| Window (PDB, released entries only) | Ig-chain entries | at most 3.5 A | paired (H+L) | VHH-like | Ig + protein antigen | at most 3.5 A | paired + protein antigen | at most 3.5 A | VHH-like + protein antigen | at most 3.5 A |
|---|---|---|---|---|---|---|---|---|---|---|
| All time | 12,005 | 10,136 | 8,923 | 2,218 | 8,576 | 6,800 | 6,224 | 4,846 | 1,952 | 1,667 |
| **Deposited on or after 2024-08-22** | **1,954** | 1,666 | 1,467 | 404 | **1,680** | **1,400** | 1,265 | 1,040 | **372** | **334** |
| **Deposited on or after 2025-01-07** | **1,422** | 1,205 | 1,072 | 291 | **1,213** | **999** | 912 | 733 | **268** | **243** |
| Released on or after 2024-08-22 | 3,035 | 2,567 | 2,201 | 640 | 2,594 | 2,143 | 1,882 | 1,533 | 592 | 527 |
| Released on or after 2025-01-07 | 2,583 | 2,185 | 1,903 | 524 | 2,214 | 1,831 | 1,638 | 1,338 | 481 | 429 |

Paired and VHH-like overlap (an entry can hold a Fab and a nanobody). Resolution is the best value in `rcsb_entry_info.resolution_combined`; entries without one (NMR, some EM) count as "above 3.5 A".

**Cross-check against SAbDab2 (its own API, section 2).** SAbDab2 lists 11,667 PDB ids; my classifier gives 12,005 Ig-chain entries. SAbDab2 lists 8,548 PDB ids with a PROTEIN antigen; mine gives 8,576. With a PROTEIN antigen and at most 3.5 A, SAbDab2 gives 6,807; mine gives 6,800. On deposition on or after 2024-08-22, SAbDab2 lists 1,921 PDB ids against my 1,954. The two methods agree within 3%.

**SAbDab2 API window counts (PDB ids, deposition date inclusive, read 2026-10-06).** `deposited_after=2024-08-22` returns 1,921 PDB ids; `2024-08-21` returns 1,923 and `2024-08-23` returns 1,916, so the bound is inclusive. Of the 1,921: 1,692 have a PROTEIN antigen, and 1,413 of those are at most 3.5 A. On or after 2025-01-07: 1,397 PDB ids, 1,227 with a PROTEIN antigen, 1,014 at most 3.5 A. These agree with my RCSB classifier (1,680 / 1,400 and 1,213 / 999) within 1.5%. PDB-level counts split by antibody type (VHH) timed out on the SAbDab2 API; the instance-level numbers are in section 2.

---

## 2. SAbDab2, the original SAbDab, SAbDab2-nano, the SAbDab2 ML set, Thera-SAbDab

### 2a. SAbDab2 (web database and API)

| Field | Entry |
|---|---|
| Release / version | UI 2.1.1, API 2.1.4 ([about page](https://sabdab.opig.stats.ox.ac.uk/about)). Updated weekly. Last record writes seen in the API: 2026-10-02. Paper: Capel et al., bioRxiv 2026.06.16.732554, posted 2026-06-20 ([doi](https://doi.org/10.64898/2026.06.16.732554)). Built by OPIG (Oxford) "under an open innovation agreement". |
| What it holds | All antibody structures in the PDB, as "instances" (one heavy-light pair or one single domain per copy) with IMGT numbering. Each unique variable region gets a stable SAbDab2 ID. Instance types: FV, FAB, FAB+FC, SD-H (VHH-like), SD-L, VNAR. Constructs: scFv, diabody, scDb, CODV, DVD, full antibody. Antigen types: PROTEIN, PEPTIDE, SUGAR, HAPTEN, DNA, RNA, ION, NUCLEOTIDE, OTHER. |
| Counts (live API, 2026-10-06) | **22,548 instances** ("structures") in **11,667 PDB ids**, **6,927 unique antibodies** (SAbDab2 IDs), **20,111 instances with an antigen** (2,437 without). All four match the figures in `notes/research-findings.md` section 4.1, so they still hold. Source calls: `GET https://sabdab.opig.stats.ox.ac.uk/api/antibody-instances?limit=1` (`total` 22,548), `/api/pdb?limit=1` (11,667), `/api/antibodies?limit=1` (6,927), `/api/antibody-instances?limit=1&antigen_type=true` (20,111). The paper gave 21,237 instances, 11,085 PDB ids and 6,540 antibodies on 2026-05-27, so the database grew by about 6% in four months. |
| By instance type (all) | FV 7,223; FAB 10,492; FAB+FC 40; SD-H 4,613; SD-L 89; VNAR 91 (sum 22,548). SD-H is the VHH-like class. |
| By antigen type (instances) | PROTEIN 16,800; SUGAR 3,234; HAPTEN 2,411; ION 1,859; PEPTIDE 1,649; RNA 85; DNA 43; NUCLEOTIDE 4; OTHER 1. An instance can list several types, so these do not sum to 20,111. |
| Protein antigen, by type | Protein antigen instances: FV 6,610; FAB 6,131; SD-H 3,972; SD-L 15; VNAR 72. At most 3.5 A: FV 4,733; FAB 4,685; SD-H 3,390; SD-L 12; VNAR 72 (total 12,892). PDB ids with a PROTEIN antigen: 8,548; with at most 3.5 A as well: 6,807. |
| Window counts, instances | Deposited on or after 2024-08-22: 3,892 instances (FV 1,963; FAB 1,010; SD-H 888; VNAR 31); with PROTEIN antigen 3,447, at most 3.5 A 2,898; SD-H with PROTEIN antigen 833 (735 at most 3.5 A). On or after 2025-01-07: 2,840 instances; PROTEIN antigen 2,503, at most 3.5 A 2,112; SD-H with PROTEIN antigen 548 (502 at most 3.5 A). |
| Format | mmCIF with IMGT-renumbered antibody chains (author residue numbers overwritten on antibody chains; non-antibody chains keep theirs). Summary table as CSV. |
| Bulk download | Web download of all "Full IMGT-Numbered Structures" from the search page; custom search export (`POST /api/download/search-structures`). **Size not stated on the page.** I did not trigger a download. |
| Licence | Paper: "SAbDab2 is updated weekly and can be accessed freely online under a CC-BY 4.0 license" ([bioRxiv full text](https://www.biorxiv.org/content/10.64898/2026.06.16.732554v1.full)). The API OpenAPI document says "Creative Commons Attribution 4.0 International (CC BY 4.0)" with link https://creativecommons.org/licenses/by/4.0/ ([openapi.json](https://sabdab.opig.stats.ox.ac.uk/api/openapi.json)). The web "about" page itself carries no licence line. Underlying coordinates are PDB data (CC0). |
| Known issues | "may contain low-resolution structures, residue and other anomalies, as well as pathogenic antibodies" (about page, bulk downloads). Many PDB ids hold the same antibody (22,548 instances for 6,927 antibodies). Antigen assignment is by spatial proximity, so crystallisation partners can be listed as antigens. The scrape did not show any statement about restrictions on ML use. |
| Who trained on it | Earlier SAbDab snapshots are the usual source for antibody structure work in the literature (not re-verified here). The SAbDab2 ML set is new (2026) and I found no model card that names it. |
| Verdict | **Use.** Condition: pin the weekly state by downloading the summary CSV once and recording its hash; treat antigen chains as "assigned by proximity". |
| Confidence | Verified on primary pages (live API, about page, OpenAPI document, preprint full text). |

### 2b. Original SAbDab and SAbDab-nano

| Field | Entry |
|---|---|
| Status | The old address `opig.stats.ox.ac.uk/webapps/sabdab-sabpred/sabdab/about` now serves the SAbDab2 about page (scrape on 2026-10-06 returned `sabdab.opig.stats.ox.ac.uk/about`). So the original SAbDab is replaced by SAbDab2. The old counts "10,840 entries" and "2,246 nano" in the registry are stale. |
| SAbDab-nano | Now a view of SAbDab2: "SAbDab2-nano is a subset of SAbDab2 that only includes SD-H, SD-L, and VNAR types" ([about](https://sabdab.opig.stats.ox.ac.uk/about)); search page `https://sabdab.opig.stats.ox.ac.uk/search-nanobodies`. Live instance counts: SD-H 4,613 + SD-L 89 + VNAR 91 = 4,793 instances; SD-H instances sit in 2,440 PDB ids (API `antibody_type=SD-H`, first call on 2026-10-06; later repeats timed out). Protein antigen: SD-H 3,972 instances, 3,390 at most 3.5 A. |
| Licence, verdict | As 2a. **Use.** Confidence: verified. |

### 2c. SAbDab2 Machine Learning Dataset (Zenodo concept DOI 10.5281/zenodo.20083994)

| Field | Entry |
|---|---|
| Release | Concept DOI [10.5281/zenodo.20083994](https://doi.org/10.5281/zenodo.20083994) resolves to the latest version, **v0.2.0, record 22019991, published 2026-08-20** ([Zenodo](https://zenodo.org/records/22019991)). v0.1.0 is record 20083995, published 2026-05-08 ([Zenodo](https://zenodo.org/records/20083995)). The paper says updates come "once every six months". The note in `research-findings.md` ("ML set v0.2.0 15,810 structures") still holds. |
| Counts v0.2.0 | **15,810 structures** from **8,796 PDB ids**, **5,424 unique antibodies** (SAbDab2 IDs). With antigen 10,395 (65.7%), no antigen 5,415. By type: paired-chain (FV-like) 12,367 (8,230 with antigen); single-domain heavy (VHH-like) 3,318 (2,083 with antigen); single-domain light 64 (37); VNAR 61 (45). "Around 7.9% of structures bind antigens consisting of multiple polymer chains." |
| Counts v0.1.0 | 15,641 structures, 8,641 PDB ids, 5,301 antibodies; with antigen 10,280. |
| Inconsistency to report | The preprint says the launch set has "1 739 apo; 13 902 holo" structures, but the Zenodo table for the same 15,641 structures says 10,280 with antigen and 5,361 without. The two definitions of "holo" differ or one is wrong. Not resolved (question 1b in section 14b). |
| Protein antigens only | Not given on the Zenodo page. The preprint says protein, peptide, DNA and RNA antigen chains are kept (and trimmed) and "Antibody-type antigens were excluded". Compute the protein-only count from the shipped files or the SAbDab2 summary CSV. |
| Selection | X-ray and cryo-EM structures of non-pathogenic antibodies with resolution at most 3.5 A. Antibody cropped to the variable region (IMGT 1 to 128); structures dropped if a residue anomaly lies at IMGT 5 to 123; terminal anomalies trimmed on antigens, and trimmed antigen chains kept if at least 5 residues are contiguous ([preprint, Methods](https://www.biorxiv.org/content/10.64898/2026.06.16.732554v1.full)). |
| Split design | Two splits, by sequence similarity, not by date. **ab-split** (`ab_split.csv`): antibody base clusters on CDR-H3, CDR-H1/2/3 concatenated and CDR-L1/2/3 concatenated at 85% identity; connected components; allocated to train and test at about 8:2 of antibody instances. **ab-ag-split** (`abag_split.csv`): antibody base clusters at 95% (CDR-H3), 100% (H123) and 100% (L123); plus antigen base clusters at 40% identity for proteins and 80% for other polymers; connected components over both; same allocation. Single-domain variants: `ab_split_sd.csv`, `abag_split_sd.csv`. Splits are backward compatible across versions. The preprint says the splits are "designed to mitigate against the data leakage concerns affecting the date-based splits currently prevalent in the literature". Identity is "fraction of identical residues in covered span of longer sequence after pairwise alignment". Counts of train and test per split are in the shipped `README.md`, which I did not read (it sits inside the 889 MB archive). |
| Format, files | One file `splits.tar.gz`, **889,347,536 bytes (889.3 MB)**, md5 `ada2fdd573418877d7eaa87afe92044e` (Zenodo API, v0.2.0). v0.1.0: 876,381,859 bytes. Structure files are cropped Fv plus antigen chains (mmCIF per the SAbDab2 pipeline; exact format inside the archive not read). |
| Licence | Zenodo record metadata: `license: cc-by-4.0` (API `https://zenodo.org/api/records/22019991`). |
| Issues | Time and sequence leakage are not controlled against the PDB-wide date cut-off Omniverso plans. The split is antibody-and-antigen similarity only. The 40% protein-antigen clustering is looser than a 25 to 30% fold-level split. |
| Verdict | **Use** as a clean source of cropped Fv-antigen structures and as a baseline split to compare with. Condition: Omniverso's own split (antigen cluster plus deposit date) takes precedence for the paper's test set. Cross-check the test partition for overlap with the 2024-08-22 cut-off. |
| Confidence | Verified on Zenodo pages, Zenodo API and preprint. README inside the archive: unverified. |

### 2d. Thera-SAbDab (one line)

1,133 therapeutic antibody and nanobody sequences, CSV last modified 2025-03-18 (header of `TheraSAbDab_SeqStruc_OnlineDownload.csv`, row count read on 2026-10-06); the page says "last list - PL132"; no licence statement on the search or about pages ([search](https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/therasabdab/search/), [about](https://opig.stats.ox.ac.uk/webapps/sabdab-sabpred/therasabdab/about)). Verdict: **eval-only** (contamination reference; all rights reserved until OPIG states terms). Confidence: verified (count, date); licence absence verified on the two pages only.

---

## 3. SNAC-DB (Sanofi)

| Field | Entry |
|---|---|
| Release / version | v2.1, published 2026-06-01 (changelog date 2026-05-30), PDB entries released up to 2026-05-25. Earlier: v2 2026-01-26, v1.3 2026-01-03, v1.2 2025-08-21, v1.1 2025-07-20, v1.0 2025-07-12 ([Zenodo record 20500158](https://zenodo.org/records/20500158), concept DOI [10.5281/zenodo.15870002](https://doi.org/10.5281/zenodo.15870002)). Paper: Gupta et al., Protein Science 35(7):e70655, 2026 ([doi](https://doi.org/10.1002/pro.70655)); preprint [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.04.22.720253v1). |
| What it holds | ML-ready antibody and nanobody complexes cut from PDB entries (asymmetric unit and biological assemblies), with atom37 arrays (`.npy`), IMGT numbering, and Foldseek-multimer cluster tables at TM 0.60 to 0.99. A benchmark set of structurally distinct complexes. |
| Counts (v2.1 changelog) | 605,034 input CIF files processed; 45,785 complexes after filtering; 20,507 after redundancy removal; **20,445 structures in the release**: 12,891 antibody complexes, 3,634 nanobody (VHH) complexes, 2,838 unbound antibodies, 1,082 unbound nanobodies. Includes TCR entries (895 in `ab_complexes`, 60 in `nb_complexes`, 188 and 38 in the unbound sets; flagged `TCR_Chain`). Benchmark set: 38 antibody and 28 nanobody complexes (after 14 removed in v2.1). Protein-only antigen and resolution counts: not given in the changelog. "Non-redundant" means Foldseek-multimer clustering within each PDB id at a high TM threshold, so the same antibody on the same antigen across different PDB ids stays in. |
| Format | `.pdb` plus `-atom37.npy`, zipped by category. |
| Bulk download | `SNAC-DataBase.zip`, **11,546,567,054 bytes (11.5 GB)**, md5 `e7f858fb4e12c4e0889dafc09ce62fb0` (Zenodo API). Also `README.md` 17.5 KB, `CHANGELOG.md` 6 KB, `LICENSE.txt` 1,172 bytes. Pipeline code: [github.com/Sanofi-Public/SNAC-DB](https://github.com/Sanofi-Public/SNAC-DB). |
| Licence | `LICENSE.txt` ships with the dataset and the GitHub repo (identical text, 1,172 bytes in both; the Zenodo record has no `license` metadata field). Heading: "Non Commercial License Notice". Permission is "for academic research purposes only and for non-commercial uses only, to any person from academic research or non-profit organizations". **The sentence on AI training: "All other rights are reserved, including those for text and data mining, AI training and similar technologies."** Contact for other uses: patent.gos@sanofi.com ([LICENSE.txt](https://raw.githubusercontent.com/Sanofi-Public/SNAC-DB/main/LICENSE.txt)). The underlying coordinates are PDB data (CC0), so only the curation and format are covered. The same licence also covers the pipeline code. |
| Issues | Some entries have more than 25% unknown residues (13 listed in the README). TCR complexes sit in the antibody and nanobody folders unless filtered by `TCR_Chain == False`. |
| Who trained on it | Not checked. |
| Verdict | **Eval-only / skip for training.** The licence reserves AI training and limits use to academic non-commercial work. Do not put the files in the training mixture or in a weights lineage. Rebuild the same selection from PDB (CC0) with your own pipeline if needed. Possible conditional use: the benchmark folder as a test reference, for a non-commercial academic paper, after written confirmation from Sanofi. |
| Confidence | Verified on primary pages (Zenodo API, README, CHANGELOG, LICENSE.txt, GitHub). |

---

## 4. AbDb / abYbank (Andrew Martin, UCL)

| Field | Entry |
|---|---|
| Release / version | Rolling "snapshots": the newest is `abdb_20260930.zip`, modified 2026-10-03; 17 snapshots listed, from 2022-09-26 to 2026-09-30, roughly monthly since 2025-09 ([snapshot index](http://www.abybank.org/abdb/snapshots/)). The searchable web data and split sets "have not been updated since 26th July 2019" because the code was rewritten; the web interface is not yet repopulated ([AbDb page](http://www.bioinf.org.uk/abs/abdb/)). |
| What it holds | Fv regions cut from PDB entries, with Kabat, Chothia and Martin numbering (`.kab`, `.cho`, `.mar`) and FASTA (`.faa`); a redundancy file `AbClusters.txt` (sets of identical antibodies, bound and free). File name letters flag antigen type: P protein or peptide, H hapten, N nucleotide. Separate sets for light-chain-only and heavy-chain-only (camelid) entries. |
| Counts | The snapshot counts are not published on the page. The page statistics are the 2019 build: complete antibodies with protein antigen 1,694 PDB files, 3,000 antibodies, 1,205 non-redundant; free antibodies 915 files, 1,536 antibodies, 810 non-redundant; complete dataset 2,894 files, 5,025 antibodies, 1,924 non-redundant; heavy-only (camelid) 347 files, 700 antibodies, 277 non-redundant. Unprocessed in that build: 102 scFv, 239 Fc fragments, 168 numbering failures. **Current counts: not obtained** (they sit inside the 4.2 GB zip, which I did not download). |
| Format | Plain PDB-format Fv files with three numberings. |
| Bulk download | `http://www.abybank.org/abdb/snapshots/abdb_20260930.zip`, **4.2 GB** (index listing; 4.0 GB in 2026-01, 3.2 GB in 2024-07). |
| Licence | **None found** on the AbDb page, the abYbank index or the web-services page (searched for licence, copyright, terms, "free"). The 2018 paper is CC BY 4.0 ([Ferdous and Martin, Database 2018, PMC5925428](https://pmc.ncbi.nlm.nih.gov/articles/PMC5925428/)), but that covers the article, not the data. Underlying coordinates are PDB data (CC0). |
| Issues | Redundant by construction (identical antibodies are listed in clusters, not removed from the full set; NR subsets exist). Antigen assignment uses CDR contacts and a comparison of antibody sequences within an entry (paper, steps 5 to 7). |
| Who trained on it | Not checked. |
| Verdict | **Reference only** until the group states terms. It adds nothing that SAbDab2 does not hold. Useful as an independent redundancy list (`AbClusters.txt`) to cross-check Omniverso's clustering. |
| Confidence | Partly (page, snapshot index and paper read; counts for the current snapshot and any licence file inside the zip unverified). |

---

## 5. PLAbDab and PLAbDab-nano (OPIG)

| Field | PLAbDab | PLAbDab-nano |
|---|---|---|
| Release | Files last modified 2024-08-28 / 2024-08-29 (HTTP headers, read 2026-10-06). Described as "self-updating", but the files are two years old. Paper: Abanades et al., NAR 52(D1):D545, 2024. | Files last modified 2025-10-22. Paper: [doi 10.1093/nar/gkae881](https://doi.org/10.1093/nar/gkae881). |
| What it holds | Paired antibody sequences from patents and literature, with ABodyBuilder2 models of each entry; page says "over 150,000 paired antibody sequences". Unpaired sequences as a second file. | "just under 5000 VHH, VNAR and single-domain antibody sequences" from patents and papers; NanoBodyBuilder2 models for VHH. |
| Counts that matter | The page gives only "over 150,000". `notes/research-findings.md` section 4.1 lists 176,894 rows, 78,868 unique pairs, 12,778 PDB-derived (7.2% of rows; PDB-derived rows likely overlap SAbDab2). **Not re-read:** I did not download the 11 MB table. The file date (2024-08-28) matches the earlier check, so those counts are unchanged but unconfirmed this session. | The note lists 4,913 sequences, 4,457 VHH; the page text agrees in order of magnitude. Not re-read. |
| Format | CSV (gz) and tar.gz of models | CSV (gz) |
| Bulk download (sizes from HTTP headers) | `paired_sequences.csv.gz` 11,392,439 bytes; `unpaired_sequences.csv.gz` 43,960,421; `plabdab_models.tar.gz` 4,833,496,670 (4.8 GB); `plabdab_data.tar.gz` 5,045,787,915 (5.0 GB). Base [opig.stats.ox.ac.uk/webapps/plabdab/static/downloads/](https://opig.stats.ox.ac.uk/webapps/plabdab/) | `all_sequences.csv.gz` 351,559 bytes; `vhh_sequences.csv.gz` 334,071; `vnar_sequences.csv.gz` 17,702 ([page](https://opig.stats.ox.ac.uk/webapps/plabdab-nano/)) |
| Licence | **None found.** Pages checked on 2026-10-06: [PLAbDab home](https://opig.stats.ox.ac.uk/webapps/plabdab/), [PLAbDab-nano home, about, stats](https://opig.stats.ox.ac.uk/webapps/plabdab-nano/), GitHub [README](https://github.com/oxpig/PLAbDab) and LICENSE. The only licence is BSD 3-Clause on the code ("Copyright (c) 2022, Brennan Abanades Kenyon"). The README abstract says "PLAbDab is freely available via Github ... and as a searchable webserver" but gives no data licence. No new statement since the earlier check. | None found. |
| Issues | Sequence-level, not structure-level. The structures are ABodyBuilder2 and NanoBodyBuilder2 predictions, so any training on them would learn the teacher's errors. Most rows have no organism (76.6% unknown in the earlier check). The entries come from patents, so the same antibody may appear many times. | Same. |
| Who trained on it | Not checked. | Not checked. |
| Verdict | **Reference only** until OPIG gives written terms. Not a structure source. For contamination checks only. | Same. |
| Confidence | Partly: sizes, dates and licence absence verified on pages and headers; row counts unverified this session. | Same. |

---

## 6. AACDB (Antibody-Antigen Complex Database, UESTC)

| Field | Entry |
|---|---|
| Release / version | Version 1.0, launched 2024-05-30, **7,498 entries**; no later version listed ([AACDB home](https://i.uestc.edu.cn/AACDB/)). Entries cover PDB structures up to November 2023 ("Our search was conducted with an end date of November 2023", [eLife 2025;14:RP104934](https://elifesciences.org/reviewed-preprints/104934), PMC12097784). Download files were re-written on 2025-03-21 (HTTP headers) and an extra file lists "revised entries". |
| What it holds | Manually checked antibody-antigen complexes from the PDB (from over 32,000 candidate structures), 16 antibody fragment types, 14 species; Fab 71.98%, human 60.95%. Antibody, antigen and complex structures; interface residues by delta-SASA and by distance. Protein, peptide and nucleic-acid antigens. |
| Counts | 7,498 entries. Counts of VHH, paired Fv, protein antigen and resolution at most 3.5 A: not given on the pages I read. |
| Format | PDB and FASTA files in zip archives. |
| Bulk download (sizes from HTTP headers) | `complex_structure.zip` 837,125,827 bytes; `antibody_structure.zip` 386,148,064; `antigen_structure.zip` 454,464,398; `complex_fasta.zip` 5,785,862; `interacting_res_SASA.zip` 4,479,436; `interacting_res_distance.zip` 5,755,088 ([download page](https://i.uestc.edu.cn/AACDB/download.html)). |
| Licence | **None stated** on the home, download, about or statistics pages. The paper says: "All processed antigen-antibody complex data in AACDB are freely accessible at http://i.uestc.edu.cn/AACDB without registration requirements" (Data availability). That is access, not a licence. The paper itself is CC BY. |
| Issues | Stops at November 2023, so nothing after the 2024-08-22 cut-off. It is a manual annotation layer over PDB, so it adds corrected organism labels and interface residues, not structures. |
| Who trained on it | Not checked. |
| Verdict | **Eval-only reference** (annotation checks, epitope labels). Not needed for training. |
| Confidence | Verified on primary pages and paper (licence absence verified on four pages). |

---

## 7. PINDER and PINDER-AF2

| Field | Entry |
|---|---|
| Release / version | Dataset release `2024-02`; code on GitHub, dataset and code versioned separately ([README](https://github.com/pinder-org/pinder), [data changelog](https://raw.githubusercontent.com/pinder-org/pinder/main/changelog_data.md)). The PDB input was "The RCSB NextGen database (as of 01.29.2024)" and the changelog says entries "up until February 2024". Paper: Kovtun et al., bioRxiv 2024.07.17.603980 ([full text](https://www.biorxiv.org/content/10.1101/2024.07.17.603980v1.full)). No newer release is listed (read 2026-10-06). |
| What it holds | Protein-protein dimers (any pair of chains in contact, 10 A backbone contact threshold) from the PDB, each with paired apo monomers (same UniProt) and AlphaFold DB monomers. Built for docking. It is not antibody-specific: a flag `contains_antibody` (via SAbDab) marks antibody-containing dimers. |
| Counts | Train: 1,560,682 dimers in 42,220 clusters (62,706 PDB ids; 136,498 with paired apo structures; 566,171 with paired AFDB structures; 2,456,152 training examples counting apo and AF2 variants). Validation: 1,958 cluster representatives (342 with apo, 1,789 with AFDB). Test sets: **PINDER-XL** 1,955 clusters (342 apo, 1,747 AFDB); **PINDER-S** 250 (188 heterodimers, 62 homodimers; sampled for diverse UniProt and Pfam); **PINDER-AF2** 180 clusters (30 apo; the README table says 127 AFDB pairs and the text says 131). Number of antibody-containing dimers: not given on the pages I read (it sits in `index.parquet`). |
| Split design | Clustering on interface and sequence similarity: Foldseek (LDDT, more sensitive in 2024-02), MMseqs, then iAlign interface similarity; a transitive-neighbour step in the interface graph to remove leakage across clusters; QC reports with ECOD domains. PINDER-AF2: time split of clusters whose members were all released after "10.01.2021", the AF2-Multimer cut-off (read here as 2021-10-01; 675 clusters), then removal of any with similar interfaces to older entries (iAlign log P-value threshold -9.0), leaving 180. The paper reports that the interface split beats a sequence split in a DiffDock-PP retrain. |
| Format | PDB files for monomers and dimers; `index.parquet`, `metadata.parquet`, mapping files. |
| Bulk download | Hosted on Cloudflare R2 (`https://pinderdata.org/2024-02/`). Sizes (decimal, from the README): archives 176.3 GB (structures 168.88 GB, test 0.18 GB, mappings 7.23 GB); complete directory **about 1.04 TB**; "allow at least 1.2 TB of free disk space". Index and metadata download on first use. |
| Licence | Code: Apache-2.0 (LICENSE file, GitHub). **Dataset licence: none found** in the README, FAQ, limitations file, data changelog or the preprint (searched for licence, CC, terms, redistribution). Underlying coordinates are PDB data (CC0) and AlphaFold DB monomers are CC BY 4.0. |
| Issues | Dimers only. Cut at Feb 2024, which is before the 2024-08-22 test cut-off, so PINDER test sets are not a source of post-cutoff antibody complexes. Interface-level, not epitope-level, clustering. Large (1.04 TB). |
| Who trained on it | The paper retrains DiffDock-PP on it; the leaderboard lists FroDock, PatchDock, HDock, DiffDock-PP and AF2-Multimer. I did not check other models. |
| Verdict | **Use with conditions** for the generic-complex stage (dimers with apo and AFDB pairs): take `index.parquet` plus selected PDB dimers, not the 1 TB tree. Condition: ask the maintainers (commits use a vant.ai address) for the dataset licence in writing, or rebuild from PDB and AFDB. Eval: PINDER-AF2 is a useful non-antibody docking check. |
| Confidence | Partly (README, changelog and preprint read; licence absence verified on four pages; antibody counts not obtained). |

---

## 8. AlphaFold DB (AFDB), Foldseek clusters, and the new predicted-complex sets

### 8a. AFDB structures

| Field | Entry |
|---|---|
| Release / version | **v6**, changelog entry **2025-09-15**: UniProt 2025_03, 40,054 isoforms added, MSAs (A3M) added for all structures, "**241,070,489 structures**"; versus v4: added 65,711,653, removed 39,324,993, changed 276,539, unchanged 175,082,297 ([FTP CHANGELOG](https://ftp.ebi.ac.uk/pub/databases/alphafold/CHANGELOG.txt)). The FTP shows v1 to v6 only; `latest/` holds v6 files from 2025-08-24. The note's figure still holds, and no v7 exists as of 2026-10-06. |
| What it holds | AlphaFold 2 monomer predictions for UniProt, with pLDDT, PAE, and (v6) MSAs. Fragments of 1,400 residues for proteins over 2,700 residues, only in the human archive. |
| Archive layout (FTP) | `latest/` (= `v6/`) per-proteome tars (16 model organisms, 30 global-health proteomes) and Swiss-Prot tars; `accession_ids.csv` 8.1 GB; `sequences.fasta` 110 GB; `diffs.ndjson.gz` 294 MB; `download_metadata.json` lists each archive with its structure count and byte size; `collaborations/` for third-party sets. **No single archive of all 241 M structures is on the FTP root** (verified by directory listing 2026-10-06). The bulk route for the full set is not confirmed here. |
| Archives that matter (from `download_metadata.json`, bytes) | Human `UP000005640_9606_HUMAN_v6.tar`: 23,586 structures, 5,177,506,304 (5.18 GB). Mouse: 21,452, 3,782,078,976 (3.78 GB). Rat: 22,152, 3,776,509,440 (3.78 GB). Swiss-Prot: 550,122 structures; CIF 40,062,921,728 (40.1 GB); PDB 28,580,050,944 (28.6 GB). All 48 listed archives together: 1,656,090 structures, 153.2 GB. Only 16 model organisms and 30 global-health proteomes are archived (no macaque, rabbit, pig or dog), as the earlier note says. |
| Licence | "Data is available for academic and commercial use, under a CC-BY-4.0 licence." ([AFDB download page](https://alphafold.ebi.ac.uk/download)). Use is also subject to EMBL-EBI terms of use. |
| Issues | Predictions with varying confidence ("for theoretical modelling only", page disclaimer); many near-duplicate sequences. AFDB entries are model outputs, not experiments, so treat pLDDT as a filter and not as ground truth. |
| Who trained on it | La-Proteina, Proteina-Complexa and Chai-1 (section 10). Others not checked. |
| Verdict | **Use** (CC BY 4.0, commercial use allowed). Conditions: record the version (v6) and the UniProt release; use pLDDT filters. |
| Confidence | Verified on primary pages and FTP files. |

### 8b. Foldseek AFDB clusters (Barrio-Hernandez et al.)

| Field | Entry |
|---|---|
| Files (v6, uploaded 2026-08-10 unless noted) | `1-AFDBClusters-repId_entryId_cluFlag_taxId.tsv.gz` 1.5 GB; `2-repId_isDark_nMem_repLen_avgLen_repPlddt_avgPlddt_LCAtaxId.tsv.gz` 47.6 MB (2026-03-27); `5-allmembers-repId-entryId-cluFlag-taxId.tsv.gz` 1.9 GB; `6-all-vs-all-similarity-queryId_targetId_eValue.tsv.gz` 4.1 GB (2026-03-28); `7-AFDB50-repId_memId.tsv.gz` 1.7 GB. The v3 set (214 M sequences) remains too (file 1 261.8 MB; file 5 1.6 GB; file 6 4.5 GB; file 8 alignments 948.3 MB). Source: [afdb-cluster.steineggerlab.workers.dev](https://afdb-cluster.steineggerlab.workers.dev/). |
| Counts | The page's readme says "2.27M non-singleton structural clusters" for the original clustering; a v6 cluster count is not stated. |
| Licence | "All files are available under a Creative Commons Attribution 4.0 International License." (same page). |
| Verdict | **Use** (CC BY 4.0). Use file 5 to dedupe and to compute AFDB cluster exposure of test antigens. |
| Confidence | Verified (page). |

### 8c. New: predicted dimer sets in AFDB (NVIDIA, EMBL-EBI, Google DeepMind, Seoul National University)

| Field | Entry |
|---|---|
| What it is | Predicted homodimers and heterodimers (AF2-style, MSAs, ipSAE and pDockQ scores), added to AFDB in 2026. Preprint: 23,441,822 homomeric and 7,620,644 heteromeric candidates from 4,777 proteomes; 1,754,242 high-confidence homodimers (ipSAE-min at least 0.6, pLDDT-avg at least 70, backbone clashes at most 10) are on AFDB entry pages; 56,956 to about 80,000 high-confidence heterodimers (EMBL news, update 2026-05-19) ([EMBL-EBI news](https://www.embl.org/news/science-technology/first-complexes-alphafold-database/), [NVIDIA preprint page](https://research.nvidia.com/labs/dbr/assets/data/manuscripts/afdb.html)). |
| Bulk | FTP `collaborations/nvda/`: `homodimer_metadata.csv` 5.6 GB (2026-06-09), `heterodimer_metadata.csv` 2.3 GB (2026-07-17), `homodimers/` and `heterodimers/` zstd-compressed tar chunks, `msas/`. Total size not read (not summed). README lists score columns only ([README](https://ftp.ebi.ac.uk/pub/databases/alphafold/collaborations/nvda/README.txt)). |
| Licence | Not stated in the `nvda` README or on the collaborators page. The AFDB-wide sentence (CC BY 4.0, academic and commercial use) is the likely cover. **Unverified for this subset.** |
| Why it matters | A candidate substitute for Teddymer (CC BY-NC 4.0) in the generic-complex stage. These are homodimers and heterodimers with similar chain lengths, so they carry no antibody-antigen signal. |
| Verdict | **Use with conditions**: confirm the licence in writing with AFDB help (afdbhelp@ebi.ac.uk); check overlap with test antigens. |
| Confidence | Partly (news, preprint page and directory listing read; licence and totals unverified). |

---

## 9. Teddymer (synthetic dimers from AFDB domains)

| Field | Entry |
|---|---|
| Release / version | Files uploaded 2025-02-26 (TED databases), 2026-03-02 (`teddymer.tar.gz`) and 2026-05-02 (`teddymer_dimerpdbs.tar`) ([Teddymer page](http://teddymer.foldseek.com/)). Described in the Proteina-Complexa paper, Appendix C ([arXiv 2603.27950](https://arxiv.org/abs/2603.27950)). Built on AFDB v4 identifiers (`model_v4`). |
| What it holds | Domain-domain pairs cut from AFDB monomers with TED domain annotations; each domain is treated as a chain; dimers kept when both chains carry a CATH label at least to the C.A.T. level; clustered with Foldseek-Multimer. Not antibody-specific. |
| Counts | Paper: TED covers 203,057,497 structures; `teddb_afdb50` has 47,180,623 structures; 123,606,001 dimers extracted (each chain has at least 4 residues within 10 A of the other); **10,089,503 dimers** after the CATH filter; **3,556,223 clusters** (587,687 non-singleton, 2,968,536 singleton). Training subset: interface length above 10, interface pAE below 10, interface pLDDT above 70 gives **510,454 cluster representatives and 7,112,609 data points**; only representatives are used for training. The Teddymer page says "0.5 million non-singleton structural clusters" and "3.5 million clusters". Cluster settings: coverage 0.6, chain TM 0.7, interface LDDT 0.3. |
| Format | Foldseek databases; `cluster.tsv`; `nonsingletonrep_metadata.tsv` (interface length, interface PAE, interface pLDDT); `teddymer_dimerpdbs.tar` holds the 10 M dimer PDB files. |
| Bulk download (sizes from the page) | `teddb.tar.gz` 320.4 GB; `teddb_afdb50.tar.gz` 59.5 GB; `teddymer.tar.gz` 20.5 GB (clusters, metadata, representative database); `teddymer_dimerpdbs.tar` 351.6 GB. Base URL `https://teddymer.steineggerlab.workers.dev/foldseek/`. The 20.5 GB file is enough to pick training dimers; the 351.6 GB file is only needed for the coordinates. |
| Licence | "All files are available under a [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/)." The note in `research-findings.md` still holds. **Conflict:** the Proteina-Complexa repository ships `licenses/license_datasets.txt` with the CC BY 4.0 text, and its weights carry the NVIDIA Open Model License, which says "Models are commercially usable." ([license_weights.txt](https://raw.githubusercontent.com/NVIDIA-BioNeMo/Proteina-Complexa/dev/licenses/license_weights.txt)). The Teddymer co-author (M. Steinegger) is on the Complexa paper, so NVIDIA may hold written permission. A third party cannot assume it. |
| Issues | Synthetic: the two chains are domains of one predicted monomer, so the interfaces are intra-chain contacts that look like inter-chain ones (the paper shows the metric distributions overlap with PDB multimers, with less diversity in some metrics). Built on AFDB v4, not v6. No antibody or nanobody content by design. |
| Who trained on it | Proteina-Complexa (binder model): fine-tuning on Teddymer plus PDB multimers at a mixture of 8:2, 290,000 steps on 96 A100-80GB GPUs; a Teddymer-only variant with CAT-label conditioning, 200,000 steps. The paper says that including Teddymer "dramatically boosts performance" in an ablation. The ligand-binder variant uses PLINDER, not Teddymer. La-Proteina did not use it. |
| Verdict | **Use with conditions**, or skip. Under CC BY-NC 4.0, a conservative reading forces non-commercial weights for any model trained on it. Use only if the author accepts non-commercial weights, or after written permission. The AFDB-NVIDIA dimers (section 8c) are a possible substitute. |
| Confidence | Verified on the Teddymer page, the paper (read through the paper index) and the Complexa licence files. |

---

## 10. Training data, cut-offs and weights licences of competitors, base models and judges

All rows were read on 2026-10-06 from the linked pages, licence files or papers.

### 10a. Summary table

| Model | Training sets named | Training cut-off | Code licence | Weights licence | Commercial use of weights |
|---|---|---|---|---|---|
| La-Proteina (NVIDIA) | AFDB subsets of 344,508 and 46,942,694 structures. PDB only as an evaluation reference and for 19 motif-scaffolding files. | No PDB cut-off (no PDB training). AFDB v4 era (about 214 M structures). | Apache-2.0 (`LICENSE/license_code.txt`) | NVIDIA Open Model License | **Yes.** "Models are commercially usable." Model card: "This model is ready for commercial/non-commercial use." |
| Proteina-Complexa (NVIDIA) | AFDB monomer cluster representatives (mean pLDDT at least 80, length 32 to 256); Teddymer; PDB multimers (45,856 after filters); PLINDER for the ligand variant. | PDB list max deposit 2024-08-02, max release 2024-08-21 (checked, see below). | Apache-2.0 | NVIDIA Open Model License (NGC) | **Yes** (same sentence). |
| RFantibody (Baker lab, IPD) | "predominantly antibody complex structures" from the PDB; details in the Supplement. Builds on RFdiffusion and RoseTTAFold2 weights. | RF2 and IgFold training cut-off "January 13th, 2023" (stated for the RF2 fine-tune and evaluation). RFdiffusion fine-tune cut-off not stated in the main text. | MIT | Not separately stated. README: "RFantibody is released under an MIT License (see LICENSE file). It is free for both non-profit and for-profit use." RFdiffusion base: BSD licence that "covers both the source code and model weights". | **Yes** by the README sentence; weights not named in the MIT text itself. |
| BoltzGen | PDB, AFDB self-distillation, Boltz-1 predictions for protein-ligand, RNA and DNA-protein; "the datasets used in Boltz-2" without the upsampled antibody and TCR sets. | Boltz-2 PDB cut-off 2023-06-01; BoltzGen names "June 2023" for its diversity-check sets. Appendix B.1 not read. | MIT | MIT (HF `boltzgen/boltzgen-1`) | **Yes.** Runtime also pulls Boltz-2 weights (MIT), SolubleMPNN and ESMFold2 (33 GB; licence not checked). |
| Germinal | None of its own. It runs ColabDesign hallucination on AlphaFold-Multimer parameters, redesigns with AbMPNN, scores with IgLM or AbLang, co-folds with AF3, Chai or Protenix, relaxes with PyRosetta. | Inherits from the tools it calls (AF2-Multimer params dated 2022-12-06). | Apache-2.0 | No weights of its own. README prerequisite: "PyRosetta (academic license required)"; AF3 parameters optional. | **Limited.** The PyRosetta academic licence and AF3 terms block commercial use of the full pipeline. A community fork "OpenGerminal" calls itself "commercially permissive" (not evaluated). |
| Boltz-2 (judge) | PDB entries "released before 2023-06-01", molecular-dynamics sets (MISATO, ATLAS, mdCATH), distillation. | 2023-06-01 | MIT | MIT (HF `boltz-community/boltz-2`) | **Yes.** |
| Chai-1 (judge) | PDB and AFDB only; "We do not train on any of the distillation datasets described in [11] other than AFDB." ([11] is the AlphaFold 3 paper.) | PDB release date 2021-01-12 | Apache-2.0 | Apache-2.0 | **Yes.** README: "Chai-1 is released under an Apache 2.0 License (both code and model weights), which means it can be used for both academic and commerical purposes, including for drug discovery." The report text (v2) still says non-commercial; the repository is newer. |
| AlphaFold 3 (judge) | PDB and distillation sets (paper). | "No structural data used during training were released after 30 September 2021." | Apache-2.0 | AF3 Model Parameters Terms of Use | **No.** "The AlphaFold 3 model parameters and output are only available for non-commercial use by, or on behalf of, non-commercial organizations." Also: "You must not use nor allow others to use ... AlphaFold 3 output to train machine learning models or related technology for biomolecular structure prediction similar to AlphaFold 3." |

### 10b. Notes per model

**La-Proteina.** Release date printed as "09/10/2025" on the model card (day and month order not stated); 4.2 x 10^8 parameters (the notes' 420 M holds) ([model card](https://raw.githubusercontent.com/NVIDIA-BioNeMo/la-proteina/main/modelcard/model_card_overview.md), [AFDB data card](https://raw.githubusercontent.com/NVIDIA-BioNeMo/la-proteina/main/datasetcard/afdb_datacard.md), [licence files](https://github.com/NVIDIA-BioNeMo/la-proteina/tree/main/LICENSE)). Ten checkpoints (seven denoisers, three autoencoders); autoencoders trained on proteins up to 512, 896 and 256 residues. Weights on NGC. The data card calls the AFDB subsets CC BY 4.0.

**Proteina-Complexa.** Stages ([arXiv 2603.27950](https://arxiv.org/abs/2603.27950), Appendix D and G): (1) autoencoder on AFDB monomers, then fine-tuned on PDB chains (110,976 chains, length 50 to 256, resolution at most 5.0 A, under 50% loops); (2) partially latent flow model pretrained on AFDB monomers, 540,000 steps on 32 A100-80GB; (3) fine-tuned on Teddymer plus PDB multimers at 8:2, 290,000 steps on 96 A100-80GB. PDB multimer filter: binder 50 to 250 residues, target chain at least 50, resolution better than 5 A, then Boltz-2 refolding with ipAE at most 10, complex ipLDDT at least 0.8, ipTM at least 0.5, giving 45,856 entries. **Cut-off check:** I took the 45,856 IDs in `assets/data/pdb_multimer_ids.txt` ([file](https://raw.githubusercontent.com/NVIDIA-BioNeMo/Proteina-Complexa/dev/assets/data/pdb_multimer_ids.txt)) and read deposit and release dates from the RCSB data API. 45,825 resolved. **Latest deposit date 2024-08-02; latest release date 2024-08-21.** So the note (training list max deposit 2024-08-02) holds, and the planned test cut-off of 2024-08-22 is the day after the last release in that list. Code and weights files: `licenses/license_code.txt` (Apache-2.0), `license_weights.txt` (NVIDIA Open Model License), `license_datasets.txt` (CC BY 4.0 text) ([licences](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/tree/dev/licenses)). Weights on NGC (`proteina_complexa`, `_ligand`, `_ame`, each with an autoencoder); I could not open the NGC page. `teddymer_valid_ids.txt` in the repo is a 133-byte placeholder (a pointer file), so the list of Teddymer training IDs was not readable.

**RFantibody.** Weights are fetched by `include/download_weights.sh` from `files.ipd.uw.edu/pub/RFantibody/` (`RFdiffusion_Ab.pt`, `RF2_ab.pt`, ProteinMPNN) and, for TCR, Zenodo record 17488258 ([repository](https://github.com/RosettaCommons/RFantibody)). The Nature paper (CC BY 4.0) says RFdiffusion was "fine-tuned ... predominantly on antibody complex structures", RoseTTAFold2 was fine-tuned "on antibody structures", and that evaluation antibodies were "released after the RF2, AlphaFold and IgFold training dataset date cutoff (January 13th, 2023)" ([Nature, PMC12727541](https://pmc.ncbi.nlm.nih.gov/articles/PMC12727541/)). RFdiffusion (base) LICENSE: "This copyright and license covers both the source code and model weights referenced for download in the README file." ([RFdiffusion](https://github.com/RosettaCommons/RFdiffusion)). RoseTTAFold2: MIT code; no separate weights statement found.

**BoltzGen.** Code MIT ([repo](https://github.com/HannesStark/boltzgen)); weights `boltzgen1_diverse`, `boltzgen1_adherence`, `boltzgen1_ifold`, small structure-trained model, plus Boltz-2 confidence and affinity weights, all in `boltzgen/boltzgen-1` with `license: mit` ([Hugging Face](https://huggingface.co/boltzgen/boltzgen-1)). Paper (CC BY 4.0, [PMC12697729](https://pmc.ncbi.nlm.nih.gov/articles/PMC12697729/)): "The model is trained with a diffusion objective with a mixture of experimental and self-distilled biomolecular structures." Nanobody designs against 9 targets were tested at Adaptyv Bio. Antibody data are not upsampled.

**Germinal.** Repository: [SantiagoMille/germinal](https://github.com/SantiagoMille/germinal), Apache-2.0. The README lists three steps: "hallucination based on ColabDesign, selective sequence redesign with AbMPNN, and cofolding with a structure prediction model". It trains no model. AbMPNN and IgLM training data: not read. The decisive sentence is the prerequisite "PyRosetta (academic license required)".

**Boltz-2.** [Preprint](https://www.biorxiv.org/content/10.1101/2025.06.14.659707): "structures in the Protein Data Bank (PDB) released before 2023-06-01"; weights, inference and training code "under a permissive open license" (HF tag MIT).

**Chai-1.** [Technical report](https://www.biorxiv.org/content/10.1101/2024.10.10.615955v2.full): "For PDB structures, we apply with a release date cutoff of 2021-01-12." [Repository](https://github.com/chaidiscovery/chai-lab) and [Hugging Face](https://huggingface.co/chaidiscovery/chai-1): Apache-2.0.

**AlphaFold 3.** Terms last modified 2024-11-09 ([terms](https://github.com/google-deepmind/alphafold3/blob/main/WEIGHTS_TERMS_OF_USE.md), [prohibited use policy](https://github.com/google-deepmind/alphafold3/blob/main/WEIGHTS_PROHIBITED_USE_POLICY.md)). Training cut-off from [Nature 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11168924/); the PoseBusters model used 2019-09-30. For Omniverso: AF3 may serve as a non-commercial judge only. Do not use AF3 output as training labels or distillation targets.

---

## 11. Other structure sources a reviewer would expect (at most five lines)

| Source | Version, date | Counts | Licence | Verdict |
|---|---|---|---|---|
| IMGT/3Dstructure-DB ([page](https://www.imgt.org/3Dstructure-DB/)) | Program 4.13.0 (2024-05-23); the "new or updated" box lists PDB codes 7UZ5 to 8GNH only (2022 to 2023 releases), so it looks stale | 9,429 entries: 7,349 PDB, 1,744 INN, 336 Kabat (includes TCR and MHC) | CC BY 4.0 per the note in `research-findings.md` section 4.5; not re-read for this database | Reference only (IMGT numbering, IMGT domain annotations) |
| SAAINT-DB ([Zenodo 22134324](https://zenodo.org/records/22134324)) | 2026-08-27 | 11,695 PDBs, 1,331 with affinity (from the note; not re-read). Files: `processed_pdb_models_20260827.tar.gz` 1,783,577,188 bytes; `unprocessed_mmcifs_20260827.tar.gz` 4,101,681,583 bytes | Zenodo: `cc-by-4.0` | Use (structure plus affinity link) |
| CHIMERA-Bench ([GitHub](https://github.com/mansoor181/chimera-bench), [Hugging Face](https://huggingface.co/datasets/mansoorbaloch/chimera-bench), [arXiv 2603.13431](https://arxiv.org/abs/2603.13431)) | v1.0, repo pushed 2026-06-09 | 2,922 antibody-antigen complexes from 2,721 PDB structures; resolution cut-off 4.0 A (not 3.5); splits epitope-group (2,338/292/292), antigen-fold (2,338/292/292), temporal by deposition date (2,337/292/293); residue graphs 5.8 GB extra | Code MIT; data "CC BY 4.0" (README badge, HF tag `cc-by-4.0`) | Eval-only for the epitope-group and antigen-fold splits; temporal cut date not read |
| NAStructuralDB (NaturalAntibody, mAbs 2026, doi 10.1080/19420862.2026.2630438) | 2026 | Not read; antibody, nanobody and protein structures with contact annotation | Not verified (the article is CC BY-NC; the data terms are not stated in what I read) | Skip until terms are known |

---

## 12. Split design: PDB entries on or after the two cut-off dates

Read from the RCSB APIs on 2026-10-06 (latest release in the data: 2026-09-30; latest deposit: 2026-09-11). Method and script: section 1a and Appendix A. Only released entries count; entries still on hold will raise the deposit-date numbers later. "Ig + protein antigen" means an entry with at least one antibody or nanobody chain and at least one other protein entity of at least 50 residues that is not an antibody, protein A or G, Fc or chaperone. It does not prove that the two touch.

| Date rule | Ig + protein antigen | of which at most 3.5 A | VHH-like + protein antigen | of which at most 3.5 A | Distinct VHH sequences among the VHH-like entries |
|---|---|---|---|---|---|
| Deposited on or after **2024-08-22** | **1,680** | 1,400 | **372** | 334 | 260 |
| Deposited on or after **2025-01-07** | **1,213** | 999 | **268** | 243 | 193 |
| Deposited 2025-01-07 to 2026-07-17 (the 25-antigen panel window) | 1,205 | 993 | 268 | 243 | n/a |
| Released on or after 2024-08-22 | 2,594 | 2,143 | 592 | 527 | 385 |
| Released on or after 2025-01-07 | 2,214 | 1,831 | 481 | 429 | not computed |

Cross-check with SAbDab2 (its own API, PDB ids): deposited on or after 2024-08-22, 1,921 ids, of which 1,692 have a PROTEIN antigen (1,413 at most 3.5 A); deposited on or after 2025-01-07, 1,397 ids, 1,227 with a PROTEIN antigen (1,014 at most 3.5 A). SAbDab2 VHH counts at PDB level: not obtained (API timeouts). Instance level: SD-H with PROTEIN antigen 833 (735 at most 3.5 A) and 548 (502) in the two windows.

What these numbers say for the split:

1. The cut-off date field matters. The release-date count is 1.5 times the deposit-date count (2,594 against 1,680 for Ig + protein antigen). The 914 extra entries were deposited before 2024-08-22 and released after it. Proteina-Complexa's last training entry was released on 2024-08-21 (deposited 2024-08-02), so a release-date rule of 2024-08-22 is clean against Complexa. A deposit-date rule is stricter and drops those 914.
2. VHH entries repeat. 372 VHH-like entries on or after 2024-08-22 hold 260 distinct VHH sequences, and one sequence appears in 30 entries (likely a GPCR chaperone nanobody). Count independent antigen clusters, not entries.
3. Proteina-Complexa (list max release 2024-08-21), RFantibody (2023-01-13), BoltzGen and Boltz-2 (2023-06-01), Chai-1 (2021-01-12) and AlphaFold 3 (2021-09-30) all sit before 2024-08-22. A 2024-08-22 test cut-off is safe for all of them. It is not safe for any model that trained on later PDB data.
4. SAbDab2's own ML split is by clusters, not by date, so a time test set and the SAbDab2 split are separate checks.

---

## 13. Weights-licence consequences of each dataset used in training

"Forces non-commercial" means: a conservative reading of the licence bars a commercially usable weights release if the data enter training.

| Dataset or model output | Licence read | Used in training | Consequence for weights |
|---|---|---|---|
| PDB (coordinates) | CC0 1.0 | yes | None. Commercial weights allowed. |
| AFDB v6, AFDB Foldseek clusters | CC BY 4.0 | yes | None. Attribution only. |
| SAbDab2 and its ML set | CC BY 4.0 (paper, API, Zenodo) | yes | None. Attribution only. |
| SAAINT-DB (Zenodo), CHIMERA-Bench | CC BY 4.0 | yes | None. |
| Boltz-2, BoltzGen, Chai-1 outputs and weights | MIT, MIT, Apache-2.0 | yes (distillation, judging) | None. |
| RFantibody, RFdiffusion, RoseTTAFold2 | MIT, BSD, MIT | yes | None by the licence text; the RFantibody weights are covered only by the README sentence. |
| Proteina-Complexa and La-Proteina weights | NVIDIA Open Model License ("Models are commercially usable.") | as initial weights or teacher | Commercial use allowed. Conditions: NVIDIA Trustworthy AI terms; licence ends if you sue over the Model. |
| **Teddymer** | CC BY-NC 4.0 (site) vs CC BY 4.0 text in the Complexa repo | yes | **Forces non-commercial weights** unless the owners confirm in writing. NVIDIA released commercial weights, so the Steinegger lab probably gave permission to NVIDIA. |
| **SNAC-DB** | Non-commercial academic licence; "All other rights are reserved, including those for text and data mining, AI training" | no | **Not allowed in training at all** without Sanofi's permission (patent.gos@sanofi.com). Evaluation in academic work only. |
| **AlphaFold 3 outputs** | Non-commercial; "must not use ... AlphaFold 3 output to train machine learning models ... for biomolecular structure prediction similar to AlphaFold 3" | no | **Barred** as training labels or distillation targets; AF3 can only be a non-commercial judge. Ask Google whether a generative design model counts as "similar". |
| PLAbDab, PLAbDab-nano, Thera-SAbDab, AbDb, AACDB, PINDER (data) | None stated | avoid | All rights reserved by default. Ask in writing, or rebuild from the CC0 PDB. |
| AFDB-NVIDIA predicted dimers | Not stated in the subset README; AFDB-wide CC BY 4.0 likely | optional | Unverified. Confirm with EMBL-EBI. |
| NAStructuralDB | Not verified | avoid | Unknown. |
| Germinal pipeline (as a data source or teacher) | Apache-2.0 code; PyRosetta academic licence; AF3 weights optional | judge or teacher | The PyRosetta academic licence and AF3 terms bar commercial use of the pipeline. Outputs are the issue, not weights; ask counsel. |

Also in the notes (not structures): Absolut!, ASD v2, AbAgym, INDI2 and PairedAbNGS are non-commercial and stay out of any commercial weights lineage.

---

## 14. Items I could not verify, and questions for dataset owners

### 14a. Not verified (what I tried)

| # | Item | What I tried | Status |
|---|---|---|---|
| 1 | mmCIF-only size of the PDB archive | wwPDB FTP page (gives "over 1TB" for the whole archive); `/all/mmCIF/` index is cut at 2,000 files | Not obtained. Sum after download. |
| 2 | SAbDab2 full-download size | About page; no size stated; did not trigger a download | Not obtained. |
| 3 | Train and test counts of the SAbDab2 ML splits; protein-only antigen counts; the apo and holo inconsistency | Zenodo page and preprint; the README sits inside the 889 MB archive | Not obtained. |
| 4 | SAbDab2 PDB-level VHH counts in the two windows | API `antibody_type=SD-H` timed out in repeats | Instance counts only. |
| 5 | AbDb current snapshot counts and any licence file inside the zip | Page, snapshot index, 2018 paper | Counts not obtained; licence none found. |
| 6 | PLAbDab and PLAbDab-nano row counts and PDB share, re-read this session | Headers show last build 2024-08-28 and 2025-10-22; no download | Earlier numbers kept, not re-read. |
| 7 | PINDER count of antibody-containing dimers; data licence | README, FAQ, limitations, changelog, preprint | Not obtained; licence none found. |
| 8 | Route for the full 241 M AFDB v6 structure set | FTP root and `latest/` listing | Only per-proteome and Swiss-Prot archives found. |
| 9 | Licence and total size of the AFDB-NVIDIA dimer subset | README, collaborators page, news | Not stated. |
| 10 | NAStructuralDB counts and licence; IMGT/3Dstructure-DB licence | Abstract only; home page count | Not verified. |
| 11 | RFantibody weights: separate licence; RFdiffusion fine-tune cut-off; RF2 base weights licence | README, paper main text, LICENSE files | The weights are covered only by the README sentence. Supplement not read. |
| 12 | BoltzGen appendix B.1 (exact cut-off and dataset counts) | PMC XML of the preprint | Not in the XML. |
| 13 | Germinal AbMPNN and IgLM training data and weights licences | README only | Not read. |
| 14 | Proteina-Complexa NGC model card, Teddymer ID list (`teddymer_valid_ids.txt` is a 133-byte placeholder) | GitHub, NGC (302 redirect) | Not read. |
| 15 | Chimera-Bench temporal cut date | README | Not stated there. |
| 16 | SAAINT-DB counts in section 11 | Zenodo record (sizes and licence read); counts from the earlier note | Counts not re-read. |
| 17 | RCSB statistics page numbers | Firecrawl scrape of rcsb.org/stats/summary shows no figures | Used the search API instead. |

### 14b. Questions for dataset owners

1. **OPIG (SAbDab2, PLAbDab, PLAbDab-nano, Thera-SAbDab).** (a) Which licence applies to PLAbDab, PLAbDab-nano and Thera-SAbDab? (b) In the ML set, why does the preprint give 13,902 holo and 1,739 apo structures while Zenodo gives 10,280 with antigen and 5,361 without? (c) How many ML structures carry a protein-only antigen, and what are the train and test sizes per split? (d) What is the size of the full SAbDab2 download? (e) Is the weekly SAbDab2 state versioned so a paper can cite a frozen copy?
2. **Sanofi (SNAC-DB).** May the dataset be used (a) to evaluate a non-commercial academic model and (b) to train one? If training needs a licence, what are the terms for open weights?
3. **Steinegger lab and NVIDIA (Teddymer).** The Teddymer site says CC BY-NC 4.0; the Complexa repository ships a CC BY 4.0 text and commercial weights. Which applies to a third party that trains on the Teddymer clusters and releases weights?
4. **EMBL-EBI (AFDB).** Which licence covers the NVIDIA dimer sets? Is there a bulk route and a checksum list for all of v6? Is a v7 planned?
5. **PINDER maintainers (vant.ai).** What is the licence of the dataset files (index, metadata, structures)?
6. **Martin group (AbDb).** Licence of the snapshots, and counts for `abdb_20260930.zip`.
7. **UESTC (AACDB).** Licence of the data; any plan to extend past November 2023.
8. **Google DeepMind (AF3).** Does the clause on training "biomolecular structure prediction" models cover a generative antibody design model?
9. **IPD (RFantibody).** Does the MIT licence cover the weights on `files.ipd.uw.edu`? What PDB cut-off applies to the RFdiffusion fine-tune?
10. **Boltz team (BoltzGen).** What is the exact PDB cut-off and the antibody share in the training mix?
11. **wwPDB.** What is the current size of the mmCIF-only archive?

---

## Appendix A. Rerun the PDB antibody counts

Save as `ab_pdb_counts.py` and run on a node with internet (`python3 ab_pdb_counts.py .`). It needs only the Python standard library and reproduced the numbers in sections 1a and 12 exactly on 2026-10-06. It writes `ab_entries.json` (about 22 MB of metadata and sequences for 13,427 entries).

```python
#!/usr/bin/env python3
"""Count antibody and nanobody entries in the PDB with the RCSB APIs (read-only).

Run on a node with internet:  python3 ab_pdb_counts.py [out_dir]
Steps: (1) candidate ids from the RCSB search API (heavy motif OR light motif OR antibody-like name),
       (2) entity sequences from the RCSB data API (GraphQL),
       (3) a rule-based classification and a tally by window.
Python 3.8+, standard library only. About 4 minutes.
"""
import collections, json, re, sys, time, urllib.request

SEARCH = "https://search.rcsb.org/rcsbsearch/v2/query"
GRAPHQL = "https://data.rcsb.org/graphql"
HEAVY = r"C.{5,40}[WR]G.G[TAISVNM].[VLIAMS][TISVA][VI]"      # framework 4 of VH, VHH, Fab-H, scFv
LIGHT = r"C.{5,40}F[GA].G[TSAQ].[LVAM][EDTVSA][IVLM]"        # framework 4 of VL (TCR chains also match)
NAME = "rcsb_polymer_entity.rcsb_macromolecular_names_combined.name"
NAMES = ["nanobody", "VHH", "single domain antibody", "single-domain antibody", "sybody", "Fab",
         "antibody", "immunoglobulin", "scFv", "single-chain variable fragment", "Fv",
         "Fab heavy chain", "Fab light chain", "antibody heavy chain", "antibody light chain"]


def post(url, body, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    for attempt in range(3):
        try:
            return json.load(urllib.request.urlopen(req, timeout=timeout))
        except Exception:
            time.sleep(2)
    raise RuntimeError("request failed: " + url)


def motif(p):
    return {"type": "terminal", "service": "seqmotif",
            "parameters": {"value": p, "pattern_type": "regex", "sequence_type": "protein"}}


def text(attr, op, val):
    return {"type": "terminal", "service": "text", "parameters": {"attribute": attr, "operator": op, "value": val}}


def candidate_ids():
    q = {"type": "group", "logical_operator": "or",
         "nodes": [motif(HEAVY), motif(LIGHT)] + [text(NAME, "contains_phrase", n) for n in NAMES]}
    out = []
    for start in range(0, 40000, 10000):
        r = post(SEARCH, {"query": q, "return_type": "entry",
                          "request_options": {"paginate": {"start": start, "rows": 10000},
                                              "results_content_type": ["experimental"],
                                              "sort": [{"sort_by": "score", "direction": "desc"}]}})
        got = [x["identifier"] for x in r["result_set"]]
        out += got
        if len(got) < 10000:
            break
    return sorted(set(out))


GQL = """query($ids:[String!]!){ entries(entry_ids:$ids){ rcsb_id
 rcsb_accession_info{deposit_date initial_release_date}
 rcsb_entry_info{resolution_combined}
 polymer_entities{ rcsb_polymer_entity{pdbx_description}
   entity_poly{rcsb_entity_polymer_type pdbx_seq_one_letter_code_can} } } }"""


def fetch(ids):
    res = []
    for i in range(0, len(ids), 40):
        r = post(GRAPHQL, {"query": GQL, "variables": {"ids": ids[i:i + 40]}}, 60)
        res += [e for e in r["data"]["entries"] if e]
    return res


RH, RL = re.compile(HEAVY), re.compile(LIGHT)
CH1 = re.compile("PSVFPLAP|PSVYPLAP|GPSVFPL|TPPSVYPL|SVFPLAPS|ASTKGPS|AKTTAPSV|ASTKGP|VFPLAP|PPSVYPL")
FR2 = re.compile(r"W[FYGL]R[QE].{2,3}G[KQR][EQG][RC][EDQ]")           # camelid-like framework 2
TCR = re.compile(r"T[ -]?cell receptor|TCR|MHC|HLA|histocompat|beta-2-microglobulin", re.I)
NAMEAB = re.compile(r"nanobod|sybody|VHH|antibod|immunoglobulin|\bFab\b|\bFv\b|scFv|heavy chain|light chain|\bIg\b|"
                    r"\bIgG|single.domain|Fragment antigen|megabody|monobody|affibody|\bnb\b|Nb\d|\bscFab", re.I)
HELPER = re.compile(r"protein [AGL]\b|Fc fragment|Fc region|\bFc\b|chaperone|Fab-binding|nanobody-binding|anti-Fab|"
                    r"NabFab|Nb\.AT110|Fab fragment of", re.I)


def entity(e):
    p = e["entity_poly"]
    if not p or p["rcsb_entity_polymer_type"] != "Protein":
        return None
    s = p["pdbx_seq_one_letter_code_can"] or ""
    d = e["rcsb_polymer_entity"]["pdbx_description"] or ""
    t = bool(TCR.search(d))
    return dict(seq=s, n=len(s), d=d, h=bool(RH.search(s)) and not t, l=bool(RL.search(s)) and not t,
                ch1=bool(CH1.search(s)), fr2=bool(FR2.search(s)), nameab=bool(NAMEAB.search(d)))


def classify(entry):
    ents = [x for x in map(entity, entry["polymer_entities"]) if x]
    ab = [x for x in ents if x["h"] or x["l"]]
    ag = [x for x in ents if not (x["h"] or x["l"])]
    heavy = [x for x in ab if x["h"]]
    light = [x for x in ab if x["l"]]
    single = [x for x in heavy if not x["l"] and not x["ch1"] and x["n"] <= 170]
    vhh = [x for x in single if x["fr2"] or not light]
    paired = any(x["h"] and x["l"] for x in ab) or (bool(heavy) and bool(light))
    prot = [x for x in ag if x["n"] >= 50 and not HELPER.search(x["d"]) and not (x["nameab"] and x["n"] < 260)]
    return dict(ab=bool(ab), paired=paired, vhh=bool(vhh), prot_ag=bool(prot))


def tally(entries, field, since):
    c = collections.Counter()
    for en in entries:
        if since and en["rcsb_accession_info"][field][:10] < since:
            continue
        k = classify(en)
        if not k["ab"]:
            continue
        r = en["rcsb_entry_info"]["resolution_combined"]
        ok = bool(r) and min(r) <= 3.5
        c["Ig-chain entries"] += 1
        c["Ig-chain, <=3.5 A"] += ok
        c["paired H+L"] += k["paired"]
        c["VHH-like"] += k["vhh"]
        if k["prot_ag"]:
            c["Ig + protein antigen"] += 1
            c["Ig + protein antigen, <=3.5 A"] += ok
            c["paired + protein antigen"] += k["paired"]
            c["VHH-like + protein antigen"] += k["vhh"]
            c["VHH-like + protein antigen, <=3.5 A"] += (k["vhh"] and ok)
    return c


if __name__ == "__main__":
    ids = candidate_ids()
    print("candidate entries:", len(ids), flush=True)
    entries = fetch(ids)
    json.dump(entries, open((sys.argv[1] if len(sys.argv) > 1 else ".") + "/ab_entries.json", "w"))
    for label, field, since in [("all time", "deposit_date", None),
                                ("deposited >= 2024-08-22", "deposit_date", "2024-08-22"),
                                ("deposited >= 2025-01-07", "deposit_date", "2025-01-07"),
                                ("released >= 2024-08-22", "initial_release_date", "2024-08-22"),
                                ("released >= 2025-01-07", "initial_release_date", "2025-01-07")]:
        print(label, dict(tally(entries, field, since)))
```

Single RCSB queries used (POST to `https://search.rcsb.org/rcsbsearch/v2/query`):

```
total entries:      {"query":{"type":"terminal","service":"text","parameters":{"attribute":"rcsb_accession_info.initial_release_date","operator":"exists"}},"request_options":{"return_counts":true},"return_type":"entry"}
deposited >= date:  {"query":{"type":"terminal","service":"text","parameters":{"attribute":"rcsb_accession_info.deposit_date","operator":"greater_or_equal","value":"2024-08-22T00:00:00Z"}},"request_options":{"return_counts":true},"return_type":"entry"}
heavy-chain motif:  {"query":{"type":"terminal","service":"seqmotif","parameters":{"value":"C.{5,40}[WR]G.G[TAISVNM].[VLIAMS][TISVA][VI]","pattern_type":"regex","sequence_type":"protein"}},"request_options":{"return_counts":true},"return_type":"entry"}
```

SAbDab2 API counts (GET, no key): `https://sabdab.opig.stats.ox.ac.uk/api/pdb?limit=1&deposited_after=2024-08-22&antigen_type=PROTEIN&resolution=3.5` returns `total`. Other filters seen in the front end: `antibody_type` (FV, FAB, FAB+FC, SD-H, SD-L, VNAR), `released_after`, `deposited_before`, `released_before`. Combining `antibody_type` with a date filter at PDB level timed out.

---

## Appendix B. Resources used and tool problems

- Firecrawl: 37 credits for scrape and search calls (23 scrapes at 1 credit and 7 searches at 2 credits; the tool reported `creditsUsed` for each). I also made 12 research-tool calls (10 `read_paper`, 2 `search_papers`); they did not report credits, and 8 of the 10 `read_paper` calls returned no passages (the paper index lacks these preprints).
- Composio remote bash (a separate network): about 70 small calls to RCSB search and data APIs, the SAbDab2 API, Zenodo and GitHub APIs, Hugging Face model metadata, Europe PMC full text, EMBL-EBI FTP directory listings and a few licence and README files. Nothing was saved to the repository. I read three small tables in full (Thera-SAbDab CSV, 636 KB; the Complexa PDB id list, 229 KB; per-entry sequences for 13,427 PDB entries from the RCSB data API) to count rows and dates. I did not download any dataset, structure archive or weights.
- Tool problems: (1) `huggingface.co/api/models/boltzgen/boltzgen1_diverse` and sibling repos returned "Invalid username or password" (those names are checkpoint labels, not repositories); the real repository `boltzgen/boltzgen-1` worked. (2) The SAbDab2 API timed out for PDB-level `antibody_type` filters. (3) `pinderdata.org` redirects to the GitHub page; `pinderdata.org/2024-02/` returns 404 for a browser listing. (4) NGC pages (Proteina-Complexa weights) answer 302 or 401 from the sandbox. (5) Europe PMC full text for the Chai-1 preprint returned 500. (6) Firecrawl fetched the RCSB search API without trouble (single count queries as GET URLs). (7) The research tools could not read the RFantibody, Chai-1, PINDER and SAbDab2 preprints.
