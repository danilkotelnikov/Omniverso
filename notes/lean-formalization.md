# Lean formalization plan for Omniverso

Date: 2026-10-05. Mode: read-only audit. The vault was not changed except for this file. Working copies, scripts and a Mathlib source clone are in the session scratchpad.

Decision taken by the user: Lean stays. The task is to point it at the mathematics behind the model and to prepare later work.

## 0. Conventions and what was run

Each claim carries a tag.

- **[F]** fact. A file and line in the vault, a URL, or a command whose output I read.
- **[J]** judgement. My reading of the facts, with the reason.

Quantities are marked: *measured* (read from disk, a log or a command), *retrieved* (read from a web or API page), *calculated* (exact arithmetic I ran), *extrapolated* (scaled from a measured value), *assumed*.

Abbreviations for locations:

| Short | Path |
|---|---|
| MF | `documentation/Engine/00 Mathematical Foundations.md` |
| E04 | `documentation/Engine/04 Interface-JEPA Predictive Layer.md` |
| E07 | `documentation/Engine/07 Cross-Reactivity Coverage-Gap Instrument.md` |
| DR | `documentation/Data curation & availability/00 Dataset Registry.md` |
| FR | `documentation/Benchmarking/03 Falsifier registry.md` |
| PS | `pdf/pdf/source` (`chapters/`, `supplement/`) |
| XT | `.xtalk` (`proof-p2.md.docx` was converted to text in the scratchpad) |
| Mathlib@v4.34.1 | a shallow clone of tag `v4.34.1` read in the scratchpad |

Run in this session:

- Read the previous assessment, `lean/` (3 files), `tooling/lean/check.py`, the Makefile target, MF in full, E04 and E07 around the propositions, `.xtalk/proof-p2`, `tooling/verify_numerics/check_numerics.py`. Listed all 119 theorem-like environments in PS with file, line, title and label. Read supplements A to D and `chapters/formal/17-uot-smc.tex` in full. Read the theorem statements of `chapters/02-data.tex`, `05-steering.tex`, `08-risk.tex`, `09-portfolio.tex`, `biology/16-data-provenance.tex`, `formal/15`, `formal/16`, `formal/18`, and of the formal supplements I, J, L, M. Statements in the other files were located by title and label only.
- Compiled `Contracts.lean` (scratch copy) and one probe file with the vendored Lean 4.15.0 in WSL.
- Exact arithmetic checks in Python (hypergeometric identity and audit table, SMC zero-variance enumeration).
- Read Mathlib at tag `v4.34.1` (declarations, signatures, line numbers). Queried GitHub with `gh` for releases, tags, manifests, CI status and repository sizes.

Not done:

- No install. No fetch of Mathlib oleans. `Theorems.lean` was not recompiled; no Lean 4.34 toolchain exists on this machine.
- The Lean signatures in section 2.3 have not been type-checked. They were written against the declarations I read. Expect small repairs at the first compile.

## 1. Re-check of the previous assessment

Source: `<scratch dir>`.

| Claim | Verdict | Evidence |
|---|---|---|
| `Theorems.lean` holds 18 theorems and 6 defs | Confirmed [F] | `grep -c '^theorem'` gives 18; defs at lines 158, 162, 166, 450, 456, 466 |
| The three `NamedGaps` defs are used by no theorem | Confirmed [F] | each name occurs only in its own definition and in comments (lines 40, 54, 355, 408, 419, 443–471) |
| `T6_product_miss_bound` docstring says "at most q^n" but states a range fact | Confirmed [F] | docstring lines 245–247, statement lines 248–250; hypothesis `h0` is not used |
| Header omits T2 and T4 | Confirmed [F] | lines 5–6 announce "T1..T7"; lines 8–47 treat T1, T3, T5, T6, T7 only |
| Docstring at line 355 cites `NamedGaps.perPredictorHoeffding` | New [F] | no such name exists; the def is `perPredictorUnionBound` |
| Header lines 26–29 say the rational bound 0.0805 is "NOT proved here" | New [F] | `T6_exact_rational` (line 304) proves it; the header is stale |
| `protected mk` does not seal `ExportRecord` | Confirmed [F] | Lean 4.15.0 in WSL accepts `⟨s, sc, .pass, rfl⟩`, `ExportRecord.mk s sc .pass rfl` and structure-instance syntax; only the `fail` probe is refused (`fail = pass` has no proof) |
| `Contracts.lean` compiles | Confirmed [F] | exit 0 on a scratch copy with the vendored Lean 4.15.0 |
| Commit `7424eb6` is one line in `decisions.jsonl` | Confirmed [F] | `git show --stat 7424eb6`: 1 file, +1 line, message "withdraw the conflated 39% comparator" |
| Mathlib cache of 5,527 files, 4.0 GB was logged | Confirmed [F] | `decisions.jsonl` entry 260 |
| 122 Mathlib oleans remain in `.lean-toolchain-local` | Confirmed [F] | `find ... -name '*.olean' | wc -l` gives 122 |
| Manifest rev `9837ca9d` is Mathlib tag `v4.15.0` | Confirmed [F] | `gh api .../git/ref/tags/v4.15.0` |
| Hoeffding exists in current Mathlib and not in the pin | Confirmed [F] | `Mathlib/Probability/Moments/SubGaussian.lean` is absent at `v4.15.0` and present at `v4.34.1`; `hasSubgaussianMGF_of_mem_Icc` (line 857), `measure_sum_ge_le_of_iIndepFun` (line 778), `measure_sum_ge_le_of_hasCondSubgaussianMGF` (line 921) |
| Hypergeometric difference identity `U(K+1,x)−U(K,x)=C(K,x−1)C(N−K−1,n−x)` | Confirmed [F] | calculated: 52,650 cases with N<25, 0 violations (the earlier run used 5,760 cases) |
| The documentation does not cite the Astra set | **Wrong in part** [F] | the label "ASTRA" and "T1..T7" occur nowhere in `documentation/` or `PS`. The content of T3, T6 and the IPW half of T7 does: E04:442–484, PS `supplement/D-statistics.tex:50–105`, PS `supplement/formal/M-calibration-diagnostics.tex:157`. Only the Hoeffding halves of T1 and T7, and T2 and T4, appear nowhere outside `.xtalk`. |
| `pow_le_pow_left` is deprecated | Stronger now [F] | at `v4.34.1` no alias exists; the lemma is `pow_le_pow_left₀` (`Mathlib/Algebra/Order/GroupWithZero/Basic.lean:514`) |

Consequence [J]: the existing Lean file is closer to the documentation than the previous assessment said. The three documented items (hypergeometric inversion, exploration floor, IPW identity) are the right ones to finish first.

## 2. Mathematical statements the model's correctness arguments rest on

### 2.1 Rubric

- **V** (value to the scientific argument), 1 to 5 [J]. Base 4 when the statement licenses a quantitative claim that a campaign decision uses. Base 3 when it supports a design choice or a gate. Base 2 for numerical or bookkeeping facts. Add 1 when the vault records an error, a withdrawn form, or a conflict in that statement.
- **F** (feasibility in Lean 4 with Mathlib@v4.34.1), 1 to 5 [J]. 5: a few days, Mathlib has the pieces. 4: one to two weeks. 3: three to five weeks. 2: two to three months or a new library. 1: research-grade.
- **Rank key**: V times F. Ties go to the higher V, then to coverage of the six families you named (flow matching, generator matching, unbalanced transport, split-leakage exclusion, conformal risk control, SMC).

Generator matching has no labelled statement anywhere in the vault. MF:486 cites it for the rate-matrix forward equation (row S30 below).

### 2.2 Inventory

Rows are sorted by V times F, then by V, then by ID. The IDs S01 to S48 are labels, not ranks.

