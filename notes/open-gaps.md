# OPEN-GAPS.json: closing routes for the 15 entries

Audit date 2026-10-05. Read-only: nothing in the vault was edited except this file. `OPEN-GAPS.json` was not touched.

Tags used below: **[F]** fact I checked (file, line, number or registry record). **[J]** judgement.

## 0. State of the vault when this audit ran

- **[F]** `OPEN-GAPS.json` was generated 2026-09-05T10:06:24Z (decisions.jsonl entry 244). The last git commit is 2026-09-05 (`63b0251`). The documentation files in the working tree are identical to HEAD apart from line endings (`git diff --ignore-cr-at-eol` is empty for the Engine, Hardware, Architecture and Benchmarking files I checked).
- **[F]** Line numbers in the entries have drifted. Commit `9edafad` (BIO-01 fix, directed competition graph) added 22 lines to `Engine/07` before §11, so the SurfDiff paragraph cited at `:726` is now `:748`. The ALG-01/ALG-03 repair added 6 lines to `Engine/00 Mathematical Foundations.md` §9. I re-located every entry at its current line. Current lines are used below.
- **[F]** For seven entries (BIO-03, BIO-04, BIO-05, BIO-07, ML-02, ML-03, ML-04) the cited text still matches the Astra review's description. For the other eight, later work changed the text or the surrounding record; each section says how.
- **[F]** Every Astra number I could recompute reproduces (section 3, script output). I found no arithmetic error in the review.
- **[F]** Any edit proposed here must be followed by `make verify-all`. Four gates matter: `verify-prose`, `verify-digests`, `verify-conservation` (it pins identifiers such as `controlled_ode_pushforward` and `INFEASIBLE_PORTFOLIO` and exits 1 if one disappears) and `verify-links`. The Falsifier registry is digest-bound ("Section renumbering changes the registry digest"), so any registry-row edit needs a re-sign.
- **[F]** `_rewrite/thesis/md/02-foundations.md:95` says the vault holds 15 unresolved entries. It needs updating when entries close.

## 1. Per-entry findings

### BIO-03: SurfDiff scope (severity error)

- **Open item [F].** `Engine/07 ... Instrument.md:748`: "it supports the Omniverso claim that panel-relative required-target misses and forbidden-target hits can be estimated from candidate-agnostic, structure/sequence-derived target scoring prior to any binder-specific oracle evaluation [5]."
- **Evidence [F].** The vault's own `literature/FULL-TEXT-OBSERVATIONS.md` (the v13 surfdiff entry) already says the paper "cannot substitute for the pair-specific oracle used in panel-risk computation". The paper's Discussion says SurfDiff "is not a general predictor of binding affinity" and "incorporates no information on the binding partner" (local copy `literature/surfdiff.md`, line 157; also read by the citation check in the Europe PMC full text). R = 0.96 is for the COVOX-40 epitope against log10 IC50 ratios relative to wild type; median R = 0.88 is over eight further antibodies (Fig. S1, supplement not read). Both numbers are copied correctly. Engine/07 §8.1 (`:444-447`) already requires a pair oracle calibrated on held-out pair labels. The sentence at `:748` contradicts §8.1 and the vault's own observation record.
- **Route.** WORDING (no new data needed).
- **Old sentence (`:748`, last sentence).** As quoted above.
- **New sentence.** "This bears on the Cross-Reactivity Coverage-Gap Instrument for epitope prioritisation and panel construction only: the scores rank target surfaces by divergence from related proteins before any binder exists [5]. The paper states that SurfDiff is not a general predictor of binding affinity, because it uses no information about the binder. The scores do not estimate whether a given candidate hits a forbidden target or misses a required one. Those signed events come from a pair oracle calibrated on matched candidate-antigen assay labels (§8.1)."
- **Optional precision edit, same paragraph.** After "IC50 fold-changes across viral variants" add "(log10 ratios relative to wild type, for binders with a known epitope)".
- **Risk of closing wrongly [J].** Over-narrowing could remove SurfDiff from panel construction, where it is legitimate (Engine/07 line 35 says panel construction is candidate-agnostic). The wording above keeps that use. Under-narrowing leaves a claim the source refutes.
- **Script.** None needed.

### BIO-04: binder glycosylation (severity warn)

