# Fast Protein Backbone Generation with SE(3) Flow Matching (FrameFlow)

## Abstract

We present **FrameFlow**, a method for fast protein backbone generation using SE(3) flow matching. Specifically, we adapt **FrameDiff**, a state-of-the-art diffusion model, to the flow-matching generative modeling paradigm. We show how flow matching can be applied on SE(3) and propose modifications during training to effectively learn the vector field. Compared to FrameDiff, FrameFlow requires **five times fewer sampling timesteps** while achieving **two-fold better designability**. The ability to generate high quality protein samples at a fraction of the cost of previous methods paves the way towards more efficient generative models in *de novo* protein design.

## 1 Introduction

Generative models have demonstrated the potential to design novel protein structures for bespoke functions. Much of this success is due to advancements in diffusion models, which have been applied to various protein representations, ranging from carbon-alpha only, to torsion angles and the SE(3) backbone frame representation. Of these, the frame representation has been shown to achieve state-of-the-art results in *de novo* protein design tasks such as RFdiffusion.

A major drawback of diffusion models is their inference speed, with ~1000 model forward passes often required to produce high-quality samples. This makes large-scale inference prohibitively expensive if the score model is large, as with RFdiffusion. Recently, flow matching methods, which remove stochasticity from the sampling path, have emerged as an alternative to diffusion models and have been generalised to Riemannian manifolds. The connection between flow matching and optimal transport is particularly appealing, as the linear interpolating schedule enforces straighter sampling trajectories that can be simulated with fewer integration steps.

We present **FrameFlow**, an adaptation of the FrameDiff diffusion model to flow matching. In concurrent work, Bose et al. (FoldFlow) also develop an SE(3) flow matching method for protein backbone generation, but don't demonstrate a sampling speed-up compared to diffusion models; they focused on minibatch optimal transport and stochastic differential equations to achieve higher designability. In contrast, this work takes advantage of the flow matching framework to focus on improved performance and efficiency. By using flow matching, we obtain 2-fold better designability, comparable diversity and equal novelty scores compared to FrameDiff, while using five times fewer sampling timesteps. Compared to GENIE, we achieve a 23× sampling speedup while maintaining a significantly higher designability score.

## 2 Method

### 2.1 SE(3) flow matching

**Flow matching on Riemannian manifolds.** Flow matching (FM) is a simulation-free method for learning continuous normalizing flows (CNFs), a class of deep generative models that generate data by integrating an ordinary differential equation (ODE) over a learned vector field. Flow matching has been extended to general Riemannian manifolds, which we use to model the space of protein backbones.

On a manifold $M$, the CNF $\phi_t(\cdot): M \to M$ is defined by integrating along a time-dependent vector field $v_t(x) \in T_x M$ where $T_x M$ is the tangent space of the manifold at $x \in M$:

$$\frac{d}{dt}\phi_t(x) = v_t(\phi_t(x)), \qquad \phi_0(x) = x.$$

Time is parameterized by $t \in [0,1]$. The flow transforms a simple prior density $p_0$ towards the data distribution $p_1$ using the push-forward equation $p_t = [\phi_t]_* p_0$, where the density of $p_t$ is given by the change-of-variables / continuity relation. We refer to the sequence of probability distributions $\{p_t : t \in [0,1]\}$ as the **probability path**.

The vector field $v_t$ that generates a given $p_t$ is intractable in general but can be learned efficiently by decomposing the target probability path $p_t$ as a mixture of tractable **conditional** probability paths $p_t(x \mid x_1)$. Each conditional path satisfies $p_0(x \mid x_1) = p_0(x)$ and $p_1(x \mid x_1) \approx \delta(x - x_1)$. The desired unconditional probability path can then be written as an average of conditional probability paths with respect to the data distribution:

$$p_t(x) = \int p_t(x \mid x_1)\, p_1(x_1)\, dx_1.$$

Let $u_t(x \mid x_1) \in T_x M$ be the **conditional vector field** that generates the conditional probability path $p_t(x \mid x_1)$. The key insight of FM is that the unconditional vector field $v_t$ can be learned using an objective which targets the conditional vector field:

$$\mathcal{L}_{\text{FM}} = \mathbb{E}_{t, x_1, x}\; \big\| v_t(x) - u_t(x \mid x_1) \big\|_g^2,$$

