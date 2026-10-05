# LLM-JEPA: Large Language Models Meet Joint Embedding Predictive Architectures

**Note on equations.** The source rendered all display equations as omitted figure
images (`==> picture ... intentionally omitted <==`), so the exact symbolic forms of
eq. (1), eq. (2), and the eq. (2)-with-$\gamma$ variant are reconstructed below from
the surrounding prose, the code listing, the table captions, and the appendix. The
reconstructions preserve the paper's own notation (`Enc`, `Pred`, `d`, $\lambda$, $k$,
$\gamma$) and are faithful to the text, but the literal LaTeX typesetting of the
display lines was not available in the dump.

## Abstract

Large Language Model (LLM) pretraining, finetuning, and evaluation rely on input-space
reconstruction and generative capabilities. Yet, it has been observed in vision that
embedding-space training objectives, e.g., with Joint Embedding Predictive Architectures
(JEPAs), are far superior to their input-space counterpart. That mismatch in how training
is achieved between language and vision opens up a natural question: *can language training
methods learn a few tricks from the vision ones?* The lack of JEPA-style LLM is a testimony
of the challenge in designing such objectives for language. In this work, the authors propose
a first step in that direction where they develop **LLM-JEPA**, a JEPA-based solution for LLMs
applicable both to finetuning and pretraining. Thus far, LLM-JEPA is able to outperform the
standard LLM training objectives by a significant margin across models, all while being robust
to overfitting. Those findings are observed across numerous datasets (NL-RX, GSM8K, Spider,
RottenTomatoes) and various models from the Llama3, OpenELM, Gemma2 and Olmo families.
Code: https://github.com/rbalestr-lab/llm-jepa.

## Core method

### The two-views framing (Text / Code)

The central conceptual move is to treat naturally paired data as **two views of the same
underlying knowledge**, exactly analogous to how vision JEPAs treat two augmentations/crops
of the same image as two views. The canonical example is `(Text, Code)`: a natural-language
description and its formal counterpart (a regex, a SQL query, or a code diff). The paper's
one-line statement of its core contribution:

> *Viewing the (text, code) pairs as views of the same underlying knowledge enables JEPA
> objectives to be utilized with LLMs, complementing the standard text → code generative task.*

The authors **strongly emphasize that obtaining non-trivial views is crucial** to JEPA's
success. They restrict experiments to datasets that already provide such views (NL→Regex,
NL→SQL, issue→diff, paraphrase groups, etc.), and note that "developing a mechanism akin to
data-augmentation in vision would enable JEPA objectives to be used on any dataset" — i.e.
the lack of a generic text-augmentation analog is an open problem, not something they solve.

### The combined loss

The construction rests on two principles: (1) **preserve generative capability** by keeping
the standard autoregressive LM loss, and (2) **add abstraction capability** via a joint-embedding
prediction term on top. Let $\mathcal{L}_{\text{LLM}}$ be the usual task LM objective — in most
cases a cross-entropy / next-token-prediction loss between predicted logits and ground-truth
tokens, computed over the whole length $L$ by causal autoregression:

$$\mathcal{L}_{\text{LLM}} = -\sum_{\ell} \log p\big(\text{Text}_\ell \mid \text{Text}_{1:\ell-1}\big),$$

where the classifier predicts the logits of the next token given the past tokens. The method is
**agnostic to $\mathcal{L}_{\text{LLM}}$**, making it general across stages and tasks.

On top of this they add the JEPA term, giving the complete loss (paper eq. (2)):

$$\mathcal{L} \;=\; \mathcal{L}_{\text{LLM}} \;+\; \lambda \cdot d\Big(\text{Pred}\big(\text{Enc}(\text{Text})\big),\; \text{Enc}(\text{Code})\Big),$$

where $\lambda \ge 0$ is a hyperparameter balancing the two terms, `Pred` and `Enc` are the
predictor and encoder networks, and $d$ is a distance/metric of choice (the paper explicitly
mentions the $\ell_2$ distance as a generic example but **uses cosine similarity** as its
chosen metric). In words: the predictor, given the embedding of the **Text** view, predicts the
embedding of the **Code** view; the JEPA term is the distance between that prediction and the
true encoded Code embedding. The term $\mathcal{L}_{\text{JEPA}} = d(\text{Pred}(\text{Enc}(\text{Text})), \text{Enc}(\text{Code}))$
is, in this codebase, realized by extra forward passes of the same LLM rather than a separate
network. Writing it compactly: $\mathcal{L} = \mathcal{L}_{\text{LM}} + \lambda\,\mathcal{L}_{\text{JEPA}}$.