- **Open item [F].** `Engine/09 ...Glycan Channels.md`: §4.1 (`:239-264`) defines scenarios "for antigen A"; hierarchy item 4 (`:335`) is "glycan-occlusion status for the antigen epitope"; §2.1 (`:75-78`) lists the `sequence_flag` families without an N-linked sequon. `Biological analysis/00 Biological rationale.md:31` cites variable-domain N-glycosylation as a basis for the channel.
- **Partly covered elsewhere [F].** The sequon scan exists: `Workflow/02 Phases G0-G7.md:293-296` specifies `N[^P][ST]` over the final construct, with Pro-after-Ser/Thr kept as an occupancy-suppressor annotation. `Data curation & availability/00 Dataset Registry.md:137` plans the same family and says "no claim of construct occupancy". What is missing is expression host, occupancy status and binder glycoforms in any engine contract.
- **Evidence [F].** The vault's local copy of van de Bovenkamp et al. (`literature/full-text/PMC5828577.html`) says that for seven of eight tested positions in adalimumab "the sites indeed became occupied" (all five NXS sites included), confirmed by gel electrophoresis and lectin ELISA, and that binding "can be differentially influenced by Fab glycans". The citation check could not open the full text on the web, so the vault copy is the only full-text confirmation. **I did not find "specificity" changes stated in the passages I read**; the entry's phrase "changed binding and specificity" is supported for binding only.
- **Route.** WORDING plus spec fields now; NEW DATA (glycopeptide LC-MS and matched binding assays per construct and host) to qualify any glycosylated binder.
- **Edit 1, §2.1 after `:78`.** Add: "The sequon scan emits a `binder_sequon` entry per `N[^P][ST]` match with position, residue X, following residue, component label and the expression host named in the campaign profile. Occupancy is `unresolved` until a glycopeptide LC-MS measurement on the same construct and host is attached. No occupancy probability is computed."
- **Edit 2, §4.2 after `:304-305`.** Add: "The scenario set covers glycosylation of antigen A only. A candidate carrying a binder sequon has status `binder_glycan_unresolved`. Its contact scenarios omit binder glycoforms, so a `glycan_accessible` state says nothing about the paratope of a glycosylated binder. Admission requires a sequon-free sequence or a qualified aglycosylated format, or measured occupancy with matched binding data."
- **Edit 3, `:335`.** "glycan-occlusion status for the antigen epitope (antigen glycans only; binder sequons are reported under item 2)".
- **Risk [J].** Adding binder glycoform scenarios without occupancy data would invent probabilities. Keep the status `unresolved`, as §4.1 already does for scenario weights ("activate once independent occupancy and glycoform evidence supplies them").

### BIO-05: F-LIAB without degradation measurement (severity warn)

- **Open item [F].** `Engine/09:147-148`: "The permitted consumer is in-flow liability steering for the tested construct and stress profile." F-LIAB's endpoints (`:140-146`, registry `Benchmarking/03 Falsifier registry.md:58`) are structure-adjudicated liability, affinity non-inferiority and charge shift. None is a degradation measurement. "Stress profile" is therefore not tested by the gate.
- **Evidence [F].** Sydow et al. verified from full text by the citation check: 37 IgG1/IgG2/IgG4 antibodies, pH 6.0, 40 °C, 2 weeks, LC-MS/MS peptide mapping, hotspot at 3% or more modification in the stressed sample; 559 Fv Asn/Asp residues, 60 modified, 21 hotspots. The vault copy agrees. §2.4 already has `assay_pass` and `assay_fail` states, so the separate assay status exists.
- **Route.** WORDING.
- **Old (`:147-148`).** As quoted above.
- **New.** "The permitted consumer is in-flow steering on the registered structural liability score. F-LIAB measures no degradation. Chemical stability under stress stays `structure_low` or `structure_high` until a site-resolved forced-degradation assay on the product, with binding retention after stress, is attached (§2.4 `assay_pass` or `assay_fail`). The source stress conditions and the 3% cutoff are not transferred as acceptance values."
- **Registry row `:58`.** Append "(structural proxy; no degradation measurement)" to the endpoint cell. This changes the registry digest.
- **Risk [J].** Low. The change lowers a claim. Check that `Benchmarking/01 Component gates.md` does not repeat "tested construct and stress profile".

### BIO-07: F-ORAC agreement versus calibration (severity warn)

- **Open item [F].** `Engine/07:459-473` (§8.3), table row `:572`, and registry row `:51`. The gate accepts mean absolute difference at most 0.15 and Spearman lower limit above 0, on 200 pairs with at least 60 assayed, and then permits "a combined rectified risk summary".
- **Counterexample, verified [F].** With r1 = r2 = 1 - u and outcome y = u: mean |r1 - r2| = 0, Spearman(r1, r2) = 1.0, Spearman(r1, y) = -1.0. Agreement says nothing about error against outcome.
- **A second defect [F].** The registry cites "the §4.4 prediction-powered rectifier" twice (row F-ORAC), but Engine/07 has no §4.4 (its sections run 4, 4.a, 4.b, 4.1). A search of `documentation/` finds no definition of the rectifier at all. The common scale the gate depends on is undefined.
- **Evidence [F].** Harvey et al. counts verified from full text: 65,147 low and 69,155 high polyreactive sequences. 134,302 is my sum, not a number the paper states. Labels are pool membership from FACS-sorted PSR (Sf9 membrane protein mixture) pools, not per-sequence measured values and not named-protein pair labels.
- **Route.** WORDING now; ANALYSIS to define the rectifier; NEW DATA (held-out construct-matched panel outcomes) for any calibration claim.
- **Old (`:467-469`).** "The permitted consumer is a combined rectified risk summary; pair-specific binding, generic PSR, and pose consumers continue to read their own typed fields."
- **New.** "The permitted consumer is an inter-oracle agreement diagnostic. The combined rectified summary is not read as panel risk until its frozen form has been evaluated against held-out, construct-matched measured panel outcomes, with calibration and outcome discrimination reported. Pair-specific binding, generic PSR and pose consumers continue to read their own typed fields."
- **Row `:572`.** Change the consumer cell from "combined rectified risk summary" to "agreement diagnostic".
- **Registry.** Either define the rectifier in Engine/07 (one subsection: inputs, fit data, frozen form) or repoint the "§4.4" anchors. Defining it is a design decision for the owner.
- **Risk [J].** Closing by wording only leaves F-ORAC as a diagnostic with no risk-scale consumer. That is the honest state.

### ML-01: F-J3 covariance budget (severity error)

