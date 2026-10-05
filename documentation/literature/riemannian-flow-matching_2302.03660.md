# Riemannian Flow Matching on General Geometries

*Published as a conference paper at ICLR 2024. Code: https://github.com/facebookresearch/riemannian-fm*

> Note on equations: the source markdown rendered display equations as omitted figures. The equations below are reconstructed faithfully from the paper's prose and standard published forms.

## Abstract

We propose **Riemannian Flow Matching (RFM)**, a simple yet powerful framework for training continuous normalizing flows on manifolds. Existing manifold generative methods either require expensive simulation, cannot scale to high dimensions, or use approximations for limiting quantities that bias the training objective. RFM bypasses these limitations: it is **simulation-free on simple geometries**, **does not require divergence computation**, and **computes its target vector field in closed form**. The key ingredient is the construction of a relatively simple **premetric** for defining target vector fields, which encompasses the existing Euclidean case. To extend to general geometries, RFM uses **spectral decompositions** to efficiently compute premetrics on the fly. RFM achieves state-of-the-art performance on many non-Euclidean datasets and demonstrates tractable training on general geometries, including triangular meshes with highly non-trivial curvature and boundaries.

## 1 Introduction

RFM learns a CNF by regressing an implicitly defined target vector field $u_t(x)$ that pushes a base distribution $p$ toward the data distribution $q$. To handle the intractability of $u_t(x)$, it regresses onto **conditional vector fields** $u_t(x \mid x_1)$ that push $p$ toward individual training examples $x_1$. The key observation: the conditional vector field can be expressed in terms of a **premetric** $\mathrm{d}(x, y)$ that distinguishes pairs of points on the manifold. A natural premetric is the geodesic distance (which recovers the straight Euclidean trajectories of prior work).

- On **simple geometries** with closed-form geodesics (Euclidean, hypersphere, hyperbolic, torus, products, some matrix Lie groups), RFM is **completely simulation-free**.
- On **general geometries**, it requires only forward simulation of a relatively simple ODE — no differentiation through the solver, no stochastic iterative sampling, no divergence estimation.

**Table 1 (vs. related methods):** RFM is the only method that is simulation-free on simple geometries, has a closed-form target vector field, does **not** require divergence computation, **and** tackles general geometries — in contrast to Ben-Hamu et al. (2022), De Bortoli et al. (2022, Riemannian diffusion DSM/ISM), and Huang et al. (2022).

## 2 Preliminaries

Consider a complete, connected, smooth Riemannian manifold $M$ with metric $g$. The tangent space at $x$ is $T_x M$, with inner product $\langle u, v\rangle_g$. $\mathcal U = \{u_t\}$ is the space of time-dependent smooth vector fields $u_t : [0,1] \times M \to TM$ with $u_t(x) \in T_x M$; $\mathrm{div}_g(u_t)$ is the Riemannian divergence; $d\mathrm{vol}_x$ is the volume element. A **probability path** $p_t : [0,1] \to \mathcal P$ is a curve in the space of densities. A **flow** $\psi_t : M \to M$ is defined by integrating

$$\frac{d}{dt}\psi_t(x) = u_t(\psi_t(x)), \qquad \psi_0(x) = x,$$

with final diffeomorphism $\Psi = \psi_1$. A path $p_t$ is **generated** by $u_t$ from $p$ if $\psi_t$ pushes $p_0 = p$ to $p_t$ for all $t$ (Riemannian instantaneous change of variables). Parameterizing $u_t$ gives a **Continuous Normalizing Flow (CNF)**.

## 3 Method

### 3.1 Flow Matching on Manifolds

**Riemannian Flow Matching objective.** Fit a parametric field $v_t(x) \in T_x M$ (parameters $\theta$) to a target $u_t$ that generates $p_t$ with $p_0 = p$, $p_1 = q$, comparing tangent vectors via the metric:

$$\mathcal{L}_{\text{RFM}}(\theta) = \mathbb{E}_{t \sim \mathcal U[0,1],\; x \sim p_t(x)}\; \big\| v_t(x) - u_t(x) \big\|_g^2. \tag{3}$$

**Probability path construction.** Build per-sample **conditional probability paths** $p_t(x \mid x_1)$ with

$$p_0(x \mid x_1) = p(x), \qquad p_1(x \mid x_1) \approx \delta_{x_1}(x), \tag{5}$$

and marginalize: $p_t(x) = \int p_t(x\mid x_1)\, q(x_1)\, d\mathrm{vol}_{x_1}$, satisfying $p_0=p$, $p_1=q$ by construction. Define $u_t(x)$ as the marginalization of conditional fields $u_t(x\mid x_1)$ that generate $p_t(x\mid x_1)$ — this provably generates $p_t(x)$, but is intractable to compute directly.

**Riemannian Conditional Flow Matching (RCFM).** The FM objective is equivalent to:

