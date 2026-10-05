# Flow Matching for Generative Modeling

> Note on equations: the source markdown rendered display equations as omitted figures. The equations below are reconstructed faithfully from the paper's prose and the standard published forms of Flow Matching. They are exact for these canonical objects.

## Abstract

We introduce a new paradigm for generative modeling built on Continuous Normalizing Flows (CNFs), allowing us to train CNFs at unprecedented scale. Specifically, we present **Flow Matching (FM)**, a simulation-free approach for training CNFs based on regressing vector fields of fixed conditional probability paths. Flow Matching is compatible with a general family of Gaussian probability paths for transforming between noise and data samples — which subsumes existing diffusion paths as specific instances. Employing FM with diffusion paths results in a more robust and stable alternative for training diffusion models. Furthermore, Flow Matching opens the door to training CNFs with other, non-diffusion probability paths. An instance of particular interest is using **Optimal Transport (OT)** displacement interpolation to define the conditional probability paths. These paths are more efficient than diffusion paths, provide faster training and sampling, and result in better generalization. Training CNFs using Flow Matching on ImageNet leads to consistently better performance than alternative diffusion-based methods in terms of both likelihood and sample quality, and allows fast and reliable sample generation using off-the-shelf numerical ODE solvers.

## 1 Introduction

Recent advances in generative modeling are largely facilitated by scalable, stable training of diffusion-based models. However, restriction to simple diffusion processes leads to a confined space of sampling probability paths, resulting in long training times and the need for specialized fast-sampling methods. This work considers the general, deterministic framework of **Continuous Normalizing Flows (CNFs)**, which can model arbitrary probability paths (including those of diffusion). No scalable CNF training algorithm was previously known: maximum-likelihood training requires expensive ODE simulations, while existing simulation-free methods involve intractable integrals or biased gradients.

Flow Matching is an efficient, simulation-free objective to regress onto a target vector field that generates a desired probability path. The key construction: build the target vector field through per-example (conditional) formulations; a per-example objective (**Conditional Flow Matching**) provides equivalent gradients without requiring the intractable marginal target vector field. A general family of per-example Gaussian probability paths subsumes existing diffusion paths, and includes the OT displacement-interpolant path, which forms straight-line trajectories (vs. curved diffusion paths), translating empirically to faster training, faster generation, and better performance.

## 2 Preliminaries: Continuous Normalizing Flows

Let $\mathbb{R}^d$ be the data space. Two central objects:
- A **probability density path** $p : [0,1] \times \mathbb{R}^d \to \mathbb{R}_{>0}$, a time-dependent density with $\int p_t(x)\,dx = 1$.
- A **time-dependent vector field** $v : [0,1] \times \mathbb{R}^d \to \mathbb{R}^d$.

A vector field $v_t$ constructs a time-dependent diffeomorphic map (**flow**) $\phi : [0,1] \times \mathbb{R}^d \to \mathbb{R}^d$ via the ODE:

$$\frac{d}{dt}\phi_t(x) = v_t(\phi_t(x)), \qquad \phi_0(x) = x. \tag{1}$$

A CNF reshapes a simple prior density $p_0$ into a more complicated $p_t$ via the **push-forward (change of variables)**:

$$p_t = [\phi_t]_* p_0, \qquad [\phi_t]_* p_0(x) = p_0\!\big(\phi_t^{-1}(x)\big)\,\Big|\det \tfrac{\partial \phi_t^{-1}}{\partial x}(x)\Big|. \tag{4}$$

A vector field $v_t$ is said to **generate** a probability path $p_t$ if its flow satisfies the push-forward above. This is equivalent to $(p_t, v_t)$ satisfying the **continuity equation**:

$$\frac{\partial}{\partial t} p_t(x) + \nabla \cdot \big(p_t(x)\, v_t(x)\big) = 0. \tag{26}$$

## 3 Flow Matching

Let $x_1 \sim q(x_1)$ be data (samples only, no density). Let $p_t$ be a probability path with $p_0 = p$ a simple distribution (e.g. $\mathcal{N}(0, I)$) and $p_1 \approx q$. Given a target path $p_t$ and a vector field $u_t$ that generates it, the **Flow Matching objective** is:

$$\mathcal{L}_{\text{FM}}(\theta) = \mathbb{E}_{t \sim \mathcal{U}[0,1],\; x \sim p_t(x)}\; \big\| v_t(x;\theta) - u_t(x) \big\|^2, \tag{5}$$

where $\theta$ are the learnable parameters of the CNF vector field $v_t$. At zero loss, the learned CNF generates $p_t$. Naïvely this is intractable: we lack closed forms for an appropriate $p_t$ and $u_t$.

### 3.1 Constructing $p_t, u_t$ from conditional probability paths and vector fields

Construct the target path as a **mixture of conditional paths**. For a data sample $x_1$, define a **conditional probability path** $p_t(x \mid x_1)$ with $p_0(x \mid x_1) = p(x)$ and $p_1(x \mid x_1)$ concentrated near $x_1$ (e.g. $\mathcal{N}(x \mid x_1, \sigma^2 I)$ with small $\sigma$). The **marginal probability path** is:

$$p_t(x) = \int p_t(x \mid x_1)\, q(x_1)\, dx_1, \tag{6}$$

so that at $t=1$, $p_1 \approx q$. Define the **marginal vector field** by aggregating conditional vector fields weighted by the posterior:

$$u_t(x) = \int u_t(x \mid x_1)\, \frac{p_t(x \mid x_1)\, q(x_1)}{p_t(x)}\, dx_1, \tag{8}$$

where $u_t(\cdot \mid x_1)$ generates $p_t(\cdot \mid x_1)$.

**Theorem 1.** *Given vector fields $u_t(x \mid x_1)$ that generate conditional probability paths $p_t(x \mid x_1)$, for any distribution $q(x_1)$, the marginal vector field $u_t$ (eq. 8) generates the marginal probability path $p_t$ (eq. 6); i.e. $u_t$ and $p_t$ satisfy the continuity equation.*

### 3.2 Conditional Flow Matching

The marginal $u_t$ is intractable (eqs. 6, 8). Instead, regress against the **conditional** vector field:

$$\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E}_{t \sim \mathcal{U}[0,1],\; x_1 \sim q(x_1),\; x \sim p_t(x \mid x_1)}\; \big\| v_t(x;\theta) - u_t(x \mid x_1) \big\|^2. \tag{9}$$

Unbiased estimates are easy because everything is defined per-sample.

**Theorem 2.** *Assuming $p_t(x) > 0$ for all $x, t$, then up to a $\theta$-independent constant, $\mathcal{L}_{\text{CFM}} = \mathcal{L}_{\text{FM}}$. Hence $\nabla_\theta \mathcal{L}_{\text{FM}}(\theta) = \nabla_\theta \mathcal{L}_{\text{CFM}}(\theta)$.*

Thus a CNF can be trained to generate the marginal path (approximating $q$ at $t=1$) **without ever accessing the marginal path or marginal vector field** — one need only design suitable conditional paths and vector fields.

## 4 Conditional Probability Paths and Vector Fields

Consider **Gaussian conditional probability paths**:

$$p_t(x \mid x_1) = \mathcal{N}\!\big(x \mid \mu_t(x_1),\; \sigma_t(x_1)^2 I\big), \tag{10}$$

with time-dependent mean $\mu_t(x_1)$ and scalar std $\sigma_t(x_1)$. Boundary conditions: $\mu_0(x_1) = 0$, $\sigma_0(x_1) = 1$ (so $p_0 = \mathcal{N}(0, I)$); $\mu_1(x_1) = x_1$, $\sigma_1(x_1) = \sigma_{\min}$ (concentrated at $x_1$).

Choose the canonical (simplest) flow generating this path — the affine map:

$$\psi_t(x) = \sigma_t(x_1)\, x + \mu_t(x_1). \tag{11}$$

When $x \sim \mathcal{N}(0,I)$, $\psi_t(x) \sim p_t(x \mid x_1)$. Reparameterizing the CFM loss in terms of $x_0 \sim p(x_0)$:

$$\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E}_{t, q(x_1), p(x_0)}\; \Big\| v_t\big(\psi_t(x_0)\big) - \tfrac{d}{dt}\psi_t(x_0) \Big\|^2. \tag{14}$$

**Theorem 3.** *Let $p_t(x \mid x_1)$ be the Gaussian path (eq. 10) and $\psi_t$ its flow (eq. 11). The unique vector field defining $\psi_t$ is:*