- **Open item [F].** `Engine/00 Mathematical Foundations.md:436-468` (§5.1; P1(a)* needs B >= d+1), `Engine/04:252-257` and `:352` (F-J3: "at least 200 untouched complexes"), registry `:24`.
- **Computation, reproduced [F].** For d = 256, tau = 1, delta = 1e-4, lambda0 = 0.1:
  - With B = 200 vectors, rank(S) = 199, so lambda_min = 0 and the gate cannot pass.
  - Isotropic N(0,I): E[L_cov] = (d-1)/(B-1). At B = 4096 this is 0.0622711. The eta = 0 ceiling is kappa_max = 0.00317576. The gap is 19.608-fold.
  - B >= 80,297 only brings the expected noise to the ceiling. Eight Monte Carlo replicates at that B gave mean 0.0031907, sd 2.6e-5, so passing at 95% needs about 1.4% more. That figure is from eight replicates; treat it as rough.
  - B needed grows with d squared: d = 64 gives 4,903; d = 128 gives 19,918; d = 512 gives 322,445.
  - At B = 200, the largest d meeting the expected-noise ceiling is 13.
- **A small error in the spec [F].** `Foundations:466` gives kappa_max(eta=0) as "about 3.16e-3". The formula gives 3.1758e-3, so it should read about 3.18e-3. eta_max = 2.67e-3 is correct.
- **A registry mismatch [F].** Registry row F-J3 (`:24`) still reads "median per-dimension latent variance" and "normalized effective rank". Engine/04 §7 (`:352`) and §6.1 (`:252-257`) say F-J3 was tightened to the minimum diagonal plus a covariance ceiling. The registry was not updated, and it does not state the vector sampling unit.
- **Route.** ANALYSIS (script below) plus WORDING. The values of d and B are an owner decision.
- **Edit to `Engine/04:352`, F-J3 row, and registry `:24`.** Register together: the vector sampling unit (one pooled embedding per complex, or a stated pooling), the latent dimension d, and the covariance cohort size B with B >= d+1 and B >= 1 + (d-1)/kappa_0 for an isotropic population. State that the quoted bound assumes independent vectors; per-residue vectors from one complex are not independent. Fix `Foundations:466` to 3.18e-3.
- **Risk [J].** Choosing d = 13 to fit 200 complexes would likely discard useful representation. Choosing B near 80k needs about 400 vectors per complex at 200 complexes, and those vectors are correlated, which the bound does not cover. Both are real costs, and the owner should choose knowingly.

### ML-02: checkpoint at a microstep (severity error)

- **Open item [F].** `Hardware/01 NVIDIA Training and Inference Qualification.md:181-188`: the payload lists "global optimizer step, epoch, microstep within accumulation, and completed-sample count" and no accumulated gradients. `Hardware/00 ... Distribution.md:117-129` enables accumulation (`accumulation_steps`).
- **Computation, run with torch 2.11 [F].** Scalar microbatch gradients 1 and 2, SGD lr 1. Uninterrupted: theta = -3.0. Checkpoint after the first backward with model and optimizer state_dict, resume with the second gradient only: theta = -2.0. `optimizer.state_dict()["state"]` is empty and holds no `.grad`. With the gradient serialized, or with the checkpoint taken at microstep 0: -3.0.
- **Source note [F].** The ZeRO paper and the PyTorch `what_is_state_dict` recipe do not state this. ZeRO has no discussion of gradient-accumulation checkpoints. The recipe never mentions `.grad`. The `torch.optim.Optimizer.state_dict` API page says the parameter itself is not saved, which implies, but does not say, that gradients are absent. The computation above is the actual evidence.
- **Route.** WORDING plus a test requirement.
- **Edit to `Hardware/01:184`.** "global optimizer step, epoch and completed-sample count. Checkpoints are written only at a completed optimizer, EMA and scheduler boundary, so the microstep is 0 and no accumulated gradient is stored."
- **Edit to `:196`.** Add: "The resumed-versus-uninterrupted test injects termination at every microstep of one accumulation window and requires the parameters after resume to match the uninterrupted run to the registered tolerance."
- **Code check [F].** The only trainer in the vault (`omniverso-pkg/stages/02_train.py`) is a toy backend that checkpoints at step boundaries; its torch path is a stub. No implementation contradicts the proposed wording.
- **Risk [J].** Checkpoint cadence becomes a multiple of the accumulation window. Interrupt loss rises accordingly. Serializing gradients is the alternative; it adds scaler and partial-denominator state and a larger test matrix.

### ML-03: unnamed normalization operator (severity warn)

- **Open item [F].** `Engine/04:96-126`: L_pred applies `norm()` to target and prediction; L_var and L_cov "impose a floor on per-dimension batch standard deviation" without naming the tensor.
- **Computation, reproduced [F].** If the regularized vectors have unit L2 norm, trace(S) <= B/(B-1); at d = 256, B = 4096, lambda_min <= 0.0039072 and L_var >= 0.936698. A random unit-vector batch gave L_var = 0.93671. The §5.1 illustration (lambda0 = 0.1) is unreachable under that reading.
- **Route.** WORDING.
- **New text for `:96-104`.** "For a masked unit r name three tensors: the raw online embedding z_r (differentiable), the predictor output zhat_r, and the raw target embedding zbar_r (stop-gradient), each in R^d. norm(x) = x / max(||x||_2, eps_n), taken over the feature axis, with eps_n registered in the run card. L_pred compares norm(zhat_r) with stopgrad(norm(zbar_r))."
- **New text for `:123-126`.** "L_var and L_cov act on the batch of raw online embeddings z_r before norm. F-J3 evaluates the same z_r."
- **Risk [J].** Choosing the online embedding is the reviewer's recommendation, not the only valid choice. If the owner prefers another tensor, F-J3 must evaluate that tensor and the §5.1 bound must be re-read against it. eps_n has no default here on purpose.