$$\mathcal{L}_{\text{RCFM}}(\theta) = \mathbb{E}_{t \sim \mathcal U[0,1],\; q(x_1),\; p(x_0)}\; \big\| v_t(x_t) - \dot{x}_t \big\|_g^2, \tag{10}$$

where the **conditional flow** $x_t = \psi_t(x_0 \mid x_1)$ has time derivative $\dot{x}_t = u_t(x_t \mid x_1)$. RCFM has three requirements: (i) a parametric field $v_t$ outputting tangent vectors, (ii) the appropriate Riemannian metric $\|\cdot\|_g$, (iii) a tractable conditional flow $\psi_t(x \mid x_1)$ satisfying the boundary conditions (5).

**Algorithm 1 (Riemannian CFM):** given base $p$, target $q$, scheduler $\kappa$ — sample $x_1 \sim q$, $x_0 \sim p$, $t \sim \mathcal U(0,1)$; compute $x_t$ (closed-form on simple geometries, ODE-solve on general geometries); minimize $\|v_t(x_t;\theta) - \dot{x}_t\|_g^2$.

### 3.2 Constructing conditional flows through premetrics

Construct $\psi_t(x \mid x_1)$ to concentrate all mass at $x_1$ at $t=1$ (i.e. $\psi_1(x \mid x_1) = x_1$ for all $x$). Define a **premetric** $\mathrm{d}: M \times M \to \mathbb{R}$ satisfying:
1. **Non-negative:** $\mathrm{d}(x,y) \ge 0$.
2. **Positive:** $\mathrm{d}(x,y) = 0 \iff x = y$.
3. **Non-degenerate:** $\nabla \mathrm{d}(x,y) \ne 0 \iff x \ne y$ (convention $\nabla\mathrm{d}(x,y) = \nabla_x \mathrm{d}(x,y)$).

Design the conditional flow to **monotonically decrease** the premetric to $x_1$. Given a monotonically decreasing differentiable scheduler $\kappa(t)$ with $\kappa(0)=1$, $\kappa(1)=0$, require

$$\mathrm{d}(x_t, x_1) = \kappa(t)\,\mathrm{d}(x_0, x_1). \tag{12}$$

At $t=1$, $\mathrm{d}(\cdot, x_1) = 0$ is uniquely solved by $x_1$ (positivity), so (11) holds. The resulting conditional vector field is

$$u_t(x \mid x_1) = \frac{d \log \kappa(t)}{dt}\; \mathrm{d}(x, x_1)\; \frac{\nabla \mathrm{d}(x, x_1)}{\|\nabla \mathrm{d}(x, x_1)\|_g^2}. \tag{13}$$

(Non-degeneracy guarantees this is defined everywhere $x \ne x_1$.)

**Theorem 3.1.** *The flow $\psi_t(x\mid x_1)$ defined by $u_t(x\mid x_1)$ in (13) satisfies (12), hence (11). Conversely, out of all conditional vector fields satisfying (12), this $u_t(x\mid x_1)$ is the **minimal-norm solution**.* (Proof idea: for $a(t) = \mathrm{d}(x_t, x_1)$, differentiating gives $\dot a = \tfrac{d\log\kappa}{dt} a$, whose solution is $a(t) = \kappa(t)\,\mathrm{d}(x, x_1)$. The field has no orthogonal components that fail to decrease the premetric.)

A simple scheduler choice is $\kappa(t) = 1 - t$ (linear decrease of the premetric).

**Geodesic distance.** Choosing $\mathrm{d} = \mathrm{d}_g$ (geodesic distance) makes the minimal-norm flow equal to the **geodesic (shortest) path**.

**Proposition 3.2.** *With $\mathrm{d}(x,y) = \mathrm{d}_g(x,y)$ and $\kappa(t) = 1-t$, $x_t = \psi_t(x_0\mid x_1)$ defined by (13) is a constant-speed geodesic connecting $x_0$ to $x_1$.*

On **simple manifolds** (closed-form geodesics) this is expressed via exponential and logarithm maps:

$$x_t = \exp_{x_1}\!\big( \kappa(t)\, \log_{x_1}(x_0) \big),$$

which plugs directly into (10) for a highly scalable, simulation-free objective.

**Euclidean geometry.** For $M = \mathbb{R}^n$ with $\mathrm{d}(x,y) = \|x-y\|_2$ and $\kappa(t) = 1-t$, (13) reduces to the field of Lipman et al. (2023):

$$u_t(x \mid x_1) = \frac{x_1 - x}{1 - t}, \qquad \mathcal{L}_{\text{RCFM}}(\theta) = \mathbb{E}_{t, q(x_1), p(x_0)}\; \big\| v_t(x_t) + x_0 - x_1 \big\|_2^2,$$

coinciding with the Euclidean Flow Matching of prior work — so RFM strictly generalizes Euclidean FM.

### 3.3 Spectral distances on general geometries

