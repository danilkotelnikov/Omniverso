# Immunoglobulin Contract and Nanobody Constraints

Omniverso numbers immunoglobulin domains under a canonical scheme, records amino-
acid reference similarity, selects format-specific scaffold profiles, and constrains
cysteine placement and VH/VL pairing. These fields are structural and bioinformatic
contracts. Exact immune-lineage fields use observed nucleotide evidence;
protein-only records carry amino-acid reference similarity.

## 1. Canonical numbering record

Each domain retains three coordinate systems:

| Field | Purpose |
|---|---|
| `raw_sequence_index` | zero-based tensor offset in the submitted sequence |
| `anarci_position` | raw ANARCI tuple `(base, insertion_letter)` and scheme |
| `imgt_position` | canonical project label with decimal insertion rank |

The raw ANARCI output is retained. Normalisation appends an additional field and
stores the converter version. ANARCI supplies the numbering and receptor-domain
classification method used here. Its species HMM assignment has endpoint type
`model_species_assignment`; biological species provenance comes from the sample
record.
[Dunbar and Deane, full text](../../literature/full-text/PMC4708101.xml)

### 1.1 CDR3 insertion allocation

For additional CDR3 positions between IMGT 111 and 112, the project normalisation
contract uses the allocation sequence

$$
112.1,\ 111.1,\ 112.2,\ 111.2,\ldots,
112.r,\ 111.r.
$$

The allocation rank is

$$
\operatorname{alloc}(112.r)=2r-1,
\qquad
\operatorname{alloc}(111.r)=2r.
$$

The physical sequence order is different from the allocation order:

$$
\cdots,111,111.1,111.2,\ldots,112.2,112.1,112,113,\cdots.
$$

The rule prevents a lexical sort from reversing the right-hand insertions.

### 1.2 Deterministic letter-decimal map

Let $r(A)=1,r(B)=2,\ldots,r(Z)=26,r(AA)=27,\ldots$ under spreadsheet-style
bijective base-26 letters. The converter uses

$$
(112,L)\longleftrightarrow112.r(L),
\qquad
(111,L)\longleftrightarrow111.r(L).
$$

Examples are:

| ANARCI tuple | Project label | Allocation rank | Sequence-sort region |
|---|---:|---:|---|
| `(112, A)` | `112.1` | 1 | immediately before 112 |
| `(111, A)` | `111.1` | 2 | immediately after 111 |
| `(112, B)` | `112.2` | 3 | before 112.1 |
| `(111, B)` | `111.2` | 4 | after 111.1 |

Unknown insertion syntax returns `numbering_unavailable`; the parser accepts the
registered syntax roster. A round-trip test must satisfy

$$
\operatorname{decode}(\operatorname{encode}(p))=p
$$

for every observed ANARCI position and for synthetic insertion ranks through the
maximum supported length.

> [!example] A four-residue extension
> Four added residues receive labels in allocation order
> `112.1`, `111.1`, `112.2`, `111.2`. When the complete sequence is written from the
> N- to C-terminus, the central segment is
> `111, 111.1, 111.2, 112.2, 112.1, 112`.

### 1.3 F-IMGT: independent numbering audit

F-IMGT evaluates at least 600 independently annotated solved domains spanning VH,
VL, VHH, and documented insertion and boundary cases. A domain succeeds when its
whole normalised position map, region map, and conserved anchors agree with the
reference. Acceptance requires the one-sided 95% exact-binomial lower limit on
whole-domain agreement to reach $0.995$, with zero disagreements outside documented
insertion or boundary conventions and zero out-of-frame mask indices. Its permitted
consumers are every residue-indexed hard constraint and edit mask.

## 2. Region masks

Under the project IMGT profile, the standard regions are

| Region | Positions |
|---|---|
| FR1 | 1–26 |
| CDR1 | 27–38 |
| FR2 | 39–55 |
| CDR2 | 56–65 |
| FR3 | 66–104 |
| CDR3 | 105–117, including normalised insertions |
| FR4 | 118–128 |

Every edit mask in [[Engine/05 Maturation and Modification]] is built from canonical
position labels and chain identifiers. The active mask $m_{\mathrm{res}}$ selects
assembled residues, the transported mask $e_{\mathrm{res}}$ selects coordinate and
latent rows, and the sequence-design mask $d_{\mathrm{res}}$ selects mutable
identities. A sequence with incomplete numbering carries
`edit_profile_unavailable` for profiles that reference the missing positions.

## 3. Amino-acid reference assignment

For an amino-acid input, IgBLAST may compare the sequence with translated germline
references. Omniverso stores

$$
g^*=\operatorname*{arg\,max}_{g\in\mathcal G_{V,\mathrm{translated}}}
\operatorname{AlignScore}(s,g)
$$

and the aligned identity

$$
H_{\mathrm{V,aa}}=
\frac{\sum_{i\in\mathcal A_V}\mathbb 1[s_i=g_i^*]}
{|\mathcal A_V|},
$$

where $\mathcal A_V$ is the set of aligned V-region amino-acid positions under the
declared gap policy. The result type is `nearest_translated_V_reference`.

