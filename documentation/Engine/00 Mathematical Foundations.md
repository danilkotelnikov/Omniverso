# Mathematical Foundations

Omniverso treats molecular design as transport on a masked, geometric, partially latent state space. The mathematical core comprises four layers: a probability path, a field that moves samples along the path, a decoder that maps the transported state to sequence and all-atom structure, and controlled evaluation rules for guidance, portfolio construction, and evidence.

~~~mermaid
flowchart TD
    B["Base state q₀"] --> P["Probability path pᵤ"]
    C["Condition c"] --> F["Transport field fθ"]
    P --> F
    F --> Q["Endpoint state q₁"]
    Q --> D["Sequence and all-atom decoder"]
    D --> E["Fixed-horizon evaluation"]
~~~

The continuous-normalizing-flow layer maps a tractable base law through an ordinary differential equation. Conditional flow matching supplies a regression objective for the field that avoids integrating that ODE at every training example. [1]

> [!abstract] How to read this note
> A displayed equality is either a definition, a direct derivation shown nearby, or a result followed immediately by its complete local source object. Every design parameter is named with its units. Every density is tied to the measure and state space with respect to which it is defined.

## 1. State, masks, shapes and units

### 1.1 Molecular variables

Let $L_{\max}$ be the padded residue count. The active-decoding, transported-state and sequence-design masks satisfy

$$
d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}},
\qquad
d_{\mathrm{res}},e_{\mathrm{res}},m_{\mathrm{res}}
\in\{0,1\}^{L_{\max}}.
$$

Their cardinalities are

$$
n_m=\sum_i m_{\mathrm{res},i},\qquad
n_e=\sum_i e_{\mathrm{res},i},\qquad
n_d=\sum_i d_{\mathrm{res},i}.
$$

$\preceq$ denotes componentwise order on the binary masks.

$m_{\mathrm{res}}$ selects residues assembled by the decoder, $e_{\mathrm{res}}$ selects residues in the transported coordinate and latent state, and $d_{\mathrm{res}}$ selects amino-acid identities that may change. A residue in $e_{\mathrm{res}}\setminus d_{\mathrm{res}}$ may move geometrically while its token remains clamped. Active positions outside $e_{\mathrm{res}}$ are conditioning data: stored in the full padded arrays, carrying zero velocity and zero transport loss, absent from the transported density. Rows outside $m_{\mathrm{res}}$ are padding.

> [!important] Support contract
> The stochastic continuous state is packed only from rows selected by $e_{\mathrm{res}}$. The full $L_{\max}$-row tensors are implementation storage. This distinction gives the density full-dimensional support on its declared Euclidean coordinate chart.

Let $s_m\in\mathcal A^{n_m}$ be the assembled active sequence, $s_d$ its designable entries and $s_{m\setminus d}^{c}$ the clamped entries supplied by $c$. Padded storage uses a sentinel outside this stochastic sequence state. The Atom37 mask

$$
M_{\mathrm{atom}}(s_m)\in\{0,1\}^{n_m\times37}
$$

marks valid atom slots. Its 36-column slice excluding $\mathrm C\alpha$ is denoted $M_{\neg\mathrm C\alpha}(s_m)$.

The molecular variables are

$$
\begin{aligned}
s_m&\in\mathcal A^{n_m} &&\text{active amino-acid identities},\\
x&\in\mathbb R^{L_{\max}\times3} &&\mathrm C\alpha\text{ coordinate storage in ångströms},\\
x_{\neg\mathrm C\alpha}&\in\mathbb R^{L_{\max}\times36\times3} &&\text{other Atom37 coordinate storage in ångströms},\\
z&\in\mathbb R^{L_{\max}\times8} &&\text{dimensionless per-residue latent storage}.
\end{aligned}
$$

The eight-dimensional latent and the decoder shapes follow the partially latent protein representation in which $\mathrm C\alpha$ coordinates remain explicit while sequence and other atoms are decoded from a fixed-width residue latent. [2]

The transported raw state is $q_{\mathrm{raw}}=(x_{C\alpha,e},z_e)$, where the subscript denotes packing by $e_{\mathrm{res}}$. Define the state schema

$$
\mathcal S_{\mathrm{state}}
=(L_{\max},m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}},g).
$$

The direct generation condition $c$ carries variables that remain fixed and are consumed by the model during a solve: rows selected by $m_{\mathrm{res}}-e_{\mathrm{res}}$, antigen coordinates, epitope record, framework coordinates, chain identifiers, residue numbering, and admitted conditioning features. Panel-wide evidence settings, portfolio budgets, platform metadata, and reporting policy belong to the campaign record outside the denoiser input. State schema $\mathcal S_{\mathrm{state}}$, condition $c$, packing order, and associated digests jointly determine the probability space. Conditioning variables lie outside the transported density.

The operator $\operatorname{vec}_e$ packs rows selected by $e_{\mathrm{res}}$ in state schema order; $\operatorname{vec}_m$ does the same for $m_{\mathrm{res}}$.

### 1.2 Coordinate-gauge profiles and intrinsic coordinates

Let $R_e\in\{0,1\}^{3n_e\times3L_{\max}}$ select $x_{C\alpha,e}=R_e\operatorname{vec}(x)$. The run card chooses one coordinate-gauge profile $g$.

**Unanchored monomer profile.** This profile applies when $e_{\mathrm{res}}=m_{\mathrm{res}}$ and the solve has no antigen, fixed framework or external coordinate frame. Choose the residue basis

$$
B_e\in\mathbb R^{n_e\times(n_e-1)},\qquad
B_e^\top B_e=I_{n_e-1},\qquad
B_eB_e^\top=I_{n_e}-\frac1{n_e}\mathbf1\mathbf1^\top.
$$

The state schema fixes the transported-residue order and constructs $B_e$ deterministically under a registered Helmert or QR convention with fixed column signs. The basis-construction identifier and digest travel with every checkpoint, so packing, likelihood evaluation, and replay share one chart.

Set

$$
A_0=B_e^\top\otimes I_3,\qquad
o_0=0,\qquad
y_x=A_0(x_{C\alpha,e}-o_0)\in\mathbb R^{3n_e-3}.
$$

$A_0^\top y_x$ is the center-of-mass-free representative. The coordinate dimension is $d_x=3n_e-3$.

**Context-anchored profile.** Any antigen- or fixed-framework-conditioned solve, and every solve with $\operatorname{supp}(e_{\mathrm{res}})\subsetneq\operatorname{supp}(m_{\mathrm{res}})$, uses a registered context frame $(R_c,a_c)$ with $R_c\in\mathrm{SO}(3)$ and $a_c\in\mathbb R^3$. Define

$$
A_1=I_{n_e}\otimes R_c^\top,\qquad
o_1=\mathbf1_{n_e}\otimes a_c,\qquad
y_x=A_1(x_{C\alpha,e}-o_1)\in\mathbb R^{3n_e}.
$$

Equivalently, $y_{x,i}=R_c^\top(x_{C\alpha,i}-a_c)$ for each transported residue. The coordinate dimension is $d_x=3n_e$, and translation relative to the registered context remains in the state.

Writing $A_g,o_g$ for the selected pair gives

$$
y_x=A_g(x_{C\alpha,e}-o_g),\qquad
A_gA_g^\top=I_{d_x},\qquad
x_{C\alpha,e}^{(g)}=o_g+A_g^\top y_x.
$$

$x_{C\alpha,e}^{(g)}$ is the registered gauge representative: center-of-mass-free for the unanchored profile and expressed in the physical context frame after the inverse anchored transform.

For an unanchored monomer, the global rigid-motion action is $x_i\mapsto Rx_i+t$, with $R\in\mathrm{SO}(3)$ and $t\in\mathbb R^3$; the gauge removes $t$. In a context-anchored task, a global augmentation transforms antibody and context together, and their relative translation remains. Rotation equivariance requires the coordinate field to transform with the jointly rotated inputs. Geometry-aware protein flows exploit this separation of translational and rotational structure. [3,4]### 1.3 Nondimensionalisation

Let $\ell_0>0$ be a registered coordinate scale in ångströms, and let $\mu_z\in\mathbb R^8$ and $\sigma_z\in\mathbb R_{>0}^8$ be latent-channel location and scale estimates computed on the training partition. Define

$$
\bar y_x=\frac{y_x}{\ell_0},\qquad
\bar z_{ir}=\frac{z_{ir}-\mu_{z,r}}{\sigma_{z,r}},\qquad
\bar z_e=\operatorname{vec}_e(\bar z),\qquad
\bar q=\big(\bar y_x,\bar z_e\big)\in\mathbb R^D,
$$

with

$$
D=d_x+8n_e
=
\begin{cases}
11n_e-3,&g=\text{unanchored monomer},\\
11n_e,&g=\text{context anchored}.
\end{cases}
$$

The implementation state is $q\equiv\bar q$; the bar is retained in this chapter to keep nondimensional quantities visible.

Every entry of $\bar q$ is dimensionless. Fields $f(\bar q,u,c)$ have units of dimensionless state per unit master-time. Physical transported coordinates are restored as $x_{C\alpha,e}^{(g)}=o_g+A_g^\top(\ell_0\bar y_x)$; conditioned rows are then merged from $c$. The latent channels use their inverse standardisation. The base law is written $p_0(\bar q\mid\mathcal S_{\mathrm{state}},c)$ on the profile-specific space $\mathbb R^D$.

The default registered base law is

$$
\bar y_{x,0}\sim\mathcal N(0,I_{d_x}),\qquad
\operatorname{vec}_e(\bar z_0)\sim\mathcal N(0,I_{8n_e}),
$$

with independent blocks. An alternative base law carries its identifier and normalized density in the state schema.

> [!example] Counting the transported degrees of freedom
> For $n_e=130$ transported residues, the latent block has $8(130)=1040$ dimensions. An eligible unanchored monomer has $3(129)=387$ coordinate dimensions and $D=1427$. A context-anchored solve has $390$ coordinate dimensions and $D=1430$ because relative translation remains in the state. If the padded object contains $n_m=150$ decoded residues, the remaining $20$ active rows are supplied through $c$ and add no dimensions to $\bar q$.

### 1.4 Notation used throughout

| Symbol | Meaning | Shape or units |
|---|---|---|
| $m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}}$ | decoded-presence, transported-state and sequence-design masks | $\{0,1\}^{L_{\max}}$ with $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$ |
| $u\in[0,1]$ | master integration variable | dimensionless |
| $t_x(u),t_z(u)$ | coordinate and latent schedules | dimensionless |
| $\bar q_u$ | intrinsic, nondimensional transported state | $\mathbb R^D$ |
| $p_u(\bar q\mid\mathcal S_{\mathrm{state}},c)$ | density on the profile-specific intrinsic state | inverse intrinsic volume |
| $f_\theta(\bar q,u,c)$ | master-time velocity | $\mathbb R^D$ per unit $u$ |
| $U(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}})$ | utility, with larger values preferred | dimensionless |
| $G_\phi(\bar q,c_{\mathrm{gen}},c_{\mathrm{guide}})$ | decoder-feature metric | $\mathbb R^{D\times D}$ |
| $\kappa(u)$ | guidance gain | dimensionless after scaling |
| $\Gamma$ | soft contact plan | $\mathbb R_+^{n_R\times n_E}$ |
| $\rho_{\mathrm{OT}},\varepsilon_{\mathrm{OT}}$ | marginal and entropic OT weights after cost scaling | dimensionless |
| $\eta$ | entropic risk aversion after utility standardisation | dimensionless |
| $N$ | fixed portfolio size | positive integer |

The symbol $u$ is reserved for the master clock; $s_m$ denotes the assembled sequence state. The contact plan is $\Gamma$, leaving $G_\phi$ exclusively for the decoder metric.

## 2. Probability paths and continuous transport

A probability path is a family of densities $\{p_u(\cdot\mid\mathcal S_{\mathrm{state}},c)\}_{u\in[0,1]}$ on the profile-specific intrinsic state. The base density under the same schema and condition is tractable; the endpoint density is fitted to the empirical distribution after conditioning and masking. The pair $(\mathcal S_{\mathrm{state}},c)$ is suppressed in equations where it remains fixed. A sufficiently regular field $f_u:\mathbb R^D\to\mathbb R^D$ defines the flow

$$
\frac{\mathrm{d}}{\mathrm{d}u}\psi_u(\bar q_0)=f_u\big(\psi_u(\bar q_0)\big),
\qquad \psi_0(\bar q_0)=\bar q_0.
$$

When this flow pushes $p_0(\cdot\mid g,c)$ to $p_u(\cdot\mid g,c)$, the density and field satisfy

$$
\partial_u p_u(\bar q)+\nabla_{\bar q}\!\cdot\!\big(p_u(\bar q)f_u(\bar q)\big)=0.
$$

This continuity equation is the local conservation law for probability mass. Existence of a unique flow follows under the usual ODE regularity assumptions, such as measurability in time and local Lipschitz continuity in state with suitable growth control. Continuous normalizing flows rest on this pushforward construction. [1]

> [!intuition] A density is a moving crowd
> Imagine points spread along a line. The field gives every point a velocity. Where neighbouring points move together, density is preserved locally; where trajectories separate, density falls; where they converge, density rises. The divergence in the continuity equation measures that local expansion or compression.

> [!example] One-dimensional transport
> Let $f_u(q)=-q$ and $q_0=2$. Solving $\mathrm dq/\mathrm du=-q$ gives $q_u=2e^{-u}$, so $q_1=2/e\approx0.736$. Two initial values keep their order and their separation contracts by $e^{-1}$. The probability density rises by the reciprocal factor along this one-dimensional contraction.

Sampling remains random through $\bar q_0\sim p_0$. Conditional on the initial state, condition, parameters and numerical settings, the ODE trajectory is determined.

## 3. Conditional flow matching

### 3.1 Marginal field from conditional paths

Let $\bar q_1\sim p_{\mathrm{data}}$ and choose a tractable conditional path $p_u(\bar q\mid\bar q_1,c)$ with a conditional velocity $b_u(\bar q\mid\bar q_1,c)$. The marginal path is

$$
p_u(\bar q\mid c)=\int p_u(\bar q\mid\bar q_1,c)
p_{\mathrm{data}}(\bar q_1\mid c)\,\mathrm{d}\bar q_1.
$$

Where $p_u(\bar q\mid c)>0$, its generating field is the posterior average

$$
b_u(\bar q,c)=
\mathbb E\!\left[
b_u(\bar q\mid\bar q_1,c)
\mid \bar q_u=\bar q,c
\right].
$$

Under the positivity and integrability assumptions stated for conditional flow matching, the conditional and marginal squared-error objectives have the same parameter gradient:

$$
\begin{aligned}
\mathcal L_{\mathrm{FM}}(\theta)
&=\mathbb E\left[\|v_\theta(\bar q_u,u,c)-b_u(\bar q_u,c)\|_2^2\right],\\
\mathcal L_{\mathrm{CFM}}(\theta)
&=\mathbb E\left[\|v_\theta(\bar q_u,u,c)-b_u(\bar q_u\mid\bar q_1,c)\|_2^2\right],\\
\nabla_\theta\mathcal L_{\mathrm{FM}}(\theta)
&=\nabla_\theta\mathcal L_{\mathrm{CFM}}(\theta).
\end{aligned}
$$

The expectation in $\mathcal L_{\mathrm{CFM}}$ samples endpoint, time, and conditional intermediate directly. This is the simulation-free training statement; ODE integration occurs during generation and likelihood evaluation. [1]

### 3.2 Gaussian conditional path

For

$$
\bar q_u=\alpha(u)\bar q_1+\sigma(u)\zeta,
\qquad \zeta\sim\mathcal N(0,I_D),\qquad \sigma(u)>0,
$$

take $\alpha(0)=0$ and $\sigma(0)=1$ for the standard-Gaussian base. An exact-data endpoint uses $\alpha(1)=1$ and the limit $\sigma(1)=0$; a registered $\sigma(1)=\sigma_{\min}>0$ instead defines a Gaussian-smoothed endpoint. The training manifest records which endpoint convention supplies the target law. On the interior where $\sigma(u)>0$, differentiation at fixed $(\bar q_1,\zeta)$ gives

$$
\frac{\mathrm{d}\bar q_u}{\mathrm{d}u}
=\alpha'(u)\bar q_1+\sigma'(u)\zeta.
$$

Substitute $\zeta=(\bar q_u-\alpha(u)\bar q_1)/\sigma(u)$:

$$
b_u(\bar q_u\mid\bar q_1)=
\frac{\sigma'(u)}{\sigma(u)}\bar q_u+
\left(\alpha'(u)-\frac{\sigma'(u)}{\sigma(u)}\alpha(u)\right)\bar q_1.
$$

The ratio $\sigma'/\sigma$ is evaluated where $\sigma>0$; endpoint implementations use an algebraically stable parameterization or exclude singular endpoints from the training-time sampler. Gaussian probability paths and their conditional fields form the canonical flow-matching construction. [1]

### 3.3 Paired linear path

For a sampled base–endpoint pair $(\bar q_0,\bar q_1)$, define

$$
\bar q_u=(1-u)\bar q_0+u\bar q_1.
$$

Direct differentiation yields

$$
b_u(\bar q_u\mid\bar q_0,\bar q_1)=\bar q_1-\bar q_0.
$$

The conditional target is constant along that sampled line. The learned marginal field remains a posterior average over every pair that can reach the same intermediate state. Minibatch optimal-transport coupling changes the pairing distribution and therefore changes that posterior average. [3]

A registered comparison profile may learn endpoint-preserving nonlinear interpolants

$$
\bar q_{u,\eta}=(1-u)\bar q_0+u\bar q_1
+u(1-u)\phi_{u,\eta}(\bar q_0,\bar q_1).
$$

Metric Flow Matching fits $\eta$ by minimizing expected kinetic energy under a smooth data-dependent Riemannian metric, then regresses the vector field along the learned paths with the corresponding metric norm. The comparison profile records its metric, Riemannian volume convention, endpoint coupling, interpolant family and optimization result as a single object. [4]

> [!example] A paired calculation
> Take $\bar q_0=(-1,2)$, $\bar q_1=(3,0)$ and $u=0.25$. Then $\bar q_u=(0,1.5)$ and the target velocity is $(4,-2)$. Advancing by $\Delta u=0.1$ under this constant conditional velocity gives $(0.4,1.3)$, exactly the point on the same segment at $u=0.35$.

### 3.4 Profile-normalized block loss

For packed coordinate and latent block-clock residuals

$$
r_x\in\mathbb R^{d_x},\qquad
r_z\in\mathbb R^{8n_e},
$$

define

$$
\|r\|_{g,e,\lambda}^2
=\frac{\lambda_x}{d_x}\|r_x\|_2^2
+\frac{\lambda_z}{8n_e}\|r_z\|_2^2,
$$

where $\lambda_x,\lambda_z>0$ are dimensionless registered weights. Each term is divided by the dimension of its transported coordinate chart. Any implementation adapter that scatters these heads into padded storage sets rows outside $e_{\mathrm{res}}$ to zero. Batches with $n_e=0$ or $d_x=0$ are rejected at collation.

## 4. One master clock and two schedules

The coordinate and latent blocks may evolve at different rates while sharing one ODE. Let

$$
t_x,t_z:[0,1]\to[0,1]
$$

be absolutely continuous, nondecreasing schedules with $t_x(0)=t_z(0)=0$ and $t_x(1)=t_z(1)=1$. The paired paths in intrinsic coordinates are

$$
\begin{aligned}
\bar y_{x,u}&=(1-t_x(u))\bar y_{x,0}+t_x(u)\bar y_{x,1},\\
\bar z_{e,u}&=(1-t_z(u))\bar z_{e,0}+t_z(u)\bar z_{e,1}.
\end{aligned}
$$

Their master-time derivatives exist almost everywhere and are

$$
\frac{\mathrm{d}\bar y_{x,u}}{\mathrm{d}u}=t_x'(u)(\bar y_{x,1}-\bar y_{x,0}),
\qquad
\frac{\mathrm{d}\bar z_{e,u}}{\mathrm{d}u}
=t_z'(u)(\bar z_{e,1}-\bar z_{e,0}).
$$

The model exposes block-clock velocity heads conditioned on $(\bar q_u,t_x(u),t_z(u),c)$ and packed in the selected coordinate profile:

$$
v_\theta^x\in\mathbb R^{d_x},\qquad
v_\theta^z\in\mathbb R^{8n_e}.
$$

For the linear block paths, the schedule-time training targets are

$$
b_{t_x}^x=\bar y_{x,1}-\bar y_{x,0},
\qquad
b_{t_z}^z=\bar z_{e,1}-\bar z_{e,0}.
$$

Training compares the packed heads with these targets through the profile-normalized loss in §3.4. The state schema unpacker expands $v_\theta^x$ with $A_g^\top$ and scatters both blocks through $e_{\mathrm{res}}$ for padded consumers; all other rows are zero.

The master-time ODE applies the chain rule exactly once:

$$
\frac{\mathrm{d}\bar q}{\mathrm{d}u}
=f_\theta(\bar q,u,c)
=
\begin{bmatrix}
t_x'(u)\,v_\theta^x(\bar q,t_x(u),t_z(u),c)\\
t_z'(u)\,v_\theta^z(\bar q,t_x(u),t_z(u),c)
\end{bmatrix}.
$$

The heads learn velocity per unit block clock. The schedule derivatives convert those velocities to velocity per unit master-time during sampling, editing and divergence evaluation. A partially latent model can condition its denoiser on separate coordinate and latent interpolation times and can discretise the two blocks differently. [2]

> [!example] Two schedules at the same master-time
> Set $t_x(u)=2u-u^2$ and $t_z(u)=u^2$. At $u=0.25$, the coordinate schedule is $0.4375$, the latent schedule is $0.0625$, and their rates are $t_x'=1.5$, $t_z'=0.5$. For one-dimensional endpoint differences $\bar y_{x,1}-\bar y_{x,0}=2$ and $\bar z_{e,1}-\bar z_{e,0}=4$, the block-clock targets are $2$ and $4$. Multiplication by the schedule derivatives gives master-time contributions $3$ and $2$. The example separates schedule position, block-clock velocity and master-time velocity.

## 5. Partially latent factorisation and decoder

Let $y_e=x_{\neg\mathrm C\alpha,e}$ denote the non-$\mathrm C\alpha$ coordinates of transported residues. After reconstructing $(x_{C\alpha,e},z_e)$ from $q=\bar q$, the mixed decoder law factorises as

$$
\begin{aligned}
&p_{\theta,\phi}(q,s_m,M_{\mathrm{atom}},y_e\mid c)\\
&\quad=p_\theta(q\mid c)\,
p_\phi(s_d\mid x_{C\alpha,e},z_e,c)\,
\delta_{s_{m\setminus d}^{c}}(s_{m\setminus d})\,
\delta_{M_{\mathrm{atom}}(s_m)}(M_{\mathrm{atom}})\,
p_\phi(y_e\mid s_m,M_{\mathrm{atom}},
x_{C\alpha,e},z_e,c).
\end{aligned}
$$

$\delta_{s_{m\setminus d}^{c}}$ clamps supplied tokens and $\delta_{M_{\mathrm{atom}}(s_m)}$ places a point mass on the deterministic Atom37 mask after the assembled sequence is known. The last factor is a density over atom coordinates of transported residues that are present under $M_{\mathrm{atom}}$; absent slots and rows in $m_{\mathrm{res}}-e_{\mathrm{res}}$ are excluded from its Lebesgue reference measure. The first sequence factor uses counting measure on the admissible $s_d$ state space.

The density $p_\theta(q\mid c)$ is defined in dimensionless intrinsic coordinates. Its raw-coordinate counterpart is

$$
p_\theta^{\mathrm{phys}}(y_x,z_e\mid c)
=
\frac{p_\theta(\bar q\mid c)}
{\ell_0^{d_x}\displaystyle\prod_{r=1}^{8}\sigma_{z,r}^{\,n_e}}.
$$

The denominator is the absolute Jacobian determinant of the coordinate and latent rescaling. It is used whenever decoder terms expressed in physical ångström coordinates are combined with the transported density.

$p_{\theta,\phi}^{\mathrm{phys}}$ denotes the same mixed decoder chain with $p_\theta(q\mid c)$ replaced by $p_\theta^{\mathrm{phys}}(y_x,z_e\mid c)$ and all decoder inputs obtained through the inverse state schema map.

A decoder adapter may expose

$$
\ell_{\phi,d}(x_{C\alpha,e},z_e,c)\in\mathbb R^{n_d\times20},
\qquad
\mu_{\phi,e}(s_m,M_{\mathrm{atom}},q,c)
\in\mathbb R^{n_e\times36\times3},
$$

where $\ell_{\phi,d}$ are logits for designable tokens and $\mu_{\phi,e}$ are sequence-conditioned coordinate means for transported residues. The full padded implementation may scatter these arrays to $L_{\max}$ rows; the probability law remains defined on the packed objects above. La-Proteina reports a categorical/Gaussian partially latent decoder, an eight-dimensional residue latent and separate coordinate and latent denoiser outputs. [2]

> [!intuition] What the latent stores
> The explicit coordinate block locates each residue backbone. The latent supplies eight continuous numbers per residue from which the decoder reconstructs amino-acid identity and the residue-dependent atom pattern. A leucine and a glycine can share the same transported width even though their decoded side chains contain different numbers of atoms.

The displayed joint density is evaluable at a specified $q$ when all continuous factors are normalized with respect to their declared measures. Holding the physical intrinsic coordinate $y_x$ fixed and integrating over the transported latent gives

$$
p_{\theta,\phi}^{\mathrm{decoded}}
\!\left(y_x,s_m,M_{\mathrm{atom}},y_e\mid c\right)
=\int
p_{\theta,\phi}^{\mathrm{phys}}
\!\left(y_x,z_e,s_m,M_{\mathrm{atom}},y_e\mid c\right)
\,\mathrm{d}z_e.
$$

This is a density with respect to $d_x$-dimensional Lebesgue measure in the profile chart. Reporting the gauge representative $x_{C\alpha,e}^{(g)}=o_g+A_g^\top y_x$ uses the induced profile-chart measure on its affine image; the unanchored image has dimension $3n_e-3$.

Reports identify whether a number is a dimensionless transported-state log density, a physical-coordinate joint latent-variable log density or a bound or estimate of the decoded marginal.

### 5.1 Latent covariance floor for the predictive layer

The Interface-JEPA layer of [[Engine/04 Interface-JEPA Predictive Layer]] §2 pins the latent covariance through two auxiliary losses on a batch $\{h^{(b)}\}_{b=1}^{B}\subset\mathbb R^d$: a per-dimension variance hinge $\mathcal L_{\mathrm{var}}=\tfrac1d\sum_i\max(0,\tau-s_i)$ with $s_i=\sqrt{[\hat\Sigma]_{ii}+\delta}$, and an off-diagonal covariance penalty $\mathcal L_{\mathrm{cov}}=\tfrac1d\sum_{i\ne j}[\hat\Sigma]_{ij}^{2}$. Here $\hat\Sigma=(B-1)^{-1}\sum_b(h^{(b)}-\bar h)(h^{(b)}-\bar h)^\top$ is the unbiased sample covariance.

> [!theorem] Proposition P1(a)* (latent-covariance lower eigenvalue)
> Fix $\tau>0$, $\delta>0$, $\eta\ge 0$, $\kappa\ge 0$. Suppose
> **(H1)** $\mathcal L_{\mathrm{var}}(\theta)\le\eta$;
> **(H2)** $\mathcal L_{\mathrm{cov}}(\theta)\le\kappa$;
> **(H3)** $B\ge d+1$.
> Then
> $$
> \lambda_{\min}(\hat\Sigma)\ \ge\ (\tau-d\eta)_+^{\,2}-\delta-\sqrt{(d-1)\,\kappa}.
> $$

The proof combines Weyl's inequality [21] with two elementary lemmas: a linear-hinge concentration $\min_i[\hat\Sigma]_{ii}\ge(\tau-d\eta)_+^{\,2}-\delta$, and a trace argument on the hollow off-diagonal $O$: its eigenvalues sum to zero, so $\|O\|_2\le\sqrt{(d-1)/d}\,\|O\|_F\le\sqrt{(d-1)\kappa}$ (tighter than the Frobenius bound $\sqrt{d\kappa}$ by a factor $\sqrt{(d-1)/d}$). The row-Gershgorin bound gives only $\sqrt{d(d-1)\kappa}$. Executable verification is at [`.xtalk/verify-p1.py`](.xtalk/verify-p1.py) and its sweep record at [`.xtalk/verify-p1-sweep.csv`](.xtalk/verify-p1-sweep.csv).

(H3) is necessary. $\hat\Sigma$ has rank at most $B-1$; at $B\le d$ the minimum eigenvalue is zero identically and no positive bound can hold, so any use of P1(a)* on batches smaller than $d+1$ is inadmissible.

