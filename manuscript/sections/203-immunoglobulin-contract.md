## Immunoglobulin contract {#sec_immunoglobulin}

The immunoglobulin contract is the set of rules that the full system applies to every antibody or nanobody that it reads or generates. The base model trains on an unconditional task and does not number, mask or admit residues by these rules.

### Numbering, regions and the CDR3 prior {#sec_immunoglobulin_numbering}

**Numbering record.** Every variable domain keeps three coordinate systems. The raw index is the zero-based offset of a residue in the submitted sequence. The tool position is the pair (base number, insertion letter) that the numbering tool returns. The IMGT label is the canonical site name, with insertions written as decimal ranks. The raw index shifts with every insertion, whereas an IMGT label names the same site in every domain. The tool output is kept, and normalisation appends a field and the converter version.

**Numbering tools.** The numbering of record comes from ANARCII, version 2.0.8 [@greenshieldswatson2026anarcii]. ANARCI [@dunbar2016anarci] with HMMER runs as an independent cross-check and keeps its own record. We set the independent ANARCI/HMMER cross-check threshold to a bit score of 100. The cross-check does not replace the numbering of record, and a difference between the two position maps is stored as a discrepancy. The IMGT scheme [@lefranc2003imgt] annotates 128 positions [@dunbar2016anarci]. Curation rejects and counts every record that cannot be numbered ({{SEC:sec_data_qc}}). The supplied support code (Supplementary Section S4) calls ANARCI with the package defaults to read CDR ranges, and it applies neither ANARCII nor the bit-score rule.

**Insertions.** The third CDR holds 13 positions, 105 to 117, in the basic scheme. A longer loop receives extra positions between 111 and 112, created in the order 112.1, 111.1, 112.2, 111.2 and so on. The numbering output writes them as letters, such as (112, A). The converter reads a letter as a spreadsheet-style rank (A is 1, Z is 26, AA is 27), so (112, A) becomes 112.1 and (111, B) becomes 111.2. The allocation rank, the order of creation, is

$$
\operatorname{alloc}(112.r)=2r-1,\qquad \operatorname{alloc}(111.r)=2r .
$$

Four extra residues read 111, 111.1, 111.2, 112.2, 112.1, 112 from the N terminus. Creation order differs from chain order, so records are sorted by chain order; a lexical sort would reverse the right-hand labels. An insertion syntax outside the registered roster returns `numbering_unavailable`, and a round-trip test requires that decoding an encoded position returns the position.

**Numbering audit.** Gate F-IMGT audits the numbering caller on at least 600 independently annotated solved domains (VH, VL, VHH and documented insertion cases). A domain passes when its position map, region map and conserved anchors all agree with the reference. Acceptance needs a one-sided 95 percent exact-binomial lower limit of 0.995 on the pass fraction, no disagreement outside the documented conventions, and no mask index outside the numbered domain. With 600 domains the lower limit is $0.05^{1/600}=0.99502$ when all pass and 0.9921 with one failure, so a single failure fails the gate at that size. The thresholds are engineering settings.

**Reference identity.** For a protein sequence, IgBLAST [@ye2013igblast] aligns the V region to translated germline references. The record stores the best reference and the aligned identity, which is the fraction of aligned V-region positions where the two residues match, under the declared gap policy. The result is typed `nearest_translated_V_reference`. An edit toward that reference is named `aa_reference_reversion`. The name `germline_allele_reversion` is reserved for assignments resolved from nucleotide sequence.

**Regions and masks.** Masks are built from IMGT labels and chain identifiers, never from raw indices ({{REF:tab_203_regions}}) [@lefranc2003imgt]. Conserved anchors sit at fixed positions, among them cysteine 23, tryptophan 41, cysteine 104, and phenylalanine or tryptophan 118.

| Region | IMGT positions | Number of positions |
|---|---|---:|
| FR1 | 1 to 26 | 26 |
| CDR1 | 27 to 38 | 12 |
| FR2 | 39 to 55 | 17 |
| CDR2 | 56 to 65 | 10 |
| FR3 | 66 to 104 | 39 |
| CDR3 | 105 to 117, plus insertions | 13 plus insertions |
| FR4 | 118 to 128 | 11 |

::: {custom-style="Table Caption"}
{{TAB:tab_203_regions}} IMGT framework (FR) and complementarity-determining (CDR) regions used by the region masks. Positions are IMGT numbers; the counts sum to 128 before insertions.
:::

The labels select residues into the three nested masks $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$ for design-mutable, transported and assembled residues ({{REF:fig_state}}, panel b; {{SEC:sec_state}}). When a profile names a position that a sequence lacks, the profile returns `edit_profile_unavailable` for that sequence. A record with a missing CDR residue is rejected at curation, so no mask is built from an incomplete loop.

**CDR3 length prior.** The prior for format $p$, chain $c$ and analysis stratum $r$ is a smoothed count of CDR3 lengths in an admitted repertoire:

$$
P(\ell\mid p,c,r)=\frac{n_{pcr\ell}+\alpha_0}{\sum_{j\in\mathcal L_{pcr}}n_{pcrj}+\alpha_0|\mathcal L_{pcr}|}.
$$

Count the clonotypes of length $\ell$, add a pseudo-count $\alpha_0>0$ to every permitted length so that none has probability zero, and divide by the total. Here $n_{pcr\ell}$ is the clonotype-weighted count, so read depth does not inflate it, and $\mathcal L_{pcr}$ is the set of observed, policy-approved lengths. The repertoire manifest records organism, tissue, disease status, filters, deduplication, sequencing technology, chain type and split. The prior applies when its repertoire files and count table exist. A hand-written range is typed `engineering_length_bound`. As an illustration, counts of 20, 50 and 30 at lengths 12, 13 and 14 with $\alpha_0=1$ give $(21,51,31)/103\approx(0.204,0.495,0.301)$.

### Scaffold profiles, cysteines and pairing {#sec_immunoglobulin_scaffold}

**Scaffold profile.** A scaffold profile is a versioned record tied to one construct. It names the format (VHH, VH, VL or paired Fv), the source construct, the residues allowed at each required IMGT position, the protected positions, the supported CDR3 lengths, the disulfide topology, the free-cysteine mode, the framework reference set and the assembly requirements. The label VHH selects a format, and the registered profile supplies the constraints. A VHH profile may protect positions that faced the light chain in a conventional VH, such as framework-2 positions 42, 49, 50 and 52 [@jovcevska2020therapeutic], or specify a disulfide between loops. A profile needs its own scaffold experiments and construct definition, and no universal site map is inferred. Gate F-VHH enumerates the whole exported panel against the profile and needs a conformance fraction of 1.000.

**Cysteine table.** Every decoded molecule carries a residue-level cysteine table. For each cysteine it records the chain and IMGT position, the role (canonical disulfide, profile disulfide, conjugation handle, unresolved or free), the partner position, the sulphur geometry when a structure exists, the source (parent, generated or edit) and a status. The canonical disulfide joins cysteine 23 in framework 1 to cysteine 104 in framework 3 [@lefranc2003imgt]. A profile declares one of two free-cysteine modes. In `FREE_CYS_PROHIBITED`, every cysteine outside the profile fails admission. In `CONJUGATION_HANDLE`, named positions are reserved for a stated chemistry and every other unpaired cysteine fails; this mode needs assays of accessibility, scrambling, occupancy, heterogeneity and retained function on the assembled construct. The design uses the first mode.

**VH/VL pairing.** Paired formats add the chain identity, the provenance of the pair, the interface pose and a pairing-likeness score. ImmunoMatch [@guo2026immunomatch] supplies $S_{\mathrm{pair}}(\mathrm{VH},\mathrm{VL})\in\mathbb R$, typed `pairing_likeness`. It estimates how closely a heavy and light chain resemble the paired chains used in training. Physical association, expression-level pairing and binding keep separate endpoints. ImmunoMatch was trained on paired human repertoires and reports an AUC-ROC of 0.75 on a withheld set and 0.66 on three unseen donors. Paired-Fv admission also needs an interface pose check, a clash and buried-polar analysis and, where relevant, experimental evidence of chain pairing or product purity. A single-chain construct also needs a linker profile. Gate F-PAIR tests cognate-versus-shuffled discrimination and the agreement between pairing-likeness and interface evidence.

**Admission predicate.** The predicate combines five checks for candidate $X$ under profile $p$, which fixes the format:

$$
\operatorname{IgPass}(X;p)=N(X)\land R(X;p)\land L(X;p)\land C(X;p)\land A(X;p).
$$

Here $N$ is numbering completeness, $R$ reference and scaffold compliance, $L$ CDR3 length support, $C$ cysteine topology and $A$ the assembled-format checks. These letters are local to the predicate. A candidate is admitted only when every required numbering, scaffold, length, cysteine and assembly check is available and passes. A check that the profile excludes is left out of the conjunction, and a descriptive result is labelled as such. A missing check is never read as a pass or a fail.

Each candidate emits its numbering record, reference identity, profile and prior identifiers, cysteine table and the result of every check. A canonical-class field for CDR loops is optional and cannot gate, train or reject a design.

VHH de novo is the first format admitted. Paired Fv de novo is added when its gates pass, and editing is inactive in version 1. Until a registered profile exists, the design screens sequences before scoring with an interim filter. It needs bonded cysteines at IMGT 23 and 104 (sulphur distance 1.9 to 2.2 Å in the decoded structure), no other free cysteine, no N-X-S/T sequon (X other than proline) inside CDR1 to CDR3, and a CDR3 of 5 to 25 residues. A registered profile replaces this filter, and the repertoire count table replaces the CDR3 bound.
