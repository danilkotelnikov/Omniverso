# Postprocessing pipeline

Postprocessing turns generator output into a scored, decoded construct. The pipeline is the second half of the DAG: state at the end of the master schedule enters a frozen decoder, the decoded object is checked against chirality and stereochemistry gates, then packed into the endpoint tuple consumed by the acceptance chain. Every step names its owning specification; this page consolidates the postprocessing contract in one place.

## 1. Partially latent decoding

The decoder is a fixed-weight map from the packed state to amino-acid probabilities, residue-specific atom masks, and all-atom coordinates. The transported state contains only `e_res` rows in the intrinsic basis. The decoder assembles the full-length structure over `m_res` and clamps residues outside `d_res` to their conditioning identity. The claim `MAT-PLFM-01` in [[Data curation & availability/03 Claim approval|Claim approval]] admits the partially latent construction, and [[Engine/00 Overview|Engine §Generative substrate]] owns the decoder specification.

The decoder emits three separate typed objects:

- **amino-acid distribution.** A softmax over 20 canonical amino acids per row. Rows outside $d_\text{res}$ are clamped and their distribution is a point mass.
- **atom masks.** A per-residue binary vector selecting the atoms present under the amino-acid identity. Missing atoms carry `not_applicable`; padding rows carry `zero`.
- **all-atom coordinates.** Cartesian coordinates in the profile-scaled basis. `UNANCHORED_MONOMER` reports coordinates with global translation removed in the intrinsic basis; `CONTEXT_ANCHORED` reports coordinates aligned to the registered rotation and origin.

Decoder qualification measures interface chemistry and stereochemistry before flow training. A campaign that uses the decoder off-profile records the qualification identifier alongside the endpoint tuple.

## 2. Decoder metric $G_\phi$

Deterministic geometry uses the joint soft-token map $h_\phi$ that stacks profile-scaled assembled $C_\alpha$ coordinates, expected-occupancy-weighted soft non-$C_\alpha$ means, and centred, standardised amino-acid probabilities. The codomain is $\mathbb R^{131 n_m}$. The local decoder metric is

$$
G_\phi = J_h^\top W J_h + \tau I,
$$

with $\tau>0$ a positive damping term. Cartesian blocks of $W$ commute with joint rotations in the unanchored profile. The claim `DEF-DECODER-01` admits this construction, and [[Engine/00 Overview|Engine §Mathematical foundations]] owns the derivation. Steering, guidance, and MGDA solve the minimum-norm simplex problem in the $G_\phi$ inner product.

## 3. Chirality gate

Chirality is evaluated after discrete all-atom decoding by the ordered improper torsion

$$
\chi_\text{imp}(N, C_\alpha, C, C_\beta) \in (-\pi, \pi],
$$

with fixed atom order, periodic wrapping, and the L-residue sign convention. The reference distribution `omni-chi-ref-v1` in [[Data curation & availability/00 Dataset Registry#1.8 Derived reference and decoy artefacts|Dataset registry §1.8]] supplies the acceptance floor; F-CHI reads the acceptance threshold from the split-hashed reference. A construct that fails the chirality gate is rejected and counted; the endpoint tuple records the rejection reason.

## 4. Stereochemistry gate

The stereochemistry gate compares idealised bond lengths, bond angles, and Ramachandran distributions to the tolerance table registered in [[Technical stack/00 Stack Lock|Technical stack §Model validation]]. Every reject is counted and typed. Sequence-only outputs skip the geometric gates and enter the humanness and liability path directly.

## 5. Endpoint packing

Postprocessing writes one endpoint tuple per accepted construct. The tuple binds every downstream evaluation consumer:

| Endpoint | Type | Owning section |
|---|---|---|
| `pose_score` | float | [[Engine/00 Overview|Engine §Complex prediction]] |
| `epitope_metrics` | struct | [[Engine/00 Overview#13.1 Antigen conditioning|Engine §Antigen conditioning]] |
| `pair_binding_probability` | float | [[Engine/00 Overview|Engine §Immunoglobulin contract]] |
| `affinity_value` | float | [[Engine/00 Overview|Engine §Maturation]] |
| `generic_polyspecificity` | float | [[Engine/00 Overview|Engine §Cross-reactivity coverage gap]] |
| `pair_off_target` | float | [[Engine/00 Overview|Engine §Cross-reactivity coverage gap]] |
| `chemical_liability` | struct | [[Engine/00 Overview|Engine §Liability and glycan channels]] |
| `predicted_mhcII_presentation_load` | float | [[Engine/00 Overview|Engine §Liability and glycan channels]] |

The eight fields are separate typed endpoints under claim `DEF-ENDPOINT-01`; no acceptance rule sums or averages across the columns.

## 6. Provenance and run cards

Every postprocessing stage writes a run card that binds `data_lock_profile_id`, decoder digest, chirality-reference digest, and endpoint schema id. The construct is emitted with a payload hash. Downstream selectors and judges read the payload hash to route the construct to its evaluation record.

## 7. Judge, select, benchmark

The postprocessing pipeline hands the endpoint tuple to the four canonical stages of the CLI surface: `judge` scores the construct against the acceptance floor; `select` composes portfolios under the fixed-horizon rule; `benchmark` evaluates against the six named falsifier splits; and `report` writes the campaign artefact. Each stage owns its own tolerance and multiplicity rule under [[Data curation & availability/03 Claim approval|Claim approval §DEF-EVAL-01]].

## 8. Failures and diagnostics

Postprocessing is a fail-closed path. A record whose decoder metric $G_\phi$ becomes non-positive, whose chirality gate returns `unavailable`, or whose stereochemistry check fails is quarantined and reported. Diagnostic scratch retains the failing state for a bounded retention window before being released.
