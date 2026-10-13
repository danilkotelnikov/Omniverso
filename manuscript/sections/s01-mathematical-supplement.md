## Mathematical supplement {#sec_s1}

This supplement holds the proofs and derivations behind the Methods. The results concern mathematical objects: flows, densities, particle systems, transport plans, metrics and decision rules. None of them says that a designed molecule binds, that a model is accurate, or that one model is better than another.

A result marked cited is a theorem from the literature, used as stated. A proof marked sketch gives the idea and the key step. Results are numbered by section, so that Theorem 4.3 is the third numbered result of Section S1.4. Sections S1.2 to S1.9 cover geometry, scores and flow likelihood, transport and particle limits, decision statistics, the representation floor, the decoder metric, numerical error budgets and sensitivity. {{SEC:sec_s1_status}} states which results are proved in full and which are cited. Worked examples are numerical illustrations of the statement beside them, computed from the stated formulas.

### Notation and conventions {#sec_s1_notation}

The symbols follow the notation of the Methods. {{REF:tab_s01_notation}} lists the symbols that the proofs use and the section where each is used. A few glyphs have a different local meaning in different sections, as the table notes.

| Symbol | Meaning | Section |
|---|---|---|
| $n_e$, $d_x$, $D$ | Transported residue count; coordinate dimension; dimension of the packed state, $D=d_x+8n_e$ | S1.2, S1.3 |
| $q\in\mathbb{R}^D$ | Dimensionless intrinsic state | S1.2 to S1.8 |
| $u\in[0,1]$, $f_u$, $\psi_u$, $p_u$ | Master clock; field; its flow; density of the state at clock $u$ | S1.2, S1.3 |
| $T=(R,\mathbf{t})$ | Rigid motion with rotation $R$ and shift $\mathbf{t}$ (this glyph is used only in S1.2) | S1.2 |
| $(R_c,\mathbf{a}_c)$, $(A_g,\mathbf{o}_g)$ | Context frame; chart matrix and offset of coordinate profile $g$ | S1.2 |
| $\Xi(u)$, $\zeta$, $\gamma(u)$ | Diffusion matrix of an SDE; Gaussian noise vector; width of a noise bridge | S1.3 |
| $\xi_{\mathrm{H}}$ | Hutchinson probe vector | S1.3 |
| $\Gamma$, $C$, $\mu_R$, $\mu_E$, $\rho_{\mathrm{OT}}$, $\varepsilon_{\mathrm{OT}}$ | Contact plan; cost; reference masses; marginal and entropic weights | S1.4 |
| $M$, $\mathsf{K}_j$, $\mathsf{R}_j$, $\Psi_j$, $\omega_j$, $N_{\mathrm{p}}$ | Horizon; reference kernel; proposal kernel; potential; incremental weight; particle count | S1.4 |
| $h_j$ | Backward information function (this glyph also names the decoder feature map $h_\phi$ in S1.7) | S1.4 |
| $\widetilde{w}_{j}^{(k)}$, $\bar{w}_{j}^{(k)}$, $\bar\ell_j$, $\widehat{Z}_M$ | Carried weight; normalised weight; step factor; estimate of the normalising constant $Z_M$ | S1.4 |
| $\widetilde f_i$, $g_i$, $a_i$, $w$, $n_f$ | Scaled loss; its gradient; preconditioned gradient; common direction; number of losses | S1.7 |
| $G_\phi$, $h_\phi$, $J_h$, $W_h$, $\tau_{\mathrm{ridge}}$, $\Delta$ | Decoder metric; feature map; its Jacobian; feature weights; ridge; trust radius (written $\Delta_G$ in the Methods) | S1.7 |
| $\eta$, $\pi_j$, $\nu_j$ | Entropic parameter; reference and alternative weights of plausible worlds | S1.5 |
| $\mathcal{F}_t$, $e_t$, $E_t$ | Filtration; evidence factor; accumulated evidence | S1.5 |
| $\vartheta$, $\mathcal{O}$ | Parameter vector of the sensitivity analysis; map from parameters to observables | S1.9 |

::: {custom-style="Table Caption"}
{{TAB:tab_s01_notation}} Symbols of the mathematical supplement.
:::

Norms are Euclidean unless a subscript names another. For a symmetric positive definite matrix $G$, $\|v\|_G^2=v^\top G v$. The expression $x_+$ means $\max(x,0)$. The generalised relative entropy of nonnegative vectors $u$ and $v$ of equal length is
$$
\operatorname{KL}(u\mid v)=\sum_i\left[u_i\log\frac{u_i}{v_i}-u_i+v_i\right],
$$
with the conventions $0\log 0=0$, $0\log(0/0)=0$, and $+\infty$ for a positive $u_i$ against $v_i=0$. It is nonnegative, convex in both arguments, and zero exactly when $u=v$. The last two terms make it meaningful when the total masses differ. For probability vectors it is the ordinary relative entropy.

### Geometry and gauges {#sec_s1_geometry}

This section shows that a flow with a symmetric field produces symmetric samples (Theorem 2.1). The shift is removed by a linear change of coordinates whose choice alters no density or divergence (Theorem 2.3, Proposition 2.8). A frame attached to the antigen keeps the pose of the antibody relative to the antigen in the state (Proposition 2.4). Removing rotations as well creates points at which the geometry breaks down (Proposition 2.6).

The base-model code subtracts the mean of the present atoms of each complex from the coordinates in ångströms and then multiplies them by 0.1, so that the encoder input and the flow targets are in nanometres. It stores coordinates in the padded ambient layout and computes no density, score or divergence. The charts below define the space on which densities are evaluated, and they are needed wherever a density or a divergence is computed. The anchored chart belongs to the antigen-conditioned system.

Let $\mathbf{x}=(\mathbf{x}_1,\dots,\mathbf{x}_n)\in(\mathbb{R}^3)^n$ hold the $\mathrm{C}\alpha$ coordinates of $n=n_e\ge 3$ transported residues. A rigid motion $T=(R,\mathbf{t})$ with $R\in\mathrm{SO}(3)$ and $\mathbf{t}\in\mathbb{R}^3$ acts on every point by the same rule:
$$
T\cdot\mathbf{x}=(R\mathbf{x}_1+\mathbf{t},\dots,R\mathbf{x}_n+\mathbf{t}).
$$
Distances, bond angles and signed volumes do not change under this action. A reflection keeps distances but reverses the sign of a signed volume, and so turns L-amino acids into D-amino acids. The symmetry group is therefore $\mathrm{SE}(3)=\mathrm{SO}(3)\ltimes\mathbb{R}^3$ and does not include reflections. A velocity is a difference of positions, so a shift does not change it and a rotation turns it by $R$. Write $\rho_T\mathbf{v}=(R\mathbf{v}_1,\dots,R\mathbf{v}_n)$ for the induced action on velocities. This is an orthogonal map.

A field $f_u(\mathbf{x},c)$ that depends on a condition $c$ (the antigen coordinates, for instance) is called equivariant if
$$
f_u(T\cdot\mathbf{x},T\cdot c)=\rho_T f_u(\mathbf{x},c)
$$
for all states, clocks $u$ and rigid motions. A scalar $U$ is called invariant if $U(T\cdot\mathbf{x},T\cdot c)=U(\mathbf{x},c)$.

**Theorem 2.1 (equivariance of the flow).** Fix a condition $c$. Let $f_u(\mathbf{x},c)$ be continuous in $u\in[0,1]$, uniformly Lipschitz in $\mathbf{x}$, and equivariant. Let $\psi_{u,c}(\mathbf{x}_0)$ be the solution of $\tfrac{\mathrm{d}}{\mathrm{d}u}\psi_{u,c}(\mathbf{x}_0)=f_u(\psi_{u,c}(\mathbf{x}_0),c)$ with $\psi_{0,c}(\mathbf{x}_0)=\mathbf{x}_0$. Then for every rigid motion $T$,
$$
\psi_{u,T\cdot c}(T\cdot\mathbf{x}_0)=T\cdot\psi_{u,c}(\mathbf{x}_0).
$$
If in addition the base law satisfies $p_0(\cdot\mid T\cdot c)=T_\#p_0(\cdot\mid c)$, then the endpoint laws satisfy $p_1(\cdot\mid T\cdot c)=T_\#p_1(\cdot\mid c)$.

*Proof.* Put $\mathbf{y}(u)=T\cdot\psi_{u,c}(\mathbf{x}_0)$. The action is affine, so $\dot{\mathbf{y}}=R\dot\psi=\rho_T f_u(\psi_{u,c}(\mathbf{x}_0),c)$. Equivariance with the state $\psi_{u,c}(\mathbf{x}_0)$ gives $\rho_T f_u(\psi_{u,c}(\mathbf{x}_0),c)=f_u(\mathbf{y}(u),T\cdot c)$. Also $\mathbf{y}(0)=T\cdot\mathbf{x}_0$. So $\mathbf{y}$ solves the equation with condition $T\cdot c$ and start $T\cdot\mathbf{x}_0$. The Lipschitz condition gives uniqueness (Picard–Lindelöf), hence $\mathbf{y}(u)=\psi_{u,T\cdot c}(T\cdot\mathbf{x}_0)$. For the laws, $p_1(\cdot\mid T\cdot c)=(\psi_{1,T\cdot c})_\#T_\#p_0(\cdot\mid c)=(\psi_{1,T\cdot c}\circ T)_\#p_0(\cdot\mid c)=(T\circ\psi_{1,c})_\#p_0(\cdot\mid c)=T_\#p_1(\cdot\mid c)$. ∎

The theorem concerns a field that is equivariant by assumption.

**Lemma 2.2 (centring projector).** Let $P_n=I_n-\mathbf{1}\mathbf{1}^\top/n$. Then $P_n=P_n^\top=P_n^2$, $P_n\mathbf{1}=0$ and $\operatorname{rank}P_n=n-1$. The matrix $P=P_n\otimes I_3$ is the orthogonal projector onto $\mathcal{X}_n=\{\mathbf{x}:\sum_i\mathbf{x}_i=0\}$.

*Proof.* Since $\mathbf{1}^\top\mathbf{1}=n$, $(\mathbf{1}\mathbf{1}^\top/n)^2=\mathbf{1}\mathbf{1}^\top/n$, which gives symmetry and idempotence. The null space of $P_n$ is spanned by $\mathbf{1}$ and its range is $\mathbf{1}^\perp$. Tensoring with $I_3$ applies the same projection to each of the three coordinate columns. ∎

**Theorem 2.3 (translation-free chart).** Let the columns of $B\in\mathbb{R}^{n\times(n-1)}$ be an orthonormal basis of $\mathbf{1}^\perp$ and put $A=B^\top\otimes I_3$. Then $A$ maps $\mathcal{X}_n$ isometrically onto $\mathbb{R}^{3n-3}$ with inverse $A^\top$, and every $\mathbf{x}\in(\mathbb{R}^3)^n$ splits uniquely as
$$
\mathbf{x}=A^\top A\mathbf{x}+\mathbf{1}\otimes\bar{\mathbf{x}},\qquad\bar{\mathbf{x}}=\frac1n\sum_i\mathbf{x}_i.
$$
If $\widetilde{B}$ is another orthonormal basis, then $\widetilde{A}=QA$ for an orthogonal $Q\in\mathrm{O}(3n-3)$, and a density $p_A$ in the $A$ chart becomes $p_{\widetilde{A}}(\widetilde{q})=p_A(Q^\top\widetilde q)$, with no log-determinant term.

*Proof.* The basis identities are $B^\top B=I_{n-1}$ and $BB^\top=P_n$. They give $AA^\top=I_{3n-3}$ and $A^\top A=P$. For centred $\mathbf{x}$, $P\mathbf{x}=\mathbf{x}$, so $\|A\mathbf{x}\|^2=\mathbf{x}^\top P\mathbf{x}=\|\mathbf{x}\|^2$ and $A^\top A\mathbf{x}=\mathbf{x}$. For any $q$, $A^\top q$ is centred and $A(A^\top q)=q$, so $A$ is a bijection. Further, $P\mathbf{x}=\mathbf{x}-\mathbf{1}\otimes\bar{\mathbf{x}}$ gives the splitting, and its two summands are orthogonal. Two bases span the same space, so $\widetilde{B}=BQ_0$ with $Q_0$ orthogonal, and $Q=Q_0^\top\otimes I_3$ is orthogonal. A change of variables by an orthogonal map has Jacobian determinant of absolute value 1. ∎

For $n_e=130$ transported residues the latent block has $8n_e=1{,}040$ numbers. The translation-free chart then has $3\cdot129=387$ coordinate numbers and $D=1{,}427$. The context-anchored chart below keeps the relative shift, has 390 coordinate numbers, and $D=1{,}430$. In general $D=11n_e-3$ for the free chart and $D=11n_e$ for the anchored chart.

A Gaussian vector $\ell_0A^\top\xi$ with $\xi\sim\mathcal{N}(0,I_{3n-3})$ has ambient covariance $\ell_0^2P$. This matrix is singular in $\mathbb{R}^{3n}$, so the density of such a vector exists only on the centred subspace. Any density in this supplement is therefore evaluated in the declared chart and not in the ambient space.

**Proposition 2.4 (anchored coordinates).** Let the condition fix an origin $\mathbf{a}_c\in\mathbb{R}^3$ and a rotation $R_c\in\mathrm{SO}(3)$, and define $\mathbf{y}_i=R_c^\top(\mathbf{x}_i-\mathbf{a}_c)$. A rigid motion $T=(R,\mathbf{t})$ acts on the frame by $\mathbf{a}_{T\cdot c}=R\mathbf{a}_c+\mathbf{t}$ and $R_{T\cdot c}=RR_c$. Then $\mathbf{y}_i(T\cdot\mathbf{x},T\cdot c)=\mathbf{y}_i(\mathbf{x},c)$, and the map $\mathbf{x}\mapsto\mathbf{y}$ keeps all $3n$ numbers of the antibody.

*Proof.* Substitute: $(RR_c)^\top\big((R\mathbf{x}_i+\mathbf{t})-(R\mathbf{a}_c+\mathbf{t})\big)=R_c^\top R^\top R(\mathbf{x}_i-\mathbf{a}_c)=\mathbf{y}_i(\mathbf{x},c)$. The map is affine and invertible, with inverse $\mathbf{x}_i=\mathbf{a}_c+R_c\mathbf{y}_i$. ∎

**Proposition 2.5 (error in an estimated frame).** For rotations $R,\widehat{R}$ and origins $\mathbf{a},\widehat{\mathbf{a}}$,
$$
\|\widehat{R}^\top(\mathbf{x}-\widehat{\mathbf{a}})-R^\top(\mathbf{x}-\mathbf{a})\|\le\|\widehat{R}-R\|_2\,\|\mathbf{x}-\mathbf{a}\|+\|\widehat{\mathbf{a}}-\mathbf{a}\|.
$$
To first order, with $\widehat{R}=R\exp([\delta\boldsymbol\omega]_\times)$ and $\widehat{\mathbf{a}}=\mathbf{a}+\delta\mathbf{a}$, the anchored coordinates change by $\delta\mathbf{y}=-[\delta\boldsymbol\omega]_\times\mathbf{y}-R^\top\delta\mathbf{a}$.

*Proof.* Write the difference as $\widehat{R}^\top\big((\mathbf{x}-\widehat{\mathbf{a}})-(\mathbf{x}-\mathbf{a})\big)+(\widehat{R}-R)^\top(\mathbf{x}-\mathbf{a})$ and use $\|\widehat{R}\|_2=1$. For the expansion, $\widehat{R}^\top(\mathbf{x}-\widehat{\mathbf{a}})=\exp(-[\delta\boldsymbol\omega]_\times)R^\top(\mathbf{x}-\mathbf{a}-\delta\mathbf{a})$, and $\exp(-[\delta\boldsymbol\omega]_\times)=I-[\delta\boldsymbol\omega]_\times+O(\|\delta\boldsymbol\omega\|^2)$. ∎

A rotation error of the frame therefore grows with the distance from the origin, and a shift error moves every point equally.

The flow of the Methods works in the flat charts above, and shape space is used only to compare conformations.

**Proposition 2.6 (orbit tangent, inertia tensor and horizontal projector).** For $\boldsymbol\omega\in\mathbb{R}^3$ let $(K_{\mathbf{x}}\boldsymbol\omega)_i=\boldsymbol\omega\times\mathbf{x}_i$. This map spans the vertical space, the tangent space of the rotation orbit through $\mathbf{x}$. Let $I_{\mathbf{x}}=\sum_i(\|\mathbf{x}_i\|^2I_3-\mathbf{x}_i\mathbf{x}_i^\top)$. Then:

1. The adjoint of $K_{\mathbf{x}}$ is $K_{\mathbf{x}}^\ast\mathbf{v}=\sum_i\mathbf{x}_i\times\mathbf{v}_i$ (the angular momentum) and $K_{\mathbf{x}}^\ast K_{\mathbf{x}}=I_{\mathbf{x}}$.
2. $\boldsymbol\omega^\top I_{\mathbf{x}}\boldsymbol\omega=\sum_i\|\boldsymbol\omega\times\mathbf{x}_i\|^2$. Hence $I_{\mathbf{x}}\succeq0$, and $I_{\mathbf{x}}$ is singular exactly when some nonzero axis is parallel to every nonzero $\mathbf{x}_i$. For a centred configuration this means that all points lie on one line through the origin.
3. If $I_{\mathbf{x}}\succ0$, the map $P^{\mathrm{H}}_{\mathbf{x}}=I-K_{\mathbf{x}}I_{\mathbf{x}}^{-1}K_{\mathbf{x}}^\ast$ is the orthogonal projector onto the horizontal space, the set of velocities with zero angular momentum. It satisfies $P^{\mathrm{H}}_{R\mathbf{x}}(R\mathbf{v})=R\,P^{\mathrm{H}}_{\mathbf{x}}\mathbf{v}$.
4. If the right-hand side $\mathbf{b}$ of $I_{\mathbf{x}}\boldsymbol\omega=\mathbf{b}$ is perturbed by $\delta\mathbf{b}$, the solution changes by at most $\|\delta\mathbf{b}\|/\lambda_{\min}(I_{\mathbf{x}})$.

*Proof.* (1) The scalar triple product gives $\langle K_{\mathbf{x}}\boldsymbol\omega,\mathbf{v}\rangle=\sum_i(\boldsymbol\omega\times\mathbf{x}_i)^\top\mathbf{v}_i=\boldsymbol\omega^\top\sum_i\mathbf{x}_i\times\mathbf{v}_i$. Also $\mathbf{x}\times(\boldsymbol\omega\times\mathbf{x})=(\|\mathbf{x}\|^2I-\mathbf{x}\mathbf{x}^\top)\boldsymbol\omega$, and summing over $i$ gives $K_{\mathbf{x}}^\ast K_{\mathbf{x}}=I_{\mathbf{x}}$. (2) The quadratic form is $\|K_{\mathbf{x}}\boldsymbol\omega\|^2$, which vanishes exactly when every $\boldsymbol\omega\times\mathbf{x}_i=0$. (3) When $I_{\mathbf{x}}=K_{\mathbf{x}}^\ast K_{\mathbf{x}}$ is invertible, $K_{\mathbf{x}}I_{\mathbf{x}}^{-1}K_{\mathbf{x}}^\ast$ is the orthogonal projector onto $\operatorname{range}K_{\mathbf{x}}$. Therefore $K_{\mathbf{x}}^\ast P^{\mathrm{H}}_{\mathbf{x}}\mathbf{v}=0$, the removed part lies in the vertical space, and the two parts are orthogonal. Cross products obey $(R\mathbf{x})\times(R\mathbf{v})=R(\mathbf{x}\times\mathbf{v})$ and $I_{R\mathbf{x}}=RI_{\mathbf{x}}R^\top$, which gives equivariance. (4) The two solutions differ by $I_{\mathbf{x}}^{-1}\delta\mathbf{b}$, and $\|I_{\mathbf{x}}^{-1}\|_2=1/\lambda_{\min}(I_{\mathbf{x}})$. ∎

By item 2, the orbit through a collinear configuration has dimension two and not three, which is why the quotient by rotations is not a smooth manifold there, and by item 4 the horizontal solve becomes unstable as $\lambda_{\min}(I_{\mathbf{x}})\to0$.

Rotations themselves are handled by the matrix exponential. For $\Omega^\top=-\Omega$ and $R\in\mathrm{SO}(3)$ the update $R^+=R\exp(h\Omega)$ stays in $\mathrm{SO}(3)$ for every real $h$, because $\exp(h\Omega)^\top=\exp(h\Omega)^{-1}$ and $\det\exp(h\Omega)=\exp(h\operatorname{tr}\Omega)=1$. By Rodrigues' formula, $\exp([\boldsymbol\omega]_\times)=I+\frac{\sin\theta}{\theta}[\boldsymbol\omega]_\times+\frac{1-\cos\theta}{\theta^2}[\boldsymbol\omega]_\times^2$ with $\theta=\|\boldsymbol\omega\|$. At $\theta=\pi$ the sine term vanishes, so a half-turn about $\mathbf{n}$ and about $-\mathbf{n}$ coincide. The logarithm of a half-turn is therefore two-valued, and a velocity target built from it is discontinuous. The flow of the Methods transports $\mathrm{C}\alpha$ coordinates in Euclidean charts and decodes local frames afterwards, so it never uses a logarithm of a rotation.

**Lemma 2.7 (gradients of invariant objects).** Let $\rho$ be an orthogonal representation acting on a chart and let $U(\rho_Tq,T\cdot c)=U(q,c)$. Then $\nabla_qU(\rho_Tq,T\cdot c)=\rho_T\nabla_qU(q,c)$. In particular, if a density $p(\cdot\mid c)$ is invariant, with $p(\rho_Tq\mid T\cdot c)=p(q\mid c)$ and a volume that rigid motions preserve, its score $\nabla_q\log p$ is equivariant. If $G(\rho_Tq,T\cdot c)=\rho_TG(q,c)\rho_T^\top$, then $G^{-1}\nabla U$ is equivariant.

*Proof.* For every perturbation $\mathbf{h}$, invariance gives $\nabla U(\rho_Tq,T\cdot c)^\top\rho_T\mathbf{h}=\nabla U(q,c)^\top\mathbf{h}$. Hence $\rho_T^\top\nabla U(\rho_Tq,T\cdot c)=\nabla U(q,c)$, and multiplication by $\rho_T$ gives the claim. The statement for $\log p$ follows because $|\det R|=1$ keeps the volume, and the statement for $G^{-1}\nabla U$ because $(\rho_TG\rho_T^\top)^{-1}=\rho_TG^{-1}\rho_T^\top$. ∎

**Proposition 2.8 (divergence under a change of chart).** Let $Q\in\mathrm{O}(d)$, $\mathbf{y}=Q\mathbf{x}$ and $\widetilde f(\mathbf{y})=Qf(Q^\top\mathbf{y})$. Then $\operatorname{div}_{\mathbf{y}}\widetilde f(\mathbf{y})=\operatorname{div}_{\mathbf{x}}f(\mathbf{x})$. Consequently the rate $\tfrac{\mathrm{d}}{\mathrm{d}u}\log p_u$ along a flow and the integrated log-likelihood of Theorem 3.7 do not depend on the orthonormal basis $B$ chosen in Theorem 2.3.

*Proof.* The Jacobian of $\widetilde f$ is $QD f\,Q^\top$, and the trace is invariant under cyclic permutation: $\operatorname{tr}(QDfQ^\top)=\operatorname{tr}(Df)$. ∎

### Scores, diffusion reversal and flow likelihood {#sec_s1_scores}

This section shows that the regression target of the flow loss is the conditional mean of the velocity (Theorem 3.2), also with independent block times (Corollary 3.3). It derives the score (Proposition 3.4) and links stochastic and deterministic samplers (Theorems 3.5 and 3.6). It gives the density of a generated sample with the errors of its numerical evaluation (Theorem 3.7, Propositions 3.8 and 3.9). {{REF:figS_density}} gives worked examples of the noise bridge, the score and density tracking.

Theorem 3.2 and Corollary 3.3 are the basis of the flow loss of the base model: the code draws independent uniform times for the coordinate block and the latent block and regresses the velocity heads on the difference of data and noise. The results after Corollary 3.3 support guidance, sampling with a score and likelihood evaluation, which the base-model code does not contain.

**Lemma 3.1 (conditional-mean projection).** Let $Y$ be square-integrable, let $X$ be any random element, and let $h(X)$ be square-integrable. Then
$$
\mathbb{E}\|Y-h(X)\|^2=\mathbb{E}\|Y-\mathbb{E}(Y\mid X)\|^2+\mathbb{E}\|\mathbb{E}(Y\mid X)-h(X)\|^2 .
$$
Hence the conditional mean is the almost surely unique minimiser.

*Proof.* Put $m=\mathbb{E}(Y\mid X)$ and write $Y-h=(Y-m)+(m-h)$. The cross term has expectation $\mathbb{E}\big[\mathbb{E}(Y-m\mid X)^\top(m-h)\big]=0$. ∎

**Theorem 3.2 (flow-matching target).** Let $q_1\sim p_{\mathrm{data}}(\cdot\mid c)$ and let $q_u$ be drawn from a conditional path $p_u(\cdot\mid q_1,c)$ with conditional velocity $b_u(q\mid q_1,c)$. Put $B=b_u(q_u\mid q_1,c)$ and assume that $(q_u,B)$ is square-integrable. Then:

1. The minimiser over measurable fields $v$ of $\mathbb{E}\|v(q_u,u,c)-B\|^2$ is $b_u(q,c)=\mathbb{E}[B\mid q_u=q]$. The conditional loss $\mathcal{L}_{\mathrm{CFM}}(\theta)$ equals the marginal loss $\mathcal{L}_{\mathrm{FM}}(\theta)=\mathbb{E}\|v_\theta-b_u(q_u,c)\|^2$ plus a constant that does not depend on $\theta$. Hence the two losses have the same gradient.
2. If every conditional path satisfies the continuity equation with velocity $b_u(\cdot\mid q_1,c)$ in weak form, then the marginal path $p_u(q\mid c)=\int p_u(q\mid q_1,c)\,p_{\mathrm{data}}(q_1\mid c)\,\mathrm{d}q_1$ satisfies the continuity equation with the field $b_u(q,c)$.

*Proof.* (1) Apply Lemma 3.1 with $Y=B$ and $X=q_u$ (at fixed $u$ and $c$). The second term, $\mathbb{E}\|m-B\|^2$, does not depend on $v$. For $v=v_\theta$ it is the constant in the claim, and the first term is $\mathcal{L}_{\mathrm{FM}}$. (2) For a smooth compactly supported test function $\varphi$, the weak form for the conditional paths gives $\tfrac{\mathrm{d}}{\mathrm{d}u}\mathbb{E}\varphi(q_u)=\mathbb{E}[\nabla\varphi(q_u)^\top B]=\mathbb{E}[\nabla\varphi(q_u)^\top m(q_u)]$ by the tower property. This is the weak continuity equation for the marginal path with velocity $m$. Differentiation under the expectation needs the stated integrability and a dominating function for the derivative. ∎

**Corollary 3.3 (independent block times and the master clock).** Let the state have blocks $b\in\{x,z\}$ with paired linear paths $q_b=(1-t_b)q_{b,0}+t_bq_{b,1}$, where $q_0\sim p_0$ is independent of $q_1$ and the times $t_x,t_z\in[0,1]$ are independent of the pair. Let $v_b(q,t_x,t_z,c)=\mathbb{E}[q_{b,1}-q_{b,0}\mid q_{t_x,t_z}=q]$. Then:

1. For each block, the minimiser of $\mathbb{E}\|v-(q_{b,1}-q_{b,0})\|^2$ over fields that see $(q,t_x,t_z,c)$ is $v_b$.
2. For any absolutely continuous nondecreasing schedule $u\mapsto(t_x(u),t_z(u))$ with $t_x(0)=t_z(0)=0$ and $t_x(1)=t_z(1)=1$, the laws $p_{t_x(u),t_z(u)}$ satisfy the continuity equation with the master-clock field $f_u=\big(t_x'(u)\,v_x,\;t_z'(u)\,v_z\big)$ evaluated at $(q,t_x(u),t_z(u),c)$.

*Proof.* (1) is Theorem 3.2 with the conditioning variable enlarged to $(q,t_x,t_z,c)$. (2) The state $q_u$ is a function of $(q_0,q_1,t_x(u),t_z(u))$ with $\partial q_u/\partial t_b=q_{b,1}-q_{b,0}$. By the chain rule, $\mathrm{d}q_u/\mathrm{d}u=\big(t_x'(q_{x,1}-q_{x,0}),\,t_z'(q_{z,1}-q_{z,0})\big)$. For a test function $\varphi$, the tower property gives $\tfrac{\mathrm{d}}{\mathrm{d}u}\mathbb{E}\varphi(q_u)=\mathbb{E}[\nabla\varphi(q_u)^\top\mathrm{d}q_u/\mathrm{d}u]=\mathbb{E}[\nabla\varphi(q_u)^\top f_u(q_u)]$. ∎

**Proposition 3.4 (score from noise prediction).** Let $Q=\alpha Y+LZ$, where $Z\sim\mathcal{N}(0,I_D)$ is independent of $Y$ and the matrix $L$ is invertible. Then:

1. $\nabla_q\log p_Q(q)=-L^{-\top}\,\mathbb{E}[Z\mid Q=q]$.
2. For a predictor $\widehat{Z}(q)$ of the noise, the induced score $\widehat{s}=-L^{-\top}\widehat{Z}$ satisfies $\|\widehat{s}-\nabla\log p_Q\|\le\|L^{-\top}\|_2\,\|\widehat{Z}-\mathbb{E}(Z\mid Q)\|$.
3. The denoising score loss $\mathbb{E}\|s_\theta(Q)+L^{-\top}Z\|^2$ equals $\mathbb{E}\|s_\theta(Q)-\nabla\log p_Q(Q)\|^2$ plus a constant.
4. If $\alpha$ is invertible, then $\mathbb{E}[Y\mid Q=q]=\alpha^{-1}\big(q+LL^\top\nabla\log p_Q(q)\big)$.

For the paired path of one block, $\alpha=t_bI$ and $L=(1-t_b)I$, so $\nabla_{q_b}\log p=\dfrac{t_bv_b-q_b}{1-t_b}$ with $v_b=\mathbb{E}[q_{b,1}-q_{b,0}\mid q]$. For the interpolant $q=\mathcal{I}+\gamma(u)\zeta$ one gets $\nabla\log p_u=-\mathbb{E}[\zeta\mid q]/\gamma(u)$.

*Proof.* (1) Given $y$, the kernel is $k(q\mid y)=\mathcal{N}(q;\alpha y,LL^\top)$, and $\nabla_q\log k(q\mid y)=-(LL^\top)^{-1}(q-\alpha y)=-L^{-\top}z$ with $z=L^{-1}(q-\alpha y)$. Since $p_Q=\int k(\cdot\mid y)\,p_Y(\mathrm{d}y)$, differentiation under the integral (justified by dominated convergence) gives $\nabla\log p_Q(q)=\mathbb{E}[\nabla_q\log k(q\mid Y)\mid Q=q]$, which is the claim. (2) Subtract the two expressions for the score. (3) The target $T=-L^{-\top}Z$ has $\mathbb{E}[T\mid Q]=\nabla\log p_Q(Q)$ by (1), so Lemma 3.1 splits the loss into the score error and a term free of $s_\theta$. (4) From (1), $\mathbb{E}[LZ\mid q]=-LL^\top\nabla\log p_Q(q)$, and $\mathbb{E}[LZ\mid q]=q-\alpha\mathbb{E}[Y\mid q]$. For the paired path, $\mathbb{E}[Z_b\mid q]=q_b-t_bv_b$ because $q_b=Z_b+t_b(Y_b-Z_b)$. ∎

The norm $\|L^{-\top}\|_2=1/(1-t_b)$ tends to infinity as $t_b\to1$. A bounded error in the noise prediction does not bound the score error at the data end. Training can regress the noise without a singular target. A sampler then evaluates the score only for $t_b\le1-\delta$ and records separately whether it integrates an analytic limit at the end or targets an endpoint smoothed at scale $\delta$. Optimal-transport couplings between noise and data change the Gaussian kernel used in the proof, so item 1 applies to independent coupling only.

**Theorem 3.5 (shared marginals of an SDE and an ODE).** Let $\mathrm{d}Q_u=b(Q_u,u)\,\mathrm{d}u+\Lambda(u)\,\mathrm{d}W_u$ with $W$ a $D$-dimensional Brownian motion and $\Xi(u)=\Lambda\Lambda^\top$ positive definite and independent of the state. Let the density $p_u>0$ be twice continuously differentiable, let $s_u=\nabla\log p_u$, and assume that the Fokker–Planck equation has a unique solution in the class containing $p_u$. Then:

1. With $v=b-\tfrac12\Xi s_u$, the density obeys $\partial_up_u=-\nabla\cdot(vp_u)$. If $v$ is locally Lipschitz in the state with linear growth, the continuity equation has a unique solution, and the ODE $\dot q=v(q,u)$ started from $p_0$ has the marginals $p_u$.
2. Conversely, let a field $v$ transport the density path $p_u$. For every diffusion matrix $\Xi(u)\succeq0$ independent of the state, with a dispersion $\Lambda(u)$ such that $\Lambda\Lambda^\top=\Xi$, the SDE with drift $v+\tfrac12\Xi s_u$ has the marginals $p_u$. For $\Xi=2\epsilon(u)I$ this is the SDE with drift $v+\epsilon\nabla\log p_u$ and noise $\sqrt{2\epsilon}\,\mathrm{d}W$.