### ML-04: EMA clock (severity warn)

- **Open item [F].** `Engine/04:85-94`: the recurrence has index k with no definition, no initialization, no schedule.
- **Computation, reproduced [F].** I-JEPA momentum 0.996: half-life 172.940 updates; updating on 16 microsteps per optimizer step gives momentum 0.937885 per optimizer step and half-life 10.8087 optimizer steps. I-JEPA's value is confirmed from full text (Appendix A.1: 0.996, rising linearly to 1.0).
- **Route.** WORDING (the policy values are an owner decision).
- **New text after `:94`.** "k counts successful optimizer updates, not microbatches. thetabar_0 is a copy of the online weights at the first update. The update runs once after each successful optimizer step. A skipped step (non-finite gradient or FP16 scaler skip) neither increments k nor updates thetabar. mu_k follows a registered schedule in k (start, end, horizon). thetabar is stored in FP32. The policy for normalization buffers (copied or averaged) is registered. The checkpoint stores thetabar, k, the schedule state and the skip counter."
- **Risk [J].** Low. A wrong schedule choice is a tuning problem, not a spec error.

### ML-05: 160 M parameters without a selected model (severity warn)

- **Open item [F].** `Hardware/00:131` "the nominal 160 M parameter model"; `Engine/01:346-350` hidden width, depth and sparsity are "capacity-study variables"; `Dataset Registry:72` says learning curves decide "model scale". CHIMERA-Bench v3 reports 2,922 complexes (arXiv 2603.13431, v3 dated 2026-06-05, verified; same count in v1 and v2). 160e6 / 2922 = 54,757 parameters per complex; that ratio is not a sample-complexity bound.
- **Assessment [J].** The docs already say "nominal" and defer capacity to learning curves. The falsifier (freeze counts per module, deduplicated clusters, buckets, batch sizes, and compare learning curves) needs data and compute that are not in the vault. Registry rows for PDB, AFDB, OAS and others are `blocked` or `planned`.
- **Route.** WORDING narrows the overclaim; NEW DATA/compute closes the falsifier.
- **Edit to `Hardware/00:131`.** "For the nominal 160 M parameter planning value (not a selected model; module parameter counts, deduplicated training clusters, input buckets and batch sizes are frozen only after the learning-curve study in Engine/01 §4 and Dataset Registry §1.1), a common FP32-parameter AdamW ledger ..."
- **Risk [J].** If the nominal figure is quoted elsewhere as a decision (for example in a sizing record or the thesis), the narrowed wording will disagree with it. Search before editing.

### ALG-02: log-weight arithmetic (severity warn)

- **Open item [F].** `Foundations:666-669` (weights multiplied), `:711` ("A nonfinite value or W_j = 0 is a hard particle-degeneracy failure"), `:736` (record stores "log-weight normaliser"). The ALG-01/03 repair is already in the text (`:674-696`).
- **Computation, reproduced [F].** Two finite log weights (-1000, -1000): float64 exp gives (0, 0), sum 0, which triggers the abort. Max-shifted normalization gives (0.5, 0.5) and ESS 2. float64 underflows below about exp(-745). The reference, Blanchard, Higham and Higham (10.1093/imanum/draa038), says shifted formulas avoid overflow and are about as accurate as unshifted ones (abstract-level support only).
- **Route.** WORDING plus a regression (script in section 3).
- **New text replacing `:711` first sentence.** "Weights are held as log weights. log omega_j is computed from log potentials and log kernel ratios and added to the accumulated log weight. Normalization uses the max-shifted log-sum-exp. Three outcomes are distinguished: support failure (kernel not absolutely continuous), all log weights equal to minus infinity (true degeneracy, hard failure), and NaN or +infinity (numerical fault). Finite log weights never abort, even when their exponentials underflow."
- **Same sentence for `:666-669`:** state the update in the log domain.
- **Risk [J].** The `proof-p2.md:571-578` example (log omega near -5000 from H1 failure) is a case where log weights are finite but all particles are far from the target. Log-domain arithmetic will not abort there; the ESS and the replicate budget (R >= 32) are the detectors. State this so a reader does not take "no abort" as "healthy".

### ALG-04: exact portfolio optimization (severity warn)

- **Open item [F].** `Foundations:1150-1165` and `Engine/07:621-634`: maximize F_cov with size N, collision and format constraints; "If no feasible size-N set exists, the solver returns a typed INFEASIBLE_PORTFOLIO". F_cov is monotone submodular (`Foundations:1190`).
- **Computation, reproduced [F].** With collision = graph edges and c_max = 0 a feasible set is an independent set of size N. C(1000,20) = 339482811302457603895512614793686020778700 and C(1000,2) = 499,500.
- **A measurement I ran (synthetic, illustrative; not Omniverso data) [F].** HiGHS via `scipy.optimize.milp`, N = 20, 300 targets, 8 targets per candidate, random conflict graphs, 20 s limit. n=1000 with 2% edges: OPTIMAL in 15.9 s. n=200 with 5% edges: limit reached, gap 3.2%. n=500 with 5%: limit reached, gap 0.6%. n=1000 with 20% and 50% edges: limit reached, no incumbent. n=100 with 90% and 100% edges: proved infeasible instantly. n=1000 with 95% edges (almost certainly infeasible): no proof after 107 s. All four statuses occur on small random instances.
- **Route.** WORDING plus run-card parameters; no new data.
- **New text replacing `Foundations:1165` last sentence and `Engine/07:633-634`.** "The solver returns exactly one of four statuses. OPTIMAL: an incumbent whose upper bound is proved equal to it. FEASIBLE_WITH_GAP: an incumbent plus the proved bound and relative gap. INFEASIBLE_PORTFOLIO: a proof, from a solver certificate or presolve, that no size-N feasible set exists; a heuristic that finds none does not qualify. UNKNOWN: the budget is exhausted with neither an incumbent nor a proof. The run card registers the pool limit, the solver and version, the objective-gap tolerance and the search budget; none has a default."
- **Risk [J].** Keep the identifier `INFEASIBLE_PORTFOLIO` (the conservation gate pins it). Do not cite a greedy approximation guarantee for the constrained problem; it holds for the cardinality-only case and I have not verified a source.

