## Data {#sec_data}

The base model is trained on protein structures. Source bytes arrive in quarantine. A source enters curation only after the admission check D0 passes. Curation then removes duplicate structures, numbers the antibody domains, applies structural quality control, annotates contacts, assigns each record to four leakage groups, applies the temporal holdout, freezes the splits and packs shards.

{{IMG:fig_state}}

### Sources and licences {#sec_data_sources}

Each dataset has one of six roles. Pretraining sets are unsupervised corpora. Supervised sets serve later tasks. Calibration sets fix a threshold that a gate reads. Benchmarks are held out from training by construction. Panels supply off-target or self background. References are term lists, annotation tables and contracts. Every training role serves a model trained from scratch, and no released weights are loaded.

The sources of the base-model corpus are structures: experimental ones from the Protein Data Bank (PDB) [@berman2000protein], AlphaFold models [@varadi2022alphafold], and synthetic dimers built from them. The Teddymer dimers come from splitting AlphaFold DB monomers at the domain boundaries of the TED annotation [@lau2024ted] and clustering the pairs with Foldseek [@didi2026scaling]. {{REF:tab_204_cycle1}} lists the sources.

| Source | Content and count | Reported licence |
|---|---|---|
| PDB | Dated mmCIF snapshot of 2026-05-28; first biological assembly of each entry | CC0 1.0 |
| AlphaFold DB, release v6 of 2025-09-15 | 241,070,489 structures | CC BY 4.0 |
| AlphaFold DB, Foldseek-clustered subset | About 3 M cluster representatives; about 550 k after the pLDDT, length and coil filters; about 350 k after the β-sheet filter | CC BY 4.0 |
| TED domain assignments | Domain boundaries of AlphaFold DB models | CC BY 4.0 |
| Teddymer synthetic dimers | 3,556,223 clusters before the quality filter; 510,454 representatives after interface length above 10, interface pAE below 10 and interface pLDDT above 70 [@didi2026scaling] | CC BY-NC 4.0 |
| PDB multimers, filtered | 45,856 structures after all filters [@didi2026scaling] | CC0 1.0 |

::: {custom-style="Table Caption"}
{{TAB:tab_204_cycle1}} Sources of the base-model corpus. Counts are numbers of structures, clusters or representatives as reported by each source or by [@didi2026scaling]. The licence is the one stated by the source.
:::

**Base-model corpus.** The corpus is drawn from the sources of {{REF:tab_204_cycle1}} through a filter ladder that the corpus manifest records. The temporal cut-off $T^\ast$ applies to PDB entries by deposition date, and AlphaFold models and TED assignments carry no PDB deposition date. The code package also contains a generator of synthetic complexes that passes through the same reader and carries no biological content. Each complex is a seeded random walk of C-alpha positions with a step of 0.7 Å per axis. Atoms scatter 0.15 Å about the C-alpha, 8 percent of the other atom slots are masked, and categories are drawn at random from 0 to 20.

The antibody-specific datasets of the full system are SAbDab [@dunbar2014sabdab], SNAC-DB [@gupta2026mlready], Chimera-Bench [@ahmed2026chimerabench], FoldBench [@xu2025benchmarking], the Observed Antibody Space [@olsen2022observed], IMGT/GENE-DB, CoV-AbDab, Thera-SAbDab, PLAbDab, SKEMPI 2.0, the polyspecificity reagent corpus [@harvey2022silico] and Absolut! [@robert2022unconstrained]. Supplementary Section S2 gives their counts, versions, roles and licence classes, together with the cut-off dates of published systems.

Licences were read from the release page of each source on 5 and 6 October 2026. Terms attach to the dataset and not to the article that describes it, so an article under CC BY does not make its dataset CC BY. The AGPL-3.0 licence of the code grants nothing on a dataset. Sources under CC0 1.0 or CC BY 4.0 are admitted with attribution. They are the PDB, AlphaFold DB, TED, SAbDab, OAS, IMGT/GENE-DB, UniProt and its reference proteomes, Human Protein Atlas v25.1, SKEMPI 2.0, CoV-AbDab and the polyspecificity reagent corpus. OAS gathers data from many studies, and the terms of each study apply.

Four classes are excluded from the training lineage of weights that may be released. Non-commercial terms apply to Teddymer, Absolut! data, ASD v2, AbAgym, INDI2, PairedAbNGS, AbNatiV and NanoMelt. No-derivative or share-alike terms apply to SURFY, UniCarbKB, OMA, OpenCell images and the Adaptyv competition data. SNAC-DB reserves training to its authors. Custom or paid terms apply to GDPa1, PDBbind, NetMHCIIpan 4.3k and the IgFold OAS models. Sources with no stated licence serve as references or evaluation material until written terms exist. They are AB-Bind, Mason 2021, the Absolut! repository, TEMPRO, the Jain supplement, PLAbDab, PLAbDab-nano, Thera-SAbDab, cAb-Rep and FoldBench (whose article carries CC BY-NC-ND terms).