Original nucleotide allele, D/J junction, codon, somatic-hypermutation path, and
clonal-lineage fields have input type `observed_nucleotide_sequence`. Protein-
only analysis emits the displayed nearest translated V reference. The IgBLAST
primary source supplies the algorithmic context for immunoglobulin sequence
analysis; Omniverso narrows protein-only output to the nearest translated V
reference.
[Ye et al., full text](../../literature/full-text/PMC3692102.xml)

### 3.1 Reference-reversion terminology

An edit toward $g^*$ is `aa_reference_reversion`. `germline_allele_reversion` is
reserved for a nucleotide-resolved assignment with allele and junction provenance.
Both edits remain hypotheses until binding mode, affinity, and developability are
re-evaluated on the complete variant.

## 4. Canonical conformational classes

Canonical-loop assignment is a separate optional field:

$$
\operatorname{canonical\_class}(\mathrm{CDR})
=f(\text{length},\text{key residues},\text{backbone geometry}).
$$

Classifier admission requires a primary class definition, a versioned classifier, and
a validation set.

### 4.1 F-CAN: canonical-class status

A production statistic activates after the primary class catalogue, owner record,
assignment implementation, and reference set are versioned. The future permitted
consumers are canonical-class diagnostics and explicitly registered stratification.

## 5. Scaffold profiles

A scaffold profile is a versioned, construct-scoped record:

```text
scaffold_profile_id
format: VHH | VH | VL | paired_Fv
source_construct_scope
required_positions: {IMGT position -> allowed residues}
protected_positions
allowed_cdr3_length_support
disulfide_topology
free_cysteine_mode
framework_reference_set
assembly_requirements
```

The generative and editing engines consume the profile identifier and exact allowed
sets. A VHH profile may protect former VH-VL-interface positions or specify an
interloop disulfide when the profile's primary source and construct scope are
available. The chain label `VHH` selects a format; the registered scaffold profile
supplies residue and topology constraints.

The current source bundle contains a review of nanobody biology. Operational
substitution profiles require their own primary scaffold experiments and construct
definitions; the review serves as navigation.
[Muyldermans, review full text](../../literature/full-text/PMC6985073.xml)

### 5.1 F-VHH: scaffold profile conformance

F-VHH runs exact enumeration over the whole exported panel against the source-
bound scaffold profile. Acceptance requires conformance fraction $1.000$ across
every declared IMGT-indexed residue and topology constraint. Its permitted consumer
is VHH export under that profile.

## 6. CDR3 length prior

For format $p$, chain $c$, and analysis stratum $r$, the prior is estimated from an
admitted repertoire manifest:

$$
P(L_{\mathrm{CDR3}}=\ell\mid p,c,r)=
\frac{n_{pcr\ell}+\alpha_0}
{\sum_{j\in\mathcal L_{pcr}}n_{pcrj}+\alpha_0|\mathcal L_{pcr}|}.
$$

$\mathcal L_{pcr}$ is the observed and policy-approved length support. The manifest
stores organism, tissue, disease status, productive-sequence filters, clonotype
deduplication, sequencing technology, chain type, and split. Counts are computed
after clonotype weighting, giving each registered clonotype its declared weight
independently of raw read expansion.

A numeric length prior activates with its repertoire files and computed count table.
A hand-written range has endpoint type `engineering_length_bound`.

> [!example] Smoothed length probability
> If admitted VHH counts for lengths 12, 13, and 14 are $(20,50,30)$ and
> $\alpha_0=1$, then the smoothed probabilities are
> $(21,51,31)/103\approx(0.204,0.495,0.301)$. These numbers describe only that
> manifest and stratum.

## 7. Cysteine ledger

Every decoded molecule has a residue-level cysteine table:

| Field | Meaning |
|---|---|
| `position` | chain and canonical IMGT position |
| `role` | canonical disulfide, profile disulfide, conjugation handle, unresolved, or free |
| `partner` | paired cysteine position when a disulfide is assigned |
| `geometry` | sulphur distance and local geometry when structure exists |
| `source` | parent, generated, or introduced edit |
| `status` | pass, fail, unavailable, or diagnostic_only |

The profile declares one of two free-cysteine modes:

- `FREE_CYS_PROHIBITED`: every non-profile cysteine fails admission;
- `CONJUGATION_HANDLE`: one or more named positions are reserved for a specified
  chemistry, while all other unpaired cysteines fail.

`CONJUGATION_HANDLE` requires solvent-accessibility, disulfide-scrambling, occupancy,
product-heterogeneity, and retained-function assays for the assembled construct. A
free cysteine is therefore a controlled manufacturing feature only within that mode.

### 7.1 Cysteine-ledger implementation check

The check reads cysteine count, allowed positions, disulfide pairing, geometry,
unresolved sulphur atoms, and introduced cysteines. The assay arm for conjugation
handles belongs to the exact scaffold and conjugation chemistry carried by the
record.

## 8. VH/VL pairing

For paired formats, the record includes chain identity, paired sequence provenance,
interface pose, and a pairing-likeness score. ImmunoMatch may provide

