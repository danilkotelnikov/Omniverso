# Developability Predictor Stack

Developability is a file-mediated external stage under the steering boundary of the a-priori property-steering contract. A curate-time audit on Cluster A constructs per-axis reference distributions and named calibration sets from admitted inputs. The export stage on Cluster B evaluates registered fixed-horizon procedures and writes typed results to the run-card. The a-priori property-steering contract owns soft-to-hard evaluation and the training, calibration, and frozen-generator split contract.

## 1. Predictors

| Adapter | Endpoint | Availability contract |
|---|---|---|
| AbNatiV family | VHH nativeness or humanness; paired-chain fields under a separately admitted paired model | `unavailable` until exact model bytes, source scope, command interface, numerical fixtures, and object and action review are bound; no numeric default is emitted |
| NanoMelt | apparent-$T_m$ prediction for its admitted molecular scope | `unavailable` until the activation package and a named apparent-$T_m$ calibration set exist |
| TEMPRO | apparent-$T_m$ prediction under its own model profile | `unavailable` until its activation package exists; cross-model disagreement remains descriptive |
| BioPhi and OASis | OASis-scale humanness identity and reference percentile | model and database assets are `unavailable` until admitted; the stored BioPhi and OASis original supplies source-scoped method context for F-M6 [1] |
| Sequence-liability scanner | IMGT-indexed chemical motif inventory and structure-context status | consumes the project table and statuses in the liability, immunogenicity, and glycan channel; parser or numbering failure emits `unavailable` |
| MHC-II adapter | `predicted_mhcII_presentation_load` for the registered final construct and HLA panel | consumes the exact 4.3k executable and model receipts, mode, context, core and inversion settings, raw windows, deduplicated physical-core events, HLA heterodimers, weights, thresholds, and fixture contract in the liability, immunogenicity, and glycan channel; an absent tool or unsupported input emits `unavailable` [2,3] |

## 2. Environments and out-of-process predictors

A predictor enters an execution profile after its exact release, dependency closure, numerical regression vectors, licence record, and action review pass [[Technical stack/00 Stack Lock]]. A conflicting dependency closure receives a separately content-locked environment and a file-only adapter. The adapter records input digest, output digest, executable and checkpoint digests, device, dtype, batch shape, exit code, wall time, and peak host and device memory.

Small predictors are first qualified on CPU and then, when supported, as a batched GPU profile. The scheduler chooses from measured latency, throughput, transfer cost, and memory. The baseline scheduler isolates predictor and cofolder GPU processes. An optional colocated profile requires measured fragmentation, peak memory, and tail latency under [[Hardware/01 NVIDIA Training and Inference Qualification]]. TensorRT or compiler conversion is introduced after profiling identifies this stage as material to campaign cost.

Graph conversion, framework migration, and precision changes create a new numerical implementation. The converted profile is compared with the reference on calibration, edge, and out-of-domain cases. Recalibration runs when the predictor method requires it or when the equivalence test finds a material change. A non-zero subprocess exit produces `status != "ok"` and blocks the corresponding axis.

## 3. Interval construction

The adapter uses the uncertainty procedure named by the consumer's evidence tuple. Model MAE is recorded as an error-scale diagnostic. Fixed-horizon uncertainty requires the named sampling population, independent unit, interval procedure, and error probability.

The proposed gate uses a **project-defined one-sided empirical interval over a named held-out set**. For predictor $\hat f$, form residuals $s_i=\hat f(x_i)-y_i$ on that set and take the order statistic at rank $\lceil(n+1)(1-\alpha)\rceil$. For a **higher-is-better** metric the computed lower endpoint is

$$
L_\alpha(x)=\hat f(x)-\hat q_{1-\alpha}(\{s_i\}).
$$

and the engineering gate is $L_\alpha(x)\ge\text{floor}$. For a **lower-is-better** metric compute $U_\alpha(x)=\hat f(x)+\hat q_{1-\alpha}(\{-s_i\})$ and require $U_\alpha(x)\le\text{ceiling}$. Here $\alpha=0.10$ labels the registered empirical quantile. The report states the calibration population, independent unit, terminal size, order-statistic rule, and transfer status. A coverage interpretation is attached when the evidence tuple names a procedure whose assumptions and fixed-horizon guarantee apply to that population [4].

Planned calibration-set requirements, to be frozen and hashed alongside the training splits only after their source manifests and licence reviews are admitted:

| Set id | Contents | Consumers | $n$ |
|---|---|---|---|
| `nanobody_tm_cal` | a cluster-disjoint apparent-$T_m$ calibration set whose overlap with every admitted predictor-training corpus is audited | NanoMelt, TEMPRO candidates | `blocked`; no approved primary roster or realised manifest |
| `developability_assay_cal` | an assay-mapped held-out set with one declared endpoint per calibrated axis | assay-mapped developability axes | `blocked`; no approved primary roster or realised manifest |