An appendix ablation (A.3) introduces an extra coefficient $\gamma$ on the LM term to test
whether $\mathcal{L}_{\text{LLM}}$ can be down-weighted toward zero:

$$\mathcal{L} \;=\; \gamma \cdot \mathcal{L}_{\text{LLM}} \;+\; \lambda \cdot d\Big(\text{Pred}\big(\text{Enc}(\text{Text})\big),\; \text{Enc}(\text{Code})\Big),$$

with the ratio $\gamma/\lambda$ swept in $[0,1]$ under the constraint $\max(\gamma,\lambda)=1$
to keep the learning rate fixed.

### The encoder

The **embedding of an input sequence** is the `hidden_state` of the **last token from the last
layer** (standard LLM-probing practice). Both Text and Code are packed into a single context
window with an attention mask that prevents them from referencing each other.

### The predictor (predictor tokens, tied weights)

The predictor is a **tied-weights predictor**: it reuses the LLM's own internal weights and
self-attention rather than introducing a separate network. A special `[PRED]` token (more
generally, $k \in \{0, 1, \dots, K\}$ **predictor tokens**) is appended to the input prompt;
the embedding of the **last predictor token** at the final layer is taken as
$\text{Pred}(\text{Enc}(\cdot))$. When $k = 0$ the predictor is trivial, i.e.
$\text{Pred}(x) = x$ (a degenerate identity predictor). Reusing internal weights minimizes
training overhead and architectural choices, and adds **no inference-time cost** (the JEPA
machinery is training-only).

### Implementation via a custom block-causal attention mask

The hardest implementation issue is extracting embeddings of both views. They cannot be
obtained in a single forward pass because ordinary causal attention would make the second
view's representation depend on the first. The solution is a **per-block causal mask with 2
blocks** (one for Text, one for Code) so that within each block attention is causal but the
two blocks cannot attend across each other. The released code initializes the full mask to
$-\infty$ and then writes a lower-triangular ($-\infty$ above the diagonal) sub-mask into the
Text block `[t_start : t_start + t_size]` and the Code block `[c_start : c_start + c_size]`.
With this trick the full LLM-JEPA loss is computed in **two forward passes instead of three**.
This is still a training slowdown (~2× compute), addressed later by loss dropout (§5.2).

## Key results / numbers

All experiments use 5 fixed seeds `{82, 23, 37, 84, 4}`, report mean ± std, and use paired
one-tailed $t$-tests. Learning rate is first tuned for the **baseline** $\mathcal{L}_{\text{LLM}}$
(best of $\{1e{-}5, 2e{-}5, 4e{-}5, 8e{-}5\}$ at 4 epochs), then LLM-JEPA's $(k,\lambda)$ are tuned
on the grid $(k,\lambda) \in \{0,1,2,3,4\} \times \{0.5,1,2,4\}$. Accuracy = exact match (regex /
final answer / SQL execution result) unless noted.

### Fine-tuning across model families — NL-RX-SYNTH (Table 12)

| Model | $\mathcal{L}_{\text{LLM}}$ | LLM-JEPA (ours) | $p$-value | Config |
|---|---|---|---|---|
| Llama-3.2-1B-Instruct | 57.29 ± 5.32 | **71.46 ± 1.34** | $1.0e{-}3$ | $\lambda=1, k=1$ |
| gemma-2-2b-it | 33.65 ± 3.24 | **43.12** (≈, std garbled in source) | $5.5e{-}3$ | (partially garbled in dump) |
| OpenELM-1_1B-Instruct | 12.07 ± 1.81 | **25.40 ± 2.40** | $5.1e{-}4$ | $\lambda=4, k=3$ |
| OLMo-2-0425-1B-Instruct | 87.09 ± 0.36 | **87.52 ± 0.29** | $2.5e{-}3$ | $\lambda=2, k=0$ |

(The gemma-2-2b-it LLM-JEPA cell rendered as "4312 ... 261" with a garbled std in the source
table — read as ≈43.1% accuracy; the exact standard deviation is not cleanly recoverable from
the dump.)