### P-COMP-01: composed guarantee withdrawn

- **Open item [F].** `Foundations §17.1` (`:1615-1643`). The text says "No end-to-end number is defensible" (`:1641`) and, in the not-established list, "Composed end-to-end guarantee. No composed rate is written" (`:1633`). The entry quotes "Composition: no defensible end-to-end number" as §17.1 text; that phrase is the decisions.jsonl summary, not a quotation from the file.
- **Audit [F].** A search of `documentation/` for "end-to-end", "composed guarantee", "composition", "overall guarantee" finds no chapter that asserts a composed guarantee. The only statements are in §17.1. The empirical scan (`.xtalk/phase3-composition-power-leakage.json`, quoted `:1641`) gives joint-event rates 0.283, 0.165, 0.124, 0.109 against alpha = 0.10 for the four (N_p, n_cal) points.
- **A residual error inside §17.1 [F].** `:1623` says P2 Theorem 1 "licenses the log-weight normaliser field of the run record as an unbiased estimate of log Z_M". `:696` says the opposite and explains why. That is the ALG-01 defect surviving in §17.1. Fix: "licenses reporting the exponentiated field as an unbiased estimate of Z_M; the logarithm is biased low (Jensen)".
- **Route.** WORDING (falsifier option (b)). A real composed guarantee is research plus a calibration cohort: LTT with a separate SMC stability term, instantiated with numbers (`:1633` says neither has been).
- **Edit.** Add one sentence to the head of §17.1: "No gate or consumer in this specification reads a composed end-to-end guarantee; every downstream claim is conditional on one not yet written." Fix `:1623`.
- **Side note [J].** `:1643` ("defensible residue is application and benchmark novelty") predates the 2026-09-04 council, whose chair concluded there is "no defensible benchmark-first claim". The two statements disagree.
- **Risk [J].** The sentence is true only as long as the audit holds. Add the search terms to a prose or link gate if it should stay true.

### P-SAMPLER-01: `controlled_ode_pushforward` has no correctness statement

- **Open item [F].** `Architecture/02 Campaign Execution.md:143-157` and the duplicate `Workflow/06 Campaign execution.md:148-162` offer both modes. `Foundations:615` already records the open item ("Open correctness item"). decisions.jsonl entry 256 (2026-09-05T11:06:35Z, marked irreversible) says the mode "will be REMOVED from the campaign configuration". The three documents still carry it. `ASTRA-INVENT.json` T5: a zero-velocity ODE on N(0,1) is well posed and cannot deliver N(1,1).
- **Conflict with entry 256 [F].** `.omniverso/CONSERVATION-BASELINE-FROZEN.json` pins the token `controlled_ode_pushforward` (and the `transport.sampler_mode` form). `check_conservation.py` exits 1 when a pinned identifier is missing. Deleting the literal fails `verify-conservation` unless the baseline is rebuilt, which the script describes as a scoped decision.
- **Computation [F].** One-dimensional linear Gaussian. Base flow q_u = 2^u q_0 maps N(0,1) to N(0,4). Tilt by exp(beta q) with beta = 0.5 gives N(2.0, 4). Constant-kappa guidance with grad U = 1 gives endpoint mean beta (s-1)/ln s = 0.7213, a 2.8-fold shortfall. Euler simulation with 200k samples: 0.716. A time-varying kappa(u) = beta s^(1+u) does match, so the mismatch is a property of the field, not of ODEs. The tilted law needs the gradient of log h_u, the expected future reward, not grad U at the current state [J].
- **Route.** WORDING plus spec change (validator). No theorem is available from this repo. A real P-ODE would be a solver-consistency bound under Lipschitz assumptions (an error bound, not a target-law result) and a hypothesis-specific tilt statement, both research tasks.
- **Proposed change [J].** Keep the literal, restrict it by a validator on `CampaignConfig` in both files:

```python
    @model_validator(mode="after")
    def _ode_branch_is_exploratory(self) -> "CampaignConfig":
        if self.sampler_profile.mode == "controlled_ode_pushforward" and self.campaign_mode == "export":
            raise ValueError("controlled_ode_pushforward has no correctness proposition; "
                             "export campaigns require registered_stochastic_smc")
```

  `campaign_mode` defaults to `"export"` (`Architecture/02:166`, `Workflow/06:196`), so the ODE branch is excluded by default. Add one sentence to `Foundations §8.3`: "An export campaign cannot select this branch."
- **Risk [J].** This differs from the letter of entry 256 (removal). It keeps the conservation gate green and still blocks the unproven path from export. The user should decide which they want. Both copies of the validator must change together.

### OT-SCALE-01: unspecified OT operating scale