| ID | Statement | Location | V | F | Note |
|---|---|---|---|---|---|
| S01 | P4(a): expected loss at the CRC threshold is at most alpha under exchangeability | E07:209–222 (rule 217–221, equivalent form 224); MF:1625; PS `supplement/D-statistics.tex:3` (`thm:crc`) | 5 | 4 | The vault records a left-continuity counterexample (E07:229–233). Mathlib has no exchangeability. |
| S02 | Hypergeometric tail is monotone in K; inversion endpoints H_L, H_U have one-sided coverage; audit table N=2000, n=40 | E04:471–484; PS `supplement/D-statistics.tex:50–70` (table 62–68); Lean T3 | 5 | 4 | Final audit statistic of the campaign. Monotonicity is an open gap in `decisions.jsonl` 263. Table reproduced exactly (section 2.4, F7). |
| S05 | P1(a)*: `lambda_min(Sigma) >= (tau-d eta)_+^2 - delta - sqrt((d-1) kappa)` | MF:440–468; PS `supplement/B-representation.tex:8`; E04:242–257 | 4 | 5 | A refuted earlier form is recorded (MF:456). Gate F-J3 relies on it. |
| S06 | IPW identity and exploration floor: miss probability at most `(1-eps a)^n`, `(63/64)^160 = 0.0805` | E04:442–460; PS `supplement/D-statistics.tex:73–88`; PS `supplement/formal/M-calibration-diagnostics.tex:157`; Lean T6, T7 | 4 | 4 | Lean proves arithmetic only. The IPW hypothesis in Lean (`p>0` everywhere) is stronger than the documented one (`p>0` where `u>0`). |
| S07 | Conditional flow matching: conditional mean minimises the squared error; FM and CFM losses differ by a constant | MF:211–241; PS `supplement/A-geometry.tex:20` (`thm:cfm`); PS `supplement/formal/H-score-flow-proofs.tex:8,29` | 4 | 4 | Training objective of the model. |
| S03 | P2 Theorem 1: `E[Z_hat_M] = Z_M` for every adapted resampling schedule with mean-unbiased offspring | MF:617–696; PS `supplement/C-particles-transport.tex:3`; PS `chapters/formal/17-uot-smc.tex:176`; XT `proof-p2` Thm 1 | 5 | 3 | Three conflicts recorded in 2.4 (F1, F2, F3). Finite-state version first. |
| S11 | P3(b) regularisation-gap sandwich; generalised KL is non-negative | MF:985–994, 896–905; PS `supplement/C-particles-transport.tex:177` | 3 | 5 | `InformationTheory.klFun` exists in Mathlib. |
| S12 | Path-leakage exclusion: whole connected components per split give no train–test path | PS `chapters/02-data.tex:83`; PS `chapters/biology/16-data-provenance.tex:147`; DR:331, 362–374 | 3 | 5 | Covers the combinatorial part only. Whether the A1–A4 thresholds define the right relation stays outside Lean. |
| S13 | P4(b): `E_Q[L] <= min(W alpha, B)` | E07:282–316; PS `supplement/D-statistics.tex:32`; PS `chapters/formal/18-multiobjective-calibration.tex:166` | 3 | 5 | One change of measure. States the vacuity point `W >= B/alpha`. |
| S16 | MGDA common descent in the decoder metric | MF:1262–1287; PS `chapters/05-steering.tex:195`; PS `supplement/A-geometry.tex:78`; PS `supplement/formal/J-decision-statistics-proofs.tex:34,73` | 3 | 5 | `norm_eq_iInf_iff_real_inner_le_zero` gives the projection inequality. |
| S17 | `G_phi` symmetric positive definite; spectral bounds | MF:823–831; PS `supplement/formal/K-decoder-metric.tex:28` | 3 | 5 | `Matrix.PosDef.add_posSemidef`, `PosSemidef.conjTranspose_mul_mul_same`. |
| S18 | `F_cov` is monotone submodular | MF:1167–1190; PS `chapters/09-portfolio.tex:19`; PS `supplement/D-statistics.tex:91` | 3 | 5 | `Real.strictConcaveOn_log_Ioi`. |
| S22 | Gaussian-path and linear-path velocities; block-clock chain rule; worked examples | MF:245–283, 316–374 | 3 | 5 | Calculus and `field_simp`. |
| S28 | ODE and CNF error bounds (discrete Grönwall) | PS `chapters/formal/16-score-diffusion-cnf.tex:273`; PS `supplement/formal/L-numerical-stability.tex:50` | 3 | 5 | `discrete_gronwall` exists (`DiscreteGronwall.lean:79`). |
| S08 | (H5) = Gerber–Chopin–Whiteley (H2): little-o rate, second-moment bound, summable tail | MF:698–709; XT `proof-p2` (H4),(H5); PS `chapters/formal/17-uot-smc.tex:297–317` | 4 | 3 | Milestone M4. MF:701 differs from the source (2.4, F4). |
| S09 | Flow of a Lipschitz equivariant field commutes with rigid motions | PS `chapters/formal/15-equivariant-geometry.tex:12,32`; MF:124 | 3 | 4 | `ODE_solution_unique_univ`. |
| S10 | Density bookkeeping under chart and unit rescaling: `log p_phys = log p_q - d_x log l0 - n sum log sigma` | MF:394–405, 82–122; PS `supplement/A-geometry.tex:3,11`; PS `chapters/formal/16-score-diffusion-cnf.tex:229` | 3 | 4 | Haar-measure scaling lemmas exist. |
| S20 | Entropic ambiguity identity and bounds | MF:1023–1060; PS `supplement/A-geometry.tex:93` | 3 | 4 | Gibbs inequality, finite sums. |
| S21 | Hutchinson probes: unbiased trace; variances | MF:1450–1474; PS `chapters/formal/16-score-diffusion-cnf.tex:239` | 3 | 4 | Finite expectation over sign vectors. |
| S23 | Chart isometry `A A^T = I` on centred configurations | MF:82–122; PS `supplement/A-geometry.tex:3`; PS `supplement/formal/G-geometry-proofs.tex:29–53` | 3 | 4 | Linear algebra. |
| S26 | Split-conformal rank bound | PS `supplement/formal/J-decision-statistics-proofs.tex:126` | 3 | 4 | Shares the exchangeability definition with S01. |
| S27 | Clopper–Pearson endpoint coverage; zero-failure bound `1 - alpha^(1/n)` | MF:1533–1575; PS `supplement/D-statistics.tex:46`; PS `supplement/formal/M-calibration-diagnostics.tex:71` | 3 | 4 | Mathlib has `ProbabilityTheory.binomial`. No incomplete beta function. |
| S36 | Jensen bias of `log Z_hat` (worked example) | MF:696; PS `supplement/C-particles-transport.tex:22–41` | 3 | 4 | |
| S37 | Zero-variance twisting | PS `chapters/formal/17-uot-smc.tex:409` | 3 | 4 | False as stated (2.4, F1). Correct, then formalize. |
| S40 | ESS bounds; ESS and coefficient of variation | MF:711–719; PS `chapters/formal/17-uot-smc.tex:341–357`; PS `supplement/formal/I-transport-particle-proofs.tex:141` | 2 | 5 | |
| S41 | BAI = yield times admitted defect rate | PS `chapters/08-risk.tex:149` | 2 | 5 | |
| S42 | Log-sum-exp shift; truncation mass | PS `supplement/formal/L-numerical-stability.tex:121,185` | 2 | 5 | |
| S43 | Dimension counts `D = 11 n_e - 3` or `11 n_e` | MF:137–160 | 2 | 5 | |
| S19 | Greedy `(1-1/e)` guarantee | PS `supplement/D-statistics.tex:101–105` | 3 | 3 | No submodular theory in Mathlib. |
| S24 | P1(b)*: excess risk at most `M sqrt(2 I(X;Y\|h))` | E04:261–269; PS `supplement/B-representation.tex:162` | 3 | 3 | Mathlib has no Pinsker inequality and no conditional mutual information. Finite alphabets first. |
| S25 | P3(a): existence, uniqueness, positivity of the contact plan | MF:980–983; PS `chapters/formal/17-uot-smc.tex:40`; PS `supplement/C-particles-transport.tex:153` | 3 | 3 | `strictConvexOn_klFun`; coercivity argument by hand. |
| S29 | Flow existence, uniqueness, pushforward, continuity equation | MF:186–197 | 3 | 3 | ODE half is easy. The continuity equation in weak form is not. |
| S30 | Rate matrix: row sums zero; forward equation | MF:472–486 | 3 | 3 | Closest item to generator matching. `exp(uQ)` stays stochastic. |
| S31 | Conditional-to-marginal score identity (Tweedie) | MF:515–541; PS `supplement/A-geometry.tex:39`; PS `chapters/formal/16-score-diffusion-cnf.tex:83` | 3 | 3 | Differentiation of a Gaussian convolution. |
| S35 | Horizontal projector; divergence invariance under orthogonal charts | PS `chapters/formal/15-equivariant-geometry.tex:226,285` | 3 | 3 | |
| S04 | Instantaneous change of variables; CNF log-density | MF:1404–1437; PS `supplement/formal/H-score-flow-proofs.tex:136` | 4 | 2 | `Matrix.det_exp` is a TODO in Mathlib (`MatrixExponential.lean:59`). General case is research-grade. |
| S44 | Exact binomial power and MDE table | FR:95–125; `check_numerics.py:297–331` | 2 | 4 | Kernel arithmetic. |
| S45 | Brier decomposition; grid union bound; delta method; Lipschitz propagation | PS `supplement/formal/M-calibration-diagnostics.tex:24,118`; PS `supplement/formal/J-decision-statistics-proofs.tex:151`; PS `chapters/formal/18-multiobjective-calibration.tex:108` | 2 | 4 | |
| S47 | Prediction-bridge counterexample `L_pred = 0`, `I = H(Y)` | E04:277–285; PS `supplement/B-representation.tex:182` | 2 | 4 | |
| S32 | Decoder factorisation over mixed reference measures | MF:378–405 | 3 | 2 | Definition-level bookkeeping. |
| S33 | Ville inequality, e-process, e-BH | MF:1579–1595; PS `supplement/formal/J-decision-statistics-proofs.tex:232` | 3 | 2 | Mathlib has Doob's `maximal_ineq` for submartingales only. Marked a separate research interface (MF:1597). |
| S34 | UOT dual, Sinkhorn scaling, Danskin envelope | PS `chapters/formal/17-uot-smc.tex:58,124`; PS `supplement/formal/I-transport-particle-proofs.tex:8,51` | 3 | 2 | No optimal-transport library in Mathlib. |
| S48 | Round-trip and insertion stability of the IMGT representation | PS `supplement/B-representation.tex:190–198`; PS `chapters/biology/15-immunoglobulin-representation.tex:145,290` | 3 | 2 | A property of software, better covered by property tests. |
| S46 | Pareto scalarization; KKT for Pareto points | PS `chapters/formal/18-multiobjective-calibration.tex:10`; PS `supplement/formal/J-decision-statistics-proofs.tex:104` | 2 | 3 | |
| S15 | SMC consistency and central limit theorem | PS `chapters/formal/17-uot-smc.tex:176,319` | 4 | 1 | Research-grade. |
| S38 | Probability-flow ODE shares marginals; time reversal; Fokker–Planck cancellation | MF:543–566; PS `supplement/A-geometry.tex:62`; PS `chapters/formal/16-score-diffusion-cnf.tex:40,177` | 4 | 1 | Mathlib has a Brownian-motion predicate (`BrownianMotion/Basic.lean`) and no stochastic integral. |
| S14 | Normalised-estimator bias constant `c = 4 w^2 sum Z_j^-2` | MF:702–704; XT `proof-p2` Thm 3 | 3 | 1 | Cited from the literature. MF says the constant is unusable. |
| S39 | KL-ball duality; Wasserstein duality | MF:1079–1130; PS `supplement/A-geometry.tex:107–117` | 2 | 1 | Wasserstein duality is a cited theorem. |

Items with no statement to formalize (open in the documentation) [F]: correctness of the controlled pushforward under deterministic guidance (MF:605–615), a composed end-to-end guarantee (MF:1633, 1641), realisability rounding of the contact plan (P3(c), withdrawn at MF:996–1001).

Numerical checks already in the vault (7 propositions, `check_numerics.py`): P1(a)*, P1(b)*, P2, P3, P4, power table, leakage predicate. They stay. A Lean theorem replaces a Monte-Carlo check only where the two agree on the same statement.

### 2.3 Top eight: statements and Mathlib lemmas

The rank key (V times F) puts S01, S02, S05 at 20 and S06, S07 at 16. Nine rows tie at 15: S03, S11, S12, S13, S16, S17, S18, S22, S28. S03 has the highest V and takes the sixth place. The two remaining places go to S11 (unbalanced transport) and S12 (leakage exclusion), so that every family you named has a statement. S13, S16, S17, S18, S22 and S28 form the cheap block (see the end of this section). Top eight: S01, S02, S05, S06, S07, S03, S11, S12. A ninth block (S08, the (H5) condition, key 12) is given because milestone M4 needs it.

Common preamble:

```lean
import Mathlib.MeasureTheory.Integral.Bochner.Basic
open MeasureTheory ProbabilityTheory Finset
open scoped ENNReal NNReal BigOperators Topology
```

Statements live as theorems in the file where they will be proved. Until then they live as `def X_statement : Prop := ...` in `Omniverso/Statements/`, so the repository gate (which refuses `sorry`) keeps passing. A theorem `X : X_statement` is added when a proof exists.

#### S01. Conformal risk control, finite grid (P4(a))

Hypothesis map: (H1) right-continuity is vacuous on a finite grid. (H2) is `hanti`. (H3) is `hbdd` and `hsafe`. (H4) is `ExchangeableLosses`. The continuous-grid case with right-continuity is a later extension.

```lean
namespace Omniverso.CRC

def ExchangeableLosses {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω)
    {n m : ℕ} (L : Fin (n+1) → Ω → (Fin (m+1) → ℝ)) : Prop :=
  ∀ σ : Equiv.Perm (Fin (n+1)),
    μ.map (fun ω i => L (σ i) ω) = μ.map (fun ω i => L i ω)

noncomputable def lambdaHat {n m : ℕ} (α B : ℝ) (r : Fin n → Fin (m+1) → ℝ) : Fin (m+1) := by
  classical
  exact if h : ∃ j, (∑ i, r i j + B) / (n + 1) ≤ α then
      (univ.filter fun j => (∑ i, r i j + B) / (n + 1) ≤ α).min'
        (by obtain ⟨j, hj⟩ := h; exact ⟨j, by simpa using hj⟩)
    else Fin.last m

theorem crc_marginal_risk_le {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω)
    [IsProbabilityMeasure μ] {n m : ℕ} (L : Fin (n+1) → Ω → (Fin (m+1) → ℝ)) (α B : ℝ)
    (hmeas : ∀ i j, Measurable fun ω => L i ω j)
    (hexch : ExchangeableLosses μ L)
    (hanti : ∀ i ω, Antitone (L i ω))
    (hbdd  : ∀ i ω j, 0 ≤ L i ω j ∧ L i ω j ≤ B)
    (hsafe : ∀ i ω, L i ω (Fin.last m) ≤ α) :
    ∫ ω, L (Fin.last n) ω (lambdaHat α B fun i j => L i.castSucc ω j) ∂μ ≤ α
```