where $t \sim \mathcal{U}([0,1])$, $x_1 \sim p_1(x_1)$, $x \sim p_t(x \mid x_1)$, and $\|\cdot\|_g^2$ is the norm induced by the Riemannian metric $g$. This loss can be reparameterized by defining the conditional flow $x_t = \psi_t(x_0 \mid x_1)$, where $\psi_t$ is the solution to $\frac{d}{dt}\psi_t(x) = u_t(\psi_t(x_0\mid x_1)\mid x_1)$ with initial condition $\psi_0(x_0 \mid x_1) = x_0$. The **conditional flow matching (CFM)** loss can then be written as:

$$\mathcal{L}_{\text{CFM}} = \mathbb{E}_{t, x_0, x_1}\; \big\| v_t(\psi_t(x_0\mid x_1)) - \tfrac{d}{dt}\psi_t(x_0\mid x_1) \big\|_g^2.$$

Once trained, samples are generated by simulating the ODE using the learned vector field $v_t$.

**Flow matching on SE(3).** The backbone atom positions of each residue in a protein backbone are parameterized by a rigid transformation $T \in \mathrm{SE}(3)$ (following AlphaFold / FrameDiff). Each frame $T = (r, x)$ consists of a rotation $r \in \mathrm{SO}(3)$ and a translation vector $x \in \mathbb{R}^3$. The protein backbone of $N$ residues is parameterized by $\mathbf{T} = [T^{(1)}, \dots, T^{(N)}]$ with $\mathbf{T} \in \mathrm{SE}(3)^N$. The development focuses on a single frame but extends to all frames since $\mathrm{SE}(3)^N$ is a product space and an additive metric is chosen over frames. (Superscripts refer to residue indices; subscripts refer to time.)

Following Yim et al., a metric on SE(3) is defined by

$$\langle (a, y), (a', y') \rangle_{\mathrm{SE}(3)} = \langle a, a' \rangle_{\mathrm{SO}(3)} + \langle y, y' \rangle_{\mathbb{R}^3},$$

where $\langle a, a' \rangle_{\mathrm{SO}(3)} = \tfrac{1}{2}\,\mathrm{Tr}(a\, a'^{\mathsf T})$ and $\langle y, y' \rangle_{\mathbb{R}^3} = \sum_{i=1}^3 y_i y'_i$ are the canonical metrics on SO(3) and $\mathbb{R}^3$ for tangent vectors $a \in \mathfrak{so}(3)$ and $y \in \mathbb{R}^3$. This metric lets us treat SO(3) and $\mathbb{R}^3$ independently during training and sampling.

The priors are the uniform distribution on SO(3) and the unit Gaussian on $\mathbb{R}^3$:

$$p_0(T_0) = \mathcal{U}(\mathrm{SO}(3)) \otimes \mathcal{N}(0, I_3).$$

Following Chen and Lipman, the conditional flow $T_t = \psi_t(T_0 \mid T_1)$ is defined along the **geodesic path** connecting $T_0$ and $T_1$:

$$T_t = \exp_{T_0}\!\big( t\, \log_{T_0}(T_1) \big),$$

where $\exp_T$ is the exponential map and $\log_T$ is the logarithmic map at point $T$. Distance along the geodesic varies linearly with time. With the chosen metric this decomposes into independent translation and rotation components:

$$x_t = (1-t)\, x_0 + t\, x_1, \qquad r_t = \exp_{r_0}\!\big( t\, \log_{r_0}(r_1) \big).$$

Both $\mathbb{R}^3$ and SO(3) are **simple manifolds** where closed-form geodesics exist: $\exp_{r_0}$ is computed via Rodrigues' formula and $\log_{r_0}$ is similarly easy to compute. The overall objective regresses per-residue vector field components $\{v_x^{(n)}, v_r^{(n)}\}_{n=1}^N$ (modelled by an SE(3)-equivariant neural network) against the time derivatives of $x_t^{(n)}$ and $r_t^{(n)}$, with $t \sim \mathcal{U}([0, 1-\epsilon])$, $\epsilon = 10^{-3}$. The translation and rotation vector-field targets are:

$$\dot{x}_t = \frac{x_1 - x_t}{1 - t}, \qquad \dot{r}_t = \frac{\log_{r_t}(r_1)}{1 - t}.$$

Following Yim et al., the objective is **reparameterized as predicting the clean data** $\{(\hat{x}_1^{(n)}, \hat{r}_1^{(n)})\}_{n=1}^N$ — the predicted clean frames given the corrupted frames $\mathbf{T}_t$ at time $t$.