The linear factor $d\eta$ on the variance side is tight: a one-coordinate adversary absorbing the entire hinge budget attains equality in the diagonal term. The off-diagonal factor $\sqrt{(d-1)\kappa}$ is *not* tight in the worst case — a hollow symmetric matrix cannot saturate the row-norm bound simultaneously in every entry — but it is the best bound available from (H2) alone, so tightening it requires further structural assumptions on the coordinate distribution.

The chair's earlier form used $(\tau-\sqrt{d\eta})^{2}-\delta-\sqrt{d(d-1)\kappa}$, which is refuted by the fully collapsed batch $h_b=0$ at $d=2,\tau=3,\eta=2.99$: the true $\lambda_{\min}(\hat\Sigma)=0$ but the earlier form predicts $0.3075$. See `.xtalk/verify-p1.py::sol_p1a_counterexample`.

**Feasibility frontier.** For a target margin $\lambda_0\ge 0$, the admissible pairs $(\eta,\kappa)$ form a *curve*, not a rectangle. Rearranging the bound gives two one-sided ceilings:
$$
\kappa\ \le\ \frac{\bigl((\tau-d\eta)_+^{\,2}-\delta-\lambda_0\bigr)_+^{\,2}}{d-1},
\qquad
\eta\ \le\ \frac{\bigl(\tau-\sqrt{\delta+\sqrt{(d-1)\kappa}+\lambda_0}\bigr)_+}{d}.
$$
Each is a ceiling on one variable at a fixed value of the other; the two single-variable ceilings are not simultaneously attainable at their respective maxima. A rectangle $(\eta,\kappa)\le(\eta^{\max}(\kappa=0),\kappa^{\max}(\eta=0))$ has its upper-right corner *outside* the feasible region, and picking that corner returns a negative bound. Certifying $\lambda_0$ requires a *joint* choice along the frontier.

At the numerical operating regime $\tau=1$, $\delta=10^{-4}$, $d=256$, $\lambda_0=0.1$, the frontier admits $\eta^{\max}(\kappa=0)=2.67\times 10^{-3}$ and $\kappa^{\max}(\eta=0)\approx 3.18\times 10^{-3}$ (exactly $0.8999^{2}/255$); the corner $(2.67\times 10^{-3},3.18\times 10^{-3})$ evaluates to bound $\approx-0.8$. The full sweep at [`.xtalk/verify-p1-sweep.csv`](.xtalk/verify-p1-sweep.csv) shows the bound is non-vacuous at $d\le 256$ and $\eta,\kappa\lesssim 10^{-3}$; at $d\ge 1024$ it demands $\eta\lesssim 10^{-4}$, near the edge of typical training precision.

**Gate consequence.** F-J3 as registered in [[Benchmarking/03 Falsifier registry]] tests *median* per-dimension variance and a rank proxy. Neither implies the minimum-eigenvalue floor of P1(a)*: on a half-collapsed representation ($d=256$, half the coordinates at variance $10^{-8}$) the median clears any reasonable floor while the true $\lambda_{\min}(\hat\Sigma)\approx 6.6\times 10^{-9}$. The tightening is registered in [[Engine/04 Interface-JEPA Predictive Layer]] §6.1.

## 6. Discrete sequence generators

Some operations, including fixed-backbone maturation, may evolve the design tokens directly. Let $\mathcal S_d(c)$ be the admissible assignments to positions selected by $d_{\mathrm{res}}$, including format and clamping constraints. For $r,r'\in\mathcal S_d(c)$, let

$$
Q_u^{\mathrm{seq}}(r,r')\ge0\quad(r\ne r'),\qquad
Q_u^{\mathrm{seq}}(r,r)=-\sum_{r'\ne r}Q_u^{\mathrm{seq}}(r,r')
$$

be a continuous-time Markov-chain rate matrix. The row sums vanish and each off-diagonal rate has units of inverse master-time. The forward equation is

$$
\frac{\mathrm{d}}{\mathrm{d}u}p_u(r')
=\sum_{r\in\mathcal S_d(c)}p_u(r)Q_u^{\mathrm{seq}}(r,r').
$$

Clamped tokens lie outside $\mathcal S_d(c)$ and are joined with the design state to form $s_m$. Continuous coordinate flow and categorical jump generators can be combined through generator superposition when their domains and conditioning are declared. Discrete flow models apply this construction to multimodal protein co-design, and generator matching provides the common Markov-generator formulation. [8,7]### 6.1 Decoded chirality statistic

For a decoded non-glycine residue, the ordered improper torsion

$$
\chi_i=\operatorname{dihedral}(N_i,C_{\alpha i},C_i,C_{\beta i})\in(-\pi,\pi]
$$

is measured in radians. The atom order, periodic wrapping and reference sign for the L configuration are fixed in the stereochemistry contract. A chirality error is counted per eligible residue; domain-level intervals resample domains as independent units. This separates angular units, residue denominators and domain-level uncertainty.

## 7. Stochastic interpolants and the score channel

A stochastic interpolant adds a Gaussian bridge variable to a differentiable endpoint interpolation:

$$
\bar q_u=\mathcal I(u,\bar q_0,\bar q_1)+\gamma(u)\zeta,
\qquad \zeta\sim\mathcal N(0,I_D),
$$

with $\mathcal I(0,\bar q_0,\bar q_1)=\bar q_0$, $\mathcal I(1,\bar q_0,\bar q_1)=\bar q_1$, $\gamma(0)=\gamma(1)=0$ and $\gamma(u)>0$ for $0<u<1$. Let $p_u$ be the density of $\bar q_u$. Its velocity is

$$
b(u,q)=
\mathbb E\!\left[
\partial_u \mathcal I(u,\bar q_0,\bar q_1)+\gamma'(u)\zeta
\mid \bar q_u=q
\right],
$$

and its score is

$$
\nabla_q\log p_u(q)=
-\frac1{\gamma(u)}
\mathbb E[\zeta\mid\bar q_u=q],
\qquad 0<u<1.
$$

Both identities follow from the stochastic-interpolant construction under its smoothness and integrability assumptions. [5]

For fixed endpoints, the Gaussian conditional kernel has

$$
\nabla_q\log p(q\mid\bar q_0,\bar q_1)
=-\frac{q-\mathcal I(u,\bar q_0,\bar q_1)}{\gamma(u)^2}
=-\frac{\zeta}{\gamma(u)}.
$$

Averaging this conditional score under the posterior of the endpoints given $q$ yields the displayed marginal-score identity. A score-enabled implementation trains a denoising head $\widehat\zeta_\theta(q,u,c)\approx\mathbb E[\zeta\mid\bar q_u=q,c]$ and computes

$$
\operatorname{score}_\theta(q,u,c)
=-\frac{\widehat\zeta_\theta(q,u,c)}{\gamma(u)}.
$$

Near the endpoints, the denoising parameterization avoids placing $1/\gamma(u)$ inside the regression target; the division is performed in solver regions where the score is required and $\gamma$ is bounded away from zero. Velocity and score have separate regression objectives in the stochastic-interpolant framework. [5]

For any scalar diffusion coefficient $\epsilon(u)\ge0$, the same one-time marginals satisfy the forward Fokker–Planck equation associated with

$$
\mathrm{d}\bar Q_u=
\left[b(u,\bar Q_u)+\epsilon(u)\nabla_{\bar q}\log p_u(\bar Q_u)\right]\mathrm{d}u
+\sqrt{2\epsilon(u)}\,\mathrm{d}W_u.
$$

Here $W_u$ is Brownian motion in the intrinsic dimension $D$, and $\epsilon$ has units of squared dimensionless state per unit master-time. The shared-marginal statement uses the matched velocity and score of the same interpolant. [5]

> [!derivation] Why the added score preserves the marginal equation
> The SDE density obeys
>
> $$
> \partial_u p=-\nabla\!\cdot[(b+\epsilon\nabla\log p)p]+\epsilon\Delta p.
> $$
>
> Since $(\nabla\log p)p=\nabla p$, the last two terms cancel:
>
> $$
> -\nabla\!\cdot(\epsilon\nabla p)+\epsilon\Delta p=0.
> $$
>
> The remaining equation is $\partial_u p=-\nabla\!\cdot(bp)$, the transport equation generated by $b$.

## 8. Conditioning and controlled transport

### 8.1 Learned conditional field

Direct model conditions available during training enter the base field:

$$
\frac{\mathrm{d}\bar q_u}{\mathrm{d}u}
=f_\theta(\bar q_u,u,c_{\mathrm{gen}}).
$$

The generation condition includes antigen coordinates in the registered frame, chain identifiers, an epitope specification and the fixed-framework context; state masks remain in $\mathcal S_{\mathrm{state}}$. A time-dependent property head $U_\psi(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}})$ is trained on the same corruption-time convention used by the generator, so its gradient is defined at intermediate states. The steering condition identifies admitted heads, gains, negative-design members, feature weights and trust limits.

### 8.2 Test-time guidance

The controlled ODE field is

$$
\widetilde f(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}})=
f_\theta(\bar q,u,c_{\mathrm{gen}})
+\kappa(u;c_{\mathrm{guide}})
G_\phi(\bar q,c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1}
\nabla_{\bar q}U_\psi
(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}}).
$$

$U_\psi$ is dimensionless after its registered calibration transform, $G_\phi$ is dimensionless after the feature scaling in §10, and $\kappa(u)$ is dimensionless. Positive $\kappa$ moves in the local direction of increasing utility under the decoder-feature metric. This controlled field defines its own pushforward distribution.

> [!example] Reading a guidance vector
> Suppose a two-dimensional state has $\nabla U=(2,1)$ and $G=\operatorname{diag}(4,1)$. Then
>
> $$
> G^{-1}\nabla U=(0.5,1).
> $$
>
> The first coordinate is four times more expensive in the decoded-feature geometry, so the preconditioner reduces that component. With $\kappa=0.2$, the guidance contribution is $(0.1,0.2)$ per unit master-time.

### 8.3 Scope of the controlled drift

Let $\widetilde\psi_u$ solve the controlled field of §8.2. Its endpoint law is the pushforward

$$
\widetilde p_1=(\widetilde\psi_1)_\#p_0.
$$

Guidance defines the pushforward generated by the registered controlled drift. Fixed-horizon matched runs estimate endpoint enrichment, geometry change and solver sensitivity. A particular tilted-target interpretation requires a registered path-measure derivation for that target.

**Open correctness item.** The controlled-pushforward branch has no correctness proposition. §9 below proves a finite-particle theorem for the *stochastic* twisted-SMC path under an absolute-continuity hypothesis; distinct deterministic ODE kernels are Dirac measures on different solver updates and are generally mutually singular, so §9's Theorem 1 does not apply. A pushforward-side correctness statement for the deterministic-guidance profile of §8.2 remains open; the empirical fixed-horizon matched runs of this section are the operative diagnostic in the meantime.

## 9. Sequential Monte Carlo for a stochastic guided path

This interface uses a registered stochastic transition profile with overlapping proposal and base support, such as the score-enabled SDE in §7. Distinct deterministic ODE kernels are Dirac measures on different solver updates and are generally mutually singular. Deterministic guidance is evaluated through the controlled pushforward in §8.

Choose solver checkpoints

$$
0=u_0<u_1<\cdots<u_M=1.
$$

Let $\mathsf K_j(q_{j-1},\mathrm{d}q_j)$ be the registered base transition kernel from $u_{j-1}$ to $u_j$, and let $\Psi_j(q_{j-1},q_j)\ge0$ be a potential encoding the desired path or terminal weighting. The unnormalised path measure is

$$
\gamma_M(\mathrm{d}q_{0:M}\mid\mathcal S_{\mathrm{state}},c)=
p_0(\mathrm{d}q_0\mid\mathcal S_{\mathrm{state}},c)
\prod_{j=1}^{M}
\mathsf K_j(q_{j-1},\mathrm{d}q_j)\,\Psi_j(q_{j-1},q_j).
$$

A twisted proposal uses another kernel $\mathsf R_j(q_{j-1},\mathrm{d}q_j)$. Whenever

$$
\mathsf K_j(q_{j-1},\cdot)\ll \mathsf R_j(q_{j-1},\cdot),
$$

the incremental importance factor is

$$
\omega_j(q_{j-1},q_j)=
\Psi_j(q_{j-1},q_j)
\frac{\mathrm{d}\mathsf K_j(q_{j-1},\cdot)}{\mathrm{d}\mathsf R_j(q_{j-1},\cdot)}(q_j).
$$

Initial particles have $w_0^{(k)}=1/N_{\mathrm p}$. Before step $j$, the ancestry and carried weights are defined by

$$
(a_k,\widetilde w_{j-1}^{(k)})=
\begin{cases}
(k,w_{j-1}^{(k)}),&\text{without resampling},\\
(A_k,1/N_{\mathrm p}),\quad
A_{1:N_{\mathrm p}}\sim\mathcal R_{\mathrm{resamp}}(\bar w_{j-1}),
&\text{after resampling}.
\end{cases}
$$

The registered resampling law $\mathcal R_{\mathrm{resamp}}$ may be multinomial, residual, stratified or systematic and records its random seed. Its offspring counts satisfy $\mathbb E[N_i\mid\bar w_{j-1}]=N_{\mathrm p}\bar w_{j-1}^{(i)}$.

The proposal draws $q_j^{(k)}\sim \mathsf R_j(q_{j-1}^{(a_k)},\cdot)$ and updates

$$
w_j^{(k)}
=\widetilde w_{j-1}^{(k)}
\omega_j(q_{j-1}^{(a_k)},q_j^{(k)}).
$$

Resampling therefore transfers ancestry according to the normalized previous weights and resets the new pre-increment weights to equality. Without resampling, the accumulated importance weight is carried forward. This Radon–Nikodym ratio is the algebraic correction for changing the proposal kernel.