Proof outline [J]: the look-ahead threshold `lambda*` (average over all n+1 losses) is symmetric. Every grid point accepted by `lambdaHat` is accepted by `lambda*`, so `lambdaHat >= lambda*`. Antitone gives `L_n(lambdaHat) <= L_n(lambda*)`. Exchangeability gives `E L_n(lambda*) = E (1/(n+1)) sum_i L_i(lambda*)`, which is at most alpha. `hsafe` makes `lambda*` exist.

Mathlib lemmas (all at tag `v4.34.1`):

- `MeasureTheory.Measure.map_map` (`MeasureTheory/Measure/Map.lean:208`), `MeasureTheory.integral_map` (`MeasureTheory/Integral/Bochner/Basic.lean:1076`), `integral_map_equiv` (`:1100`), `integral_mono` (`:667`).
- `MeasureTheory.integral_finsetSum`. The old name `integral_finset_sum` is a deprecated alias since 2026-04-08 (`Bochner/Basic.lean:253`).
- `Finset.min'_le`, `Finset.le_min'` (`Mathlib/Data/Finset/Max.lean`), `Fin.sum_univ_castSucc` (generated from `Fin.prod_univ_castSucc`, `Algebra/BigOperators/Fin.lean:84`), `Equiv.swap`.
- `measurableSet_le` (`MeasureTheory/Constructions/BorelSpace/Order.lean:172`) for measurability of the threshold.
- Exchangeability is not in Mathlib@v4.34.1 [F]: a case-insensitive search for "exchangeab" over the whole clone returns no match. The word "submodular" occurs only in three matroid-rank and additive-combinatorics files (`Combinatorics/Matroid/Rank/ENat.lean`, `.../Cardinal.lean`, `Combinatorics/Additive/VerySmallDoubling.lean`), so S18 and S19 need their own definition of a submodular set function.

#### S02. Hypergeometric inversion and the audit table

`hyperTerm`, `hyperUpperTail`, `hyperLowerTail`, `hyperTotal`, `hyperTail_split` already exist in `Theorems.lean` and are kept.

```lean
namespace Omniverso.Hypergeometric

theorem hyperUpperTail_succ {N n x K : ℕ} (hK : K < N) (hx : 1 ≤ x) :
    hyperUpperTail N (K + 1) n x
      = hyperUpperTail N K n x + K.choose (x - 1) * (N - K - 1).choose (n - x)

theorem hyperUpperTail_monotoneOn {N n x : ℕ} :
    MonotoneOn (fun K => hyperUpperTail N K n x) (Set.Iic N)

noncomputable def Klow (N n : ℕ) (δ : ℝ) (x : ℕ) : ℕ :=
  sInf {K | K ≤ N ∧ δ * (N.choose n) ≤ hyperUpperTail N K n x}
noncomputable def Kup (N n : ℕ) (δ : ℝ) (x : ℕ) : ℕ :=
  sSup {K | K ≤ N ∧ δ * (N.choose n) ≤ hyperLowerTail N K n x}

theorem klow_coverage {N n K : ℕ} (hK : K ≤ N) {δ : ℝ} (h0 : 0 ≤ δ) (h1 : δ ≤ 1) :
    ∑ x ∈ (range (n + 1)).filter (fun x => K < Klow N n δ x), (hyperTerm N K n x : ℝ)
      ≤ δ * (N.choose n)

theorem kup_coverage {N n K : ℕ} (hK : K ≤ N) {δ : ℝ} (h0 : 0 ≤ δ) (h1 : δ ≤ 1) :
    ∑ x ∈ (range (n + 1)).filter (fun x => Kup N n δ x < K), (hyperTerm N K n x : ℝ)
      ≤ δ * (N.choose n)

/-- PS supplement/D-statistics.tex:62–68, replayed with exact natural-number arithmetic -/
theorem audit_table_2000_40 :
    (Kup 2000 40 (1/20) 0 = 142) ∧ (Kup 2000 40 (1/20) 1 = 224) ∧ (Kup 2000 40 (1/20) 4 = 426) ∧
    (Kup 2000 40 (1/20) 7 = 604) ∧ (Kup 2000 40 (1/20) 10 = 771) ∧
    (Klow 2000 40 (1/20) 1 = 3) ∧ (Klow 2000 40 (1/20) 4 = 71) ∧
    (Klow 2000 40 (1/20) 7 = 172) ∧ (Klow 2000 40 (1/20) 10 = 287)
```

Mathlib lemmas: `Nat.choose_succ_succ'` (`Data/Nat/Choose/Basic.lean:66`), `Nat.add_choose_eq` (`Data/Nat/Choose/Vandermonde.lean:31`), `Nat.sInf_mem` (`Order/Lattice/Nat.lean:75`), `Nat.sInf_le` (`:86`), `Finset.sum_comm`, `Finset.sum_le_sum`. Mathlib has no hypergeometric distribution [F]: the only matches are the hypergeometric function files `OrdinaryHypergeometric.lean`, `RegularizedHypergeometric.lean`, `Analytic/Binomial.lean`.

The table replay needs `Nat.choose 2000 40`. No `norm_num` extension for `Nat.choose` exists in `Mathlib/Tactic/NormNum` [F]. Rewrite through `Nat.choose_eq_descFactorial_div_factorial` and evaluate `Nat.descFactorial` in the kernel (40-term product).

#### S05. Non-collapse bound (P1(a)*)

Hypothesis (H3) `B >= d+1` is not needed for the inequality. It decides only when the right side can be positive [F: the TeX proof, `supplement/B-representation.tex:14–26`, never uses it].

```lean
namespace Omniverso.Representation
open Matrix

theorem noncollapse_lower_eigenvalue {d : ℕ} (hd : 1 ≤ d)
    (S : Matrix (Fin d) (Fin d) ℝ) (hS : S.PosSemidef)
    (τ δ η κ : ℝ) (hτ : 0 < τ) (hδ : 0 < δ) (hη : 0 ≤ η) (hκ : 0 ≤ κ)
    (hvar : (∑ i, max 0 (τ - Real.sqrt (S i i + δ))) / d ≤ η)
    (hcov : (∑ i, ∑ j ∈ univ.erase i, (S i j) ^ 2) / d ≤ κ) :
    ∀ i, (max 0 (τ - d * η)) ^ 2 - δ - Real.sqrt ((d - 1) * κ) ≤ hS.isHermitian.eigenvalues i
```

Proof outline [J]: Weyl's inequality is absent from Mathlib (no matches for "Weyl" in matrix files; no Courant–Fischer). Avoid it. For a unit vector v, `v^T O v = sum_{i<>j} O_ij v_i v_j`. Cauchy–Schwarz gives `|v^T O v| <= ||O||_F sqrt(1 - sum v_i^4)`, and `sum v_i^4 >= 1/d`. So `|v^T O v| <= sqrt((d-1)/d) ||O||_F <= sqrt((d-1) kappa)`. Apply to the eigenvector that attains each eigenvalue.

Mathlib lemmas: `Matrix.IsHermitian.eigenvalues_eq` (`Analysis/Matrix/Spectrum.lean:148`: eigenvalue equals `re (star v ⬝ A v)`), `Matrix.IsHermitian.mulVec_eigenvectorBasis` (`:75`), `OrthonormalBasis.orthonormal`, `Matrix.PosSemidef.diag_nonneg` (`LinearAlgebra/Matrix/PosDef.lean:139`), `Finset.sum_mul_sq_le_sq_mul_sq` (`Algebra/Order/BigOperators/Ring/Finset.lean:171`), `Finset.sq_sum_le_card_mul_sum_sq` (`Algebra/Order/Chebyshev.lean:144`), `Real.sqrt_le_sqrt`.

#### S06. IPW identity and exploration floor

```lean
namespace Omniverso.Exploration

theorem ipw_unbiased {α : Type*} [Fintype α] (u p ℓ : α → ℝ)
    (hu : ∀ x, 0 ≤ u x) (hp : ∀ x, 0 ≤ p x) (hp1 : ∑ x, p x = 1)
    (hsupp : ∀ x, 0 < u x → 0 < p x) :
    ∑ x, p x * ((u x / p x) * ℓ x) = ∑ x, u x * ℓ x

theorem miss_prob_le_pow {Ω : Type*} {mΩ : MeasurableSpace Ω} (μ : Measure Ω)
    [IsProbabilityMeasure μ] (ℱ : Filtration ℕ mΩ) (E : ℕ → Set Ω) (q : ℝ)
    (hq0 : 0 ≤ q) (hq1 : q ≤ 1)
    (hE : ∀ j, MeasurableSet[ℱ (j + 1)] (E j))
    (hfloor : ∀ j, ∀ᵐ ω ∂μ, q ≤ (μ[(E j).indicator (fun _ => (1 : ℝ)) | ℱ j]) ω) (n : ℕ) :
    μ.real (⋂ j ∈ Finset.range n, (E j)ᶜ) ≤ (1 - q) ^ n
```

Corollaries: `<= exp(-n q)` (use `Real.one_sub_le_exp_neg` or `Real.one_sub_div_pow_le_exp_neg`, `Analysis/Complex/Exponential.lean:640,643`), then the existing `T6_exact_rational` for `q = 1/64`, `n = 160`.

Proof outline [J]: induction on n. `1_{A_{n+1}} = 1_{A_n} (1 - 1_{E_n})` with `A_n` in `ℱ n`. Take expectations with `setIntegral_condExp` and use `hfloor`.

Mathlib lemmas: `MeasureTheory.setIntegral_condExp` (`Function/ConditionalExpectation/Basic.lean:232`), `condExp_indicator` (`.../Indicator.lean:75`), `MeasureTheory.condExp_condExp_of_le` (`.../Basic.lean:345`), `condExp_mul_of_stronglyMeasurable_left` (`.../PullOut.lean:245`).

#### S07. Conditional flow matching: Pythagoras and constant offset

```lean
namespace Omniverso.FlowMatching

theorem cfm_pythagoras {Ω E : Type*} {mΩ : MeasurableSpace Ω} (μ : Measure Ω)
    [IsProbabilityMeasure μ] [NormedAddCommGroup E] [InnerProductSpace ℝ E] [CompleteSpace E]
    [MeasurableSpace E] [BorelSpace E] [SecondCountableTopology E]
    {Q B : Ω → E} (hQ : Measurable Q) (hB : MemLp B 2 μ)
    {v : E → E} (hv : Measurable v) (hvQ : MemLp (fun ω => v (Q ω)) 2 μ) :
    ∫ ω, ‖v (Q ω) - B ω‖ ^ 2 ∂μ
      = ∫ ω, ‖v (Q ω) - (μ[B | MeasurableSpace.comap Q ‹MeasurableSpace E›]) ω‖ ^ 2 ∂μ
        + ∫ ω, ‖(μ[B | MeasurableSpace.comap Q ‹MeasurableSpace E›]) ω - B ω‖ ^ 2 ∂μ
```

Corollary: `L_CFM(θ) = L_FM(θ) + C` with `C` independent of `θ`, so the two gradients agree wherever both are differentiable (MF:236–237). The weak continuity equation in `thm:cfm` (second sentence) is a separate statement (S29).

Mathlib lemmas: `MeasureTheory.condExpL2` is the orthogonal projection onto `lpMeas` (`.../CondexpL2.lean:68`), `inner_condExpL2_left_eq_right` (`:106`), and the orthogonal-projection Pythagoras lemmas in `Analysis/InnerProductSpace/Projection/`. `condExp` and `condExpL2` agree a.e. on `L²`.

#### S03. SMC unbiasedness, finite state (P2 Theorem 1)