### Fine-tuning across datasets — Llama-3.2-1B-Instruct (Table 13)

| Dataset | $\mathcal{L}_{\text{LLM}}$ | LLM-JEPA (ours) | $p$-value | Config |
|---|---|---|---|---|
| NL-RX-TURK | 22.49 ± 1.91 | **30.94 ± 1.13** | $2.4e{-}4$ | $\lambda=1, k=1$ |
| GSM8K | 32.36 ± 0.58 | **36.36 ± 0.20** | $9.6e{-}5$ | $\lambda=0.5, k=4$ |
| Spider | 47.52 ± 2.44 | **50.55 ± 2.08** | $4.0e{-}3$ | $\lambda=1, k=3$ |

### Across model sizes — NL-RX-SYNTH (Table 15)

| Model | $\mathcal{L}_{\text{LLM}}$ | LLM-JEPA (ours) | $p$-value | Config |
|---|---|---|---|---|
| Llama-3.2-1B-Instruct | 57.29 ± 5.32 | **71.46 ± 1.34** | $1.0e{-}3$ | $\lambda=1, k=1$ |
| Llama-3.2-3B-Instruct | 74.55 ± 3.58 | **77.16 ± 3.66** | $0.0352$ | $\lambda=2, k=0$ |
| Llama-3.1-8B-Instruct | 35.77 ± 6.60 | **63.57 ± 16.81** | $0.0131$ | $\lambda=2.0, k=0$ |
| OLMo-2-1124-7B-Instruct | 87.26 ± 0.27 | **87.75 ± 0.33** | $0.0345$ | $\lambda=20, k=2$ |

(Llama-3.1-8B is used because no official Llama-3.2-8B exists; its baseline "collapsed" on exact
termination, so a `startswith` criterion was used. Sizes span 1B / 3B / 7B / 8B.)

### Q&A and reasoning models (Tables 4 & 5)

| Dataset | $\mathcal{L}_{\text{LLM}}$ | LLM-JEPA (ours) | $p$-value | Config |
|---|---|---|---|---|
| NQ-Open (Llama-3.2-1B) | 20.12 ± 0.41 | **21.59 ± 0.40** | $2.44e{-}3$ | $\lambda=1024, k=0$ |
| HellaSwag (Llama-3.2-1B) | 69.40 ± 0.99 | **70.51 ± 1.20** | $0.0136$ | $\lambda=1, k=3$ |
| GSM8K (Qwen3-1.7B) | 44.32 ± 0.39 | **45.00 ± 0.40** | $0.0115$ | $\lambda=1, k=0$ |
| GSM8K (R1-Distill-Qwen-1.5B) | 13.87 ± 1.01 | **15.04 ± 0.15** | $0.0396$ | $\lambda=0.5, k=1$ |

For NQ-Open and HellaSwag the views are not the canonical (NL, code) pair — Text=question /
Code=answer span for NQ-Open, and Text=context / Code=correct continuation for HellaSwag —
yet gains persist. On HellaSwag, performance keeps improving as $\lambda$ is scaled up to **1024**
without plateauing (Fig. 9), showing the JEPA term can dominate when views are informative.

### Pretraining

- **From scratch on NL-RX-SYNTH** (Table 2): Llama-3.2-1B-Instruct, $\mathcal{L}_{\text{LLM}}$
  **54.38 ± 1.70** vs LLM-JEPA **60.59 ± 1.01** ($p = 2.94e{-}4$; $lr=8e{-}5$, $\lambda=2, k=3$).
  Because the small dataset prevents reliable termination learning, a prefix-match criterion is used.
- **Paraphrase-group pretraining** (cestwc/paraphrase, groups of 5 paraphrases; the $i$-th
  paraphrase predicts the $(i{+}1)$-th) followed by JEPA-free fine-tuning (Table 9): JEPA applied
  **only at pretraining** still yields significant downstream gains — Rotten Tomatoes
  **56.57 ± 1.66 → 57.76 ± 1.33** ($p=7.38e{-}4$); Yelp **26.46 ± 0.92 → 27.15 ± 0.93**
  ($p=1.00e{-}3$). This isolates the benefit to the pretraining stage.

### LoRA fine-tuning (Table 8, NL-RX-SYNTH, $lr=2e{-}5, \lambda=1, k=1$)

