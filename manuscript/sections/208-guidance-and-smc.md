## Guidance and sequential Monte Carlo {#sec_guidance}

The full system steers the sampler towards a declared utility in two ways. Guidance moves each trajectory along a preconditioned utility direction, and sequential Monte Carlo (SMC) weights and resamples a population of trajectories. The base model includes neither guidance nor a generation sampler. Panel c of {{REF:fig_modules}} outlines the components. Supplementary Figure S3 shows the guided step (panel a), a two-objective example (panel b), the support condition (panel c) and the effective sample size (panel d).

**Stochastic interpolants and the score.** Steering needs a stochastic sampler and a score. A stochastic interpolant adds a Gaussian bridge term to a deterministic path from a base state $\bar q_0$ to a data state $\bar q_1$:

$$
\bar q_u=\mathcal I(u,\bar q_0,\bar q_1)+\gamma(u)\,\zeta,\qquad \zeta\sim\mathcal N(0,I_D).
$$

Here $\mathcal I$ is the deterministic interpolation, $\gamma(u)$ is the noise width, zero at both ends and positive between them, and $D$ is the dimension of the packed state of {{SEC:sec_state}}. The score of the density $p_u$ is the average hidden noise divided by the width, with its sign reversed:

$$
\nabla_q\log p_u(q)=-\frac{1}{\gamma(u)}\,\mathbb E\!\left[\zeta\mid\bar q_u=q\right],\qquad 0<u<1 .
$$

For any diffusion coefficient $\epsilon(u)\ge0$, adding $\epsilon\,\nabla\log p_u$ to the velocity and injecting noise $\sqrt{2\epsilon}\,\mathrm dW_u$ keeps the same one-time marginals [@albergo2023stochastic]. Velocity and score must belong to the same interpolant. Under independent pairing of base and data states the score follows from the velocity heads, so no score head is trained. The published La-Proteina sampler integrates this equation by the Euler-Maruyama method in 400 steps, with a noise scale of 0.1 for both blocks [@geffner2025laproteina]. The design takes these values as starting settings and registers one bridge-noise profile and one diffusion profile per block, because one scalar does not serve both clocks.

**Clean-endpoint utilities.** A property model needs a nearly finished molecule, and a state in mid-path is far from one. Every utility therefore acts on an estimate of the clean endpoint. For the linear block paths of the base model the estimate adds the rest of the velocity:

$$
\widehat x_1=x_u+[1-t_x(u)]\,v^x_\theta,\qquad
\widehat z_1=z_u+[1-t_z(u)]\,v^z_\theta .
$$

Here $x_u$ and $z_u$ are the coordinate and latent blocks at master-clock progress $u$, $t_x(u)$ and $t_z(u)$ are the schedules of {{SEC:sec_model_clock}}, and $v^x_\theta$, $v^z_\theta$ are the velocity heads. A frozen decoder maps $\widehat q_1=(\widehat x_1,\widehat z_1)$ to soft decoded features $h_\phi(\widehat q_1,c_{\mathrm{gen}})$, and a utility head $\widetilde U_j$ scores them:

$$
U_j=\widetilde U_j\big(h_\phi(\widehat q_1,c_{\mathrm{gen}}),\,c_{\mathrm{guide}}\big).
$$

The condition $c_{\mathrm{gen}}$ is the generation condition, and $c_{\mathrm{guide}}$ names the admitted heads, gains, negative-design panel members, feature weights and trust limits. Each head is trained on such estimates at the corruption times of the generator and takes the time as input, so its gradient exists at intermediate states. The gradient is taken with the denoiser output held fixed, so a step needs no backward pass through the denoiser.