Finite state makes (H2) automatic, because the weights take finitely many values in `ℝ≥0∞`. The carried-weight reading of MF:676 is fixed in the definitions: the per-step factor uses the normalised carried weights (uniform right after a resample). MF writes "normalised previous weights" for two different objects (MF:657 and MF:676). The Lean definition has to choose, and this one is the only one for which the displayed reduction to the unweighted mean holds.

```lean
namespace Omniverso.SMC

structure FKModel (S : Type) [Fintype S] (M : ℕ) where
  p0 : S → ℝ≥0∞
  K R : Fin M → S → S → ℝ≥0∞
  Ψ : Fin M → S → S → ℝ≥0∞
  p0_sum : ∑ q, p0 q = 1
  K_sum : ∀ j q, ∑ q', K j q q' = 1
  R_sum : ∀ j q, ∑ q', R j q q' = 1
  ac : ∀ j q q', K j q q' ≠ 0 → R j q q' ≠ 0

variable {S : Type} [Fintype S] {M : ℕ}

def FKModel.ω (m : FKModel S M) (j : Fin M) (q q' : S) : ℝ≥0∞ :=
  m.Ψ j q q' * (m.K j q q' / m.R j q q')

def FKModel.γ (m : FKModel S M) (φ : S → ℝ≥0∞) : ℝ≥0∞ :=
  ∑ q : Fin (M + 1) → S, m.p0 (q 0) *
    (∏ j : Fin M, m.K j (q j.castSucc) (q j.succ) * m.Ψ j (q j.castSucc) (q j.succ))
      * φ (q (Fin.last M))

structure Resampler (Np : ℕ) where
  law : (Fin Np → ℝ≥0∞) → (Fin Np → Fin Np) → ℝ≥0∞
  law_sum : ∀ w, ∑ A, law w A = 1
  unbiased : ∀ w, ∑ i, w i = 1 → ∀ i,
    ∑ A, law w A * (univ.filter fun k => A k = i).card = Np * w i

structure Cloud (S : Type) (Np : ℕ) where
  x : Fin Np → S
  w : Fin Np → ℝ≥0∞
  ẑ : ℝ≥0∞

noncomputable def stepE {Np : ℕ} (m : FKModel S M) (res : Resampler Np)
    (trig : Fin M → (Fin Np → S) → (Fin Np → ℝ≥0∞) → Bool) (j : Fin M)
    (F : Cloud S Np → ℝ≥0∞) (s : Cloud S Np) : ℝ≥0∞ :=
  let branch (A : Fin Np → Fin Np) (w' : Fin Np → ℝ≥0∞) : ℝ≥0∞ :=
    ∑ y : Fin Np → S, (∏ k, m.R j (s.x (A k)) (y k)) *
      F ⟨y, fun k => w' k * m.ω j (s.x (A k)) (y k),
         s.ẑ * ∑ k, (w' k / ∑ l, w' l) * m.ω j (s.x (A k)) (y k)⟩
  if trig j s.x s.w then
    ∑ A, res.law (fun k => s.w k / ∑ l, s.w l) A * branch A (fun _ => 1 / Np)
  else branch id s.w

-- runE: expectation over the iid initial cloud (w = 1/Np, ẑ = 1) iterated through stepE for j = 0..M-1

theorem smc_unbiased (m : FKModel S M) {Np : ℕ} (hNp : 1 ≤ Np) (res : Resampler Np)
    (trig : Fin M → (Fin Np → S) → (Fin Np → ℝ≥0∞) → Bool) (φ : S → ℝ≥0∞) :
    runE m res trig (fun s => s.ẑ * ∑ k, (s.w k / ∑ l, s.w l) * φ (s.x k)) = m.γ φ
```

The trigger depends on the current cloud and carried weights. That covers the registered ESS rule. Triggers that read the whole past are an extension. The convention for all-zero weights (hard failure in MF:711) is settled in M3b.

Proof outline [J]: induction on steps with the tower property. In the resample branch use `Resampler.unbiased`. In the keep branch the carried weights pass through unchanged. A negative control lemma proves the unweighted product is biased: MF:678 example, `2.375 ≠ 2.5` (hand-checked: clouds (0,0), mixed, (1,1) give 1, 2.25, 4).

Mathlib lemmas: `Finset.sum_comm`, `Finset.mul_sum`, `Finset.prod_sum`, `ENNReal.mul_div_cancel`. Mathlib has no particle-filter or Feynman–Kac material.

#### S11. Unbalanced contact plan: gap sandwich (P3(b))

```lean
namespace Omniverso.Transport
open InformationTheory

noncomputable def gkl {ι : Type*} [Fintype ι] (u v : ι → ℝ) : ℝ :=
  ∑ i, (u i * Real.log (u i / v i) - u i + v i)

theorem gkl_nonneg {ι : Type*} [Fintype ι] {u v : ι → ℝ}
    (hu : ∀ i, 0 ≤ u i) (hv : ∀ i, 0 < v i) : 0 ≤ gkl u v

noncomputable def uotObj {nR nE : ℕ} (C : Matrix (Fin nR) (Fin nE) ℝ) (μR : Fin nR → ℝ)
    (μE : Fin nE → ℝ) (ρ ε : ℝ) (Γ : Matrix (Fin nR) (Fin nE) ℝ) : ℝ :=
  ∑ i, ∑ j, C i j * Γ i j
    + ρ * gkl (fun i => ∑ j, Γ i j) μR + ρ * gkl (fun j => ∑ i, Γ i j) μE
    + ε * gkl (fun p : Fin nR × Fin nE => Γ p.1 p.2) (fun p => μR p.1 * μE p.2)

theorem uot_gap_sandwich {nR nE : ℕ} {C : Matrix (Fin nR) (Fin nE) ℝ}
    {μR : Fin nR → ℝ} {μE : Fin nE → ℝ} (hμR : ∀ i, 0 < μR i) (hμE : ∀ j, 0 < μE j)
    {ρ ε : ℝ} (hρ : 0 < ρ) (hε : 0 < ε) {Γε Γ0 : Matrix (Fin nR) (Fin nE) ℝ}
    (hΓε : IsMinOn (uotObj C μR μE ρ ε) {Γ | ∀ i j, 0 ≤ Γ i j} Γε)
    (hΓ0 : IsMinOn (uotObj C μR μE ρ 0) {Γ | ∀ i j, 0 ≤ Γ i j} Γ0) :
    let gap := uotObj C μR μE ρ ε Γε - uotObj C μR μE ρ 0 Γ0
    let H := fun Γ => gkl (fun p : Fin nR × Fin nE => Γ p.1 p.2) (fun p => μR p.1 * μE p.2)
    ε * H Γε ≤ gap ∧ gap ≤ ε * H Γ0 ∧ 0 ≤ gap
```

Mathlib lemmas: `InformationTheory.klFun` and `klFun_nonneg` (`InformationTheory/KullbackLeibler/KLFun.lean:53,149`), `strictConvexOn_klFun` (`:62`), `klFun_eq_zero_iff` (`:151`), `Real.strictConvexOn_mul_log` (`Analysis/SpecialFunctions/Log/NegMulLog.lean:137`). The sandwich itself is the two optimality inequalities of MF:992. The count-measure sign break (MF:992) becomes a second theorem that drops the `-u+v` terms and exhibits the negative gap.

#### S12. Path-leakage exclusion

```lean
namespace Omniverso.Splits
open SimpleGraph

theorem path_leakage_exclusion {V P : Type*} (G : SimpleGraph V)
    (part : V → P) (hpart : ∀ u v, G.Reachable u v → part u = part v)
    {train test : P} (hne : train ≠ test) :
    ∀ u v, part u = train → part v = test → ¬ G.Reachable u v

theorem split_by_components {V P : Type*} (G : SimpleGraph V) (split : G.ConnectedComponent → P) :
    ∀ u v, G.Reachable u v → split (G.connectedComponentMk u) = split (G.connectedComponentMk v)

theorem union_graph_edges {V P : Type*} (G₁ G₂ G₃ G₄ : SimpleGraph V) (part : V → P)
    (h : ∀ G ∈ ({G₁, G₂, G₃, G₄} : Set (SimpleGraph V)), ∀ u v, G.Adj u v → part u = part v) :
    ∀ u v, (G₁ ⊔ G₂ ⊔ G₃ ⊔ G₄).Reachable u v → part u = part v
```

Mathlib lemmas: `SimpleGraph.ConnectedComponent.eq` (`Combinatorics/SimpleGraph/Connectivity/Connected.lean:429`), `SimpleGraph.Reachable`, `SimpleGraph.sup_adj`. Effort under one person-day. The theorem says nothing about whether the A1–A4 thresholds (DR:304–331) capture the leakage that matters. MF:1638 already lists the axes that remain uncovered.

#### S08 (needed for M4). The (H5) offspring-deviation condition

Source: Gerber, Chopin, Whiteley, Annals of Statistics 47(4), 2019, Theorem 1, condition (H2). The arXiv text (1707.01845, page 7) reads: `r_N` is little-o of `N / log N`, the second-moment bound is uniform over weights, and the tail probability of the largest deviation is summable over `N`. See 2.4, F4.

```lean
namespace Omniverso.Resampling
open Asymptotics Filter

structure ResamplingScheme where
  law : (N : ℕ) → (Fin N → ℝ) → Measure (Fin N → ℕ)
  prob : ∀ N z, IsProbabilityMeasure (law N z)
  total : ∀ N z, ∀ᵐ c ∂(law N z), ∑ i, c i = N
  unbiased : ∀ N z, (∀ i, 0 ≤ z i) → ∑ i, z i = 1 → ∀ i, ∫ c, (c i : ℝ) ∂(law N z) = N * z i

def Δ (N : ℕ) (z : Fin N → ℝ) (c : Fin N → ℕ) (n : Fin N) : ℝ := c n - N * z n
def Simplex (N : ℕ) : Set (Fin N → ℝ) := {z | (∀ i, 0 ≤ z i) ∧ ∑ i, z i = 1}

def GCW_H2 (ρ : ResamplingScheme) : Prop :=
  ∃ r : ℕ → ℝ, (∀ N, 0 ≤ r N) ∧
    (r =o[atTop] fun N : ℕ => (N : ℝ) / Real.log N) ∧
    (∀ᶠ N in atTop, ∀ z ∈ Simplex N,
        ∑ n, ∫ c, (Δ N z c n) ^ 2 ∂(ρ.law N z) ≤ r N * N) ∧
    Summable (fun N : ℕ => ⨆ z ∈ Simplex N,
        ((ρ.law N z) {c | ∃ n, r N < |Δ N z c n|}).toReal)

def collapseScheme : ResamplingScheme       -- all N offspring go to one ancestor drawn from z
theorem collapse_not_H2 : ¬ GCW_H2 collapseScheme

def systematicScheme : ResamplingScheme
theorem systematic_dev_le_one : ∀ N z, z ∈ Simplex N → ∀ᵐ c ∂(systematicScheme.law N z), ∀ n, |Δ N z c n| ≤ 1
theorem systematic_not_NA :   -- N = 4, z = (1,1,1,5)/8 (MF:709)
    systematicScheme.law 4 ![1/8, 1/8, 1/8, 5/8] {c | c 0 = 1 ∧ c 2 = 1} = 1/2
    ∧ systematicScheme.law 4 ![1/8, 1/8, 1/8, 5/8] {c | c 0 = 1} = 1/2
    ∧ systematicScheme.law 4 ![1/8, 1/8, 1/8, 5/8] {c | c 2 = 1} = 1/2
```