**The normaliser increment must carry the previous weights.** Write the per-step factor as
$$
\bar\ell_j=\sum_{k}\beta_{j-1}^{(k)}\,\omega_j\!\left(q_{j-1}^{(a_k)},q_j^{(k)}\right),
$$
using the *normalized carried* weights $\beta_{j-1}^{(k)}=\widetilde w_{j-1}^{(k)}\big/\sum_l\widetilde w_{j-1}^{(l)}$ of the particles that enter step $j$. They equal $1/N_{\mathrm p}$ immediately after a resampling step and $\bar w_{j-1}^{(k)}$ when resampling is skipped. After resampling the increment reduces to the unweighted mean $N_{\mathrm p}^{-1}\sum_k\omega_j$, which is why the unweighted form appears in the literature — it is the post-resampling special case, not the general one. Because the schedule of §9.2 is adaptive and *permits skipping resampling*, the general form is the one that must be implemented: on a step where resampling is skipped, the weights entering $\bar\ell_j$ are not uniform, and the unweighted mean is biased. Exact enumeration makes the size of the error concrete. Take $p_0$ uniform on $\{0,1\}$, identity kernel and resampling map, $\Psi_1=\Psi_2=(1,2)$, $N_{\mathrm p}=2$, resampling skipped. The four equally likely initial clouds give unweighted products $1,\,2.25,\,2.25,\,4$ with expectation $2.375$, against the target $\mathbb E[\Psi_1\Psi_2]=2.5$; the carried-weight estimator returns $2.5$ exactly. With identity kernels and no resampling the bias of the unweighted product is $-(1-1/N_{\mathrm p})\operatorname{Cov}(\Psi_1(X),\Psi_2(X))$. It is low when the potentials of successive steps are positively correlated, as here, and high when they are negatively correlated: $\Psi_1=(1,2)$, $\Psi_2=(2,1)$ gives $2.125$ against $2$. The error is confined to mixed clouds — on $(0,0)$ and $(1,1)$ both forms agree — and it destroys the unbiasedness that Theorem 1 establishes, so this is a correctness requirement rather than a refinement. Any change to the resampling schedule must be re-verified by exact enumeration on a no-resampling and a mixed schedule, not by Monte-Carlo agreement alone, since the bias is small enough to hide inside sampling noise. At finite $N_{\mathrm p}$, the weighted particle cloud is an empirical approximation to the specified path measure. The twisted-diffusion sampler of Wu et al. supplies the algorithmic construction adapted here [6].

> [!theorem] Proposition P2 Theorem 1 (unbiasedness of the unnormalised estimator)
> Let $\hat Z_M:=\prod_{j=1}^{M}\bar\ell_j$ with the carried-weight increment $\bar\ell_j=\sum_{k}\beta_{j-1}^{(k)}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$ defined above, which reduces to $N_{\mathrm p}^{-1}\sum_{k}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$ on a step immediately following resampling, and let $\hat\gamma_M(\varphi):=\hat Z_M\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$ be the unnormalised particle measure evaluated at bounded measurable $\varphi$. Assume
> **(H1)** $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$ on the reachable support (stated above);
> **(H2)** $\omega_j\le\bar\omega<\infty$ for $\mathsf R_j$-a.e. $q_j$;
> **(H3)** offspring counts are mean-unbiased, $\mathbb E[N_i\mid\bar w_{j-1}]=N_{\mathrm p}\bar w_{j-1}^{(i)}$ (stated above).
> Then for every $N_{\mathrm p}\ge 1$ and every $\mathcal G_{j-1}$-adapted resampling schedule,
> $$
> \mathbb E[\hat Z_M]=Z_M,
> \qquad
> \mathbb E[\hat\gamma_M(\varphi)]=\gamma_M(\varphi).
> $$

The proof is a tower-of-conditional-expectations induction using the change of variables
$\int\mathsf R_j(q,\mathrm dq')\,\omega_j(q,q')\varphi(q')=\int\mathsf K_j(q,\mathrm dq')\Psi_j(q,q')\varphi(q')$
under (H1) and the mean-unbiasedness (H3) at resampling steps; negative association of offspring counts is *not* required. Del Moral 2004 [17] and Naesseth-Lindsten-Schön 2019 [18] give the canonical presentation of this identity. Executable check: `.xtalk/verify-p2.py` reproduces $\mathbb E[\hat Z_M]=2/3$ within Monte-Carlo standard error across $N_{\mathrm p}\in\{10,100,1000,10000\}$ on the analytically tractable 1-D Gaussian construction of that file.

The unnormalised estimator is the object this section's run record stores, in the field `log_normalizer_estimate`. Theorem 1 licenses reporting $\hat Z_M$ — the field **after exponentiation** — as an unbiased estimate of $Z_M$. It does **not** license calling the logarithm an unbiased estimate of $\log Z_M$, and an earlier revision of this sentence did exactly that. By Jensen's inequality $\mathbb E[\log\hat Z_M]\le\log\mathbb E[\hat Z_M]=\log Z_M$, with equality only for a degenerate estimator, so the log estimate is biased low. Concretely, for $\hat Z$ equally likely on $\{1/3,1\}$: $\mathbb E[\hat Z]=2/3$, $\mathbb E[\log\hat Z]=-0.5493061443$, $\log\mathbb E[\hat Z]=-0.4054651081$, a bias of $-0.1438410362$. A single log estimate is therefore a downward-biased point estimate, not a certified lower bound on $\log Z_M$; a lower bound requires a concentration statement this section does not supply.

> [!warning] Normalized-estimator bias has no operational a-priori constant
> The self-normalized estimator $\hat\eta_M(\varphi)=\hat\gamma_M(\varphi)/\hat Z_M$ needs two further hypotheses for consistency:
> **(H4)** offspring counts are negatively associated in the Joag-Dev-Proschan sense [22];
> **(H5)** offspring deviations $\Delta_i=N_i-N_{\mathrm p}\bar w^{(i)}$ satisfy, for all large $N_{\mathrm p}$ and uniformly over all normalised weight vectors $\bar w$ (hence for every ordering of the particles), $\sup_{\bar w}\sum_i\mathbb E[\Delta_i^2]\le r_{N_{\mathrm p}}N_{\mathrm p}$ and $\sum_{N_{\mathrm p}}\sup_{\bar w}\mathbb P[\max_i|\Delta_i|>r_{N_{\mathrm p}}]<\infty$, for some sequence $r_{N_{\mathrm p}}=o(N_{\mathrm p}/\log N_{\mathrm p})$ (little-o), in the sense of Gerber-Chopin-Whiteley 2019 [19] Theorem 1 (H2).
> Under (H1)–(H5), an earlier revision gave the explicit constant $c(\bar\omega,M)=4\bar\omega^{2}\sum_{j=1}^{M}\bar Z_j^{-2}$ in the bound
> $|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|\le c(\bar\omega,M)\|\varphi\|_\infty/N_{\mathrm p}$.
> That bound is false. Take $\mathsf K_j=\mathsf R_j=\mathrm{id}$ on $\{0,1\}$, $G_j(1)=1$, $G_j(0)=\tfrac12$ for $j\le M=12$, $\mathbb P(X_0{=}1)=2^{-12}$, $N_{\mathrm p}=4096$ and multinomial resampling, which satisfies (H1)–(H5). The bias of $\hat\eta_M(\mathbf 1_{\{1\}})$ is at least $0.13$ (`.xtalk/regression-p2t3-sol.py`), and the constant gives $0.042$. In practice $c(\bar\omega,M)$ is either infinite (when the proposal-to-base weight ratio is unbounded) or astronomical (a shift of $0.5$ in a Gaussian of scale $0.5$ evaluated at $|q|\le 6$ already gives $\bar\omega\approx 2\times 10^9$). Under a resampler that satisfies (H1)–(H4) but violates (H5) at $r_{N_{\mathrm p}}=\Theta(N_{\mathrm p})$, a Bernoulli-space construction (`.xtalk/proof-p2.md` §Theorem 4) drives the realised bias to a flat $1/4$ across $N_{\mathrm p}\in\{10,\dots,10000\}$; the a-priori constant then covers the observed bias only through a continuation-semigroup factor that inflates it by roughly $6.6\times 10^{5}$. A valid a-priori constant therefore exists and is not usable as an error budget. This is proved rather than measured: the semigroup amplification the earlier constant ignored is exactly what makes any a-priori constant loose.

**Operative error budget.** Run $R\ge 32$ independent SMC replicates from independent seeds, form the across-replicate mean $\bar\eta=R^{-1}\sum_r\hat\eta_M^{(r)}(\varphi)$, and report the empirical standard error $\sqrt{\mathrm{Var}(\hat\eta_M)/R}$ together with a 95% percentile interval. The empirical scan on the Bernoulli construction of `.xtalk/verify-p2.py` measures $R=8$ at standard error $0.1429$ (interval still covers the target, i.e. fails to detect a $1/4$ bias), $R=32$ at $0.0499$ (excludes the target), $R=128$ at $0.0263$ (excludes the target decisively). The $R\ge 32$ floor is the measured operational minimum. Effective sample size $\mathrm{ESS}_j$ is integrand-blind (a high ESS can accompany a wildly biased estimate; Elvira-Martino-Robert 2022 [20]) and genealogy-blind (in the Bernoulli construction every $\mathrm{ESS}_j=N_{\mathrm p}$ while realised bias is $1/4$), so ESS is a diagnostic rather than an error budget.

> [!warning] Resampler-law audit: systematic resampling fails (H4)
> The registered resampling laws admitted above are multinomial, residual, stratified and systematic. Multinomial, residual and stratified resamplers satisfy (H4) [19, Corollaries 1 and 2]. All four satisfy (H5), with different rates $r_{N_{\mathrm p}}$:
>
> | Law | (H4) | Order of $r_{N_{\mathrm p}}$ that (H5) needs, worst case over $\bar w$ |
> |---|---|---|
> | Multinomial | yes | of order $\sqrt{N_{\mathrm p}\log N_{\mathrm p}}$ (at equal weights alone, $\log N_{\mathrm p}/\log\log N_{\mathrm p}$) |
> | Residual | yes | of order $\log N_{\mathrm p}/\log\log N_{\mathrm p}$ |
> | Stratified | yes | bounded ($r_{N_{\mathrm p}}=2$ works) |
> | Systematic | **no** | bounded ($r_{N_{\mathrm p}}=1$ works) |
>
> The second-moment half of (H5) holds with $r_{N_{\mathrm p}}=1$ for all four laws, which is why a bounded rate is sometimes quoted. The summable-tail half rules out a bounded rate for multinomial and residual resampling: at equal weights the largest multinomial offspring count grows like $\log N_{\mathrm p}/\log\log N_{\mathrm p}$, so $\mathbb P[\max_i|\Delta_i|>r]\to1$ for every fixed $r$. All four rates are $o(N_{\mathrm p}/\log N_{\mathrm p})$. Systematic resampling on *unordered* particles does **not** satisfy negative association (the shared uniform draw induces positive correlations between offspring counts), so the consistency result of `.xtalk/proof-p2.md` Theorem 2 does not extend to it. Consistency is recovered when the systematic step is applied after ordering particles by an $\mathcal X$-coordinate — a Koksma–Hlawka discrepancy bound then survives — but the corresponding ordering on the packed intrinsic coordinates of §1 is not registered. A run that uses systematic resampling on unordered particles must record the choice and treat its normalized estimator as diagnostic. Verification: `.xtalk/regression-p2res-systematic.py` reproduces the positive correlation $P(O_1{=}1,O_3{=}1)=0.5$ against $P(O_1{=}1)P(O_3{=}1)=0.25$ for $N=4$, $\bar w=(1,1,1,5)/8$.

Let $W_j=\sum_{k=1}^{N_{\mathrm p}}w_j^{(k)}$. A nonfinite value or $W_j=0$ is a hard particle-degeneracy failure. When $0<W_j<\infty$, normalization and the ESS calculation are

$$
\bar w_j^{(k)}=\frac{w_j^{(k)}}{W_j},
\qquad
\mathrm{ESS}_j=\frac1{\sum_{k=1}^{N_{\mathrm p}}(\bar w_j^{(k)})^2}.
$$

The effective sample size lies in $[1,N_{\mathrm p}]$ by the Cauchy–Schwarz inequality and the simplex constraint on the normalized weights.

> [!example] Effective sample size
> With four equal weights $(0.25,0.25,0.25,0.25)$,
>
> $$
> \mathrm{ESS}=1/(4\times0.25^2)=4.
> $$
>
> With $(0.85,0.05,0.05,0.05)$,
>
> $$
> \mathrm{ESS}=1/(0.85^2+3\times0.05^2)\approx1.37.
> $$
>
> The second particle cloud carries almost one effective trajectory despite retaining four stored particles.

The run record stores $N_{\mathrm p}$, checkpoint times, resampling rule, proposal-kernel identifier, potential, log-weight normaliser and ESS threshold. Proposal approximation, field approximation, time discretisation and finite-particle variation are reported as separate error channels.

## 10. Decoder-feature geometry

### 10.1 A differentiable feature map

The decoder in §5 defines a mixed probability law. Guidance geometry uses a separate deterministic soft-token adapter with a declared codomain:

$$
h_\phi:\mathbb R^D\to\mathbb R^P.
$$

For each active residue, define

$$
\pi_{ir}=
\begin{cases}
\operatorname{softmax}(\ell_{\phi,i})_r,
&d_{\mathrm{res},i}=1,\\
\mathbf1\{r=s_{m,i}^{c}\},
&d_{\mathrm{res},i}=0,
\end{cases}
\qquad
\overline M_{ik}=\sum_{r=1}^{20}\pi_{ir}M_{\neg\mathrm C\alpha}(r)_k.
$$

Thus $\overline M\in[0,1]^{n_m\times36}$ is the per-position atom-mask expectation under the registered categorical marginals. Let $E_{\mathrm{aa}}\in\mathbb R^{20\times h}$ be the frozen amino-acid embedding table and set

$$
\widetilde E_i=\sum_{r=1}^{20}\pi_{ir}E_{\mathrm{aa},r}.
$$

One joint soft-token decoder evaluation produces

$$
\widetilde\mu_{\phi,e}
=\operatorname{DecoderMean}_{\phi}
(\widetilde E_m,x_{C\alpha,e},z_e,c_{\mathrm{gen}})
\in\mathbb R^{n_e\times36\times3}.
$$

This deterministic relaxation preserves joint dependence on the assembled sequence. It is a feature-map definition, while hard decoding samples or selects $s_d$, constructs $s_m$, applies $M_{\mathrm{atom}}(s_m)$ and uses the sequence-conditioned coordinate factor in §5.

Assemble $\widetilde\mu_{\phi,m}$ by joining the transported soft means with fixed coordinates from $c_{\mathrm{gen}}$. A superscript $(g)$ expresses every Cartesian feature in the selected coordinate profile; a bar divides it by $\ell_0$. Let $\widetilde\pi_m$ denote $\pi_m$ centered and divided by registered per-channel scales. The feature map is

$$
h_\phi(\bar q,c_{\mathrm{gen}})=
\begin{bmatrix}
\operatorname{vec}_m(\bar x_{C\alpha,m}^{(g)})\\
\operatorname{vec}_m\!\left(
\overline M\odot\bar{\widetilde\mu}_{\phi,m}^{(g)}
\right)\\
\operatorname{vec}_m(\widetilde\pi_m)
\end{bmatrix},
$$