Each head declares an endpoint type, for example a contact prediction, a pose score or a generic polyspecificity response. Scores combine only within one type, unit, assay mapping and target condition. A named off-target needs its own calibrated pair oracle, and without one the term is unavailable. Hard chemical, scaffold and assembly rules stay outside the optimiser as projections or rejections. The pose and polyspecificity heads of Interface-JEPA ({{SEC:sec_jepa_heads}}) are candidate utilities. The guided field adds a preconditioned utility direction to the learned master-time field $f_\theta$:

$$
\frac{\mathrm d\bar q}{\mathrm du}=f_\theta(\bar q,u,c_{\mathrm{gen}})+\kappa(u;c_{\mathrm{guide}})\,G_\phi(\bar q)^{-1}\,\nabla_{\bar q}U .
$$

The gain $\kappa(u)$ and the utility $U$ are dimensionless, larger $U$ is preferred, and $G_\phi$ is the decoder metric defined next.

**Decoder-feature metric and trust region.** Equal latent steps can change the decoded molecule by unequal amounts, so the design measures a step by its effect on decoded features. A soft-token adapter $h_\phi:\mathbb R^D\to\mathbb R^{D_h}$ replaces each designable residue by the probability-weighted mixture of the 20 amino acids and runs the decoder once. For $n_m$ assembled residues it returns $D_h=131\,n_m$ features: per residue 3 for the $C_\alpha$ position, 108 for the other atom means and 20 for the residue probabilities. Let $J_h=\partial h_\phi/\partial\bar q$ be its Jacobian, $W_h$ a symmetric non-negative feature weight matrix set by the steering task, and $\tau_{\mathrm{ridge}}>0$ a ridge. The metric is

$$
G_\phi=J_h^{\top}W_hJ_h+\tau_{\mathrm{ridge}}\,I_D .
$$

A smooth decoder induces the pullback $J_h^{\top}J_h$ as a Riemannian metric on the latent space [@arvanitidis2017latent]. The ridge gives $v^{\top}G_\phi v\ge\tau_{\mathrm{ridge}}\lVert v\rVert^2>0$, so $G_\phi$ is positive definite and the solve $G_\phi d=\nabla U$ is defined.

The cap bounds the guided increment in the local decoder-feature metric. For solver step $h$, gain $\kappa$ and ascent direction $d=G_\phi^{-1}\nabla U$, the guided increment is $\Delta_{\mathrm{guide}}=h\kappa\alpha d$ with

$$
\alpha=\min\!\left(1,\ \frac{\Delta_G}{h\kappa\sqrt{d^{\top}G_\phi d}+\epsilon}\right),
$$

where $\epsilon$ is a small constant. The cap holds the metric norm of the increment at or below the trust radius $\Delta_G$, so the increment stays small in that metric even when the inverse is ill-conditioned. Acceptance additionally uses checks on the hard-decoded candidate, and a failed molecular check rejects the step.

**Several objectives.** A fixed weighted sum can push against a conflicting objective. The multiple-gradient descent algorithm (MGDA) takes the weights from the gradients themselves [@desideri2012multiplegradient; @sener2018multitask]. Guided diffusion samplers have used the same Pareto idea for multi-objective generation [@yao2024proud]. Write each criterion as a scaled loss $\widetilde f_i=(f_i-b_i)/r_i$ with registered baseline $b_i$ and scale $r_i>0$, where a utility enters as its negative. Let $g_i=\nabla\widetilde f_i$ and $a_i=G_\phi^{-1}g_i$. The weights solve a small quadratic programme over the simplex $\Delta_{n_f}$ of $n_f$ non-negative weights that sum to one:

$$
\lambda^\star=\arg\min_{\lambda\in\Delta_{n_f}}\Big\lVert\sum_{i}\lambda_ia_i\Big\rVert_{G_\phi}^{2},\qquad w=\sum_i\lambda^\star_ia_i .
$$

