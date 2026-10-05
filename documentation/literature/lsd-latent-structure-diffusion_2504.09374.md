# Hierarchical Protein Backbone Generation with Latent and Structure Diffusion

> **Access note (partial):** This summary is written from the ar5iv full-text rendering. That rendering is **truncated mid-Appendix B** (it ends inside the SDE derivation, at eq. 15). The fetched text **contains** the front matter, Abstract, Introduction, full Method (Sec. 2.1–2.3), Experiments (Sec. 3.1–3.3 including **Table 1**), Discussion, Reproducibility, Ethics, References, Appendix A (Related Work), and Appendix B (Background). It **does not contain** Appendix C (Additional Method / training details), **Appendix D (Limitations)**, or **Appendix E (Additional Experiments — ablation tables, contact-map/structure-consistency table, PAE-vs-length figures, baseline run details)**. Where the paper points to those appendices for numbers (e.g. Table 4 for the guidance sweep, reconstruction accuracy, per-length PAE), those numbers are **not available in the source** and are flagged below rather than invented.

> **Note on equations.** Equations are reproduced faithfully from the source TeX. Notation: superscripts in parentheses denote diffusion time (e.g. $\mathbf{z}^{(t)}$), subscripts denote a matrix/vector index (e.g. $\mathbf{z}_i$). The latent diffusion runs on $t\in[0,1]$ with $\mathbf{z}^{(1)}\sim\mathcal{N}(0,I)$ (noise) mapped toward $\mathbf{z}^{(0)}$ (clean latents). The single most load-bearing relationship for our project is in **Sec. "Core method" → "How the latent conditions the structure generator"**: the latent and its decoded contact map are **concatenated into FrameFlow's input features** so that they **condition/steer** the SE(3) structure diffusion, which still performs the geometry.

## Abstract

We propose a hierarchical protein backbone generative model that separates coarse and fine-grained details. Our approach called **LSD** consists of two stages: sampling latents which are decoded into a **contact map**, then sampling atomic coordinates **conditioned on the contact map**. LSD allows new ways to control protein generation towards desirable properties while scaling to large datasets. In particular, the AlphaFold DataBase (AFDB) is appealing due to its diverse structure topologies but suffers from poor designability. We train LSD on AFDB and show latent diffusion **guidance** towards AlphaFold2 Predicted Alignment Error and long-range contacts can explicitly balance designability, diversity, and novelty in the generated samples. Our results are competitive with structure diffusion models and outperform prior latent diffusion models.

**Three contributions (Sec. 1):**
1. LSD, a novel hierarchical generative model that uses **LDMs for contact-map generation** and **SDMs for atomic-coordinate generation**.
2. The **first instance of high-level guidance** toward improved diversity and novelty for protein backbone generation.
3. Trained on AFDB, LSD is competitive with state-of-the-art SDMs and outperforms the only publicly available LDM for protein backbone generation.

## Core method

LSD ("Latent and Structure Diffusion") is a **two-stage hierarchical generative process** that splits protein backbone generation into a coarse stage and a fine stage:

- **Stage 1 (coarse, latent):** a latent diffusion model (LDM) samples per-residue latents that decode into a **contact map** — the coarse, fold-topology-level representation. High-level properties are enforced here via **guidance**.
- **Stage 2 (fine, geometric):** a structure diffusion model (SDM, a modified FrameFlow) samples the 3D backbone **frames / atomic coordinates conditioned on the latent and its decoded contact map**.

The method has three trained components: a **structure-to-contact autoencoder** (Sec. 2.1), the **LDM** over the autoencoder latent space, and the **SDM** that produces structures from the sampled latents (Sec. 2.2). Guidance is described in Sec. 2.3.

### Why a contact map as the coarse variable

The paper hypothesizes that SDMs over atomic coordinates struggle to respect equivariance and physical constraints (bond lengths/angles), which hinders optimization and generalization — echoing structure-prediction, conformer-generation, and materials work that improved by *removing* equivariance/physical constraints. A **contact map** is "sufficient to describe a protein's fold topology" while the coordinates capture conformation and function. So LSD conditions the geometry generator on a sampled contact map.

### 2.1 Structure-to-contact autoencoder

A protein backbone is $\mathbf{x}\in\mathbb{R}^{L\times 3\times 3}$ where $L$ is the number of residues and the $3\times 3$ is the (N, C$\alpha$, C) atoms per residue.

