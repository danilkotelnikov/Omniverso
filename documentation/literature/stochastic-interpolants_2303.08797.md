# Stochastic Interpolants: A Unifying Framework for Flows and Diffusions

*Published in JMLR (v26, 2025), 23-1605. License CC-BY 4.0.*

> Note on equations: the source markdown rendered display equations as omitted figures. The equations below are reconstructed faithfully from the paper's prose, theorem statements, and standard published forms.

## Abstract

A class of generative models unifying flow-based and diffusion-based methods is introduced, extending Albergo & Vanden-Eijnden (2023). These models use a broad class of continuous-time stochastic processes called **stochastic interpolants** to bridge any two probability densities **exactly in finite time**. The interpolant combines data from the two prescribed densities with an additional **latent variable** that flexibly shapes the bridge. Its time-dependent density satisfies a first-order **transport equation** and a family of forward and backward **Fokker–Planck equations** with **tunable diffusion coefficient**. This immediately yields both **deterministic (ODE)** and **stochastic (SDE)** generative models with an adjustable level of noise. The drift coefficients are time-dependent velocity fields characterized as **unique minimizers of simple quadratic objectives** — including a new objective for the **score** of the interpolant density. Minimizing these objectives controls the likelihood for stochastic generative models (likelihood control is more stringent for deterministic ones). Estimators for likelihood and cross-entropy are constructed, with connections to score-based diffusion, stochastic localization, denoising, and rectified flows. Stochastic interpolants **recover the Schrödinger bridge** when explicitly optimizing over the interpolant.

## 2 Stochastic interpolant framework

### 2.1 Definitions and assumptions

**Definition 1 (Stochastic interpolant).** Given densities $\rho_0, \rho_1 : \mathbb{R}^d \to \mathbb{R}_{\ge 0}$, the stochastic interpolant is the process

$$x_t = I(t, x_0, x_1) + \gamma(t)\, z, \tag{2.1}$$

where:
1. $I \in C^2$ satisfies the boundary conditions $I(0, x_0, x_1) = x_0$, $I(1, x_0, x_1) = x_1$ (and a bounded-velocity regularity condition).
2. $\gamma : [0,1] \to \mathbb{R}$ with $\gamma(0) = \gamma(1) = 0$, $\gamma(t) > 0$ for $t \in (0,1)$, $\gamma^2 \in C^2([0,1])$.
3. $(x_0, x_1) \sim \nu$, a coupling that marginalizes to $\rho_0$ and $\rho_1$ (simplest: the product/independent measure $\nu(dx_0, dx_1) = \rho_0(x_0)\rho_1(x_1)\,dx_0\,dx_1$).
4. $z \sim \mathcal N(0, I_d)$ independent of $(x_0, x_1)$.

By construction, $x_t$ has law $\rho_0$ at $t=0$ and $\rho_1$ at $t=1$. The key novelties over Albergo & Vanden-Eijnden (2023) are (i) the **latent variable $\gamma(t) z$** (which adds regularity and design flexibility when neither endpoint is Gaussian) and (ii) the **coupling $\nu$**. A simple instance is $x_t = (1-t)x_0 + t x_1 + \sqrt{a\,t(1-t)}\,z$.

The conditional expectation $\mathbb{E}[f(t, x_0, x_1, z) \mid x_t = x]$ (a deterministic function of $(t,x)$) is central. The time-dependent density is $\rho(t, x) = \mathbb{E}[\delta(x - x_t)]$.

**Remark (Brownian-bridge equivalence).** Taking $\gamma(t) = \sqrt{t(1-t)}$ makes $\gamma(t) z$ equivalent (in single-time law) to a Brownian bridge $N_t = W_t - t W_1$, connecting to score-based diffusion and stochastic-bridge methods.

### 2.2 Transport equation, score, and quadratic objectives

**Theorem 6 (Properties).** The density $\rho(t)$ of $x_t$ is absolutely continuous, smooth, strictly positive, satisfies $\rho(0)=\rho_0$, $\rho(1)=\rho_1$, and solves the **transport (continuity) equation**

$$\partial_t \rho(t, x) + \nabla \cdot \big(b(t, x)\, \rho(t, x)\big) = 0, \tag{2.9}$$