This projects the origin onto the convex hull of the preconditioned gradients in the metric $G_\phi$. For every $i$, $g_i^{\top}w\ge\lVert w\rVert_{G_\phi}^2$, so $-w$ lowers every scaled loss to first order when $w\ne0$, and $w=0$ marks a state that is Pareto-stationary to first order [@desideri2012multiplegradient]. As a check of this property, $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$ give the weights $(0.8,0.2)$ and $w=(0.8,0.4)$, and both inner products equal $\lVert w\rVert^2=0.8$ (Supplementary Figure S3b).

A finite step is accepted when every scaled loss falls by at least $c_{\mathrm A}h\lVert w\rVert_{G_\phi}^2$ for a constant $0<c_{\mathrm A}<1$ (Armijo condition) and $h\lVert w\rVert_{G_\phi}\le\Delta_G$. Backtracking shortens $h$ until both hold. The weights change with the state, so the combined field is a controlled vector field and not the gradient of one potential. Gate F-MN compares min-norm steering with a fixed-weight sum at matched seeds and compute before activation.

### Sequential Monte Carlo {#sec_guidance_smc}

Guidance moves particles without correcting the law that results. SMC runs $N_p$ trajectories together, weights each move by how far the proposal differs from the base process, and resamples when a few weights dominate [@naesseth2019elements]. The design uses SMC for the stochastic profile only, because two deterministic updates are point masses on different states and have no density ratio. The deterministic guided field (the controlled-ODE pushforward) has no correctness proposition.

Choose checkpoints $0=u_0<\dots<u_M=1$. Let $\mathsf K_j$ be the base transition kernel, $\mathsf R_j$ the proposal kernel and $\Psi_j\ge0$ a potential that carries the preference. The target is the base path law re-weighted by the product of the potentials, with normaliser $Z_M$. The twisted construction follows Wu and colleagues [@wu2023practical]. The incremental weight is

$$
\omega_j(q_{j-1},q_j)=\Psi_j(q_{j-1},q_j)\,\frac{\mathrm d\mathsf K_j(q_{j-1},\cdot)}{\mathrm d\mathsf R_j(q_{j-1},\cdot)}(q_j).
$$

The ratio exists when $\mathsf K_j(q,\cdot)$ is absolutely continuous with respect to $\mathsf R_j(q,\cdot)$. Every move the base kernel can make must be open to the proposal, because no finite weight restores missing support (Supplementary Figure S3c).

**First configuration.** The base kernel serves as proposal, so $\omega_j=\Psi_j$ for $j\ge1$, and $\Psi_0\equiv1$. Rewards are evaluated at steps 100, 200, 300 and 400 of 400, so $M=4$. Set $R_0=0$ and use $\Psi_j=\exp\{\beta(R_j-R_{j-1})\}$, where $R_j$ is the interface confidence of the complex-prediction judge ({{SEC:sec_judging}}) at check $j$, computed on the clean-endpoint estimate of the state, and $\beta$ is an inverse temperature. The product telescopes to $\exp\{\beta(R_M-R_0)\}=\exp\{\beta R_M\}$, a tilt by the final reward, as in the Feynman-Kac steering of Proteina-Complexa, whose reward is an interface score from a structure predictor [@didi2026scaling]. The settings are $N_p\in\{8,16,32\}$ and $\beta\in\{0.5,1,2\}$, chosen on a validation set before any evaluation set is read. Guided proposals can be added later, and the support condition is then checked for each configuration. The normaliser $Z_M$ belongs to this fixed, discrete, reduced-noise model.

**Weights and resampling.** Weights are held as logarithms and normalised by a shifted log-sum-exp, which stays finite where the exponentials underflow. Missing support, all log weights equal to $-\infty$ and a NaN or $+\infty$ are failures, whereas finite log weights never abort a run. The effective sample size $\mathrm{ESS}=1/\sum_k(\bar w^{(k)})^2$ lies between 1 and $N_p$ (Supplementary Figure S3d). Resampling is stratified, runs when ESS falls below $N_p/2$ and is skipped at the last step. The ancestor indices, the weights before and after resampling, the ESS and the log normaliser are stored.

