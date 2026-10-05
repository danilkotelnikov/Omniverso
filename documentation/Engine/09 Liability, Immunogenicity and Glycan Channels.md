# Liability, Immunogenicity and Glycan Channels

Three typed channels are evaluated on the final assembled construct: chemical-
liability flags, predicted MHC-II presentation load, and glycan-occlusion scenarios.
Each channel carries its own evidence, units, and gate. Sequence screens nominate
sites; structural and experimental endpoints determine the action specified by a
campaign profile. MHC-II presentation and glycan accessibility both act as risk
filters — a matched presentation, T-cell, glycosylation, deglycosylation, or site-
mutant assay is required before a corresponding biological claim binds.

```mermaid
flowchart TB
    X["Final assembled construct"] --> C["Chemical liability channel"]
    X --> M["MHC-II window channel"]
    A["Antigen glycan scenarios"] --> G["Accessibility channel"]
    C --> R["Typed campaign record"]
    M --> R
    G --> R
    R --> Q["Independent channel gates"]
```

The complete assembled-construct channel boundary is shown in [[figures/prompts/fig-13-model-modules|Figure 13D]].

## 1. Final-construct boundary

The scanned sequence includes every designed and retained component:

- VH and VL or VHH domains;
- linkers, tags, junctions, and cleavage remnants;
- engineered conjugation handles;
- constant-region or Fc sequence present in the product; and
- any assembled multispecific arms.

Scanning isolated variable domains misses peptides and chemical motifs created
across assembly junctions. The record therefore stores component boundaries and
labels every window that crosses one.

## 2. Chemical-liability channel

### 2.1 Motif nomination

Let $s_1\ldots s_L$ be the final amino-acid sequence. For liability family $r$, a
deterministic motif scanner returns

$$
m_r(i;s)\in\{0,1\}
$$

for a sequence window anchored at position $i$. A learned or rule-based structural
hotspot model then supplies

$$
h_{\psi,r}(i;X,\kappa)\in[0,1],
$$

where $X$ is the hard decoded structure and $\kappa$ contains the registered chemical
conditions: pH, temperature, buffer, stress duration, redox state, and construct
format. The candidate structural liability score is

$$
L_r(X;\kappa)=
\sum_{i=1}^{L}m_r(i;s)\,h_{\psi,r}(i;X,\kappa).
$$

$m_r$ records that a susceptible sequence context is present. $h_{\psi,r}$
estimates whether its structural environment resembles the model's hotspot class.
A value is interpretable only under the conditions and calibration cohort attached
to $h_{\psi,r}$.

The active primary evidence covers Asn/Asp degradation under the experimental
conditions reported by Sydow et al.; the study supports structure-aware refinement
of sequence motifs in that setting.
[Sydow et al., full text](../../literature/full-text/sydow-asn-asp-degradation-sites.md)

Other channels such as Met/Trp oxidation, N-terminal cyclization, fragmentation, and
isomerization emit `sequence_flag` entries. A structure-derived probability
activates only after its primary source, assay conditions, and calibration record
are attached.

> [!example] Motif and structural context
> Two variants both contain an `NG` window. In one structure the Asn is solvent
> exposed and conformationally compatible with the registered hotspot model, giving
> $h_{\psi}=0.8$. In the other it is buried, giving $h_{\psi}=0.1$. The shared motif
> nominates both sites; the structural model prioritizes the first for confirmation.

### 2.2 Charge and surface patches

At a declared pH, residue-level charge estimates $q_i(pH)$ are projected onto the
solvent-accessible surface. For surface neighborhood $N_i(r_s)$,

$$
Q_i(pH,r_s)=\sum_{j\in N_i(r_s)}a_jq_j(pH),
$$

where $a_j$ is a normalised exposure weight and $r_s$ is the registered surface
radius. The report carries positive and negative patch extrema, total variable-
domain charge, pH, protonation method, structure conformer, and uncertainty across
conformers.

Charge-patch values are developability descriptors. A campaign gate requires a
calibrated association with its named assay and formulation conditions. The stored
clinical-stage profiling paper supplies a source-scoped reference for computational
developability descriptors; project thresholds are set on Omniverso cohorts.
[Raybould et al., full text](../../literature/full-text/PMC6410772.xml)

### 2.3 Differentiable steering and hard decode

During generation, a smooth motif expectation may use sequence probabilities
$p_{ia}$:

$$
\widetilde m_r(i)=
\sum_{a_1,\ldots,a_k}
\mathbb 1[(a_1,\ldots,a_k)\in\mathcal M_r]
\prod_{j=1}^{k}p_{i+j-1,a_j}.
$$