Selection by $m_{\mathrm{res}}$ gives $P=(3+108+20)n_m=131n_m$ scalar features. Conditioned Cartesian rows are inserted as constants, and $\overline M$ is broadcast across the three Cartesian components of each atom slot. Every component of $h_\phi$ is dimensionless. The decoder parameters, embedding table, conditioned rows and clamped tokens are frozen; gradients flow through $\bar q$, the design-token probabilities, $\overline M$ and the soft-token decoder evaluation. The registered adapter records its temperature, feature scales and gradient policy. Its Jacobian is

$$
J_h(\bar q,c_{\mathrm{gen}})
=\frac{\partial h_\phi(\bar q,c_{\mathrm{gen}})}{\partial\bar q}
\in\mathbb R^{P\times D}.
$$

This distinction between the decoder distribution and its continuous feature map gives the Jacobian a well-defined codomain and shape.

### 10.2 Weighted pullback and ridge

Let $W(c_{\mathrm{guide}})\in\mathbb R^{P\times P}$ be symmetric positive semidefinite. It selects interface atoms, sequence features and geometric channels according to the registered steering task. Define

$$
G_\phi(\bar q,c_{\mathrm{gen}},c_{\mathrm{guide}})
=J_h(\bar q,c_{\mathrm{gen}})^\top
W(c_{\mathrm{guide}})J_h(\bar q,c_{\mathrm{gen}})
+\tau_{\mathrm{ridge}} I_D,
\qquad \tau_{\mathrm{ridge}}>0.
$$

Let $\rho(R)$ be the block representation of a joint rotation $R\in\mathrm{SO}(3)$ on the Cartesian feature channels, with the identity action on sequence channels. The Cartesian blocks of $W$ satisfy

$$
W(c_{\mathrm{guide},R})\rho(R)
=\rho(R)W(c_{\mathrm{guide}}),
$$

which is realised by scalar residue or residue-pair weights tensored with $I_3$. Under the jointly rotated generation and steering contexts, the scalar guidance utility is rotation-invariant, so its coordinate gradient transforms covariantly. Together with an equivariant decoder adapter, these contracts give the corresponding covariance of $G_\phi$ and the guided direction. The numerical interface tests joint rotations of state and both contexts.

For every nonzero $v\in\mathbb R^D$,

$$
v^\top G_\phi v
=(J_hv)^\top W(J_hv)+\tau_{\mathrm{ridge}}\|v\|_2^2
\ge\tau_{\mathrm{ridge}}\|v\|_2^2>0.
$$

Thus $G_\phi$ is symmetric positive definite and can be used in linear solves. A smooth deterministic decoder induces the unweighted pullback $J^\top J$; for a stochastic decoder, the expected metric contains the pullbacks of both mean and scale Jacobians. [7]

The task weight $W$ and ridge $\tau_{\mathrm{ridge}} I$ are part of the Omniverso numerical definition. Feature standardisation places channel weights and the ridge on an interpretable common scale. The realised condition number $\kappa(G_\phi)$ is measured at each solve, recorded and checked against its registered ceiling.

> [!example] A decoder with unequal sensitivity
> Let $h(q_1,q_2)=(2q_1,q_2)$, $W=I$ and $\tau_{\mathrm{ridge}}=0.1$. Then
>
> $$
> J_h=\begin{bmatrix}2&0\\0&1\end{bmatrix},\qquad
> G=\begin{bmatrix}4.1&0\\0&1.1\end{bmatrix}.
> $$
>
> For $\nabla U=(1,1)$, the preconditioned direction is
>
> $$
> G^{-1}\nabla U=(1/4.1,1/1.1)\approx(0.244,0.909).
> $$
>
> A change in $q_1$ moves the decoded feature twice as far, so its local quadratic cost is about four times larger.

### 10.3 Trust region and linear solve

The implementation solves $G_\phi v=\nabla U$ with a symmetric positive-definite solver and records its residual. A guided increment $\delta\bar q=h\kappa v$, with solver step $h$, is accepted only when

$$
\|\delta\bar q\|_{G_\phi}
=\sqrt{\delta\bar q^\top G_\phi\delta\bar q}
\le\Delta_G
$$

and the decoded geometry checks remain within their registered limits. This trust region controls use of the local Jacobian approximation. The ridge floor, condition-number ceiling, linear-solve tolerance and feature scales belong to [[Error management/03 Numerical and interface contracts]].

## 11. Contact plans and unbalanced transport

### 11.1 Contact-first factorisation

Let $R_{\mathrm{CDR}}$ contain $n_R$ editable antibody residues and let $E$ contain $n_E$ epitope residues. A soft contact plan is

$$
\Gamma\in\mathbb R_+^{n_R\times n_E}.
$$

The antigen-conditioned model can be organised as

$$
p_\theta(X\mid A,E,F)
=\int p_\theta(X\mid\Gamma,F)\,
p_\theta(\Gamma\mid A,E,F)\,\mathrm{d}\Gamma,
$$

where $A$ is antigen context and $F$ is fixed antibody context. This project factorisation makes the predicted interface an explicit intermediate object shared by conditioning, guidance and evaluation.

Let $\mu_R\in\mathbb R_+^{n_R}$ and $\mu_E\in\mathbb R_+^{n_E}$ be dimensionless exposure masses. They may sum to different values. Let

$$
C_{ij}=C^\mathrm{geom}_{ij}+\beta_{\mathrm{chem}}C^\mathrm{chem}_{ij}
$$

be the dimensionless ground cost after division by a registered cost scale. Both component costs and $\beta_{\mathrm{chem}}$ are recorded. The row and column masses of a plan are

$$
\Gamma_1=\Gamma\mathbf1_{n_E},\qquad
\Gamma_2=\Gamma^\top\mathbf1_{n_R}.
$$

### 11.2 Generalised KL divergence

For nonnegative finite vectors $u,v$ of equal shape, define

$$
\mathrm{KL}(u\mid v)
=\sum_i\left[u_i\log\frac{u_i}{v_i}-u_i+v_i\right].
$$

The conventions are $0\log(0/v)=0$, a positive $u_i$ against $v_i=0$ gives $+\infty$, and a zero $u_i$ contributes $v_i$. This is the generalised KL divergence for positive measures; it remains meaningful when their total masses differ. [8]

### 11.3 Entropic unbalanced objective

The contact plan is obtained from

$$
\begin{aligned}
\mathrm{OT}_{\varepsilon,\rho}(\mu_R,\mu_E)
=\min_{\Gamma\ge0}\;&
\langle\Gamma,C\rangle
+\rho_{\mathrm{OT}}\mathrm{KL}(\Gamma_1\mid\mu_R)\\
&+\rho_{\mathrm{OT}}\mathrm{KL}(\Gamma_2\mid\mu_E)
+\varepsilon_{\mathrm{OT}}\mathrm{KL}(\Gamma\mid\mu_R\otimes\mu_E).
\end{aligned}
$$

$\rho_{\mathrm{OT}}>0$ controls marginal relaxation and $\varepsilon_{\mathrm{OT}}>0$ controls entropic regularisation. $C$ has already been divided by the registered cost scale; $C$, $\rho_{\mathrm{OT}}$, $\varepsilon_{\mathrm{OT}}$, the generalised KL values and the complete objective are dimensionless. The soft marginal penalties allow mass creation and destruction. [16,15]> [!example] A two-by-two plan
> Take $\mu_R=\mu_E=(0.5,0.5)$,
>
> $$
> C=\begin{bmatrix}0&2\\2&0\end{bmatrix},\qquad
> \Gamma=\begin{bmatrix}0.4&0\\0&0.3\end{bmatrix}.
> $$
>
> The transported cost is zero because the plan uses only the diagonal. Both plan marginals are $(0.4,0.3)$, and
>
> $$
> \mathrm{KL}((0.4,0.3)\mid(0.5,0.5))\approx0.0575.
> $$
>
> The product reference has four entries of $0.25$, giving
>
> $$
> \mathrm{KL}(\Gamma\mid\mu_R\otimes\mu_E)\approx0.5427.
> $$
>
> With $\rho_{\mathrm{OT}}=1$ and $\varepsilon_{\mathrm{OT}}=0.1$, this candidate has objective
>
> $$
> 2(0.0575)+0.1(0.5427)\approx0.1693.
> $$
>
> The plan transports mass $0.7$, leaving $0.3$ unmatched in each unit-mass marginal. The two marginal KL terms charge both deficits.