$$u_t(x \mid x_1) = \frac{\sigma_t'(x_1)}{\sigma_t(x_1)}\big(x - \mu_t(x_1)\big) + \mu_t'(x_1), \tag{15}$$

*where $'$ denotes the time derivative. Consequently $u_t(x \mid x_1)$ generates the Gaussian path $p_t(x \mid x_1)$.*

### 4.1 Special instances of Gaussian conditional probability paths

**Example I — Diffusion conditional VFs.** Particular choices of $\mu_t, \sigma_t$ recover diffusion paths.
- *Variance Exploding (VE)*, reversed (noise→data): $\mu_t(x_1) = x_1$, $\sigma_t(x_1) = \sigma_{1-t}$ ($\sigma_t$ increasing, $\sigma_0 = 0$, $\sigma_1 \gg 1$).
- *Variance Preserving (VP)*, reversed: $\mu_t(x_1) = \alpha_{1-t}\, x_1$, $\sigma_t(x_1) = \sqrt{1 - \alpha_{1-t}^2}$, with $\alpha_s = e^{-\frac12 T(s)}$, $T(s) = \int_0^s \beta(u)\,du$, and noise schedule $\beta$.

Plugging into Theorem 3 yields the corresponding $u_t$. These VFs coincide with the deterministic probability-flow ODE vector field used in score-based diffusion when restricted to these conditional diffusion processes. Combining the diffusion conditional VF with the FM objective is a more stable/robust training alternative to score matching. Note: diffusion paths do not reach a true noise distribution in finite time, so $p_0$ is only approximated; FM instead gives full control over the path.

**Example II — Optimal Transport conditional VFs.** Let mean and std change **linearly** in time:

$$\mu_t(x) = t\, x_1, \qquad \sigma_t(x) = 1 - (1 - \sigma_{\min})\, t. \tag{20}$$

By Theorem 3 the generating vector field is (defined for **all** $t \in [0,1]$, unlike diffusion):

$$u_t(x \mid x_1) = \frac{x_1 - (1 - \sigma_{\min})\, x}{1 - (1 - \sigma_{\min})\, t}. \tag{21}$$

The corresponding conditional flow is:

$$\psi_t(x) = \big(1 - (1 - \sigma_{\min})\, t\big)\, x + t\, x_1, \tag{22}$$

and the CFM loss becomes:

$$\mathcal{L}_{\text{CFM}}(\theta) = \mathbb{E}_{t, q(x_1), p(x_0)}\; \Big\| v_t\big(\psi_t(x_0)\big) - \big(x_1 - (1 - \sigma_{\min})\, x_0\big) \Big\|^2.$$

This conditional flow $\psi_t$ is exactly the **Optimal Transport (Wasserstein-2) displacement map** between the two Gaussians $p_0(x \mid x_1)$ and $p_1(x \mid x_1)$. The OT **interpolant** is $p_t = \big[(1-t)\,\mathrm{id} + t\,\psi\big]_* p_0$, where $\psi$ is the OT map pushing $p_0$ to $p_1$ (McCann 1997). Under the OT displacement map, particles move in **straight lines at constant speed**, whereas diffusion sampling trajectories can "overshoot" and backtrack. The OT VF has constant direction in time (can be written $u_t(x \mid x_1) = g(t)\, h(x \mid x_1)$), giving a simpler regression target. (The conditional flow being optimal does not imply the marginal VF is the OT solution, but the marginal VF is expected to remain relatively simple.)

## 6 Experiments (key results)

Evaluated on CIFAR-10 and ImageNet at resolutions 32/64/128, using the U-Net architecture from Dhariwal & Nichol (2021). Metrics: negative log-likelihood (NLL, bits/dim), Fréchet Inception Distance (FID), and number of function evaluations (NFE) for an adaptive ODE solver (dopri5, tol 1e-5).

**Table 1 — same architecture, different training objectives** (NLL↓ / FID↓ / NFE↓):

| Method | CIFAR-10 | ImageNet 32×32 | ImageNet 64×64 |
|---|---|---|---|
| DDPM | 3.12 / 7.48 / 274 | 3.54 / 6.99 / 262 | 3.32 / 17.36 / 264 |
| Score Matching | 3.16 / 19.94 / 242 | 3.56 / 5.68 / 178 | 3.40 / 19.74 / 441 |
| ScoreFlow | 3.09 / 20.78 / 428 | 3.55 / 14.14 / 195 | 3.36 / 24.95 / 601 |
| FM w/ Diffusion | 3.10 / 8.06 / 183 | 3.54 / 6.37 / 193 | 3.33 / 16.88 / 187 |
| **FM w/ OT** | **2.99 / 6.35 / 142** | **3.53 / 5.02 / 122** | **3.31 / 14.45 / 138** |

- **ImageNet 128×128:** FM w/ OT achieves NLL 2.90, **FID 20.9** — state-of-the-art among compared methods (best GAN baseline PGMGAN: FID 21.7; unconditional BigGAN: 25.3).
- **Faster training:** FM converges much faster than diffusion baselines. For ImageNet-128, Dhariwal & Nichol used 4.36M iterations at batch 256; FM (25% larger model) used 500k iterations at batch 1.5k — ~33% less image throughput. Sampling cost stays constant during FM training (vs. drifting for score matching).
- **Sampling efficiency (Fig. 7):** FM with OT always yields the most efficient sampler regardless of ODE solver (Euler / midpoint / RK4). On ImageNet-32 it needs ~60% of the NFEs of diffusion to reach the same numerical-error threshold, and achieves good FID even at very low NFE. OT paths reduce noise roughly linearly and start producing image structure sooner; diffusion paths remove noise only near the end.
- **Conditional super-resolution (64→256):** FM w/ OT reaches FID 3.4 / IS 200.8 (PSNR 24.7, SSIM 0.747) vs. SR3 FID 5.2 / IS 180.1 — better FID/IS at comparable PSNR/SSIM.

## 7 Conclusion / Limitations

Flow Matching is a simulation-free framework for training CNFs that scales to high dimensions via conditional constructions, provides an alternative view of diffusion (favoring direct specification of the probability path over a stochastic construction), and enables faster sampling/better generation through paths such as OT. Future directions: non-isotropic Gaussians or more general kernels. (Limitation: high CIFAR-10 FID is attributed to the architecture not being tuned for CIFAR-10; the conditional flow being OT-optimal does not guarantee the *marginal* transport is optimal.)

## References (condensed)

Builds on: Chen et al. (Neural ODEs, 2018); Song et al. (score-based SDE / probability-flow ODE, 2020b/2021); Ho et al. (DDPM, 2020); McCann (1997, OT displacement interpolation); Peluchetti (2021, Diffusion Mixture Representation); Dhariwal & Nichol (2021, U-Net architecture); Saharia et al. (2022, SR3).