The expectation supplies a gradient. Admission uses the hard decoded sequence,
Atom37 mask, structural hotspot model, and campaign conditions. The soft-to-hard
chemical check measures how often a favourable continuous change survives hard
decode.

### 2.4 Chemical gate

The emitted status for each site is one of:

| Status | Meaning |
|---|---|
| `motif_only` | sequence pattern present; structural channel unavailable |
| `structure_low` | model score below registered threshold |
| `structure_high` | model score above registered threshold |
| `assay_pass` | named forced-degradation or product-quality assay passed |
| `assay_fail` | named assay failed |
| `unresolved` | required structure or condition lies outside model scope |

Introduced sites and inherited sites are reported separately during maturation.

### 2.5 F-LIAB: liability-channel value

F-LIAB compares matched channel-active and channel-inactive cohorts under identical
conditioning, seeds, and step budgets. Its endpoints are the held-out structure-
adjudicated liability rate, independently measured target-affinity non-inferiority,
CDR formal-charge shift in the registered assay direction, monitored hydrophobic
descriptors, and a separately reported co-fold pose. Acceptance requires the paired
antigen-cluster interval for liability reduction to clear its registered margin, the
affinity bound to meet its non-inferiority margin, and the charge interval to move
in the registered direction with the hydrophobic report present. The permitted
consumer is in-flow liability steering for the tested construct and stress profile.

## 3. Predicted MHC-II presentation load

### 3.1 Endpoint name

The channel is named `predicted_mhcII_presentation_load`. It summarizes predictions
of peptide presentation by a declared HLA class-II panel. Its permitted consumers are
a sequence-level design penalty and immunogenicity-assessment input. Anti-drug
antibody response remains a distinct clinical endpoint.

Humanness or repertoire-likeness is a separate field. BioPhi supplies a primary
source for one antibody humanness framework. MHC-II presentation load uses the
peptide-HLA prediction defined below.
[Prihoda et al., full text](../../literature/full-text/PMC8837241.xml)

### 3.2 Tool-compatible windows

Let the final assembled sequence be $s$ and let the pinned NetMHCIIpan configuration
use peptide length $L_p$. For the current default profile, $L_p=15$ and

$$
\mathcal W_{15}(s)=\{s_{i:i+14}:i=1,\ldots,|s|-14\}.
$$

The tool evaluates each 15-mer and may report an internal 9-residue binding core.
The input record stores the full submitted peptide, start/end positions, component
and junction labels, predicted core, HLA molecule, raw score, rank, mode, and
software version. The stored NetMHCIIpan primary paper supports the 15-mer/core
representation and the integrated eluted-ligand/binding-affinity method for version
4.0.
[Reynisson et al., full text](../../literature/full-text/PMC7319546.xml)

The execution profile pins a locally available official tool version and its exact
defaults. Every threshold names the same executable release as the scored record.

### 3.3 HLA panel

The panel records complete class-II molecule identifiers. HLA-DP and HLA-DQ entries
carry both alpha and beta chains; HLA-DR records the relevant chain combination.
The population weighting record names its source population, allele or haplotype
frequency data, ancestry strata, normalisation, and treatment of linkage.

For peptide $w$, HLA molecule $h$, and a monotone transform
$\varphi$ of the tool's rank or score, oriented so larger values mean greater
predicted presentation burden, define

$$
L_{\mathrm{MHCII}}(s;H)=
\sum_{w\in\mathcal W_{L_p}(s)}
\omega_{\mathrm{region}}(w)
\sum_{h\in H}\pi_h\,\varphi(r_{wh}).
$$

$\pi_h$ are declared panel weights. A vector with a population source and supported
haplotype construction has type `population_weight`; other declared vectors have type
`design_weight`.

The primary load uses NetMHCIIpan's prediction output once. An antigen-processing
factor enters as a separate typed model once its endpoint and calibration data are
defined. The displayed default formula contains the NetMHCIIpan term shown above.

> [!example] Weighted presentation load
> A 15-mer receives transformed burdens $0.7$ and $0.2$ for two HLA molecules with
> weights $0.6$ and $0.4$. Its contribution is
> $0.6(0.7)+0.4(0.2)=0.50$, multiplied by the declared region weight. The value is a
> model summary on that two-molecule panel.

### 3.4 Region and junction weights

$\omega_{\mathrm{region}}(w)$ may distinguish CDR, framework, constant-region,
linker, tag, and junction windows. A window crossing two components receives the
`junction` weight. Weights and thresholds are set before evaluation.

### 3.5 MHC-II implementation checks and F-IMM