Training data for weights that may be released must lie under CC BY 4.0, CC0, MIT, Apache 2.0 or public-domain terms. Before a source is used, its licence is reviewed for the object and for the action (training, evaluation or redistribution). The review ends in one of three outcomes (allow, restrict or blocked) and is valid only with the digest of the governing terms. Every weight file carries a lineage record with its datasets, their licences and their file hashes.

### Curation, quality control and deduplication {#sec_data_qc}

For each dataset, record its release, retrieval date, licence terms, inclusion criteria, deduplication rule and retained counts by split. Distinguish counts reported by the source from counts obtained after acquisition and filtering. For deduplication, the input count equals the retained count plus the number of duplicate exclusions.

D0 halts curation of the source on a checksum or schema failure, on a licence decision that does not permit the action, on a count that does not conserve, on a substituted snapshot and on a derivation that disagrees with its filter. Changed upstream bytes produce a new digest and stop D0.

Quality control decides whether a record may enter a contact annotation, a mask or a pretraining example. The rules are fixed before use and bound to a content digest. Records are kept at a resolution of 4.0 Å or better when they serve as supervised or benchmark rows or enter the contact annotation of PDB records. Geometry used only for pretraining is recorded separately. The R-free value is recorded and not gated. Atoms enter the 4.5 Å contact set only above an occupancy of 0.50, in all sources. Among alternate locations the one with the highest occupancy is kept.

Missing density that touches the interface rejects a supervised or benchmark row. In pretraining-only rows, where no interface is read, the gap is modelled. A missing CDR residue rejects the record in every source. All antibody records are numbered with the IMGT scheme, and a numbering failure rejects the record, is counted and keeps the invocation.

The numbering of record comes from ANARCII, version 2.0.8 [@greenshieldswatson2026anarcii]. ANARCI [@dunbar2016anarci] with HMMER runs as an independent cross-check with its own record. A record whose cross-check alignment has a bit score below 100 is rejected and counted, and a difference between the two position maps is stored as a discrepancy. {{SEC:sec_immunoglobulin}} describes the numbering record. Each rejection raises a manifest counter and creates a discrepancy record, and the accepted count enters the conservation check.

Contact annotation applies a 4.5 Å atom-to-atom rule between antibody and antigen atoms whose occupancy passes the gate. It emits a contact-set bitmap per antigen and a rectangular antibody-to-epitope contact matrix. The bitmap seeds the A3 leakage axis below, and the matrix seeds the contact loss of the full system.

**Cross-source deduplication.** Several structural sources are views of the PDB and may share depositions: SAbDab, SAbDab-nano, SNAC-DB, AbDb, AACDB, Chimera-Bench, FoldBench, the Smorodina panel and the Hitawala–Gray benchmark. Deduplication runs before clustering, so that one deposition receives one set of group identifiers. A structure-derived record is reduced to the key

$$
k = \mathrm{SHA256}\big(\mathit{pdb}\,\|\,\mathit{asm}\,\|\,\mathit{Ab}\,\|\,\mathit{Ag}\big),
$$

where $\mathit{pdb}$ is the entry identifier, $\mathit{asm}$ the biological-assembly identifier, and $\mathit{Ab}$ and $\mathit{Ag}$ the sorted author chain identifiers of the antibody and antigen chains. The key is computed on the biological assembly of the admitted PDB snapshot and never on the identifier of a source. Chain identifiers are normalised to the snapshot, so a renaming by a curator does not change the key. A record without a structure is keyed on the SHA-256 of its numbered VH and VL sequence pair.

Two orders resolve a shared key. Annotation precedence decides which source supplies the record: SNAC-DB, then SAbDab and SAbDab-nano, then AbDb, then AACDB, then the raw PDB snapshot. SNAC-DB leads because its assembly-based curation resolves multi-chain epitopes. It reports multi-chain antigens in 33.5 percent of its complexes against 15.3 percent in its SAbDab comparison [@gupta2026mlready]. Its records serve for training only where its terms permit that use.

Partition precedence decides which split a shared key lands in, and it overrides annotation precedence. The order is benchmark and temporal holdout first, then calibration, then training. A key claimed by any admitted benchmark is removed from every training and pretraining manifest and from the calibration designs. Each realised manifest lists, for every other source, the shared keys before precedence and those removed by it, with the query that produced them. D0 requires zero benchmark overlap with training after precedence.