Geodesics are expensive for general geometries and must be computed for every pair of points. RFM instead uses **approximate spectral distances** (computable quickly per pair after a one-time upfront cost; also robust to topological noise, smooth, globally geometry-aware). Let $\varphi_i$ be eigenfunctions of the Laplace–Beltrami operator $\Delta_g$ with eigenvalues $\lambda_i$ ($\Delta_g \varphi_i = \lambda_i \varphi_i$). Spectral distances take the form

$$\mathrm{d}(x, y)^2 = \sum_{i=1}^{\infty} w(\lambda_i)\,\big(\varphi_i(x) - \varphi_i(y)\big)^2,$$

with monotonically decreasing weighting $w$. Popular instances:
1. **Diffusion Distance** (Coifman & Lafon 2006): $w(\lambda) = e^{-2\tau\lambda}$, parameter $\tau$.
2. **Biharmonic Distance** (Lipman et al. 2010): $w(\lambda) = \lambda^{-2}$.

In practice the series is truncated to the smallest $k$ eigenvalues (a one-time preprocessing cost). Crucially, **a finite-$k$ approximation still satisfies the premetric properties, so there is no bias in training**. For **manifolds with boundaries**, solving eigenfunctions with natural/Neumann boundary conditions ensures $u_t(x\mid x_1)$ does not leave the interior. (Spectral distances do not define geodesic paths, so they require ODE simulation of $u_t(x\mid x_1)$ to compute $x_t$.)

## 5 Experiments (key results)

- **Earth/climate datasets on the 2-sphere** (volcano, fire, flood, earthquake; from Mathieu & Nickel 2020): geodesic premetric, closed-form. Sizable improvements over prior works, especially on volcano and fire (highly concentrated regions requiring high fidelity).
- **Protein/RNA torsion angles on the torus** (2D & 7D; from Huang et al. 2022): data on a flat torus (isometric to the product of 1-D spheres used by prior work). Significant gains over Huang et al. (2022), especially on the higher-dimensional **7D torus**.
- **Scaling to high-dimensional tori** (setup of De Bortoli et al. 2022): RFM with geodesic construction performs steadily with **no significant drop at higher dimensions** (it is simulation-free and exact on simple geometries), unlike Moser Flow (Rozen et al. 2021, scales poorly) and Riemannian Score-based ISM (De Bortoli et al. 2022, needs stochastic divergence estimation → more variance at higher dimension).
- **General closed manifolds with non-trivial curvature** (triangular meshes: Stanford Bunny, Spot the Cow) using spectral distances. Computing spectral distance is $O(k)$ with $k \ll n$ (vs. geodesics $O(n\log n)$ approximate / $O(n^2 \log n)$ exact), and does not scale with manifold complexity after preprocessing. Used $k = 200$ eigenfunctions. **Test NLL (bits)**:

| Premetric | Bunny $k{=}10$ | $k{=}50$ | $k{=}100$ | Cow $k{=}10$ | $k{=}50$ | $k{=}100$ |
|---|---|---|---|---|---|---|
| Diffusion ($\tau{=}1/4$) | 1.16±0.02 | 1.48±0.01 | 1.53±0.01 | 0.87±0.07 | 0.95±0.16 | 1.08±0.05 |
| Biharmonic | 1.06±0.05 | 1.55±0.01 | 1.49±0.01 | 1.02±0.06 | 1.08±0.05 | 1.29±0.05 |

  The diffusion distance required careful tuning of $\tau$; the **biharmonic distance worked out-of-the-box** with better smoothness.
- **Manifolds with boundaries** (randomly generated mazes, triangular meshes, biharmonic distance, $k=30$): base = Gaussian at maze center, target = mixture at corners. The single learned vector field transports all mass to the target, **avoids boundaries**, and navigates to different modes with no crossing paths. *First successful training of continuous-time deep generative models on such non-trivial geometries.*

## 6 Conclusion / Limitations

RFM is a highly scalable approach for training CNFs on manifolds: completely simulation-free with **zero approximation error on simple geometries** with closed-form geodesics, and the first to enable tractable training on general geometries (closed manifolds and manifolds with boundaries).

**Limitations (Appendix E):** on general manifolds RFM still requires sequential simulation of $x_t$ (a parallel/simulation-free construction would be preferable); spectral distances require eigenfunction solvers that may be expensive on complex manifolds (neural eigenfunctions are a possible remedy). A key advantage of the premetric formulation is that eigenfunctions need not be solved perfectly to satisfy the premetric properties.

## References (condensed)

Builds on / compares with: Lipman et al. (Flow Matching, 2023); Albergo & Vanden-Eijnden (Stochastic Interpolants, 2023); Liu et al. (Rectified Flow, 2023); Chen et al. (Neural ODEs, 2018); Ben-Hamu et al. (2022, matching flows on manifolds); Rozen et al. (Moser Flow, 2021); Mathieu & Nickel (2020, Riemannian CNF); De Bortoli et al. (2022, Riemannian Score-based diffusion); Huang et al. (2022, Riemannian diffusion); Coifman & Lafon (2006, diffusion maps); Lipman et al. (2010, biharmonic distance).
