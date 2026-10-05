# Sequence-Augmented SE(3)-Flow Matching for Conditional Protein Backbone Generation (FoldFlow-2)

*38th Conference on Neural Information Processing Systems (NeurIPS 2024). Code: https://github.com/DreamFold/FoldFlow*

> Note on equations: the source markdown rendered display equations as omitted figures. The equations below are reconstructed faithfully from the paper's prose and the FoldFlow / Riemannian-FM published forms.

## Abstract

Proteins derive their diverse functions from complex 3D structures determined by amino acid sequences. **FoldFlow-2** is a novel **sequence-conditioned SE(3)-equivariant flow matching model** for protein structure generation. It presents substantial new architecture over the previous FoldFlow family: a **protein large language model (ESM2)** to encode sequence, a **multi-modal fusion trunk** combining structure and sequence representations, and a **geometric transformer decoder**. To increase diversity and novelty (crucial for de-novo drug design), FoldFlow-2 is trained at scale on a new dataset an order of magnitude larger than PDB, containing known PDB proteins plus high-quality synthetic structures obtained through filtering. It can be aligned to arbitrary rewards (e.g. secondary-structure diversity) via a **Reinforced Fine-Tuning (ReFT)** objective. FoldFlow-2 outperforms prior state-of-the-art structure-based generative models, improving over **RFDiffusion** on unconditional generation across **designability, diversity, and novelty** at all protein lengths, generalizes to equilibrium conformation sampling, and makes progress on challenging conditional design such as **VHH nanobody** scaffolding.

## 1 Introduction — research question

*How can we leverage the structure and sequence of a target to inform de novo protein design?* In real drug design one usually knows the target (sequence + often experimental 3D structure); designing binders is a **conditional** generation problem. FoldFlow-2 builds on FoldFlow (Bose et al. 2024) as an $\mathrm{SE}(3)^N$-invariant generative model that handles multi-modal data by design, with (1) a joint structure+sequence encoder, (2) a multi-modal fusion trunk, (3) a transformer-based geometric decoder. Masking the sequence lets a single model do **unconditional generation, folding, and structure/sequence in-painting**.

**Main results:** state-of-the-art unconditional generation (most designable/novel/diverse), improving over RFDiffusion and FoldFlow; closes the gap to ESMFold on folding (≈4× better than MultiFlow); solves **24/24** motif scaffolds (RFDiffusion benchmark) and **9/25** refoldable VHH CDR motifs (vs 5/25 for RFDiffusion); zero-shot equilibrium conformation sampling comparable to ESMFlow-MD (a model fine-tuned on MD data), with far fewer parameters.

## 2 Background and preliminaries

### 2.1 Protein backbone and sequence parametrizations

**Sequence.** A protein of length $N$ is a chain of amino acids $a^i \in \{1, \dots, 20\} =: \mathcal A$, one-hot encoded as $\mathbf A \in \mathbb{R}^{N\times 20}$.

**Structure.** Each residue $i$ is a rigid frame $x = (r, s) \in \mathrm{SE}(3)$ with rotation $r \in \mathrm{SO}(3)$ and translation $s \in \mathbb{R}^3$, acting on idealized backbone heavy atoms $\{N^*, C_\alpha^*, C^*, O^*\}$ (with $C_\alpha^* = (0,0,0)$): $[N, C_\alpha, C, O]^i = x^i \circ [N^*, C_\alpha^*, C^*, O^*]$. The full structure is $\mathbf X \in \mathbb{R}^{N\times 4 \times 3}$.

**SE(3) — the group of rigid motions.** A Lie group (differentiable manifold + group structure), uniquely identified with its Lie algebra (tangent space at identity), and a matrix Lie group. Formally the semidirect product $\mathrm{SE}(3) \cong \mathrm{SO}(3) \ltimes (\mathbb{R}^3, +)$.

### 2.2 Flow matching on the SE(3) group