**Estimator.** The normaliser is estimated by the product, over the steps, of the mean incremental weight:

$$
\widehat Z_M=\prod_{j=1}^{M}\bar\ell_j,\qquad
\bar\ell_j=\sum_{k=1}^{N_p}\bar w_{j-1}^{(k)}\,\omega_j\big(q_{j-1}^{(a_k)},q_j^{(k)}\big).
$$

Here $\bar w_{j-1}^{(k)}$ is the normalised weight with which particle $k$ enters step $j$, and $a_k$ is its ancestor. The first particles come from the initial law with equal weights. The untwisted configuration has no step-0 factor, because $\Psi_0\equiv1$ and the initial proposal is the initial law. Just after resampling the weights are equal and $\bar\ell_j$ is the plain mean. When resampling is skipped, the carried weights are generally unequal, and replacing them by equal weights can bias the estimate. If some $\bar\ell_j=0$, then $\widehat Z_M=0$. The normalised estimate of an expectation is $\widehat\eta_M(\varphi)=\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$.

A twist $h_j(q)$ is the expected product of the remaining potentials from state $q$ at checkpoint $j$, with $h_M\equiv1$. Keep $\mathsf K_j$ as the reference kernel. For positive functions $h_j$ define $\Psi_0^{h}=h_0$ and $\Psi_j^{h}(q,q')=\Psi_j(q,q')\,h_j(q')/h_{j-1}(q)$. Compute the weights as $\omega_0=h_0\,\mathrm dp_0/\mathrm d\mathsf R_0$ and $\omega_j=\Psi_j^{h}\,\mathrm d\mathsf K_j/\mathrm d\mathsf R_j$, and include the initial factor in $\widehat Z_M=\prod_{j=0}^{M}\bar\ell_j$. For exact backward functions choose the proposal $\mathsf R_j=\mathsf K_j^{h}=\mathsf K_j\Psi_jh_j/h_{j-1}$ and $\mathsf R_0=p_0h_0/Z_M$. Then $\omega_0=Z_M$ and $\omega_j=1$ for $j\ge1$, which gives zero variance (Theorem 4.10 of Supplementary Section S1). Approximate positive twists retain unbiasedness under the stated importance-weighting and resampling assumptions. The first configuration omits twisting.

The statements about this estimator are mathematical results on idealised or finite models, and Supplementary Section S1 gives the assumptions and proofs. Under the support condition, bounded incremental weights and offspring counts whose mean given the past is $N_p\bar w$, $\mathbb E[\widehat Z_M]=Z_M$ for every $N_p\ge1$ and every resampling schedule that depends only on the past, an ESS trigger included. With the exact twist and that initial proposal, $\widehat Z_M=Z_M$ on every realisation, and with an approximate positive twist $\widehat Z_M$ stays unbiased. The logarithm $\log\widehat Z_M$ is biased low by Jensen's inequality, and $\widehat\eta_M$ is a ratio that is biased in general at finite $N_p$. Consistency of the weighted particles is shown for resampling before every step by a multinomial, residual or stratified scheme [@gerber2019negative]. It is not shown for systematic resampling on unordered particles, whose offspring counts are not negatively associated, or for an adaptive schedule. No usable a-priori constant for a bias of order $1/N_p$ is available, the controlled-ODE pushforward has no correctness proposition, and no single guarantee composes the SMC bias with head calibration and specificity control.

**Replicates and diagnostics.** Because no a-priori error constant is available, the design runs $R\ge32$ independent replicates from independent seeds and reports their mean, the empirical standard error and a 95 percent percentile interval. The floor of 32 is a setting of the design. When the estimator is biased, a percentile interval over replicates does not certify coverage of the true value. ESS is a diagnostic that reads the weights only [@elvira2022rethinking], and it equals $N_p$ right after resampling even when every particle descends from one ancestor, so the stored ancestor indices are inspected too.