**Symmetries.** All modelling is performed within the zero-center-of-mass (CoM) subspace of $\mathbb{R}^{N\times 3}$, by subtracting the CoM from the prior sample and all datapoints. Because $x_t$ is a linear interpolation between the noise sample and data, $x_t$ also has zero CoM. This guarantees the distribution of generated frames is SE(3)-invariant: the prior is SE(3)-invariant and the vector field $\{v_x^{(n)}, v_r^{(n)}\}$ is equivariant (an SE(3)-equivariant architecture predicts the clean frames). Hence, by Köhler et al., the push-forward of the prior under the flow is invariant.

### 2.2 FrameFlow architecture and training modifications

**Network architecture.** To learn $\hat{T}_1^{(n)} = (\hat{r}_1^{(n)}, \hat{x}_1^{(n)})$ for each residue, FrameFlow uses the **FramePred** architecture from FrameDiff, which incorporates **Invariant Point Attention (IPA)** updates (from AlphaFold) to encode spatial features and ensure outputs are equivariant. Between IPA layers are transformer layers used to encode sequence-level features. Unlike FrameDiff, the psi angle is not predicted to recover the oxygen atom; instead the planar geometry of the backbone is used to impute oxygen atoms (as in RFdiffusion). All other hyperparameters (hidden dimensions, self-conditioning) follow FrameDiff.

**Loss modifications.** The rotation loss terms are weighted by 0.5 to be on a similar scale as the translation loss. The loss explodes for $t \approx 1$ due to the $1/(1-t)^2$ term; clipping this scaling to $1/(1-\min\{t, 0.9\})^2$ is beneficial.

**SO(3) inference scheduler.** Whereas Chen and Lipman use a linear scheduler $\kappa(t) = 1 - t$, this performed poorly for SO(3) in the SE(3) FM context. Instead an **exponential scheduler** $\kappa(t) = e^{-ct}$ is used. For high $c$, rotations accelerate toward the data faster than translations (which still follow the linear schedule). The SO(3) flow and vector field are re-derived under this schedule. $c = 10$ (or 5) works well; $c = 10$ is used in experiments. Best performance was found when $\kappa(t) = 1 - t$ was used for SO(3) during **training** while $\kappa(t) = e^{-ct}$ is used during **inference** — using the exponential schedule during training made training too easy with little learning. This inference-annealed vector field matches FoldFlow's, though FoldFlow attributed the scaling to normalizing the predicted vector field rather than the schedule.

**Alternative SO(3) prior.** Rather than the $\mathcal{U}(\mathrm{SO}(3))$ prior during training, using the $\mathrm{IGSO3}(\sigma = 1.5)$ prior (from FrameDiff) improves performance. $\sigma = 1.5$ shifts $r_0$ samples away from $\pi$ where near-degenerate geodesic solutions arise. During sampling, the $\mathcal{U}(\mathrm{SO}(3))$ prior is still used.

**Pre-alignment.** Following Klein et al. and Shaul et al., samples from the prior and the data are pre-aligned using the **Kabsch algorithm** to remove any global rotation that increases the kinetic energy of the ODE. For translation noise $X_0 \sim \mathcal{N}(0, I_3)^N$ and data $X_1 \sim p_1$ with $X_0, X_1 \in \mathbb{R}^{N\times3}$, solve $r^* = \arg\min_{r \in \mathrm{SO}(3)} \|r X_0 - X_1\|_2^2$ and use the aligned noise $r^* X_0$ during training. Pre-alignment aids training efficiency.

## 3 Experiments

**Training.** Following GENIE, FrameFlow is trained on SCOPe with proteins below length 128 (3938 examples) and evaluated on protein monomer generation. Trained for 1 day on two NVIDIA A100-48GB GPUs, using FrameDiff's batching strategy (same-length proteins in the same batch to remove padding). Adam optimizer, learning rate 0.0001, $\beta_1 = 0.9$, $\beta_2 = 0.999$.

**Metrics.** Sample 10 backbones for every length between 60 and 128, then use ProteinMPNN to design 8 sequences per backbone. Three metrics (from GENIE/FrameDiff):
- **Designability** (main metric): the structure of each of the 8 sequences is predicted with ESMFold, then the minimum RMSD (scRMSD) between ESMFold predictions and the sampled backbone is computed. A sample is designable if scRMSD < 2.0 Å. Designability is the fraction of designable samples.
- **Diversity**: number of structural clusters (via MaxCluster) over all samples divided by total number of designable samples (number of clusters also reported).
- **Novelty**: for designable samples, FoldSeek searches for similar structures and the highest average TM-score to any PDB chain (pdbTM) is computed; novelty is the average pdbTM across samples (lower = more novel).