- **Open item [F].** `Foundations §11.1` (`:865-894`) defines n_R and n_E as symbols.
- **What has changed [F].** `verify-p3.py` now says in its header that (20, 10) is the "teaching campaign" example, that 4.5 Å comes from `Data pre- and postprocessing/00 Preprocessing contract.md` (lines 30, 40, 87) and that valence 3 and 5 are "illustrative placeholders... a documentation gap". `verify-p3.json` carries a `parameter_provenance` block and the key `non_vacuous_at_realistic_parameters` no longer exists anywhere except in `OPEN-GAPS.json`. `Foundations:983` and `:994` already say "teaching-campaign scale" and "the operating-regime choice must therefore be recorded per campaign". The (20, 10) values are in `Engine/00 Overview.md` line 24 as a registered example (twenty transported residues, ten-residue epitope).
- **Correction to the entry [F].** "4.5 angstrom returns zero hits in Engine/*.md" is true, but the rule is defined in the Preprocessing contract. The cutoff has no citation there.
- **Still open [F].** No "operating interface scale" block; no citation for 4.5 Å; no source at all for valence 3 and 5; `verify-p3.py` hard-codes the values.
- **Route.** WORDING (state scale as a campaign input, example flagged) plus CODE (read constants from one record) plus LITERATURE for the 4.5 Å cutoff (not done; see below).
- **Edit.** Add a short block under §11.1: "n_R and n_E are campaign inputs fixed by the epitope and editable-residue masks; the contact cutoff is the project cutoff of the Preprocessing contract (4.5 Å); valence is a free campaign parameter with no registered default. The teaching example n_R = 20, n_E = 10 is illustrative. Statements about P3(b) bite points hold at the stated scale only." Change `verify-p3.py` to read `n_R`, `n_E`, `cutoff`, `v_R`, `v_E` from one JSON record.
- **Why the falsifier cannot be met as written [J].** It asks for a fixed value with a citation for each. No source exists in the vault for valence, and I did not verify a citation for 4.5 Å, so I will not add one. Declaring valence a free campaign parameter is the honest closure. Mark as narrow-only.
- **Risk [J].** Choosing a single scale and citing it would hide that these are per-campaign quantities.

### JAM-2-FIGS-01: unverified JAM-2 figures

- **Open item [F].** `.xtalk/NOVELTY-COUNCIL.json` (`NOT_verified_by_chair.jam2_figures`): "16/16 targets, ~39% VHH-Fc and 18% mAb, 45 designs per format".
- **Use in the vault [F].** A search of every markdown, json, py, jsonl and yaml file finds JAM-2 only in `.xtalk/NOVELTY-COUNCIL.json`, `decisions.jsonl` (entries 234, 238, 244) and `OPEN-GAPS.json`. No file under `documentation/` mentions it. No documentation claim depends on it.
- **What I found [F].** A public mirror page (hyper.ai, "Nabla-JAM2") reproduces the abstract with all four figures: 16 unseen targets, 39% VHH-Fc, 18% mAb, 45 designs per format, and names the source PDF `https://nabla-public.s3.us-east-1.amazonaws.com/2025_Nabla_JAM2.pdf` (publisher Nabla Bio, no DOI). I did not read the PDF: the page fetcher refused it as larger than 10 MB, and the browser route would download it. Downloading needs your permission. So the figures are now confirmed in a second, secondary place and remain unconfirmed in the primary.
- **Route.** LITERATURE (partial) and WORDING.
- **Option A.** With your permission, download the PDF to the scratchpad, read the abstract and the target table, and update `NOVELTY-COUNCIL.json` (about 0.5 h). Status would be "vendor technical report, not peer reviewed".
- **Option B (falsifier option 2).** The entry asks for a sentence in `Engine/*`. No Engine chapter mentions JAM-2, so a sentence there would introduce the topic to deny it [J]. Better: record in the closure note for the entry that a search of `documentation/` finds no dependence, and keep the council file as is.
- **Risk [J].** Treating a vendor report as verified would repeat the AIntibody mistake the chair corrected in decisions entry 234.

## 2. Citation check

Method (by delegated checker, 2026-10-04/05): Crossref, DataCite, arXiv API and HTML, Europe PMC, PubMed, bioRxiv API. Full text means the paper body was read.