### Leakage axes, temporal holdout and split freezing {#sec_data_leakage}

Leakage means that information about a test record reaches training by a route that the split does not cut. The design uses four axes: antigen sequence (A1), antigen structure (A2), the set of antigen residues in contact with the antibody (A3) and the CDR-H3 sequence (A4). Whole-Fv identity is left out because conserved frameworks dominate that comparison while the antigen-contacting loops may still differ. {{REF:tab_204_axes}} gives the rule and threshold of each axis.

| Axis | Object | Rule | Threshold |
|---|---|---|---|
| A1 | Antigen sequence | MMseqs2 clustering [@steinegger2018clustering] | Identity at least 40 percent, coverage at least 80 percent |
| A2 | Antigen structure | Foldseek clustering [@vankempen2024fast] | TM-score at least 0.50, coverage at least 80 percent |
| A3 | Epitope residue set | Jaccard index over mapped antigen residues within 4.5 Å of the antibody, single-linkage | Jaccard index at least 0.30 |
| A4 | CDR-H3 | MMseqs2 clustering over IMGT positions 105 to 117, single-linkage | Identity at least 80 percent, coverage at least 80 percent |

::: {custom-style="Table Caption"}
{{TAB:tab_204_axes}} Leakage axes: clustering rule and threshold. Identity and coverage are in percent; the Jaccard index and the TM-score are dimensionless.
:::

A3 uses the Jaccard index of epitope residue sets after mapping them into a shared antigen residue coordinate system, with contacts defined at 4.5 Å, a threshold of 0.30 and single-linkage clustering. The Jaccard index of two epitopes is the size of the intersection of their residue sets divided by the size of the union. An A3 comparison is defined only when that mapping specifies antigen equivalence, reference alignment, insertion handling, unmapped residues and multichain correspondence. A split cannot be declared A3-disjoint where a required comparison is undefined. The value 0.30 is a setting chosen for discontinuous epitopes. Chimera-Bench groups only identical residue sets, which is a Jaccard index of 1 [@ahmed2026chimerabench]. The clustering commands for A1, A2 and A4 are:

```bash
# A1, antigen sequence
mmseqs easy-cluster antigens.fasta clust/ag_seq tmp/ag_seq \
  --min-seq-id 0.40 -c 0.80 --cov-mode 0 --cluster-mode 0
# A2, antigen structure
foldseek easy-cluster antigen_pdbs/ clust/ag_str tmp/ag_str \
  --alignment-type 1 --tmscore-threshold 0.50 -c 0.80 -e 0.001
# A4, CDR-H3 extracted at IMGT 105-117
mmseqs easy-cluster cdrh3.fasta clust/h3 tmp/h3 \
  --min-seq-id 0.80 -c 0.80 --cov-mode 1 --cluster-mode 1
```

Coverage mode 0 measures coverage against the longer sequence of a pair, and mode 1 against the target. Cluster mode 1 joins sequences through transitive links, which is single-linkage clustering, whereas mode 0 is a greedy set cover.

Each curated record carries four labels, $(g_{A1}, g_{A2}, g_{A3}, g_{A4})$. Two records are joined if they share a label on any axis, and the split operates over the connected components of that union graph. A component is therefore never divided between test and training, and one very large component would reduce the material available for holding out.

A committed split must satisfy a disjointness predicate between a test partition $T$ and the union $C$ of training, pretraining and calibration partitions. Four conditions each hold under a deterministic pass over the frozen split. Every record of $T$ was deposited on or after the cut-off $T^\ast$. No pair across $T$ and $C$ exceeds the A1 identity threshold on antigen sequence or the A4 threshold on CDR-H3. No pair exceeds the A2 TM-score threshold. No pair with a defined A3 comparison exceeds the A3 Jaccard threshold, and no required A3 comparison is undefined.

The conditions are conjunctive because each alone misses a route. Identity misses remote structural homologues. Structure misses high-identity sequences with unsolved structures. A date misses re-deposition of older entities.

Three further channels pass all four conditions. Splits by sequence or metadata similarity let pairs with similar interface structure cross the split [@bushuiev2024revealing]. A test record can sit in the pretraining corpus of an encoder that the model uses [@hermann2024beware]. Lineages, epitope families, assay plates, campaigns and retrieval databases couple records in groups, and leakage-reduced splitting can be posed as an optimisation problem [@joeres2025data]. The design therefore adds interface-structure clustering and a record of pretraining provenance for every checkpoint. The base model loads no outside weights, so the second channel does not arise there. A claim that a model has not memorised its answer needs a prospective cohort collected after the model is frozen. Metadata checks are a necessary floor and give no guarantee.