**Baselines.** GENIE and FrameDiff (two diffusion models for protein backbones that do not rely on a pre-trained folding network, unlike RFdiffusion). GENIE uses published weights trained on the same set; FrameDiff is re-trained with default settings.

### 3.1 Results

Euler-Maruyama integrator for SDE sampling; Euler integrator for ODE sampling.

**Table 1 — Protein backbone generation results** (Designability ↑, Diversity as clusters ↑, Novelty ↓):

| Model | Sampler | Timesteps | Designability ↑ | Diversity (clusters) ↑ | Novelty ↓ |
|---|---|---|---|---|---|
| GENIE | SDE | 1000 | 0.22 | 0.76 (131) | 0.54 |
| GENIE | SDE | 750 | 0.11 | 0.79 (60) | 0.51 |
| GENIE | SDE | 500 | 0.0 | – | – |
| FrameDiff | SDE | 500 | 0.42 | 0.36 (104) | 0.66 |
| FrameDiff | SDE | 100 | 0.39 | 0.32 (86) | 0.66 |
| FrameDiff | ODE | 100 | 0.26 | 0.43 (76) | 0.65 |
| FrameDiff | ODE | 10 | 0.16 | 0.53 (59) | 0.66 |
| **FrameFlow** | ODE | 500 | **0.81** | 0.22 (123) | 0.69 |
| **FrameFlow** | ODE | 100 | **0.77** | 0.28 (147) | 0.67 |
| **FrameFlow** | ODE | 10 | 0.33 | 0.54 (124) | 0.63 |

Key findings:
- FrameFlow at **100 timesteps (designability 0.77)** outperforms FrameDiff at any setting (best 0.42 at 500 SDE steps) — using FrameDiff's probability-ODE sampling does not help it. FrameFlow and FrameDiff use **exactly the same architecture**, demonstrating that flow matching itself significantly reduces inference cost.
- FrameFlow's performance deteriorates rapidly at 10 timesteps (0.33); better ODE integrators could improve this.
- Lower diversity for FrameFlow is an artifact: diversity is **inversely proportional to the number of designable samples**. The parenthesized cluster counts show FrameFlow discovers more modes (123–147 clusters) than FrameDiff. GENIE has high cluster counts and best novelty (high coverage) despite low designability.
- **Speed:** GENIE uses expensive triangle updates (high memory/compute) despite fewer parameters (4.1M vs 17.4M for FrameDiff/FrameFlow). Sampling a length-100 protein with 1000 timesteps takes GENIE 128 s on a V100; FrameDiff/FrameFlow with 100 timesteps take **5.7 s** (≈23× speedup vs GENIE).
- **Sampling trajectories (Fig. 1):** FrameFlow (ODE) yields much straighter integration paths than FrameDiff (SDE); structure appears sooner in sampling, allowing fewer timesteps — mirroring the original motivations behind FM for straighter/faster trajectories.

## 4 Discussion

FrameFlow demonstrates SE(3) flow matching built on the theory of Chen & Lipman (Riemannian FM) and Yim et al. (SE(3) diffusion). Adapting FrameDiff into a flow-matching model yields superior performance over FrameDiff and GENIE. These are preliminary demonstrations of FM's potential to help scale generative models for protein design as networks grow. Concurrent work FoldFlow did not exploit FM's improved speed/efficiency but used minibatch optimal transport for improved designability. There is much to explore in flow-matching techniques for real-world protein design applications.

## References (condensed)

Key references: Lipman et al., *Flow Matching for Generative Modeling* (ICLR 2023); Chen & Lipman, *Riemannian Flow Matching on General Geometries* (arXiv 2302.03660); Yim et al., *SE(3) diffusion model with application to protein backbone generation* (arXiv 2302.02277, FrameDiff); Bose et al., *SE(3)-Stochastic Flow Matching for Protein Backbone Generation* (FoldFlow); Watson et al., *De novo design of protein structure and function with RFdiffusion* (Nature 2023); Lin & AlQuraishi, GENIE (arXiv 2301.12485); Jumper et al., AlphaFold (Nature 2021, IPA); Dauparas et al., ProteinMPNN (Science 2022); Lin et al., ESMFold (Science 2023); Pooladian et al., Multisample Flow Matching (arXiv 2304.14772); Tong et al., minibatch OT flow matching (ICML workshop 2023); Köhler et al., Equivariant flows (ICML 2020); Shaul et al., kinetic-optimal probability paths (ICML 2023).