| LoRA Rank | $\mathcal{L}_{\text{LLM}}$ | LLM-JEPA (ours) |
|---|---|---|
| 32 | 6.09 ± 0.55 | 7.45 ± 1.87 |
| 64 | 21.09 ± 1.90 | 32.46 ± 1.26 |
| 128 | 34.21 ± 2.82 | 48.45 ± 3.66 |
| 256 | 45.57 ± 4.52 | 60.80 ± 2.31 |
| 512 | 50.18 ± 5.15 | **72.41 ± 2.94** |
| Full | 57.29 ± 5.32 | 70.42 ± 2.36 |

At LoRA rank 512 (22.59% trainable params) LLM-JEPA already matches full fine-tuning, while
plain LoRA still trails it — i.e. faster convergence as well as higher accuracy.

### Robustness to overfitting

Across **6 training epochs** (Fig. 1 right), LLM-JEPA **resists overfitting** whereas standard
fine-tuning degrades. The same holds for LoRA (Fig. 8): when $\mathcal{L}_{\text{LLM}}$ starts to
overfit, $\mathcal{L}_{\text{LLM-JEPA}}$ keeps improving (e.g. up to ~72% at epoch 6 vs baseline
collapsing toward ~49–55%), though the LoRA trend is less stable than full fine-tuning.

### Ablations on design choices (Table 3, NL-RX-SYNTH, $lr=2e{-}5, \lambda=1.0, k=1$)

| Baseline | LLM-JEPA | $\ell_2$-norm | MSE | Prepend | Code→Text | InfoNCE |
|---|---|---|---|---|---|---|
| 57.29 ± 5.32 | **71.46 ± 1.34** | 2.22 ± 0.07 | 70.64 ± 2.05 | 68.07 ± 2.57 | 65.70 ± 2.63 | 34.40 ± 6.10 |

Cosine similarity (the chosen metric) wins. MSE, prepending the `[PRED]` token, and the reverse
Code→Text direction all underperform LLM-JEPA but mostly still beat the baseline. The naive
**$\ell_2$-norm** variant collapses to **2.22%** (catastrophic), and **InfoNCE** ($\tau=0.07$)
**falls below the baseline** (34.40%) with much higher variance — i.e. swapping in a contrastive
objective hurts.

### Ablation on $\lambda$ / role of $\mathcal{L}_{\text{LLM}}$ (Table 10, via $\gamma/\lambda$, $k=0$)

| $\gamma/\lambda$ | Config | Accuracy (%) |
|---|---|---|
| 0.0 | $\gamma=0.0, \lambda=1.0$ | **0.00 ± 0.00** (empty outputs only) |
| 0.01 | $\gamma=0.01, \lambda=1.0$ | 1.38 ± 0.06 |
| 0.1 | $\gamma=0.1, \lambda=1.0$ | 45.80 ± 5.04 |
| 1.0 | $\gamma=1.0, \lambda=1.0$ | **70.42 ± 2.36** |
| 10.0 | $\gamma=1.0, \lambda=0.1$ | 67.52 ± 1.45 |
| 100.0 | $\gamma=1.0, \lambda=0.01$ | 66.83 ± 3.89 |
| $\infty$ | $\gamma=1.0, \lambda=0.0$ (= baseline) | 57.29 ± 5.32 |

This is the cleanest "hybrid is required" evidence: with $\gamma=0$ (JEPA-only, LM term removed)
the model produces **only empty outputs (0% accuracy)**; with $\lambda=0$ (LM-only baseline) it
hits 57.29%; the combination peaks at 70.42%. The near-linearity of the learned Text→Code map is
also confirmed (Table 14): least-squares error $\min_X \lVert \text{Enc(Text)}\cdot X - \text{Enc(Code)} \rVert_2$
drops from 3953.11 (base) / 3035.01 ($\mathcal{L}_{\text{LLM}}$) to **4.47** ($k{=}1$) / **4.04**
($k{=}0$), with average top-100 singular values falling from ~310–342 to **94.84 / 16.82**.

### Faster LLM-JEPA via loss dropout (§5.2, Tables 5–6, Fig. 5)