A natural Riemannian metric on SE(3) decomposes into the metrics on SO(3) and $\mathbb{R}^3$, allowing **independent flows on rotations and translations** that induce a flow on SE(3). (Euclidean FM handles the $\mathbb{R}^3$ part; the review focuses on SO(3).)

**Probability paths on SO(3).** Given densities $\rho_0, \rho_1$ on SO(3), a probability path $\rho_t : [0,1] \to \mathcal P(\mathrm{SO}(3))$ interpolates between them ($\rho_0$ = target data, $\rho_1$ = easy-to-sample source). A **flow** $\psi_t : \mathrm{SO}(3) \to \mathrm{SO}(3)$ solves $\frac{d}{dt}\psi_t(r) = u_t(\psi_t(r))$, $\psi_0(r) = r$, and **generates** $\rho_t$ if $\rho_t = [\psi_t]_\#(\rho_0)$.

**Matching vector fields on SO(3).** Using Riemannian flow matching (Chen & Lipman), regress a parametric tangent vector field $v_\theta \in \mathfrak X(\mathrm{SO}(3))$ to the target conditional field $u_t(r_t \mid r_0, r_1)$. The target is the time derivative along the **geodesic interpolant**:

$$r_t = \exp_{r_0}\!\big( t\, \log_{r_0}(r_1) \big), \qquad u_t(r_t \mid r_0, r_1) = \frac{\log_{r_t}(r_0)}{t},$$

with $\exp, \log$ computed via the axis-angle representation. The **SO(3) flow matching objective** is:

$$\mathcal{L}_{\mathrm{SO}(3)} = \mathbb{E}_{t \sim \mathcal U[0,1],\; (r_0, r_1) \sim q(r_0, r_1)}\; \big\| v_\theta(r_t, t) - u_t(r_t \mid r_0, r_1) \big\|_{\mathrm{SO}(3)}^2,$$

where $q(r_0, r_1)$ is any coupling; the **optimal choice is $q = \pi$, the (minibatch) Riemannian OT coupling** (Bose et al. 2024; Tong et al. 2023). Samples are generated by drawing $r_1 \sim \rho_1$ and integrating the ODE backward in time with $v_\theta$.

## 3 FoldFlow-2

FoldFlow-2 operates on backbones $x_0 \sim \rho_0$ (N rigid frames) and corresponding sequence $a$. It is designed as an $\mathrm{SE}(3)^N$-**invariant** density: translation invariance comes from building the flow on the zero-CoM subspace $\mathrm{SE}(3)^N_0$ (center of mass removed); since $\mathrm{SE}(3)^N_0$ is a product of $N$ copies of $\mathrm{SE}(3)_0$, flows on SO(3) and $\mathbb{R}^3$ are built per-residue independently. The loss decomposes into per-residue rotation and translation terms:

$$\mathcal{L} = \mathcal{L}_{\mathrm{SO}(3)} + \mathcal{L}_{\mathbb{R}^3}, \qquad (x_0, x_1) \sim \pi(x_0, x_1)\ \text{(OT plan)}.$$

**Masked-sequence conditioning.** The sequence $\bar a = a \odot m$ is fully masked with probability $\mathrm{Bern}(0.5)$. Thus 50% of the time the model trains **unconditionally** ($\bar a = [\varnothing]^N$, maximizing $\log p(\mathbf X)$) and 50% **conditionally** on the full sequence (maximizing $\log p(\mathbf X \mid \mathbf A)$). This single masking mechanism unlocks three tasks:

| Task | Sequence input | Structure input |
|---|---|---|
| (T1) Unconditional | Fully-masked | Noise |
| (T2) Folding | Unmasked | Noise |
| (T3) In-painting | Partially masked | Partially masked |

### 3.1 Architecture