The invocation check verifies exact 15-mer indexing, full HLA identifiers, pinned
software mode, and reproducible scores against a frozen fixture. The calibration
check evaluates the selected presentation endpoint on a held-out cohort. The
assembled-construct check compares the final product against its parent under the
same HLA panel.

F-IMM then compares 300 matched active/inactive designs. It reads paired antigen-
cluster lower bounds for hard-decoded predicted class-II core-load reduction,
germline identity, nativeness, co-fold pose quality, and measured target affinity.
Acceptance requires a relative core-load reduction LCL of at least $25\%$ and every
safeguard LCL to meet its registered non-inferiority margin. Its permitted consumer
is the in-flow `predicted_mhcII_presentation_load` term for the tested profile.

## 4. Glycan-occlusion channel

### 4.1 Scenario set

For antigen $A$, let

$$
\mathcal H=\{h_1,\ldots,h_M\}
$$

be a finite, registered set of glycosylation scenarios. Each scenario carries
protein conformer, occupied sites, site-specific glycoforms, glycan conformer-
library version, and sampling seed. Probe radius, atomic radii, reachability
algorithm, protein-surface definition, and conformer preparation are fixed by the
scenario profile. For epitope residue $j$, define

$$
\sigma_j^{(h)}=
\frac1{N_h}\sum_{n=1}^{N_h}
\mathbb 1[\text{probe reaches residue }j\text{ in conformer }(h,n)].
$$

$N_h$ is finite. The record therefore carries binomial Monte Carlo uncertainty or
repeat-library variability for every $\sigma_j^{(h)}$. Scenario weights activate
once independent occupancy and glycoform evidence supplies them. Claim
`BIO-GLYCOSHIELD-01` approves ensemble accessibility within the conformer and
glycan scope of the stored GlycoSHIELD preprint.
[GlycoSHIELD preprint, full text](../../literature/full-text/glycoshield-preprint.md)

The unweighted accessibility envelope is

$$
\underline\sigma_j=\min_{h\in\mathcal H}\sigma_j^{(h)},
\qquad
\overline\sigma_j=\max_{h\in\mathcal H}\sigma_j^{(h)}.
$$

For epitope weights $a_j$,

$$
S_E^{(h)}=\frac{\sum_{j\in E}a_j\sigma_j^{(h)}}{\sum_{j\in E}a_j},
\qquad
\underline S_E=\min_h S_E^{(h)}.
$$

Required residues also receive

$$
\underline\sigma_{\mathrm{req}}=
\min_{h\in\mathcal H,\ j\in E_{\mathrm{req}}}\sigma_j^{(h)}.
$$

For $E_{\mathrm{req}}=\varnothing$, the field carries status `not_applicable`; the
aggregate $\underline S_E$ remains defined for a nonempty epitope.

The channel sends central accessibility, envelope width, sampling uncertainty, and
support mask to [[Engine/02 Antigen Conditioning]].

### 4.2 Decision states

| State | Definition | Consumer action |
|---|---|---|
| `glycan_accessible` | lower envelope clears aggregate and required-residue floors | conditioning and gate allowed after F-GLY |
| `glycan_occluded_in_registered_scenarios` | upper envelope lies below a floor | campaign review or epitope redesign |
| `glycan_unresolved` | envelope or Monte Carlo interval crosses a floor | descriptive record; conditioning status unresolved |
| `glycan_out_of_scope` | site, glycoform, chemistry, or antigen class lacks library support | status field; numerical accessibility absent |

These are predictive accessibility states for the registered ensemble. Glycan
effects on measured binding use the F-GLY-REF assay arm.

### 4.3 F-GLY and F-GLY-REF

F-GLY evaluates at least 120 target-cluster-held-out glycoprotein complexes with
independently characterized occupancy and glycoforms. A stratified logistic model
relates high versus low predicted accessibility to observed antigen contact while
adjusting for target class, raw protein-surface accessibility, and structure
quality. Acceptance requires the one-sided 95% profile-likelihood lower bound on
the contact odds ratio to reach $2.0$ in every registered represented regime. Its
permitted consumer is accessibility-aware conditioning and epitope admission in
those regimes.

F-GLY-REF compares identical leave-one-cluster-out folds with shielding active and
inactive in the reference measure $\nu$. On 1,000 calibration designs, acceptance
requires the upper paired-bootstrap bound on the active-minus-inactive coverage-gap
difference to be at most $0.02$. On 400 assay-labelled designs, it also requires the
profile-likelihood lower bound on the unshielded-to-shielded measured off-target-
binding odds ratio to reach $2.0$. Both arms are required. Its permitted consumer is
the shielding weight in $\nu$; the F-GLY accessibility gate separately owns
conditioning and epitope admission.