Random **JEPA-loss dropout (LD)** drops the JEPA term on a fraction $\alpha$ of mini-batches,
removing the extra forward pass on those batches; per-epoch cost becomes $(2-\alpha)\times$ the
baseline. LLM-JEPA tolerates aggressive dropout (0.5, 0.75) and is **higher-accuracy than the
baseline at matched compute (PFLOPs)**. Useful co-tuning rule: keep $\lambda \times (1-\alpha)$
roughly constant. Representative best-epoch numbers (Table 6, $lr=2e{-}5, k=1$): at the largest
compute budget, $LD{=}0,\lambda{=}1$ → 63.96 ± 1.07, vs $LD{=}0.75,\lambda{=}4$ → **73.08 ± 1.28**.

## LOAD-BEARING: pure JEPA on language fails — the hybrid (LM + JEPA) is the winning recipe

This paper is direct evidence that **a pure JEPA / embedding-space-prediction objective on
discrete token sequences is problematic, and that the working recipe is the hybrid objective —
the JEPA term *added to* the standard generative LM loss, not JEPA alone.** The paper frames this
primarily as the JEPA term **complementing / regularizing** the generative loss rather than as a
dedicated "pure-JEPA collapses" experiment, and the evidence below should be read with that nuance.

**(a) Why pure embedding-space prediction on language is hard / unstable.**
- The introduction states outright that "the lack of JEPA-style LLM is a testimony of the
  challenge in designing such objectives for language," and that LLMs are judged by input-space
  text generation, "making it challenging to leverage JEPA objectives."