Three core components (stacked 2–2–2 blocks for encoder–trunk–decoder):
- **Structure & sequence encoder.** Structure via the **Invariant Point Attention (IPA)** transformer (SE(3)-equivariant; consumes/produces N rigid frames and single+pair representations). Sequence via the frozen **650M ESM2** protein language model (also yields single+pair representations), giving rich biological inductive bias beyond experimental structures.
- **Multi-modal fusion trunk.** A "project-and-concatenate" combiner (MLPs + LayerNorm for differently-scaled inputs) builds joint single/pair representations, refined by **Folding blocks** with triangular self-attention.
- **Geometric decoder.** Another IPA Transformer decoding the joint representation (plus the encoder's rigid frames) into $\mathrm{SE}(3)^N_0$ vector fields. **A skip-connection from the structure encoder to the decoder is essential** (temporal information is only fed to the structure encoder).

### 3.2 Training

**Dataset construction.** To improve diversity beyond PDB, curate filtered **AlphaFold2 SwissProt** structures via a layered strategy: (1) filter low-confidence structures by average pLDDT; (2) mask low-confidence residues (per-residue pLDDT < 70); (3) further filter high-confidence-but-low-quality structures with a lightweight learned structure-quality predictor. Final dataset ≈ **160K structures (~8× larger** than prior FoldFlow/FrameDiff sets). During an epoch ≤ 2/3 of samples are synthetic (avoids overfitting to synthetic noise). ESM is kept frozen; encoder/trunk/decoder are trained from scratch. Best **designability** results use PDB data only.

### 3.3 Fine-tuning — Reinforced Fine-Tuning (ReFT)

A supervised-fine-tuning alignment: (1) curate proteins with desirable metrics; (2) score with an auxiliary reward $r_{\text{aux}}$ and filter to a high-scoring preferential dataset $\mathcal D_{\text{pref}}$; (3) SFT FoldFlow-2 on $\mathcal D_{\text{pref}}$, optimizing $\mathcal L_{\text{ReFT}}(\theta)$. Unlike RLHF, ReFT uses a filtered structure dataset rather than an explicit reward model.

## 4 Experiments (key results)

### 4.1 Unconditional backbone generation

50 proteins generated at lengths {100,150,200,250,300}. Designability = self-consistency (ProteinMPNN → ESMFold refold, fraction with scRMSD < 2.0 Å). Novelty = fraction designable with TM-score < 0.3 and avg max TM to training data. Diversity = avg pairwise TM-score and MaxCluster fraction.

**Table 3:**

| Model | Designability (frac <2Å ↑) | Novelty: frac TM<0.3 ↑ / avg max TM ↓ | Diversity: pairwise TM ↓ / MaxCluster ↑ |
|---|---|---|---|
| RFDiffusion | 0.969±0.023 | 0.116±0.020 / 0.412±0.011 | 0.256 / 0.172 |
| Chroma | 0.636±0.030 | 0.214±0.033 / 0.434±0.016 | 0.272 / 0.132 |
| Genie | 0.581±0.064 | 0.120±0.021 / — | 0.228 / 0.274 |
| FrameDiff | 0.402±0.062 | 0.020±0.009 / 0.542±0.046 | 0.237 / 0.310 |
| FoldFlow | 0.820±0.037 | 0.188±0.025 / 0.460±0.020 | 0.247 / 0.228 |
| **FoldFlow-2** | **0.976±0.010** | **0.368±0.031 / 0.363±0.009** | **0.205 / 0.348** |

FoldFlow-2 outperforms all methods on all metrics — **without** a pretrained folding model in the architecture (unlike RFDiffusion). 97.6% of samples refold to <2 Å; novelty improves over RFDiffusion by an absolute **+25.2%** (fraction designable with TM < 0.3); diversity improves **+19.9%** (pairwise TM) and **+102.3%** (MaxCluster fraction). It produces more diverse secondary structures (more β-sheets and coils, which FrameDiff/FoldFlow struggle with).

### 4.2 Increasing secondary-structure diversity with ReFT

Auxiliary reward = weighted secondary-structure entropy $r_{\text{diversity}} = \big(\sum_{s\in S} p_s w_s\big)\big(1 + \sum_{s\in S} p_s \log p_s\big)$ over α-helix, coil, β-sheet, with weights $w_\alpha = 1, w_c = 0.5, w_\beta = 2$, taking top 25% of samples. ReFT improves diversity at all lengths and produces the most β-sheets, surpassing the diversity gains already obtained from synthetic-structure training.

### 4.3 Folding sequences

Folding by conditioning on a valid sequence. **Table 4** (aligned RMSD ↓ on 268 unseen PDB proteins): ESMFold 2.322±4.270; **FoldFlow-2 3.237±4.145**; MultiFlow 14.995±3.977. FoldFlow-2 (trained for structure generation) approaches the purpose-built ESMFold and is **≈4× better than MultiFlow**.

### 4.4 Motif scaffolding

Design scaffold residues around a functional motif. Pseudo-label fine-tuning (train on motif structure + sequence; at inference provide partially-masked structure + sequence).
- **RFDiffusion benchmark (24 single-chain motifs):** FoldFlow-2 and RFDiffusion both solve **24/24**.
- **VHH nanobody CDR scaffolding** (Structural Antibody Database; fix motif atoms, mask scaffold sequence): FoldFlow-2 solves **9/25** refoldable motifs vs **5/25** for RFDiffusion. Nanobodies (single variable domain from camelid heavy-chain antibodies, three CDRs conferring binding specificity) are a hard, therapeutically important conditional-design target.

### 4.5 Zero-shot equilibrium conformation sampling

Generate multiple conformations per sequence; compare to molecular-dynamics ensembles (ATLAS dataset, proteins ≤ 400 aa). **Table 6** (Pearson $r$ ↑ for RMSD/RMSF, $W_2$ ↓):

| Model | Pairwise RMSD $r$ ↑ | Global RMSF $r$ ↑ | Per-target RMSF $r$ ↑ | PCA $W_2$ ↓ | Time/sample (s) |
|---|---|---|---|---|---|
| AlphaFlow-MD | 0.468±0.005 | 0.415±0.006 | 0.824±0.000 | 10.67±0.29 | 32.6 |
| ESMFlow-MD | 0.293±0.005 | 0.161±0.005 | 0.737±0.001 | 11.51±0.13 | 11.2 |
| **FoldFlow-2** | 0.297±0.004 | 0.236±0.004 | 0.658±0.001 | 10.85±0.15 | 9.0 |
| STR2STR | 0.279±0.003 | 0.244±0.005 | 0.586±0.001 | 5.37±0.05 | 10.6 |
| Eigenfold | 0.194±0.004 | 0.156±0.004 | 0.668±0.001 | — | 38.6 |

FoldFlow-2 matches or beats the comparable ESMFlow-MD across all metrics **without any MD fine-tuning**, using **4.5× fewer GPU-hours**, **33× fewer trainable parameters**, and **6× faster inference** — suggesting the PDB-only base model already captures protein dynamics (it lags AlphaFlow-MD).

## 6 Conclusion / Limitations

FoldFlow-2 is a sequence-conditioned SE(3) flow-matching protein structure generator leveraging a protein language model. It achieves state-of-the-art unconditional generation (diverse, novel proteins, especially with the new dataset), and the sequence conditioning enables folding and motif-scaffolding. **Limitations:** it requires a competitive pre-trained language model (hard to acquire); ProteinMPNN (used in evaluation) was trained only on PDB, so designable proteins from the new-dataset models might be mis-scored by ProteinMPNN.

## References (condensed)

Builds on / compares with: Bose et al. (FoldFlow, 2024); Yim et al. (FrameDiff / FrameFlow, 2023); Watson et al. (RFDiffusion, Nature 2023); Campbell et al. (MultiFlow, 2024); Lin et al. (ESM2 / ESMFold, 2022); Jumper et al. (AlphaFold / IPA, 2021); Chen & Lipman (Riemannian Flow Matching, 2024); Lipman et al. (Flow Matching, 2023); Albergo & Vanden-Eijnden (Stochastic Interpolants, 2023); Tong et al. (minibatch OT-CFM, 2023); Jing et al. (AlphaFlow-MD / ESMFlow-MD, 2024); Ingraham et al. (Chroma, 2023).
