# Latent Space Oddity: on the Curvature of Deep Generative Models (Arvanitidis, Hansen & Hauberg)

## Relevance to the Omniverso metric

The corpus deploys a decoder-pullback metric $G_\phi$ as a load-bearing object across steering ([[engine/00 Mathematical Foundations]] §11, [[engine/01 Generative Substrate]] §2.6), the maturation drift penalty, and the coverage-support gate ($d_{\mathcal M}\to n_{\mathrm{eff}}$ in [[engine/07 Cross-Reactivity Coverage-Gap Instrument]] §3.4). This is the paper that licenses the *metric*, and the full text is needed because it fixes exactly which parts of the deployed form the paper supplies and which are Omniverso's own.

## Scope of the paper

Verbatim abstract:

> "Deep generative models provide a systematic way to learn nonlinear data distributions through a set of latent variables and a nonlinear 'generator' function that maps latent points into the input space. The nonlinearity of the generator implies that the latent space gives a distorted view of the input space. Under mild conditions, we show that this distortion can be characterized by a **stochastic Riemannian metric**, and we demonstrate that distances and interpolants are significantly improved under this metric. This in turn improves probability distributions, sampling algorithms and clustering in the latent space. Our geometric analysis further reveals that **current generators provide poor variance estimates** and we propose a new generator architecture with vastly improved variance estimates."

The abstract contains two linked results: a geometric characterization of decoder distortion and an analysis of the variance functions on which the stochastic geometry depends.

## The deterministic pullback (§3)

For a smooth generator $f:\mathcal Z\to\mathcal X$ and a latent curve $\gamma_t$, curve length is measured in the input space by mapping through $f$ (Eq. 4), and the resulting local norm is, verbatim Eq. 5,

$$
\lVert J_\gamma\dot\gamma\rVert=\sqrt{(J_\gamma\dot\gamma)^\top(J_\gamma\dot\gamma)}=\sqrt{\dot\gamma^\top(J_\gamma^\top J_\gamma)\dot\gamma}=\sqrt{\dot\gamma^\top \mathbf M_\gamma\dot\gamma},
\qquad
J_{\gamma_t}=\left.\frac{\partial f}{\partial z}\right|_{z=\gamma_t}.
$$

The paper states of this object: "Here, $\mathbf M_\gamma = J_\gamma^\top J_\gamma$ is a symmetric positive definite matrix, which acts akin to a local Mahalanobis distance measure." **Definition 1**: "A Riemannian metric $\mathbf M:\mathcal Z\to\mathbb R^{d\times d}$ is a smooth function that assigns a symmetric positive definite matrix to any point in $\mathcal Z$", and "if the generator function $f$ is sufficiently smooth, then $\mathbf M_\gamma$ in Eq. 5 is a Riemannian metric". Shortest curves (Eq. 6) satisfy the geodesic ODE system Eq. 7/8, solved numerically; Appendix A derives it and the Christoffel symbols.

For Omniverso, this result supports the unweighted Gram matrix of a smooth decoder Jacobian as a Riemannian metric on latent space. Task weighting of the ambient metric and ridge regularization are project extensions discussed below.

## The stochastic decoder — Theorem 1 (§4)

For the VAE-type stochastic generator $f(z)=\mu(z)+\sigma(z)\odot\epsilon$, $\epsilon\sim\mathcal N(0,I_D)$ (Eq. 9), the naive metric $\mathbf M_z=J_z^\top J_z$ is itself stochastic. Verbatim:

> "**Theorem 1.** If the stochastic generator in Eq. 9 has mean and variance functions that are at least twice differentiable, then the expected metric equals
> $$\bar{\mathbf M}_z=\mathbb E_{p(\epsilon)}[\mathbf M_z]=\left(J^{(\mu)}_z\right)^\top\!\left(J^{(\mu)}_z\right)+\left(J^{(\sigma)}_z\right)^\top\!\left(J^{(\sigma)}_z\right),$$
> where $J^{(\mu)}_z$ and $J^{(\sigma)}_z$ are the Jacobian matrices of $\mu(\cdot)$ and $\sigma(\cdot)$."

Proof in Appendix B. **Remark 1** notes the Jacobians must be smooth for Definition 1 to hold, "easily ensured with activation functions … that are $C^2$ differentiable, e.g. $\tanh(\cdot)$, $\mathrm{sigmoid}(\cdot)$, and $\mathrm{softplus}(\cdot)$."