- **Encoder.** A **ProteinMPNN** architecture embeds $\mathbf{x}$ into a latent $p_\phi(\mathbf{x}) = \mathbf{z}\in\mathbb{R}^{L\times K}$ ($K$ = latent dimension).
- **Decoder = contact-map predictor.** The decoder $p_\psi$ does **not** reconstruct coordinates; it predicts the **binary contact map** $\mathbf{c}\in\{0,1\}^{L\times L}$, where $\mathbf{c}_{ij}=1$ iff the C$\alpha$–C$\alpha$ distance between residues $i,j$ is **less than 8 Å** (the standard contact threshold). For each pair $(i,j)$ the decoder takes the **Kronecker product** of the two residue latents, $\mathbf{z}_i\otimes\mathbf{z}_j\in\mathbb{R}^{K\times K}$ (the matrix of all pairwise products of entries), and predicts a contact probability via a **3-layer MLP with ReLU**: $p_\psi(\mathbf{z}_i\otimes\mathbf{z}_j)$. The full decoded contact probabilities are written $\hat{\mathbf{c}}_\psi(\mathbf{z})\in[0,1]^{L\times L}$ with $\hat{\mathbf{c}}_\psi(\mathbf{z})_{ij}=p_\psi(\mathbf{z}_i\otimes\mathbf{z}_j)$.

The autoencoder is trained with a **class-balanced** binary reconstruction loss plus KL regularization (contacts are sparse, so each class is weighted by its propensity):

$$\mathbb{E}_{p_\phi(\mathbf{z}\mid\mathbf{x})}\Big[\tfrac{1}{|\mathcal{Z}_0|}\!\!\sum_{(i,j)\in\mathcal{Z}_0}\!\!-\log p_\psi(\mathbf{c}_{ij}=0\mid\mathbf{z}_i\otimes\mathbf{z}_j)+\tfrac{1}{|\mathcal{Z}_1|}\!\!\sum_{(i,j)\in\mathcal{Z}_1}\!\!-\log p_\psi(\mathbf{c}_{ij}=1\mid\mathbf{z}_i\otimes\mathbf{z}_j)\Big]$$

where $\mathcal{Z}_0=\{(i,j):\mathbf{c}_{ij}=0\}$ and $\mathcal{Z}_1=\{(i,j):\mathbf{c}_{ij}=1\}$. (Background eq. 6 gives the generic VAE objective: a reconstruction term $\mathbb{E}_{p_\phi(\mathbf{z}\mid\mathbf{x})}[-\log p_\psi(\mathbf{x}\mid\mathbf{z})]$ plus $\lambda\,\mathbb{KL}[p_\phi(\mathbf{z}\mid\mathbf{x})\,\|\,\mathcal{N}(0,I)]$.)

### 2.2 Latent diffusion model (LDM) — the coarse generator

The LDM learns the latent score $s_\theta(\mathbf{z}^{(t)},t)$ over a noised version of the encoded latents $\mathbf{z}^{(0)}=p_\phi(\mathbf{x})$. The forward (noising) process is a **linear / rectified-flow interpolation**:

$$\mathbf{z}^{(t)}=\alpha(t)\,\mathbf{z}^{(0)}+\sigma(t)\,\mathbf{z}^{(1)},\qquad \alpha(t)=1-t,\;\;\sigma(t)=t,\;\;\mathbf{z}^{(1)}\sim\mathcal{N}(0,I).$$

The conditional score is analytic (eq. 8): $\nabla_{\mathbf{z}^{(t)}}\log q_t(\mathbf{z}^{(t)}\mid\mathbf{z}^{(0)})=\frac{\mathbf{z}^{(t)}-\alpha(t)\mathbf{z}^{(0)}}{\sigma(t)^2}$ with $q_t(\mathbf{z}^{(t)}\mid\mathbf{z}^{(0)})=\mathcal{N}(\mathbf{z}^{(t)};\alpha(t)\mathbf{z}^{(0)},\sigma(t)^2 I)$. A network $\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t)$ is trained to predict the clean latents via the denoising objective (eq. 9):

$$\hat{\mathbf{z}}_\theta = \arg\min \;\mathbb{E}_{q_t(\mathbf{z}^{(t)}\mid\mathbf{z}^{(0)}),\,\mathcal{U}(t;0,1),\,p_0(\mathbf{z}^{(0)})}\Big[\tfrac{1}{\sigma(t)^2}\,\big\|\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t)-\mathbf{z}^{(0)}\big\|_2^2\Big],$$