**Temporal holdout.** The corpus-wide cut-off is $T^\ast = $ 2025-01-01 by PDB initial deposition date. A record deposited on or after $T^\ast$ belongs to the temporal holdout. It is excluded from every training, pretraining and calibration manifest, whichever source supplied it. Each record stores a temporal label and a component label, and a record in the holdout removes its whole A1 to A4 component from training. This is the protocol of the full system. The support code of the base model applies the temporal rule and two local checks, whole-chain identity and similarity of C-alpha distance histograms, and drops the leaking test record instead (Supplementary Section S4). The date is later than the last deposit in the released training list of Proteina-Complexa, 2024-08-02 [@didi2026scaling], so it controls overlap with the disclosed training set of that system and supports no other claim. SNAC-DB builds its public benchmark from PDB deposits of the preceding year, up to 31 March 2025, and lists the training cut-off dates of the models it evaluates [@gupta2026mlready]. Chimera-Bench and FoldBench keep their own date rules.

**Split freezing.** The frozen split file stores, for each record, its split, its temporal label and its four component labels. It also stores six named evaluation splits, each with its parent source and its disjointness condition: `pairing-eval-donor-disjoint` (gate F-PAIR), `tts-holdout-12ag` (F-TTS), `jepa-consequence-stream` (F-J7), `chi-ref-holdout` (F-CHI), `imgt-heldout-independent` (F-IMGT) and `glycan-contact-heldout` (F-GLY). The pairing split also carries donor identifiers, so that no donor stands on both sides. The split file is committed and hashed before training, and its digest is recorded with every run, so the exact membership of each split can be reproduced and audited.

### Shard format and sampling {#sec_data_shards}

The packer of the full system writes a deterministic sample index with one row per sample. The row holds the sample identifier, the source-record digest, the split, the length bucket, the MSA-depth bucket, the format and coordinate profiles, the digest of the state schema, the shard identifier, the member offset and the payload hash. The payload stores full padded arrays and the three masks of {{SEC:sec_state}}. The loader assigns samples disjointly to ranks and workers, keeps a bounded shuffle buffer with a recorded generator state, conserves sample counts at epoch boundaries and restarts from a saved sampler state.

A base-model shard is an uncompressed NPZ archive of ragged complexes concatenated along the residue axis. Let $N$ be the total number of residues in the shard and $C$ the number of complexes. The arrays are `atom37` (float32, $N\times37\times3$, in Å), `atom_mask` (bool, $N\times37$), `aatype` (int8, $N$, categories 0 to 20), `chain` (int16, $N$), `residx` (int32, $N$), `offsets` (int64, $C+1$, the row range of each complex) and `complex_id` (Unicode, $C$). The C-alpha sits at slot 1 of the 37 atom slots. A JSON manifest of schema 1, in ångström units, lists the file name and the SHA-256 of every shard. The reader converts nothing: shards and manifests stay in ångströms, and the model multiplies the centred coordinates by 0.1 at its entry ({{SEC:sec_state}}). The format costs 488 bytes per residue (444 for coordinates, 37 for the mask and 7 for the three index fields), so ten million residues take 4.88 GB.

The reader refuses a manifest if a shard is missing, lies outside the manifest directory or has a different SHA-256, or if any array has the wrong type or shape. It also refuses non-finite coordinates, categories outside 0 to 20, offsets that do not start at zero or do not increase strictly, a residue without a C-alpha, a repeated pair of chain and residue index within a complex, and a repeated complex identifier. It reads every shard into memory once per rank, so a random draw never rereads a file, and the host memory needed is the shard bytes multiplied by the number of ranks plus the model and optimiser state (Supplementary Section S5).

Complexes fall into three disjoint length buckets: up to 300, 301 to 400 and 401 to 500 residues. Each bucket is padded to its upper limit, and masks exclude the padding. The global batch is 48 complexes in every update. The product of microbatch, accumulation steps and ranks gives 48 in each bucket: $8\times3\times2$ for 300, $6\times4\times2$ for 400 and $4\times6\times2$ for 500. In each update the sampler draws a bucket uniformly at random, unless a smoke schedule forces one, and then draws 48 complexes from it with replacement. The draw is seeded by the run identifier and the update index through the first 32 bits of a SHA-256 hash, so a resumed run repeats the same draws. Both ranks use one bucket per update and take separate slices of the 48 draws. A complex longer than 500 residues falls in no bucket and is never drawn, because the reference configuration applies no crop. {{SEC:sec_training}} describes the procedure that consumes these batches.