*Proof.* The Fokker–Planck equation is $\partial_up=-\nabla\cdot(bp)+\tfrac12\sum_{ij}\Xi_{ij}\partial_{ij}p$. Since $\Xi$ does not depend on the state, $\tfrac12\sum_{ij}\Xi_{ij}\partial_{ij}p=\nabla\cdot(\tfrac12\Xi\nabla p)=\nabla\cdot(\tfrac12\Xi s\,p)$, using $\nabla p=sp$. So $\partial_up=-\nabla\cdot((b-\tfrac12\Xi s)p)$, which is (1). For (2), write the Fokker–Planck equation of the SDE for a candidate $p'$: $\partial_up'=-\nabla\cdot((v+\tfrac12\Xi s_u)p')+\nabla\cdot(\tfrac12\Xi\nabla p')$. For $p'=p_u$ the two terms with $\Xi$ cancel because $s_up_u=\nabla p_u$, and the equation reduces to $\partial_up_u=-\nabla\cdot(vp_u)$, which holds. Uniqueness gives $p'=p_u$. ∎

The marginals agree and the path laws do not. The SDE has positive quadratic variation and explores across barriers. The ODE has bounded variation and defines a deterministic map that can be inverted and replayed.

**Theorem 3.6 (time reversal; the Markov property is cited).** Under the conditions of Theorem 3.5, assume in addition that $b$ is continuous in $u$ and locally Lipschitz with linear growth, that $\Xi$ is continuously differentiable and uniformly positive definite, and that $p_u|b|$ and $\Xi\nabla p_u$ vanish at infinity. Then $Y_r=Q_{1-r}$ is a Markov diffusion with dispersion $\Lambda(1-r)$ and drift
$$
\bar b(y,r)=-b(y,1-r)+\Xi(1-r)\,\nabla\log p_{1-r}(y).
$$
Equivalently, run backward in $u$, $\mathrm{d}Q_u=\big[b(Q_u,u)-\Xi(u)\nabla\log p_u(Q_u)\big]\mathrm{d}u+\Lambda(u)\,\mathrm{d}\widetilde W_u$.

*Derivation of the drift.* Write the Fokker–Planck equation as a conservation law, $\partial_up=-\nabla\cdot j$, with probability current $j=pb-\tfrac12\Xi\nabla p=p(b-\tfrac12\Xi s)$. For $\bar p_r=p_{1-r}$ one has $\partial_r\bar p_r=\nabla\cdot j_{1-r}$. A diffusion with dispersion $\Lambda(1-r)$ and drift $\bar b$ has current $\bar j=\bar p\bar b-\tfrac12\Xi(1-r)\nabla\bar p$. The reversed process carries the opposite current, $\bar j_r=-j_{1-r}$. Dividing by the positive density gives $\bar b-\tfrac12\Xi s=-b+\tfrac12\Xi s$, hence $\bar b=-b+\Xi s$. That the time-reversed process is a Markov diffusion with these coefficients is Anderson's theorem [@anderson1982reverse], which is used as stated (cited). ∎

**Theorem 3.7 (density of a continuous flow).** Let $f_u(q)$ be continuous in $u$ and continuously differentiable in $q$, and let its flow $\psi_u$ be a diffeomorphism on the region of interest. Then
$$
\det D\psi_u(q_0)=\exp\left\{\int_0^u\nabla\cdot f_s(\psi_s(q_0))\,\mathrm{d}s\right\}>0 .
$$
If $f$ pushes $p_0$ to $p_u$, then $\log p_1(\psi_1(q_0))=\log p_0(q_0)-\int_0^1\nabla\cdot f_u(\psi_u(q_0))\,\mathrm{d}u$.

*Proof.* The Jacobian $J_u=D\psi_u(q_0)$ solves $\dot J=Df\,J$ with $J_0=I$. Jacobi's formula gives $\tfrac{\mathrm{d}}{\mathrm{d}u}\log|\det J|=\operatorname{tr}(J^{-1}\dot J)=\operatorname{tr}Df=\nabla\cdot f$. The determinant cannot cross zero while $\psi_u$ is a diffeomorphism, so it stays positive. Integration gives the first claim, and the change of variables $p_1(\psi_1(q_0))\det J_1=p_0(q_0)$ gives the second. ∎

Three remarks complete the theorem. First, the packed field is $f_u=(t_x'v^x,\,t_z'v^z)$, and its divergence is $t_x'\operatorname{tr}(\partial v^x/\partial y_x)+t_z'\operatorname{tr}(\partial v^z/\partial z_e)$, because the cross blocks lie off the diagonal and add nothing to the trace. Second, the value is a density in the dimensionless chart. Rescaling the coordinates by $\ell_0$ and each latent channel by $\sigma_{z,r}$ multiplies the density by a constant Jacobian, so that
$$
\log p^{\mathrm{phys}}(y_x,z_e)=\log p(q)-d_x\log\ell_0-n_e\sum_{r=1}^{8}\log\sigma_{z,r}.
$$
Third, a chart that changes with the clock, $y=\Phi_u(q)$, has the velocity $D\Phi_u\,f+\partial_u\Phi_u$ and a time-dependent Jacobian. The Methods fix the chart during one solve, so that no term $\partial_u\Phi_u$ is omitted.

**Proposition 3.8 (variance of trace probes).** Let $J\in\mathbb{R}^{D\times D}$, $S=\tfrac12(J+J^\top)$, and let $\xi_{\mathrm{H}}$ have mean zero and identity covariance. Then $\mathbb{E}[\xi_{\mathrm{H}}^\top J\xi_{\mathrm{H}}]=\operatorname{tr}J$. For a standard Gaussian probe, $\operatorname{Var}(\xi_{\mathrm{H}}^\top J\xi_{\mathrm{H}})=2\|S\|_{\mathrm{F}}^2$. For a Rademacher probe, $\operatorname{Var}(\xi_{\mathrm{H}}^\top J\xi_{\mathrm{H}})=2\sum_{i\ne j}S_{ij}^2$. The mean of $K$ independent probes has $1/K$ of these variances.

*Proof.* The expectation is $\operatorname{tr}(J\,\mathbb{E}[\xi_{\mathrm{H}}\xi_{\mathrm{H}}^\top])=\operatorname{tr}J$. Since $\xi^\top(J-J^\top)\xi=0$, the quadratic form equals $\xi^\top S\xi$. For a Gaussian probe, Isserlis' identity gives $\mathbb{E}(\xi^\top S\xi)^2=(\operatorname{tr}S)^2+2\operatorname{tr}(S^2)$, and subtracting $(\operatorname{tr}S)^2$ leaves $2\|S\|_{\mathrm{F}}^2$. For a Rademacher probe, $\xi_i^2=1$, so the diagonal terms are constant. The off-diagonal terms $\sum_{i\ne j}S_{ij}\xi_i\xi_j$ are pairwise uncorrelated with variance $2\sum_{i\ne j}S_{ij}^2$. Independence divides the variance by $K$. ∎

For a diagonal $J$ one Rademacher probe returns $\operatorname{tr}J$ exactly, while a Gaussian probe has variance $2\sum_i\lambda_i^2$.

**Proposition 3.9 (error of a computed log density).** Let $f$ be $L_f$-Lipschitz in the state and let $d=\nabla\cdot f$ be $L_d$-Lipschitz, both uniformly in $u$. Let a numerical trajectory $\widehat q(u)$ with $\widehat q(0)=q_0$ satisfy $\|\dot{\widehat q}-f(\widehat q,u)\|\le\varepsilon_f$, and let a divergence estimate satisfy $|\widehat d-d|\le\varepsilon_d$. Then
$$
\left|\int_0^1\widehat d(\widehat q(u),u)\,\mathrm{d}u-\int_0^1d(q(u),u)\,\mathrm{d}u\right|\le\varepsilon_d+L_d\,\varepsilon_f\,\Phi(L_f),
$$
where $\Phi(L_f)=(e^{L_f}-1-L_f)/L_f^2$ for $L_f>0$ and $\Phi(0)=\tfrac12$.

*Proof.* Let $e=\widehat q-q$ and $r=\dot{\widehat q}-f(\widehat q,u)$. Then $\|r\|\le\varepsilon_f$ and $D^+\|e\|\le L_f\|e\|+\varepsilon_f$, so Grönwall's inequality gives $\|e(u)\|\le\varepsilon_f(e^{L_fu}-1)/L_f$. For each $u$, $|\widehat d(\widehat q)-d(q)|\le|\widehat d(\widehat q)-d(\widehat q)|+|d(\widehat q)-d(q)|\le\varepsilon_d+L_d\|e\|$. Integrate over $[0,1]$, using $\int_0^1(e^{L_fu}-1)\,\mathrm{d}u=(e^{L_f}-1-L_f)/L_f$. The case $L_f=0$ integrates $u$ to $\tfrac12$. ∎

A guided field $\widetilde f=f_\theta+\kappa\,G_\phi^{-1}\nabla U$ defines its own flow, and Theorem 3.7 applies to it with the divergence of the complete assembled field, including the guidance term. The endpoint law is the pushforward of $p_0$ under that flow. It does not equal the base law tilted by $e^{U}$ unless the guidance term is derived from an exact Doob transform of a stated path measure. No statement in this supplement says that it does. Raw log density values of guided and unguided runs therefore need the same reference measure before they are compared.

### Transport and particle limits {#sec_s1_transport}

This section treats two tools. The first is a static soft assignment of contact mass between antibody and epitope residues, a convex problem with a unique solution (Theorems 4.2 and 4.3, Propositions 4.4 to 4.6). The second is a particle method that steers a stochastic sampler while it keeps an account of the weights (Theorems 4.7, 4.10 and 4.14 and the results between them). A contact plan is not a generative law, and a high effective sample size does not show that the contact optimisation has converged. {{REF:figS_uot}} and {{REF:figS_guidance}} illustrate the contact plan and the particle weights.

**Contact plans from unbalanced transport.** Let $\mu_R\in\mathbb{R}^{n_R}_{>0}$ and $\mu_E\in\mathbb{R}^{n_E}_{>0}$ be the reference masses of the antibody residues and the epitope residues, and let $C$ be a finite cost matrix. Write $\rho=\rho_{\mathrm{OT}}$ and $\varepsilon=\varepsilon_{\mathrm{OT}}$, both positive. For a plan $\Gamma\ge0$ with marginals $\Gamma\mathbf{1}$ and $\Gamma^\top\mathbf{1}$ the objective is
$$
\mathcal{F}(\Gamma)=\langle C,\Gamma\rangle+\rho\operatorname{KL}(\Gamma\mathbf{1}\mid\mu_R)+\rho\operatorname{KL}(\Gamma^\top\mathbf{1}\mid\mu_E)+\varepsilon\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E),
$$
and $\mathrm{OT}_{\varepsilon,\rho}=\min_{\Gamma\ge0}\mathcal{F}(\Gamma)$. The marginal terms let a residue that has no good partner send out less mass than its reference, at a price set by $\rho$. The last term spreads mass over near-equal poses and makes the problem strictly convex.

**Lemma 4.1 (two elementary facts).** (a) For $u\ge0$ with sum $s$ and $v>0$ with sum $m$, $\operatorname{KL}(u\mid v)\ge s\log(s/m)-s+m$. (b) For $y>0$, $\lambda>0$ and $\phi_y(x)=x\log(x/y)-x+y$ on $x\ge0$, $\inf_{x\ge0}\{\lambda\phi_y(x)-\sigma x\}=-\lambda y\,(e^{\sigma/\lambda}-1)$, with the unique minimiser $x^\star=ye^{\sigma/\lambda}$.

*Proof.* (a) Jensen's inequality for the convex function $x\log x$ with weights $v_i/m$ gives $\sum_iv_i\,\phi(u_i/v_i)\ge m\,\phi(s/m)$ with $\phi(x)=x\log x$. Rearranging gives the claim. (b) The function is strictly convex with derivative $\lambda\log(x/y)-\sigma$, which tends to $-\infty$ at $x=0$. So the minimiser is interior and solves $\lambda\log(x/y)=\sigma$. Substitution gives $\lambda(y-x^\star)=-\lambda y(e^{\sigma/\lambda}-1)$. ∎

**Theorem 4.2 (existence, uniqueness and positivity).** The problem $\min_{\Gamma\ge0}\mathcal{F}(\Gamma)$ has a unique minimiser $\Gamma^\star$, and every entry of $\Gamma^\star$ is strictly positive.

*Proof.* The objective is continuous on the closed orthant under the convention $0\log0=0$. It is strictly convex, because the entropic term is strictly convex when every reference entry $\mu_{R,i}\mu_{E,j}$ is positive, and the other terms are convex. For coercivity put $s=\sum_{ij}\Gamma_{ij}$ and $m_R=\sum_i\mu_{R,i}$. By Lemma 4.1(a) applied to the row marginal, $\mathcal{F}(\Gamma)\ge(\min_{ij}C_{ij})\,s+\rho\,[s\log(s/m_R)-s+m_R]$, which tends to $+\infty$ with $s$ because the term $\rho s\log s$ beats any linear growth. Hence a minimiser exists, and strict convexity makes it unique. For positivity, suppose $\Gamma_{ij}=0$ and raise that entry by $t>0$. Let $r_i$ and $c_j$ be its row and column masses. The change of $\mathcal{F}$ is $[\varepsilon+\rho\,\mathbf{1}\{r_i=0\}+\rho\,\mathbf{1}\{c_j=0\}]\,t\log t+O(t)$ as $t\downarrow0$. The bracket is positive and $t\log t<0$, so the change is negative for small $t$. This contradicts minimality. ∎

Strict positivity says that the optimal plan is dense. It does not say that every antibody residue touches every epitope residue. A discrete contact map is extracted by a threshold or a matching, and a contact claim must report how it depends on the threshold and on the retained mass $\sum_{ij}\Gamma^\star_{ij}$.

**Theorem 4.3 (dual problem and scaling equations).** With $\tau_{\mathrm{OT}}=\rho/(\rho+\varepsilon)$, strong duality holds:
$$
\mathrm{OT}_{\varepsilon,\rho}=\max_{\mathbf{a},\mathbf{b}}\Big\{-\rho\sum_i\mu_{R,i}\big(e^{-a_i/\rho}-1\big)-\rho\sum_j\mu_{E,j}\big(e^{-b_j/\rho}-1\big)-\varepsilon\sum_{ij}\mu_{R,i}\mu_{E,j}\big(e^{(a_i+b_j-C_{ij})/\varepsilon}-1\big)\Big\}.
$$
The dual objective is strictly concave, and at its maximiser $(\mathbf{a}^\star,\mathbf{b}^\star)$ the primal plan is $\Gamma^\star_{ij}=\mu_{R,i}\mu_{E,j}\exp\{(a_i^\star+b_j^\star-C_{ij})/\varepsilon\}$. The maximiser satisfies
$$
a_i=-\tau_{\mathrm{OT}}\varepsilon\log\sum_j\mu_{E,j}\exp\Big\{\frac{b_j-C_{ij}}{\varepsilon}\Big\},\qquad b_j=-\tau_{\mathrm{OT}}\varepsilon\log\sum_i\mu_{R,i}\exp\Big\{\frac{a_i-C_{ij}}{\varepsilon}\Big\}.
$$

*Proof.* Introduce free marginal variables $r=\Gamma\mathbf{1}$ and $c=\Gamma^\top\mathbf{1}$ with multipliers $\mathbf{a}$ and $\mathbf{b}$, and form the Lagrangian $\mathcal{F}$ with the terms $\mathbf{a}^\top(r-\Gamma\mathbf{1})+\mathbf{b}^\top(c-\Gamma^\top\mathbf{1})$ added. Minimise over each $r_i$, each $c_j$ and each $\Gamma_{ij}$ separately, using Lemma 4.1(b) with $(\lambda,\sigma)=(\rho,-a_i)$, $(\rho,-b_j)$ and $(\varepsilon,a_i+b_j-C_{ij})$. This gives the dual objective, and the minimiser over $\Gamma_{ij}$ gives the plan. The primal problem is convex with finite value and a feasible point in the interior of its domain, so there is no duality gap. Each dual term is strictly concave in its own variable, so the objective is strictly concave. Setting $\partial/\partial a_i$ to zero gives $\mu_{R,i}e^{-a_i/\rho}=\sum_j\mu_{R,i}\mu_{E,j}e^{(a_i+b_j-C_{ij})/\varepsilon}$. Take logarithms and use $1/\rho+1/\varepsilon=1/(\tau_{\mathrm{OT}}\varepsilon)$. The equation for $b_j$ is identical. ∎