with **velocity**

$$b(t, x) = \mathbb{E}\big[\, \dot I(t, x_0, x_1) + \dot\gamma(t)\, z \;\big|\; x_t = x \,\big]. \tag{2.10}$$

**Theorem 7 (Velocity objective).** The velocity $b$ is the **unique minimizer** of the quadratic objective

$$\mathcal{L}_b[\hat b] = \int_0^1 \mathbb{E}\Big[\, \big|\hat b(t, x_t)\big|^2 - 2\, \hat b(t, x_t) \cdot \big(\dot I(t, x_0, x_1) + \dot\gamma(t) z\big) \,\Big]\, dt, \tag{2.13}$$

with expectation over $(x_0, x_1) \sim \nu$, $z \sim \mathcal N(0, I_d)$.

**Theorem 8 (Score).** The score $s(t,x) = \nabla \log \rho(t, x)$ is, for $t \in (0,1)$,

$$s(t, x) = -\frac{1}{\gamma(t)}\,\mathbb{E}\big[\, z \mid x_t = x \,\big], \tag{2.14}$$

and is the **unique minimizer** of the quadratic objective

$$\mathcal{L}_s[\hat s] = \int_0^1 \mathbb{E}\Big[\, \big|\hat s(t, x_t)\big|^2 + \tfrac{2}{\gamma(t)}\, \hat s(t, x_t) \cdot z \,\Big]\, dt. \tag{2.16}$$

**Denoiser (Remark 9).** $\eta_z(t, x) = \mathbb{E}[z \mid x_t = x]$ relates to the score by $s(t,x) = -\eta_z(t,x)/\gamma(t)$. Its objective $\mathcal{L}_\eta[\hat\eta] = \int_0^1 \mathbb{E}\big[|\hat\eta(t,x_t)|^2 - 2\hat\eta(t,x_t)\cdot z\big]\,dt$ is numerically preferable (no $\gamma^{-1}(t)$ factor near $t = 0, 1$).

**Corollary 10 (Fokker–Planck equations).** For any $\epsilon(t) \ge 0$, $\rho$ satisfies the **forward FPE**

$$\partial_t \rho = -\nabla\cdot\big(b_F\, \rho\big) + \epsilon(t)\,\Delta\rho, \qquad b_F(t,x) = b(t,x) + \epsilon(t)\, s(t,x), \tag{2.20–2.21}$$

(well-posed forward, $\rho(0)=\rho_0 \Rightarrow \rho(1)=\rho_1$), and the **backward FPE**

$$\partial_t \rho = -\nabla\cdot\big(b_B\, \rho\big) - \epsilon(t)\,\Delta\rho, \qquad b_B(t,x) = b(t,x) - \epsilon(t)\, s(t,x), \tag{2.22–2.23}$$

(well-posed backward, $\rho(1)=\rho_1 \Rightarrow \rho(0)=\rho_0$). The diffusion coefficient $\epsilon(t)$ may be a positive semi-definite tensor.

**Remark 14.** $b$ decomposes as $b(t,x) = v(t,x) + \dot\gamma(t)\gamma(t)\, s(t,x)$ (or similar), so velocity $v$ and score $s$ can be learned separately. **Remark 17:** since $s = -\nabla E$ is a gradient field, the score objective can be turned into an objective for an **energy-based model** $\hat E(t,x)$.

### 2.3 Generative models

**Corollary 18.** At any $t$, the law of $x_t$ coincides with that of three processes:
1. **Probability-flow ODE** (deterministic):
$$\dot X_t = b(t, X_t), \tag{2.32}$$
solved forward from $X_0 \sim \rho_0$ or backward from $X_1 \sim \rho_1$.
2. **Forward SDE:**
$$dX_t^F = b_F(t, X_t^F)\, dt + \sqrt{2\epsilon(t)}\, dW_t, \tag{2.33}$$
solved forward from $X_0^F \sim \rho_0$.
3. **Backward SDE:**
$$dX_t^B = b_B(t, X_t^B)\, dt + \sqrt{2\epsilon(t)}\, dW_t^B, \tag{2.34}$$
solved backward from $X_1^B \sim \rho_1$.