- JEPAs in general are known to risk **dimensional / representation collapse** (the paper cites
  Jing et al. 2021 and Kenneweg et al. 2025 for "potential dimensional collapse of their
  representation"). The whole point of a JEPA is to predict in embedding space *while preventing
  collapse of the embeddings* — collapse is the failure mode the design must avoid.
- The empirical ablations show that **naive embedding-space objectives on language are unstable**:
  the plain $\ell_2$-norm JEPA variant collapses to **2.22%**, and an InfoNCE/contrastive embedding
  objective drops **below** the baseline (34.40% vs 57.29%) with high variance (Table 3). Only the
  carefully chosen cosine-similarity formulation, *on top of the LM loss*, works well.
- Most decisively, when the generative term is removed entirely ($\gamma = 0$, leaving essentially
  a JEPA-only objective), the model degenerates to producing **only empty outputs (0% accuracy)**
  (Table 10 / Appendix A.3). The authors conclude: *"This indicates that the JEPA component
  primarily serves as a regularization term, complementing the generative loss."* In other words,
  the JEPA term cannot stand alone for a generative LLM — it must complement $\mathcal{L}_{\text{LLM}}$.

**(b) The winning recipe is hybrid (LM + JEPA), and it outperforms the standard objective.**
- The method is explicitly built on two principles, the first being "we must preserve the
  generative capabilities of LLMs and we therefore start with the $\mathcal{L}_{\text{LLM}}$," and
  the second being to *add* the JEPA objective "on top of $\mathcal{L}_{\text{LLM}}$." The core
  contribution sentence calls the JEPA use "*complementing* the standard text → code generative
  task" — i.e. additive, not replacing.
- §3.3 ("A GOOD NEXT TOKEN PREDICTOR IS NOT A GOOD JEPA") establishes that the two terms are
  **not redundant**: minimizing $\mathcal{L}_{\text{LLM}}$ does **not** implicitly minimize
  $\mathcal{L}_{\text{JEPA}}$ (the monitored-but-ungraded JEPA loss stays constant under plain NTP),
  so the JEPA term **must** be added explicitly. Simultaneously, adding the JEPA term does **not**
  hurt next-token prediction — the two $\mathcal{L}_{\text{LLM}}$ curves overlap (51.95% accuracy
  for LM-only vs 71.10% for the hybrid on the same setup), so the accuracy gain is attributable to
  the JEPA term, *without* trading off generative quality. The authors connect this to Balestriero
  & LeCun (2024), where autoencoders became stronger classifiers without sacrificing reconstruction.
- The hybrid **outperforms the standard objective by a significant margin** across every setting
  reported above (four model families, four datasets, four sizes, fine-tuning and pretraining,
  full and LoRA), all with statistically significant $p$-values, **while being robust to overfitting**.

In short: the paper's evidence supports "**LM + JEPA $\gg$ LM**, and **LM + JEPA $\gg$ JEPA-alone**
(which degenerates)," and it frames the JEPA term as a complementary regularizer on the generative
objective rather than a standalone replacement.

## Limitations

The paper's explicitly stated limitations:

- **Requires non-trivial paired views.** Success hinges on having genuine two-view data; the
  authors "strongly emphasize that being able to obtain non-trivial views ... is crucial." They
  restrict experiments to datasets that already provide such views and have **no
  data-augmentation analog** for arbitrary text — building one "would enable JEPA objectives to be
  used on any dataset" but is left as future work.
- **Compute cost of multiple forward passes.** The primary bottleneck is the **~2× training-time
  compute** (two forward passes via the custom mask, vs three naively). This is *training-only*
  (no inference overhead) and is *mitigated* — not eliminated — by random JEPA-loss dropout, which
  brings cost to $(2-\alpha)\times$ and can still beat the baseline at matched FLOPs.
- **Two extra hyperparameters ($k$, $\lambda$) with an unpredictable optimum.** The best
  $(\lambda, k)$ can appear anywhere in the grid (high or low end of either, with random dips and
  spikes; Fig. 7), imposing significant tuning cost. No efficient search method was found, though
  adjacent grid cells usually give similar accuracy and sweeping
  $(k,\lambda) \in \{0,1,2,3,4\}\times\{0.5,1,2,4\}$ "normally yield satisfiable results."
- **Scale of experiments.** Experiments "mostly focus on finetuning"; pretraining results are
  described as "preliminary"/"promising" and explicitly flagged to be **scaled and more thoroughly
  tested in future work**. Model sizes top out at ~7–8B.
- (Implied by the small-data pretraining and 8B runs) models can **fail to terminate generation**
  on limited data, forcing prefix-match / `startswith` evaluation criteria in those cases.

## References (condensed)

- Assran et al. (2023) — I-JEPA: self-supervised learning from images with a joint-embedding
  predictive architecture. CVPR.
- Bardes et al. (2024) — Revisiting feature prediction for learning visual representations from
  video (V-JEPA). arXiv:2404.08471.
- Baevski et al. (2022) — data2vec: a general framework for SSL in speech, vision and language. ICML.
- LeCun (2022) — A path towards autonomous machine intelligence (v0.9.2). OpenReview. (JEPA manifesto.)
- Balestriero & LeCun (2024) — Learning by reconstruction produces uninformative features for
  perception. arXiv:2402.11337. (Key motivation: input-space reconstruction is sub-optimal.)
- Jing et al. (2021) — Understanding dimensional collapse in contrastive SSL. arXiv:2110.09348.
- Kenneweg et al. (2025) — JEPA for RL. arXiv:2504.16591. (Collapse risk.)
- Littwin et al. (2024) — How JEPA avoids noisy features: implicit bias of deep linear
  self-distillation networks. NeurIPS.
- Gao et al. (2021) — SimCSE: contrastive learning of sentence embeddings. arXiv:2104.08821.
- Reimers & Gurevych (2019) — Sentence-BERT. arXiv:1908.10084.
- Ni et al. (2021) — Sentence-T5. arXiv:2108.08877; Wang et al. (2022) — text embeddings by
  weakly-supervised contrastive pretraining (E5). arXiv:2212.03533.
- van den Oord et al. (2018) — InfoNCE / contrastive predictive coding. arXiv:1807.03748.
- Barrault et al. (2024) — Large Concept Models (sentence-representation-space LM). arXiv:2412.08821;
  Wang & Sun (2025) — Is the reversal curse a binding problem? arXiv:2504.01928. (Embedding-space LMs.)
- Jimenez et al. (2024) — SWE-bench (issue ↔ code-diff views). ICLR.
- Datasets: Locascio et al. (2016) NL-RX (SYNTH/TURK); Cobbe et al. (2021) GSM8K; Yu et al.
  (2018) Spider; Zellers et al. (2019) HellaSwag; Lee et al. (2019) NQ-Open.
- Models: Grattafiori et al. (2024) Llama 3; Team et al. (2024) Gemma 2; Mehta et al. (2024)
  OpenELM; OLMo et al. (2024) OLMo 2; Yang et al. (2025) Qwen3; DeepSeek-AI et al. (2025) DeepSeek-R1.
- Other generative/representation baselines: Brown et al. (2020) GPT-3; Chowdhery et al. (2023)
  PaLM; He et al. (2022) MAE; Chen et al. (2020) SimCLR; Radford et al. (2021) CLIP; Raffel et al.
  (2020) T5; Wei et al. (2022) FLAN.