The last conjunct pair gives `1/2 ≠ 1/2 · 1/2`, the positive correlation of MF:709. `Asymptotics.IsLittleO` notation: `Mathlib/Analysis/Asymptotics/Defs.lean:173`. Multinomial satisfies (H2) with `r_N` growing; the proof needs Hoeffding for binomials (`measure_sum_ge_le_of_iIndepFun`). Negative association of the multinomial (Joag-Dev and Proschan) is not in Mathlib and stays research-grade.

#### Cheap block (V3, F5), scheduled with M2

S13 (P4(b)), S16 (MGDA), S17 (`G_phi`), S18 (submodularity), S22 (path velocities), S28 (Grönwall). Roughly 8 person-days together [J].

### 2.4 Findings made while reading (all [F] unless marked)

**F1. `thm:zero-variance` is false as stated.** PS `chapters/formal/17-uot-smc.tex:409–425` claims that with twisted kernels `M^h_k = M_k G_k h_k / h_{k-1}` the incremental weights equal 1 and `Var(Z_hat) = 0`. By the definition at line 172, `G~_k = G_k dM_k/dM~_k = h_{k-1}(x_{k-1}) / h_k(x_k)`. That equals 1 only when `h` is constant along the path. I enumerated a two-state model exactly (script `zerovar_check.py`, scratchpad). Incremental weights at k=1 are 83/40, 83/42, 103/80, 103/84. The product over the whole path is constant and equals `Z = 269/120`. With N = 2 and resampling at every step, `Z_hat` (product of per-step means, k = 1..K as in the TeX) has variance 0.2105 (calculated), not 0. What is true: the product of weights along a path telescopes to `Z`, so the no-resampling estimator `(1/N) sum_i prod_k w_k^i` has zero variance.

**F2. The TeX estimator and the MF estimator differ.** PS `chapters/formal/17-uot-smc.tex:183` defines `Z_hat = prod_k (1/N) sum_i w_k^i` and states unbiasedness for any conditionally unbiased resampling (line 177–187). Figure `fig:smc-update` (line 246) skips resampling on the "No (held)" branch. MF:678 shows by exact enumeration that the unweighted product is biased low when resampling is skipped (2.375 against 2.5). The TeX theorem does not say which weight `w_k^i` is. Lean forces the choice made in S03.

**F3. MF contradicts itself on `log Z_hat`.** MF:696 says Theorem 1 does not license an unbiased estimate of `log Z_M`. MF:1623 says Theorem 1 "licenses the log-weight normaliser field of the run record as an unbiased estimate of `log Z_M`".

**F4. (H5) as written in MF differs from its source.** MF:701 writes `r_N = O(N / log N)`. The arXiv source of Gerber, Chopin and Whiteley, Theorem 1 (H2), is `r_N = {\scriptscriptstyle\mathcal{O}}(N/\log N)`. Retrieved from `https://ar5iv.labs.arxiv.org/html/1707.01845` (TeX source of the formula); rendered page: `https://arxiv.org/pdf/1707.01845`, page 7.

Two text extractions of the PDF (the arXiv conversion and a PyMuPDF text layer) print the symbol as `O`, which explains the transcription. In the rendered page (3x crop) the glyph is a small script o, smaller than the surrounding capitals. I read the scriptscript-style calligraphic O as little-o [J]. The vault's own `XT/proof-p2` also states little-o.

MF:701 also omits two parts of (H2). The bound must hold uniformly over the weights, and `sum_N sup_z P(max_n |Delta_n| > r_N)` must be finite. `XT/proof-p2` has both.

**F5. The audit table says `r_N = O(1)` for multinomial and residual resampling.** MF:709 and `XT/proof-p2` give `r_N = O(1)` [F]. GCW verify (H2) for multinomial "using properties of the binomial distribution and Hoeffding's inequality" (arXiv page 8) [F]. For uniform weights each offspring count is close to Poisson(1), and the maximum of N such counts grows like `log N / log log N`. So `P(max |Delta| > r)` tends to 1 for every fixed `r`, and the summability in (H2) fails for bounded `r_N` [J]. Stratified (`|Delta| <= 2`) and systematic (`|Delta| <= 1`) resampling do have bounded `r_N` [F: arXiv pages 7 and 9].

**F6. Lean T7 uses a stronger hypothesis than the documentation.** `T7_ipw_expectation` requires `p x > 0` for all x (`Theorems.lean:344`). PS `supplement/D-statistics.tex:74` requires `p_j > 0` wherever `u_j > 0`.

**F7. The audit table is exact.** Exact rational arithmetic over `C(2000,40)` reproduces `H_U(k)` = 142, 224, 426, 604, 771 and `H_L(k)` = 0, 3, 71, 172, 287 for k = 0, 1, 4, 7, 10 at alpha = 0.05 (calculated, script `hyper_check.py`). They match PS `supplement/D-statistics.tex:63–67`.

**F8. (H3) of P1(a)\* is inert.** `B >= d+1` does not enter the proof (S05).

## 3. Toolchain and reproducible project

### 3.1 Current release (retrieved 2026-10-05)

| Item | Value | Source |
|---|---|---|
| Latest stable Lean release | `v4.34.1`, published 2026-09-24T20:24:21Z | `https://api.github.com/repos/leanprover/lean4/releases/latest`; `https://github.com/leanprover/lean4/releases/tag/v4.34.1` |
| Next release candidate | `v4.35.0-rc3`, 2026-09-24 | `https://github.com/leanprover/lean4/releases` |
| Lean version on Mathlib `master` | `leanprover/lean4:v4.35.0-rc3` | `https://github.com/leanprover-community/mathlib4/blob/master/lean-toolchain` |
| Mathlib tag for stable Lean | `v4.34.1`, commit `d13f23b723b8a846827a245b89c10fc7d3f11612`, committed 2026-09-24T20:34:32Z, message "chore: bump toolchain to v4.34.1" | `https://github.com/leanprover-community/mathlib4/commits/v4.34.1`; tag list `https://github.com/leanprover-community/mathlib4/tags` |
| CI on that commit | Build, Lint style, Test and lint, "Upload to cache": success | `https://github.com/leanprover-community/mathlib4/commit/d13f23b723b8a846827a245b89c10fc7d3f11612/checks` |
| Current pin in the vault | Lean `v4.15.0` (2025-01-04), Mathlib `v4.15.0` (commit `9837ca9d`, 2025-01-05) | `lake-manifest.json`; `gh api` |
| Distance | 19 minor releases, about 20 months | calculated |

Mathlib publishes a tag per Lean release and develops on a release candidate [J: from the tag list, which has `v4.30.0` to `v4.35.0-rc3`]. A project that wants a stable base pins the tag. Recommended pin: `v4.34.1` [J]. Move to `v4.35.x` only when the tag exists and CI is green.

A WebFetch summary of the releases page printed the year 2024 for these releases. The GitHub API output above shows 2026, and the API is the source used.

### 3.2 What it takes to leave the 4.15.0 pin

Facts from `Mathlib@v4.34.1` against `Theorems.lean` [F, identifier-level; the file was not compiled]:

1. Imports. `Mathlib.Probability.Distributions.Gaussian` and `Mathlib.Probability.Moments` no longer exist as files. Use `Mathlib.Probability.Distributions.Gaussian.Real` and `Mathlib.Probability.Moments.Basic`. The other six imports exist.
2. `cgf_gaussianReal` now takes `HasLaw X (gaussianReal μ v) p` (`Probability/Distributions/Gaussian/Real.lean:510`). The two uses in `T5_cgf_disagreement` (lines 91 and 98) need a `HasLaw` argument instead of the `Measure.map` equality.
3. `pow_le_pow_left` (line 264) is gone. Use `pow_le_pow_left₀`, or replace the whole lemma by `Real.one_sub_div_pow_le_exp_neg` (`Analysis/Complex/Exponential.lean:643`).
4. Unchanged and present: `Real.one_sub_le_exp_neg`, `Real.exp_nat_mul`, `Nat.add_choose_eq`, `Finset.Nat.sum_antidiagonal_eq_sum_range_succ`, `Finset.sum_filter_add_sum_filter_not`, `MeasureTheory.Measure.map_id` (`Measure/Map.lean:199`).
5. Names to avoid in new code: `integral_finset_sum` is a deprecated alias since 2026-04-08 (`integral_finsetSum`).
6. The unused hypothesis `h0` of `T6_product_miss_bound` warns today. Make it `_h0` or delete it.
7. The `lake-manifest.json` is regenerated by `lake update`. The new transitive pins are in 3.4.

Effort: 1 person-day for the port plus the first build [J].

### 3.3 Project layout

`lean/` becomes the Lake root. `.lean-toolchain-local/` is retired after M1 passes (1.7 GB, measured: toolchain 1.2 GB, `proj` 309 MB, `lean.tar.zst` 253 MB). The build tree lives outside the vault, on WSL ext4, so OneDrive never syncs it.

```
lean/
  lakefile.toml
  lean-toolchain                 # leanprover/lean4:v4.34.1
  lake-manifest.json             # generated once by `lake update`, committed
  cache-modules.txt              # Mathlib modules imported by Omniverso/**, generated
  STATUS.json                    # statement table, source of truth (section 4)
  Omniverso.lean
  Omniverso/Contracts.lean
  Omniverso/Theorems.lean        # ported, headers corrected (section 6)
  Omniverso/Statements/*.lean    # `def X_statement : Prop`, no sorry
  Omniverso/{CRC,Hypergeometric,Representation,Exploration,FlowMatching,SMC,Transport,Splits,Resampling}.lean
  Scripts/CheckAxioms.lean       # `lake exe checkaxioms`
tooling/lean/check.py            # gate driver (Windows or Linux host)
tooling/lean/wsl_build.sh        # runs in WSL; syncs lean/ to ext4 and builds there
```

`lakefile.toml` (not compiled; field names checked against the Lake README at `https://github.com/leanprover/lean4/blob/v4.34.1/src/lake/README.md`: `packagesDir`, `buildDir`, `leanOptions`, `moreLeanArgs`, `testDriver`, TOML `[[require]]` with `git` and `rev`):

```toml
name = "omniverso"
version = "0.1.0"
defaultTargets = ["Omniverso"]
testDriver = "checkaxioms"
moreLeanArgs = ["-DwarningAsError=true"]

[leanOptions]
autoImplicit = false
relaxedAutoImplicit = false

[[require]]
name = "mathlib"
git = "https://github.com/leanprover-community/mathlib4.git"
rev = "v4.34.1"

[[lean_lib]]
name = "Omniverso"

[[lean_exe]]
name = "checkaxioms"
root = "Scripts.CheckAxioms"
```

`warningAsError` is a Lean option (`src/Lean/Log.lean` in `leanprover/lean4`, found by GitHub code search). With it, `declaration uses 'sorry'` fails the build, so the build alone refuses `sorry`. The token scan in `check.py` stays as a second guard [J].

The git form is used instead of the Reservoir form (`scope = "leanprover-community"`) so first resolution does not depend on `reservoir.lean-lang.org`. The Mathlib wiki shows the Reservoir form (`https://github.com/leanprover-community/mathlib4/wiki/Using-mathlib4-as-a-dependency`). Both work.

### 3.4 Pinned manifest

`lake update` writes the manifest once. The transitive pins it must contain are Mathlib's own at tag `v4.34.1` (retrieved from `lake-manifest.json` at that tag, manifest format 1.2.0):