The two equations are the log-domain form of generalised Sinkhorn scaling. The sums are evaluated with the shifted log-sum-exp of {{SEC:sec_s1_numerics}}, and convergence is certified by the gap between primal and dual values. For one site, $n_R=n_E=1$, stationarity reads $C+\rho\log(\gamma/\mu_R)+\rho\log(\gamma/\mu_E)+\varepsilon\log\{\gamma/(\mu_R\mu_E)\}=0$, so $\gamma^\star=\exp\{[(\rho+\varepsilon)(\log\mu_R+\log\mu_E)-C]/(2\rho+\varepsilon)\}$. For $\mu_R=\mu_E=1$ the optimal value is $(2\rho+\varepsilon)(1-\gamma^\star)$.

**Proposition 4.4 (envelope gradient).** Let $C(\vartheta)$, $\mu_R(\vartheta)$ and $\mu_E(\vartheta)$ be differentiable, with the assumptions of Theorem 4.2 on a neighbourhood. Let $r=\Gamma^\star\mathbf{1}$, $c=\Gamma^{\star\top}\mathbf{1}$, $m_R=\sum_i\mu_{R,i}$ and $m_E=\sum_j\mu_{E,j}$. Then $T(\vartheta)=\mathrm{OT}_{\varepsilon,\rho}$ is differentiable and
$$
\nabla_\vartheta T=\langle\Gamma^\star,\nabla_\vartheta C\rangle+\sum_i\Big[\rho\Big(1-\frac{r_i}{\mu_{R,i}}\Big)+\varepsilon\Big(m_E-\frac{r_i}{\mu_{R,i}}\Big)\Big]\nabla_\vartheta\mu_{R,i}+\sum_j\Big[\rho\Big(1-\frac{c_j}{\mu_{E,j}}\Big)+\varepsilon\Big(m_R-\frac{c_j}{\mu_{E,j}}\Big)\Big]\nabla_\vartheta\mu_{E,j}.
$$
For constant reference masses, $\nabla_\vartheta T=\langle\Gamma^\star,\nabla_\vartheta C\rangle$. Note that $r_i/\mu_{R,i}=e^{-a_i^\star/\rho}$.

*Proof.* The value is $T(\vartheta)=\min_\Gamma\mathcal{F}(\Gamma;\vartheta)$. The minimiser is unique and, by strict convexity and local uniform coercivity, depends continuously on $\vartheta$. Danskin's theorem therefore gives $\nabla_\vartheta T=\partial_\vartheta\mathcal{F}(\Gamma^\star;\vartheta)$. For fixed $\Gamma$: $\partial\mathcal{F}/\partial C_{ij}=\Gamma_{ij}$; $\partial\operatorname{KL}(r\mid\mu_R)/\partial\mu_{R,i}=1-r_i/\mu_{R,i}$; and $\partial\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E)/\partial\mu_{R,i}=\sum_j(\mu_{E,j}-\Gamma_{ij}/\mu_{R,i})=m_E-r_i/\mu_{R,i}$. The same holds for $\mu_E$, and the second marginal term does not involve $\mu_R$. ∎

**Proposition 4.5 (regularisation gap).** Let $H(\Gamma)=\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E)$, let $\Gamma_\varepsilon$ minimise $\mathcal{F}$, and let $\Gamma_0$ be any minimiser of $\mathcal{F}-\varepsilon H$ (it exists by the coercivity argument of Theorem 4.2). Then
$$
0\le\varepsilon H(\Gamma_\varepsilon)\le\mathrm{OT}_{\varepsilon,\rho}-\mathrm{OT}_{0,\rho}\le\varepsilon H(\Gamma_0).
$$

*Proof.* Put $\mathcal{F}_0=\mathcal{F}-\varepsilon H$, so that $\mathcal{F}=\mathcal{F}_0+\varepsilon H$ and $H\ge0$. Optimality of $\Gamma_0$ gives $\mathcal{F}_0(\Gamma_\varepsilon)\ge\mathrm{OT}_{0,\rho}$, so $\mathrm{OT}_{\varepsilon,\rho}=\mathcal{F}_0(\Gamma_\varepsilon)+\varepsilon H(\Gamma_\varepsilon)\ge\mathrm{OT}_{0,\rho}+\varepsilon H(\Gamma_\varepsilon)$. Optimality of $\Gamma_\varepsilon$ gives $\mathrm{OT}_{\varepsilon,\rho}\le\mathcal{F}(\Gamma_0)=\mathrm{OT}_{0,\rho}+\varepsilon H(\Gamma_0)$. $H(\Gamma_0)$ is finite because $\Gamma_0$ is bounded and the reference is positive. ∎

The bound grows with the number of reference pairs, so $\varepsilon$ must shrink as the interface grows to hold a given gap.

**Proposition 4.6 (soft plans and integer contacts).** (a) A binary contact map with given integer valences for each residue and exactly $k$ contacts that minimises a linear cost exists whenever one is feasible, because it is a minimum-cost flow problem, and flow problems with integer capacities have integer optima (standard). This controls the linear part of the objective. (b) No bound on the distance between $\Gamma^\star$ and a binary map follows from $\varepsilon$, $\rho$ and $\|C\|_\infty$ alone: take $n_R=n_E=n$, $\mu_R=\mu_E=\mathbf{1}/n$ and $C=0$. Then $\Gamma^\star_{ij}=1/n^2$ for all $\rho,\varepsilon>0$, and for every $S\in\{0,1\}^{n\times n}$ with $|S|$ unit entries,
$$
\|\Gamma^\star-S\|_1=|S|+1-\frac{2|S|}{n^2}\ \ge\ 1=\|\Gamma^\star\|_1 .
$$
A permutation matrix gives $n+1-2/n$. A permutation scaled to the plan's mass, $\tfrac1nP$, gives $2(1-1/n)$, which tends to the largest possible value 2.

*Proof.* (b) The first-order condition of $\mathcal{F}$ is $C_{ij}+\varepsilon\log\frac{\Gamma_{ij}}{\mu_{R,i}\mu_{E,j}}+\rho\log\frac{r_i}{\mu_{R,i}}+\rho\log\frac{c_j}{\mu_{E,j}}=0$. At $\Gamma_{ij}=1/n^2$ every ratio equals 1, so all logarithms vanish and $C=0$ holds. By uniqueness this is the minimiser. Entries with $S_{ij}=1$ contribute $1-1/n^2$ each, and the other $n^2-|S|$ entries contribute $1/n^2$ each, which gives the formula. The bound $|S|(1-2/n^2)\ge0$ holds for $n\ge2$. For $\tfrac1nP$ the $n$ unit positions contribute $(n-1)/n^2$ each and the other $n^2-n$ entries $1/n^2$ each. ∎

**Particle systems for a guided stochastic sampler.** Fix a horizon $M$ and a state space $\mathcal{X}$. Let $p_0$ be the initial law and let $\mathsf{K}_j(q_{j-1},\mathrm{d}q_j)$ be the reference transition kernels, $j=1,\dots,M$. Let $\Psi_0:\mathcal{X}\to(0,C_\Psi]$ and $\Psi_j:\mathcal{X}^2\to(0,C_\Psi]$ be bounded positive potentials. The unnormalised path measure, its total mass and its normalised form are
$$
\gamma_M(\mathrm{d}q_{0:M})=p_0(\mathrm{d}q_0)\Psi_0(q_0)\prod_{j=1}^{M}\mathsf{K}_j(q_{j-1},\mathrm{d}q_j)\Psi_j(q_{j-1},q_j),\qquad Z_M=\gamma_M(1),\qquad\eta_M=\frac{\gamma_M}{Z_M}.
$$
The default of the Methods is $\Psi_0\equiv1$, which this supplement keeps as a special case. A proposal law $\mathsf{R}_0$ and proposal kernels $\mathsf{R}_j$ replace the reference laws in the simulation. They must dominate: $p_0\ll\mathsf{R}_0$ and $\mathsf{K}_j(q,\cdot)\ll\mathsf{R}_j(q,\cdot)$. The incremental weights are
$$
\omega_0=\Psi_0\,\frac{\mathrm{d}p_0}{\mathrm{d}\mathsf{R}_0}(q_0),\qquad\omega_j=\Psi_j(q_{j-1},q_j)\,\frac{\mathrm{d}\mathsf{K}_j(q_{j-1},\cdot)}{\mathrm{d}\mathsf{R}_j(q_{j-1},\cdot)}(q_j).
$$
If a proposal assigns zero probability to a measurable set with positive reference probability, the domination condition fails and importance weighting cannot recover the missing mass. Proposal draws outside the reference support receive zero weight.

The system has $N_{\mathrm{p}}$ particles. Initial particles $q_0^{(k)}$ are drawn independently from $\mathsf{R}_0$ with carried weights $\widetilde{w}_{-1}^{(k)}=1/N_{\mathrm{p}}$. Before each step $j\ge1$ the system either resamples or holds, and this choice may depend on everything observed up to step $j-1$. After a resampling step the ancestors $a_k$ have offspring counts $N_i$ with $\mathbb{E}[N_i\mid\mathcal{G}_{j-1}]=N_{\mathrm{p}}\bar{w}_{j-1}^{(i)}$ (conditional unbiasedness), and the carried weights are $\widetilde{w}_{j-1}^{(k)}=1/N_{\mathrm{p}}$. After a held step, $a_k=k$ and $\widetilde{w}_{j-1}^{(k)}=\bar{w}_{j-1}^{(k)}$, the normalised weight. Then $q_j^{(k)}\sim\mathsf{R}_j(q_{j-1}^{(a_k)},\cdot)$ and
$$
w_j^{(k)}=\widetilde{w}_{j-1}^{(k)}\,\omega_j(q_{j-1}^{(a_k)},q_j^{(k)}),\qquad\bar{\ell}_j=\sum_{k=1}^{N_{\mathrm{p}}}w_j^{(k)},\qquad\bar{w}_j^{(k)}=\frac{w_j^{(k)}}{\bar{\ell}_j},\qquad\widehat{Z}_M=\prod_{j=0}^{M}\bar{\ell}_j .
$$
For $j=0$ there is no ancestor and $\omega_0$ depends on $q_0^{(k)}$ only. If some $\bar{\ell}_j=0$, put $\widehat{Z}_M=0$. The factor $\bar{\ell}_j$ carries the previous weights. After a resampling step it reduces to the plain mean $N_{\mathrm{p}}^{-1}\sum_k\omega_j$.

One proposal step followed by one resampling step leaves the expected weighted measure unchanged, and the proof is an induction on this fact.

**Theorem 4.7 (unbiasedness).** Under the assumptions above, for every $N_{\mathrm{p}}\ge1$, every adaptive resampling schedule and every bounded measurable path function $\varphi$,
$$
\mathbb{E}\Big[\widehat{Z}_M\sum_{k=1}^{N_{\mathrm{p}}}\bar{w}_M^{(k)}\,\varphi\big(q_{0:M}^{(k)}\big)\Big]=\gamma_M(\varphi),\qquad\text{in particular}\qquad\mathbb{E}\big[\widehat{Z}_M\big]=Z_M .
$$
Here $q_{0:M}^{(k)}$ is the ancestral path of particle $k$. Negative association of the offspring counts is not needed.