and the marginal score is recovered as $s_\theta(\mathbf{z}^{(t)},t)=\frac{\mathbf{z}^{(t)}-\alpha(t)\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t)}{\sigma(t)^2}$. Sampling integrates the reverse SDE (eq. 10):

$$\mathrm{d}\mathbf{z}^{(t)}=\big[a(t)\mathbf{z}^{(t)}-b(t)^2\, s(\mathbf{z}^{(t)};t)\big]\mathrm{d}t+\gamma\cdot b(t)\,\mathrm{d}\mathbf{w}^{(t)},$$

with $a(t)=\tfrac{\partial}{\partial t}\log\alpha(t)$, $b(t)=2\sigma(t)\big(\tfrac{\partial\sigma(t)}{\partial t}-a(t)\sigma(t)\big)$, $\mathbf{w}^{(t)}$ a Wiener process, and $\gamma$ a noise-scale knob ($\gamma=1$ is the exact reverse SDE; **$\gamma<1$ is found to improve sample quality**, and LSD's best benchmark setting uses $\gamma=0.7$). Integration uses **Euler–Maruyama**.

**Architecture:** a **Diffusion Transformer (DiT)** treating each residue latent $\mathbf{z}_i^{(t)}$ as a token, with **Rotary Positional Encodings (RoPE)** instead of absolute positions (following ESM3 / Hayes et al.).

### 2.2 (cont.) Structure diffusion model (SDM) — the geometry generator

The SDM is a **modified FrameFlow** (SE(3) flow matching over backbone frames) trained to predict denoised atomic coordinates. Critically, its denoiser is **conditioned on the latent and the decoded contact map**:

$$\hat{\mathbf{x}}_\varphi\big(\mathbf{x}^{(t)},\;\hat{\mathbf{c}}_\psi(\mathbf{z}^{(0)}),\;\mathbf{z}^{(0)},\;t\big),$$

where $\varphi$ are the FrameFlow weights. FrameFlow uses **flow matching over SE(3)** (Chen & Lipman), equivalent to the probability-ODE view of diffusion, and LSD follows FrameFlow's training/sampling procedure **with the added latent conditioning**.

#### How the latent conditions/steers the structure generator (load-bearing for our project)

> The latent module is a **conditioner, not a replacement** for the geometry generator. Concretely: *"We condition the SDM by **concatenating** $\mathbf{z}^{(0)}$ and $\hat{\mathbf{c}}_\psi(\mathbf{z}^{(0)})$ to the initial set of **1D and 2D features** provided to FrameFlow."*
>
> - The decoded **contact map** $\hat{\mathbf{c}}_\psi(\mathbf{z}^{(0)})\in[0,1]^{L\times L}$ is a **2D (pairwise) feature**; the per-residue **latent** $\mathbf{z}^{(0)}\in\mathbb{R}^{L\times K}$ is a **1D (per-token) feature**. Both are appended to FrameFlow's existing input features.
> - FrameFlow **still performs all the geometry** — it remains the SE(3) frame diffusion / flow-matching generator that produces the actual 3D backbone. The contact-map module supplies the coarse fold-topology constraint and the steering signal; it never emits coordinates itself (its decoder only outputs contact probabilities).
> - All property control is exercised in the **latent stage** (Sec. 2.3) and then **flows into geometry through this conditioning channel**: guidance reshapes the sampled latent / contact map, and the conditioned FrameFlow renders a structure consistent with it. The paper notes "contact map generation with LDM is the main step in LSD where most of the protein is determined," with FrameFlow filling in the consistent atomic detail.

This is the **latent-critic-for-generator precedent** we care about: a learned **latent contact-map module conditions and steers** a 3D structure generator, while the structure diffusion remains the generator of record for the geometry.

### 2.3 Guidance: PAE and Long-Range Contacts (LRC)

Property control is done in the **latent** space via classifier-style guidance. With a property $\mathbf{y}$ tied to $\mathbf{z}^{(0)}$, the property-conditioned score (eq. 2) is approximated by Bayes' rule as the base score plus a guidance term:

$$\nabla_{\mathbf{z}^{(t)}}\log p_t(\mathbf{z}^{(t)}\mid\mathbf{y})\approx s_\theta(\mathbf{z}^{(t)};t)+s(\mathbf{z}^{(t)};t),$$

and this combined score is substituted into the reverse SDE (eq. 3, the guided version of eq. 10). Two guidance signals are defined:

- **Long-Range Contact (LRC) guidance** — counters the dataset bias toward $\alpha$-helices by pushing for more long-range contacts. A long-range contact is a contact $\mathbf{c}_{ij}$ with sequence separation $|i-j|>12$; let $\mathcal{Z}_{\mathrm{LR}}=\{(i,j):|i-j|>12\}$. The guidance score (eq. 4) uses the **decoder's own contact predictions** on the predicted clean latent $\hat{\mathbf{z}}_\theta$:
  $$s_{\mathrm{LRC}}(\mathbf{z}^{(t)};t)=e^{-r_{\mathrm{LRC}}\cdot(1-t)}\cdot\nabla_{\mathbf{z}^{(t)}}\Big[\tfrac{1}{|\mathcal{Z}_{\mathrm{LR}}|}\!\!\sum_{(i,j)\in\mathcal{Z}_{\mathrm{LR}}}\!\!\log p_\psi\big(\mathbf{c}_{ij}=1\mid\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t)_i\otimes\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t)_j\big)\Big],$$
  where $r_{\mathrm{LRC}}\in\mathbb{R}$ controls the decay of the score coefficient. (So the contact-map decoder doubles as the **critic** that defines the steering gradient.)