| Package | Revision | Tracked ref |
|---|---|---|
| mathlib | `d13f23b723b8a846827a245b89c10fc7d3f11612` | `v4.34.1` |
| batteries | `f2effa3d803fda822b1f97b806c47cf2adfbcbc2` | `main` |
| aesop | `355695d523e41d0554926416cba2a2b3544fbbc9` | `master` |
| Qq | `6a489d9af5d0c47e5b259e2e8bcdfc1811b5a259` | `master` |
| proofwidgets | `106ff4fafc74ef4ac99d81dbf3ab399118f497a5` | `main` |
| importGraph | `e928b72544873815af278d38681b31c0293588e3` | `main` |
| LeanSearchClient | `ddf04cf3949fa556442341e87d479f6e6074707` | `main` |
| plausible | `118aa17ee84656b8bd727fef7c458ee8c833385c` | `main` |
| Cli | `e92c9f15fdfacc8536f31cfb3b7ad26c3c8cd204` | `v4.34.0` |

A check in `check.py` compares the committed manifest revisions with this table at M1 time and with a stored copy afterwards, so a silent `lake update` is caught.

### 3.5 WSL build script

Facts used: elan installs with `curl https://elan.lean-lang.org/elan-init.sh -sSf | sh` (`https://github.com/leanprover/elan`, latest `v4.2.4`, 2026-08-25). WSL Ubuntu has `git`, `curl`, `rsync`, 16 CPUs, 7 GB RAM, 728 GB free on ext4 (measured). `zstd` is absent; `lake exe cache` uses the `leantar` binary shipped in the toolchain (`Cache/IO.lean:122–131`).

```bash
#!/usr/bin/env bash
# tooling/lean/wsl_build.sh  -- run inside WSL. Never builds inside the OneDrive tree.
set -euo pipefail
VAULT="${1:?vault root as a WSL path}"
WORK="${OMNI_LEAN_WORK:-$HOME/.cache/omniverso-lean/work}"
export MATHLIB_CACHE_DIR="${MATHLIB_CACHE_DIR:-$HOME/.cache/mathlib}"
export PATH="$HOME/.elan/bin:$PATH"
command -v lake >/dev/null || { echo "elan/lake not installed" >&2; exit 4; }
mkdir -p "$WORK" "$VAULT/.omniverso/gate-reports/lean"
rsync -a --delete --exclude '.lake/' "$VAULT/lean/" "$WORK/"
cd "$WORK"
# closure of the imported Mathlib modules only; fall back to the full cache
lake exe cache get $(tr '\n' ' ' < cache-modules.txt) || lake exe cache get
lake build Omniverso 2>&1 | tee build.log
lake exe checkaxioms STATUS.json > axioms.json
lake env leanchecker --fresh Omniverso
cp build.log axioms.json "$VAULT/.omniverso/gate-reports/lean/"
```

Facts behind the commands (`https://github.com/leanprover-community/mathlib4/blob/v4.34.1/Cache/README.md`): `lake exe cache get` accepts module names, file paths, folders; it downloads only the closure. Subcommands `get`, `get!`, `pack`, `unpack`, `clean`, `clean!`, `stage`, `unstage` exist. `MATHLIB_CACHE_DIR` sets the pool directory; default `~/.cache/mathlib` (`Cache/IO.lean:56–70`). Cache objects come from `https://lakecache.blob.core.windows.net` (`Cache/Infra.lean:70`). The README says a Lake-native `lake cache` is being designed to replace `lake exe cache`.

`leanchecker` replaces `lean4checker` and ships with every toolchain from `v4.28.0` (`https://github.com/leanprover/lean4checker`, archived 2026-03-25). `lake env leanchecker --fresh Omniverso` replays every constant into a fresh environment. `Lean.collectAxioms` exists in `v4.34.1` (`src/Lean/Util/CollectAxioms.lean:149`), so `checkaxioms` can read `STATUS.json`, and for each `proved` row confirm that the declaration exists and that its axioms are within `propext`, `Classical.choice`, `Quot.sound`.

Optional later, for statement fidelity: `leanprover/comparator` checks that a `Solution` proves the same statement as a frozen `Challenge`, with a permitted-axioms list and the Lean kernel (`https://github.com/leanprover/comparator`). It needs `landrun` and `lean4export` on Linux. It fits the harness rule that authors do not certify their own work [J].

### 3.6 Disk use