*Proof.* Put $\widehat\gamma_j(\varphi)=\widehat{Z}_j\sum_k\bar{w}_j^{(k)}\varphi(q_{0:j}^{(k)})$ and take $\varphi\ge0$ first. For $j=0$, $\mathbb{E}\widehat\gamma_0(\varphi)=\int\mathsf{R}_0(\mathrm{d}q_0)\,\omega_0\,\varphi=\int p_0(\mathrm{d}q_0)\Psi_0\varphi=\gamma_0(\varphi)$ by the Radon–Nikodym theorem. For $j\ge1$ note that $\widehat{Z}_j\bar{w}_j^{(k)}=\widehat{Z}_{j-1}w_j^{(k)}$, so
$$
\widehat\gamma_j(\varphi)=\widehat{Z}_{j-1}\sum_k\widetilde{w}_{j-1}^{(k)}\,\omega_j\big(q_{j-1}^{(a_k)},q_j^{(k)}\big)\,\varphi\big(q_{0:j-1}^{(a_k)},q_j^{(k)}\big).
$$
Given the history and the ancestors, $q_j^{(k)}\sim\mathsf{R}_j$, and the change of measure gives $\int\mathsf{R}_j(q,\mathrm{d}q')\,\omega_j\,\varphi=\int\mathsf{K}_j(q,\mathrm{d}q')\Psi_j(q,q')\varphi=:(\mathsf{K}^\Psi_j\varphi)(q)$. So the conditional expectation is $\widehat{Z}_{j-1}\sum_k\widetilde{w}_{j-1}^{(k)}(\mathsf{K}^\Psi_j\varphi)(q_{0:j-1}^{(a_k)})$. If the step is held, this equals $\widehat\gamma_{j-1}(\mathsf{K}^\Psi_j\varphi)$. If the step resamples, the average over the offspring counts is $N_{\mathrm{p}}^{-1}\sum_i\mathbb{E}[N_i]\,F(q^{(i)})=\sum_i\bar{w}_{j-1}^{(i)}F(q^{(i)})$ with $F=\mathsf{K}^\Psi_j\varphi$, which is again $\widehat\gamma_{j-1}(\mathsf{K}^\Psi_j\varphi)$. The schedule is a function of the history, so the two cases combine. The induction hypothesis gives $\mathbb{E}\widehat\gamma_{j-1}(\mathsf{K}^\Psi_j\varphi)=\gamma_{j-1}(\mathsf{K}^\Psi_j\varphi)=\gamma_j(\varphi)$. For $\varphi\ge0$, Tonelli's theorem justifies every exchange of sum and integral even before finiteness is known, and $\gamma_j(1)\le C_\Psi^{j+1}$ is finite. A signed bounded $\varphi$ is split into positive and negative parts. The choice $\varphi=1$ gives the last claim, with the convention $\widehat{Z}_M=0$ whenever a step factor vanishes. ∎

The logarithm of $\widehat{Z}_M$ is biased low, by Jensen's inequality, and a ratio such as $\widehat\eta_M(\varphi)$ is biased at finite $N_{\mathrm{p}}$. The next two examples show how large the effects can be and why the carried weights matter.

**Example 4.8 (carried weights).** Let $p_0$ be uniform on $\{0,1\}$, let the kernels and proposals be the identity map, let $\Psi_0\equiv1$ and $\Psi_1=\Psi_2=(1,2)$, and let $N_{\mathrm{p}}=2$ with no resampling. The four equally likely initial clouds give products of plain means $1$, $2.25$, $2.25$, $4$, with mean $2.375$. The target is $\mathbb{E}[\Psi_1\Psi_2]=2.5$. The carried-weight estimator returns $1$, $2.5$, $2.5$, $4$ with mean $2.5$.

**Example 4.9 (exact finite-particle bias).** Let $X\in\{0,1\}$ be equally likely, with potential $\Psi(0)=1$, $\Psi(1)=3$ and the reference kernel as proposal. With $n$ independent particles and $K\sim\mathrm{Binomial}(n,\tfrac12)$ the number with $X=1$, the estimates are $\widehat{Z}=1+2K/n$ and $\widehat\pi(1)=3K/(n+2K)$. The truth is $Z=2$ and $\pi(1)=3/4$. Exact summation over the $n+1$ outcomes gives {{REF:tab_s01_binary}}. The estimate $\widehat{Z}$ is unbiased, while its logarithm and the ratio are biased low, and both biases shrink about like $1/n$. Averaging independent runs leaves these biases unchanged, so a particle budget cannot be split into small runs without cost.

| $n$ | $\mathbb{E}\widehat{Z}$ | $\log2-\mathbb{E}\log\widehat{Z}$ | $\tfrac34-\mathbb{E}\widehat\pi(1)$ |
|---:|---:|---:|---:|
| 1 | 2 | 0.143841 | 0.250000 |
| 4 | 2 | 0.034115 | 0.056250 |
| 16 | 2 | 0.007997 | 0.012287 |
| 64 | 2 | 0.001965 | 0.002964 |

::: {custom-style="Table Caption"}
{{TAB:tab_s01_binary}} Exact bias of the normalising-constant estimate, of its logarithm and of the ratio estimate in Example 4.9. The values come from exact summation over the outcomes.
:::

Define the backward information function by $h_M\equiv1$ and $h_{j-1}(q)=\int\mathsf{K}_j(q,\mathrm{d}q')\Psi_j(q,q')h_j(q')$ for $j=M,\dots,1$. Since the potentials are positive and bounded, $0<h_j\le C_\Psi^{M-j}$. The twisted kernels and potentials are
$$
\mathsf{K}^h_j(q,\mathrm{d}q')=\frac{\mathsf{K}_j(q,\mathrm{d}q')\Psi_j(q,q')h_j(q')}{h_{j-1}(q)},\qquad\Psi_0^h=\Psi_0h_0,\qquad\Psi_j^h(q,q')=\Psi_j(q,q')\frac{h_j(q')}{h_{j-1}(q)} .
$$

**Theorem 4.10 (zero variance under perfect twisting).** With these definitions, $Z_M=\int p_0(\mathrm{d}q_0)\Psi_0(q_0)h_0(q_0)$, and $\Psi_0^h\prod_{j=1}^M\Psi_j^h=\Psi_0\prod_{j=1}^M\Psi_j$ along every path, so $\gamma_M$ and $Z_M$ are unchanged. Run the sampler for the potentials $\Psi^h$ with the initial proposal $\mathsf{R}_0(\mathrm{d}q_0)=p_0(\mathrm{d}q_0)\Psi_0(q_0)h_0(q_0)/Z_M$ and the proposals $\mathsf{R}_j=\mathsf{K}_j^h$. The weights are constant:
$$
\omega_0(q_0^{(k)})\equiv Z_M,\qquad\omega_j(q_{j-1}^{(k)},q_j^{(k)})\equiv1\qquad(j=1,\dots,M).
$$
Consequently, for every $N_{\mathrm{p}}\ge1$, every resampling rule and every schedule, $\widehat{Z}_M=Z_M$ on every realisation, and $\operatorname{Var}(\widehat{Z}_M)=0$. All normalised weights equal $1/N_{\mathrm{p}}$. The equality holds for the explicit versions of $h_j$ and of the Radon–Nikodym derivatives; for other versions it holds almost surely.

*Proof.* The recursion for $h_j$ and positivity give finite positive ratios $h_j/h_{j-1}$. *Normalisation.* By the recursion, $\int\mathsf{K}_j(q,\mathrm{d}q')\Psi_j(q,q')h_j(q')=h_{j-1}(q)$, so $\mathsf{K}^h_j(q,\cdot)$ has mass 1. Integrating $\gamma_M$ over $q_M,q_{M-1},\dots,q_1$ in turn with the same recursion gives $Z_M=\int p_0\Psi_0h_0$, so $\mathsf{R}_0$ is a probability law. *Telescoping.* The factors $h_j$ cancel in the product of twisted potentials, and $h_M\equiv1$ removes the last one. *Derivatives.* $\mathsf{K}^h_j(q,\cdot)$ has the positive density $\Psi_jh_j/h_{j-1}$ with respect to $\mathsf{K}_j(q,\cdot)$, and $\mathsf{R}_0$ has the positive density $\Psi_0h_0/Z_M$ with respect to $p_0$. So the measures are mutually absolutely continuous, with $\mathrm{d}\mathsf{K}_j/\mathrm{d}\mathsf{K}^h_j=h_{j-1}/(\Psi_jh_j)$ and $\mathrm{d}p_0/\mathrm{d}\mathsf{R}_0=Z_M/(\Psi_0h_0)$. *Weights.* $\omega_0=\Psi_0h_0\cdot Z_M/(\Psi_0h_0)=Z_M$ and $\omega_j=(\Psi_jh_j/h_{j-1})\cdot h_{j-1}/(\Psi_jh_j)=1$. The carried weights sum to one, so $\bar\ell_0=Z_M$ and $\bar\ell_j=1$ for $j\ge1$ whatever the schedule, and $\widehat{Z}_M=Z_M$. ∎

If the original potentials are used with the same proposals, the weights are not constant. The initial weight is $Z_M/h_0(q_0)$ and the step weights are $h_{j-1}(q_{j-1})/h_j(q_j)$. Their product along any path equals $Z_M$, so a sampler without resampling has equal cumulative weights. Resampling by a single factor adds randomness, and the variance of $\widehat{Z}_M$ is then positive in general (Example 4.11). Zero variance is a property of $\widehat{Z}_M$ alone. Without resampling the particles are an independent sample from $\eta_M$, and $\eta^N(\varphi)$ keeps the variance $\operatorname{Var}_{\eta_M}(\varphi)/N_{\mathrm{p}}$ for $\varphi\in L^2(\eta_M)$.

In practice $h_j$ is out of reach, and a learned $\widehat{h}_j>0$ with $\widehat{h}_M\equiv1$ replaces it. The twisted potentials built from $\widehat{h}$ have the same product along every path, so the target is unchanged. Theorem 4.7 applies to them, and $\widehat{Z}_M$ stays unbiased for any $\widehat{h}$. The weights equal one only if $\widehat{h}=h$ and the proposals are $\mathsf{K}^h_j$. That a closer $\widehat{h}$ gives a smaller variance is a tendency and not a theorem.

**Example 4.11 (resampling by the untwisted weights).** Let $\mathcal{X}=\{a,b\}$, $M=1$, $p_0$ uniform, $\Psi_0\equiv1$, $\mathsf{K}_1(q,\cdot)=\delta_q$, and $\Psi_1(q,q')=g(q)$ with $g(a)=1$ and $g(b)=3$. Then $h_1\equiv1$, $h_0=g$, $Z_1=2$, $\mathsf{R}_0=(\tfrac14,\tfrac34)$ and $\mathsf{K}^h_1=\mathsf{K}_1$. The untwisted weights are $\omega_0=Z_1/g=(2,\tfrac23)$ and $\omega_1=g=(1,3)$, with product 2 on both paths. Take $N_{\mathrm{p}}=2$ and resample by multinomial resampling before step 1. The clouds $(a,a)$ and $(b,b)$ have probabilities $\tfrac1{16}$ and $\tfrac9{16}$, and in both $\widehat{Z}=2$. The mixed cloud has probability $\tfrac6{16}$, $\bar\ell_0=\tfrac43$ and normalised weights $(\tfrac34,\tfrac14)$. Its two offspring are $(a,a)$, $(a,b)$ or $(b,b)$ with probabilities $\tfrac9{16}$, $\tfrac6{16}$, $\tfrac1{16}$, so $\bar\ell_1=1,2,3$ and $\widehat{Z}=\tfrac43,\tfrac83,4$. Hence $\mathbb{E}\widehat{Z}=2$, $\mathbb{E}\widehat{Z}^2=\tfrac{17}4$ and $\operatorname{Var}\widehat{Z}=\tfrac14$. With the twisted weights $\omega_0=2$ and $\omega_1=1$, the estimate equals 2 in every case.

**Proposition 4.12 (mean-unbiased resampling does not give consistency).** Let $\mathcal{X}=\{0,1\}$, $M=2$, $p_0$ uniform, $\Psi_0\equiv\Psi_1\equiv1$, $\Psi_2(q,q')=g(q)$ with $g(0)=\tfrac13$ and $g(1)=1$, and let all kernels and proposals be the identity. Before every step the system draws one index $I$ with probabilities $\bar{w}$ and gives all $N_{\mathrm{p}}$ offspring to it. Then, given the past, $\mathbb{E}[N_i]=N_{\mathrm{p}}\bar{w}^{(i)}$, $\mathbb{E}\widehat{Z}_2=Z_2=\tfrac23$, and $\widehat\eta_2(\mathrm{id})$ is $0$ or $1$ with probability $\tfrac12$ each. The target value is $\eta_2(\mathrm{id})=\tfrac34$, so the bias of the normalised estimate is exactly $-\tfrac14$ for every $N_{\mathrm{p}}$. The effective sample size equals $N_{\mathrm{p}}$ after every step.

*Proof.* The offspring means hold by construction, and the claim on $\widehat{Z}_2$ is Theorem 4.7. After step 1 all particles equal $q_0^{(I)}$, where $I$ is uniform because the weights are equal, so $q_0^{(I)}$ is 0 or 1 with probability $\tfrac12$. At step 2 all particles carry the same weight $g(q_0^{(I)})$, so the normalised weights are uniform and $\widehat\eta_2(\mathrm{id})=q_0^{(I)}$. Hence $\mathbb{E}\widehat\eta_2=\tfrac12$. The target is $\eta_2(\mathrm{id})=\tfrac12\cdot1/(\tfrac12\cdot\tfrac13+\tfrac12\cdot1)=\tfrac34$. All weights are equal at every step, so the effective sample size is $N_{\mathrm{p}}$ throughout. ∎

The example shows that conditional unbiasedness is too weak to support a claim about the weighted cloud, and that the effective sample size cannot detect such a failure.

**Proposition 4.13 (systematic resampling is not negatively associated).** Let $N_{\mathrm{p}}=4$ and $\bar{w}=(1,1,1,5)/8$. Systematic resampling draws $U\sim\mathcal{U}[0,\tfrac14)$ and uses the points $U+(i-1)/4$. Then $N_1=N_3=\mathbf{1}\{U<\tfrac18\}$, $N_2=\mathbf{1}\{U\ge\tfrac18\}$ and $N_4=2+\mathbf{1}\{U\ge\tfrac18\}$. So $\mathbb{P}(N_1=1,N_3=1)=\tfrac12$ while $\mathbb{P}(N_1=1)\,\mathbb{P}(N_3=1)=\tfrac14$, and $\operatorname{Cov}(N_1,N_3)=\tfrac14>0$.

*Proof.* The cumulative weights are $(\tfrac18,\tfrac28,\tfrac38,1)$. The point $U$ lies in $[0,\tfrac18)$ exactly when $U<\tfrac18$ (particle 1) and otherwise in $[\tfrac18,\tfrac14)$ (particle 2). The point $U+\tfrac14\in[\tfrac14,\tfrac12)$ lies in $[\tfrac28,\tfrac38)$ (particle 3) exactly when $U<\tfrac18$ and otherwise in $[\tfrac38,\tfrac12)$ (particle 4). The points $U+\tfrac12$ and $U+\tfrac34$ lie in $[\tfrac12,1)$ (particle 4). ∎

The expected counts are right ($\mathbb{E}N_1=\tfrac12=4\bar{w}_1$), so systematic resampling is conditionally unbiased, but its counts move together, and the consistency theorem below does not cover it for unordered particles. Consistency is recovered when the particles are ordered along a coordinate [@gerber2019negative]. The Methods use no such ordering for the packed state, so a run that uses systematic resampling treats its weighted cloud as a diagnostic. The resampling laws with proved conditions are multinomial, residual and stratified resampling.

**Theorem 4.14 (consistency; sketch, with the resampling step cited).** Let the assumptions of Theorem 4.7 hold, let the Radon–Nikodym derivatives $\mathrm{d}p_0/\mathrm{d}\mathsf{R}_0$ and $\mathrm{d}\mathsf{K}_j/\mathrm{d}\mathsf{R}_j$ be bounded, and let $\mathcal{X}$ be a cubifiable subset of $\mathbb{R}^d$ (the condition on the state space in the cited theorem). Let the system resample before every step with a scheme that meets the conditions of Theorem 1 of [@gerber2019negative] (multinomial, residual and stratified resampling do). Then for every bounded measurable $\varphi$, $\widehat\eta_M(\varphi)=\sum_k\bar{w}_M^{(k)}\varphi(q_M^{(k)})\to\eta_M(\varphi)$ in probability as $N_{\mathrm{p}}\to\infty$.

*Sketch.* At $j=0$ the law of large numbers gives convergence of the weighted empirical measure for bounded functions. Assume convergence at $j-1$. Selection replaces the empirical measure by its weighted version. The map from a measure $\eta$ to $\eta(G\,\mathsf{K}\varphi)/\eta(G)$ is a ratio whose denominator converges to a positive constant, so the continuous mapping theorem gives convergence of the selected measure. The cited theorem gives that resampling preserves the limit. Given the ancestors, the mutations are conditionally independent with kernels $\mathsf{K}_j$ and weights $\omega_j$, and the conditional law of large numbers gives the update. A finite induction reaches step $M$. The normalising constant factors as a finite product of integrals under the previous laws, so each factor of $\widehat{Z}_M$ converges and so does the product. ∎

No central limit theorem and no explicit constant for the bias of order $1/N_{\mathrm{p}}$ are given. A bias bound of that order needs a bounded weight, which fails for most guided proposals, and Proposition 4.12 shows that a deviation condition on the offspring cannot be dropped.

**Proposition 4.15 (effective sample size).** For positive weights $w_k$ with mean $\bar{w}$ and normalised weights $\bar{w}_k=w_k/\sum_lw_l$, let $\mathrm{ESS}=1/\sum_k\bar{w}_k^2$ and $\mathrm{CV}^2=N^{-1}\sum_k(w_k-\bar{w})^2/\bar{w}^2$. Then:

1. $\mathrm{ESS}=N/(1+\mathrm{CV}^2)$.
2. $1\le\mathrm{ESS}\le N$ and $1/\mathrm{ESS}\le\max_k\bar{w}_k\le1/\sqrt{\mathrm{ESS}}$.
3. If $w_1,\dots,w_N$ are independent with $\log w_k\sim\mathcal{N}(\mu,s^2)$, then $\mathrm{ESS}/N\to e^{-s^2}$ in probability as $N\to\infty$. This is an asymptotic statement for an idealised model and not an identity at finite $N$.
4. Immediately after resampling the weights are all $1/N$ and $\mathrm{ESS}=N$, whatever the number of distinct ancestors. Resampling that copies one particle $N$ times leaves $\mathrm{ESS}=N$ with one ancestor.

*Proof.* (1) Expanding the variance gives $N^{-1}\sum w_k^2=\bar{w}^2(1+\mathrm{CV}^2)$, and $\sum_l w_l=N\bar{w}$, so $\sum_k\bar{w}_k^2=(1+\mathrm{CV}^2)/N$. (2) By Cauchy–Schwarz, $1=(\sum_k\bar{w}_k)^2\le N\sum_k\bar{w}_k^2$, so $\mathrm{ESS}\le N$. Also $\sum_k\bar{w}_k^2\le\max_k\bar{w}_k\sum_k\bar{w}_k=\max_k\bar{w}_k\le1$, which gives $\mathrm{ESS}\ge1$ and $1/\mathrm{ESS}\le\max_k\bar{w}_k$. Finally $\max_k\bar{w}_k^2\le\sum_k\bar{w}_k^2$. (3) The law of large numbers gives $N^{-1}\sum_kw_k\to e^{\mu+s^2/2}$ and $N^{-1}\sum_kw_k^2\to e^{2\mu+2s^2}$, and $\mathrm{ESS}/N$ is the ratio of the square of the first to the second. (4) is the statement of Proposition 4.12 for the effective sample size. ∎

Because of item 4, the number of distinct ancestral lineages that survive from step 0 is recorded next to the effective sample size, together with the spread of the decoded structures and the variance of $\log\widehat{Z}_M$ across independent complete runs. These are diagnostics, and no theorem here turns them into an error bound. Independent complete runs give an empirical standard error that does not depend on the genealogy. The Methods plan at least 32 independent complete runs.

No proposition governs a deterministic guided flow. Distinct deterministic kernels are point masses on different updates and are generally mutually singular, so the domination condition of Theorem 4.7 fails. The particle results above apply to a stochastic transition profile only.

### Decision statistics and calibration {#sec_s1_decisions}

This section states the guarantees that the Methods use for ambiguity over plausible worlds, coverage, conformal calibration, exact count bounds and sequential evidence. Each guarantee holds under named conditions, which the text gives beside it. The results concern finite sets of numbers, weights and probabilities. {{REF:figS_risk}} and {{REF:figS_ladder}} illustrate the ambiguity and the exact-bound examples.

**Ambiguity over plausible worlds.** Let the worlds $j=1,\dots,M$ be surrogate checkpoints or assay mappings, with reference weights $\pi_j>0$ that sum to one. Each world gives a dimensionless utility $U_j$ of one design. The entropic pessimistic utility is $U_{\mathrm{ent}}=-\eta^{-1}\log\sum_j\pi_je^{-\eta U_j}$ for $\eta>0$. Write $\Delta_M$ for the probability vectors of length $M$ and $\operatorname{KL}(\nu\mid\pi)=\sum_j\nu_j\log(\nu_j/\pi_j)$.

**Proposition 5.1 (entropic identity).** Put $Z=\sum_j\pi_je^{-\eta U_j}$ and $\nu^\star_j=\pi_je^{-\eta U_j}/Z$. For every $\nu\in\Delta_M$,
$$
\sum_j\nu_jU_j+\frac1\eta\operatorname{KL}(\nu\mid\pi)=U_{\mathrm{ent}}+\frac1\eta\operatorname{KL}(\nu\mid\nu^\star).
$$
Hence $U_{\mathrm{ent}}=\min_{\nu\in\Delta_M}\{\sum_j\nu_jU_j+\eta^{-1}\operatorname{KL}(\nu\mid\pi)\}$, the minimum is attained only at $\nu^\star$, and $\min_jU_j\le U_{\mathrm{ent}}\le\sum_j\pi_jU_j$.

*Proof.* Expand $\operatorname{KL}(\nu\mid\nu^\star)=\sum_j\nu_j\log(\nu_j/\pi_j)+\eta\sum_j\nu_jU_j+\log Z$ and rearrange, using $U_{\mathrm{ent}}=-\eta^{-1}\log Z$. Since $\operatorname{KL}(\nu\mid\nu^\star)\ge0$ with equality only at $\nu=\nu^\star$, the minimum follows. The choice $\nu=\pi$ gives the upper bound. Also $Z\le e^{-\eta\min_jU_j}$, which gives the lower bound. ∎

Numerical illustration: for $\pi=(0.5,0.5)$, $U=(0.9,0.3)$ and $\eta=2$, the formula gives $U_{\mathrm{ent}}=0.5149$ and $\nu^\star=(0.2315,0.7685)$. The weighted mean utility is $0.4389$ and the penalty term is $0.0760$, which add to $U_{\mathrm{ent}}$. The plain mean is $0.6$.

**Proposition 5.2 (hard KL ball).** For $\delta>0$,
$$
\min_{\nu\in\Delta_M,\ \operatorname{KL}(\nu\mid\pi)\le\delta}\ \sum_j\nu_jU_j=\sup_{\lambda\ge0}\Big\{-\lambda\log\sum_j\pi_je^{-U_j/\lambda}-\lambda\delta\Big\},
$$
where the term at $\lambda\downarrow0$ is read as $\min_jU_j$.

*Proof.* The point $\nu=\pi$ has $\operatorname{KL}=0<\delta$, so the convex problem has a strictly feasible point and no duality gap. The Lagrangian is $\sum_j\nu_jU_j+\lambda(\operatorname{KL}(\nu\mid\pi)-\delta)$. For $\lambda>0$, Proposition 5.1 with $\eta=1/\lambda$ gives its minimum over $\nu$ as $-\lambda\log\sum_j\pi_je^{-U_j/\lambda}-\lambda\delta$. As $\lambda\downarrow0$ the first term tends to $\min_jU_j$. ∎

The penalised form fixes the multiplier at $1/\eta$. The ball form optimises it, so the two describe different families of adversaries. A Wasserstein ball around a nominal law has a duality theorem only under conditions on the cost and the utility: lower semicontinuity, integrability and a growth or compactness bound [@kuhn2019wasserstein]. That theorem is cited and is not proved here. Each utility must be checked against its conditions before the dual form is used.

**Coverage and greedy selection.** A portfolio of $N$ designs should cover several targets without spending effort on a target that is already covered. With target weights $w_j\ge0$ and binding inputs $p_j(X)\ge0$, the coverage of a set $\mathcal{B}$ is $F_{\mathrm{cov}}(\mathcal{B})=\sum_jw_j\log(1+S_j(\mathcal{B}))$, where $S_j(\mathcal{B})=\sum_{X\in\mathcal{B}}p_j(X)$. The gain from adding $X$ is $\Delta_XF_{\mathrm{cov}}(\mathcal{B})=F_{\mathrm{cov}}(\mathcal{B}\cup\{X\})-F_{\mathrm{cov}}(\mathcal{B})$.

**Proposition 5.3 (diminishing returns).** $F_{\mathrm{cov}}(\varnothing)=0$, $F_{\mathrm{cov}}$ is monotone, and for $\mathcal{A}\subseteq\mathcal{B}$ and $X\notin\mathcal{B}$,
$$
\Delta_XF_{\mathrm{cov}}(\mathcal{A})\ \ge\ \Delta_XF_{\mathrm{cov}}(\mathcal{B})\ \ge\ 0 .
$$

*Proof.* The gain is $\sum_jw_j\log\big(1+p_j(X)/(1+S_j(\mathcal{B}))\big)$, which is nonnegative. For $\mathcal{A}\subseteq\mathcal{B}$ every $S_j(\mathcal{A})\le S_j(\mathcal{B})$, so each denominator grows and each logarithm falls. ∎

**Proposition 5.4 (greedy bound, cardinality only).** Let the pool be finite and the only constraint be $|\mathcal{B}|=N$. Let $S_t$ be the set after $t$ greedy steps, each adding the element of largest gain, and let $S^\star$ be a best set of size $N$. Then
$$
F_{\mathrm{cov}}(S_N)\ \ge\ \Big[1-\big(1-\tfrac1N\big)^N\Big]F_{\mathrm{cov}}(S^\star)\ \ge\ (1-e^{-1})\,F_{\mathrm{cov}}(S^\star).
$$

*Proof.* By monotonicity and submodularity, $F(S^\star)\le F(S_t\cup S^\star)\le F(S_t)+\sum_{X\in S^\star}\Delta_XF(S_t)\le F(S_t)+N\,[F(S_{t+1})-F(S_t)]$, because greedy takes the largest gain. Rearranged, $F(S^\star)-F(S_{t+1})\le(1-1/N)[F(S^\star)-F(S_t)]$. Iterating from $F(S_0)=0$ gives the first inequality, and $(1-1/N)^N\le e^{-1}$ gives the second [@nemhauser1978analysis]. ∎

The proof uses unrestricted choice at each step. The collision limit and the format constraints of the Methods remove that freedom, so the bound is not claimed for the constrained portfolio.

**Conformal calibration and risk control.** A score can be turned into an interval or a threshold with a guarantee that needs no model of the scores. The one assumption is exchangeability: the calibration items and the new item are drawn so that their order carries no information. The guarantee is an average over calibration sets and new items. It does not hold for one calibration set or for one new item.

**Theorem 5.5 (split-conformal rank bound).** Let $S_1,\dots,S_{n+1}$ be exchangeable real scores. Let $\alpha\in(0,1)$ and put $k=\lceil(n+1)(1-\alpha)\rceil$. Let $\widehat{q}$ be the $k$-th smallest of $S_1,\dots,S_n$ if $k\le n$, and $+\infty$ if $k=n+1$. Then $\mathbb{P}(S_{n+1}\le\widehat{q})\ge1-\alpha$. If the scores are almost surely distinct and $k\le n$, the probability equals $k/(n+1)$, which is at most $1-\alpha+1/(n+1)$.

*Proof.* If the scores are distinct, the rank of $S_{n+1}$ among all $n+1$ scores is uniform on $\{1,\dots,n+1\}$, by exchangeability. The event $S_{n+1}\le\widehat{q}$ is the event that this rank is at most $k$, which has probability $k/(n+1)\ge1-\alpha$. With ties, add independent random tie breakers to obtain a uniform rank. Removing the tie breakers while keeping equality as inclusion can only enlarge the event. The case $k=n+1$ gives probability one. ∎

For scores $S_i=|Y_i-\widehat\mu(X_i)|/\widehat\sigma(X_i)$ the interval $\widehat\mu(X_{n+1})\pm\widehat{q}\,\widehat\sigma(X_{n+1})$ therefore has marginal coverage at least $1-\alpha$. The smallest attainable miscoverage step is $1/(n+1)$. A level $\alpha<1/(n+1)$ forces the infinite threshold.

**Theorem 5.6 (conformal risk control).** Let $L_1,\dots,L_{n+1}$ be exchangeable random functions of $\lambda$ in a compact interval $\Lambda$ with largest element $\lambda_{\max}$. Assume each $L_i$ is nonincreasing, right-continuous, with values in $[0,B]$, and $L_i(\lambda_{\max})\le\alpha$ almost surely. Put
$$
\widehat\lambda=\inf\Big\{\lambda\in\Lambda:\ \frac{1}{n+1}\Big[\sum_{i=1}^nL_i(\lambda)+B\Big]\le\alpha\Big\},
$$
with $\widehat\lambda=\lambda_{\max}$ when the set is empty. Then $\mathbb{E}\,L_{n+1}(\widehat\lambda)\le\alpha$.

*Proof.* Define the look-ahead threshold $\lambda^\ast=\inf\{\lambda:(n+1)^{-1}\sum_{i=1}^{n+1}L_i(\lambda)\le\alpha\}$. The set contains $\lambda_{\max}$, and right-continuity makes the infimum attained. Because $L_{n+1}\le B$, every $\lambda$ feasible for $\widehat\lambda$ is feasible for $\lambda^\ast$, so $\widehat\lambda\ge\lambda^\ast$, including the fallback. Monotonicity gives $L_{n+1}(\widehat\lambda)\le L_{n+1}(\lambda^\ast)$. The threshold $\lambda^\ast$ is a symmetric function of the $n+1$ losses, so exchangeability gives $\mathbb{E}L_{n+1}(\lambda^\ast)=\mathbb{E}[(n+1)^{-1}\sum_iL_i(\lambda^\ast)]\le\alpha$. ∎

Four conditions decide whether the theorem applies. First, the loss must be monotone. The joint loss "admitted and bad" fits. The share of bad designs among the admitted does not, because numerator and denominator both change. Second, a rule with two thresholds needs a nested scalar family, either one summary score or a monotone curve in the plane of the two thresholds, because independently tuned thresholds can make the empirical loss rise and void the bound. Third, the admitted set is $\{s>\lambda\}$ with strict inequality, so that the loss is right-continuous. Fourth, an empty feasible set returns $\lambda_{\max}$ and admits nothing, which is recorded as a typed outcome.

The guarantee is marginal. It bounds $\mathbb{P}(\text{admitted and bad})\le\alpha$ and not the share of bad designs among those admitted. If $1$ percent of candidates are admitted and every one is bad, then the bound holds at $\alpha=0.10$, yet every admitted design is bad. A claim about the admitted set needs a different tool, such as a multiple-testing procedure on conformal p-values. The rule is the theorem of the cited source [@angelopoulos2022conformal], proved here at a fixed horizon.

**Proposition 5.7 (transfer under a bounded density ratio).** Let the new observation have a fixed law $Q$ with $Q\ll P$ and $\mathrm{d}Q/\mathrm{d}P\le W$. If a calibration procedure gives $\mathbb{E}_{\mathrm{cal},P}L\le\alpha$ and $0\le L\le B$, then $\mathbb{E}_{\mathrm{cal},Q}L\le\min(W\alpha,B)$.

*Proof.* Given the calibration outcome, change measure: $\mathbb{E}_QL=\mathbb{E}_P[(\mathrm{d}Q/\mathrm{d}P)L]\le W\,\mathbb{E}_PL$. Average over calibration and use $L\le B$. ∎

Generated candidates are optimised against a predictor, so their law $Q$ can differ from the calibration law $P$. The bound degrades by the factor $W$ and is vacuous when $W\alpha\ge B$. A law $Q$ that is chosen after the calibration outcomes are seen is not covered by this proof.

**Exact count bounds, power and clustered designs.** When a rate is estimated from a count of independent units, the exact binomial distribution gives a bound with no normal approximation. The bound is conservative because the count is discrete. Its units must be independent: replicate wells for one construct measure repeatability and do not supply independent constructs.

**Proposition 5.8 (one-sided exact bound and the zero-failure rule).** Let $K\sim\operatorname{Bin}(n,p)$ and $\alpha\in(0,1)$. Let $U(k)$ be the $(1-\alpha)$ quantile of $\operatorname{Beta}(k+1,n-k)$ for $k<n$, and $U(n)=1$. Then $\mathbb{P}_p\{p\le U(K)\}\ge1-\alpha$ for every $p$. For $K=0$, $U(0)=1-\alpha^{1/n}$, and $U(0)\le p_0$ if and only if $n\ge\log\alpha/\log(1-p_0)$.

*Proof.* The identity $\mathbb{P}_p(K\le k)=\mathbb{P}(\operatorname{Beta}(k+1,n-k)>p)$ shows that $U(k)$ is the value of $p$ at which $\mathbb{P}_p(K\le k)=\alpha$, and that $\mathbb{P}_p(K\le k)$ falls as $p$ grows. For fixed $p$, let $k_p$ be the largest $k$ with $\mathbb{P}_p(K\le k)\le\alpha$. The bound fails only when $K\le k_p$, which has probability at most $\alpha$. At $k=0$ the endpoint solves $(1-U)^n=\alpha$. Both logarithms are negative, which gives the condition on $n$. ∎

Numerical illustration: with 18 events in 200 independent units and $\alpha=0.05$, the upper endpoint is $0.1305$, so an observed fraction of $0.09$ does not clear an upper-risk limit of $0.10$. For zero events, the required $n$ is $14$, $29$, $59$, $149$ and $299$ for $p_0=0.20$, $0.10$, $0.05$, $0.02$ and $0.01$. A one-sided exact test of $p\ge0.8$ with $n=200$ and size at most $0.05$ rejects for $K\le150$ (size $0.0494$), and its power reaches $0.8$ only for alternatives $p\le0.7258$. A sample-size label alone therefore does not show power against a smaller drop.

**Proposition 5.9 (design effect).** Let $m$ observations in one cluster have common variance $\sigma^2$ and common pairwise correlation $\rho_c$. Then $\operatorname{Var}(\bar{Y})=(\sigma^2/m)\,[1+(m-1)\rho_c]$. For $C$ clusters, the effective sample size is $Cm/D$ with $D=1+(m-1)\rho_c$.

*Proof.* $\operatorname{Var}(\bar{Y})=m^{-2}\{m\sigma^2+m(m-1)\rho_c\sigma^2\}$. ∎

The number of clusters, and not the number of wells, sets the large-sample degrees of freedom. A balanced model with $C$ clusters, $m$ constructs per cluster and $r$ technical repeats per construct has grand-mean variance $\sigma_c^2/C+\sigma_v^2/(Cm)+\sigma_e^2/(Cmr)$, because the cluster, construct and repeat effects are independent and their means have these variances. More repeats change only the last term, which is why they cannot replace more clusters.

**Exploration weights and sequential evidence.** A campaign that picks designs partly at random with known probabilities can weight each outcome by the inverse of its selection probability, and a running product of fair-bet factors gives a test that can be watched at any time.

**Proposition 5.10 (predictable inverse-probability weights).** Given the past $\mathcal{F}_{j-1}$, let $u_j$, $p_j$ and a bounded loss $\ell_j$ be fixed on a finite pool, with $p_j>0$ wherever $u_j>0$. For $X_j\sim p_j$, $\mathbb{E}[(u_j/p_j)(X_j)\,\ell_j(X_j)\mid\mathcal{F}_{j-1}]=\sum_xu_j(x)\ell_j(x)$.

*Proof.* Expand the conditional expectation as a finite sum and cancel $p_j(x)$. ∎

The identity needs selection to come before the observed outcome. A final predictor fitted to the sampled outcomes is not fixed in this argument. If $p_j=\epsilon u_j+(1-\epsilon)q_j$ then $u_j/p_j\le1/\epsilon$.

**Theorem 5.11 (Ville's inequality).** Let $(E_t)_{t\ge0}$ be a nonnegative supermartingale with $\mathbb{E}E_0\le1$. For every $\alpha\in(0,1)$, $\mathbb{P}(\sup_tE_t\ge1/\alpha)\le\alpha$.

*Proof.* For a horizon $T$ let $\tau=\inf\{t\le T:E_t\ge1/\alpha\}$, with $\tau=T$ if there is no crossing. Optional sampling gives $\mathbb{E}E_\tau\le\mathbb{E}E_0\le1$. On the crossing event $E_\tau\ge1/\alpha$, so $1\ge\alpha^{-1}\mathbb{P}(\max_{t\le T}E_t\ge1/\alpha)$. Let $T\to\infty$ and use monotone convergence of the events. ∎

A product $E_t=\prod_{s\le t}e_s$ is a test supermartingale when each factor is nonnegative, measurable with respect to the past, and has conditional expectation at most one under every null law [@ramdas2023gametheoretic]. A stake chosen from past data is allowed. A stake tuned on the current outcome is not predictable and can destroy the property. Stopping at any data-dependent time is then valid. Repeated fixed-horizon tests are not: they inflate the crossing probability.

### Representation floor and predictive information {#sec_s1_representation}

This section states what the two penalty terms of the Interface-JEPA design guarantee about the spread of a representation (Theorem 6.1) and why they act on raw vectors and not on length-normalised ones (Proposition 6.2). It states what a representation must keep to serve a downstream endpoint (Theorem 6.3) and why a small prediction loss does not show that it does (Example 6.4). The base model has no predictive layer.

Let $H\in\mathbb{R}^{B\times d}$ hold $B$ centred raw representation vectors of width $d$, and let $\Sigma=H^\top H/(B-1)$ be the batch covariance. With a target spread $\tau>0$ and a small constant $\delta\ge0$, the two terms are
$$
\mathcal{L}_{\mathrm{var}}=\frac1d\sum_{i=1}^d\Big(\tau-\sqrt{\Sigma_{ii}+\delta}\Big)_+,\qquad
\mathcal{L}_{\mathrm{cov}}=\frac1d\sum_{i\ne j}\Sigma_{ij}^2 .
$$

**Theorem 6.1 (noncollapse floor).** If $\mathcal{L}_{\mathrm{var}}\le\eta$ and $\mathcal{L}_{\mathrm{cov}}\le\kappa$, then
$$
\lambda_{\min}(\Sigma)\ \ge\ (\tau-d\eta)_+^2-\delta-\sqrt{(d-1)\kappa}.
$$
The bound is attained: for $d\ge2$, $s>0$, $0<a\le s^2/(d-1)$, $\tau=s$ and $\delta=\eta=0$, the matrix $\Sigma=s^2I-a(\mathbf{1}\mathbf{1}^\top-I)$ has $\mathcal{L}_{\mathrm{var}}=0$, $\mathcal{L}_{\mathrm{cov}}=(d-1)a^2=\kappa$ and $\lambda_{\min}=s^2-(d-1)a=s^2-\sqrt{(d-1)\kappa}$.

*Proof.* Each hinge term is nonnegative and their mean is at most $\eta$, so each is at most $d\eta$. Hence $\sqrt{\Sigma_{ii}+\delta}\ge\tau-d\eta$ and $\Sigma_{ii}\ge(\tau-d\eta)_+^2-\delta$. Write $\Sigma=D+O$ with $D$ diagonal and $O$ symmetric with zero diagonal. Weyl's inequality gives $\lambda_{\min}(\Sigma)\ge\min_iD_{ii}-\|O\|_{\mathrm{op}}$. Let $\mu$ be an eigenvalue of $O$ with $|\mu|=\|O\|_{\mathrm{op}}$. Since $\operatorname{tr}O=0$, the other $d-1$ eigenvalues sum to $-\mu$, and Cauchy–Schwarz gives that their squares sum to at least $\mu^2/(d-1)$. So $\|O\|_{\mathrm{F}}^2\ge\mu^2d/(d-1)$. Also $\|O\|_{\mathrm{F}}^2=\sum_{i\ne j}\Sigma_{ij}^2=d\,\mathcal{L}_{\mathrm{cov}}\le d\kappa$, which gives $\|O\|_{\mathrm{op}}\le\sqrt{(d-1)\kappa}$. For the example, the eigenvalue along $\mathbf{1}$ is $s^2-(d-1)a$ and every orthogonal direction has eigenvalue $s^2+a$. For $B\ge d+1$ the example is the covariance of a centred sample $H=\sqrt{B-1}\,T\Sigma^{1/2}$, where $T^\top T=I_d$ and $T^\top\mathbf{1}=0$. The case $d=1$ has no off-diagonal term. ∎

A positive floor needs the joint condition $(\tau-d\eta)_+^2>\delta+\sqrt{(d-1)\kappa}$, and loose separate limits on $\eta$ and $\kappa$ can fail it. For $d=8$, $\tau=1$ and $\delta=0$ the lower bound is positive exactly when $\eta<1/8$ and $\kappa<(1-8\eta)^4/7$. The rank of $\Sigma$ is at most $B-1$, so $B\ge d+1$ is necessary for a full-rank covariance. A gate that tests the median variance over dimensions does not enforce this bound, because the bound constrains the smallest diagonal entry.

**Proposition 6.2 (normalised vectors cannot carry the floor).** If every row of $H$ has unit norm before centring, then $\operatorname{tr}\Sigma\le B/(B-1)$ and $\lambda_{\min}(\Sigma)\le B/[d(B-1)]$.

*Proof.* $\operatorname{tr}\Sigma=(B-1)^{-1}\sum_b\|h_b-\bar{h}\|^2\le(B-1)^{-1}\sum_b\|h_b\|^2=B/(B-1)$, and the smallest eigenvalue is at most the mean eigenvalue $\operatorname{tr}\Sigma/d$. ∎

For $B=4096$ and $d=256$ the limit is $0.003907$, so a floor of $0.1$ is impossible on normalised vectors. The variance terms therefore act on raw vectors, and cosine comparisons may use normalised copies.

**Theorem 6.3 (information retained for an endpoint).** Let $X$, $Y$ and the actions lie in standard Borel spaces, let $Z=h(X)$ be measurable, and let the loss $\ell(a,Y)\in[0,M]$ be measurable. Assume measurable approximate Bayes rules exist with arbitrarily small excess risk. With $R_X^\star$ and $R_Z^\star$ the optimal risks given $X$ and given $Z$, and $I$ the conditional mutual information in nats,
$$
0\ \le\ R_Z^\star-R_X^\star\ \le\ M\sqrt{2\,I(X;Y\mid Z)} .
$$

*Proof.* Replacing $P(Y\mid x)$ by $P(Y\mid h(x))$ changes the expected loss of any fixed action by at most $M$ times their total variation distance. Comparing two optimal actions uses this twice, so the excess risk is at most $2M\,\mathbb{E}\operatorname{TV}(P_{Y\mid X},P_{Y\mid Z})$. Pinsker's inequality and Jensen's inequality bound this by $2M\sqrt{\mathbb{E}\operatorname{KL}(P_{Y\mid X}\mid P_{Y\mid Z})/2}=M\sqrt{2I(X;Y\mid Z)}$. The lower bound holds because every rule that uses $Z$ also uses $X$. Infima are handled by approximate minimisers. ∎

The theorem concerns optimal risks under a bounded loss. It does not bound the error of a trained predictor, and an unbounded loss such as a Huber loss on an unbounded range is outside it.

**Example 6.4 (zero prediction loss, unbounded information loss).** Let $X=(U,Y)$ with $U$ independent of a finite-valued $Y$. Let $h(X)=U$, and let the prediction target and the predictor both equal $U$. The prediction loss is zero and $U$ may have a full-rank covariance. Yet $I(X;Y\mid h(X))=H(Y)$, which grows without bound as the alphabet of $Y$ grows. A representation can predict its chosen target exactly and discard another endpoint entirely.

A small prediction loss therefore does not bound the conditional information. A population cross-entropy for a categorical endpoint is at least $H(Y\mid h(X))$, which bounds $I(X;Y\mid h(X))$ from above, but an empirical cross-entropy needs a generalisation argument for the selected predictor and data.

### Decoder pullback metric and common descent {#sec_s1_decoder}

A step in the latent space can change the decoded molecule by unequal amounts in different directions, so the guidance of the full system measures a step by its effect on decoded features. This section proves that the resulting metric is positive definite (Proposition 7.1) and that the preconditioned gradient is the steepest direction (Theorem 7.2). It bounds the error of the linear solve and of the linear model (Propositions 7.3 and 7.4), covers rotation (Proposition 7.5) and states what a common descent direction guarantees (Proposition 7.7, Theorem 7.8). {{REF:figS_math}} and {{REF:figS_guidance}} illustrate the metric and the common direction.

Let $h_\phi:\mathbb{R}^D\to\mathbb{R}^P$ collect differentiable dimensionless decoded features, with Jacobian $J_h$. Let $W_h\succeq0$ hold fixed feature weights and $\tau_{\mathrm{ridge}}>0$ be a ridge. Put $A=W_h^{1/2}J_h$. The metric and its squared length are
$$
G_\phi=J_h^\top W_hJ_h+\tau_{\mathrm{ridge}}I_D,\qquad \|v\|_{G_\phi}^2=\|Av\|_2^2+\tau_{\mathrm{ridge}}\|v\|_2^2 .
$$
The first term is the linearised displacement of the weighted features. The ridge covers directions that the features do not see.

**Proposition 7.1 (spectral bounds).** For every $v$, $\tau_{\mathrm{ridge}}\|v\|^2\le v^\top G_\phi v\le(\tau_{\mathrm{ridge}}+\|A\|_2^2)\|v\|^2$. Hence $G_\phi\succ0$ and $\|G_\phi^{-1}\|_2\le1/\tau_{\mathrm{ridge}}$.

*Proof.* The squared length gives the lower bound by dropping its first nonnegative term, and the operator-norm inequality gives the upper bound. The inverse norm is the reciprocal of the smallest eigenvalue. ∎

A very small ridge amplifies gradient error in directions the features do not see, and a large ridge removes the preconditioning. The smallest and largest eigenvalue estimates are therefore recorded on validation states.

**Theorem 7.2 (steepest direction).** For $G\succ0$ and a differentiable utility $U$, $\max_{\|d\|_G\le1}\nabla U^\top d=\sqrt{\nabla U^\top G^{-1}\nabla U}$. When $\nabla U\ne0$ the maximum is attained at $d^\star=G^{-1}\nabla U/\sqrt{\nabla U^\top G^{-1}\nabla U}$.

*Proof.* Put $z=G^{1/2}d$, so $\|z\|_2\le1$ and $\nabla U^\top d=(G^{-1/2}\nabla U)^\top z$. Cauchy–Schwarz gives the maximum, attained when $z$ is parallel to $G^{-1/2}\nabla U$. ∎

The direction $G^{-1}\nabla U$ is a natural gradient of a statistical family only if $G$ is the Fisher information of that family. The pullback metric measures declared feature displacement, and calling it Fisher would need a probabilistic derivation that is not made here.

**Proposition 7.3 (inverse products and residuals).** (a) $(A^\top A+\tau_{\mathrm{ridge}}I)^{-1}g=\tau_{\mathrm{ridge}}^{-1}g-\tau_{\mathrm{ridge}}^{-1}A^\top(AA^\top+\tau_{\mathrm{ridge}}I_P)^{-1}Ag$. (b) If $\widehat{d}$ is any approximate solution of $G_\phi d=g$ with residual $r=g-G_\phi\widehat{d}$, then $\|\widehat{d}-G_\phi^{-1}g\|_2\le\|r\|_2/\tau_{\mathrm{ridge}}$.

*Proof.* (a) is the Woodbury identity. (b) $\widehat{d}-G_\phi^{-1}g=-G_\phi^{-1}r$, and Proposition 7.1 bounds the norm. ∎

The bound in (b) concerns the linear solve and not the decoded molecule, whose validity is checked after the step.

**Proposition 7.4 (linearisation remainder and trust radius).** If $J_h$ is $L_J$-Lipschitz in operator norm on the segment from $q$ to $q+\delta$, then
$$
\|h_\phi(q+\delta)-h_\phi(q)-J_h(q)\delta\|\le\tfrac12L_J\|\delta\|^2,\qquad
\|W_h^{1/2}\{h_\phi(q+\delta)-h_\phi(q)\}\|\le\|A\delta\|+\tfrac12\|W_h^{1/2}\|\,L_J\|\delta\|^2 .
$$
If $\|\delta\|_{G_\phi}\le\Delta$, then $\|\delta\|_2\le\Delta/\sqrt{\tau_{\mathrm{ridge}}}$ and $\|A\delta\|\le\Delta$, so the weighted displacement is at most $\Delta+\|W_h^{1/2}\|L_J\Delta^2/(2\tau_{\mathrm{ridge}})$.

*Proof.* Write $h(q+\delta)-h(q)=\int_0^1J_h(q+t\delta)\delta\,\mathrm{d}t$, subtract $J_h(q)\delta$, use $\|J_h(q+t\delta)-J_h(q)\|\le tL_J\|\delta\|$ and integrate. Multiply by $W_h^{1/2}$ and apply the triangle inequality. The trust statements follow from the squared length. ∎

The quadratic term shows why a step that satisfies its linearised metric limit can leave the intended feature ball. The decoded displacement is therefore evaluated after each step, and the step is shortened when it is too large.

**Proposition 7.5 (equivariance and padding).** Let the state transform by an orthogonal representation $\rho_g$, and the features by an orthogonal representation $\sigma_g$ with $h_\phi(\rho_gq,gc)=\sigma_gh_\phi(q,c)$. If $\sigma_g^\top W_h\sigma_g=W_h$, then $G_\phi(\rho_gq,gc)=\rho_gG_\phi(q,c)\rho_g^\top$, and $G_\phi^{-1}\nabla U$ is equivariant for every invariant differentiable $U$. A feature map must also factor through the active state, $h_{\mathrm{pad}}(q_{\mathrm{pad}})=h_e(S_eq_{\mathrm{pad}})$ with $S_e$ the selector of active coordinates. A ridge added in padded storage would give padding an artificial geometry, so the metric is built in the packed state and only the resulting vector is scattered back.

*Proof.* Differentiating the feature relation gives $J_h(\rho_gq,gc)=\sigma_gJ_h(q,c)\rho_g^\top$. Substituting in the definition of $G_\phi$ and using $\sigma_g^\top W_h\sigma_g=W_h$ and $\rho_g^\top\rho_g=I$ gives the first claim. Lemma 2.7 gives the second. ∎

**Proposition 7.6 (density conventions).** If a model declares the Riemannian volume $\mathrm{d}\mathrm{vol}_G=\sqrt{\det G_\phi}\,\mathrm{d}q$, a Lebesgue density $p_L$ and a Riemannian density $p_G$ satisfy $p_L=p_G\sqrt{\det G_\phi}$, so $\log p_G=\log p_L-\tfrac12\log\det G_\phi$. The Riemannian divergence is $\operatorname{div}_Gv=(\det G)^{-1/2}\partial_i\big((\det G)^{1/2}v^i\big)$.

*Proof.* The two densities describe the same probability on the same set, so $p_L\,\mathrm{d}q=p_G\,\mathrm{d}\mathrm{vol}_G$. ∎

Using $\operatorname{div}_G$ in a likelihood formula while the base density is Lebesgue mixes two reference measures. The Methods use $G_\phi$ as a preconditioner and keep the Lebesgue density of the intrinsic chart.

A common direction is a step that improves all utilities to first order. It is the point of smallest length in the convex hull of the preconditioned gradients, and the origin in that hull means that no such step exists at this state.

For $n_f$ scaled losses $\widetilde{f}_i=(f_i-b_i)/r_i$ with offsets $b_i$ and scales $r_i>0$, let $g_i=\nabla\widetilde{f}_i$, $a_i=G_\phi^{-1}g_i$ and $H_{ij}=g_i^\top G_\phi^{-1}g_j$. Let $\lambda^\star$ minimise $\tfrac12\lambda^\top H\lambda$ over the simplex $\Delta_{n_f}$, and put $w=\sum_i\lambda^\star_ia_i$.

**Proposition 7.7 (projection inequality).** For every $i$, $g_i^\top w=\langle a_i,w\rangle_{G_\phi}\ge\|w\|_{G_\phi}^2$, with equality when $\lambda^\star_i>0$.

*Proof.* The conditions for the simplex problem are $H\lambda-\nu\mathbf{1}-\mu=0$, $\mathbf{1}^\top\lambda=1$, $\lambda,\mu\ge0$ and $\lambda_i\mu_i=0$. Row $i$ gives $(H\lambda)_i=\nu+\mu_i\ge\nu$. Multiplying by $\lambda^\top$ and using complementarity gives $\lambda^\top H\lambda=\nu$. Now $(H\lambda)_i=\langle a_i,w\rangle_{G_\phi}$ and $\lambda^\top H\lambda=\|w\|_{G_\phi}^2$. Equality holds where $\mu_i=0$. ∎

**Theorem 7.8 (one step lowers every loss).** Let each $\widetilde{f}_i$ have an $L_i$-Lipschitz gradient near $q$ and let $w\ne0$ satisfy Proposition 7.7. Then $\widetilde{f}_i(q-hw)\le\widetilde{f}_i(q)-h\|w\|_{G_\phi}^2+\tfrac12L_ih^2\|w\|_2^2$. For any $c\in(0,1)$, the common Armijo condition $\widetilde{f}_i(q-hw)\le\widetilde{f}_i(q)-ch\|w\|_{G_\phi}^2$ holds for every $i$ whenever $0<h\le\min_i2(1-c)\|w\|_{G_\phi}^2/(L_i\|w\|_2^2)$ and the step stays in the neighbourhood.

*Proof.* The descent lemma gives $\widetilde{f}_i(q-hw)\le\widetilde{f}_i(q)-hg_i^\top w+\tfrac12L_ih^2\|w\|_2^2$. Use $g_i^\top w\ge\|w\|_{G_\phi}^2$ and rearrange for the fraction $c$. ∎

Four limits and one related fact apply. If $w=0$, a convex combination of the gradients vanishes, which is first-order Pareto stationarity and not global Pareto optimality. An approximate linear solve, an approximate simplex solution or a later projection requires the inequalities of Proposition 7.7 and Theorem 7.8 to be checked on the realised correction. The weights depend on the state, so the combined field need not be the gradient of one potential. With smooth constraints, a local weak Pareto point satisfies the Karush–Kuhn–Tucker condition $\sum_i\lambda_i\nabla f_i+\sum_j\mu_j\nabla c_j+\sum_k\nu_k\nabla h_k=0$ with $\lambda\in\Delta$ and $\mu_j\ge0$ under a constraint qualification. The condition is necessary and, without convexity, not sufficient. The related fact concerns fixed weights. A linear scalarisation with all weights positive returns a Pareto-optimal point, because a dominating point would lower the weighted sum. A nonconvex frontier has Pareto-optimal points that no weighting reaches (standard, by the supporting-hyperplane argument), and the min-norm direction avoids that limit.

### Numerical error budgets {#sec_s1_numerics}

This section bounds the error of each approximation behind a reported number: the integrator step, the stopping rule of a solver, the finite number of probes or particles, and the rounding of floating-point sums. It shows how the bounds add up for a log density and which refinement test measures each part. The base model relies only on the bound on floating-point sums (Proposition 8.6); the other results support the full system, because the base model integrates no flow and runs no particle method.

**Coupled state and log density.** Let $v(q,t)$ be the field and $d=\nabla\cdot v$ its divergence. The log density $\ell_t$ along a trajectory solves
$$
\frac{\mathrm{d}}{\mathrm{d}t}\begin{bmatrix}q_t\\ \ell_t\end{bmatrix}=\begin{bmatrix}v(q_t,t)\\-d(q_t,t)\end{bmatrix},\qquad\ell_0=\log p_0(q_0),
$$
and $\ell_T$ equals the model log density only for the same trajectory, field and divergence. The production solver integrates both components in one system, or records the interpolation and quadrature error that a separate pass adds. An adaptive solver measures its error in a weighted norm,
$$
\|e\|_{\mathrm{tol}}^2=\frac1{D+1}\Big[\sum_{j=1}^D\Big(\frac{e_{q,j}}{a_{q,j}+r_q|q_j|}\Big)^2+\Big(\frac{e_\ell}{a_\ell+r_\ell|\ell|}\Big)^2\Big],
$$
where $a$ and $r$ are absolute and relative tolerances. If $\ell$ shares one absolute tolerance with a state component, its share of the sum is negligible for large $D$. The solver profile therefore declares separate tolerances for state and log density.

**Theorem 8.1 (discrete Grönwall bound).** Let a one-step method $\Psi_h$ on a grid $t_k=kh$ satisfy $\|\Psi_h(x,t)-\Psi_h(y,t)\|\le(1+Lh)\|x-y\|$, and let its local defect along the exact solution satisfy $\|q(t_{k+1})-\Psi_h(q(t_k),t_k)\|\le Ch^{p+1}$. After $K=T/h$ steps,
$$
\|q(T)-q_K\|\le\begin{cases}(C/L)(e^{LT}-1)\,h^p,&L>0,\\ CT\,h^p,&L=0.\end{cases}
$$

*Proof.* Let $e_k=\|q(t_k)-q_k\|$. Adding and subtracting $\Psi_h(q(t_k),t_k)$ gives $e_{k+1}\le(1+Lh)e_k+Ch^{p+1}$. From $e_0=0$, $e_K\le Ch^{p+1}\sum_{j<K}(1+Lh)^j=Ch^p\{(1+Lh)^K-1\}/L$, and $(1+Lh)^K\le e^{LT}$. For $L=0$ the sum is $K$ equal defects. ∎

The bound is for a fixed-step method with a known defect constant $C$, and the embedded error estimate of an adaptive solver is not that constant. A convergence study halves the tolerance or the largest step and checks the endpoint, the integrated divergence and every statistic that a gate reads. A plateau can mean rounding or trace noise and does not by itself show convergence.

**Proposition 8.2 (projections and events).** If the exact solution stays in a closed convex set $\mathcal{Q}$ and $\Pi_{\mathcal{Q}}$ is the Euclidean projection, then $q_{k+1}=\Pi_{\mathcal{Q}}\{\Psi_h(q_k,t_k)\}$ has no larger error than the unprojected step. If integration stops at a root of $g(q_t,t)=0$ where $\partial_tg+\nabla g^\top v\ne0$, the crossing is transversal and local interpolation can locate it.

*Proof.* The projection is nonexpansive, and $q(t_{k+1})\in\mathcal{Q}$ is its own projection, so $\|\Pi(x)-q(t_{k+1})\|\le\|x-q(t_{k+1})\|$. Transversality is the condition of the implicit function theorem for the crossing time. ∎

Molecular validity sets, with discrete sequence rules and topology changes, are not convex, and their decoder projection can be discontinuous, so formal order does not transfer across such a projection. Projected generation is therefore a separate solver profile whose endpoint distribution is validated directly. A gate on a discontinuous decoded predicate is an admission test after the step and not a solver event.

**Stable sums and entropic transport.** The scaling equations of Section S1.4 and the particle weights are sums of exponentials, and the next statements control their evaluation.

**Lemma 8.3 (log-sum-exp shift).** For finite $z_1,\dots,z_m$ and any $c$, $\log\sum_ie^{z_i}=c+\log\sum_ie^{z_i-c}$. With $c=\max_iz_i$ every shifted term $e^{z_i-c}$ lies in $(0,1]$ and the sum is at least one, so the sum can neither overflow nor underflow to zero. ∎

The scaling equations of Theorem 4.3 are evaluated in this form, for example $a_i=-\tau_{\mathrm{OT}}\varepsilon\log\sum_j\mu_{E,j}\exp\{(b_j-C_{ij})/\varepsilon\}$, with each log-sum-exp shifted by its maximum. When $\varepsilon$ is small, the subtraction of nearly equal primal and dual values can still lose accuracy. The solver therefore reports the absolute primal-dual gap, a scale-normalised gap, the marginal residuals and the plan change, and no one of them replaces the other three.

**Proposition 8.4 (objective gap and plan distance).** Let $\Gamma^\star$ minimise a differentiable $\mu$-strongly convex $F$ on a convex set and let $\widehat\Gamma$ be feasible. Then $F(\widehat\Gamma)-F(\Gamma^\star)\ge\tfrac{\mu}{2}\|\widehat\Gamma-\Gamma^\star\|_{\mathrm{F}}^2$. For the contact objective of Section S1.4, on the set $\{0<\Gamma_{ij}\le\Gamma_{\max}\}$, one valid constant is $\mu=\varepsilon_{\mathrm{OT}}/\Gamma_{\max}$.

*Proof.* Optimality of $\Gamma^\star$ gives $\langle\nabla F(\Gamma^\star),\widehat\Gamma-\Gamma^\star\rangle\ge0$, and strong convexity adds $\tfrac\mu2\|\widehat\Gamma-\Gamma^\star\|^2$. The Hessian of $\varepsilon_{\mathrm{OT}}\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E)$ is $\operatorname{diag}(\varepsilon_{\mathrm{OT}}/\Gamma_{ij})\succeq(\varepsilon_{\mathrm{OT}}/\Gamma_{\max})I$, and the other terms are convex. ∎

The constant depends on an upper bound for the plan entries, and iterates near zero have large curvature. A generic tolerance on plan change cannot be turned into a guarantee on the objective, or the reverse, without such a bound.

**Particle weights.** Particle algorithms add log weights over steps. Set $\ell_k^i=\log\widetilde{w}_{k-1}^i+\log\omega_k$, where $\omega_k$ is the incremental weight of Section S1.4, $\widetilde{w}_{k-1}^i=1/N_{\mathrm{p}}$ after resampling and $\widetilde{w}_{k-1}^i=\bar{w}_{k-1}^i$ when resampling is skipped. Then $\log\bar\ell_k=\operatorname{LSE}(\ell_k^{1:N_{\mathrm{p}}})$ and $\bar{w}_k^i=\exp\{\ell_k^i-\log\bar\ell_k\}$. Subtracting the maximum prevents overflow, but values far below the maximum underflow to zero. The loss is harmless only if the discarded mass is below a declared tolerance.

**Proposition 8.5 (mass lost by truncation).** Let $B\ge0$, let $m=\max_i\ell_i$ and set to zero every term with $\ell_i-m<-B$. If $r$ of the $N$ terms are removed, their normalised total mass is at most $re^{-B}/(1+re^{-B})\le re^{-B}$.

*Proof.* Each removed exponential is below $e^{-B}$ times the largest, and the retained sum contains at least the largest term. ∎

As a numerical illustration, for $r=100$ and $B=40$ the discarded mass is at most $4.2\times10^{-16}$. A weight that is not finite is a typed numerical failure, and replacing it by zero would hide a support or density-ratio error. A complete update checks finiteness before normalisation, positive total mass after it, and the ancestor indices after resampling. If a check fails, the estimate of the normalising constant is withheld.

**Floating-point sums.** The classical forward bound for summation gives the accuracy of long reductions.

**Proposition 8.6 (summation bound).** Let $u$ be the unit roundoff, $\gamma_k=ku/(1-ku)$ and $ku<1$. Sequential floating-point summation of $x_1,\dots,x_n$ satisfies $|\mathrm{fl}(\sum_ix_i)-\sum_ix_i|\le\gamma_{n-1}\sum_i|x_i|$. Pairwise summation has the same form with $\gamma_{\lceil\log_2n\rceil}$.

This is the classical forward bound and is cited. Numerical illustration: for $n=10^6$ terms in FP32 ($u=2^{-24}$) the sequential bound is $\gamma_{n-1}=0.0634$ and the pairwise bound is $\gamma_{20}=1.2\times10^{-6}$. In BF16, $u=2^{-8}$, and the condition $ku<1$ already fails for $n\ge257$. Accumulation is therefore kept in FP32, and the reduction order is fixed where bitwise agreement is required. The base model sums gradients across ranks in FP32 for this reason: the bound is informative there and is not informative in BF16.

Bitwise reproducibility needs a fixed reduction tree, deterministic kernels and fixed random streams. Statistical reproducibility needs independent seeds with stable distributions, and its tolerance is declared before evaluation.

**Assembling a budget.** For a reported log density, a conservative decomposition by the triangle inequality is
$$
|\widehat\ell-\ell|\le E_{\mathrm{state}}+E_{\mathrm{quad}}+E_{\mathrm{trace}}+E_{\mathrm{round}}+E_{\mathrm{chart}},
$$
for the trajectory error propagated into the divergence, the time quadrature, the probe noise, the floating-point reductions and the chart constants. Proposition 3.9 bounds the first two together from the solver defect $\varepsilon_f$ and the divergence error $\varepsilon_d$. Proposition 3.8 gives the variance behind the third. For a guided endpoint statistic, particle error and selection error are added as separate terms and are not folded into the probe term. Each source has its own refinement test.
The ODE state is tested with a tighter tolerance or a smaller largest step, comparing the endpoint state in the intrinsic and decoded metrics. The divergence quadrature is tested with denser or higher-order integration on a fixed trajectory, comparing the integrated log-density correction. The trace estimator is tested with more independent probes and, for a small state, an exact trace, comparing the probe mean, the variance and the exact error. The contact solve is tested with a tighter dual gap and more iterations, comparing the objective, the marginals and the thresholded contacts. The particle approximation is tested with more particles and independent complete repeats, comparing the normaliser, the endpoint statistic, the effective sample size and the ancestry. Floating-point error is tested with wider accumulation and a fixed reduction tree, comparing the residual and the final decision and not one intermediate tensor.

A tolerance is an instruction to an algorithm and is not a measurement of error. Solver tolerances, Sinkhorn stopping thresholds and linear residual targets become evidence only when a refinement study compares the scientific quantities that result. A report therefore gives the configured tolerance and the realised change under refinement.

### Sensitivity and identifiability {#sec_s1_sensitivity}

This section asks which parameters of a model with a finite parameter vector $\vartheta$ and declared observables $\mathcal{O}(\vartheta)=\mathbb{E}_\vartheta T(X)$ can be told apart from data, and how far an output moves when an input moves. The rank of the Jacobian of $\mathcal{O}$ gives a sufficient identifiability test (Theorem 9.1), and the same matrix gives the covariance of a linearised inverse (Proposition 9.2). A selection step is discontinuous and has an exact stability radius (Proposition 9.3). Bounded and Lipschitz observables are insensitive to small changes of a law (Proposition 9.4).

**Definition.** A parameter $\vartheta_0$ is *locally identifiable* through $\mathcal{O}$ if some neighbourhood $U$ of $\vartheta_0$ exists in which $\mathcal{O}(\vartheta)=\mathcal{O}(\vartheta_0)$ implies $\vartheta=\vartheta_0$. Structural identifiability concerns the map $\mathcal{O}$. Practical identifiability also concerns noise, design and sample size.

**Theorem 9.1 (rank condition).** If $\mathcal{O}:\mathbb{R}^p\to\mathbb{R}^r$ is continuously differentiable near $\vartheta_0$, $r\ge p$, and $J_{\mathcal{O}}(\vartheta_0)$ has column rank $p$, then $\vartheta_0$ is locally identifiable through $\mathcal{O}$.

*Proof.* Full column rank means that some $p$ rows of $J_{\mathcal{O}}(\vartheta_0)$ form a nonsingular square matrix. Let $\widetilde{\mathcal{O}}$ keep those components. The inverse function theorem makes $\widetilde{\mathcal{O}}$ one-to-one near $\vartheta_0$. Equal $\mathcal{O}$ implies equal $\widetilde{\mathcal{O}}$, hence equal parameters. ∎

The rank condition is sufficient and not necessary: $\mathcal{O}(\vartheta)=\vartheta^3$ is injective near zero with a zero derivative there. A small singular value of $J_{\mathcal{O}}$ says that some parameter combination changes the observables only weakly to first order. It does not show exact nonidentifiability.

**Proposition 9.2 (covariance of a linearised inverse).** Let $\widehat{\mathcal{O}}=\mathcal{O}(\vartheta_0)+J_{\mathcal{O}}(\vartheta-\vartheta_0)+\epsilon$ with $\mathbb{E}\epsilon=0$, $\operatorname{Cov}(\epsilon)=\Sigma_{\mathcal{O}}$ and $J_{\mathcal{O}}$ of full column rank. The generalised least-squares estimator has covariance $(J_{\mathcal{O}}^\top\Sigma_{\mathcal{O}}^{-1}J_{\mathcal{O}})^{-1}$. If the smallest eigenvalue of $\mathcal{I}_{\mathcal{O}}=J_{\mathcal{O}}^\top\Sigma_{\mathcal{O}}^{-1}J_{\mathcal{O}}$ tends to zero, the largest variance diverges.

*Proof.* The estimator is $(J^\top\Sigma^{-1}J)^{-1}J^\top\Sigma^{-1}\widehat{\mathcal{O}}$ plus a constant, and its covariance follows from $\operatorname{Cov}(\epsilon)=\Sigma_{\mathcal{O}}$. The largest eigenvalue of the inverse is the reciprocal of the smallest eigenvalue of $\mathcal{I}_{\mathcal{O}}$. ∎

The matrix $\mathcal{I}_{\mathcal{O}}$ is a design information matrix for the chosen observables. It equals the Fisher information only under a likelihood whose score gives the same expression. A new observable adds information only along a direction that the others constrain weakly, so designs are compared by the eigenvectors of $\mathcal{I}_{\mathcal{O}}$ and not by its trace.

**Proposition 9.3 (stability of a top-$N$ set).** Let sorted scores satisfy $S_{(1)}\ge\dots\ge S_{(M)}$ and let the margin be $\Delta_{\mathrm{sel}}=S_{(N)}-S_{(N+1)}>0$. If every perturbation obeys $\|\delta S\|_\infty<\Delta_{\mathrm{sel}}/2$, the selected set is unchanged.

*Proof.* For a selected $i$ and an unselected $j$, $S_i-S_j\ge\Delta_{\mathrm{sel}}$. After the perturbation $(S_i+\delta S_i)-(S_j+\delta S_j)\ge\Delta_{\mathrm{sel}}-2\|\delta S\|_\infty>0$. ∎

An admission indicator $A=\mathbf{1}\{S\ge\tau\}$ breaks the smooth delta method. If $S$ has a density $f_S$ continuous at $\tau$, then $\mathrm{d}\,\mathbb{P}(S\ge\tau)/\mathrm{d}\tau=-f_S(\tau)$, so a high density at the threshold makes the yield sensitive even when the score is accurate. When the margin $\Delta_{\mathrm{sel}}$ is small, uncertainty is propagated by rerunning the whole selector on bootstrap or posterior score draws.

**Proposition 9.4 (bounded and Lipschitz observables).** If $\operatorname{TV}(P,Q)\le\delta$ and $a\le T\le b$, then $|\mathbb{E}_PT-\mathbb{E}_QT|\le(b-a)\delta$. If $T$ is $L_T$-Lipschitz under the ground metric of the Wasserstein distance $W_1$, then $|\mathbb{E}_PT-\mathbb{E}_QT|\le L_TW_1(P,Q)$.

*Proof.* Scale $T$ to $f=(T-a)/(b-a)\in[0,1]$. The variational definition of total variation gives $|\mathbb{E}_Pf-\mathbb{E}_Qf|\le\delta$. The second bound is the Kantorovich–Rubinstein duality for Lipschitz functions, used as stated. ∎

### Standing of the results {#sec_s1_status}

Every result in this supplement is proved in full for the stated conditions, except Theorem 4.14, which is given as a sketch, and the classical theorems that are used as stated and marked cited. These are the Markov property of the reversed process (Theorem 3.6), the Wasserstein duality (Section S1.5), the Woodbury identity and the Karush–Kuhn–Tucker condition (Section S1.7), the summation bound (Proposition 8.6) and the Kantorovich–Rubinstein duality (Proposition 9.4).

Theorem 4.7 establishes unbiased normaliser estimation with carried weights. Theorem 4.10 gives the exact-twist result. Example 4.8 and Propositions 4.12 and 4.13 distinguish unbiasedness from convergence and describe the limitations of systematic resampling. The kernel, potential and horizon are written $\mathsf{K}_j$, $\Psi_j$ and $M$ throughout.