## 5. Hierarchy and acceptance

The campaign evaluates these channels in the following order:

1. hard sequence/atom/disulfide validity from
   [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]];
2. chemical motif and structure-context status;
3. predicted MHC-II presentation load on the final construct;
4. glycan-occlusion status for the antigen epitope;
5. pose, pair binding, affinity, and panel-risk endpoints; and
6. the specified experimental confirmation.

A smooth steering loss may reduce a model score during generation; the hard decoded
candidate passes through the complete hierarchy. An absent required input yields
`unavailable`, and an interval crossing a decision floor yields `unresolved`.

## 6. Emitted record

Each record contains:

- final assembled sequence, component boundaries, and checksum;
- motif scanner version, every nominated site, structural model, conditions, and
  site status;
- charge model, pH, conformer set, patch radius, and charge summaries;
- NetMHCIIpan version/mode, peptide length, all submitted windows, predicted cores,
  full HLA heterodimers, scores/ranks, and panel weights;
- glycan scenario set, conformer counts, site/glycoform support, accessibility
  estimates, Monte Carlo uncertainty, and decision state; and
- F-LIAB, F-IMM, F-GLY, and F-GLY-REF statuses, plus the chemical and MHC-II fixture checks.

## 7. Evidence register

| Topic | Stored original | Approved endpoint and consumer | Implementation acceptance |
|---|---|---|---|
| Asn/Asp degradation | [1] | structural refinement of sequence motifs under the source's tested conditions | calibration for each Omniverso construct and stress protocol |
| computational developability descriptors | [2] | source-scoped clinical-stage reference distributions | campaign-specific assay association and thresholds |
| antibody humanness | [3] | separate repertoire-likeness/humanness endpoint | versioned model assets and local validation |
| MHC-II presentation prediction | [4] | 15-mer input, internal core, and version-4.0 method context | pinned executable version, official documentation snapshot, and assay calibration |
| glycan shielding | [5] | `BIO-GLYCOSHIELD-01`: ensemble accessibility in the source's declared scope | conformer assets and F-GLY held-out predictive validation |
| glycan effect on binding | project gate definition | F-GLY-REF reference-measure and assay arms | matched glycosylated/deglycosylated or site-mutant pair assays |

## Evidence register

This subsection lists the fixed-horizon gate names owned by this chapter that admit or withhold engine capability. Full acceptance criteria are recorded in the corresponding entries under [[Data curation & availability/03 Claim approval]] and their computational endpoints are audited in [[Benchmarking/00 Overview]] and [[Error management/00 Overview]].

- F-LIAB liability-channel value
- F-IMM MHC-II implementation checks
- F-GLY glycan-occlusion decision
- F-GLY-REF reference-scenario replay


## References

1. Sydow JF, Lipsmeier F, Larraillet V, Hilger M, Mautz B, Mølhøj M, et al.. Structure-Based Prediction of Asparagine and Aspartate Degradation Sites in Antibody Variable Regions. PLoS ONE. 2014. doi:10.1371/journal.pone.0100736 Local corpus: [sydow-asn-asp-degradation-sites.md](../../literature/full-text/sydow-asn-asp-degradation-sites.md).

2. MIJ R, C M, K K, B T, J N, AP L, et al.. Five computational developability guidelines for therapeutic antibody profiling. Proceedings of the National Academy of Sciences of the United States of America. 2019. doi:10.1073/pnas.1810576116 PMC6410772 Local corpus: [PMC6410772.xml](../../literature/full-text/PMC6410772.xml).

3. D P, J M, A W, V J, L F, D S, et al.. BioPhi: A platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning. mAbs. 2022. doi:10.1080/19420862.2021.2020203 PMC8837241 Local corpus: [PMC8837241.xml](../../literature/full-text/PMC8837241.xml).

4. B R, B A, S P, B P, M N. NetMHCpan-4.1 and NetMHCIIpan-4.0: improved predictions of MHC antigen presentation by concurrent motif deconvolution and integration of MS MHC eluted ligand data. Nucleic acids research. 2020. doi:10.1093/nar/gkaa379 PMC7319546 Local corpus: [PMC7319546.xml](../../literature/full-text/PMC7319546.xml).

5. Author list recorded in local corpus header. GlycoSHIELD: grafting sampled glycan conformers onto protein structures. Local corpus: [glycoshield-preprint.md](../../literature/full-text/glycoshield-preprint.md). Note: locally held preprint; external DOI could not be verified in this build.