| Component | Where | Size (GB) | Basis |
|---|---|---|---|
| Lean 4.34.1 toolchain download | `~/.elan` | 0.58 | retrieved: asset `lean-4.34.1-linux.tar.zst` is 580,432,872 bytes |
| Lean 4.34.1 unpacked | `~/.elan` | about 2.6 | extrapolated: 1.2 measured for 4.15.0, times 580/265 (the 4.15.0 tarball is 264,855,734 bytes, identical to the vault's `lean.tar.zst`) |
| Mathlib source (git clone by Lake) | `work/.lake/packages/mathlib` | about 0.65 | retrieved: repository size 499,387 KB; measured: shallow clone 152 MB |
| Eight other packages | `work/.lake/packages` | about 0.04 | retrieved: repository sizes 27 MB, 4.8 MB, 3.9 MB, 0.5 MB, 0.3 MB, 0.2 MB, 0.15 MB, 0.08 MB (sum 36.9 MB) |
| Mathlib build artifacts, full cache | `.lake/packages/mathlib/.lake/build` | 5.8 to 6.2 | extrapolated: 4.0 measured at `v4.15.0` (5,527 files, `decisions.jsonl` 260) times 1.45 to 1.54. Source went from 5,522 files / 67.8 MB to 8,529 files / 98.4 MB (retrieved, GitHub tree API) |
| Same, only the import closure of the planned modules | same | 2.4 to 2.7 | extrapolated: the closure is 2,997 of 8,530 modules (35%) and 43% of source bytes (calculated from `import` lines of 22 root modules) |
| Compressed cache pool | `~/.cache/mathlib` | 2 to 4 (full), 1 to 2 (closure) | assumed; compression ratio not measured |
| Omniverso build | `work/.lake/build` | below 0.1 | measured: previous assessment, 1.1 MB for current files |
| **Total, closure cache** | WSL ext4 | about 6 to 8 | calculated |
| **Total, full cache** | WSL ext4 | about 11 to 13 | calculated |

The 4.0 GB figure in the log does not say whether it counts `.olean` files or `.ltar` archives. Treat the band as plus or minus 30%. `du -sh ~/.elan ~/.cache/mathlib $WORK/.lake` on the first run replaces these estimates.

Memory: 7 GB in WSL is enough because Mathlib is never compiled, only downloaded. A source build of Mathlib is not planned [J].

### 3.7 Caching oleans

1. Pool: `~/.cache/mathlib` (`MATHLIB_CACHE_DIR`). Every checkout shares it, so deleting `work/.lake` and running again costs a download of nothing.
2. Incremental build: Lake traces keep `work/.lake/build` valid between runs; the script never deletes it.
3. Offline reproduction: `lake exe cache stage --staging-dir=D:\omniverso-lean-cache\<mathlib-sha>` writes the `.ltar` set; readers point `MATHLIB_CACHE_GET_URL` at a local server and `lake exe cache get` reads `{endpoint}/f/{hash}.ltar` (Cache README). The set stays outside the vault. Record the Mathlib sha beside it.
4. First build needs the network once: Lake clones the pinned packages and `cache get` downloads.

### 3.8 `make verify-lean`

The target keeps its name and its current entry point:

```make
verify-lean: | $(REPORTS)  ## Build lean/ on the pinned Mathlib in WSL; refuse sorry; check axioms; replay in a fresh environment
	@echo "[gate] verify-lean"
	@$(PY) $(TOOLING)/lean/check.py
```

`check.py` changes [J]:

- Step A (kept): comment-aware scan for `sorry`, `admit`, `native_decide`, `axiom` (`check.py:136–176`).
- Step B (new): on a Windows host call `wsl.exe -d Ubuntu -- bash <wslpath of wsl_build.sh> <wslpath of vault>`; on Linux call the script directly. Quote the vault path, which contains a space and Cyrillic letters.
- Step C (new): read `axioms.json`; fail if any `proved` row uses another axiom or `sorryAx`.
- Step D (new): compare manifest revisions with the stored copy.
- Exit codes: 0 pass, 2 forbidden token, 3 build or axiom failure, 4 toolchain absent. Code 4 writes `status: "skipped"`. `verify-all` counts a skipped gate as not green, so a machine without Lean cannot report a pass.
- The report JSON gains `lean_version`, `mathlib_rev`, `declarations_checked`, `rows_by_status`.

Expected run time after a warm cache: a few minutes for the project files [assumed].

## 4. Linking the Lean theorems to the thesis and the vault

### 4.1 Table

One file, `lean/STATUS.json`, holds the table. Each row:

```json
{ "id": "P4a", "informal": "marginal false-designable rate at the CRC threshold is at most alpha",
  "sources": [{"file": "documentation/Engine/07 Cross-Reactivity Coverage-Gap Instrument.md", "line": 209},
              {"file": "pdf/pdf/source/supplement/D-statistics.tex", "line": 3, "label": "thm:crc"}],
  "lean": "Omniverso.CRC.crc_marginal_risk_le", "status": "not-formalized",
  "type_hash": null, "axioms": [], "mathlib": "v4.34.1" }
```

Status vocabulary: `proved`, `statement-only`, `not-formalized`. A row that is proved only under a named hypothesis is split into two rows: the hypothesis (statement-only) and the consequence (proved).

Rules the gate enforces [J]:

1. A `proved` row names a declaration that exists, with axioms inside the three standard ones.
2. A `statement-only` row names a `def X_statement : Prop` that exists and has no proof.
3. `type_hash` is the SHA-256 of the pretty-printed signature. A change of statement changes the hash and fails the gate until a person approves the new hash.
4. A statement without a row counts as `not-formalized`. Nothing claims a proof by omission.

### 4.2 Seed table for M1

Built from the current Lean file and the documented propositions.

| ID | Informal statement | Source | Lean name | Status |
|---|---|---|---|---|
| L01 | `sum_i C(K,i) C(N-K,n-i) = C(N,n)` | PS `supplement/D-statistics.tex:50–58` | `Theorems.hyperTotal` | proved |
| L02 | lower tail at x plus upper tail at x+1 equals `C(N,n)` | same | `hyperTail_split` | proved |
| L03 | upper tail is monotone in K | PS `supplement/D-statistics.tex:56–58` | `NamedGaps.hypergeometricUpperMonotone` | statement-only |
| L04 | acceptance region is upward closed, given L03 | same | `T3_upper_inversion_is_interval`, `T3_lower_inversion_is_interval` | proved (hypothesis L03 explicit) |
| L05 | lower tail antitone, given upper-tail monotone | same | `hyperLowerTail_antitone_of_upper` | proved (hypothesis explicit) |
| L06 | one-sided coverage of H_L and H_U | E04:477; PS `supplement/D-statistics.tex:55–70` | none | not-formalized |
| L07 | audit table values, N=2000, n=40 | PS `supplement/D-statistics.tex:62–68` | none | not-formalized (reproduced in Python, F7) |
| L08 | `(63/64)^160 <= exp(-5/2)` | E04:451 | `T6_numeric_anchor` | proved |
| L09 | `(63/64)^160 <= 805/10000` over Q | E04:451 | `T6_exact_rational`, `_strict` | proved |
| L10 | `(1-z)^n <= exp(-n z)` | E04:450 | `T6_pow_le_exp_neg` | proved |
| L11 | miss probability at most `(1-eps a)^n` for a predictable floor | E04:448–451; PS `supplement/D-statistics.tex:84–88` | none | not-formalized |
| L12 | IPW identity, finite support, `p>0` everywhere | PS `supplement/D-statistics.tex:73–82` | `T7_ipw_substitution`, `T7_ipw_expectation` | proved (stronger hypothesis than the source) |
| L13 | IPW identity as a conditional expectation, `p>0` where `u>0` | same | none | not-formalized |
| L14 | finite union-bound arithmetic (reals, no measure) | PS `supplement/formal/M-calibration-diagnostics.tex:118` | `T7_union_bound_reduction` | proved |
| L15 | Hoeffding tail for IPW losses | `.xtalk/ASTRA-INVENT.json` only | `NamedGaps.perVariableHoeffdingMgf` | statement-only (not in the documentation) |
| L16 | T1 unbiasedness and tail | `.xtalk/ASTRA-INVENT.json` only | none (`T1_unbiased_mean_finite` rewrites a finite mean; `T1_hoeffding_reduction_shape` is a tautology) | not-formalized |
| L17 | T2 campaign false confirmation at most alpha | `.xtalk/ASTRA-INVENT.json` only | none | not-formalized |
| L18 | T4 coupled-event bound | `.xtalk/ASTRA-INVENT.json` only | none | not-formalized |
| L19 | identity flow pushes `N(0,1)` to itself, which differs from `N(1,1)` | `.xtalk/ASTRA-INVENT.json` T5 | `T5_zero_flow_pushforward_id`, `T5_cgf_disagreement`, `T5_measure_theoretic` | proved (instance) |
| L20 | ODE uniqueness and flow equivariance | MF:186–197; PS `chapters/formal/15-equivariant-geometry.tex:32` | none | not-formalized |
| L21 | P1(a)* | MF:440 | none | not-formalized |
| L22 | P1(b)* | E04:261 | none | not-formalized |
| L23 | P2 Theorem 1 | MF:680 | none | not-formalized |
| L24 | P3(a) | MF:980 | none | not-formalized |
| L25 | P3(b) | MF:985 | none | not-formalized |
| L26 | P4(a) | E07:209 | none | not-formalized |
| L27 | P4(b) | E07:282 | none | not-formalized |
| L28 | (H5) rate condition | MF:701 | none | not-formalized |
| L29 | path-leakage exclusion | PS `chapters/02-data.tex:83` | none | not-formalized |
| L30 | contracts C1 to C4 | `Contracts.lean` | `Omniverso.Contracts.*` | type contracts: compile checks, no theorem |

Until a row moves, the thesis wording of the previous assessment stays right: the Lean development holds arithmetic and algebra fragments, and none of P1 to P4 or (H5).

### 4.3 Where the table appears

- Vault: a generated page `documentation/Engine/00a Formalization status.md` (the generator writes it; nobody edits it by hand). The existing link gate (`verify-links`) covers it.
- Thesis: a generated `pdf/pdf/source/lean-status.tex` defines one macro per row. A `\leanstatus{thm:crc}` placed under a theorem prints the badge, for example "Lean: proved, `Omniverso.CRC.crc_marginal_risk_le`". An unknown label prints "Lean: not formalized". An appendix table uses the same macros.
- Markdown callout under each proposition: `> [!lean] P4(a): not formalized`, regenerated from the table; a check compares callouts with `STATUS.json`.

### 4.4 Blueprint tooling or a table

Recommendation [J]: a generated table now; revisit `leanblueprint` when at least 15 theorems are proved and some have dependency chains.

Facts: `leanblueprint` 0.0.20 (PyPI, uploaded 2025-12-23; last commit 2025-12-23). It is a plasTeX plugin. It needs Python, `plasTeX>=3.1`, `plastexdepgraph`, graphviz development libraries, and it assumes a GitHub repository with GitHub Pages (`https://github.com/PatrickMassot/leanblueprint`, `https://pypi.org/project/leanblueprint/`). Macros: `\lean{}` (declaration names), `\leanok`, `\uses{}`, `\notready`, `\mathlibok`. `leanblueprint checkdecls` checks that each named declaration exists. `hanwenzhu/LeanArchitect` extracts a blueprint from Lean source (`https://github.com/hanwenzhu/LeanArchitect`, pushed 2026-09-25).

Reasons:

1. The candidate set is mostly independent theorems (CRC, P1(a)*, hypergeometric, flow matching). The dependency graph, the main gain of a blueprint, shows little.
2. The blueprint needs its own LaTeX tree. The vault already carries drift between Markdown and TeX copies of the same statements (section 2.4). A third copy adds a second place to drift.
3. `checkdecls` is a few lines of the `checkaxioms` executable.
4. Cost: Python, plasTeX and graphviz inside WSL, plus a hosting step the vault does not have.

The thesis macros `\lean`, `\leanok`, `\uses` can be defined as no-ops in `preamble.tex` now. A later move to blueprint then needs no edits to theorem environments [J].

## 5. Milestones

Effort is in person-days for one person who knows Lean 4 and Mathlib [J]. Ranges are 50% intervals, not guarantees.

| Milestone | Scope | Days | Done when |
|---|---|---|---|
| **M1** Clean rebuild and honest status table | elan, toolchain, `cache get` (closure), first empty build: 0.5 to 1. Port `Theorems.lean` (3.2): 1. New `check.py`, `wsl_build.sh`, `CheckAxioms.lean`, manifest check: 1.5 to 2. `STATUS.json`, generator, vault page, thesis macros: 1 to 1.5. Header corrections (section 6) and decision-log entry: 0.5. | **4 to 6** | `make verify-lean` exits 0 on a clean WSL; the status page lists the 30 seed rows; `.lean-toolchain-local` can be deleted |
| **M2** Close the existing T1 to T7 gaps | L03 monotonicity: 1 to 2. Interval property plus coverage and audit table (S02): 4 to 6. IPW as a conditional expectation under the documented hypothesis (L13): 2 to 3. Exploration floor by iterated conditioning (L11): 5 to 8. Hoeffding halves of T1 and T7 together, on Mathlib's sub-Gaussian API, after stating the hypotheses T1 lacks: 6 to 10. T5 with `ODE_solution_unique`: 2 to 3. T2 and T4: not scheduled | **20 to 32**; with the cheap block (S13, S16, S17, S18, S22, S28, about 8) **28 to 40** | rows L03 to L19 are proved or explicitly statement-only; T2 and T4 carry a written decision |
| **M3** First new formalization: S01 CRC, finite grid | definitions and exchangeability: 1 to 2. `lambdaHat >= lambda*`: 1. Measurability of the composed loss: 1 to 2. Symmetry argument and swap: 2 to 3. Averaging and wrap-up: 1. Review: 1 | **8 to 12** (+3 to 5 for a continuous grid with right-continuity) | `crc_marginal_risk_le` proved; row P4a is `proved`; the right-continuity counterexample of E07:229 is stated as a second theorem |
| **M4** (H5) rate condition (S08) | definitions of scheme, deviations, `GCW_H2`: 4 to 6. Collapse scheme fails (H2), exact: 2 to 3. Systematic: `abs Delta <= 1` and the N=4 correlation: 3 to 5 | **9 to 14** core; **+10 to 15** if multinomial (H2) is proved via Hoeffding | MF:701 replaced by the full statement; rows L28 and the resampler audit table backed by theorems |
| **M5 (optional)** | S05 (6 to 10), S07 (5 to 8), S09 equivariance (3 to 5, +4 to 6 pushforward), S03 finite SMC (20 to 30) | 34 to 59 | |

M1 to M4 core: 41 to 64 person-days (49 to 72 with the cheap block), roughly two to three person-months [calculated from the table].

Research-grade, not scheduled [J]:

- SMC consistency, the central limit theorem and Gerber–Chopin–Whiteley Theorem 1 itself (needs negative association of multinomial counts, a Hilbert-curve argument and Shao's maximal inequality; none is in Mathlib).
- Stochastic-process statements: probability-flow ODE, time reversal, Fokker–Planck (no Itô calculus; Mathlib has only a Brownian-motion predicate).
- CNF instantaneous change of variables for general C¹ fields (Liouville formula; `Matrix.det_exp` is a TODO at `Analysis/Normed/Algebra/MatrixExponential.lean:59`). A linear-field instance is possible after S10.
- UOT duality, Sinkhorn convergence, Wasserstein duality (no optimal-transport library).
- Weighted conformal risk control under covariate shift, Learn-then-Test, e-BH.
- The open items of the documentation: correctness of the deterministic-guidance pushforward (MF:605–615), a composed end-to-end guarantee (MF:1633), the severed prediction bridge (E04:277–285). There is no statement to formalize yet.
- Anything about the Python pipeline. Lean does not call or constrain it today.

## 6. Corrections to existing Lean headers

Line numbers refer to the files as they are now. Each block replaces the quoted line range. Old `decisions.jsonl` entries are append-only; log the correction with `tooling/log_decision.py`.

### 6.1 `lean/Omniverso/Theorems.lean`, lines 1–56

Replace the whole header comment with:

```lean
/-
Omniverso.Theorems
==================

Machine-checked fragments of statements from the Astra round-2 note
`.xtalk/ASTRA-INVENT.json` (key `theorems`, T1 to T7). Read the status of each
statement below before quoting this file.

STATUS: what each Lean name establishes

  * T5  PROVED, instance level. `gaussianReal 0 1` pushed forward by the
        identity map is itself, and it differs from `gaussianReal 1 1` (via
        `cgf`). NOT formalized: ODE well-posedness, the Lipschitz hypothesis and
        flow uniqueness. The identity flow is assumed.
  * T3  PARTIAL. The Vandermonde total (`hyperTotal`) and the lower/upper tail
        split (`hyperTail_split`) are proved. The interval property
        (`T3_upper_inversion_is_interval`, `T3_lower_inversion_is_interval`)
        is proved only under the hypothesis that the upper tail is monotone in
        K. That monotonicity is NOT proved here.
  * T6  ARITHMETIC ONLY. `(63/64)^160 <= exp(-5/2)` and
        `(63/64)^160 <= 805/10000` (over the rationals) are proved, together with
        the one-step envelope `(1-z)^n <= exp(-n z)`. NOT formalized: the
        probabilistic statement `P(no draw in A through n) <= (1-eps a)^n`
        (iterated conditioning). `T6_product_miss_bound` is a range fact and
        does not bound a miss probability.
  * T7  ALGEBRA ONLY. The finite-support identity `p ((u/p) loss) = u loss`,
        its sum form, and the finite union-bound arithmetic
        `sum f(a) <= |alpha| delta` are proved. NOT formalized: any conditional
        expectation, and the Hoeffding/Chernoff step that gives the
        `sqrt(8 log(2K/delta)/n)` tail.
  * T1  ALGEBRA ONLY. `T1_unbiased_mean_finite` rewrites a finite mean. NOT
        formalized: unbiasedness as an expectation, and the tail bound.
        `T1_hoeffding_reduction_shape` is a tautology and says nothing about T1.
  * T2, T4  NOT FORMALIZED. They do not appear in this file.

Nothing here uses `sorry`, `admit`, `native_decide`, or a new `axiom`.
Hypotheses a theorem needs are ordinary arguments of its signature. The
`Prop`s collected in `NamedGaps` are used by no theorem in this file.
-/
```

### 6.2 `Theorems.lean`, lines 142–152 (T3 module comment)

```lean
  * Upper-tail monotonicity in K is classical and has a direct proof: for
    1 <= x <= n, `U(K+1,x) - U(K,x) = K.choose (x-1) * (N-K-1).choose (n-x)`,
    which is non-negative. The identity was checked by exact integer arithmetic
    on 52,650 small cases and is not yet proved in Lean. Below it is passed as
    the explicit hypothesis `hyper_mono`, and the consequence the inversion
    argument needs (the acceptance region is upward closed) is proved from it.
```

### 6.3 `Theorems.lean`, lines 245–247 (`T6_product_miss_bound`)

```lean
/-- Range facts for `(1 - q)^n` with `0 <= q <= 1`: `1 - (1 - q)^n <= 1` and
    `0 <= (1 - q)^n`. This does NOT bound a miss probability by `q^n` and uses no
    probability measure. The exponential envelope is `T6_pow_le_exp_neg`. -/
```

and at line 249 rename the unused hypothesis: `(_h0 : 0 ≤ q)`.

### 6.4 `Theorems.lean`, lines 351–356 (`T7_union_bound_reduction`)

```lean
/-- Finite union-bound arithmetic: if `perProb a <= delta` for every `a`, then
    `sum_a perProb a <= |alpha| * delta`. The `perProb a` are real numbers here,
    not probabilities of events, and no measure space is involved. Combining
    this with a per-predictor Hoeffding bound is NOT done in this file. -/
```

### 6.5 `Theorems.lean`, lines 419–431 (`NamedGaps` module comment)

Lines 432–441 (the list of Mathlib names that are used, and the closing `-/` at line 441) stay. The replacement below therefore has no closing marker.

```lean
/-! # NamedGaps: statements that this file does not prove

These are ordinary Lean `Prop`s (no `axiom`). No theorem in this file takes them
as an argument. `T3_upper_inversion_is_interval` states its own inline `Monotone`
hypothesis. They record what is missing and nothing more.

Status against Mathlib v4.15.0, the pin of this file: no Hoeffding lemma, no
hypergeometric distribution. Against Mathlib v4.34.1 the Hoeffding lemma and the
Hoeffding and Azuma inequalities exist (`ProbabilityTheory.HasSubgaussianMGF`,
`measure_sum_ge_le_of_iIndepFun`, `measure_sum_ge_le_of_hasCondSubgaussianMGF`).
The hypergeometric distribution is still absent.
```

### 6.6 `Theorems.lean`, lines 445–449 and 453–455 (docstrings of two defs)

```lean
/-- Statement only. The hypergeometric upper tail is monotone in K. Used by no
    theorem; `T3_upper_inversion_is_interval` states its own `Monotone`
    hypothesis. -/
```

```lean
/-- Statement only, and weaker than it reads: `mgfY` is a free real number, not
    the mgf of `Y` under any measure, so this `Prop` says nothing about random
    variables. Used by no theorem. -/
```

### 6.7 `lean/Omniverso.lean`, lines 13–14

```lean
  See `Omniverso/Theorems.lean` for machine-checked arithmetic and algebra
  fragments of T3, T5, T6, T7 and T1 (status per statement in its header).
  None of the propositions P1 to P4 of the specification is formalized yet.
```

Line 2 (`-- Wired into .lean-toolchain-local/proj ...`) becomes stale at M1 and is replaced by `-- Lake root: lean/lakefile.toml.`

### 6.8 `lean/Omniverso/Contracts.lean`

Lines 5–9:

```lean
Pipeline data contracts encoded as Lean types. A record that violates a
contract cannot be constructed in Lean code: the violation is a compile-time
type error. The Python pipeline in `omniverso-pkg/` does not call this code, so
these types do not constrain the pipeline. The runtime refusal of the
conflated-comparator error is in `omniverso-pkg/stages/05_test.py`. Commit
7424eb6 only appended the corresponding entry to `decisions.jsonl`.
```

Lines 21–24 (C3):

```lean
  C3. An `ExportRecord` carries a proof that its verdict is `pass`. The
      invariant is held by the proof field `gatePassed`. `protected mk` changes
      name resolution only: `⟨s, sc, .pass, rfl⟩`, `ExportRecord.mk s sc .pass rfl`
      and structure-instance syntax all compile (tested with Lean 4.15.0). A
      failing verdict is refused because `rfl` cannot prove `fail = pass`.
```

Lines 26–30 (C4):

```lean
  C4. A comparator number carries its denominator (first-binder or
      affinity-rank) in its TYPE. The two-denominators error recorded in
      `decisions.jsonl` becomes a type error.
```

Lines 143–151 (C3 section comment) and 159–161 (docstring of `ExportRecord`): replace "the auxiliary `mk` is `protected` so an external `⟨..⟩` construction is rejected" and "Sealed via `protected mk` so downstream code cannot bypass `mkExport`" with: "The record is guarded by the proof field `gatePassed : verdict = GateVerdict.pass`. Direct construction with a proof of `pass` is legal and intended."

Lines 220–225 (C4 comment): replace "The chair-error the harness already caught at runtime (commit 7424eb6)" with "The two-denominators error recorded in `decisions.jsonl` and refused at runtime by `omniverso-pkg/stages/05_test.py`".

## 7. Sources

External pages and APIs (retrieved 2026-10-05 unless noted):

1. Lean 4 releases: `https://github.com/leanprover/lean4/releases`; latest: `https://api.github.com/repos/leanprover/lean4/releases/latest`; tag `https://github.com/leanprover/lean4/releases/tag/v4.34.1`; release assets (Linux x86-64 `lean-4.34.1-linux.tar.zst`, 580,432,872 bytes; `lean-4.15.0-linux.tar.zst`, 264,855,734 bytes).
2. Mathlib tags: `https://github.com/leanprover-community/mathlib4/tags`. Tag commit: `https://github.com/leanprover-community/mathlib4/commit/d13f23b723b8a846827a245b89c10fc7d3f11612`. Master toolchain file: `https://github.com/leanprover-community/mathlib4/blob/master/lean-toolchain` (content `leanprover/lean4:v4.35.0-rc3`). Manifest at the tag: `https://github.com/leanprover-community/mathlib4/blob/v4.34.1/lake-manifest.json`. Lakefile: `https://github.com/leanprover-community/mathlib4/blob/v4.34.1/lakefile.lean`.
3. Mathlib as a dependency: `https://github.com/leanprover-community/mathlib4/wiki/Using-mathlib4-as-a-dependency`.
4. Lake documentation at `v4.34.1`: `https://github.com/leanprover/lean4/blob/v4.34.1/src/lake/README.md`.
5. elan: `https://github.com/leanprover/elan` (install command; release `v4.2.4`).
6. Mathlib cache: `https://github.com/leanprover-community/mathlib4/blob/v4.34.1/Cache/README.md`; `Cache/IO.lean` and `Cache/Infra.lean` at the same tag.
7. `leanchecker`: `https://github.com/leanprover/lean4checker` (deprecation notice, built into Lean from `v4.28.0`).
8. Comparator: `https://github.com/leanprover/comparator`.
9. `Lean.collectAxioms`: `https://github.com/leanprover/lean4/blob/v4.34.1/src/Lean/Util/CollectAxioms.lean`. `warningAsError`: `https://github.com/leanprover/lean4/blob/master/src/Lean/Log.lean`.
10. leanblueprint: `https://github.com/PatrickMassot/leanblueprint`; `https://pypi.org/project/leanblueprint/`. LeanArchitect: `https://github.com/hanwenzhu/LeanArchitect`.
11. Gerber M, Chopin N, Whiteley N. Negative association, ordering and convergence of resampling methods. Ann Stat. 2019;47(4):2236–2260. arXiv:1707.01845: `https://arxiv.org/abs/1707.01845`; PDF `https://arxiv.org/pdf/1707.01845` (Theorem 1, page 7; section 3.4, page 8); TeX source via `https://ar5iv.labs.arxiv.org/html/1707.01845`.
12. Mathlib source read at tag `v4.34.1` (permalink form `https://github.com/leanprover-community/mathlib4/blob/v4.34.1/<path>#L<line>`):
    - `Mathlib/Probability/Moments/SubGaussian.lean` (lines 547, 604, 778, 857, 921)
    - `Mathlib/Probability/Distributions/Gaussian/Real.lean` (510)
    - `Mathlib/Probability/CentralLimitTheorem.lean`, `Mathlib/Probability/Distributions/Binomial.lean` (57), `Mathlib/Probability/BrownianMotion/Basic.lean`
    - `Mathlib/Probability/Martingale/OptionalStopping.lean` (43, 144)
    - `Mathlib/MeasureTheory/Function/ConditionalExpectation/Basic.lean` (232, 345), `.../PullOut.lean` (245), `.../Indicator.lean` (75), `.../CondexpL2.lean` (68, 106)
    - `Mathlib/MeasureTheory/Measure/Map.lean` (199, 208), `Mathlib/MeasureTheory/Integral/Bochner/Basic.lean` (253, 667, 1076, 1100), `Mathlib/MeasureTheory/Constructions/Pi.lean` (731), `Mathlib/MeasureTheory/Measure/Lebesgue/EqHaar.lean` (231, 297), `Mathlib/MeasureTheory/Function/Jacobian.lean` (1213)
    - `Mathlib/InformationTheory/KullbackLeibler/KLFun.lean` (53, 62, 149, 151), `.../Basic.lean`, `.../ChainRule.lean`, `.../DataProcessing.lean`
    - `Mathlib/Analysis/Matrix/Spectrum.lean` (67, 75, 148), `Mathlib/LinearAlgebra/Matrix/PosDef.lean` (139, 246, 314), `Mathlib/Analysis/Normed/Algebra/MatrixExponential.lean` (59)
    - `Mathlib/Analysis/ODE/ExistUnique.lean` (193–340), `Mathlib/Analysis/ODE/DiscreteGronwall.lean` (79), `Mathlib/Analysis/ODE/Gronwall.lean`
    - `Mathlib/Analysis/InnerProductSpace/Projection/Minimal.lean` (141), `Mathlib/Analysis/SpecialFunctions/Log/NegMulLog.lean` (137), `Mathlib/Analysis/Convex/SpecificFunctions/Basic.lean` (67), `Mathlib/Analysis/Complex/Exponential.lean` (640, 643)
    - `Mathlib/Analysis/Asymptotics/Defs.lean` (173), `Mathlib/Algebra/Order/BigOperators/Ring/Finset.lean` (171), `Mathlib/Algebra/Order/Chebyshev.lean` (144), `Mathlib/Algebra/Order/GroupWithZero/Basic.lean` (514)
    - `Mathlib/Data/Nat/Choose/Basic.lean` (66), `Mathlib/Data/Nat/Choose/Vandermonde.lean` (31), `Mathlib/Order/Lattice/Nat.lean` (75, 86), `Mathlib/Combinatorics/SimpleGraph/Connectivity/Connected.lean` (390, 429)
    - `Mathlib/Normed/Affine/Isometry.lean` is `Mathlib/Analysis/Normed/Affine/Isometry.lean` (307)

Absence checks at `v4.34.1` (case-insensitive search of `Mathlib/`): no exchangeability, no hypergeometric distribution, no Pinsker inequality, no Weyl eigenvalue inequality or Courant–Fischer for matrices, no `det_exp`, no Fokker–Planck, Sinkhorn, Wasserstein or optimal-transport files, no stochastic integral, no Ville inequality.

Vault evidence: file and line given inline. Scratch scripts in `<scratch dir>`: `zerovar_check.py`, `hyper_check.py`, `closure.py`, `th.py` (theorem table), `extract_stmts.py`, `leanprobe/`, and `mathlib4/` (shallow clone, 152 MB, safe to delete).

## 8. Limits of this audit

- The Lean signatures are unchecked. Names and lines were read from sources; types were not elaborated.
- Effort figures are judgements for one experienced person. The first real number comes from M1.
- Disk figures marked extrapolated rest on one measured point (4.0 GB at `v4.15.0`) and on source-size ratios.
- The inventory covers the statements in `documentation/Engine`, `PS` and the numerical checks. Other `documentation/` folders hold no labelled propositions beyond the leakage predicate (DR) and the power table (FR).
- I did not read the cited papers of the vault (conformal risk control, flow matching and others). Their theorems enter only through the vault's own statements.
- The prose linter of the vault was not run on this file.