| Identifier | Resolves | Matches description | Says what the entry says |
|---|---|---|---|
| 10.64898/2025.12.23.696170 (BIO-03) | Yes, Crossref (openRxiv, posted 2025-12-23); PMID 41509378; PMC12776457 | Yes: Jedlitzke, Wissett, Nguyen, Ghedin, Sormanni, bioRxiv v1 | Yes, full text. Target-only scores; R = 0.96 (COVOX-40); median R = 0.88 over eight antibodies; "not a general predictor of binding affinity". The entry's reading of the paper is right. The paper does not support the Engine/07 extension at `:748`. No journal version found; Crossref `relation` is empty (record indexed 2025-12-29, may be stale). |
| 10.1073/pnas.1711720115 (BIO-04) | Yes, Crossref; PMC5828577 | Yes: van de Bovenkamp et al., PNAS 115(8):1901-1906, 2018 | Abstract: yes for binding. "Seven of eight" confirmed in the vault's local full-text copy, not on the web (publisher walls blocked the checker). "Specificity" not found. |
| 10.1371/journal.pone.0100736 (BIO-05) | Yes; PMC4069079 | Yes: Sydow et al., PLoS ONE 2014 | Yes, full text: 37 mAbs, pH 6.0, 40 °C, 2 weeks, LC-MS/MS, hotspot at 3% or more. |
| 10.1038/s41467-022-35276-4 (BIO-07) | Yes; PMC9729196 | Yes: Harvey et al., Nat Commun 2022 | Counts yes (65,147 and 69,155). 134,302 is derived. Labels are pool membership, not measured per-sequence values. |
| 2105.04906 (ML-01, ML-03) | Yes (v3) | Yes | Yes, full text: hinge on std with gamma = 1, eps = 1e-4; covariance sum of squared off-diagonal entries over d; loss on un-normalized expander outputs. |
| 1910.02054 (ML-02) | Yes (v3) | Yes | Model-state arithmetic yes (2+2+12 = 16 bytes per parameter). Says nothing about gradient-accumulation checkpoints. It does not support the ML-02 claim; the claim rests on my computation. |
| PyTorch `what_is_state_dict` (ML-02) | Page exists | n/a | Does not mention `.grad`. The Optimizer.state_dict API page implies it ("parameter itself is NOT saved") without stating it. |
| 2301.08243 (ML-04) | Yes (v3) | Yes | Yes, full text: momentum 0.996 rising linearly to 1.0 (Appendix A.1). |
| 10.48550/arXiv.2603.13431 (ML-05) | Yes via DataCite and arXiv (Crossref empty, expected) | Yes | Yes: 2,922 complexes in v1, v2 and v3; v3 dated 2026-06-05. |
| 10.1093/imanum/draa038 (ALG-02) | Yes; arXiv 1909.03469 is the older-titled preprint | Yes | Abstract only: shifted formulas avoid overflow and are about as accurate as unshifted. |
| 10.1007/978-1-4684-2001-2_9 (ALG-04) | Yes; Karp 1972 chapter | Yes | Not read (paywall). Karp's list names CLIQUE and NODE COVER; independent set is the complement-graph equivalent of clique. The entry's use (NP-hardness) is sound. |

Also resolved (existence and title only): 10.3389/fimmu.2023.1231623 (Gordon et al.), 10.1371/journal.pone.0169535 (Abdiche et al.), 1903.04797, 1705.11140, 10.1038/s41467-024-55676-y (Boger et al.), 2208.02814.

Not resolved: none. Not verified as stated: the adalimumab claim from web sources (verified from the vault copy), the ZeRO and PyTorch-recipe support for ML-02.

## 3. Verified computations and a regression script

All numbers below were recomputed in a scratch directory and match the Astra review: 0.0622711; 0.00317576; 19.6082; 80297; 0.0039072; 0.936698; 172.940; 0.937885; 10.8087; the C(1000,20) integer; (0,0) underflow with ESS 2. Script run result: 22 checks, 22 PASS. It follows the style of `.xtalk/regression-alg01-alg03.py` and can be added as `.xtalk/regression-open-gaps.py` and listed under the `verify-math` target.

```python
"""Exact or closed-form checks behind the open-gap closures (ML-01..04, ALG-02, ALG-04,
BIO-07, P-SAMPLER-01). Style follows .xtalk/regression-alg01-alg03.py: PASS/FAIL, exit 1."""
import math, sys
import numpy as np
FAIL = []
def check(name, got, want, tol=1e-9):
    ok = abs(got - want) <= tol * max(1.0, abs(want))
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: got {got!r}, want {want!r}")
    if not ok: FAIL.append(name)

# ML-01: covariance noise budget of F-J3
d, tau, delta, lam0 = 256, 1.0, 1e-4, 0.1
kmax = (tau**2 - delta - lam0) ** 2 / (d - 1)
check("ML-01 kappa_max(eta=0)", kmax, 0.0031757647450980394)
check("ML-01 E[Lcov] at B=4096", (d-1)/(4096-1), 0.06227106227106227)
check("ML-01 gap at B=4096", ((d-1)/4095)/kmax, 19.608210075126298)
check("ML-01 B needed", math.ceil(1 + (d-1)/kmax), 80297)
rng = np.random.default_rng(0); H = rng.standard_normal((200, d)); Hc = H - H.mean(0)
check("ML-01 rank(S) at B=200", np.linalg.matrix_rank(Hc.T @ Hc / 199), 199)
check("ML-01 largest d at B=200",
      max(k for k in range(2, 60) if (k-1)/199 <= (tau**2-delta-lam0)**2/(k-1)), 13)

# ML-03: unit-norm vectors cannot reach lambda0 = 0.1
B = 4096
check("ML-03 lambda_min <=", (B/(B-1))/d, 0.003907203907203907)
check("ML-03 L_var >=", 1 - math.sqrt(B/((B-1)*d) + delta), 0.9366975205287825)

# ML-04: EMA clock, momentum 0.996, 16 accumulation steps
m = 0.996
check("ML-04 half-life per update", math.log(.5)/math.log(m), 172.93999003737392)
check("ML-04 momentum per microstep update", m**16, 0.9378846214797821)
check("ML-04 half-life in optimizer steps", math.log(.5)/math.log(m**16), 10.80874937733587)

# ALG-02: float64 underflow of finite log weights
x = np.array([-1000.0, -1000.0])
check("ALG-02 naive sum of exp", float(np.exp(x).sum()), 0.0)
w = np.exp(x - x.max()); w /= w.sum()
check("ALG-02 max-shifted ESS", float(1/np.sum(w**2)), 2.0)

# ALG-04: search-space size
check("ALG-04 C(1000,2)", math.comb(1000, 2), 499500)
check("ALG-04 C(1000,20)", math.comb(1000, 20), 339482811302457603895512614793686020778700)

# BIO-07: zero inter-oracle difference, Spearman 1, reversed outcome ranking
from scipy.stats import spearmanr
u = np.random.default_rng(0).uniform(.01, .99, 500)
check("BIO-07 mean |r1-r2|", float(np.abs((1-u)-(1-u)).mean()), 0.0)
check("BIO-07 spearman(r1,r2)", float(spearmanr(1-u, 1-u)[0]), 1.0)
check("BIO-07 spearman(r1,y)", float(spearmanr(1-u, u)[0]), -1.0)

# P-SAMPLER-01: guided ODE endpoint law is not the tilted target (1-D linear Gaussian)
s, beta = 2.0, 0.5
check("P-SAMPLER guided-ODE mean", beta*(s-1)/math.log(s), 0.7213475204444817)
check("P-SAMPLER tilted-target mean", beta*s**2, 2.0)

# ML-02: gradient-accumulation resume (needs torch)
try:
    import torch, copy
    def run(save_grad):
        p = torch.nn.Parameter(torch.tensor(0.0)); opt = torch.optim.SGD([p], lr=1.0)
        p.grad = torch.tensor(1.0)
        ck = dict(p=p.detach().clone(), opt=copy.deepcopy(opt.state_dict()), g=p.grad.clone())
        q = torch.nn.Parameter(torch.tensor(0.0)); o = torch.optim.SGD([q], lr=1.0)
        with torch.no_grad(): q.copy_(ck["p"])
        o.load_state_dict(ck["opt"]); q.grad = torch.tensor(2.0) + (ck["g"] if save_grad else 0.0); o.step()
        return q.item()
    check("ML-02 resume without grads", run(False), -2.0)
    check("ML-02 resume with serialised grads", run(True), -3.0)
except ImportError:
    print("  SKIP  ML-02 (torch not installed)")
sys.exit(1 if FAIL else 0)
```