- **PAE guidance** — lower AlphaFold2 Predicted Alignment Error correlates with design success and with the paper's designability metric. A network $f_\vartheta(\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t),t)$ is trained to predict the **global average PAE** of the structure for each noised latent. Since PAE is a scalar (plain classifier guidance does not apply), $p_t(\mathbf{y}\mid\mathbf{z}^{(t)})$ is replaced by a **Boltzmann distribution** favoring low PAE, $p_t^{\mathrm{PAE}}(\mathbf{z}^{(t)})\propto e^{-\omega_{\mathrm{PAE}}\cdot f_\vartheta(\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t),t)}$, giving the guidance score (eq. 5):
  $$s_{\mathrm{PAE}}(\mathbf{z}^{(t)},t)=\nabla_{\mathbf{z}^{(t)}}\log p_t^{\mathrm{PAE}}(\mathbf{z}^{(t)})=-\,\omega_{\mathrm{PAE}}\,\nabla_{\mathbf{z}^{(t)}} f_\vartheta(\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)},t)).$$
  The paper calls this "not principled" but "intuitive… and works well in practice," and sweeps $\omega_{\mathrm{PAE}}$.

Both guidance gradients act **on the latent** ($\nabla_{\mathbf{z}^{(t)}}$); the steered latent/contact map then conditions FrameFlow to render the structure. Variants are named **LSD** (no guidance), **LSD$_{\mathrm{PAE}}$**, **LSD$_{\mathrm{LRC}}$**, and **LSD$_{\mathrm{J}}$** (joint / both).

**Trajectory insight (Sec. 3.2):** decoded contact-map trajectories $\hat{\mathbf{c}}_\psi(\hat{\mathbf{z}}_\theta(\mathbf{z}^{(t)}))$ start blurred at $t=1.0$ and sharpen toward $t=0.0$. PAE guidance encodes helices early and encourages **short-range** contacts (near the diagonal); LRC guidance encourages **long-range** contacts (far from the diagonal).

## Key results / numbers

### Training & evaluation setup (Sec. 3.1)
- **Data:** Foldseek-clustered **AFDB** (as in GENIE2). Filters: length $\le 128$ residues and **min pLDDT $\ge 80$** → **282,936 training examples**.
- **Sampling for eval:** 10 proteins per length for each length **60–128**.
- **Metrics:** Designability (**Des**, ↑), Diversity (**Div**, ↑), Novelty (**Nov**, ↓, computed against AFDB), **Designable Pairwise TM-score (DPT)** = mean pairwise TM-score among designable proteins (↓), and **Secondary Structure Distance (SSD)** = Wasserstein distance between the discretized secondary-structure distributions of the training set and generated proteins, **with no designability filtering** (↓; introduced because designability is a poor proxy for distribution match, since AFDB itself is far from 100% designable).
- **Best LSD setting:** $\gamma=0.7$.

### Table 1 — Protein backbone generation benchmark (AFDB-trained comparison)