The debiased unbalanced Sinkhorn divergence is a separate comparison statistic. Let $\alpha$ and $\beta$ be positive measures on one common feature space $\mathcal Z$, and build the cross- and self-costs from the same symmetric ground cost $c_{\mathcal Z}(z,z')$. Then

$$
\begin{aligned}
S_{\varepsilon,\rho}(\alpha,\beta)
=\;&\mathrm{OT}_{\varepsilon,\rho}(\alpha,\beta)
-\frac12\mathrm{OT}_{\varepsilon,\rho}(\alpha,\alpha)
-\frac12\mathrm{OT}_{\varepsilon,\rho}(\beta,\beta)\\
&+\frac{\varepsilon}{2}
\big(\mathfrak m(\alpha)-\mathfrak m(\beta)\big)^2,
\end{aligned}
$$

where $\mathfrak m(\alpha)=\sum_i\alpha_i$. Every cross- and self-term uses the same fixed $\rho$, $\varepsilon$ and entropy convention. The final squared-mass term is part of the unbalanced debiasing formula. Under the stated common-space, symmetry, regularity and positive-universal-kernel assumptions, this divergence is nonnegative, definite and convex in each argument separately. [8]

The directional antibody-to-epitope contact objective may use a rectangular chemistry-aware cost $C\in\mathbb R^{n_R\times n_E}$. It generates $\Gamma$ through the unbalanced objective above. A divergence report uses the common-space construction with its own $RR$, $RE$, $ER$ and $EE$ costs; this preserves the hypotheses attached to the divergence theorem.

The scalar

$$
\mathfrak m(\Gamma)
=\sum_{i=1}^{n_R}\sum_{j=1}^{n_E}\Gamma_{ij}
$$

is reported as dimensionless transported contact mass. Buried solvent-accessible surface area is computed separately from decoded atomic geometry and has units of square ångströms. The two measurements can be compared empirically after calibration while retaining their distinct definitions.

The numerical solver uses log-domain scaling, an iteration cap, a residual tolerance and a declared differentiation rule. Scaling algorithms for KL-relaxed unbalanced transport alternate kernel scaling with KL-proximal updates; their convergence statements require the assumptions recorded in the source. [9]

### 11.4 Well-posedness and the regularisation gap

> [!theorem] Proposition P3(a) (existence and uniqueness)
> For $\varepsilon_{\mathrm{OT}}>0$, $\rho_{\mathrm{OT}}>0$, finite $C$, and strictly positive $\mu_R,\mu_E$, the objective $F_{\varepsilon,\rho}$ of §11.3 is proper, lower semicontinuous, strictly convex and coercive on $\Delta_+=\{\Gamma\in\mathbb R^{n_R\times n_E}:\Gamma\ge 0\}$, and admits a unique minimiser $\Gamma^\star_{\varepsilon,\rho}$.

Strict convexity follows from the strict convexity of $\Gamma\mapsto\mathrm{KL}(\Gamma\mid\pi)$ against a strictly positive reference $\pi=\mu_R\otimes\mu_E>0$ (Rockafellar 1970 [23]); coercivity follows from the data-processing bound $\mathrm{KL}(\Gamma\mathbf1\mid\mu_R)\ge s\log(s/\|\mu_R\|_1)-s+\|\mu_R\|_1$ at $s=\|\Gamma\|_1$, whose $\rho s\log s$ term dominates any linear increase in $s$. Attainment then follows from Bauschke-Combettes 2011 [24] Prop. 11.14. Uniqueness collapses at $\varepsilon_{\mathrm{OT}}=0$: the entropic term is what supplies strict convexity in $\Gamma$; without it the pure unbalanced problem is convex but not strictly so, and existence still holds through Chizat-Peyré-Schmitzer-Vialard 2016 [9] Prop. 5. Executable check: `.xtalk/verify-p3.py` reproduces the Sinkhorn plan to $5.5\times 10^{-14}$ across five random dual-potential initialisations at the teaching-campaign scale $n_R=20,n_E=10,\varepsilon=0.1$.

> [!theorem] Proposition P3(b) (regularisation gap)
> With $H(\Gamma)=\mathrm{KL}(\Gamma\mid\mu_R\otimes\mu_E)$ under the generalised-KL convention of §11.2 (the reference-mass term $+\sum_{ij}\pi_{ij}$ is retained), for any minimiser $\Gamma^\star_{0,\rho}$ of $F_{0,\rho}$,
> $$
> 0\ \le\ \mathrm{OT}_{\varepsilon,\rho}(\mu_R,\mu_E)-\mathrm{OT}_{0,\rho}(\mu_R,\mu_E)\ \le\ \varepsilon_{\mathrm{OT}}\,H(\Gamma^\star_{0,\rho}).
> $$
> A convention-independent sandwich is $\varepsilon\,H(\Gamma^\star_{\varepsilon,\rho})\le\mathrm{OT}_{\varepsilon,\rho}-\mathrm{OT}_{0,\rho}\le\varepsilon\,H(\Gamma^\star_{0,\rho})$.

The lower and upper bounds follow from the identity $F_{\varepsilon,\rho}=F_{0,\rho}+\varepsilon H$ and Gibbs' $H\ge 0$ under the retained reference-mass convention. Dropping the $+\sum\pi_{ij}$ term breaks the lower bound: at $\rho=1$, unit marginals and unit-diagonal $C$ the count-measure form of $H$ gives $\mathrm{OT}_{\varepsilon,\rho}-\mathrm{OT}_{0,\rho}\in\{-0.010,-0.100\}$ at $\varepsilon\in\{0.01,0.1\}$, negative in every case. This is a convention issue, not a content one; the generalised-KL statement of §11.2 is the load-bearing definition.

Numerical calibration at the teaching-campaign scale $n_R=20,n_E=10,\rho=1$: the bound is respected at every tested $\varepsilon$ and its ratio to the realised gap approaches unity as $\varepsilon\downarrow 0$ (ratio $0.788$ at $\varepsilon=1.0$; $0.913$ at $\varepsilon=0.1$; $0.964$ at $\varepsilon=0.01$; $0.975$ at $\varepsilon=0.005$; `.xtalk/verify-p3.py::P3b`). Size sensitivity: under unit marginals $H_0\approx n_R n_E$, so at $(n_R,n_E)=(20,10)$ the bound bites at $\varepsilon_{\mathrm{OT}}\lesssim 5\times 10^{-3}$ for a one-unit absolute gap; a deployment interface at $(40,20)$ needs $\varepsilon_{\mathrm{OT}}$ roughly six times smaller to hold the same absolute gap. The operating-regime choice must therefore be recorded per campaign.

> [!warning] P3(c) realisability rounding: the universal statement is withdrawn
> An earlier form claimed $\|\Gamma^\star_{\varepsilon,\rho}-S\|_1\le\phi(\varepsilon,\rho,\|C\|_\infty)$ for some admissible $S$ under valence constraints. The uniform-plan counterexample ($C=0$, $\mu_R=\mu_E=\mathbf 1_n/n$, $\varepsilon=\rho=1$) has $\Gamma^\star_{ij}=1/n^2$ so $\|\Gamma^\star-S\|_1=n+1-2/n$ for any permutation $S$, diverging linearly in $n$ while $\varepsilon$, $\rho$, $\|C\|_\infty$ and the plan mass all remain bounded. Verified numerically: `\|\Gamma^\star-S^{\mathrm{sim}}\|_1\in\{5.60,10.80,20.90,40.95\}$ for $n\in\{5,10,20,40\}$ (`.xtalk/verify-p3.py::counterexample_universal_bound`).

The replacement for P3(c) is a *cost-gap* statement via bipartite $b$-matching LP: the constraint matrix
$\{S:0\le S_{ij}\le 1,\ S\mathbf1\le v_R,\ S^\top\mathbf1\le v_E\}$
is totally unimodular (Schrijver 2003 [25] §21 Th. 21.5), so the LP $\min_S\langle S,W\rangle$ has an integer optimum. Applied to $W=C$ this yields a minimum-cost admissible $S^{\mathrm{cost}}$ whose linear-cost-gap to $\Gamma^\star_{\varepsilon,\rho}$ can be bounded. It does **not** bound $\|\Gamma^\star-S\|_1$: numerically the L1 rounding gap $\sim 50$ is comparable to the plan mass, while the min-cost LP round at fixed budget $k=10$ delivers *lower* linear cost than the soft plan (gap $-1.12$ in the teaching-campaign scan). Reporting rounding quality must therefore separate the linear-cost-gap (provable, empirically small) from L1 closeness (not provable in general, empirically large in the diffuse regime).

## 12. Utility under model ambiguity

### 12.1 A finite set of plausible worlds

Let $\Omega=\{1,\ldots,M\}$ index a declared collection of surrogate checkpoints, assay mappings, panel perturbations or antigen-family scenarios. Let $\pi_j>0$ with $\sum_j\pi_j=1$ be their reference weights. Each raw score is transformed to the same dimensionless utility scale before aggregation:

$$
U_j(X,A)\in\mathbb R.
$$

The entropic pessimistic utility is

$$
U_{\mathrm{ent}}(X,A)
=-\frac1\eta\log\left(\sum_{j=1}^{M}\pi_j e^{-\eta U_j(X,A)}\right),
\qquad \eta>0.
$$

$U_j$ and $\eta$ are dimensionless after the registered utility standardisation. Larger $\eta$ places more weight on low-utility worlds.

### 12.2 Entropic penalty identity

For $\nu\in\Delta_M$, define

$$
\mathrm{KL}(\nu\mid\pi)
=\sum_{j=1}^{M}\nu_j\log\frac{\nu_j}{\pi_j}.
$$

Set $Z=\sum_j\pi_j e^{-\eta U_j}$ and

$$
\nu_j^\star=\frac{\pi_j e^{-\eta U_j}}{Z}.
$$

Direct expansion gives

$$
\mathrm{KL}(\nu\mid\nu^\star)
=\mathrm{KL}(\nu\mid\pi)+\eta\sum_j\nu_jU_j+\log Z.
$$

Rearranging,

$$
\sum_j\nu_jU_j+\frac1\eta\mathrm{KL}(\nu\mid\pi)
=U_{\mathrm{ent}}+\frac1\eta\mathrm{KL}(\nu\mid\nu^\star).
$$

Since KL divergence is nonnegative, the minimum occurs at $\nu=\nu^\star$:

$$
U_{\mathrm{ent}}
=\min_{\nu\in\Delta_M}
\left\{\sum_j\nu_jU_j+\frac1\eta\mathrm{KL}(\nu\mid\pi)\right\}.
$$

This is a KL-penalised ambiguity objective with fixed penalty coefficient $1/\eta$.

> [!example] Two plausible worlds
> Let $\pi=(0.5,0.5)$, utilities $(0.9,0.3)$ and $\eta=2$. Then
>
> $$
> U_{\mathrm{ent}}
> =-\frac12\log\!\left(0.5e^{-1.8}+0.5e^{-0.6}\right)
> \approx0.515.
> $$
>
> The minimizing weights are
>
> $$
> \nu^\star\approx(0.231,0.769).
> $$
>
> The lower-utility world receives about $77\%$ of the adversarial weight. Its weighted mean utility is about $0.439$; the KL penalty contributes about $0.076$, recovering the entropic value $0.515$.

### 12.3 A hard KL ball

A radius-constrained ambiguity set gives

$$
U_{\mathrm{KL\text{-}}ball}(\delta)
=\min_{\substack{\nu\in\Delta_M\\\mathrm{KL}(\nu\mid\pi)\le\delta}}
\sum_j\nu_jU_j.
$$

For $\delta>0$, the reference distribution $\nu=\pi$ is strictly feasible. Introduce $\lambda\ge0$ and write

$$
\mathcal L(\nu,\lambda)
=\sum_j\nu_jU_j
+\lambda\big(\mathrm{KL}(\nu\mid\pi)-\delta\big).
$$

For fixed $\lambda>0$, the calculation in §12.2 with $\eta=1/\lambda$ gives

$$
\min_{\nu\in\Delta_M}\mathcal L(\nu,\lambda)
=-\lambda\log\left(\sum_j\pi_j e^{-U_j/\lambda}\right)
-\lambda\delta.
$$

The feasible set is convex and finite-dimensional, and the strict feasible point supplies the usual constraint qualification. Maximising this inner minimum over the nonnegative multiplier gives

$$
U_{\mathrm{KL\text{-}}ball}(\delta)
=\sup_{\lambda\ge0}
\left[
-\lambda\log\left(\sum_j\pi_j e^{-U_j/\lambda}\right)
-\lambda\delta
\right],
$$

with the $\lambda\downarrow0$ limit interpreted as $\min_jU_j$. The penalised objective fixes $\lambda=1/\eta$. The hard ball optimises $\lambda$ and includes the radius term $-\lambda\delta$. These parameters therefore describe different ambiguity families.

### 12.4 Wasserstein stress testing

For a nominal law $\widehat P$ on a declared world space $\Xi$, ground cost $c_W$ and radius $\rho_W$, define

$$
U_{\mathrm{W}}(X,A)
=\inf_{Q:\,W_{c_W}(Q,\widehat P)\le\rho_W}
\mathbb E_Q[U(X,A;\xi)].
$$

The support space, ground cost and radius determine which shifts enter this stress test. Applying the cited worst-case-loss duality to $\ell=-U$ requires $\ell$ to be upper semicontinuous, equivalently $U$ to be lower semicontinuous, together with the stated integrability and growth conditions. Tractable finite reformulations require additional structure on the utility and support. [10]

The entropic finite-world utility is differentiable and can enter guidance. The Wasserstein objective is evaluated offline over its registered ambiguity set. Every run records world membership, utility transforms, reference weights and leave-one-world-out sensitivity.

## 13. Fixed-size portfolio design

Let $\mathcal V$ be a finite candidate pool and commit a portfolio size $N\in\{1,\ldots,|\mathcal V|\}$ before candidate scores are inspected. For target specification

$$
\mathcal T=\{(A_j,E_j,w_j)\}_{j=1}^{n_T},
\qquad w_j\ge0,
$$

let $p_j(X)\in[0,1]$ be the registered binding-utility input for candidate $X$ and target $j$. Define

$$
F_{\mathrm{cov}}(\mathcal B)
=\sum_{j=1}^{n_T}w_j
\log\left(1+\sum_{X\in\mathcal B}p_j(X)\right),
\qquad \mathcal B\subseteq\mathcal V.
$$

Portfolio construction solves the fixed-cardinality constrained problem

$$
\begin{aligned}
\max_{\mathcal B\subseteq\mathcal V}\quad&
F_{\mathrm{cov}}(\mathcal B)\\
\text{subject to}\quad&
|\mathcal B|=N,\\
&R_{\mathrm{self}}(\mathcal B)\le r_{\max},\\
&\sum_{1\le i<j\le N}
\operatorname{collision}(X_i,X_j)\le c_{\max},\\
&\mathcal B\in\mathcal F_{\mathrm{format}}.
\end{aligned}
$$

where $\mathcal B=\{X_1,\ldots,X_N\}$ is placed in canonical candidate-identifier order for reporting. The collision sum covers every unordered pair exactly once. $\mathcal F_{\mathrm{format}}$ contains chain-pairing, valency, linker and assembly constraints for the selected molecular format. This project objective evaluates coverage and interference at set level. If no feasible size-$N$ set exists, the solver returns a typed INFEASIBLE_PORTFOLIO outcome with constraint diagnostics.

### 13.1 Diminishing returns of the coverage term

Let

$$
S_j(\mathcal B)=\sum_{X\in\mathcal B}p_j(X).
$$

The gain from adding $X\notin\mathcal B$ is

$$
\Delta_XF_{\mathrm{cov}}(\mathcal B)
=\sum_jw_j
\log\left(1+\frac{p_j(X)}{1+S_j(\mathcal B)}\right).
$$

For $\mathcal A\subseteq\mathcal B$, nonnegative candidate utilities give $S_j(\mathcal A)\le S_j(\mathcal B)$. Hence

$$
\Delta_XF_{\mathrm{cov}}(\mathcal A)
\ge\Delta_XF_{\mathrm{cov}}(\mathcal B).
$$

The coverage term is monotone submodular by direct calculation. The self-risk, collision and format components are enforced as constraints and receive their own feasibility checks.

> [!example] Three candidates, two targets
> Let
>
> $$
> p(A)=(0.8,0.1),\quad
> p(B)=(0.2,0.7),\quad
> p(C)=(0.5,0.5),
> $$
>
> with equal target weights. Candidate $B$ alone gives
>
> $$
> F_{\mathrm{cov}}(\{B\})=\log(1.2)+\log(1.7)\approx0.713.
> $$
>
> After $A$ is already present, adding $B$ gives
>
> $$
> F_{\mathrm{cov}}(\{A,B\})-F_{\mathrm{cov}}(\{A\})
> \approx1.281-0.683=0.598.
> $$
>
> The smaller second gain is the diminishing-return property. At $N=2$, the unconstrained pair scores are approximately $1.281$ for $\{A,B\}$, $1.303$ for $\{A,C\}$ and $1.319$ for $\{B,C\}$. Feasibility constraints can change which pair is admitted.

The selected report contains the committed $N$, realised coverage, each constraint value and the deterministic removal contribution

$$
\Delta_X^{\mathrm{remove}}
=F_{\mathrm{cov}}(\mathcal B)
-F_{\mathrm{cov}}(\mathcal B\setminus\{X\})
$$

for every admitted candidate $X$.

## 14. Multiple-gradient descent

### 14.1 Loss scaling and the metric QP

Write the $n_f$ guided criteria as differentiable losses $f_i(\bar q)$, $i=1,\ldots,n_f$, to minimize. A utility enters as its negative. Choose a registered positive scale $r_i$ and baseline $b_i$, then define

$$
\widetilde f_i(\bar q)=\frac{f_i(\bar q)-b_i}{r_i},
\qquad
g_i=\nabla_{\bar q}\widetilde f_i.
$$

At a fixed state, let

$$
a_i=G_\phi^{-1}g_i.
$$

The metric minimum-norm problem is

$$
\lambda^\star
=\arg\min_{\lambda\in\Delta_{n_f}}
\left\|\sum_{i=1}^{n_f}\lambda_i a_i\right\|_{G_\phi}^2,
\qquad
\Delta_{n_f}=\left\{\lambda\ge0:\sum_{i=1}^{n_f}\lambda_i=1\right\},
$$

and

$$
w=\sum_{i=1}^{n_f}\lambda_i^\star a_i.
$$

This is the projection of the origin onto the convex hull of the preconditioned gradients in the inner product $\langle u,v\rangle_G=u^\top Gv$.

### 14.2 Pointwise common-descent proof

The projection inequality gives, for every vertex $a_i$,

$$
\langle a_i-w,w\rangle_G\ge0.
$$

Therefore

$$
g_i^\top w
=a_i^\top Gw
\ge w^\top Gw
=\|w\|_G^2.
$$

The directional derivative along $-w$ satisfies

$$
D\widetilde f_i(\bar q)[-w]
=-g_i^\top w
\le-\|w\|_G^2.
$$

When $w\ne0$, the direction $-w$ decreases every scaled loss to first order. When $w=0$, the origin lies in the convex hull and the state is Pareto-stationary to first order. The Euclidean minimum-norm theorem and this stationarity/descent dichotomy are the foundation of MGDA; the equations above apply the same projection argument in the registered $G_\phi$ inner product. [11]

> [!example] Two gradients
> With $G=I$, take $g_1=(1,0)$ and $g_2=(0,2)$. A convex combination is
>
> $$
> w(\lambda)=(\lambda,2(1-\lambda)).
> $$
>
> Minimizing $\|w(\lambda)\|^2=\lambda^2+4(1-\lambda)^2$ gives $\lambda^\star=0.8$ and $w=(0.8,0.4)$. Both inner products are equal:
>
> $$
> g_1^\top w=g_2^\top w=0.8=\|w\|^2.
> $$
>
> The direction $(-0.8,-0.4)$ decreases both losses at first order.

### 14.3 Finite-step acceptance

For step size $h>0$, Taylor expansion gives

$$
\widetilde f_i(\bar q-hw)
=\widetilde f_i(\bar q)-h\,g_i^\top w+O(h^2).
$$

The first-order proof becomes a finite numerical update through a common Armijo check:

$$
\widetilde f_i(\bar q-hw)
\le\widetilde f_i(\bar q)-c_{\mathrm{A}}h\|w\|_G^2
\quad\text{for every }i,
$$

with $0<c_{\mathrm{A}}<1$, together with

$$
h\|w\|_G\le\Delta_G.
$$

Here $\Delta_G$ is the same registered decoder-metric trust radius used by
single-objective guidance. Backtracking reduces $h$ until all losses, that metric
trust region and decoded hard constraints pass. The QP residual, active losses,
scales $r_i$, accepted step and rejected trials are stored. Désidéri’s algorithm
likewise requires a step length that decreases all criteria and establishes
subsequential convergence under its smoothness and iteration assumptions.
[11]

### 14.4 State-dependent weights and integrability

The coefficients $\lambda_i^\star(\bar q)$ vary with state. The resulting vector field is a common local descent field; a scalar-potential representation additionally requires an integrability condition. A two-dimensional example uses $G=I$,

$$
f_1(x,y)=\frac{x^2}{2},\qquad
f_2(x,y)=\frac{y^2}{2}.
$$

The minimum-norm weights give

$$
w(x,y)=
\left(
\frac{xy^2}{x^2+y^2},
\frac{x^2y}{x^2+y^2}
\right)
$$

away from the origin. Its curl is

$$
\partial_xw_y-\partial_yw_x
=\frac{2xy(y^2-x^2)}{(x^2+y^2)^2},
$$

which is generically nonzero. Omniverso therefore records MGDA as a controlled vector field and uses the pointwise and finite-step checks above.

## 15. Intrinsic divergence and continuous-flow density

### 15.1 Divergence on the profile coordinate space

The coordinate block of the density is parameterized directly by $\bar y_x\in\mathbb R^{d_x}$. The packed block-clock heads define

$$
\begin{aligned}
v_u^x(\bar y_x,\bar z_e,c)
&=v_\theta^x(\bar q,t_x(u),t_z(u),c)
\in\mathbb R^{d_x},\\
v_u^z(\bar y_x,\bar z_e,c)
&=v_\theta^z(\bar q,t_x(u),t_z(u),c)
\in\mathbb R^{8n_e}.
\end{aligned}
$$

The master-time field in this chart is

$$
f_\theta(\bar q,u,c)=
\begin{bmatrix}
t_x'(u)v_u^x(\bar y_x,\bar z_e,c)\\
t_z'(u)v_u^z(\bar y_x,\bar z_e,c)
\end{bmatrix}.
$$

Its divergence with respect to Lebesgue measure on $\mathbb R^{d_x}\times\mathbb R^{8n_e}$ is

$$
\operatorname{div}_{\mathcal M}f_\theta
=t_x'(u)\operatorname{tr}\!\left[
\frac{\partial v_u^x}{\partial\bar y_x}
\right]
+t_z'(u)\operatorname{tr}\!\left[
\frac{\partial v_u^z}{\partial\bar z_e}
\right].
$$

Cross-Jacobian blocks describe coordinate–latent coupling; they lie off the diagonal of the full Jacobian and make no direct contribution to its trace. Rows outside $e_{\mathrm{res}}$ never enter this Jacobian. The unanchored chart omits the three global-translation axes through $B_e$; the anchored chart retains translation relative to context through $(R_c,a_c)$. The schedules enter the network arguments, while their derivatives supply the explicit chain-rule factors. State derivatives are taken at fixed $u$.

### 15.2 Instantaneous change of variables

Expanding the continuity equation gives

$$
\partial_u p_u+f_\theta\cdot\nabla p_u
+p_u\operatorname{div}_{\mathcal M}f_\theta=0.
$$

Along a trajectory $\bar q_u$ and wherever $p_u(\bar q_u)>0$, the material derivative is

$$
\frac{\mathrm{d}}{\mathrm{d}u}\log p_u(\bar q_u)
=\frac{\partial_u p_u+f_\theta\cdot\nabla p_u}{p_u}
=-\operatorname{div}_{\mathcal M}f_\theta(\bar q_u).
$$

Restoring the fixed conditioning notation,

$$
\frac{\mathrm{d}}{\mathrm{d}u}\log p_u(\bar q_u\mid c)
=-\operatorname{div}_{\mathcal M}f_\theta(\bar q_u,u,c).
$$

Integrating from base to endpoint gives

$$
\log p_1(\bar q_1\mid c)
=\log p_0(\bar q_0\mid c)
-\int_0^1
\operatorname{div}_{\mathcal M}f_\theta(\bar q_u,u,c)\,\mathrm{d}u.
$$

This is the instantaneous change-of-variables formula for continuous normalizing flows, applied in intrinsic coordinates. [1]

> [!example] Expansion and contraction
> In one dimension let $\mathrm dq/\mathrm du=\beta q$. Then $q_1=e^\beta q_0$ and the divergence is $\beta$. The log-density relation is
>
> $$
> \log p_1(q_1)=\log p_0(q_0)-\beta.
> $$
>
> For $\beta=-1$, lengths contract by $e^{-1}$ and log density rises by $1$. For $\beta=1$, lengths expand by $e$ and log density falls by $1$.

### 15.3 Hutchinson trace estimation

For any square matrix $J$ and random vector $\xi_{\mathrm H}$ with
$\mathbb E[\xi_{\mathrm H}]=0$ and
$\mathbb E[\xi_{\mathrm H}\xi_{\mathrm H}^\top]=I$,

$$
\mathbb E[\xi_{\mathrm H}^\top J\xi_{\mathrm H}]
=\operatorname{tr}\!\left(
J\mathbb E[\xi_{\mathrm H}\xi_{\mathrm H}^\top]
\right)
=\operatorname{tr}(J).
$$

Rademacher or standard Gaussian probes therefore give an unbiased trace estimator by
the displayed identity. In intrinsic coordinates, draw
$\xi_{\mathrm H}=(\xi_{\mathrm H,x}^{\mathrm{intr}},\xi_{\mathrm H,z})
\in\mathbb R^D$ directly, with
$\xi_{\mathrm H,x}^{\mathrm{intr}}\in\mathbb R^{d_x}$. For an active-coordinate
implementation tensor, map its coordinate block as
$\xi_{\mathrm H,x}^{\mathrm{active}}=A_g^\top
\xi_{\mathrm H,x}^{\mathrm{intr}}\in\mathbb R^{3n_e}$ and scatter it through
$e_{\mathrm{res}}$. The unanchored probe contains no translation component; the
anchored probe spans relative translation. Holding the probe fixed throughout one
ODE solve keeps that numerical solve deterministic conditional on the probe.

The likelihood report records ODE tolerances, function evaluations, probe distribution, probe count and random seed. Exact trace evaluation may be used for small validation cases.

### 15.4 Meaning of the reported density

The quantity above is

$$
\log p_\theta(\bar q\mid\mathcal S_{\mathrm{state}},c)
$$

with respect to Lebesgue measure on the profile coordinate space and the standardised transported-latent space. A schema-generating model adds $\log p_\theta(L_{\max},m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}},g\mid c)$. The change of measure in §5 converts this quantity to unstandardised coordinates before decoder density factors are added. Biological utility, binding evidence and experimental fitness are carried by their respective measurement channels.

## 16. Fixed-horizon evidence contract

Every evaluative consumer is specified before outcomes are inspected by the tuple

$$
\mathcal E_k=
(\mathcal P_k,\mathcal U_k,n_k,T_k,I_k,\alpha_k,\tau_k,\mathcal M_{\mathrm{mult},k}),
$$

where:

| Component | Meaning |
|---|---|
| $\mathcal P_k$ | target population and sampling rule |
| $\mathcal U_k$ | independent unit, such as domain, antigen cluster or panel |
| $n_k$ | committed terminal number of independent units |
| $T_k$ | statistic computed once at $n_k$ |
| $I_k$ | fixed-horizon uncertainty procedure |
| $\alpha_k$ | predeclared error probability in $(0,1)$ |
| $\tau_k$ | registered acceptance threshold and failure direction |
| $\mathcal M_{\mathrm{mult},k}$ | multiplicity rule for this consumer |

The index $k$ is substantive. A chirality rate, an antigen-shuffle contrast, a panel-level false-discovery proportion and a co-folding score have different populations, independent units and loss functions. Their evidence tuples remain separate.

For bounded losses $\ell_i\in[0,1]$, the basic fixed-horizon empirical risk is

$$
\widehat R_n=\frac1n\sum_{i=1}^{n}\ell_i.
$$

For predetermined nonnegative weights with $\sum_iw_i>0$, the corresponding estimate and effective sample size are

$$
\widehat R_w=\frac{\sum_iw_i\ell_i}{\sum_iw_i},
\qquad
n_{\mathrm{eff}}=\frac{(\sum_iw_i)^2}{\sum_iw_i^2}.
$$

The chosen interval or test acts on the declared independent units. Clustered molecular measurements therefore enter through domain- or cluster-level resampling, aggregation or a model that explicitly represents the dependence. $n_{\mathrm{eff}}$ is a descriptive concentration diagnostic; an interval substitutes it for a sample size only when that interval's theorem explicitly licenses the substitution.

> [!example] A fixed terminal decision
> A validation arm commits $n=200$ domains and records one failure indicator per domain. If $18$ domains fail, then
>
> $$
> \widehat R_{200}=18/200=0.09.
> $$
>
> The registered sampling premise is $Y_i\overset{\mathrm{iid}}{\sim}\operatorname{Bernoulli}(p)$ at the domain level, so $K=\sum_iY_i\sim\operatorname{Binomial}(n,p)$. With the predeclared one-sided beta-quantile endpoint
>
> $$
> I_\beta(k,n;\alpha)
> =
> \begin{cases}
> \operatorname{Beta}^{-1}(1-\alpha;k+1,n-k),&k<n,\\
> 1,&k=n,
> \end{cases}
> $$
>
> the registered value at $\alpha=0.05$ is
>
> $$
> I_\beta(18,200;0.05)
> =\operatorname{Beta}^{-1}(0.95;19,182)
> \approx0.131.
> $$
>
> A ceiling of $0.10$ is therefore missed even though the point estimate is $0.09$. The terminal sample size, endpoint formula and ceiling stay fixed throughout the evaluation.

> [!derivation] Why the beta endpoint has binomial coverage
> For $k<n$, the beta–binomial identity gives
>
> $$
> \Pr_{p}(K\le k)
> =I_{1-p}(n-k,k+1)
> =1-I_p(k+1,n-k),
> $$
>
> where $I_x(a,b)$ is the regularised incomplete beta function. Let $p_U(k)$ solve
>
> $$
> I_{p_U(k)}(k+1,n-k)=1-\alpha.
> $$
>
> For any fixed $p$, the event $p_U(K)<p$ implies that the observed count lies in a lower binomial tail whose probability is at most $\alpha$. Hence
>
> $$
> \Pr_p\{p\le p_U(K)\}\ge1-\alpha.
> $$
>
> The boundary definition $p_U(n)=1$ completes the one-sided interval.

Campaign configuration accepts positive integer values for portfolio size and evaluation horizon. Release evaluation reads each consumer once at its committed terminal horizon. The implementation and validation ownership of these fields is specified in [[Architecture/02 Campaign Execution]] and [[Benchmarking/00 Overview]].

Sequential evidence objects require a filtration $(\mathcal F_t)$ and a consumer-specific null family $\mathcal H_0$. A betting rule or stake is $\mathcal F_{t-1}$-measurable. Its realised evidence factor satisfies, for every $P\in\mathcal H_0$,

$$
e_t\ge0,\qquad
e_t\text{ is }\mathcal F_t\text{-measurable},\qquad
\mathbb E_P[e_t\mid\mathcal F_{t-1}]\le1.
$$

Then $E_t=\prod_{j=1}^{t}e_j$, with $E_0=1$, satisfies

$$
\mathbb E_P[E_t\mid\mathcal F_{t-1}]
=E_{t-1}\mathbb E_P[e_t\mid\mathcal F_{t-1}]
\le E_{t-1}.
$$

It is therefore a nonnegative test supermartingale and supplies an e-process under the common null. Under the null, Ville's inequality for a nonnegative supermartingale with starting value at most one bounds the rejection probability at level $\alpha$: $P_{\mathcal H_0}(\exists m:E_m\ge 1/\alpha)\le\alpha$, which is the guarantee Ville's inequality supplies, and it survives optional continuation of the sample-size decision on prior evidence. [14] The SAVI framing casts $E_t$ as a wealth process in a betting game against the null and ties inference to test martingales; it supplies the shared vocabulary — test martingale, Ville's inequality, e-process, confidence sequence — that unifies the sequential-evidence surface in [[Architecture/02 Campaign Execution]] and the campaign-level acceptance rule in [[Benchmarking/02 Acceptance rule]]. [15] An e-BH analysis begins with a family of valid terminal e-values, one for each tested null, and applies the procedure under its theorem's dependence conditions: the e-BH procedure attains false-discovery-rate control at the declared level with no correction for arbitrary dependence between the terminal e-values, so a shared filtration across component gates does not have to be exchanged for a joint independence assumption. [16] The bounded-mean confidence-sequence profile specialises this construction to $X_t\in[0,1]$ with $\mathbb E[X_t\mid\mathcal F_{t-1}]=\mu$. Inverting candidate-mean capital processes gives time-uniform coverage, and the predictable plug-in empirical-Bernstein process gives a closed-form confidence sequence. Its run card stores the $[0,1]$ transformation, conditional-mean null, filtration, predictable stake rule and error level $\alpha$. [12]

These sequential constructions form a separate research interface. Fixed-horizon campaign decisions use the tuple $\mathcal E_k$ above.

## 17. The assembled mathematical object

For a fixed condition $c$, Omniverso samples a dimensionless intrinsic base state, integrates one master-time field with coordinate and latent schedules, decodes sequence and all-atom geometry, and applies registered evaluation and portfolio rules:

$$
\bar q_0\sim p_0
\;\xrightarrow[\ t_x,t_z\ ]{\ f_\theta\ \mathrm{ODE}\ }
\bar q_1
\;\xrightarrow{\ p_\phi\ }\;
(s_m,M_{\mathrm{atom}},x_{C\alpha,m},x_{\neg C\alpha,m})
\;\xrightarrow{\ \mathcal E_k\ }\;
\text{evaluated candidate}.
$$

Guidance augments the field through a dimensionally scaled decoder-feature metric. In the stochastic transition profile, twisted SMC corrects a changed proposal through explicit transition-density ratios. Contact prediction uses a nonnegative unbalanced transport plan. Ambiguity aggregation distinguishes a fixed KL penalty, a hard KL ball and a Wasserstein ball. Portfolio selection returns exactly $N$ candidates or the typed infeasible outcome. MGDA supplies a pointwise common descent direction and accepts finite steps through a trust-region line search. The CNF density is computed on the profile-specific intrinsic state.

### 17.1 Honest reassessment

The four propositions in §§5.1, 9, 11.4, and [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §4.a-b are the proved core. This subsection states what each buys, what it does not, and what remains empirical.

**What is established.**

- **Non-collapse (P1(a)*).** At a certified pair $(\eta,\kappa)$ on the §5.1 feasibility frontier and batch $B\ge d+1$, the JEPA latent covariance has a positive minimum eigenvalue with the stated margin. This licenses "the representation is not rank-deficient" only when the F-J3 gate is instrumented as a minimum-diagonal check plus a covariance ceiling; the earlier median-only reading of F-J3 does not license it.
- **Excess-risk bound (P1(b)*).** For a bounded loss $\ell:\mathcal Y\times\mathcal Y\to[0,M]$, the excess risk of any measurable predictor of $Y$ from $h$ over any measurable predictor of $Y$ from $X$ is at most $M\sqrt{2\,I(X;Y\mid h)}$. This applies to Huber, clipped-BCE and 0/1 losses in the JEPA head suite. Raw unbounded losses do not admit a distribution-free constant.
- **SMC unnormalised unbiasedness (P2 Theorem 1).** At every finite $N_{\mathrm p}\ge 1$, and under any $\mathcal G_{j-1}$-adapted resampling schedule that keeps offspring counts mean-unbiased under a proposal that dominates the base kernel ($\mathsf K_j\ll\mathsf R_j$), $\mathbb E[\hat Z_M]=Z_M$. This licenses $\exp$ of the run-record field `log_normalizer_estimate` as an unbiased estimate of $Z_M$. The field itself is biased low as an estimate of $\log Z_M$ (§9, Jensen).
- **Entropic unbalanced OT (P3(a),(b)).** Existence, uniqueness, and a two-sided sandwich of the entropic-vs-hard gap under the generalised-KL convention. This licenses the contact-plan objective and its regularisation-annealing profile.
- **Prospective marginal control (P4(a)).** At the exact CRC threshold $\widehat\lambda=\inf\{\lambda:\widehat R_n(\lambda)\le\alpha-(B_L-\alpha)/n\}$ under the four hypotheses in [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §4.a, the expected joint false-designable rate on an exchangeable test point is at most $\alpha$.

**What is not established.**

- **The prediction-to-information bridge (severed).** The JEPA prediction term $\mathcal L_{\mathrm{pred}}$ does not upper-bound $I(X;Y\mid h)$; a construction with $\mathcal L_{\mathrm{pred}}=0$ and arbitrarily large $I(X;Y\mid h)$ exists. The empirical handle on the excess-risk bound is the anchor loss, not the prediction term.
- **Deterministic-guidance correctness.** §8.3 records that no proposition governs the controlled-pushforward branch; §9 covers only the stochastic profile.
- **Normalized-SMC finite-particle bound with a usable constant.** The a-priori constant on the self-normalized estimator is either infinite (unbounded weight ratio) or astronomically loose ($\sim 10^{5}$ times the observed bias on a construction where the bound is tight). The operative error budget is $R\ge 32$ independent replicates, not a bound on $N_{\mathrm p}$.
- **Realisability rounding for the contact plan (P3(c) withdrawn).** No universal L1-close rounding of $\Gamma^\star$ to a valence-admissible integer plan exists — a uniform-plan counterexample makes the L1 gap grow linearly in problem size at bounded parameters. The available replacement is a cost-gap bound via a totally-unimodular LP, not an L1 bound.
- **Composed end-to-end guarantee.** No composed rate is written. Naive chaining of P2(b), CRC, and the JEPA calibration bound is invalid (a data-dependent-selection counterexample makes the pointwise CRC bias term uncontrolled at the selected threshold). The valid composition route is Learn-then-Test [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §4.a plus a *separate* SMC stability term; neither the LTT nor the stability term has been instantiated with numbers on Omniverso's specific $|\Lambda|$ and $N_{\mathrm p}$.

**What remains empirical.**

- **Covariate shift beyond $W\ge 10$.** For deployment shifts with $W:=\mathrm{ess\,sup}\,\mathrm dQ/\mathrm dP\ge B_L/\alpha$ the P4(b) bound is vacuous. At $B_L=1,\alpha=0.10$ this is $W\ge 10$; realistic campaign shifts often exceed this. Recovery under pure covariate shift with Fannjiang weights [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §4.b needs the exchangeability of $Y\mid X$ across $P$ and $Q$, which is not automatic when the antigen shifts.
- **Split disjointness beyond A1–A4.** The four registered leakage axes catch identity, structural homology, epitope overlap and temporal channels. Interface-geometry, pretraining-corpus, and group-level leakage remain uncovered by the mechanical predicate; the only defense is a hidden prospective cohort ([[Data curation & availability/00 Dataset Registry]] §5.4).
- **Falsifier power below the MDE.** [[Benchmarking/03 Falsifier registry]] §Power analysis records that at the registered $n=200$ the smallest detectable drop from a 0.80 baseline is 7.4 points; a real 3-point degradation returns *not falsified* at that cohort for want of power. Sixteen statistical rows carry no committed size and are uninterpretable until they do.

**Does the composition matter at realistic campaign sizes?** No end-to-end number is defensible. The empirical composition scan (`.xtalk/phase3-composition-power-leakage.json`) reports realised joint-event rates of $0.283,0.165,0.124,0.109$ at $(N_{\mathrm p},n_{\mathrm{cal}})=(128,300),(1024,1000),(8192,1000),(65536,1000)$ against a target $\alpha=0.10$. The composed level approaches but does not reach $\alpha$; a campaign targeting 10 % false-designable must either budget $\sim 11$ % or shrink the threshold family $|\Lambda|$. This is a measured operating point, not a proved bound.

**Novelty statement (scoped and dated).** Nothing in this chapter is defensibly novel as a *method*. Fannjiang et al. 2022, Boger et al. 2025, Jin & Candès 2023, Angelopoulos-Bates-Fisch-Lei-Schuster 2022, and the earlier Del Moral / Gerber-Chopin-Whiteley / Chizat-Peyré-Schmitzer-Vialard / Séjourné et al. results are the load-bearing prior art. The defensible residue is *application and benchmark novelty at the Omniverso campaign profile*: an instrumented CRC-plus-SMC-plus-JEPA composition on the specific $(n_R,n_E,\alpha,|\Lambda|)$ regime of the campaign example, tested against the four falsifiers registered in this chapter. Any wider claim requires a comparable prior work statement.

### Reading map

- [[Engine/01 Generative Substrate]] instantiates the partially latent flow, decoder and chirality checks.
- [[Engine/02 Antigen Conditioning]] defines antigen, epitope and contact plan conditions.
- [[Engine/03 A-Priori Property Steering]] supplies differentiable utilities and guidance schedules.
- [[Engine/04 Interface-JEPA Predictive Layer]] defines the predictive compatibility channel.
- [[Engine/05 Maturation and Modification]] applies masked re-entry and direct sequence transitions.
- [[Engine/06 Complex Prediction]] owns the parameter-separated structural judge.
- [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] owns specificity and panel-level measurement.
- [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] owns numbering, chain and editable-region masks.
- [[Engine/09 Liability, Immunogenicity and Glycan Channels]] owns deterministic and learned liability channels.
- [[Error management/03 Numerical and interface contracts]] binds shapes, precision, schedules, solvers and failure handling to code.

## Recent related work — v13 integration

The following primary sources were integrated in the v13 literature reconciliation. Each source is bound to the specific claim class of this chapter above; scope and reservations remain those of the cited paper and are recorded per-entry in `literature/FULL-TEXT-OBSERVATIONS.md`.

Du et al. formulate Doob's h-transform as a variational optimization over trajectory distributions rather than as a quantity estimated by simulating the reference process and reweighting rare trajectories. Their parameterization enforces the initial and terminal boundary conditions by construction, removing the need for importance-sampling estimators of rare-event probabilities during optimization. This simulation-free, bridge-matching-inspired training objective supports the Omniverso claim that the probability path pᵤ and its transport field fθ can be specified through a regression objective without integrating the governing stochastic differential equation at each training step [13].

## References

1. Lipman Y, Chen RTQ, Ben-Hamu H, Nickel M, Le M. Flow Matching for Generative Modeling. 2022. arXiv:2210.02747 Local corpus: [flow-matching_2210.02747.md](../../literature/full-text/flow-matching_2210.02747.md).

2. Geffner T, Didi K, Cao Z, Reidenbach D, Zhang Z, Dallago C, et al.. La-Proteina: Atomistic Protein Generation via Partially Latent Flow Matching. 2025. arXiv:2507.09466 Local corpus: [la-proteina_2507.09466.md](../../literature/full-text/la-proteina_2507.09466.md).

3. Tong A, Fatras K, Malkin N, Huguet G, Zhang Y, Rector-Brooks J, et al.. Improving and generalizing flow-based generative models with minibatch optimal transport. 2023. arXiv:2302.00482 Local corpus: [ot-cfm_2302.00482.md](../../literature/full-text/ot-cfm_2302.00482.md).

4. Kapuśniak K, Potaptchik P, Reu T, Zhang L, Tong A, Bronstein M, et al.. Metric Flow Matching for Smooth Interpolations on the Data Manifold. 2024. arXiv:2405.14780 Local corpus: [metric-flow-matching_2405.14780.md](../../literature/full-text/metric-flow-matching_2405.14780.md).

5. Albergo MS, Boffi NM, Vanden-Eijnden E. Stochastic Interpolants: A Unifying Framework for Flows and Diffusions. 2023. arXiv:2303.08797 Local corpus: [stochastic-interpolants_2303.08797.md](../../literature/full-text/stochastic-interpolants_2303.08797.md).

6. Wu L, Trippe BL, Naesseth CA, Blei DM, Cunningham JP. Practical and Asymptotically Exact Conditional Sampling in Diffusion Models. 2023. arXiv:2306.17775 Local corpus: [wu-twisted-diffusion-sampler_2306.17775.md](../../literature/full-text/wu-twisted-diffusion-sampler_2306.17775.md).

7. Arvanitidis G, Hansen LK, Hauberg S. Latent Space Oddity: on the Curvature of Deep Generative Models. 2017. arXiv:1710.11379 Local corpus: [latent-space-oddity_1710.11379.md](../../literature/full-text/latent-space-oddity_1710.11379.md).

8. Séjourné T, Feydy J, Vialard F, Trouvé A, Peyré G. Sinkhorn Divergences for Unbalanced Optimal Transport. 2019. arXiv:1910.12958 Local corpus: [sejourne-unbalanced-sinkhorn_1910.12958.md](../../literature/full-text/sejourne-unbalanced-sinkhorn_1910.12958.md).

9. Chizat L, Peyré G, Schmitzer B, Vialard F. Scaling Algorithms for Unbalanced Transport Problems. 2016. arXiv:1607.05816 Local corpus: [chizat-unbalanced-transport_1607.05816.md](../../literature/full-text/chizat-unbalanced-transport_1607.05816.md).

10. Kuhn D, Esfahani PM, Nguyen VA, Shafieezadeh-Abadeh S. Wasserstein Distributionally Robust Optimization: Theory and Applications in Machine Learning. 2019. arXiv:1908.08729 Local corpus: [wasserstein-dro_1908.08729.md](../../literature/full-text/wasserstein-dro_1908.08729.md).

11. Désidéri J. Multiple-gradient descent algorithm (MGDA) for multiobjective optimization. Comptes Rendus. Mathématique. 2012. doi:10.1016/j.crma.2012.03.014 Local corpus: [desideri-mgda.md](../../literature/full-text/desideri-mgda.md).

12. Waudby-Smith I, Ramdas A. Estimating means of bounded random variables by betting. 2020. arXiv:2010.09686 Local corpus: [betting-confidence-sequences_2010.09686.md](../../literature/full-text/betting-confidence-sequences_2010.09686.md).

13. Du Y, Plainer M, Brekelmans R, Duan C, Noé F, Gomes CP, et al. Doob's Lagrangian: A Sample-Efficient Variational Approach to Transition Path Sampling. 2024. arXiv:2410.07974 Local corpus: [doobs-lagrangian_2410.07974.md](../../literature/full-text/doobs-lagrangian_2410.07974.md).

14. Grünwald P, de Heide R, Koolen W. Safe Testing. arXiv preprint. 2019. arXiv:1906.07801 Local corpus: [safe-testing_1906.07801.md](../literature/full-text/safe-testing_1906.07801.md).

15. Ramdas A, Grünwald P, Vovk V, Shafer G. Game-Theoretic Statistics and Safe Anytime-Valid Inference. Statistical Science. 2023;38(4). doi:10.1214/23-sts894 Local corpus: [game-theoretic-statistics_2210.01948.md](../literature/full-text/game-theoretic-statistics_2210.01948.md).

16. Wang R, Ramdas A. False Discovery Rate Control with E-values. Journal of the Royal Statistical Society Series B: Statistical Methodology. 2022;84(3):822-852. doi:10.1111/rssb.12489 Local corpus: [e-values-fdr_2009.02824.md](../literature/full-text/e-values-fdr_2009.02824.md).

17. Del Moral P. Feynman-Kac Formulae: Genealogical and Interacting Particle Systems with Applications. Springer; 2004. (Th. 7.4.2, Prop. 9.4.2.) Note: monograph; not held in local corpus.

18. Naesseth CA, Lindsten F, Schön TB. Elements of Sequential Monte Carlo. Foundations and Trends in Machine Learning. 2019;12(3):307-392. doi:10.1561/2200000074. Note: not held in local corpus.

19. Gerber M, Chopin N, Whiteley N. Negative association, ordering and convergence of resampling methods. Annals of Statistics. 2019;47(4):2236-2260. doi:10.1214/18-AOS1746. Note: not held in local corpus.

20. Elvira V, Martino L, Robert CP. Rethinking the Effective Sample Size. International Statistical Review. 2022;90(3):525-550. doi:10.1111/insr.12500. Note: not held in local corpus.

21. Bhatia R. Matrix Analysis. Graduate Texts in Mathematics 169. Springer; 1997. (§III.2.6, Weyl's inequality.) Note: monograph; not held in local corpus.

22. Joag-Dev K, Proschan F. Negative Association of Random Variables, with Applications. Annals of Statistics. 1983;11(1):286-295. doi:10.1214/aos/1176346079. Note: not held in local corpus.

23. Rockafellar RT. Convex Analysis. Princeton University Press; 1970. (§24, Cor. 24.2.1.) Note: monograph; not held in local corpus.

24. Bauschke HH, Combettes PL. Convex Analysis and Monotone Operator Theory in Hilbert Spaces. Springer; 2011. (Prop. 11.14, Cor. 11.15.) Note: monograph; not held in local corpus.

25. Schrijver A. Combinatorial Optimization: Polyhedra and Efficiency. Springer; 2003. Volume A, Ch. 21, Th. 21.5. Note: monograph; not held in local corpus.
