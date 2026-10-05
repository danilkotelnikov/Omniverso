> Note on equations: equations are transcribed from the arXiv HTML rendering and lightly normalized for readability; symbol definitions follow the paper. Affiliation: Duke University, Durham, NC, USA. Code: https://github.com/YeungYathin/Clin-JEPA

## Abstract

We present Clin-JEPA, a multi-phase co-training framework for joint-embedding predictive (JEPA) pretraining on EHR patient trajectories. JEPA architectures have enabled latent-space planning in robotics and high-quality representation learning in vision, but extending the paradigm to EHR data -- to obtain a single backbone that simultaneously forecasts patient trajectories and serves diverse downstream risk-prediction tasks without per-task fine-tuning -- remains an open challenge. Existing JEPA frameworks either discard the predictor after pretraining (I-JEPA, V-JEPA) or train it on a frozen pretrained encoder (V-JEPA 2-AC), leaving the encoder unaware of the rollout signal that the retained predictor must use at inference; co-training the encoder and predictor under a shared JEPA prediction objective would supply this grounding, but naive co-training is unstable, with representation collapse and online/target drift causing autoregressive rollout to diverge. Clin-JEPA's five-phase pretraining curriculum -- predictor warmup, joint refinement, EMA target alignment, hard sync, and predictor finalization -- addresses each failure mode by phase, stably co-training a Qwen3-8B-based encoder and a 92M-parameter latent trajectory predictor. On MIMIC-IV ICU data, three independent evaluations support the framework: (1) latent $\ell_1$ rollout drift uniquely converges (-15.7%) over 48-hour horizons while baselines and ablations diverge (+3% to +4951%); (2) the encoder learns a clinically discriminative latent geometry (deteriorating-patient cohorts displace 4.83$\times$ further than stable patients in latent space, vs $\leq$2.62$\times$ for baseline encoders); (3) a single backbone outperforms strong tabular and sequence baselines on multi-task downstream evaluation. Clin-JEPA achieves mean AUROC 0.851 on ICareFM EEP and 0.883 on 8 binary risk tasks (+0.038 and +0.041 vs baseline average).

## Core method

### Problem and the two deployed components

Clin-JEPA treats an ICU stay as a high-dimensional dynamical system and deploys **two** components at inference: (a) an **LLM-based encoder** $E$ that maps EHR text into a continuous latent space, and (b) a **latent trajectory predictor** $P_\theta$ (a Transformer) that autoregressively predicts patient trajectories *in that latent space*.

A patient's stay is modeled over a 72-hour window discretized into one-hour bins, yielding a state–action sequence of length $T \leq 72$ preceded by a static demographics descriptor $d$:

$$\mathcal{S} = \big\{\, d,\;(s_1,a_1),\;(s_2,a_2),\;\ldots,\;(s_T,a_T)\,\big\},$$

where $s_t$ records all observations during hour $t$ (in original temporal order) and $a_t$ enumerates interventions active during hour $t$.

**EHR trajectory tokenization (text-based, not numeric vectors).** State $s_t$, action $a_t$, and demographics $d$ are serialized as structured **natural-language text fragments**, e.g. state `"t=12h || Heart rate: 88 bpm. MAP: 62 mmHg. Lactate: 2.1 mmol/L. …"` and action `"t=12h || Norepinephrine: 0.08 mcg/kg/min. Propofol: 40 mcg/kg/min. …"`. Every individual reading (including repeated measurements of the same variable within an hour) is preserved in temporal order as a lossless serialization. This representation requires **no missing-value imputation, no normalization, and no hand-engineered features**; missing readings are simply absent, and numeric values appear in natural clinical units. The encoder's self-attention parses intra-hour dynamics; the predictor composes the per-hour embeddings into inter-hour dynamics.

**Encoder.** Each of the three text inputs is independently mapped to a 4096-dim latent by a **Qwen3-8B** model whose base weights are **frozen** and adapted via lightweight **LoRA** adapters, taking the last-token hidden state as the embedding:

$$z_t = E(s_t),\qquad u_t = E(a_t),\qquad z_d = E(d),\qquad z_t, u_t, z_d \in \mathbb{R}^{4096}.$$

LoRA adapters are first initialized by supervised next-token-prediction SFT on per-hour state/action text, then refined jointly with the predictor under the co-training curriculum.

**Central objective — autoregressive latent rollout.** The goal is to predict the future latent trajectory over an $H$-hour horizon, autoregressively in $\mathbb{R}^{4096}$:

$$\hat{z}_{t+h} = P_\theta\!\big(\tilde{z}_{1:t+h-1},\; u_{1:t+h-1},\; z_d\big),\qquad h = 1,\ldots,H,$$

where $\tilde{z}_j = z_j$ for $j \leq t$ (encoded ground truth) and $\tilde{z}_j = \hat{z}_j$ for $j > t$ (the predictor's own prior output fed back at each rollout step). The encoded history $\{z_1,\ldots,z_t\}$ together with the rollout $\{\hat{z}_{t+h}\}_{h=1}^{H}$ serves as the downstream patient-state representation.

**Predictor architecture.** $P_\theta$ is a Transformer encoder (~92M parameters) operating entirely in the 4096-dim latent space. It consumes the interleaved sequence $[z_d, z_1, u_1, z_2, u_2, \ldots, z_T, u_T]$ of length $2T+1$, with $z_d$ at position 0 as a global context token. Each embedding is projected $\mathbb{R}^{4096} \to \mathbb{R}^{1024}$ by one of three modality-specific linear maps:

$$h_t^{(s)} = W_s\, z_t,\qquad h_t^{(a)} = W_a\, u_t,\qquad h_d = W_d\, z_d,\qquad W_s, W_a, W_d \in \mathbb{R}^{1024 \times 4096},$$

plus a learned absolute positional embedding. **Self-attention is block-causal**: demographics is globally visible; tokens within a timestep block attend bidirectionally; across blocks attention is strictly causal. An output linear projection yields the absolute next-state prediction $\hat{z}_{t+1} \in \mathbb{R}^{4096}$ from each state position.

**At inference**, $P_\theta$ is **retained** and rolls out autoregressively: each predicted $\hat{z}_{t+h}$ is fed back as the state input for step $t+h+1$. Unlike token-LM autoregression (which samples a discrete token), this feeds back the predicted **continuous embedding** directly — a deterministic conditional-mean composition letting a single predictor cover all horizons $h = 1,\ldots,H$ with one shared model.

### Why naive co-training fails (the load-bearing claim)

Co-training the encoder and predictor under a shared JEPA objective is what supplies *dynamic grounding*: it produces an encoder whose representations are organized so the predictor can compose them into long autoregressive trajectories, and distinguishes Clin-JEPA from V-JEPA 2-AC (predictor trained on a *frozen* encoder, so the encoder never sees the rollout signal) and from I-JEPA / V-JEPA (predictor discarded after pretraining). **But naive co-training in the shared latent space is unstable, exhibiting two characteristic failure modes:**

1. **Representation collapse** — the encoder, dragged by an untrained ("cold") predictor's strong gradient pull, degenerates to (near-)constant outputs that the predictor can match trivially.
2. **Online/target space drift** — the predictor learns to forecast in a *moving* target latent space; under autoregressive rollout it accumulates error and **diverges**.

### Co-training objective and EMA target encoder

The predictor minimizes the $\ell_1$ distance between its predicted next-state embedding and the **target encoder's** embedding of the actual next state. Over the set $\mathcal{V}$ of valid (sample $b$, time $t$) pairs in a batch, the teacher-forcing loss is:

$$\mathcal{L}_{\text{TF}} = \frac{1}{|\mathcal{V}|}\sum_{(b,t)\in\mathcal{V}} \big\| \hat{z}_{t+1}^{(b)} - z_{t+1}^{\text{target},(b)} \big\|_1,$$

where $\|\cdot\|_1$ is the $\ell_1$ norm over the 4096 embedding dimensions. The total per-step loss adds a short autoregressive rollout term, $\mathcal{L} = \mathcal{L}_{\text{TF}} + \mathcal{L}_{\text{roll}}$, where $\mathcal{L}_{\text{roll}}$ averages the same $\ell_1$ penalty over a **2-step** autoregressive horizon to encourage multi-step stability. $\ell_1$ (rather than MSE) is used for robustness to heavy-tailed clinical lab distributions.

A separate **target encoder** (architecturally identical: frozen Qwen3-8B + LoRA) is updated as an **exponential moving average** of the online encoder:

$$\theta_{\text{target}} \leftarrow \tau\, \theta_{\text{target}} + (1-\tau)\, \theta_{\text{online}},$$

applied at each optimizer step with momentum $\tau = 0.996$ (matching I-JEPA's default). The target encoder is a **stop-gradient anchor** only, carries no projection head, and is **discarded entirely at inference**.

The rollout loss has two regimes: **native rollout** (used when online $\equiv$ target) chains the predictor's own output back as next-step input, mirroring inference; **teacher-forced rollout** (used when online $\neq$ target) substitutes the real online embedding at each rollout step, preventing a space-mismatch failure where outputs trained to land in target space are fed back into an online-space pipeline.

### The five-phase curriculum (in order)

A single shared SFT-initialized encoder, the same 92M predictor architecture, and the EMA target are used throughout; the phases differ in what is trainable and which rollout regime applies. Each phase fixes a specific failure mode:

1. **Phase 1 — Predictor warmup.** The predictor is trained *alone* against the frozen SFT-initialized encoder, warming up the cold predictor on initial trajectory dynamics. **Fixes representation collapse:** without warmup, when the encoder unlocks in Phase 2 the cold predictor immediately exerts a strong gradient pull dragging the encoder to trivial constant embeddings.
2. **Phase 2 — Joint refinement (co-training).** The encoder LoRA adapters are unlocked and optimized *together* with the predictor under the same JEPA objective, using **teacher-forced rollout** to sidestep the space mismatch. This is the **only** phase where the predictor's gradient reaches the encoder, and therefore the phase that makes the encoder's representations **dynamically grounded** (the starred phase in the paper's framework figure).
3. **Phase 3 — EMA target alignment.** The online encoder is re-frozen and the EMA target **smoothly catches up** to it. **Fixes drift via a soft buffer:** this prevents an abrupt parameter jump (at the upcoming hard sync) that would destabilize the predictor.
4. **Phase 4 — Hard sync.** An **instantaneous parameter copy** from online to target eliminates any residual online/target mismatch before native rollout resumes. **Fixes online/target drift** directly.
5. **Phase 5 — Predictor finalization.** The predictor is trained on the now-stabilized encoder under **native autoregressive rollout** (the same regime as inference), using the remaining compute budget to fully converge on the refined encoder representations.

A five-paradigm ablation (Section 5.2) empirically validates that each component is necessary.

## Key results / numbers

**Dataset = MIMIC-IV ICU.** 84,497 stays from 64,874 unique patients; **patient-level 70/15/15** train/val/test split (all of a patient's stays in the same split, preventing leakage). 1-hour resolution, $T_{\max} = 72$ h; stays >72 h yield overlapping windows at stride 12 h, totaling ~197K training windows. Inclusion: age $\geq$18, ICU LOS $\geq$6 h, $\geq$1 observation event. Features built from MIMIC-IV raw tables + official mimic-code derived concept tables (vitals, blood gas, chemistry, CBC, coagulation, etc.; full inventory in Appendix A).

**Pretraining compute.** Five-phase curriculum run on **8$\times$ NVIDIA H200 GPUs for ~54 GPU-hours**. (Full optimizer/architecture hyperparameters are deferred to Appendix B, whose detailed table is not in the retrieved HTML body.)

**Evaluation order: train → diagnose → apply**, across three independent axes.

### Axis 1 — Co-training stability and convergence (the central evidence)

Two signals: **rollout drift** (the $\ell_1$/L1 distance between the predictor's autoregressive output $\hat{z}_{C+h}$ and the encoder's true forward output $z_{C+h}$ over a **48-hour** horizon, normalized by the $h{=}1$ value, evaluated at context $C{=}24$ on the held-out test split) and **representation collapse** ($z_{\text{std}}$, the std of encoder output — a standard self-supervised collapse indicator).

Rollout drift over the 48-h horizon (relative to $h{=}1$):

| Training paradigm | 48-h rollout drift | Behavior |
|---|---|---|
| **Clin-JEPA (full)** | **−15.7%** | uniquely **converges** |
| V-JEPA 2-AC style | +3.4% | essentially flat |
| SFT baseline (no JEPA refinement) | +6.8% (median) | modest divergence |
| Clin-JEPA **w/o warmup** (Phase 1 removed) | **+367%** | diverges catastrophically |
| Clin-JEPA **w/o alignment** (Phases 3+4 removed) | **+4951%** | diverges catastrophically |

- **Only Clin-JEPA converges** (−15.7%) while all baselines/ablations stay flat or diverge (+3% to +4951%). The paper interprets convergence as reflecting clinical reality: most ICU patients transition toward a stable physiological attractor near end-of-stay, so a predictor that learned the dynamics predicts late-horizon states *better* than early-horizon ones.
- **Representation collapse:** without warmup (V-JEPA 2-AC style and Clin-JEPA w/o warmup), the encoder collapses during early JEPA refinement — $z_{\text{std}}$ drops **below 0.05**, ~7% of the SFT-pretrained baseline ($z_{\text{std}} = 0.700$) and below the operational threshold where downstream linear probes fail to converge. The two warmup-protected variants maintain healthy $z_{\text{std}}$.
- **Collapse and drift are independent failure modes** (joint $z_{\text{std}}$ vs drift plot): only Clin-JEPA — with **both** warmup and alignment — occupies the desired (high-$z_{\text{std}}$, low-drift) quadrant. The +4951% w/o-alignment case is caused by the predictor learning to map online-space contexts to target-space outputs, then chaining those outputs back as online-space inputs, compounding error across the rollout.

### Axis 2 — Latent geometry diagnosis (what the encoder learned)

Two extreme phenotypes from the test set: **50 deteriorating** patients ($\Delta\text{SOFA} \geq 3$ over 72 h) and **50 stable** patients (constant severity); per-hour 4096-dim embeddings projected through per-encoder UMAP fits.

- **Cohort displacement ratio** (deteriorating-cohort centroid displacement ÷ stable-cohort centroid displacement over 72 h): **Clin-JEPA 4.83$\times$**, V-JEPA 2-AC style **2.62$\times$**, SFT **1.03$\times$**. The "deeper signature" is that a good encoder keeps **stable** patients steady (low noise drift) while letting deteriorating patients traverse a long arc; SFT drifts both cohorts nearly equally (noise-dominated).
- **Per-patient net-displacement separation:** Cohen's $d = 0.598$ (medium-large; $p = 2.7\times10^{-4}$) for Clin-JEPA, vs $d = 0.058$ (n.s.; $p = 0.53$) for V-JEPA 2-AC style and $d = 0.408$ (small-medium; $p = 0.027$) for SFT. The standardized Cohen's $d$ confirms the ~10$\times$ gap over V-JEPA 2-AC is real, not a UMAP scale artifact.
- **Discriminative power grows with horizon:** Clin-JEPA's cohort centroids reach **maximum divergence 10.05 UMAP units at hour 66** (mean 6.87 over 72 h) — clearest separation *near the end* of the window. V-JEPA 2-AC style peaks early (hour 27, divergence 4.26) then converges back; SFT drifts apart slowly (mean 2.50). Clin-JEPA is the only paradigm whose discriminative power *grows* with horizon — the property an inference-time autoregressive simulator requires. (Structural cause for V-JEPA 2-AC's early-peak-then-collapse: its bidirectional masked-reconstruction pretraining never sees the rollout signal.)

### Axis 3 — Downstream multi-task evaluation (single backbone, no per-task fine-tuning)

The deployed model (encoder + retained predictor) serves all tasks from one set of latent embeddings; encoder context fixed to **$C = 24$ h**. Baselines (Ridge, **LightGBM**, **LSTM**, **TCN**) are *retrained per-task* on hand-engineered raw features.

- **Track 1 — ICareFM Early Event Prediction (EEP):** 7 multi-criteria event-prediction tasks (circulatory, respiratory, kidney, liver, hyperglycemia, sepsis-3, decompensation) at 8–48 h horizons.
- **Track 2 — stay-level clinical risk benchmark:** 8 admission-anchored binary outcomes (six mortality variants, prolonged-stay-7d, sepsis-ever) on 10,346 test stays.

Two probe feature configs (shallow one-hidden-layer ReLU MLP): **history-only** $z_{\text{hist}}$ (pooled embeddings of the 24-h context) and **history-plus-future** $z_{\text{full}} = z_{\text{hist}} \oplus z_{\text{fut}}$ (adding pooled embeddings of the predictor's autoregressive rollout over the remaining trajectory).

Headline mean numbers (Clin-JEPA with $z_{\text{full}}$):

| Track | Metric | Clin-JEPA ($z_{\text{full}}$) | Best baseline | Delta | Encoder ablations |
|---|---|---|---|---|---|
| Track 1 (ICareFM EEP) | mean AUROC | **0.851** | LightGBM 0.827 | +0.024 | V-JEPA 2-AC 0.831; SFT 0.818 |
| Track 2 (8 binary risk) | mean AUROC | **0.883** | LSTM 0.865 | +0.018 | — |
| Track 1 | mean AUPRC | 0.408 | 0.406 (ties strongest baseline) | +0.002 | — |
| Track 2 | mean AUPRC | 0.601 | 0.566 | +0.035 | — |

- Abstract-level summary vs **baseline average**: **+0.038** AUROC on ICareFM EEP and **+0.041** AUROC on the 8 binary risk tasks.
- **Retained predictor adds value:** the $z_{\text{hist}} \to z_{\text{full}}$ transition (isolating the predictor's contribution) gives **+0.019 mean AUROC** on Track 2, with Clin-JEPA winning **all 8 of 8** outcomes — confirming retained-predictor value beyond the latent-rollout metric.
- **Where gains concentrate** (temporal composition tasks): Track 1 — kidney injury **+0.111** AUROC vs LightGBM, sepsis-3 **+0.057**, decompensation **+0.189**; Track 2 — prolonged-stay-7d **+0.087** vs LSTM, sepsis-ever **+0.068**. On simpler threshold/acuity tasks, feature-engineered baselines already extract near-sufficient signal and Clin-JEPA matches them within bootstrap CI. Pattern: **gains where temporal composition matters, ties where it does not.** (Per-task tables + 95% bootstrap CIs are in Appendix C, not present in the retrieved HTML body.)

## Limitations

The paper does **not** include a dedicated "Limitations" section, so explicit author-stated limitations are minimal. Grounded constraints evident from the text:

- **Single-center data.** All experiments use **MIMIC-IV ICU only**; no external/multi-center validation is reported. (Related work explicitly cites documented cross-institution transferability challenges for EHR foundation models, but Clin-JEPA itself is evaluated in-distribution on MIMIC-IV.)
- **ICU / windowed scope.** Modeling is confined to ICU stays over a 72-h window at 1-hour resolution (adults, LOS $\geq$6 h, $\geq$1 observation event); longer stays are handled only via overlapping 72-h windows at stride 12 h.
- **Compute and scale.** Pretraining is a sizeable run (8$\times$ H200, ~54 GPU-hours) on a frozen Qwen3-8B with LoRA; full hyperparameters are deferred to an appendix. The downstream comparison uses shallow MLP **linear/probe** evaluation rather than full fine-tuning.
- **Curriculum complexity / stability sensitivity.** The central finding is that the method *requires* a five-phase EMA-based curriculum to remain stable — removing single components (warmup, or alignment) causes catastrophic divergence (+367% / +4951%), indicating the recipe is delicate and the failure modes are real and easily triggered.

*(No fabrication: the above are inferred from method/dataset descriptions in the body; the paper does not enumerate these as formal limitations.)*

## References (condensed)

Selected from the paper's 31 references (full list in source):

- I-JEPA — Assran et al., "Self-supervised learning from images with a joint-embedding predictive architecture," CVPR 2023. [ref 2]
- V-JEPA — Bardes et al., "Revisiting feature prediction for learning visual representations from video," arXiv:2404.08471, 2024. [ref 5]
- V-JEPA 2 / V-JEPA 2-AC — Assran et al., "V-JEPA 2: self-supervised video models enable understanding, prediction and planning," arXiv:2506.09985, 2025. [ref 3]
- LeCun, "A path towards autonomous machine intelligence v0.9.2," 2022 (JEPA position paper). [ref 20]
- LLM-JEPA — Huang, LeCun, Balestriero, arXiv:2509.14252, 2025. [ref 16]
- VL-JEPA — Chen et al., arXiv:2512.10942, 2025. [ref 8]
- SMB-Structure — Adam et al., "The patient is not a moving document: a world model training paradigm for longitudinal EHR," arXiv:2601.22128, 2026 (closest medical JEPA adaptation; encoder-only downstream use). [ref 1]
- medDreamer — Xu et al., model-based RL with latent imagination on EHRs, ACM SIGKDD 2026. [ref 30]
- "Latent physiology as language: a state-space foundation model for multimodal ICU and EHR representation learning," Lowe et al. [ref 22]
- CLARITY — Ding et al., "Medical world model for guiding treatment decisions ... in latent space," arXiv:2512.08029, 2025. [ref 11]
- Qazi et al. survey, "Beyond generative AI: world models for clinical prediction, counterfactuals, and planning," arXiv:2511.16333, 2025. [ref 25]
- ICareFM ICU foundation model — Burger et al., "A foundation model for intensive care...," medRxiv 2025 (source of Track 1 EEP benchmark). [ref 6]
- Burkhart et al., "Foundation models for EHR: representation dynamics and transferability," arXiv:2504.10422, 2025. [ref 7]
- MIMIC-IV — Johnson et al., Scientific Data 2023. [ref 17]
- Baselines: LightGBM (Ke et al., NeurIPS 2017) [18]; LSTM (Hochreiter & Schmidhuber, 1997) [15]; TCN (Bai, Kolter, Koltun, arXiv:1803.01271, 2018) [4].
- EHR LLM trajectory / risk benchmarks: Makarov et al. (digital twins, npj Digital Medicine 2025) [23]; Renc et al. (zero-shot trajectory transformer, npj Digital Medicine 2024) [28]; Wu et al. (instruction tuning LLMs for EHR, NeurIPS 2024) [29]; Liao et al. (EHR-R1, arXiv:2510.25628, 2025) [21].
- Other EHR foundation models: Med-BERT [26], GatorTron [31], Foresight [19], EHRMamba [12], TIMER [10], next-event-prediction EHR FM [9], adaptive risk-estimation EMR FM [27].
- ICU benchmarking references: Harutyunyan et al. (Scientific Data 2019) [14]; Purushotham et al. (J. Biomedical Informatics 2018) [24].
- World-model RL: Hafner et al., "Mastering Atari with discrete world models" (DreamerV2), arXiv:2010.02193, 2020. [ref 13]