Metric arrows: **Des ↑, Div ↑, DPT ↓, Nov ↓, SSD ↓**. (Reproduced exactly from the source. Blank = not reported in source; ProteinSGM's Nov cell is empty in the paper.)

| Type | Method | Des ↑ | Div ↑ | DPT ↓ | Nov ↓ | SSD ↓ |
|---|---|---|---|---|---|---|
| SDM | RFdiffusion | 96% | 247 | 0.43 | 0.71 | 0.99 |
| SDM | ProteinSGM | 49% | 122 | 0.37 | — | 0.51 |
| SDM | FrameFlow PDB | 91% | 278 | 0.48 | 0.65 | 0.35 |
| SDM | FrameFlow AFDB | 23% | 54 | 0.42 | 0.70 | 1.32 |
| SDM | GENIE2 | 97% | 369 | 0.51 | 0.62 | 0.84 |
| Lang. | ESM3 | 61% | 127 | 0.37 | 0.84 | 0.21 |
| LDM | LatentDiff* | 17% | 34 | 0.51 | 0.73 | 0.75 |
| LDM (ours) | LSD ($\gamma$=0.7) | 69% | 203 | 0.46 | 0.74 | 0.86 |
| LDM (ours) | LSD$_{\mathrm{PAE}}$ ($\gamma$=0.7) | 94% | 204 | 0.42 | 0.71 | 1.03 |
| LDM (ours) | LSD$_{\mathrm{LRC}}$ ($\gamma$=0.7) | 33% | 182 | 0.59 | 0.61 | 0.24 |
| LDM (ours) | LSD$_{\mathrm{J}}$ ($\gamma$=0.7) | 74% | 296 | 0.53 | 0.66 | 0.26 |

\* *LatentDiff cannot control generated length (it samples length). Out of 10,000 samples none exceeded length 100, so LatentDiff was evaluated only at lengths 60–100.*

### What the numbers show (Sec. 3.3)
- **All LSD variants beat LatentDiff on every metric** → **state-of-the-art among LDMs** for protein backbone generation.
- **LSD$_{\mathrm{J}}$ beats ESM3 on all metrics except DPT and SSD.**
- **Guidance trades off properties (Sec. 3.2):** no-guidance **LSD** gives the **best fit to the training distribution (lowest SSD = 0.86 among LSD rows; LSD$_{\mathrm{LRC}}$ reaches 0.24 SSD)**. **PAE guidance** raises designability as $\omega_{\mathrm{PAE}}$ grows (up to **94%**) but makes structures more helical. **LRC guidance** gives the **best novelty (0.61)** and more strands as $r_{\mathrm{LRC}}$ decreases, but **low designability (33%)**. **Joint guidance (LSD$_{\mathrm{J}}$)** balances all metrics and gives the **best diversity (296)**.
- **vs. SDMs:** SDMs remain SOTA overall; **GENIE2** is the strongest single-setting baseline (Des 97%, Div 369). LSD needs *different guidances* to be competitive per-category, whereas GENIE2 achieves SOTA in most categories with one setting.
- **Cost / speed:** GENIE2 relies on $O(L^3)$ memory-intensive triangle-update layers. **A length-100 protein takes GENIE2 2.3 min vs. 0.3 min for LSD$_{\mathrm{J}}$ on an NVIDIA A6000 GPU** (≈7.7× faster).
- **FrameFlow baseline contrast:** plain **FrameFlow trained on AFDB collapses (Des 23%, Div 54, SSD 1.32)**, motivating LSD's hierarchical latent/contact-map approach for learning AFDB; **FrameFlow PDB** (Des 91%) is shown for reference.

> **Not in source (truncated appendices):** the paper's **Table 4** guidance sweep (Sec. E.1/3.2), autoencoder **reconstruction accuracy**, the **contact-map ↔ structure consistency** table, per-length mean-PAE curves (Fig. 10), designability–PAE correlation (Fig. 9), and the ablation showing improvement over plain FrameFlow (Sec. E.1) are referenced but **absent from the fetched text**, so their exact numbers are not reproduced here.

## Limitations

> **Appendix D (Limitations) is not present in the fetched/truncated source.** The items below are limitations the authors state **in the main body**; the dedicated Limitations appendix could not be read.

- **No single setting is uniformly competitive.** Unlike GENIE2 (SOTA in most categories with one configuration), **LSD requires different guidances to be competitive in each category** — there is an explicit designability ↔ diversity/novelty ↔ distribution-fit trade-off across LSD, LSD$_{\mathrm{PAE}}$, LSD$_{\mathrm{LRC}}$, LSD$_{\mathrm{J}}$.
- **PAE guidance is heuristic.** The Boltzmann-over-scalar-PAE construction is described by the authors as **"not principled,"** justified empirically.
- **Designability is a weak distribution-match proxy.** Because AFDB is far from 100% designable, designability does not indicate how well a model matches the training distribution; the authors introduce **SSD** to compensate — implicitly acknowledging that designability-driven guidance (PAE) drifts away from the data distribution (LSD$_{\mathrm{PAE}}$ has the worst SSD, 1.03).
- **Helical bias.** Protein generative models (LSD included before LRC guidance) favor $\alpha$-helices due to dataset prevalence, limiting fold-topology diversity — the explicit motivation for LRC guidance.
- **Only in-silico guidance demonstrated.** Guidance targets in-silico structure-prediction metrics (PAE, contacts); the authors state they are **"actively working towards guidance with experimental data,"** and that enhancing **functional** protein-design success with wet-lab data remains "a long outstanding challenge" (Discussion).
- **Regularization left for future work.** Only KL regularization is used in the autoencoder; the authors note Stable-Diffusion-style additional regularizers are unexplored ("We plan to explore more regularizations in future work," App. B).

## References (condensed)

Foundational diffusion / flow / latent-diffusion: Sohl-Dickstein et al. (2015); Ho et al., DDPM (2020); Song et al., score-SDE (ICLR 2021); Anderson (1982, reverse-time SDE); Hyvärinen & Dayan (2005); Vincent (2011); Lipman et al., *Flow Matching* (2022); Liu et al., *Rectified Flow* (2022); Albergo et al., *Stochastic Interpolants* (2023); Chen & Lipman, *Flow Matching on General Geometries* (ICLR 2024); Dhariwal & Nichol, classifier guidance (NeurIPS 2021); Zheng et al., *Guided Flows* (2023). **Latent diffusion:** Kingma, VAE (2013); Vahdat et al., LSGM (NeurIPS 2021); Rombach et al., Stable Diffusion (CVPR 2022); Peebles & Xie, **DiT** (2023a/b); Ma et al., **SiT** (2024); Esser et al., rectified-flow transformers (ICML 2024); Su et al., **RoPE/RoFormer** (2024). **Protein backbone generation (SDMs):** Trippe et al. (2022); Yim et al., **SE(3) diffusion / FrameDiff** (2023); Yim et al., **FrameFlow** (2024a); Watson et al., **RFdiffusion** (2022/Nature 2023); Lin et al., **GENIE2** (2024); Huguet et al., **FoldFlow2** (2024); Bose et al., FoldFlow / SE(3)-stochastic FM (2024); Campbell et al., **MultiFlow** (2024); Ingraham et al., **Chroma** (Nature 2023); Lee et al., **ProteinSGM** (Nat. Comput. Sci. 2023); Abramson et al., **AlphaFold3** (Nature 2024); Jumper et al., **AlphaFold** (Nature 2021, IPA/triangle updates); Krishna et al., RoseTTAFold All-Atom (2024). **Latent / topology protein models (baselines & related):** Fu et al., **LatentDiff** (LoG 2023); Hayes et al., **ESM3** (2024); Gao et al., FoldToken (2024); McPartlon et al., OmniProt (2024); Correia, DiffTopo (2024); Zhang et al., TopoDiff (2023). **Tooling / data / metrics:** Dauparas et al., **ProteinMPNN** (Science 2022); Varadi et al., **AFDB** (NAR 2022); Van Kempen et al., **Foldseek** (Nat. Biotech. 2024); Zhang & Skolnick, **TM-score** (2004); Hopf et al., contacts (eLife 2014, 8 Å threshold); Dawson et al., CATH (2017); Bennett et al., de novo binder design / PAE (Nat. Commun. 2023); Yim et al., *Diffusion models in protein structure and docking* survey (2024b); Särkkä & Solin, *Applied SDEs* (2019).

**Code / reproducibility (Sec. 5):** built on FrameFlow (`github.com/microsoft/protein-frame-flow`); Foldseek-clustered AFDB from GENIE2 (`github.com/aqlaboratory/genie2`); DiT from `github.com/facebookresearch/DiT`; RoPE from `github.com/lucidrains/rotary-embedding-torch`; encoder from ProteinMPNN (`github.com/dauparas/ProteinMPNN`). Code to be released with the deanonymized version.
