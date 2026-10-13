---
lang: en-GB
---

::: {custom-style="Thesis Title"}
Omniverso: partially latent flow matching for de novo antibody and nanobody design
:::

::: {custom-style="Thesis Subtitle"}
Model, data, training and evaluation design, with the code of the base model
:::

::: {custom-style="Author"}
Danil Kotelnikov
:::

::: {custom-style="Author"}
Institute of Biomedical Chemistry (IBMC), Moscow
:::

::: {custom-style="Thesis Date"}
12 October 2026
:::

::: {custom-style="Figure Note"}
The Results, the Discussion and the Conclusions are blank because this paper specifies a design and reports no result. The Supplementary Information holds the mathematics, the data tables, the evaluation protocol, the code and the computational budget.
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Front Heading"}
Abstract
:::

**Background.** Antibodies and single-domain nanobodies bind a chosen epitope through a few hypervariable loops. Generative models for protein structure now propose binders on a computer. The published antibody generators differ in conditioning, in how they treat the framework, in training data and in evaluation, and their reported numbers do not come from one shared benchmark.

**Objective.** Omniverso is a system for the de novo design of VHH and Fv binders against a chosen antigen and epitope. This paper specifies the model, data, training and evaluation design of its base model and of the full system, and supplies the code of the base model, so that the work can be repeated from the text and the code package.

**Methods.** The base model is a partially latent flow-matching model configured for training from random initialisation on an unconditional task, and no released weights are loaded. An autoencoder with 255,873,676 parameters maps each residue to C-alpha coordinates and an 8-number latent. A denoiser with 153,102,091 parameters learns the velocity field of that state on independent coordinate and latent clocks. Both networks are configured for training on two A100 cards, and the number of updates follows from the measured update time. Trunk arithmetic is BF16, and coordinates, losses, optimiser state and averaged weights stay FP32. The full system adds antigen conditioning, an interface-prediction layer, steering, maturation, judging, a self-proteome specificity panel and fixed-size portfolio selection, specified as a design. Evaluation uses leakage-controlled splits with a temporal holdout and compares with other groups through their published numbers only. The panels are not matched.

**Results.**

**Conclusions.**

**Keywords.** antibody design; nanobody; flow matching; latent diffusion; specificity; in silico evaluation; reproducibility

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Front Heading"}
Contents
:::

{{TOC:toc}}

::: {custom-style="Front Heading"}
List of figures
:::

{{TOC:lof}}

::: {custom-style="Front Heading"}
List of tables
:::

{{TOC:lot}}

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```
