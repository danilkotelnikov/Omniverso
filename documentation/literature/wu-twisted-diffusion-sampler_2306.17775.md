# Practical and Asymptotically Exact Conditional Sampling in Diffusion Models

**Twisted Diffusion Sampler (TDS).** A Sequential Monte Carlo (SMC) algorithm that draws **asymptotically exact** conditional samples `p_θ(x_0 | y)` from an *unconditional* diffusion model `p_θ(x)`, without task-specific conditional training and without relying on the accuracy of the heuristic likelihood approximations it uses internally. Code: `github.com/blt2114/twisted_diffusion_sampler`. (NeurIPS 2023.)

This note is part of the adversarial probe on the claim that *in-flow gradient guidance strictly beats post-hoc filtering*. TDS is the canonical counter-anchor: it shows that gradient guidance is a **degenerate single-particle special case** of a provably exact particle method, and that adding particles (a filtering-like resample step) removes the bias gradient guidance cannot.

## The setup and the failure of naive importance sampling

One has a generative model `p_θ(x)` and augments it with conditioning information `y` via a joint `p_θ(x, y) = p_θ(x) p(y|x)`, implying the conditional `p_θ(x|y)`. Two standard routes are (i) **conditional training** (assemble paired `(x,y)`, train a task-specific model — expensive, must be redone per task) and (ii) **heuristic approximations** that operate directly on the unconditional model (reconstruction guidance / DPS-style, replacement method). The paper's premise: "it is unclear how well these heuristics approximate the exact conditional distributions they are designed to mimic; for example on inpainting tasks they often fail to return outputs consistent with the observation."

SMC simulates an ensemble of `K` weighted trajectories (*particles*) `{x^t_k}` through proposals `r_t` and weighting functions `w_t`; the weighted particles form a discrete measure that **becomes arbitrarily accurate as `K → ∞`** (Chopin & Papaspiliopoulos, Prop 11.4). Plain importance sampling with the unconditional proposal `p_θ(x_{0:T})` is impractical because:

> the number of particles required for accurate estimation of `p_θ(x_{0:T} | y)` is **exponential in `KL(p_θ(x_{0:T}|y) || p_θ(x_{0:T}))`**.

This KL-blowup motivates **twisting** to reduce particle count.

## Optimal twisting and why gradient guidance is the K=1 case

*Twisting* modifies proposals/weights so intermediate targets approach the final target. Define twisted proposals by multiplying the naive proposal by `p_θ(y | x^t)`:

> "The factors `p_θ(y | x^t)` are the **optimal** twisting functions because they permit an SMC sampler that draws **exact samples** from `p_θ(x_{0:T} | y)` **even when run with a single particle**."

But `p_θ(y|x^t) = ∫ p(y|x_0) p_θ(x_0|x^t) dx_0` is intractable (it marginalizes `x_1..x_{t-1}`, i.e. `t` calls to the network). TDS replaces it with a **tractable twisting function** using the denoising estimate `x̂_θ(x^t) = E_θ[x_0|x^t]` (Tweedie):

```
p̃_θ(y | x^t) := p(y | x̂_θ(x^t))        # one network call, not an integral
```

Two properties: (1) computable from a single call to `x̂_θ`; (2) `p̃_θ(y|x^t) → p_θ(y|x^t)` as `t → 0`, because `p_θ(x_0|x^t)` concentrates on `E_θ[x_0|x^t]`, and at `t=0` (choosing `x̂_θ(x_0)=x_0`) it is exact.

The conditional-score approximation actually run inside TDS's proposal is gradient guidance:

```
s_k = (x̂_θ(x^{t+1}_k) − x^{t+1}_k)/(t σ²)  +  ∇_{x^{t+1}_k} log p̃^{t+1}_k
x^t_k ~ N( x^{t+1}_k + s_k · (…) , σ² )      # then RESAMPLE by twisted weights w_t
```

**Load-bearing equivalence (exactness vs bias):** the paper states that reconstruction guidance / Gaussian-approximation guidance is *literally TDS with one particle*:

> Ho et al.'s inpainting approximation `N(y | x̂_θ(x^t)_M, α)` "coincides exactly with TDS applied to the inpainting task when a single particle is used."
> Using `p(y|x̂_θ(x^t)) ≈ p_θ(y|x^t)` for a general likelihood "again recovers TDS with one particle."

Because non-trivial twisted **weighting functions** `w_t(x^t, x^{t+1})` correct the proposal error, the SMC sampler converges to the true target. Gradient guidance keeps the proposal but throws away the weighting/resampling — so it inherits the proposal's bias with no correction mechanism. TDS "enjoys the benefits of gradient guidance by using it in proposals, while also providing a mechanism to eliminate approximation error by simulating additional particles."

## Asymptotic-exactness claim (the theorem)

> **Theorem 1 (informal).** Let `P_K(x_0) = Σ_k w_k δ_{x^0_k}(x_0) / Σ_k w_k` be the weighted particle measure returned by Algorithm 1 with `K` particles. Under regularity conditions on the twisted proposals and weighting functions, `P_K(x_0)` **converges setwise to `p_θ(x_0 | y)` as `K → ∞`.**