$$
S_{\mathrm{pair}}(VH,VL)\in\mathbb R,
$$

which is typed as `pairing_likeness`. It estimates similarity to the training notion
of paired chains. Physical association, chain pairing in a multi-chain expression
system, and functional binding retain separate assembled-product endpoints. The
stored primary original supports the method within its source scope.
[ImmunoMatch full text](../../literature/full-text/immunomatch-vh-vl-pairing.md)

Paired-Fv admission also requires an assembled-interface pose check, clash and
buried unsatisfied-polar analysis, and, where relevant, experimental chain-pairing
or product purity. A single-chain construct uses an additional linker and domain-
orientation profile.

### 8.1 F-PAIR: paired-format status

F-PAIR evaluates cognate-versus-shuffled discrimination and agreement between
pairing-likeness and assembled-interface evidence once the sources, assets, split
manifests, and referral path are registered. The permitted consumer is de novo
paired-Fv or scFv admission. Editing may retain a declared pre-existing chain
register.

## 9. Admission predicate

For candidate $X$ and profile $p$, define

$$
\operatorname{IgPass}(X;p)=
N(X)\land R(X;p)\land L(X;p)\land C(X;p)\land A(X;p),
$$

where $N$ is numbering completeness, $R$ reference/scaffold compliance, $L$ CDR3
length support, $C$ cysteine topology, and $A$ assembled-format checks. The Boolean
is computed only when every required component is available.

Component statuses are:

| Status | Meaning | Boolean conversion |
|---|---|---|
| `pass` | required check ran and passed | true |
| `fail` | required check ran and failed | false |
| `unavailable` | required data, source, or implementation missing | null; export consumer inactive |
| `not_applicable` | profile excludes the check | removed from conjunction |
| `diagnostic_only` | descriptive result | removed from conjunction and visibly labelled |

The typing maps an absent scaffold profile or chain-pairing assay to a null Boolean
and an inactive export consumer.

### 9.1 Availability ledger

| Gate or field | Current status | Activation package |
|---|---|---|
| `canonical_class`, F-CAN | `blocked_source_incomplete` | primary class catalogue, owner record, classifier, reference set |
| scaffold substitution profile, F-VHH | `blocked_no_implementation` | source-bound profile and qualified exact checker |
| de novo paired-format score, F-PAIR | `source_unavailable` | two-signal sources and assets, split manifests, referral path |

## 10. Emitted record

Each candidate emits:

- raw sequence indices, raw ANARCI positions, normalised IMGT positions, and converter
  version;
- numbering coverage, warnings, and species-HMM output labelled as a model result;
- nearest translated V reference, alignment policy, identity, and reference release;
- nucleotide allele/VDJ/lineage fields only when observed nucleotide evidence exists;
- scaffold profile and CDR3-prior manifest identifiers;
- cysteine ledger and free-cysteine mode;
- pairing-likeness, interface-pose, and assembled-format fields where applicable; and
- component statuses and final admission status.

## 11. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| numbering and domain classification | [1] | ANARCI method and output context | stored official IMGT numbering snapshot and exhaustive parser conformance tests |
| immunoglobulin sequence analysis | [2] | nearest translated V-reference analysis for protein input | observed nucleotide input for allele, junction, and lineage fields |
| VH/VL pairing model | [3] | source-scoped pairing-likeness method | physical and expression-level pairing validation |
| nanobody overview | [4] | review navigation only | primary scaffold-specific substitution and disulfide studies |
| repertoire CDR3 length prior | project definition | manifest-bound smoothed estimator | admitted repertoire sequences and computed count tables |
| canonical CDR classes | project status definition | `unavailable_source_and_classifier` field | primary class definitions and validated implementation |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-IMGT independent numbering audit
- F-CAN canonical-class status
- F-VHH scaffold profile conformance
- F-PAIR paired-format status


## References

1. J D, CM D. ANARCI: antigen receptor numbering and receptor classification. Bioinformatics (Oxford, England). 2016. doi:10.1093/bioinformatics/btv552 PMC4708101 Local corpus: [PMC4708101.xml](../../literature/full-text/PMC4708101.xml).

2. J Y, N M, TL M, JM O. IgBLAST: an immunoglobulin variable domain sequence analysis tool. Nucleic acids research. 2013. doi:10.1093/nar/gkt382 PMC3692102 Local corpus: [PMC3692102.xml](../../literature/full-text/PMC3692102.xml).

3. Guo D, Dunn-Walters DK, Fraternali F, Ng JCF. ImmunoMatch learns and predicts cognate pairing of heavy and light immunoglobulin chains. Nature Methods. 2026. doi:10.1038/s41592-025-02913-x Local corpus: [immunomatch-vh-vl-pairing.md](../../literature/full-text/immunomatch-vh-vl-pairing.md).

4. I J, S M. The Therapeutic Potential of Nanobodies. BioDrugs : clinical immunotherapeutics, biopharmaceuticals and gene therapy. 2020. doi:10.1007/s40259-019-00392-z PMC6985073 Local corpus: [PMC6985073.xml](../../literature/full-text/PMC6985073.xml).