All three are *different* stochastic processes, but their **time marginals all equal $\rho(t)$** — which is all that matters for generative modeling. The ODE and the SDE share the same velocity and score estimates; the choice of $\epsilon(t)$ is made **after learning** to maximize sample quality.

### 2.4–2.5 Likelihood control, density & cross-entropy estimation

Jointly minimizing the velocity objective (2.13)/(2.29) and the score objective (2.16) **controls the KL-divergence** $\mathrm{KL}(\rho_1 \,\|\, \hat\rho_1)$. The presence of a diffusive term ($\epsilon > 0$) makes learning the drift **sufficient** to control KL for SDEs; for the ODE ($\epsilon = 0$) drift regression alone is insufficient — one must additionally minimize a **Fisher divergence**. This generalizes the score-based-diffusion result of Song et al. (2021) to arbitrary ODE/SDE generative models. The FPE-based (SDE) models are **more robust** to approximation error in $b$ and $s$ than the TE-based (ODE) model. A likelihood formula for SDE-based models (counterpart to the continuous change-of-variables formula for ODEs) and cross-entropy estimators are derived.

## 3 Instantiations and extensions

- **3.1 Diffusive interpolants** — interpolants incorporating diffusion explicitly.
- **3.2 One-sided interpolants** ($\rho_0$ Gaussian): the latent variable $z$ can be absorbed into $x_0$; the conventional setting where the base is noise. Several objects simplify.
- **3.3 Mirror interpolants** ($\rho_0 = \rho_1$, both the data distribution).
- **3.4 Schrödinger bridges:** interpolants are equivalent to a class of stochastic bridges but **avoid Doob's $h$-transform** (generically unknown), simplifying construction. Explicitly optimizing over the interpolant recovers the **Schrödinger bridge** between $\rho_0$ and $\rho_1$.

## 4 Spatially linear interpolants

Take the interpolant **linear** in the endpoints:

$$x_t^{\text{lin}} = \alpha(t)\, x_0 + \beta(t)\, x_1 + \gamma(t)\, z, \tag{4.1}$$

with $\alpha(0)=1, \alpha(1)=0$, $\beta(0)=0, \beta(1)=1$.

### 4.1 Factorization of the velocity field

Both $b$ and $s$ factor through three conditional expectations — $\eta_0(t,x) = \mathbb{E}[x_0\mid x_t=x]$, $\eta_1(t,x) = \mathbb{E}[x_1\mid x_t=x]$, and the denoiser $\eta_z(t,x) = \mathbb{E}[z\mid x_t=x]$:

$$b(t,x) = \dot\alpha(t)\,\eta_0 + \dot\beta(t)\,\eta_1 + \dot\gamma(t)\,\eta_z, \qquad s(t,x) = -\tfrac{1}{\gamma(t)}\,\eta_z.$$

Since $\mathbb{E}[x_t \mid x_t = x] = x$, the three satisfy $\alpha\,\eta_0 + \beta\,\eta_1 + \gamma\,\eta_z = x$, so any one can be recovered from the other two (cheaper learning). Each $\eta$ is the unique minimizer of its own simple quadratic objective.

### 4.2 Specific design choices (Table 1)

Scaling $\rho_0, \rho_1$ to zero mean / identity covariance, **preserving identity covariance at all times** gives the constraint $\alpha(t)^2 + \beta(t)^2 + \gamma(t)^2 = 1$. Choices:

| Interpolant | $\alpha(t)$ | $\beta(t)$ | $\gamma(t)$ |
|---|---|---|---|
| **Two-sided, linear** | $1-t$ | $t$ | $\sqrt{a\,t(1-t)}$ |
| **Two-sided, trig** | $\cos(\tfrac{\pi}{2}t)$ | $\sin(\tfrac{\pi}{2}t)$ | $\sqrt{a\,t(1-t)}$ |
| **Encoder–decoder** | $\cos^2(\pi t)\,\mathbb 1_{[0,1/2)}(t)$ | $\cos^2(\pi t)\,\mathbb 1_{(1/2,1]}(t)$ | $\sin^2(\pi t)$ |
| **One-sided ($\rho_0$ Gaussian), linear** | $1-t$ | $t$ | $0$ |
| **One-sided, trig** | $\cos(\tfrac{\pi}{2}t)$ | $\sin(\tfrac{\pi}{2}t)$ | $0$ |
| **One-sided, SBDM (VP)** | $\sqrt{1-t^2}$ | $t$ | $0$ |
| **Mirror ($\rho_0 = \rho_1$)** | $0$ | $1$ | $\sqrt{a\,t(1-t)}$ |