The full statement (Theorem 2) requires: (a) the final twisting function equals the likelihood `p_θ(y|x_0)=p(y|x_0)`; (b) twisting functions and their successive ratios are positive and bounded; (c) bounded gradients of the twisting functions. **Crucially, the guarantee does NOT assume the internal approximations are accurate** — it follows from boundedness of SMC weights (Chopin & Papaspiliopoulos Prop 11.4). This is the precise sense of "practical and asymptotically exact."

Contrast with prior SMC work: **SMC-Diff** (Trippe et al. 2022) is asymptotically accurate only for inpainting *and* only under the (rarely-true) assumption that the learned model exactly matches the forward noising process, and does not use twisting. Langevin/MCMC correction steps share the same unrealistic exactness assumption and "in practice adding such steps can worsen the resulting" samples.

## Particle count — the compute–statistics trade-off (the numbers)

TDS pays cost (i) a constant factor for backprop through `x̂_θ` to form the conditional score, and (ii) **linear in the number of particles `K`**.

- **2-D synthetic (tractable exact conditional).** Mean-estimation MSE decreases at the `O(1/K)` parametric SMC rate (slope −1 in log–log). Applies to smooth-likelihood, inpainting, and inpainting-with-degrees-of-freedom cases.
- **MNIST class-conditional generation.** Classification accuracy of conditional samples rises with `K`; **`K = 64` reaches near-perfect accuracy.** Gradient Guidance (= TDS `K=1`) is *constant in `K`* (in expectation) and is outperformed by TDS/TDS-IS at every fixed `K`. Gradient-guidance samples "have noticeable artifacts, and most of them do not resemble the digit 7; by contrast, TDS produces authentic and correct digits."
- **ImageNet 256×256×3.** TDS with `K = 16` produces qualitatively correct class-conditional samples.
- **Effective sample size.** TDS's ESS trends upward toward `K=64`, vs TDS-IS / IS collapsing to ≈1 and ≈6 — i.e. importance sampling without resampling degenerates, exactly the regime gradient-guidance-as-filtering occupies.

A **twist scale** `γ` (exponentiating the twisting function, analogous to classifier-guidance scale) trades fidelity for sharpness; moderate `γ=2,3` helps small-`K`, excessive `γ=10` distorts.

## Protein motif-scaffolding: TDS vs the conditionally-trained SOTA (RFdiffusion)

A motif `x_0^M` (function-bearing atoms) must be stabilized by a scaffold `x_0^{M⁻}`; the task is to sample `p_θ(x_0^{M⁻} | x_0^M)`. TDS is applied to **FrameDiff**, an SE(3)^N Riemannian backbone diffusion model that is **not trained for scaffolding**. Two degrees of freedom are integrated out by the twisting (so the user need NOT pre-specify motif placement): (i) motif index location (mask `M` averaged over candidate placements) and (ii) motif rotation/translation (center-of-mass-invariant likelihood, averaged over rotations).

**Ablation (self-consistency success on test case `5IUS`):** success rate increases monotonically with `# particles`; **0% success without accounting for the placement/rotation degrees of freedom**, rising with more locations/rotations; moderate twist-scale helps.

**Full benchmark (24 motif-scaffolding problems; Watson/Wang et al. set):** TDS run with **`K = 8`, twist scale = 2, 100 rotations × 1,000 motif locations (100,000 combinations)**, compared to **RFdiffusion** (prior SOTA, same rigid-body representation, but conditionally trained).

> "Overall, TDS (applied to FrameDiff) and RFdiffusion have **comparable performance**; each provides a success rate higher than the other in **11/24 cases**; on two problems both have 0% success. This performance is obtained despite the fact that FrameDiff, unlike RFdiffusion, is **not trained to perform motif scaffolding**. … TDS provid[es] higher success rates on smaller scaffolds."

The split is explained by scaffold length: RFdiffusion's unconditional long backbones are designable more often, and (unlike TDS/FrameDiff) RFdiffusion can also condition on the fixed motif *sequence*. Conclusion: "On protein motif-scaffolding problems **with short scaffolds**, TDS outperforms the current (conditionally trained) state of the art."

## Relevance to the §03 probe (in-flow guidance vs post-hoc filtering)

- TDS unifies guidance and filtering: gradient guidance is the **biased `K=1` limit**; resample-by-twisted-weight (a filtering operation) is what restores asymptotic exactness. So the dichotomy "in-flow gradient ⟂ post-hoc filter" is false at the boundary — the exact method *is* gradient guidance in the proposal plus particle reweighting.
- The exactness is *non-asymptotic-free*: it needs `K` particles and extra compute (linear in `K`, plus backprop). For short scaffolds a tiny `K=8` already matches a conditionally-trained SOTA; gradient guidance alone (`K=1`) cannot, and its error does not shrink with more *samples* drawn independently (only with more *particles* tied by resampling).
- **Limitation:** TDS needs differentiable, strictly-positive likelihoods to use `p̃_θ(y|x^t)=p(y|x̂_θ(x^t))` (inpainting uses an alternative Gaussian twisting). For *non-differentiable* rewards (ProteinMPNN/relaxation), the Feynman–Kac steering line (Hartman 2511.09216) and value/IS variants (Uehara 2502.14944) are the relevant siblings; references condensed.