## 4. Side findings (not among the 15)

1. **[F]** `Foundations:1623` repeats the unbiased-log claim that `:696` retracts (ALG-01 regression inside §17.1).
2. **[F]** `Foundations:466`: kappa_max(eta = 0) printed as 3.16e-3; the formula gives 3.1758e-3.
3. **[F]** Registry row F-J3 (`Benchmarking/03:24`) was not updated for the minimum-diagonal tightening that Engine/04 `:252-257` and `:352` describe.
4. **[F]** Registry row F-ORAC (`:51`) cites a "§4.4 prediction-powered rectifier" that does not exist in Engine/07.
5. **[F]** decisions.jsonl entry 256 records the removal of `controlled_ode_pushforward` as irreversible, but Architecture/02, Workflow/06 and Foundations §8.2 still expose it, and the conservation gate pins the literal.
6. **[F]** `_rewrite/thesis/md/02-foundations.md:95` quotes the count of 15 open entries.

## 5. Table

"Can close now": **yes** means the falsifier's condition can be met with edits and scripts that need nothing outside the vault. **narrow-only** means wording removes the overclaim but the falsifier's own condition stays unmet. **no** means it needs data or sources not in the vault. Effort is hours of editing, scripts and gate re-runs; lab and compute time are listed separately.

| id | Route | Effort (h) | Who or what is needed | Can close now |
|---|---|---|---|---|
| BIO-03 | WORDING | 0.5 | BIO reviewer sign-off | yes |
| BIO-04 | WORDING + NEW DATA | 2 for spec; lab separate | Glycopeptide LC-MS and matched binding assays per construct and host to qualify any glycosylated binder | yes (by restriction); occupancy evidence no |
| BIO-05 | WORDING (+ NEW DATA) | 1.5 incl. registry re-sign | Site-resolved forced-degradation assay per product, for any stability claim | yes |
| BIO-07 | WORDING + ANALYSIS + NEW DATA | 3.5 (1.5 wording, 2 to define rectifier) | Owner decision on the rectifier; held-out construct-matched panel outcomes for any calibration claim | yes (restrict consumer); calibration no |
| ML-01 | ANALYSIS + WORDING | 3 | Owner choice of d and B (or pooling); script above | yes, after owner decision |
| ML-02 | WORDING + ANALYSIS | 1.5 | Owner confirms boundary-only checkpoints | yes |
| ML-03 | WORDING | 1.5 | Owner confirms the regularized tensor and eps_n | yes |
| ML-04 | WORDING | 1.5 | Owner picks momentum schedule and buffer policy | yes |
| ML-05 | WORDING + NEW DATA | 0.5 wording; weeks of compute | Realised deduplicated manifests; antibody-only and pretrained learning curves | narrow-only |
| ALG-02 | WORDING + ANALYSIS | 2 | None | yes |
| ALG-04 | WORDING + ANALYSIS | 2 | Owner registers pool limit, solver, gap, budget per campaign | yes |
| P-COMP-01 | WORDING (+ research) | 1 for wording | A real composed guarantee needs research and a calibration cohort | yes via falsifier option (b) |
| P-SAMPLER-01 | WORDING + spec change + ANALYSIS | 2 | User decision: demote to exploratory (my proposal) or remove (entry 256) and rebuild the conservation baseline | yes by demotion; theorem no |
| OT-SCALE-01 | WORDING + CODE + LITERATURE | 3 | A citation for the 4.5 Å cutoff (not verified here); no source exists for valence | narrow-only |
| JAM-2-FIGS-01 | LITERATURE (partial) + WORDING | 0.5 to 1 | Your permission to download the vendor PDF (option A), or record non-dependence (option B) | yes via option B; primary verification needs the download |