The linear-$\alpha,\beta$ ($\gamma=0$) choice corresponds to Liu et al. (2023, Rectified Flow); the trig choice with $\gamma=0$ to Albergo & Vanden-Eijnden (2023). The **latent variable $\gamma(t)z$ smooths $\rho(t)$ at intermediate times**, suppressing the spurious duplication of complex features from $\rho_0$ and $\rho_1$, which makes the velocity field $b$ smoother and easier to estimate (§4.3). **Gaussian encoding–decoding** fully devolves the data to noise at $t = \tfrac12$ and reconstructs from noise after.

## 5 Connections with other methods

- **5.1 Score-based diffusion / stochastic localization:** SBDMs can be rewritten as **one-sided interpolants** after a time reparameterization, eliminating the singularities that appear when compressing SBDM onto a finite interval (yields the VP entry in Table 1).
- **5.2 Denoising:** interpolants give the **Bayes-optimal denoiser**, which can be iterated into a generative model.
- **5.3 Rectified flows:** the rectification procedure **does not change the underlying generative model**, though it can change the time-dependent interpolant density.

## 6 Algorithmic aspects

- **6.1 Learning:** estimate the objectives (2.13), (2.16), (2.19), (2.29) empirically — given samples $(x_0, x_1) \sim \nu$, generate $x_t = I(t, x_0, x_1) + \gamma(t) z$ at any $t$. For deterministic sampling, learn a single velocity $\hat b$; for stochastic sampling, learn $\hat b$ and the denoiser $\hat\eta_z$.
- **6.2 Sampling:** integrate the probability-flow ODE with off-the-shelf solvers (e.g. `dopri5`), or the SDE via Euler–Maruyama / Heun (Karras et al. 2022). The diffusion coefficient $\epsilon(t)$ is tuned **after** learning to maximize sample quality.

## 7 Numerical results

- **7.1 / 7.2 Deterministic vs stochastic models** (2D and 128-D Gaussian mixtures, where the drift is analytic — Appendix A): illustrate how the diffusion coefficient and latent variable affect accuracy and error propagation.
- **7.3 Image generation** (128×128 Oxford Flowers, U-Net from Ho et al. 2020): trained one-sided linear $x_t = (1-t)z + t x_1$ and trig $x_t = \cos(\tfrac{\pi}{2}t)z + \sin(\tfrac{\pi}{2}t)x_1$ interpolants, plus the mirror interpolant. **The SDE generates diverse images from the same $\rho_0$ sample, with diversity increasing in $\epsilon$**; nearest-neighbor checks show no training-set memorization. A final denoising step ($\epsilon = 0$, switched integrator) improves quality. (Image generation here is a scalability/flexibility demonstration, not benchmarked against FID.)

## 8 Conclusion

A full treatment of the stochastic interpolant method: mathematical theory and efficient algorithms for constructing **both deterministic and stochastic generative models** that map between two densities **exactly in finite time**, with design parameters ($I, \gamma, \nu, \epsilon$) shaping the process and connections to optimal transport and Schrödinger bridges. The mirror and one-sided interpolants are specific instances of a much broader design space. Candidate applications: inverse problems (inpainting, super-resolution), spatiotemporal forecasting, molecular-configuration sampling, ML-assisted MCMC.

## References (condensed)

Extends: Albergo & Vanden-Eijnden (Building Normalizing Flows with Stochastic Interpolants, 2023). Related: Lipman et al. (Flow Matching, 2023); Liu et al. (Rectified Flow, 2023); Song et al. (score-based SDE, 2021); Ho et al. (DDPM / U-Net, 2020); Karras et al. (2022, Heun sampler); Anderson (1982, reverse-time SDE); Hyvärinen (2005, score matching); De Bortoli et al. (Schrödinger bridges).