The interval is labelled **empirical calibration on the named natural-antibody set**. Transfer to de-novo designs receives `transfer_status: unvalidated` and reports design-space distance as a diagnostic. If $\lceil(n+1)(1-\alpha)\rceil>n$, the requested order statistic is unavailable and the predictor receives `calibrated: false`. A reference-percentile filter is then typed as an engineering screen.

## 4. The metrics registry

The export gate is table-driven because the axes use higher, lower, and two-sided orientations. Every metric is registered with its orientation, units, valid range, uncertainty field, and calibration status. The gate rejects an unregistered metric key.

| Metric | Units | Orientation | Valid range | Uncertainty field | Calibration |
|---|---|---|---|---|---|
| `vhh2_nativeness` | — | higher_better | $[0,1]$ | none | percentile |
| `paired_humanness` | — | higher_better | $[0,1]$ | none | percentile |
| `oasis_humanness` | — | higher_better | $[0,1]$ | none | percentile against the therapeutic reference set; the prevalence threshold and the peptide-database version are part of the value [1] |
| `tm_c_nanomelt` | °C | higher_better | $[20,110]$ | `interval` | empirical order-statistic interval, `nanobody_tm_cal` |
| `tm_c_tempro` | °C | higher_better | $[20,110]$ | `interval` | empirical order-statistic interval, `nanobody_tm_cal` |
| `cdr_length_total` | residues | **two-sided** | $[30,90]$ | none | clinical distribution: amber 54–60, red > 60 [5] |
| `psh` (patches of surface hydrophobicity) | — | **two-sided** | $[40,220]$ | none | amber 83.84–100.71 and 156.20–173.85; red < 83.84 or > 173.85 [5] |
| `ppc` (patches of positive charge) | — | lower_better | $[0,10]$ | none | amber 1.25–3.16; red > 3.16 [5] |
| `pnc` (patches of negative charge) | — | lower_better | $[0,10]$ | none | amber 1.84–3.50; red > 3.50 [5] |
| `sfvcsp` (Fv charge symmetry; paired Fv only) | — | higher_better | $[-60,60]$ | none | amber −20.40 to −6.30; red < −20.40 [5]; VHH is `not_applicable` |
| `aggregation_propensity` | — | lower_better | $[0,1]$ | none | percentile |
| `cdr_net_charge` | e | **two-sided** | $[-10,10]$ | none | percentile |
| `ddg_bind` | kcal mol⁻¹ | lower_better | $[-25,25]$ | `interval` | protocol-bound rank |
| `liability_count_cdr` | count | lower_better | $[0,20]$ | status by nominated site | motif inventory plus structure-context adjudication |
| `mhcii_strong_binder_cores` | deduplicated physical core–HLA events | lower_better | $[0,\infty)$ | `Core_Rel` and training-distance fields | literal 4.3k service contract annotations: 15-mer default, 1% and 5% labels, `Core_Rel`, and inversion defaults; model and release annotations, not clinical or biological thresholds [2,3] |

The thresholds for `cdr_length_total`, `psh`, `ppc`, `pnc`, and `sfvcsp` are the clinical-stage bands of Raybould et al. [5]. In that source, amber marks distribution extremes over 242 clinical-stage therapeutics and red marks a value unobserved in the studied set. `psh` has low-red and high-red regions and therefore uses the two-sided registry orientation. `sfvcsp` is a paired-Fv charge-symmetry descriptor; a VHH has no VL term, so the adapter emits `not_applicable` rather than fabricating the metric. `mhcii_strong_binder_cores` is a non-negative event count, not a source-backed bounded scale. A profile may separately register a construct-specific structural maximum or decision threshold; that value is a preregistered project-defined engineering operating point and remains unverified until its F-IMM qualification. Such an operating point is recorded as a separate field on the profile, distinct from this metric's valid range. NetMHCIIpan 4.0, the NetMHCIIpan 4.3 method update, and the literal 4.3k service contract are separate authorities. The service contract supplies the 15-mer default, 1% and 5% labels, `Core_Rel`, and inversion defaults as model and release annotations, not clinical or biological thresholds [2,3].

**The deterministic sequence-liability scanner.** After successful IMGT numbering, the scanner walks the numbered sequence and reports every occurrence of the motif table with coordinate, region, and motif class. The scanner is deterministic on `(numbered sequence, motif-table digest)`. Parsing, alphabet validation, chain classification, and numbering failures return explicit statuses. The sequence scan nominates sites and the structure-context layer adjudicates them under its predicted-structure uncertainty. The stored Sydow study supplies the source-scoped Asn and Asp sequence and structure comparison.

## 5. The unified adapter

One `Predictor` protocol owns the adapter boundary. `score()` maps each registered metric key to a typed record containing its value, units, uncertainty, calibration, implementation identity, and status:

```python
class MetricRecord(TypedDict):
    value:        float | int | None
    units:        str                 # "degC", "kcal/mol", "count", "" for dimensionless
    interval:     tuple[float, float] | None   # one-sided bound as (lo, +inf) or (-inf, hi)
    calibrated:   bool                # True only with a named, non-starved calibration set
    tool_version: str                 # exact pinned version or commit SHA
    status:       Literal["ok", "not_applicable", "blocked", "unavailable", "out_of_domain", "failed"]
    reason_code:  str | None          # e.g. "blocked_licence_review"

class Predictor(Protocol):
    name: str
    def score(self, candidate: Candidate) -> dict[str, MetricRecord]: ...
```

`gate()` reads orientation and range from §4. An `ok` record outside its registered range is a contract failure and is not clipped. Calibrated records use the bound named by their evidence tuple; uncalibrated reference-percentile screens carry `calibrated: false`. Two-sided metrics evaluate both registered limits. The gate returns `not_applicable` when the metric is outside the construct's declared format; the record is never coerced to zero or to a failure disposition. Adapter states `blocked`, `out_of_domain`, and `failed` map to the engine-facing component status `unavailable` with the original reason code preserved. A required unavailable component produces a null admission Boolean and deactivates its export consumer. Floors, ceilings, calibration-set digests, and the complete evidence tuple $(\mathcal P,\mathcal U,n,T,I,\alpha,\tau,\mathcal M_{\mathrm{mult}})$ enter the run-card.

## 6. Hard constraints versus percentile exports

Some properties are categorical. The Jovčevska and Muyldermans review [6] supports the VHH framework and interface scope, including the fact that scaffold profiles may need source-specific framework constraints. This document does not admit an exact four-residue framework-2 rule from an abstract-only source. Such residues become hard constraints only inside a hashed campaign scaffold profile backed by a complete primary experiment.

The hard contract is source-bound and profile-based. A campaign may register a hashed profile only when its complete source and validation record supply the reference construct, species and scaffold scope, allowed substitutions, topology, numbering rule, and intended use. A deviation fails only the selected profile. Registered ANARCII numbering and domain classification must resolve, and the selected scaffold profile must exist; a separately recorded ANARCI or HMMER cross-check does not replace an unavailable production assignment. The absence of an executable, source-bound checker and validation record produces `adapter status: "blocked"` with `reason_code: "blocked_no_implementation"`; the gate layer may map that reason to its specialised non-evaluated status, but the `MetricRecord` never carries an undeclared status value. No universal tetrad is substituted.

## 7. Boundary

Finished-design filtering reads locally executable, licence-approved adapters and admitted deterministic channels. Time-conditioned descriptors may enter guidance after the soft-to-hard gate admits that exact descriptor and consumer. Separately authorized external annotations remain provenance-bound and non-gating. The run-card preserves disclosure approval, service identity, input and output digests, and component status.

## 8. Primary evidence

| Claim checked | Original source | Source information used | Disposition |
|---|---|---|---|
| Fixed-horizon risk calibration | `literature/full-text/conformal-risk-control_2208.02814.md` [4] | mathematical reference for calibrated risk-control procedures in the source scope | each consumer binds its population, independent unit, terminal size, statistic, uncertainty procedure, error probability, threshold, and multiplicity rule |
| Named VHH scaffold-profile region | Jovčevska and Muyldermans; complete record `PMC6985073.xml` [6] | VHH framework and interface, loop, and interloop-disulfide scope suitable for designing source-bound scaffold profiles | approved as review navigation only; exact residue identities, universal VHH classification, directional humanisation effects, executable validation, and Omniverso outcomes require complete primary scaffold evidence |
| Clinical-stage developability reference distributions | Raybould et al., complete local record `PMC6410772.xml` [5] | source-reported distributions over the studied clinical-stage antibodies | retained as labelled reference bands with an explicit transfer-status field |

## References

[1] Prihoda D, Maamary J, Waight A, et al. BioPhi: a platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning. MAbs. 2022;14(1):2020203. doi:10.1080/19420862.2021.2020203.

[2] Reynisson B, Alvarez B, Paul S, Peters B, Nielsen M. NetMHCpan-4.1 and NetMHCIIpan-4.0: improved predictions of MHC antigen presentation by concurrent motif deconvolution and integration of MS MHC eluted ligand data. Nucleic Acids Res. 2020;48(W1):W449–W454. doi:10.1093/nar/gkaa379.

[3] Nilsson JB, Kaabinejadian S, Yari H, et al. Accurate prediction of HLA class II antigen presentation across all loci using tailored data acquisition and refined machine learning. Sci Adv. 2023;9(47):eadj6367. doi:10.1126/sciadv.adj6367.

[4] Angelopoulos AN, Bates S, Fisch A, Lei L, Schuster T. Conformal risk control. arXiv:2208.02814; 2023.

[5] Raybould MIJ, Marks C, Krawczyk K, et al. Five computational developability guidelines for therapeutic antibody profiling. Proc Natl Acad Sci USA. 2019;116(10):4025–4030. doi:10.1073/pnas.1810576116.

[6] Jovčevska I, Muyldermans S. The therapeutic potential of nanobodies. BioDrugs. 2020;34(1):11–26. doi:10.1007/s40259-019-00392-z.