The expected metric has **two additive terms**, and the paper reads them as such: "the two terms capture the distortion of the mean and the variance functions respectively."

**Theorem 2 (attributed in the paper to Tosi et al. 2014):** "The variance of the metric under the $L_2$ measure vanishes when the data dimension goes to infinity, i.e. $\lim_{D\to\infty}\mathrm{Var}(\mathbf M_z)=0$." The paper's use of it: "Theorem 2 suggests that the (deterministic) expected metric $\bar{\mathbf M}_z$ is a good approximation to the underlying stochastic metric when the data dimension is large." This is what licenses treating a decoder-pullback metric as deterministic at all.

## Off-manifold behavior and the variance model (§4.1, §5)

The variance term $\big(J^{(\sigma)}\big)^\top J^{(\sigma)}$ carries the growth of the pullback metric away from observed data and can therefore discourage off-support motion. Section 4.1 explains why a standard decoder variance head does not reliably supply this behavior. Verbatim:

> "In practice, the neural net used to represent the variance function is only trained in regions where data is available, which implies that variance estimates are extrapolated to regions with no data. As neural nets tend to extrapolate poorly, **practical variance estimates tend to be arbitrarily poor in regions without data**."

and, on the ubiquitous alternative:

> "An informal survey of publicly available VAE implementations also reveals that it is common to **enforce a constant unit variance everywhere**; this is further disheartening."

The paper's remedy is architectural: model the *precision* with an RBF network that extrapolates to zero, $\beta_\psi(z)=Wv(z)+\zeta$ with $v_k(z)=\exp(-\lambda_k\lVert z-c_k\rVert_2^2)$, $W>0$, $\zeta\to0$ (Eq. 11), bandwidths set from k-means cluster scatter with a curvature hyper-parameter $a$ (Eq. 12), "This at least ensures that variances are large in regions without data." Only then does §5 obtain the containment behaviour: "the variance term in the Riemannian metric creates a 'wall' around the data, which the random walk will only rarely cross. These 'walls' also force shortest paths to follow the data."

The off-manifold-repulsion claim therefore applies to a decoder whose variance function follows the construction in §4.1. For a unit-variance Gaussian decoder head, $J^{(\sigma)}\equiv0$ and the second term of Theorem 1 vanishes identically. The remaining mean-Jacobian pullback is a valid Riemannian metric under Definition 1, while its magnitude has no variance-driven growth away from the data support.

## Scope and qualifications

Theorem 1 and Eq. 5 pull back the Euclidean metric of the data space. Omniverso's weighted form $J^\top WJ$ with $W\neq I$ is a project-defined extension. The same applies to the ridge term $+\tau I$. The paper's positive constant $\zeta\to0$ appears inside the precision network in Eq. 11 to prevent division by zero; it has a different mathematical role. The paper does not analyze conditioning of $\mathbf M_z^{-1}$ or a metric trust region.

The paper uses the metric for lengths, geodesics, distances, random walks, clustering and a LAND mixture model. Appendix Algorithm 1 draws random-walk steps as $UL^{-1/2}\epsilon$ from the eigendecomposition of $\mathbf M(z)$. Preconditioning the gradient of a separately learned utility lies outside this construction and has no guarantee from this source.

The geometry measures the generator's decoded displacement. The paper does not connect geodesic length to a physical, chemical or functional quantity. Its geodesics require a boundary-value ODE solve using Eq. 7/8 and `bvp5c`; Omniverso's shortest-path-over-encoded-neighbours approximation is a separate numerical construction. The experiments use two-dimensional latent VAEs on synthetic data, MNIST-scale image sets and convolutional VAEs, without evaluation on high-dimensional structured scientific outputs.

## Citation guidance

Eq. 5 with Definition 1 supports the claim that a smooth decoder induces a Riemannian metric equal to the Gram matrix of its Jacobian. Theorem 1 (§4) gives the expected stochastic-decoder metric as the sum of mean-Jacobian and variance-Jacobian pullbacks. Theorem 2, attributed in the paper to Tosi et al. (2014), gives the vanishing metric variance in high output dimension used to justify a deterministic expected metric.

Section 4.1 records that a standard softplus variance head extrapolates poorly away from observed data and that a unit-variance decoder removes the variance term. The off-support “wall” in §5 is therefore tied to the proposed RBF precision network. Omniverso owns the additional task weighting $W$, ridge $\tau I$, external-utility preconditioning and graph-based distance approximation.
