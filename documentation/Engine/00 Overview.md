# Omniverso overview

Omniverso specifies a computational system for designing antibodies against a registered antigen and epitope. The system generates molecular proposals, decodes them into amino-acid sequences and all-atom structures, evaluates distinct biological questions through typed channels, and selects a portfolio of fixed size. Every result binds to the data, model state, numerical platform, and evaluation procedure that produced it.

This overview teaches the system from a biological starting point. It assumes practical knowledge of antibodies, protein structure, and bioinformatics. The mathematical explanations begin with high-school algebra and build up the linear algebra, calculus, probability, and optimisation needed later. Complete proofs and edge cases remain in [[Engine/00 Mathematical Foundations]].

## 1. One antibody campaign to hold in mind

The examples throughout this guide use one small, concrete campaign:

| Campaign field | Example value |
|---|---|
| target | one protein antigen with an experimental structure |
| requested patch | ten antigen residues with a recorded mapping and provenance |
| antibody format | one VHH framework |
| movable region | twenty antibody residues whose coordinates and latent state may change |
| sequence-design region | twelve of those twenty residues |
| fixed context | the remaining VHH residues and the antigen structure |
| specificity panel | the intended target plus three named off-targets |
| final portfolio | exactly four candidates |

[[figures/prompts/fig-01-campaign|Figure 1 — campaign to portfolio]]

**Figure 1. A registered antibody-design campaign becomes a fixed-size, typed decision.** **A,** The teaching campaign fixes one experimental antigen structure, a ten-residue epitope, one VHH framework, twenty transported residues, twelve sequence-design residues, three named off-targets and a final portfolio size of four. The molecular forms are deliberately abstract and do not depict a measured complex. **B,** Five responsibility boundaries carry the campaign from validated inputs through state generation, molecular decoding, typed evaluation and exact-size selection. Each boundary owns its input schema and failure states. **C,** Independent channels evaluate epitope occupancy, pose plausibility, named-pair specificity and molecular liabilities on their required objects. The selector returns a feasible set with $|\mathcal B|=N=4$ or the typed outcome `INFEASIBLE_PORTFOLIO`; the figure contains no measured scores or model-performance claims. Scientific owners: [[Engine/00 Overview#1. One antibody campaign to hold in mind]], [[Engine/00 Overview#12. The complete model architecture]] and [[Engine/00 Mathematical Foundations#13. Fixed-size portfolio design]].

Read the figure from left to right. Biology becomes a validated record, the generative model creates many molecular proposals, independent channels evaluate different questions, and the selector returns four complementary candidates or a typed infeasibility result.

### 1.1 Four project words

The documentation uses four words in precise ways.

| Word | Meaning in this project | Concrete example |
|---|---|---|
| record | a structured object with named fields | the epitope record contains residue identifiers, chain mapping and provenance |
| contract | the exact inputs, outputs, units, masks and failure states of a component | the decoder contract fixes sequence shape, Atom37 mask and coordinate units |
| registered | fixed and written into the run record before the relevant outcomes are examined | the off-target panel and portfolio size are registered before candidate scores are read |
| gate | a predeclared test that admits or withholds a capability | a pose-ranking gate determines whether the judge may export a selected complex |

The project separates three kinds of statement:

| Statement | How it is established | Authority |
|---|---|---|
| scientific proposition | a complete source, exact locator, population and assumptions | [[Data curation & availability/03 Claim approval]] |
| mathematical derivation | declared premises followed by algebra | [[Engine/00 Mathematical Foundations]] |
| engineering definition | explicit schema, algorithm and acceptance test | the owning engine or technical chapter |

### 1.2 Where each level of detail lives

1. This overview teaches the biological meaning, mathematical reading and data flow.
2. [[Engine/00 Mathematical Foundations]] gives full derivations and mathematical assumptions.
3. [[Engine/01 Generative Substrate]] through [[Engine/09 Liability, Immunogenicity and Glycan Channels]] define the scientific modules.
4. [[Technical stack/00 Stack Lock]] through [[Hardware/01 NVIDIA Training and Inference Qualification]] define executable and numerical contracts.
5. [[Data curation & availability/00 Dataset Registry]] defines acquisition, curation, leakage control and provenance.
6. [[Workflow/00 Overview]] orders implementation and acceptance work.
7. [[Data curation & availability/03 Claim approval]] maps each source-backed claim to a complete local original.
8. [[Data curation & availability/04 Original source objects]] records file hashes and validation of stored sources.

## 2. The mathematical language used here

Omniverso relies mainly on linear algebra, calculus, probability, and optimisation. Abstract algebra plays a small role. The next sections build the notation from familiar biological examples.

### 2.1 Variables, functions and parameters

A **variable** is a named quantity whose value can change. In

$$
y=2x+1,
$$

$x$ is the input and $y$ is the output. If $x=3$, then $y=2(3)+1=7$.

A **function** is a rule that maps an input to an output. We may write the same rule as

$$
f(x)=2x+1.
$$

In a neural network, the rule is learned from data. The symbol $f_\theta$ means “the function $f$ whose learned parameters are collected in $\theta$.” The parameters include the numerical weights updated during training.

> [!example] A biological function
> Let $f_\theta(X,A)$ return a calibrated binding probability for antibody $X$ and antigen $A$. The input is a molecular pair. The output is one number between zero and one. Training changes $\theta$ so that the output agrees with compatible labelled assays on the training population.

### 2.2 Anatomy of a formula

[[figures/prompts/fig-02-math-language|Figure 2 — notation, shapes and probability]]

**Figure 2. Notation, array shape and probability type determine how an antibody-model expression is read.** **A,** In $n_e=\sum_{i=1}^{L_{\max}}e_{\mathrm{res},i}=20$, the binary value $e_{\mathrm{res},i}$ selects residue $i$, the summation traverses the padded record, and $n_e$ counts the transported residues. Twenty is the registered campaign example. **B,** A scalar contains one value, a $C_\alpha$ position is a three-component vector, an antibody–epitope contact table is a matrix in $\mathbb R^{20\times10}$, and a padded coordinate batch is a tensor in $\mathbb R^{B\times L_{\max}\times3}$. The contact marks are schematic and contain no measured values. **C,** Amino-acid identity uses discrete probability mass: the illustrative probabilities $0.7$, $0.2$ and $0.1$ sum to one. A continuous molecular coordinate uses a density; probability over an interval is the area $\int_a^b p(q\mid c_{\mathrm{gen}})\,\mathrm dq$. The density curve is an illustrative standard normal, not a fitted Omniverso distribution. Scientific owners: [[Engine/00 Overview#2. The mathematical language used here]] and [[Engine/00 Mathematical Foundations#1. State, masks, shapes and units]].

The position of a mark changes its meaning. A subscript usually selects an item or time; a superscript may mark a version, power or fixed context; a bar often marks centring, standardization or normalisation; a dot over a function means derivative with respect to the local independent variable.

| Written form | Read aloud | Meaning here |
|---|---|---|
| $x_i$ | “x sub i” | value attached to residue $i$ |
| $x_{ik}$ | “x sub i k” | coordinate component $k$ of residue $i$ |
| $x^2$ | “x squared” | $x$ multiplied by itself |
| $B^\top$ | “B transpose” | rows and columns of $B$ exchanged |
| $G^{-1}$ | “G inverse” | transformation that reverses multiplication by $G$ when the inverse exists |
| $\bar q$ | “q bar” | dimensionless, standardized molecular state |
| $\dot t(u)$ | “t dot at u” | slope of schedule $t$ with respect to $u$ |
| $\sum_i x_i$ | “sum over i of x i” | add the values for all declared indices |
| $p(x\mid c)$ | “p of x given c” | probability or density of $x$ under condition $c$ |
| $\mathbb E[Z]$ | “expected value of Z” | average of random quantity $Z$ under its sampling law |
| $\arg\min_x f(x)$ | “the x that minimises f” | input value at which $f$ is smallest |

### 2.3 Scalar, vector, matrix and tensor

Figure 2B fixes the distinction among scalar, vector, matrix and tensor shapes.

| Object | Biological example | Storage shape |
|---|---|---:|
| scalar | one affinity value | one number |
| vector | one $C_\alpha$ coordinate $(x,y,z)$ | `[1]` |
| matrix | coordinates for $n$ residues | `[n, 3]` |
| tensor | a batch of padded coordinate matrices | `[batch, L_max, 3]` |

The figure uses a $20\times10$ antibody–epitope contact table as its matrix example. Coordinate storage is another matrix: $\mathbb R^{20\times3}$ means twenty residue rows and three real-valued coordinate columns. The twenty transported $C_\alpha$ atoms therefore require sixty coordinate numbers.

An **index** locates a value. If $x_{ik}$ is a coordinate table, $i$ selects a residue and $k\in\{1,2,3\}$ selects its Cartesian component.

The **shape** of an array is part of its scientific meaning. Multiplying incompatible shapes is an implementation error; attaching an antigen residue identifier to the wrong chain is the corresponding biological mapping error.

### 2.4 Vectors, dot products and lengths

A vector can represent a direction and a magnitude. For

$$
r=(3,4),
$$

the Euclidean length is

$$
\|r\|_2=\sqrt{3^2+4^2}=5.
$$

The dot product of $a=(a_1,a_2)$ and $b=(b_1,b_2)$ is

$$
a^\top b=a_1b_1+a_2b_2.
$$

It is positive when the two vectors point broadly in the same direction, zero when they are perpendicular, and negative when they point in opposing directions.

> [!example] Loss change from a proposed update
> Let $g=(2,-1)$ be the local slope of a loss and let $\Delta q=(-0.1,0.05)$ be a proposed state change. The first-order loss change is
> $$
> g^\top\Delta q=2(-0.1)+(-1)(0.05)=-0.25.
> $$
> The negative value predicts a local decrease in the loss.

### 2.5 Matrices as transformations

A matrix maps one vector to another. For

$$
A=
\begin{bmatrix}
2&0\\
0&1
\end{bmatrix},
\qquad
r=
\begin{bmatrix}
1\\1
\end{bmatrix},
$$

matrix multiplication gives

$$
Ar=
\begin{bmatrix}
2\\1
\end{bmatrix}.
$$

The first component is stretched twice as strongly as the second. Later, the decoder Jacobian and decoder metric use matrices to describe how latent changes become molecular changes.

Useful matrix operations are:

| Operation | Meaning |
|---|---|
| $I$ | identity matrix; $Ir=r$ |
| $A^\top$ | transpose |
| $A^{-1}$ | inverse, when defined |
| $\operatorname{tr}(A)$ | sum of diagonal entries |
| $r^\top Ar$ | quadratic form; a weighted squared length |

### 2.6 Sets, masks and counting

A set is a collection of distinct objects. If $E$ is the requested epitope and $\mathcal C$ is the set of contacted antigen residues, then $E\cap\mathcal C$ contains residues present in both sets. Vertical bars denote the number of elements: $|E|=10$ means the epitope contains ten residues.

A binary mask is a row of switches. A value of one selects a residue and zero leaves it out. If

$$
m=(1,1,1,1,0),
$$

then

$$
n_m=\sum_{i=1}^{5}m_i=4.
$$

The sum counts the active residues because each selected position contributes one.

### 2.7 Probability, probability density and conditioning

Figure 2C contrasts discrete probability mass with continuous probability density.

A discrete probability assigns mass to alternatives. At one designable position, a decoder might assign

$$
P(\mathrm{Ser})=0.7,
\qquad
P(\mathrm{Gly})=0.2,
\qquad
P(\mathrm{Ala})=0.1.
$$

These values sum to one.

A continuous density describes probability per unit coordinate volume. For a continuous coordinate, the probability of an interval is the area under the density over that interval:

$$
P(a\le q\le b)=\int_a^b p(q)\,\mathrm dq.
$$

The vertical bar in $p(q\mid c_{\mathrm{gen}})$ means “given the generation context.” Every candidate represented by that density shares the registered antigen, epitope, framework and coordinate profile.

> [!abstract] Read the equation
> “The probability that q lies between a and b equals the integral of the density p of q from a to b.”

> [!info]- Why discrete and continuous measures appear together
> Amino-acid identity is discrete, while atomic coordinates are continuous. The decoder law therefore combines counting over sequence choices, point masses for fixed identities and atom masks, and ordinary continuous density for coordinates. [[Engine/00 Mathematical Foundations#5. Partially latent factorisation and decoder]]

### 2.8 Derivative, gradient, Jacobian, divergence and trace

[[figures/prompts/fig-03-calculus-metric|Figure 3 — calculus and pullback metric]]

**Figure 3. Local derivatives connect a transported antibody state to decoded molecular change and constrained optimisation.** **A,** For the toy scalar function $f(q)=q^2$, the derivative at $q=3$ is $6$, so $\Delta q=0.01$ gives the first-order estimate $\Delta f\approx0.06$. **B,** A gradient collects one partial derivative per input of a scalar loss. For $L=(q_1-1)^2+2(q_2+0.5)^2$ at $(2,0.5)$, $\nabla L=(2,4)^\mathsf T$ and $-\nabla L$ is a local first-order loss-decreasing direction. **C,** Divergence is the trace of the vector-field Jacobian. The two-dimensional fields $v(q)=0.45q$ and $v(q)=-0.35q$ have divergence $+0.90$ and $-0.70$, corresponding to local expansion and compression of a candidate crowd. **D,** The chain rule carries a decoded feature loss back to state coordinates: $\nabla_q[L\circ h]=J_h^\mathsf T\nabla_hL$. The scalar example $h(q)=2q$, $L(h)=h^2$ gives derivative $8q$. **E,** For $J_h=\operatorname{diag}(2,1)$ and $\Delta q=(0.1,0.1)$, the local feature change is $J_h\Delta q=(0.2,0.1)$. **F,** With $W=I$ and ridge $0.1$, the pullback metric is $G=\operatorname{diag}(4.1,1.1)$. The step $\Delta q=(0.1,0.2)$ has metric length $\sqrt{0.085}\approx0.292$, which is compared with the registered trust radius $\Delta_G$. **G,** The expression $q^*=\arg\min_{q\in\mathcal A}L(q)$ identifies the allowed state in feasible set $\mathcal A$ that minimises the loss; a proposed step must improve the objective and remain admissible. Every value is a literal arithmetic teaching example; none is an estimated Omniverso sensitivity. Scientific owners: [[Engine/00 Mathematical Foundations#10. Decoder-feature geometry]], [[Engine/00 Overview#2.9 Optimisation language]] and [[Engine/00 Overview#6.3 A decoder-informed local metric]].

A derivative measures local change.

If $y=x^2$, then

$$
\frac{\mathrm dy}{\mathrm dx}=2x.
$$

At $x=3$, the slope is $6$. A small change $\Delta x=0.01$ produces an approximate change $\Delta y\approx6(0.01)=0.06$.

For a scalar function of many inputs, the **gradient** collects one partial derivative per input:

$$
\nabla_q U=
\begin{bmatrix}
\partial U/\partial q_1\\
\vdots\\
\partial U/\partial q_D
\end{bmatrix}.
$$

For a vector-valued function, the **Jacobian** is a table of partial derivatives:

$$
(J_h)_{ab}=\frac{\partial h_a}{\partial q_b}.
$$

Row $a$ refers to one decoded feature, column $b$ to one state component. The **trace** adds the diagonal entries of a square matrix. The **divergence** of a vector field is the trace of its Jacobian and measures local expansion or contraction.

The **chain rule** connects derivatives across a sequence of functions. If state $q$ changes molecular features $h(q)$, and those features determine loss $L(h)$, then

$$
\nabla_q[L\circ h](q)
=J_h(q)^\top\nabla_h L(h(q)).
$$

The composition symbol $L\circ h$ means “apply $h$ first, then apply $L$.” For a one-number example, let $h(q)=2q$ and $L(h)=h^2$. Then $(L\circ h)(q)=(2q)^2=4q^2$, whose derivative is $8q$. The chain rule gives the same result: $h'(q)L'(h(q))=2\,[2(2q)]=8q$.

Read the vector equation as: “The loss gradient in state coordinates equals the transpose of the decoder Jacobian times the loss gradient in decoded feature coordinates.” Backpropagation repeatedly applies this rule from the loss to every trainable parameter.

Figure 3D–E follows the chain rule from decoded features back to state coordinates and shows the resulting local feature change.

### 2.9 Optimisation language

Figure 3G shows how the feasible set constrains the minimising state.

Training and design repeatedly minimise a loss or maximise a utility. The expression

$$
q^*=\arg\min_{q\in\mathcal A}L(q)
$$

reads: “$q^*$ is the allowed state $q$ that gives the smallest loss.” The feasible set $\mathcal A$ contains the constraints. The symbol $\mathcal Q$ is reserved later for a coordinate space.

A **convex combination** of vectors $v_1,\ldots,v_{n_v}$ has the form

$$
\sum_{i=1}^{n_v}\alpha_i v_i,
\qquad
\alpha_i\ge0,
\qquad
\sum_i\alpha_i=1.
$$

The coefficients lie on a **simplex**. For two vectors, the possible convex combinations form the line segment between them.

### 2.10 Ordinary differential equations

An ordinary differential equation, or ODE, specifies how a state changes:

$$
\frac{\mathrm dq_u}{\mathrm du}=f(q_u,u).
$$

The left side is the rate of change of the state. The right side supplies the current direction. Starting from $q_0$, a numerical solver takes many small steps to reach $q_1$.

The variable $u\in[0,1]$ measures algorithmic progress. Molecular-dynamics time in femtoseconds or nanoseconds belongs to the separate physics protocols in [[Technical stack/01 Co-Folding and Physics Stack]].

## 3. From a biological campaign to model inputs

### 3.1 Contexts with different consumers

[[figures/prompts/fig-04-state-coordinates|Figure 4 — state schema and coordinates]]

**Figure 4. The transported antibody state is defined by masks, a coordinate chart and explicit numerical scaling.** **A,** The state schema stores padded length, assembled, transported and design masks, and coordinate profile separately from generation, steering, evaluation and runtime contexts. Only the state schema and direct generation context condition $p(q\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}})$. **B,** The registered VHH example has $n_m=130$ assembled residues, $n_e=20$ transported residues and $n_d=12$ sequence-design residues with $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$. **C,** Each transported-residue contributes three explicit $C_\alpha$ coordinates and eight latent values. Packing gathers the twenty selected rows into the random state; scattering restores updated rows beside fixed context and zero padding. **D,** An eligible context-free, fully transported monomer removes global translation with $y_x=(B_e^\mathsf T\otimes I_3)x_{C\alpha,e}\in\mathbb R^{3(n_e-1)}$. **E,** Antigen-conditioned and fixed context tasks retain relative placement in the registered frame: $y_{x,i}=R_c^\mathsf T(x_i-a_c)\in\mathbb R^3$. The molecular drawings in D and E are abstract coordinate schematics. **F,** The anchored twenty-residue campaign has $D=11(20)=220$; the eligible unanchored complete 130-residue VHH has $D=11(130)-3=1427$. The literal examples $6\,\mathrm{\AA}/3\,\mathrm{\AA}=2$ and $(5-3)/1=2$ show how coordinate and latent values become dimensionless. Scientific owners: [[Engine/00 Mathematical Foundations#1. State, masks, shapes and units]], [[Engine/01 Generative Substrate]] and [[Engine/00 Overview#3. From a biological campaign to model inputs]].

The complete campaign record carries more information than the neural field consumes. Omniverso separates four context layers:

| Context | Contents | Consumer |
|---|---|---|
| generation context $c_{\mathrm{gen}}$ | antigen, epitope, fixed framework, molecular format, context-frame identifier and admitted glycan features | antigen encoder, flow field and decoder |
| steering context $c_{\mathrm{guide}}$ | admitted utility heads, gains, negative-design members and trust limits | guidance controller |
| evaluation context $c_{\mathrm{eval}}$ | fixed budgets, full signed panel, evidence records, judge profile and selection policy | judge, gates and portfolio selector |
| runtime context $c_{\mathrm{run}}$ | data lock, image, checkpoint, platform, precision, compiler, random state and source approvals | workflow controller and run-card verification |

The state schema is kept separately. Its entries are the padded sequence length $L_{\max}$; the assembled-residue mask $m_{\mathrm{res}}$; the transported-residue mask $e_{\mathrm{res}}$; the sequence-design mask $d_{\mathrm{res}}$; and the coordinate profile $g$:

$$
\mathcal S_{\mathrm{state}}=
(L_{\max},m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}},g).
$$

A compact probability expression is therefore written

$$
p(q\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}}).
$$

> [!abstract] Read the equation
> “The density of molecular state q is evaluated for one fixed state schema, calligraphic S state, and one fixed generation context.”

When a formal derivation holds the generation context fixed, it may abbreviate $c_{\mathrm{gen}}$ to $c$. The technical tensor contracts store the state dimension $D$ under the field name `d_design`; both names refer to the same stored object.

Figure 4A separates the state schema from generation, steering, evaluation and runtime contexts.

The campaign record groups these four layers and names the concrete biological object that fills each field. Panel definitions, evidence thresholds, and compute budgets remain visible to the campaign controller while the denoiser consumes only its direct model inputs.

### 3.2 Three masks on one antibody

The padded sequence length is $L_{\max}$. Three masks answer three different questions:

$$
d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}},
$$

where $\preceq$ means componentwise inclusion.

| Mask | Question | Example role |
|---|---|---|
| $m_{\mathrm{res}}$ | Which residues belong to the assembled antibody record? | all 130 VHH residues |
| $e_{\mathrm{res}}$ | Which residues belong to the random transported state? | twenty CDR and nearby residues |
| $d_{\mathrm{res}}$ | Which residue identities may change? | twelve design positions |

Figure 4B shows the three nested residue masks for the registered VHH example.

For the running example,

$$
n_m=130,
\qquad
n_e=20,
\qquad
n_d=12.
$$

A residue in $e_{\mathrm{res}}$ and outside $d_{\mathrm{res}}$ may move while retaining its amino-acid identity. An active residue outside $e_{\mathrm{res}}$ is fixed context. Padding lies outside $m_{\mathrm{res}}$.

### 3.3 One transported-residue packet

Figure 4C shows the coordinate-and-latent packet carried by each transported-residue.

For each transported-residue, the continuous state stores:

$$
q_{\mathrm{raw},i}=(x_{C\alpha,i},z_i),
\qquad
x_{C\alpha,i}\in\mathbb R^3,
\qquad
z_i\in\mathbb R^8.
$$

The three coordinate numbers locate the $C_\alpha$ atom. The eight latent numbers are learned continuous features read by the decoder; a biochemical interpretation for an individual latent channel requires a separate analysis.

The sequence distribution and continuous decoder expose twenty amino-acid probabilities. Hard decoding selects residue identities, constructs the exact Atom37 existence mask, and emits coordinates for the atoms present in the selected residues.

### 3.4 Packing and scattering

The implementation stores padded arrays for batching, while the transported probability state contains only the selected rows.

Figure 4C also shows how packing gathers transported rows and scattering restores them beside fixed context and padding.

**Packing** gathers the twenty selected rows into a compact state. The flow changes that compact state. **Scattering** returns the changed rows to their original residue positions and merges them with the fixed framework and antigen context.

The separation prevents fixed or padded rows from becoming artificial random dimensions in the density.

### 3.5 Two coordinate profiles

Figure 4D–E contrasts the translation-free monomer chart with the context-anchored chart.

A free monomer and an antigen-anchored design require different coordinate treatments.

#### Free monomer

The unanchored-monomer profile is eligible only when $e_{\mathrm{res}}=m_{\mathrm{res}}$ and the solve has no antigen, fixed framework or external coordinate frame. Global translation then leaves the antibody's internal structure unchanged, so the centroid is removed. Let

$$
\bar x_{\mathrm{centroid}}
=\frac1{n_e}\sum_{i=1}^{n_e}x_i.
$$

Each centred point is $x_i-\bar x_{\mathrm{centroid}}$.

Figure 4D depicts the translation-removal operation used by the eligible unanchored profile.

> [!example] Three points on one axis
> Positions $1$, $4$ and $7$ Å have centroid
> $$
> (1+4+7)/3=4\ \text{Å}.
> $$
> Subtracting the centroid gives $(-3,0,3)$ Å. Their sum is zero. One translation degree of freedom has disappeared in this one-dimensional example.

In three dimensions, $x_e\in\mathbb R^{n_e\times3}$ is the transported coordinate table. The operator $\operatorname{vec}$ stacks its rows into one column of length $3n_e$. The deterministic matrix

$$
B_e\in\mathbb R^{n_e\times(n_e-1)}
$$

has orthonormal columns that span the residue patterns whose entries sum to zero. $I_3$ is the $3\times3$ identity matrix. Their Kronecker product applies the same residue-space centring basis to the Cartesian x, y and z components:

$$
y_x=(B_e^\top\otimes I_3)\operatorname{vec}(x_e)
\in\mathbb R^{3(n_e-1)}.
$$

> [!abstract] Read the equation
> “Stack the transported coordinates into one vector, apply the same centring basis to x, y and z components, and store the resulting translation-free coordinate vector y sub x.”

The symbol $\otimes$ is the Kronecker product. Here it repeats the residue-space operation for the three Cartesian components. A quantity is **rotation-invariant** when its value stays fixed after a rigid rotation; an interatomic distance is an example. A quantity is **rotation-equivariant** when it rotates together with the molecule; a displacement vector is an example. The network preserves the latter relationship for its geometric vectors.

> [!example] Three residues in one dimension
> For $x=(1,4,7)^\top$, one deterministic sum-zero basis is
> $$
> B_e=
> \begin{bmatrix}
> 1/\sqrt2&1/\sqrt6\\
> -1/\sqrt2&1/\sqrt6\\
> 0&-2/\sqrt6
> \end{bmatrix}.
> $$
> The two intrinsic coordinates are $B_e^\top x\approx(-2.121,-3.674)$. Multiplying back gives $B_eB_e^\top x=(-3,0,3)^\top$, the centred representative. The three original positions have become two translation-free numbers.

#### Context-anchored design

The antigen and fixed framework supply a coordinate frame with origin $a_c$ and rotation $R_c$. Each transported point becomes

$$
y_{x,i}=R_c^\top(x_i-a_c).
$$

First subtract the context origin. Then rotate into the registered context axes. Relative antibody–antigen placement remains present. The frame identifier and the rule for degenerate epitope geometry are stored in the run card.

### 3.6 Dimension counting

Each transported-residue contributes three coordinate values and eight latent values. An anchored state therefore has eleven values per transported-residue:

$$
D=3n_e+8n_e=11n_e.
$$

The unanchored profile removes three global-translation dimensions:

$$
D=11n_e-3.
$$

Figure 4F gives the corresponding anchored and unanchored dimension counts.

For our antigen-anchored twenty-residue edit,

$$
D=11(20)=220.
$$

An eligible unanchored version of the complete 130-residue VHH transports all active residues because $e_{\mathrm{res}}=m_{\mathrm{res}}$. Its dimension is

$$
D=3(130-1)+8(130)=387+1040=1427.
$$

### 3.7 Nondimensionalization

Coordinates arrive in ångströms, while latent channels have learned numerical scales. The model converts both to dimensionless values.

$$
\bar y_x=\frac{y_x}{\ell_0},
\qquad
\bar z_{ir}=\frac{z_{ir}-\mu_{z,r}}{\sigma_{z,r}}.
$$

Figure 4F also gives literal coordinate and latent standardization examples.

> [!abstract] Read the equation
> “Divide coordinates by the registered length scale. For latent channel r, subtract its training-set mean and divide by its training-set standard deviation.”

> [!example] Two values on a common numerical scale
> A coordinate value of $6$ Å with $\ell_0=3$ Å becomes $2$. A latent value of $5$ with mean $3$ and standard deviation $1$ also becomes $2$. Their original meanings remain distinct, while their numerical magnitudes become suitable for joint learning.

The packed, dimensionless state is

$$
\bar q=(\bar y_x,\bar z_e)\in\mathbb R^D.
$$

The run card stores $\ell_0$, $\mu_z$, $\sigma_z$, the basis rule, the context-frame identifier, masks, packing order and profile.

## 4. Learning a flow from noise to antibody states

### 4.1 A population of possible antibodies

The model represents a conditional population of molecular states. At the beginning of generation,

$$
\bar q_0\sim\mathcal N(0,I_D).
$$

The expression reads: “Draw the initial dimensionless state from a $D$-dimensional standard Gaussian distribution.” For the anchored example, $D=220$, so every initial candidate is a vector of 220 random numbers.

The endpoint population contains encoded antibody states compatible with the registered generation context; conditioning on a different antigen or epitope changes that population.

### 4.2 A vector field moves each state

[[figures/prompts/fig-05-flow-training|Figure 5 — flow training and sampling]]

**Figure 5. Conditional flow matching learns a deterministic master-time field from tractable path targets.** **A,** The one-dimensional ODE $\mathrm dq/\mathrm du=-q$ carries $q_0=2$ to $q_1=2/e\approx0.736$ and contracts nearby states by $e^{-1}$. The continuity equation $\partial_up_u+\nabla_q\!\cdot(p_uf_u)=0$ describes conservation of the full probability crowd; the plotted crowd is a fixed-seed schematic. **B,** For $q_0=(-1,2)$, $q_1=(3,0)$ and $u=0.25$, the paired linear path gives $q_u=(0,1.5)$ and target velocity $(4,-2)$; prediction $(3.5,-1)$ has squared error $1.25$. For the Gaussian path with $\alpha=u$, $\sigma=1-u$, $q_1=2$, $\zeta=-1$ and $u=0.5$, $q_u=0.5$ and the path derivative is $3$. **C,** Random pairing, minibatch optimal transport pairing and a separately qualified decoder metric comparison define different path families and must record their coupling and volume conventions. **D,** Profile normalisation gives coordinate and latent blocks equal weight per component: $30/60+80/160=0.5+0.5=1$. **E,** The shared clock $u$ drives $t_x=2u-u^2$ and $t_z=u^2$. At $u=0.25$, $(t_x,t_z)=(0.4375,0.0625)$ and $(\dot t_x,\dot t_z)=(1.5,0.5)$, so block-clock head values $(4,2)$ become master-time velocities $(6,1)$. **F,** Training observes a clean endpoint and regresses the supplied path velocity; sampling begins from $q_0\sim p_0$ and integrates the learned field without a known clean endpoint. Every number is an arithmetic teaching example, not a measured or trained-model result. Scientific owners: [[Engine/00 Mathematical Foundations#2. Probability paths and continuous transport]], [[Engine/00 Mathematical Foundations#3. Conditional flow matching]], [[Engine/00 Mathematical Foundations#4. One master clock and two schedules]] and [[Engine/01 Generative Substrate#3. One sampling clock and two schedules]].

The master field is a neural network that returns one velocity component for every state component:

$$
\frac{\mathrm d\bar q_u}{\mathrm du}
=f_\theta(\bar q_u,u,c_{\mathrm{gen}}),
\qquad
\bar q_0\sim p_0.
$$

> [!abstract] Read the equation
> “At progress u, the current state q bar changes in the direction returned by the learned field f theta, using the registered generation context.”

| Symbol | Type and shape | Meaning |
|---|---:|---|
| $u$ | scalar in $[0,1]$ | solver progress |
| $\bar q_u$ | vector in $\mathbb R^D$ | current dimensionless molecular state |
| $f_\theta$ | function returning $\mathbb R^D$ | learned master-time velocity |
| $c_{\mathrm{gen}}$ | record | antigen, epitope, framework and direct model conditions |
| $p_0$ | density | registered base distribution |

> [!example] One-dimensional contraction
> Let $\mathrm dq/\mathrm du=-q$ and $q_0=2$. The solution is
> $$
> q_u=2e^{-u}.
> $$
> At $u=1$, $q_1=2/e\approx0.736$. Every nearby distance contracts by $e^{-1}$.

The numerical solver approximates this continuous curve with finite steps. Training learns the field; generation integrates it.

### 4.3 The continuity equation describes the whole crowd

The ODE follows one candidate. The continuity equation follows the density of all candidates:

$$
\partial_u p_u(\bar q\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}})
+\nabla_{\bar q}\!\cdot
\left[p_u(\bar q\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}})
f_\theta(\bar q,u,c_{\mathrm{gen}})\right]=0.
$$

> [!abstract] Read the equation
> “The change in density with progress u plus the divergence of probability carried by the field equals zero.”

The equation states conservation of probability. A region with positive divergence expands and its density decreases; a region with negative divergence contracts and its density increases. The regularity assumptions and continuous-flow construction appear in [2] and [[Engine/00 Mathematical Foundations#2. Probability paths and continuous transport]].

### 4.4 How conditional flow matching creates a training target

Figure 5B gives the paired-path regression target and its literal squared-error calculation.

During training, the clean endpoint is known. One training example proceeds as follows:

1. Encode a real antibody example as $\bar q_1$.
2. Draw a base state $\bar q_0$.
3. Draw a random progress value $u$.
4. Construct an intermediate state $\bar q_u$.
5. Compute the target velocity from the chosen path.
6. Ask the network to predict that velocity.
7. Square the prediction error and average over examples.

For a paired linear path,

$$
\bar q_u=(1-u)\bar q_0+u\bar q_1,
\qquad
v_{\mathrm{target}}=\bar q_1-\bar q_0.
$$

The training loss is

$$
\mathcal L_{\mathrm{CFM}}
=\mathbb E\!\left[
\left\|f_\theta(\bar q_u,u,c_{\mathrm{gen}})
-(\bar q_1-\bar q_0)\right\|_2^2
\right].
$$

> [!abstract] Read the loss
> “Average the squared distance between the velocity predicted by the network and the velocity supplied by the conditional training path.”

> [!example] One hand calculation
> Let $\bar q_0=(-1,2)$, $\bar q_1=(3,0)$ and $u=0.25$. Then
> $$
> \bar q_u=0.75(-1,2)+0.25(3,0)=(0,1.5),
> $$
> and the target velocity is $(4,-2)$. If the network predicts $(3.5,-1)$, the squared error is
> $$
> (3.5-4)^2+(-1+2)^2=0.25+1=1.25.
> $$

Conditional flow matching supplies a tractable regression objective whose parameter gradient matches the marginal flow-matching objective under the source assumptions. [2]

### 4.5 Gaussian conditional paths

A second path mixes clean signal and Gaussian noise:

$$
\bar q_u=\alpha(u)\bar q_1+\sigma(u)\zeta,
\qquad
\zeta\sim\mathcal N(0,I_D).
$$

The Gaussian construction is the second worked path in Figure 5B.

The schedule $\alpha(u)$ controls clean signal and $\sigma(u)$ controls noise. An exact-data endpoint uses $\alpha(0)=0$, $\sigma(0)=1$, $\alpha(1)=1$ and $\sigma(1)=0$. A smoothed endpoint retains a declared positive terminal noise scale.

Differentiating gives

$$
\frac{\mathrm d\bar q_u}{\mathrm du}
=\alpha'(u)\bar q_1+\sigma'(u)\zeta.
$$

> [!example] Midpoint
> Choose $\alpha(u)=u$, $\sigma(u)=1-u$, $\bar q_1=2$, $\zeta=-1$ and $u=0.5$. Then $\bar q_u=0.5$ and the target velocity is $2-(-1)=3$.

### 4.6 Pairing changes the difficulty of the path

Figure 5C compares random, minibatch optimal transport and decoder metric path families.

A minibatch contains several base states and several data endpoints. A coupling decides which base state is paired with which endpoint. Random pairing can create long, crossing paths. Minibatch optimal transport coupling favors a lower-cost assignment and can shorten those paths. [3]

A decoder-informed comparison path can curve according to molecular change, because a straight latent segment may decode into a curved all-atom path. This comparison is implemented and qualified as a separate profile. [4]

### 4.7 Balancing coordinate and latent errors

The coordinate block and latent block have different widths. The training loss averages squared error within each block:

$$
\mathcal L_{\mathrm{block}}
=\lambda_x\frac{\|r_x\|_2^2}{d_x}
+\lambda_z\frac{\|r_z\|_2^2}{8n_e}.
$$

Figure 5D shows why the coordinate and latent blocks are normalised per component.

| Symbol | Meaning |
|---|---|
| $r_x$ | coordinate-head prediction error |
| $r_z$ | latent-head prediction error |
| $d_x$ | coordinate dimension, $3n_e$ or $3n_e-3$ |
| $8n_e$ | latent dimension |
| $\lambda_x,\lambda_z$ | registered block weights |

> [!example] Equal per-component error
> If $d_x=60$, $\|r_x\|^2=30$, $8n_e=160$, $\|r_z\|^2=80$ and both weights equal one, then
> $$
> \mathcal L_{\mathrm{block}}=30/60+80/160=0.5+0.5=1.
> $$

Dimension normalisation prevents a wide block from dominating solely because it contains more numbers.

### 4.8 One solver clock, two biological schedules

Backbone geometry and latent residue chemistry may advance at different rates while sharing one solver variable $u$.

$$
t_x=t_x(u),
\qquad
t_z=t_z(u),
\qquad
t_x(0)=t_z(0)=0,
\qquad
t_x(1)=t_z(1)=1.
$$

Both schedules map $[0,1]$ to $[0,1]$. They are absolutely continuous and nondecreasing, so they possess integrable derivatives almost everywhere and move each state block forward or leave it stationary.

Figure 5E shows how the two biological schedules share one solver clock.

The coordinate head predicts velocity per unit of coordinate-schedule progress. The latent head predicts velocity per unit of latent-schedule progress. The chain rule converts both to master-time units:

$$
f_\theta(\bar q,u,c_{\mathrm{gen}})
=
\begin{bmatrix}
\dot t_x(u)v_\theta^x(\bar q,t_x,t_z,c_{\mathrm{gen}})\\
\dot t_z(u)v_\theta^z(\bar q,t_x,t_z,c_{\mathrm{gen}})
\end{bmatrix}.
$$

> [!abstract] Read the equation
> “Multiply each block head by the slope of its schedule, then stack the coordinate and latent contributions into one master-time field.”

> [!example] Geometry leads chemistry
> Choose $t_x(u)=2u-u^2$ and $t_z(u)=u^2$. At $u=0.25$,
> $$
> t_x=0.4375,\quad t_z=0.0625,\quad \dot t_x=1.5,\quad \dot t_z=0.5.
> $$
> If the schedule-time head outputs are $4$ and $2$, their master-time contributions are $1.5(4)=6$ and $0.5(2)=1$.

The schedule derivative is applied exactly once. The same convention governs training, generation, editing and density accumulation. [[Data curation & availability/03 Claim approval#Project definitions and derived contracts|DEF-TIME-01]]

### 4.9 Training and sampling use the same learned field differently

Figure 5F contrasts the information available during training with the information available during sampling.

During training, both endpoints are available and the path supplies a target velocity. During generation, only $\bar q_0$, the contexts and the learned field are available. The solver integrates the field and the frozen decoder converts the final state to a molecular proposal.

## 5. Decoding the state into a molecular object

### 5.1 Why decoding has an order

The transported state carries $C_\alpha$ coordinates and eight latent values per transported-residue. A usable antibody proposal also needs amino-acid identities, an atom-existence mask, and coordinates for the remaining atoms. Residue identity determines atom existence: glycine has no $C_\beta$, while serine and tryptophan carry different side-chain atoms.

[[figures/prompts/fig-06-decoder|Figure 6 — decoder factorisation and dynamics]]

**Figure 6. Causal decoding turns the transported state into a sequence-dependent molecular object.** **A,** The mixed law is evaluated in dependency order: transported state density, editable-sequence probability, clamped context tokens, the deterministic Atom37 mask of the assembled sequence, and the conditional density of present non-$C_\alpha$ atoms. Counting measure applies to sequence choices, point masses enforce fixed tokens and the exact mask, and Lebesgue measure applies only to present transported coordinates. [[Engine/00 Mathematical Foundations#5. Partially latent factorisation and decoder]] **B,** A literal branch calculation multiplies $P(\mathrm{Ser})=0.7$ by a declared conditional coordinate density of $0.2$, giving $0.14$ times the transported state density; these values explain the factorization and are not model output. **C,** With three coordinate dimensions scaled by $\ell_0=2$ and one latent dimension scaled by $2$, the Jacobian determinant is $2^3\times2=16$, so the physical density is the dimensionless density divided by $16$. [[Engine/00 Mathematical Foundations#5. Partially latent factorisation and decoder]] **D,** The encoder-decoder is trained and qualified before its weights are frozen. The frozen continuous surface supplies gradients and the decoder metric; the hard surface supplies exact sequence, atom mask and coordinates for export and molecular checks. [[Engine/01 Generative Substrate#2.1 The differentiable decoder surface]] **E,** A three-state illustrative CTMC uses the valid generator row $(-0.3,0.2,0.1)$ for alanine, whose entries sum to zero. From alanine, a first-order step of $\Delta u=0.1$ gives probabilities $(0.97,0.02,0.01)$ for alanine, serine and tyrosine. [[Engine/00 Mathematical Foundations#6. Discrete sequence generators]] **F,** Four declared idealized coordinates give the ordered improper torsion $\operatorname{dihedral}(N,C_\alpha,C,C_\beta)=-35^\circ=-0.611$ rad. The panel is a coordinate calculation, not an accession-backed molecular rendering; an accepted interval belongs to the registered stereochemistry contract. [[Engine/00 Mathematical Foundations#10. Decoder-feature geometry]] Solid arrows show required causal execution; dashed amber arrows show alternatives or post-freeze consumers. Abbreviations: CTMC, continuous-time Markov chain.

The decoder law follows this dependency order:

1. decode probabilities for the designable amino-acid identities;
2. join the fixed framework identities;
3. compute the exact Atom37 mask from the assembled sequence;
4. decode coordinates for the non-$C_\alpha$ atoms selected by that mask.

The joint law is

$$
\begin{aligned}
&p_{\theta,\phi}(\bar q,s_m,M_{\mathrm{atom}},y_e
\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}})\\
&\quad=p_\theta(\bar q\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}})
p_\phi(s_d\mid x_{C\alpha,e},z_e,c_{\mathrm{gen}})
\delta_{s_{m\setminus d}^{c}}(s_{m\setminus d})\\
&\qquad\quad\times
\delta_{M_{\mathrm{atom}}(s_m)}(M_{\mathrm{atom}})
p_\phi(y_e\mid s_m,M_{\mathrm{atom}},x_{C\alpha,e},z_e,c_{\mathrm{gen}}).
\end{aligned}
$$

The products encode a chain of conditional choices. Each factor is evaluated after its required conditioning objects have been produced by earlier decoder steps. The formal measure and support live in [[Engine/00 Mathematical Foundations#5. Partially latent factorisation and decoder]]; the concrete instance lives in [[Engine/01 Generative Substrate#2. Decoder factorisation]].

Here $y_e=x_{\neg C\alpha,e}$ denotes the transported non-$C_\alpha$ atom coordinates. The intrinsic backbone coordinate chart remains $y_x$.

> [!abstract] Read the factorization
> “Take the density of the transported state; multiply by the probability of the editable sequence; enforce the fixed sequence entries; enforce the atom mask determined by the complete sequence; then multiply by the conditional density of the remaining atom coordinates.”

| Symbol | Meaning | Shape |
|---|---|---:|
| $s_m$ | assembled active sequence | $n_m$ tokens |
| $s_d$ | designable sequence entries | $n_d$ tokens |
| $s_{m\setminus d}^{c}$ | clamped context entries | $n_m-n_d$ tokens |
| $M_{\mathrm{atom}}(s_m)$ | exact Atom37 existence mask | $[n_m,37]$ |
| $y_e$ | packed coordinates of non-$C_\alpha$ atoms present under the sequence-dependent mask | $[N_{\mathrm{atom},e}^{\neg C\alpha},3]$ in the probability law, where $N_{\mathrm{atom},e}^{\neg C\alpha}$ counts present transported non-$C_\alpha$ mask slots; padded storage may use `[n_e,36,3]` |
| $\delta_a(b)$ | point mass that is one when $b=a$ and zero otherwise | deterministic constraint |

The active coordinate count is

$$
N_{\mathrm{atom},e}^{\neg C\alpha}
=\sum_{i:e_{\mathrm{res},i}=1}
\sum_{k=1}^{36}
M_{\neg C\alpha}(s_m)_{ik}.
$$

The mask $M_{\neg C\alpha}$ is the 36 non-$C_\alpha$ columns of the full Atom37 mask $M_{\mathrm{atom}}$. Read the condition below the first summation sign as “include residue $i$ when its transported-residue mask entry equals one.” The inner sum counts present non-$C_\alpha$ slots for that residue; the outer sum adds those counts across all transported residues.

> [!example] One branch of the decoder
> Suppose a design site has $P(\mathrm{Ser})=0.7$. Given serine, the coordinate density at one proposed side-chain arrangement is $0.2$ in the declared coordinate measure. That branch contributes $0.7(0.2)=0.14$ times the transported state density. Fixed framework tokens and the exact serine atom mask contribute point masses of one when they match.

Figure 6B works through one sequence-conditioned branch of the decoder law.

The partially latent representation follows the architectural precedent of La-Proteina. Omniverso supplies the antibody contexts, factorization and gates. [5]

### 5.2 Decoder training and freezing

Figure 6D shows the decoder's train–qualify–freeze boundary and its two downstream surfaces.

The encoder–decoder is trained before the generative field. Its objectives include sequence cross-entropy, coordinate reconstruction and the declared latent regularization. Qualification checks residue identity, all-atom geometry, stereochemistry, interface reconstruction and format masks. Once qualified, the decoder is frozen for flow training, guidance and system evaluation.

Freezing gives downstream components a stable molecular interface. A change in decoder weights changes the meaning of the latent state, the decoder Jacobian, and every decoder-space trust region.

### 5.3 Continuous and hard decoder surfaces

Optimisation needs a differentiable output; molecular export needs exact discrete chemistry. The decoder therefore exposes two surfaces.

| Surface | Contents | Consumer |
|---|---|---|
| continuous $h_\phi$ | one differentiable vector assembled from the three feature groups below | gradients, metric and trust region |
| hard decoder | selected sequence, exact Atom37 mask and decoded coordinates | structure export and molecular gates |

The continuous vector joins three differentiable feature groups:

1. **Backbone position:** the raw $C_\alpha$ coordinates are expressed in the selected profile and divided by the registered length scale, giving three dimensionless values per assembled residue.
2. **Remaining atoms:** the decoder predicts a mean coordinate for each non-$C_\alpha$ Atom37 slot and multiplies it by that slot's soft occupancy. This gives $36\times3=108$ dimensionless values per assembled residue while preserving gradients through uncertain residue identity.
3. **Sequence identity:** twenty amino-acid probabilities are centred and divided by their registered channel scales. The result keeps the full soft identity distribution available to differentiation.

The continuous feature vector contains $131n_m$ components:

$$
D_h=n_m(3+108+20)=131n_m.
$$

The terms are three $C_\alpha$ coordinates, $36\times3=108$ non-$C_\alpha$ coordinate components, and twenty amino-acid probabilities per assembled residue.

> [!tip]- Tensor mapping
> For a batch size $B$, sequence probabilities have shape `[B,n_m,20]`, Atom37 masks `[B,n_m,37]`, hard coordinates `[B,n_m,37,3]`, and the continuous feature map `[B,131 n_m]`. One joint soft-token decoder call constructs the continuous surface. [[Error management/03 Numerical and interface contracts#2.2 Deterministic soft-token feature map]]

### 5.4 Change of units changes a density value

Standardization changes the volume represented by one numerical unit. When a density is converted back to physical coordinates and raw latent scales, the density is divided by the absolute determinant of the transformation.

Figure 6C gives the literal Jacobian-determinant calculation for this change of units.

Let $q_{\mathrm{phys}}=(y_x,z_e)$ denote coordinates in the selected physical profile chart together with unstandardized latent values. With coordinate scale $\ell_0$ and eight latent-channel scales $\sigma_{z,r}$,

$$
p_\theta^{\mathrm{phys}}(y_x,z_e\mid c_{\mathrm{gen}})
=p_\theta(\bar q\mid c_{\mathrm{gen}})
\left|
\det\frac{\partial\bar q}{\partial q_{\mathrm{phys}}}
\right|
=\frac{p_\theta(\bar q\mid c_{\mathrm{gen}})}
{\ell_0^{d_x}\displaystyle\prod_{r=1}^{8}
\sigma_{z,r}^{\,n_e}}.
$$

> [!abstract] Read the equation
> “Take the density measured per dimensionless volume and multiply by the absolute local volume-scaling factor from physical coordinates to standardized coordinates.” The determinant measures how a tiny coordinate box changes volume under the transformation.

> [!example] Stretched volume
> Suppose three coordinate dimensions are scaled by $\ell_0=2$ and one latent dimension by $\sigma_z=2$. One dimensionless unit box corresponds to a physical volume factor $2^3(2)=16$. The physical density is the dimensionless density divided by $16$.

The visible decoded molecule can receive contributions from several latent states. Holding the physical intrinsic coordinate $y_x$ fixed, its marginal density integrates over the transported latent:

$$
p_{\theta,\phi}^{\mathrm{decoded}}
\!\left(y_x,s_m,M_{\mathrm{atom}},y_e\mid c_{\mathrm{gen}}\right)
=\int
p_{\theta,\phi}^{\mathrm{phys}}
\!\left(y_x,z_e,s_m,M_{\mathrm{atom}},y_e\mid c_{\mathrm{gen}}\right)
\,\mathrm dz_e.
$$

This integral means “sum the continuous density contributions from every transported latent $z_e$ compatible with the visible sequence, mask and coordinates.” The complete physical change-of-measure derivation is in [[Engine/00 Mathematical Foundations#5. Partially latent factorisation and decoder]].

### 5.5 A discrete sequence process

Some editing profiles move directly among allowed amino-acid assignments. A continuous-time Markov chain uses a rate matrix $Q_u^{\mathrm{seq}}$:

$$
Q_u^{\mathrm{seq}}(r,r')\ge0\quad(r\ne r'),
\qquad
Q_u^{\mathrm{seq}}(r,r)
=-\sum_{r'\ne r}Q_u^{\mathrm{seq}}(r,r').
$$

Figure 6E shows a valid three-state generator row and one first-order sequence step.

Off-diagonal entries are jump rates. The negative diagonal makes each row sum to zero, which preserves total probability. The forward equation is

$$
\frac{\mathrm d}{\mathrm du}P_u(r')
=\sum_r P_u(r)Q_u^{\mathrm{seq}}(r,r').
$$

Here $r$ and $r'$ are complete admissible assignments of the editable sequence positions. A transition changes one or more positions according to the registered generator; clamped positions are absent from this state space.

> [!abstract] Read the equations
> “Every off-diagonal entry is a nonnegative jump rate from assignment r to assignment r prime. The diagonal is the negative total rate of leaving r. The probability of r prime changes by adding the probability currently at each r times its rate into r prime.”

> [!example] One residue with three choices
> From alanine, let the rate to serine be $0.2$ and the rate to tyrosine be $0.1$. The alanine diagonal is $-0.3$. Over a small step $\Delta u=0.1$, the first-order probabilities are approximately $0.97$ for remaining alanine, $0.02$ for serine and $0.01$ for tyrosine.

Protein co-design and generator matching provide the stored source basis for discrete generator constructions. The project interface is specified in [[Engine/00 Mathematical Foundations#6. Discrete sequence generators]] and [[Engine/05 Maturation and Modification]]. [8,7]### 5.6 Chirality is checked after hard decoding

For every decoded non-glycine residue, Omniverso evaluates the ordered improper torsion

$$
\chi_i=\operatorname{dihedral}
(N_i,C_{\alpha i},C_i,C_{\beta i})
\in(-\pi,\pi].
$$

Figure 6F fixes the ordered improper-torsion convention used by the hard-decoded check.

The atom order defines the sign convention. The angle is periodic: values separated by $2\pi$ represent the same orientation. The check records missing atoms, the accepted L-residue interval and the domain-level uncertainty procedure.

> [!example] Degrees and radians
> An improper torsion of $-35^\circ$ equals
> $$
> -35\pi/180\approx-0.611\ \text{radians}.
> $$
> Acceptance depends on the registered reference convention and tolerance.

The statistic belongs to the discrete molecular output because the amino-acid identity and all four atoms must already exist.

## 6. Stochastic sampling and molecular guidance

### 6.1 Stochastic interpolants and the score

A stochastic interpolant adds a noise term that vanishes at the endpoints:

$$
\bar q_u
=\mathcal I(u,\bar q_0,\bar q_1)+\gamma(u)\zeta,
\qquad
\zeta\sim\mathcal N(0,I_D),
$$

with $\gamma(0)=\gamma(1)=0$ and $\gamma(u)>0$ inside the interval.

[[figures/prompts/fig-07-stochastic-density|Figure 7 — stochastic interpolation and density]]

**Figure 7. Stochastic interpolation and continuous-flow density tracking use compatible local differential quantities.** **A,** An illustrative stochastic interpolant adds a Gaussian bridge term $\gamma(u)\zeta$ to a deterministic endpoint interpolation; $\gamma$ vanishes at $u=0$ and $u=1$. For the separate arithmetic example $\gamma=0.4$ and $\mathbb E[\zeta\mid q]=-0.5$, the score is $-(-0.5)/0.4=1.25$. The score is a gradient of model log density, not a binding or pose score. [[Engine/00 Mathematical Foundations#7. Stochastic interpolants and the score channel]] **B,** Adding $\epsilon\nabla\log p$ to the drift and diffusion $\sqrt{2\epsilon}\,\mathrm dW$ preserves the same one-time marginals because $-\nabla\cdot(\epsilon\nabla p)+\epsilon\Delta p=0$. This statement requires the matched velocity and score of the same interpolant. [6] **C,** For $\mathrm dq/\mathrm du=\beta q$, the divergence is $\beta$ and $\log p_u-\log p_0=-\beta u$. Contraction with $\beta=-1$ raises log density by one over the unit interval; expansion with $\beta=1$ lowers it by one. In Omniverso, the intrinsic divergence is the schedule-weighted trace of the coordinate and latent diagonal Jacobian blocks. [[Engine/00 Mathematical Foundations#15. Intrinsic divergence and continuous-flow density]] **D,** For $J=\begin{bmatrix}2&7\\0&-1\end{bmatrix}$, complementary Rademacher probes $(1,1)$ and $(1,-1)$ give quadratic forms $8$ and $-6$; their mean is $1=\operatorname{tr}(J)$. The paired cancellation is exact for this arithmetic example, while a finite set of independently sampled probes is generally an estimator. [[Engine/00 Mathematical Foundations#15.3 Hutchinson trace estimation]] Curves and values in all panels are declared mathematical examples, not empirical Omniverso results.

| Symbol | Meaning |
|---|---|
| $\mathcal I$ | deterministic interpolation between endpoints |
| $\gamma(u)$ | width of the added Gaussian bridge noise |
| $\zeta$ | standard Gaussian noise vector |
| $s_u(q)=\nabla_q\log p_u(q)$ | score, pointing toward locally increasing log density |

For the Gaussian kernel, the score identity is

$$
s_u(q)
=-\frac1{\gamma(u)}
\mathbb E[\zeta\mid\bar q_u=q].
$$

> [!abstract] Read the score identity
> “At state q and progress u, average the hidden bridge-noise vector over all endpoint pairs that could have produced q, divide by the noise width gamma, and reverse the sign.” This score is a direction in molecular state space toward locally higher model density. It is distinct from a binding, affinity or pose score.

> [!example] One-dimensional score
> Let the deterministic midpoint be $1$, let $\gamma=0.4$, and suppose the conditional noise estimate is $\mathbb E[\zeta\mid q]=-0.5$. Then the score is $-(-0.5)/0.4=1.25$.

A matched SDE can share the same intermediate densities as the deterministic interpolant while adding Brownian diffusion. The drift includes the score term that balances the chosen diffusivity. The exact construction and Fokker–Planck cancellation are developed in [[Engine/00 Mathematical Foundations#7. Stochastic interpolants and the score channel]] and [6].

### 6.2 The decoder Jacobian is a sensitivity table

The continuous decoder is a function

$$
h_\phi(\,\cdot\,,c_{\mathrm{gen}}):
\mathbb R^D\longrightarrow\mathbb R^{D_h}.
$$

Its Jacobian is

$$
J_h
=\frac{\partial h_\phi(\bar q,c_{\mathrm{gen}})}{\partial\bar q}
\in\mathbb R^{D_h\times D}.
$$

Figure 3E treats the decoder Jacobian as a local sensitivity table and computes one feature change.

Column $b$ asks: “Which decoded features change when state component $b$ changes slightly?” Row $a$ asks: “Which state components influence decoded feature $a$?” For a small update $\Delta q$,

$$
h_\phi(\bar q+\Delta q)-h_\phi(\bar q)
\approx J_h\Delta q.
$$

> [!example] Two inputs and two decoded features
> If
> $$
> J_h=
> \begin{bmatrix}2&0\\0&1\end{bmatrix},
> \qquad
> \Delta q=(0.1,0.1),
> $$
> then the predicted feature change is $(0.2,0.1)$. The first state direction changes its decoded feature twice as strongly.

### 6.3 A decoder-informed local metric

Equal steps in latent space can produce unequal molecular changes. Omniverso assigns a local squared length

$$
\|\Delta q\|_{G_\phi}^2
=\Delta q^\top G_\phi\Delta q,
$$

where $\Delta q\in\mathbb R^D$ is a proposed state-space step. With

$$
G_\phi(\bar q,c_{\mathrm{gen}},c_{\mathrm{guide}})
=J_h^\top W_h(c_{\mathrm{guide}})J_h
+\tau_{\mathrm{ridge}} I_D,
\qquad
J_h\in\mathbb R^{D_h\times D},
\qquad
W_h(c_{\mathrm{guide}})
=W_h(c_{\mathrm{guide}})^\top\succeq0,
\qquad
\tau_{\mathrm{ridge}}>0,
$$

Figure 3F turns that sensitivity into a ridge-regularized local metric and evaluates one step length.

$W_h(c_{\mathrm{guide}})\in\mathbb R^{D_h\times D_h}$ gives declared relative weights to standardized, dimensionless decoded features. The notation $W_h\succeq0$ means every quadratic form $v^\top W_hv$ is nonnegative. Technical interfaces name the same feature-weight object `W` or `W_interface`. The ridge $\tau_{\mathrm{ridge}}I_D$, stored as `tau_G`, makes every nonzero state direction strictly positive and supports a stable linear solve:

$$
\Delta q^\top G_\phi\Delta q
=\|W_h^{1/2}J_h\Delta q\|_2^2
+\tau_{\mathrm{ridge}}\|\Delta q\|_2^2>0
\quad\text{for }\Delta q\ne0.
$$

> [!abstract] Read the metric
> “Measure a state direction by the weighted molecular feature change predicted by the frozen decoder, then add a small Euclidean ridge.”

> [!example] Molecular step length
> With $G=\operatorname{diag}(4.1,1.1)$ and $\Delta q=(0.1,0.2)$,
> $$
> \|\Delta q\|_G
> =\sqrt{4.1(0.1)^2+1.1(0.2)^2}
> =\sqrt{0.085}\approx0.292.
> $$

> [!example] Building the metric in two dimensions
> Let $J_h=\operatorname{diag}(2,1)$, $W_h=I_2$ and $\tau_{\mathrm{ridge}}=0.1$. Then
> $$
> J_h^\top W_hJ_h
> =\begin{bmatrix}2&0\\0&1\end{bmatrix}
> \begin{bmatrix}2&0\\0&1\end{bmatrix}
> =\begin{bmatrix}4&0\\0&1\end{bmatrix},
> $$
> so $G_\phi=\operatorname{diag}(4.1,1.1)$. A unit change in the first state component has larger molecular feature cost because the decoder changes the first feature twice as strongly.

The trust region requires $\|\Delta q\|_G\le\Delta_G$ for a registered radius $\Delta_G$, stored as `r_G` in the steering contract. It imposes a local step limit; qualification experiments determine which radii provide acceptable linearization error. The project definition and numerical checks are in [[Engine/00 Mathematical Foundations#10. Decoder-feature geometry]]. A smooth decoder induces the pullback form used here. [7]

### 6.4 Guidance bends the learned trajectory

[[figures/prompts/fig-08-guidance-smc|Figure 8 — guidance and support conditions]]

**Figure 8. Deterministic decoder-aware guidance and stochastic particle correction have separate mathematical contracts.** **A,** With $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$, the minimum-norm convex combination uses $\lambda^*=(0.8,0.2)$ and gives $w=(0.8,0.4)$. Both $g_1^\top w$ and $g_2^\top w$ equal $\lVert w\rVert_2^2=0.8$, so $-w$ is a common first-order descent direction while $w\ne0$. [[Engine/00 Mathematical Foundations#14. Multiple-gradient descent]] **B,** Typed clean-endpoint utilities produce scaled losses, the decoder metric preconditions their gradients, MGDA forms a common direction, and the trust bound limits the finite update. The candidate is then hard-decoded and tested against exact molecular constraints; a failed hard check rejects the update. [[Engine/03 A-Priori Property Steering]] **C,** A stochastic importance ratio is defined only when every transition with positive base-kernel mass also has proposal support, written $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$. The valid schematic places base support inside proposal support; the invalid schematic omits part of the base support. The incremental weight is $\Psi_j\,\mathrm d\mathsf K_j/\mathrm d\mathsf R_j$ at the sampled transition. Distinct deterministic ODE updates are generally mutually singular and are evaluated through their controlled pushforwards rather than this ratio. [[Engine/00 Mathematical Foundations#9. Sequential Monte Carlo for a stochastic guided path]] **D,** Four equal normalised weights give $\mathrm{ESS}=4$. Weights $(0.85,0.05,0.05,0.05)$ give $\mathrm{ESS}=1/(0.85^2+3\times0.05^2)\approx1.37$, so four stored particles represent about 1.37 equally weighted trajectories. A zero or nonfinite total weight is a hard degeneracy failure; an admitted resampling step transfers ancestry and resets pre-increment weights to equality. [[Engine/00 Mathematical Foundations#9. Sequential Monte Carlo for a stochastic guided path]] Values in panels A and D are literal arithmetic examples, not measured results.

Let $U(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}})$ be a dimensionless utility, with larger values preferred. The decoder features use the generation context; head identity, panel members, gains, feature weights and trust limits come from the steering context. The controlled field is

$$
\widetilde f(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}})
=f_\theta(\bar q,u,c_{\mathrm{gen}})
+\kappa(u;c_{\mathrm{guide}})
G_\phi(\bar q,c_{\mathrm{gen}},c_{\mathrm{guide}})^{-1}
\nabla_{\bar q}U
(\bar q,u,c_{\mathrm{gen}},c_{\mathrm{guide}}).
$$

> [!abstract] Read the equation
> “Start with the learned master-time field and add a gain-scaled utility direction preconditioned by the decoder metric.”

> [!example] One guided update
> If $\nabla U=(2,1)$ and $G=\operatorname{diag}(4,1)$, then $G^{-1}\nabla U=(0.5,1)$. With gain $\kappa=0.2$, guidance adds $(0.1,0.2)$ to the master-time field.

The controlled ODE defines its own endpoint distribution. Fixed-horizon guided and unguided runs compare utility enrichment, geometry change, diversity and solver sensitivity under matched seeds and budgets. [[Data curation & availability/03 Claim approval#Project definitions and derived contracts|DEF-GUIDANCE-01]]

### 6.5 Several biological objectives

Suppose the active scaled losses are:

- $\widetilde L_1$: poor target-pair binding score;
- $\widetilde L_2$: poor epitope placement;
- $\widetilde L_3$: high generic polyspecificity;
- $\widetilde L_4$: high predicted presentation or chemical-liability burden.

Their state gradients are

$$
g_i=\nabla_{\bar q}\widetilde L_i.
$$

Metric-preconditioned directions are $a_i=G_\phi^{-1}g_i$. Omniverso solves

$$
\lambda_{\mathrm{MGDA}}^*
=\arg\min_{\lambda_{\mathrm{MGDA}}\in\Delta_{n_f}}
\left\|
\sum_{i=1}^{n_f}\lambda_{i}^{\mathrm{MGDA}} a_i
\right\|_{G_\phi}^2,
\qquad
w=\sum_i(\lambda_i^{\mathrm{MGDA}})^*a_i.
$$

Figure 8A gives the two-objective MGDA calculation and its common-descent check.

| Symbol | Meaning |
|---|---|
| $n_f$ | number of active objective functions |
| $g_i\in\mathbb R^D$ | gradient of scaled loss $i$ |
| $a_i\in\mathbb R^D$ | metric-preconditioned direction $G_\phi^{-1}g_i$ |
| $\lambda_i^{\mathrm{MGDA}}$ | nonnegative objective-mixture coefficient; the coefficients sum to one |
| $\Delta_{n_f}$ | simplex containing all valid MGDA coefficient vectors |
| $w\in\mathbb R^D$ | minimum-metric-norm convex combination |

The simplex $\Delta_{n_f}$ contains nonnegative weights that sum to one. The optimiser selects the point with the smallest $G_\phi$-metric norm in the convex hull of the directions. When $w\ne0$, the update $-w$ decreases every active scaled loss to first order.

> [!example] Two objectives
> Let $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$. The optimum is $(\lambda_1^{\mathrm{MGDA}})^*=0.8$, $(\lambda_2^{\mathrm{MGDA}})^*=0.2$, so
> $$
> w=0.8(1,0)+0.2(0,2)=(0.8,0.4).
> $$
> Both dot products equal the squared length:
> $$
> g_1^\top w=g_2^\top w=0.8=\|w\|_2^2.
> $$

A finite step of size $h>0$ must also satisfy

$$
h\|w\|_{G_\phi}\le\Delta_G.
$$

This is the same decoder metric trust radius used by single-objective guidance.
Acceptance then directly evaluates every scaled loss, the decoder trust region and
all hard molecular constraints. The complete project derivation is in
[[Engine/00 Mathematical Foundations#14. Multiple-gradient descent]]. The Euclidean
minimum-norm construction and common-descent result are sourced to the stored MGDA
originals; the decoder metric and finite-step contract are local Omniverso
derivations. [13,12]Figure 8B follows the deterministic guidance path from typed utilities through hard molecular checks.

The guidance pipeline starts from a current state, estimates the clean endpoint used by the utilities, evaluates typed soft heads, solves the metric system, applies the trust cap, integrates the controlled field, hard-decodes the candidate and runs exact molecular checks.

### 6.6 Importance weighting for a stochastic sampler

Sequential Monte Carlo applies only to a registered stochastic transition profile satisfying

$$
\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)
$$

for every admitted increment. Read $\ll$ as “is absolutely continuous with respect to.” Every move that can receive positive mass under the reference kernel $\mathsf K_j$ must also lie in the support of the guided proposal $\mathsf R_j$. The incremental weight is

$$
\omega_j(q_{j-1},q_j)
=\Psi_j(q_{j-1},q_j)
\frac{\mathrm d\mathsf K_j(q_{j-1},\cdot)}
{\mathrm d\mathsf R_j(q_{j-1},\cdot)}(q_j).
$$

Figure 8C shows the support condition required for a valid stochastic importance ratio.

The potential $\Psi_j(q_{j-1},q_j)\ge0$ assigns the registered path or terminal preference to this transition. The derivative $\mathrm d\mathsf K_j/\mathrm d\mathsf R_j$ is the local reference-to-proposal density ratio at the sampled next state.

> [!abstract] Read the incremental weight
> “Multiply the path preference for the transition by the reference transition density divided by the proposal transition density at the sampled state.”

Figure 8D shows how concentrated particle weights reduce effective sample size.

The density ratio corrects the change of transition proposal. After normalisation, particle weights $\bar w_k$ sum to one. The effective sample size is

$$
\operatorname{ESS}
=\frac1{\sum_{k=1}^{N_{\mathrm p}}\bar w_k^2}.
$$

> [!example] Four stored trajectories, almost one effective trajectory
> Weights $(0.85,0.05,0.05,0.05)$ give
> $$
> \operatorname{ESS}
> =\frac1{0.85^2+3(0.05)^2}
> =\frac1{0.73}\approx1.37.
> $$

When resampling is triggered, selected particles begin the next increment with equal pre-increment weights. A zero total weight is a typed hard failure. Deterministic guided ODEs are evaluated through their controlled pushforward and matched endpoint comparisons. The stochastic correction contract follows the support and target requirements of the stored twisted-sampling source. [8]

## 7. Representing the antibody–antigen interface

### 7.1 How the antigen reaches an editable residue

[[figures/prompts/fig-09-antigen-interface|Figure 9 — antigen interface and metrics]]

**Figure 9. The registered epitope supplies both generation context and a typed placement evaluation.** **A,** An epitope record binds residue identifiers to chain mapping, source provenance and a deterministic local-frame policy. Each available residue becomes an invariant token containing identity, chain, relative position, masked radial distances and local directions. Constructed or unavailable directions retain explicit masks and frame-source flags. A glycan-accessibility envelope is a conditional side channel with central value, width and support mask. [[Engine/02 Antigen Conditioning#3. Antigen residue encoder]] The indexed residue chain is an abstract schema diagram, not a molecular rendering. **B,** Editable antibody state and epitope tokens meet in distance-aware cross-attention. The learned contact object $C_{\mathrm{pred}}$ can gate attention before the context-anchored generator proposes a pose and an independent geometry judge evaluates it. Predicted contact, optimised UOT plan, binding and affinity remain separate typed objects. [[Engine/02 Antigen Conditioning#3.2 Cross-attention in an epitope-centered frame]] **C,** A contact is declared when the minimum present heavy-atom distance between an editable antibody residue and an antigen residue is below the registered cutoff $d_c$. In the literal set example, the requested epitope has ten residues, the pose contacts eight antigen residues and six contacts lie in the epitope. Precision is $6/8=0.75$, coverage is $6/10=0.60$ and $\mathrm{EpiF1}=2(0.75)(0.60)/(0.75+0.60)=0.667$. Precision, coverage and EpiF1 measure placement against the registered epitope; each becomes a native-pose metric only when the epitope and reference geometry come from an experimental complex. [[Engine/02 Antigen Conditioning#2. Contact geometry and epitope registration]] All counts are arithmetic examples rather than Omniverso performance results.

The antigen-conditioning module converts each relevant antigen residue into an invariant token containing residue identity, local geometry, exposure and admitted chemistry features. A deterministic local-frame rule uses backbone atoms when available and a declared fragment fallback when they are missing.

The requested epitope carries provenance. Examples include an experimental contact set, an experimentally mapped patch, a computed pose, a predicted patch and a user-declared patch. Provenance determines which metrics can be interpreted.

Cross-attention connects transported antibody residues to antigen tokens. A soft contact plan prediction $C_{\mathrm{pred}}$ can initialize the optimised contact plan $\Gamma^*_{\mathrm{UOT}}$. The two objects keep separate identifiers: one is a model prediction, and the other is the solution of the declared transport objective.

Glycan scenarios contribute an accessibility envelope. The generated antibody and the antigen are expressed in the same registered context frame. [[Engine/02 Antigen Conditioning]] [[Engine/09 Liability, Immunogenicity and Glycan Channels#4. Glycan-occlusion channel]]

### 7.2 A contact matrix

Let $R_{\mathrm{CDR}}$ contain $n_R$ antibody residues and let $E$ contain $n_E$ epitope residues. A soft contact plan is a nonnegative matrix

$$
\Gamma\in\mathbb R_+^{n_R\times n_E}.
$$

Entry $\Gamma_{ij}$ is a dimensionless allocation weight from antibody residue $i$ to epitope residue $j$. The total $\sum_{ij}\Gamma_{ij}$ is transported contact mass in the mathematical plan. Buried solvent-accessible area remains a separate all-atom quantity measured in square ångströms.

### 7.3 Unbalanced optimal transport

[[figures/prompts/fig-10-contact-uot|Figure 10 — contact plans and unbalanced transport]]

**Figure 10. Unbalanced optimal transport refines a learned contact prediction into a nonnegative plan while permitting unmatched exposure mass.** **A,** $C_{\mathrm{pred}}$ is the learned conditioning output, $\Gamma^{(0)}$ is an optional nonnegative solver initialization and $\Gamma^*_{\mathrm{UOT}}$ is the accepted optimiser result with its residual, tolerance and cost digest. Consumers name the object they read. The contact-first factorization treats $\Gamma$ as an explicit intermediate between antigen context and the generated antibody. [[Engine/02 Antigen Conditioning#4. Contact-plan objective]] **B,** In the declared two-by-two example, $\mu_R=\mu_E=(0.5,0.5)$ and $\Gamma=\operatorname{diag}(0.4,0.3)$. Row and column marginals are both $(0.4,0.3)$, transported contact mass is $0.7$, and $0.3$ remains unmatched against each unit-mass marginal. The generalized divergence $\mathrm{KL}_{\mathrm{gen}}((0.4,0.3)\mid(0.5,0.5))$ is approximately $0.05749$. [[Engine/00 Mathematical Foundations#11.2 Generalised KL divergence]] **C,** With zero diagonal transport cost, $\rho_{\mathrm{OT}}=1$ and $\varepsilon_{\mathrm{OT}}=0.1$, the row penalty, column penalty and entropic-reference penalty are approximately $0.05749$, $0.05749$ and $0.05427$. Their sum is $0.16926$. All terms are dimensionless under the registered cost and exposure scales. [[Engine/00 Mathematical Foundations#11.3 Entropic unbalanced objective]] **D,** The directional antibody-to-epitope objective may use a rectangular chemistry-aware cost and returns a contact plan. A debiased unbalanced Sinkhorn report instead places $\alpha$ and $\beta$ in one common feature space, uses one symmetric ground cost for cross- and self-terms, and adds $\frac{\varepsilon}{2}(\mathfrak m(\alpha)-\mathfrak m(\beta))^2$. For masses $1.0$ and $0.8$ with $\varepsilon=0.1$, this correction is $0.002$. The stated nonnegativity and definiteness properties require the common-space, symmetry, regularity and kernel assumptions recorded by the mathematical owner. [9] Numeric values are arithmetic examples, not learned Omniverso plans.

Let $\mu_R$ and $\mu_E$ be nonnegative exposure masses for antibody and epitope residues. Let $C$ contain geometric and chemical contact costs after division by the registered cost scale, so every entry of $C$ is dimensionless. Omniverso defines

$$
\begin{aligned}
\operatorname{UOT}_{\varepsilon_{\mathrm{OT}},\rho_{\mathrm{OT}}}
(\mu_R,\mu_E)
=\min_{\Gamma\ge0}\;&
\langle\Gamma,C\rangle\\
&+\rho_{\mathrm{OT}}\,\operatorname{KL}_{\mathrm{gen}}
(\Gamma\mathbf1\mid\mu_R)\\
&+\rho_{\mathrm{OT}}\,\operatorname{KL}_{\mathrm{gen}}
(\Gamma^\top\mathbf1\mid\mu_E)\\
&+\varepsilon_{\mathrm{OT}}\,\operatorname{KL}_{\mathrm{gen}}
(\Gamma\mid\mu_R\otimes\mu_E).
\end{aligned}
$$

> [!abstract] Read the objective
> “Choose a nonnegative contact table that minimises contact cost, disagreement with antibody exposure mass, disagreement with epitope exposure mass, and an entropic regularization term.”

| Expression | Read and interpret |
|---|---|
| $\langle\Gamma,C\rangle=\sum_{ij}\Gamma_{ij}C_{ij}$ | total plan-weighted contact cost |
| $\Gamma\mathbf1$ | row sums: contact mass used by each antibody residue |
| $\Gamma^\top\mathbf1$ | column sums: contact mass received by each epitope residue |
| $\mathbf1$ | a vector of ones with the length required by the multiplication |
| $\mu_R\otimes\mu_E$ | outer-product reference table with entry $(\mu_R)_i(\mu_E)_j$; this is a product measure, while §3.5 used $\otimes$ to repeat a matrix operation |
| $\rho_{\mathrm{OT}}>0$ | strength of the two marginal-matching penalties |
| $\varepsilon_{\mathrm{OT}}>0$ | strength of entropic smoothing |

Figure 10B–C gives the two-by-two marginals, generalized-KL terms and total objective.

The generalized KL divergence for nonnegative vectors is

$$
\operatorname{KL}_{\mathrm{gen}}(a\mid b)
=\sum_i\left[
a_i\log\frac{a_i}{b_i}-a_i+b_i
\right],
$$

with the conventions $0\log(0/b)=0$; $a_i>0,b_i=0$ gives $+\infty$; and $a_i=0$ contributes $b_i$. The row and column terms allow exposed residues to remain unmatched at a cost. The entropic term smooths the allocation.

> [!example] Two residues on each side
> Let $\mu_R=\mu_E=(0.5,0.5)$ and $\Gamma=\operatorname{diag}(0.4,0.3)$. Both plan marginals are $(0.4,0.3)$. Their generalized KL divergence from $(0.5,0.5)$ is approximately $0.05749$. With zero diagonal contact cost, $\rho_{\mathrm{OT}}=1$ and $\varepsilon_{\mathrm{OT}}=0.1$, the two marginal terms contribute approximately $0.11499$ and the entropic reference term contributes approximately $0.05427$. The total objective is approximately $0.16926$.

The construction uses standard unbalanced-transport ingredients under the conventions in the stored originals. [15,16,17]### 7.4 A separate debiased comparison

Regularized transport includes self-similarity bias. A debiased unbalanced Sinkhorn divergence combines a cross-object cost, two self-costs and a mass correction.

Figure 10D separates the directional contact plan objective from the common-space debiased comparison.

This comparison requires both measures to live in one common residue-feature space with a symmetric cost. The directional rectangular antibody-to-epitope chemistry cost can still serve the contact plan objective; the common-space divergence uses its own declared cost matrices.

> [!example] Mass correction
> If the total masses are $1.0$ and $0.8$ and the comparison profile uses entropic parameter $\varepsilon=0.1$, the explicit squared-mass correction is
> $$
> \frac{\varepsilon}{2}(1.0-0.8)^2
> =0.05(0.04)=0.002.
> $$

The full equation and definiteness conditions are given in [[Engine/00 Mathematical Foundations#11.3 Entropic unbalanced objective]].

### 7.5 Epitope frame, precision and coverage

The context frame uses a registered origin $a_c$ and rotation $R_c$. For a nonempty requested epitope, its antigen $C_\alpha$ coordinates $x^A_{j,C\alpha}$ can supply the centroid candidate

$$
r_E=\frac1{|E|}\sum_{j\in E}x^A_{j,C\alpha},
\qquad |E|>0.
$$

A deterministic orientation rule completes the frame and records its behaviour for collinear, sparse or missing-atom patches.

Let $\mathcal C$ be the contacted antigen-residue set. For $|E|>0$ and $|\mathcal C|>0$,

$$
P_E=\frac{|\mathcal C\cap E|}{|\mathcal C|},
\qquad
R_E=\frac{|\mathcal C\cap E|}{|E|}.
$$

Figure 9C gives the contact rule and the corresponding epitope precision, coverage and EpiF1 calculation.

> [!abstract] Read the metrics
> “Precision is the fraction of contacted antigen residues that lie in the requested epitope. Coverage is the fraction of requested epitope residues that are contacted.”

> [!example] Requested and observed interface
> Let $|E|=10$, let the pose contact eight antigen residues, and let six contacts fall inside $E$. Then
> $$
> P_E=6/8=0.75,\qquad R_E=6/10=0.60.
> $$
> Their harmonic mean is
> $$
> F_1=
> \begin{cases}
> \dfrac{2P_ER_E}{P_E+R_E},&P_E+R_E>0,\\
> 0,&P_E+R_E=0
> \end{cases}
> \approx0.667.
> $$

The zero branch also covers a contacted set with no overlap with the requested epitope. The no-contact policy sets both metrics to zero and records `no_contact=true`. CHIMERA Bench provides the stored source example for epitope-aware curation and split construction. [10]

## 8. Decisions under model disagreement

### 8.1 Several plausible surrogate worlds

[[figures/prompts/fig-11-risk-portfolio|Figure 11 — ambiguity, calibration and portfolio]]

**Figure 11. Ambiguity-aware utilities feed an exact-size, panel-qualified antibody portfolio.** **A,** three registered ambiguity families stress a common dimensionless utility: a differentiable entropic penalty over finite worlds, a hard Kullback–Leibler (KL) ball, and an offline Wasserstein ball whose ground cost defines which scenario shifts are nearby. The displayed values are worked examples, not Omniverso results. **B,** for reference weights $\pi=(0.5,0.5)$, utilities $(0.9,0.3)$ and risk parameter $\eta=2$, exponential reweighting gives $\nu^*\approx(0.231,0.769)$ and $U_{\mathrm{ent}}\approx0.515$. The poorer surrogate world receives more weight, while the KL penalty limits departure from $\pi$. **C,** the exact-size selector maximises logarithmic target coverage under self-risk, pair-collision and molecular-format constraints. The worked three-candidate example shows diminishing marginal gain as existing target coverage grows. An empty feasible size-$N$ family returns `INFEASIBLE_PORTFOLIO` with its blocking constraints. **D,** pair-specific scores use a frozen signed panel with required and forbidden tiers; generic polyspecificity remains a separate candidate-level channel. Thresholds are fixed on $P_{\mathrm{cal}}$ before the untouched $P_{\mathrm{gen}}$ cohort is created. F-COV is computed from the leave-one-cluster-out $P_{\mathrm{cal}}$ rows and permits panel export only when both signed-arm gap upper confidence limits are at most $0.20$; the separately reported $P_{\mathrm{cal}}$-to-$P_{\mathrm{gen}}$ deployment gaps do not feed F-COV. F-SET is a delivered-set diagnostic that evaluates forbidden-hit proportion and CDR-H3 diversity across held-out folds; its permitted consumer is the optional diversification step. Solid arrows denote required execution. Abbreviations: FDP, false-discovery proportion; KL, Kullback–Leibler; LOCO, leave one cluster out; PSR, polyspecificity reagent. Source record: [[Engine/00 Mathematical Foundations#12. Utility under model ambiguity]], [[Engine/00 Mathematical Foundations#13. Fixed-size portfolio design]], and [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]]. Renderer: Python 3.12.13 and Matplotlib 3.10.8.


Different calibrated predictors, seeds or biological scenarios can assign different utilities to one candidate. Let $U_j(X,A)$ be the dimensionless utility of antibody $X$ against antigen $A$ in world $j$. The registered reference weights satisfy

$$
\pi_j>0,
\qquad
\sum_{j=1}^{M}\pi_j=1,
\qquad
\eta_{\mathrm{risk}}>0.
$$

The entropic pessimistic utility is

$$
U_{\mathrm{ent}}(X,A)
=-\frac1{\eta_{\mathrm{risk}}}
\log\left(
\sum_{j=1}^{M}\pi_j
e^{-\eta_{\mathrm{risk}}U_j(X,A)}
\right).
$$

The utilities and $\eta_{\mathrm{risk}}$ are dimensionless after the registered utility standardization.

Figure 11A–B compares the registered ambiguity families and works through the entropic reweighting example.

> [!abstract] Read the equation
> “Exponentially down-weight high utilities, take the reference-weighted average, take its logarithm, and rescale it with a minus sign. The result gives poorer worlds greater influence as risk aversion increases.”

> [!example] Two worlds
> With $\pi=(0.5,0.5)$, $U=(0.9,0.3)$ and $\eta_{\mathrm{risk}}=2$,
> $$
> U_{\mathrm{ent}}
> =-\frac12\log
> \left(0.5e^{-1.8}+0.5e^{-0.6}\right)
> \approx0.515.
> $$
> The associated adversarial weights are approximately $(0.231,0.769)$, so the lower-utility world receives about $77\%$ of the weight.

At $\eta_{\mathrm{risk}}=0$, the displayed expression is defined by its continuous limit:

$$
U_{\mathrm{ent}}(0)=\sum_j\pi_jU_j.
$$

This value is the reference-weighted mean used by the registered control arm.

For $\eta_{\mathrm{risk}}>0$, the exact finite-dimensional identity is

$$
U_{\mathrm{ent}}
=\min_{\nu\in\Delta_M}
\left\{
\sum_j\nu_jU_j
+\frac1{\eta_{\mathrm{risk}}}
\operatorname{KL}(\nu\mid\pi)
\right\}.
$$

This identity says that the entropic expression equals the worst reweighting of worlds after charging a KL penalty for moving away from the reference weights.

For normalised probability vectors,

$$
\operatorname{KL}(\nu\mid\pi)
=\sum_j\nu_j\log\frac{\nu_j}{\pi_j}.
$$

The $-\nu_j+\pi_j$ terms in generalized KL sum to zero because both probability vectors have total mass one. The derivation and scope are in [[Engine/00 Mathematical Foundations#12. Utility under model ambiguity]].

Figure 11B shows how the lower-utility world receives more mass while the KL penalty limits reweighting.

### 8.2 Hard KL and Wasserstein ambiguity sets

A hard KL ball limits the reweighting directly:

$$
U_{\mathrm{KL}}(\delta)
=\min_{\substack{\nu\in\Delta_M\\
\operatorname{KL}(\nu\mid\pi)\le\delta}}
\sum_j\nu_jU_j.
$$

The radius $\delta$ states how far the world weights may move from $\pi$. The dual optimisation selects the nonnegative multiplier $\lambda_{\mathrm{DRO}}$ required by that radius. This parameter has a distinct role from the MGDA mixture coefficients $\lambda_i^{\mathrm{MGDA}}$.

> [!example] Feasible reweighting
> With $\pi=(0.5,0.5)$ and $\nu=(0.28,0.72)$, $\operatorname{KL}(\nu\mid\pi)\approx0.100$. Utilities $(0.9,0.3)$ then have reweighted mean $0.28(0.9)+0.72(0.3)=0.468$.

A Wasserstein ambiguity set can also move mass between nearby world descriptions according to a ground cost:

$$
U_{\mathrm W}
=\inf_{Q:\,W_{c_W}(Q,\widehat P)\le\rho_W}
\mathbb E_Q[U].
$$

Here $c_W$ is the declared ground cost for moving probability mass between world descriptions, $W_{c_W}$ is the resulting Wasserstein distance, and $\rho_W$ is the allowed transport radius. The operator $\inf$ means the lowest value that feasible distributions can approach; it equals an attained minimum when an optimiser exists. Read the equation as: “Among all world distributions $Q$ within transport radius $\rho_W$ of the reference law $\widehat P$, report the lowest expected utility that can be approached.” For example, moving $0.2$ probability mass from a high-utility antigen-family scenario to a low-utility nearby scenario at unit cost uses transport radius $0.2$. Applying the stored worst-case-loss theorem to $-U$ requires lower-semicontinuous utility together with the source's integrability and growth conditions. [[Engine/00 Mathematical Foundations#12. Utility under model ambiguity]] [11]

## 9. Selecting a fixed-size portfolio

The campaign commits to a positive integer $N$ before reading candidate outcomes. Our example uses $N=4$.

For target $j$, let $p_j(X)\in[0,1]$ be a calibrated target-coverage value and let $w_j\ge0$ be its registered importance. One coverage term is

$$
F_{\mathrm{cov}}(\mathcal B)
=\sum_jw_j
\log\left(
1+\sum_{X\in\mathcal B}p_j(X)
\right),
\qquad
|\mathcal B|=N.
$$

Figure 11C places the logarithmic coverage objective inside the exact-size selector.

> [!abstract] Read the equation
> “For each target, add the coverage supplied by all selected antibodies, add one, take the logarithm, multiply by target importance, and sum over targets.”

The logarithm creates diminishing returns. A first antibody that covers a neglected target has a larger marginal contribution than a nearly redundant antibody added after that target is already well covered.

> [!example] Three candidates and two targets
> With equal target weights, let $p(A)=(0.8,0.1)$, $p(B)=(0.2,0.7)$ and $p(C)=(0.5,0.5)$. Candidate $B$ alone gives
> $$
> F_{\mathrm{cov}}(\{B\})
> =\log(1.2)+\log(1.7)\approx0.713.
> $$
> After $A$ is present, adding $B$ contributes
> $$
> F_{\mathrm{cov}}(\{A,B\})
> -F_{\mathrm{cov}}(\{A\})
> \approx1.281-0.683=0.598.
> $$
> The second gain is smaller because some coverage is already present. For $N=2$, the unconstrained pair scores are approximately $1.281$ for $\{A,B\}$, $1.303$ for $\{A,C\}$ and $1.319$ for $\{B,C\}$; hard feasibility rules can change the admitted pair.

Figure 11C also shows how existing target coverage reduces a candidate's marginal gain.

Pairwise collision costs are counted once:

$$
\sum_{1\le i<k\le N}
\operatorname{collision}(X_i,X_k).
$$

Hard rules cover format, assembly, self-risk and any declared similarity ceiling. If no exact-size set satisfies them, the selector returns `INFEASIBLE_PORTFOLIO` with the blocking constraints. The accepted report includes every removal contribution

$$
\Delta_X^{\mathrm{remove}}
=F_{\mathrm{cov}}(\mathcal B)
-F_{\mathrm{cov}}(\mathcal B\setminus\{X\}).
$$

This makes the role of each accepted candidate inspectable. [[Engine/00 Mathematical Foundations#13. Fixed-size portfolio design]]

## 10. Flow density and what it measures

### 10.1 Instantaneous change of variables

Along a qualified intrinsic flow with positive density,

$$
\frac{\mathrm d}{\mathrm du}
\log p_u(\bar q_u\mid\mathcal S_{\mathrm{state}},c_{\mathrm{gen}})
=-\operatorname{div}_{\mathcal Q}
f_\theta(\bar q_u,u,c_{\mathrm{gen}}).
$$

Here $\mathcal Q$ is the selected profile coordinate space: $\mathbb R^{11n_e-3}$ for an eligible unanchored monomer and $\mathbb R^{11n_e}$ for a context-anchored solve. This tutorial's $\operatorname{div}_{\mathcal Q}$ is the same profile-space divergence denoted $\operatorname{div}_{\mathcal M}$ in the formal derivation.

Figure 7C–D connects divergence-based density change to its Hutchinson trace estimate.

> [!abstract] Read the equation
> “Along the moving state, the rate of change of log density equals the negative divergence of the master field in the declared coordinate chart.”

For the two schedules,

$$
\operatorname{div}_{\mathcal Q}f_\theta
=\dot t_x(u)\operatorname{tr}(J_x)
+\dot t_z(u)\operatorname{tr}(J_z).
$$

The matrices $J_x\in\mathbb R^{d_x\times d_x}$ and $J_z\in\mathbb R^{8n_e\times8n_e}$ are the Jacobians of the coordinate and latent heads with respect to their own packed state blocks. Their traces measure blockwise expansion. Coordinate–latent cross derivatives occupy off-diagonal blocks of the full Jacobian. Only the diagonal coordinate–coordinate and latent–latent blocks contribute directly to the trace.

> [!example] Linear contraction
> For $\mathrm dq/\mathrm du=\beta q$ over the unit solver interval $u\in[0,1]$, divergence in one dimension is $\beta$. The prime shorthand $q'$ means the same derivative $\mathrm dq/\mathrm du$. If $\beta=-1$, then
> $$
> \log p_1(q_1)=\log p_0(q_0)-(-1)
> =\log p_0(q_0)+1.
> $$
> Length contracts by $e^{-1}$ and density rises by $e$.

Flow density is a model-population quantity on the declared state and measure. Binding probability, affinity, specificity, chemical liability and experimental fitness are separate typed biological endpoints. The full material-derivative calculation and numerical contract are in [[Engine/00 Mathematical Foundations#15. Intrinsic divergence and continuous-flow density]].

### 10.2 Hutchinson trace estimation

Computing every diagonal derivative of a large Jacobian is expensive. A random probe $\xi_{\mathrm H}$ with

$$
\mathbb E[\xi_{\mathrm H}\xi_{\mathrm H}^\top]=I
$$

satisfies

$$
\mathbb E[
\xi_{\mathrm H}^\top J\xi_{\mathrm H}
]=\operatorname{tr}(J).
$$

> [!example] Two complementary sign patterns
> Let
> $$
> J=\begin{bmatrix}2&7\\0&-1\end{bmatrix}.
> $$
> Its trace is $1$. The complementary Rademacher sign patterns $(1,1)$ and $(1,-1)$ give quadratic forms $8$ and $-6$; their mean is $(8-6)/2=1$. Their off-diagonal contributions cancel in this paired example. A finite average of independently drawn probes is generally an approximation whose variation decreases as more probes are used.

The run record binds the probe distribution, count, seed, solver, tolerance and orientation. The local derivation appears in [[Engine/00 Mathematical Foundations#15.3 Hutchinson trace estimation]].

## 11. Evidence and independent populations

[[figures/prompts/fig-12-evidence-capability|Figure 12 — evidence and capability]]

**Figure 12. Evidence becomes an admitted capability through precommitted, consumer-specific records.** **A,** a fixed-horizon consumer records population, independent unit, terminal sample size, statistic, uncertainty procedure, error level, threshold direction and multiplicity rule before outcomes are inspected. The chirality-rate calculation is a worked example: 18 failures among 200 independent domains give a point estimate of $0.09$, while the registered one-sided $95\%$ exact upper endpoint is approximately $0.131$; a $0.10$ ceiling is therefore not cleared. The weighted-risk and effective-size formulas describe predetermined weights, but $n_{\mathrm{eff}}$ may replace sample size only when the chosen theorem permits it. **B,** sequential evidence uses a declared filtration and null family. Each nonnegative factor obeys a conditional-expectation contract given the recorded past; the cumulative product is then an e-process under the source conditions. The factors $1.2$, $0.8$ and $1.1$ illustrate arithmetic only. A family of valid terminal e-values may enter e-BH under that procedure's dependence conditions. **C,** production release uses the fixed-horizon interface. Sequential traces remain a separately specified research interface with their own null, filtration and stopping semantics. **D,** GPU-produced evidence first requires a passing `Q-PLATFORM` digest. Six evidence levels run from algebraic fixtures through experimental endpoints. The signed export profile preassigns each registry row one of four dispositions before evaluation: a required failure withholds the named capability; a feature-conditional failure removes that feature; a diagnostic remains report-only; and not-applicable is a schema-checked absence. Terminal evaluation emits a signed gate record; it does not create or change the registry. The 53 scientific gates are grouped as Foundations 3, substrate 2, conditioning 4, JEPA 10, steering 6, maturation 6, judge 7, coverage 7, immunoglobulin 4 and liability/glycan 4. Values shown in panels A and B are worked examples rather than development results. Solid arrows denote required execution. Abbreviations: e-BH, e-value Benjamini–Hochberg procedure. Source record: [[Engine/00 Mathematical Foundations#16. Fixed-horizon evidence contract]] and [[Benchmarking/00 Overview]]. Renderer: Python 3.12.13 and Matplotlib 3.10.8.


### 11.1 Three populations with three roles

| Population | How it is formed | Permitted role |
|---|---|---|
| $P_{\mathrm{hist}}$ | historical source data under registered curation | model fitting and exploratory development |
| $P_{\mathrm{cal}}$ | held-out calibration objects | thresholds, calibration maps and interval procedures |
| $P_{\mathrm{gen}}$ | untouched outputs created after generator, guide, selector and compute policy are frozen | generator-facing evaluation |

$P_{\mathrm{gen}}$ begins after the frozen system boundary. Its members are outputs of the frozen generator policy; source-data splits are created earlier on the curation cluster.

### 11.2 A complete fixed-horizon record

Every evaluative consumer $k$ binds

$$
\mathcal E_k=
(\mathcal P_k,\mathcal U_k,n_k,T_k,I_k,
\alpha_k,\tau_k,\mathcal M_{\mathrm{mult},k}).
$$

Figure 12A shows the complete fixed-horizon record and its chirality-rate decision.

| Field | Meaning | Antibody example |
|---|---|---|
| $\mathcal P_k$ | population and sampling rule | frozen-generator candidates for unseen antigen clusters |
| $\mathcal U_k$ | independent unit | one antigen cluster or one antibody domain |
| $n_k$ | terminal sample size | 200 independent domains |
| $T_k$ | statistic | fraction of independent domains with at least one registered chirality failure |
| $I_k$ | uncertainty procedure | one-sided Clopper–Pearson interval |
| $\alpha_k$ | error level | $0.05$ |
| $\tau_k$ | threshold and failure direction | upper bound must be at most $0.10$ |
| $\mathcal M_{\mathrm{mult},k}$ | multiplicity rule | registered correction across gate arms |

> [!example] Exact binomial endpoint
> “Independent domain” means that the sampling design treats each domain as one distinct Bernoulli unit. Under the declared premise $Y_i\overset{\mathrm{iid}}{\sim}\operatorname{Bernoulli}(p)$ with one common failure probability $p$, eighteen failures among 200 domains give a point estimate $18/200=0.09$. The registered one-sided $95\%$ exact upper endpoint is approximately $0.131$. A ceiling of $0.10$ therefore remains uncleared even though the point estimate is below it.

> [!abstract] Read the evaluation tuple
> “For consumer k, record the target population, independent unit, terminal number of units, statistic, uncertainty method, error level, acceptance threshold and multiplicity rule.” Every field is fixed before the result-producing evaluation begins.

For predetermined nonnegative weights $w_i$ and losses $\ell_i$, the weighted estimate and effective size are

$$
\widehat R
=\frac{\sum_i w_i\ell_i}{\sum_i w_i},
\qquad
n_{\mathrm{eff}}
=\frac{(\sum_i w_i)^2}{\sum_i w_i^2},
$$

with $\sum_i w_i>0$.

> [!example] Weighted domains
> Weights $(2,1,1)$ on losses $(0,1,1)$ give $\widehat R=2/4=0.5$ and $n_{\mathrm{eff}}=16/6\approx2.67$.

$n_{\mathrm{eff}}$ describes weight concentration. It replaces the sample size in an interval only when the interval's theorem explicitly permits the substitution. The full fixed-horizon owner is [[Engine/00 Mathematical Foundations#16. Fixed-horizon evidence contract]].

### 11.3 Sequential evidence is a separate interface

Figure 12B shows the separate filtration, factor and cumulative e-process contract.

> [!prerequisite] Vocabulary for sequential evidence
> - $\mathcal F_t$ is the complete information observed through step $t$.
> - A predictable stake is chosen from $\mathcal F_{t-1}$, before the next observation.
> - An adapted factor $e_t$ may use the information available by step $t$.
> - $\mathcal H_0$ is the declared family of null distributions.
> - A conditional expectation averages over the next observation while holding the recorded past fixed.

For a declared null family and information history $(\mathcal F_t)$, a predictable betting construction emits a nonnegative adapted factor $e_t$ satisfying

$$
\mathbb E_P[e_t\mid\mathcal F_{t-1}]\le1
\quad\text{for every }P\in\mathcal H_0.
$$

The product

$$
E_t=\prod_{j=1}^{t}e_j,
\qquad
E_0=1,
$$

is a nonnegative test supermartingale and an e-process for that null under the source conditions. [20,21]> [!example] Arithmetic and validity
> Factors $1.2$, $0.8$ and $1.1$ give capital $1.2(0.8)(1.1)=1.056$. The conditional-expectation contract supplies validity; the product calculation alone supplies only the numerical trace.

A family of valid terminal e-values may enter e-BH under its theorem conditions. [12] Production release gates use fixed-horizon procedures; sequential traces belong to a separately specified research interface.

Figure 12C keeps production fixed-horizon evidence separate from sequential research traces.

## 12. The complete model architecture

### 12.1 One candidate through the system

Figure 1B–C gives the five responsibility boundaries and the typed evaluation channels at campaign scale.

The system has five responsibility boundaries:

1. **Campaign definition** validates the antigen, epitope, antibody format, masks, panel, budgets and evidence record.
2. **Generation** draws a base state and integrates the antigen-conditioned field, with admitted guidance when enabled.
3. **Molecular decoding and checks** produce sequence and Atom37 coordinates, then apply immunoglobulin, stereochemical and liability rules.
4. **Independent evaluation** creates co-fold ensembles, ranks poses and emits typed pair and panel outputs.
5. **Portfolio selection** chooses exactly $N$ candidates under coverage, diversity and hard constraints.

The project currently specifies the model and its qualification path. Learned weights, benchmark results and experimental measurements are outputs of the development programme.

### 12.2 Typed biological outputs

Each biological question has its own endpoint type.

| Endpoint identifier | Question | Required object |
|---|---|---|
| `pose_score` | Is this proposed complex geometry plausible under the registered judge? | one antibody–antigen pose |
| `epitope_metrics` | Does the pose occupy the requested patch? | pose, epitope record and contact rule |
| `pair_binding_probability` | Does this named antibody interact with this named antigen under one assay family? | molecular pair and calibrated head or assay |
| `affinity_value` | What affinity value applies within one compatible measurement context? | pair, unit and assay context |
| `generic_polyspecificity` | Does the antibody show broad reagent-level polyspecificity? | candidate-level PSR-compatible readout |
| `pair_off_target` | Does the antibody interact with a named off-target? | candidate, named panel member and pair oracle |
| `chemical_liability` | Does sequence and structural context create a declared chemistry risk? | assembled construct and condition |
| `predicted_mhcII_presentation_load` | What peptide–MHC-II load is predicted for a declared allele panel? | final sequence, windows, tool build and allele identifiers |

Schema validation occurs before ranking or aggregation. Pose quality, pair binding, generic polyspecificity and predicted presentation remain distinct scientific objects. [[Data curation & availability/03 Claim approval#Project definitions and derived contracts|DEF-ENDPOINT-01]]

### 12.3 Module and tensor map

| Module | Main input | Main learned or computed object | Runtime output | Owner |
|---|---|---|---|---|
| state and decoder | padded molecular record, masks | residue latent, sequence and atom decoder | soft $h_\phi$ and hard sequence/Atom37 | [[Engine/01 Generative Substrate]] |
| generative flow | base state and generation context | coordinate and latent velocity heads | endpoint state $\bar q_1$ | [[Engine/01 Generative Substrate]] |
| antigen conditioning | antigen structure and epitope | invariant residue tokens, contact messages and cross-attention | context for flow and decoder | [[Engine/02 Antigen Conditioning]] |
| Interface-JEPA | visible context and masked native targets | predictive interface representation and typed heads | frozen initialization, triage and scoring features | [[Engine/04 Interface-JEPA Predictive Layer]] |
| property steering | clean-state estimate and typed utilities | metric-aware guided direction | controlled master field | [[Engine/03 A-Priori Property Steering]] |
| maturation | parent state and edit budget | re-entry and edit kernel | fixed-round variants | [[Engine/05 Maturation and Modification]] |
| complex judge | candidate and antigen | fixed-seed pose ensemble and reranker | selected pose plus uncertainty | [[Engine/06 Complex Prediction]] |
| coverage instrument | signed panel and pair oracle | required-miss and forbidden-hit statistics | candidate/cohort risk and portfolio | [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] |
| immunoglobulin contract | final construct | numbering, scaffold, cysteine and pairing checks | hard admission record | [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]] |
| liability channels | sequence, structure and conditions | chemistry, presentation and glycan adapters | typed liabilities and availability | [[Engine/09 Liability, Immunogenicity and Glycan Channels]] |

The principal tensor shapes are:

| Object | Shape |
|---|---:|
| padded $C_\alpha$ coordinates | `[B,L_max,3]` |
| residue latent | `[B,L_max,8]` |
| each residue mask | `[B,L_max]` |
| packed state | `[B,D]` |
| design-token logits or probabilities | `[B,n_d,20]` |
| assembled soft or one-hot decoder features | `[B,n_m,20]` |
| Atom37 mask | `[B,n_m,37]` |
| masked Atom37 coordinate storage | `[B,n_m,37,3]` |
| continuous decoder features | `[B,131 n_m]` |
| contact plan | `[B,n_R,n_E]` |
| objective gradients | `[B,n_f,D]` |
| MGDA Gram matrix | `[B,n_f,n_f]` |
| SMC particles, when admitted | `[B,N_p,D]` |
| panel scores | `[B,K_{\mathrm{panel}}]` |

## 13. Scientific modules in biological order

### 13.1 Antigen conditioning

The antigen module connects epitope provenance, residue frames, contact allocation, cross-attention and glycan accessibility to the transported antibody region.

Figure 9A–B traces the antigen record and invariant tokens into cross-attention, while keeping predicted contact distinct from the optimised UOT plan.

The flow sees invariant antigen tokens and equivariant geometric relationships. An invariant token keeps the same value under a rigid rotation, while an equivariant displacement rotates with the molecular coordinates. Antigen rows remain conditioning data, while the random state contains the transported antibody rows.

Three tests probe use of the antigen signal. **Framework dropout** hides declared framework inputs during training and checks that the model remains usable under that perturbation. **Same-antigen patch contrast** keeps the antigen fixed, changes the requested epitope patch and checks that the predicted interface representation responds to the patch. **Condition dependence** compares matched and mismatched antigen conditions and checks that output behaviour changes in the registered direction. A failed test blocks the corresponding conditioning capability. [[Engine/02 Antigen Conditioning]]

### 13.2 Interface-JEPA

[[figures/prompts/fig-13-model-modules|Figure 13 — model modules]]

**Figure 13. Predictive, maturation, pose-judging and biological channels retain separate training and endpoint contracts.** **A,** Interface-JEPA predicts hidden molecular-interface representations. The online context encoder receives visible antibody–antigen context and is updated by gradients; the required exponential-moving-average (EMA) target encoder receives a masked target during training and remains behind stop-gradient. The predictor is trained with latent and typed anchor losses plus variance and covariance protections. The target branch ends at the training boundary. Frozen contact, complex, maturation and generic-PSR consumers pass their own calibration and falsifier gates; pair binding and affinity remain distinct assay heads. **B,** one maturation round encodes a decoded parent in the context-anchored profile, applies partial corruption at a calibrated re-entry depth $u^*$ only to declared editable state, integrates a typed edit kernel, restores fixed active rows, decodes and evaluates round gates. The optional S5F-informed proposal remains inactive until its own source and qualification path is admitted; a sequence CTMC and a coupled structure kernel are separate profiles. **C,** the candidate and registered antigen state enter the independent fixed-seed co-fold ensemble. The optional generator pose proposal remains a detached comparison object with separate provenance; it does not choose the co-fold cluster. Antigen-aligned poses form clusters $C_{ic}$. The selected cluster $C_{ic_i^*}$ is determined lexicographically by cluster size, best reranker score and then smallest seed index. A separately trained reranker selects the highest-scoring pose only within $C_{ic_i^*}$. Search quality and ranking quality are reported separately. Physics follows recorded admitting predicates. Short molecular dynamics receives a reranked-shortlist member only when the interface is non-degenerate. MM-GBSA requires the short-MD screen to pass. Flex-ddG additionally requires an MM-GBSA rank in the top third and a mutation question from the maturation loop. Well-tempered metadynamics is a separate top-$N$ profile with $N$ recorded in the run-card; it does not depend on completing Flex-ddG. Pose score, pair binding probability, affinity and off-target outputs remain different endpoint types. **D,** the final assembled construct, including linkers and junctions, enters independent immunoglobulin, chemical/surface, predicted MHC-II presentation and antigen-glycan-accessibility channels. External developability adapters form a fifth channel, use a file-only boundary and may emit a typed unavailable state. Required unavailable input blocks the dependent consumer. Solid arrows denote required execution; dashed arrows denote conditional execution. Abbreviations: CTMC, continuous-time Markov chain; EMA, exponential moving average; JEPA, joint-embedding predictive architecture; PSR, polyspecificity reagent. Source record: [[Engine/04 Interface-JEPA Predictive Layer]], [[Engine/05 Maturation and Modification]], [[Engine/06 Complex Prediction]], [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]], [[Engine/09 Liability, Immunogenicity and Glycan Channels]], and [[Technical stack/01 Co-Folding and Physics Stack]]. Renderer: Python 3.12.13 and Matplotlib 3.10.8.


Interface-JEPA learns a predictive representation from partially hidden complex information.

- The online context encoder $E_\theta^{\mathrm{ctx}}$ receives visible context.
- The exponential-moving-average target encoder $E_{\bar\theta}^{\mathrm{tgt}}$ receives the masked native target during training.
- The predictor $P_\omega$ predicts target representations from context representations.
- Stop-gradient keeps the target path outside ordinary backpropagation.
- Variance and covariance protections monitor representation collapse.
- Contact, complex, maturation and generic-PSR heads receive exact target tensors and separate calibration.

Pair binding and affinity use their own endpoint-specific heads. The target encoder is a training component. Runtime consumers use the frozen admitted interfaces defined in [[Engine/04 Interface-JEPA Predictive Layer]].

The context-encoder, EMA target-encoder, predictor and representation-space loss follow the architectural pattern established by I-JEPA for images. Omniverso defines molecular interface tensors, mask families, typed heads and biological gates for its own domain. [13] [[Data curation & availability/03 Claim approval#Mathematical foundations|MAT-IJEPA-01]]

### 13.3 One maturation round

Figure 13B follows one maturation round from calibrated re-entry through hard decoding and round gates.

Maturation starts from a decoded parent and a canonical edit mask. The parent is encoded in the context-anchored profile. The **re-entry depth** $u^*$ is the calibrated point on the master-time path at which that parent is converted into an intermediate noisy state. **Partial corruption** adds the profile's noise only to the declared editable state while retaining the fixed context. An **edit kernel** is the transition rule that moves this intermediate state toward a child candidate. Fixed context is reassembled before hard decoding.

The round checks:

- Hamming budget and allowed residue identities;
- framework and seam continuity;
- pose retention or improvement under the registered judge;
- chemical, immunoglobulin and presentation constraints;
- fixed parent–child lineage and artifact identifiers.

The mapping from mutation budget to $u^*$ is calibrated. A sequence-only CTMC edits amino-acid states, while a structure edit kernel updates the coupled coordinate–latent state. An optional S5F-informed proposal uses the stored somatic-hypermutation targeting model to bias proposed mutation locations. Each implementation is recorded as a distinct profile with its own tests. [[Engine/05 Maturation and Modification]] [14]

### 13.4 Pose search, pose ranking and physics

Figure 13C separates pose search, within-cluster ranking and the conditional physics profiles.

The flow-generated structure is stored as `generator_pose_proposal`. The independent judge then creates a fixed-seed `cofold_pose_ensemble`. Clustering measures pose multimodality. A separately trained reranker emits `judge_selected_pose`.

Search quality asks whether the ensemble contains a good pose. Ranking quality asks whether the selection rule chooses it. Published antibody–antigen benchmarks show that these quantities can differ, so Omniverso reports them separately. [34,35]The post-decode physics cascade is protocol-bound:

1. short molecular dynamics tests local pose retention;
2. MM-GBSA supplies a declared protocol ranking statistic;
3. Flex-ddG supplies mutation-ranking diagnostics under its preparation and sampling profile;
4. well-tempered metadynamics supplies a separately qualified free-energy exploration profile.

These outputs preserve their units, assumptions and protocol identifiers in fields separate from pose, pair binding and affinity endpoint types. [[Technical stack/01 Co-Folding and Physics Stack]]

### 13.5 Immunoglobulin, chemistry, presentation and glycans

Figure 13D shows the independent checks applied to the final assembled construct.

The assembled product is checked through independent biological channels.

#### Immunoglobulin indexing and format

ANARCI supplies HMM-based variable-domain classification and numbering. IMGT supplies region definitions and long-CDR3 insertion conventions. [15] [imgt-v-domain-numbering.html](../../literature/official-docs/imgt-v-domain-numbering.html) [imgt-cdr3-gaps.html](../../literature/official-docs/imgt-cdr3-gaps.html)

IgBLAST performs a separate alignment against configured V, D and J references. Nucleotide input supports nucleotide-level rearrangement and mutation analysis; amino-acid input supports translated-reference comparison. [16] [ncbi-igblast-documentation.html](../../literature/official-docs/ncbi-igblast-documentation.html)

The format record declares VHH, paired-Fv editing or paired-Fv de novo work. Scaffold, CDR3, cysteine, disulfide and pairing checks are bound to that format. Conditional paths stay marked as conditional until their sources, assets and gates are available.

#### Chemical liabilities

Sequence motifs identify candidate Asn/Asp degradation sites, while local structure and stress conditions contribute to interpretation. [17] Variable-domain N-linked sequons carry position, context and predicted occupancy. [18]

#### MHC-II presentation

NetMHCIIpan consumes version-compatible peptide windows and an explicit HLA-II panel. The default adapter uses overlapping 15-mers and records the internal binding-core fields supplied by the tool; HLA-DP and HLA-DQ include paired alpha and beta chains. [19] [netmhciipan-4.3-service.html](../../literature/official-docs/netmhciipan-4.3-service.html)

#### Glycan accessibility

Glycan shielding is evaluated over declared glycoforms and conformer ensembles. The record includes sites, glycoform, clash rule, conformer count and epitope accessibility. [20]

### 13.6 Pair-specific specificity and generic polyspecificity

Figure 11D separates the signed pair-specific panel from the candidate-level generic polyspecificity channel.

The signed panel contains required targets $\Pi_{\mathrm{req}}$ and forbidden targets $\Pi_{\mathrm{forbid}}$. Every pair-specific score binds one antibody, one named antigen, an assay family and a calibrated pair oracle. Required-miss and forbidden-hit masses use registered panel weights $\nu_k^{\mathrm{panel}}$.

Generic PSR is a candidate-level polyspecificity readout based on a heterogeneous membrane preparation. It enters the `generic_polyspecificity` channel. [21] Pair-specific off-target evaluation enters `pair_off_target`.

Calibration occurs on $P_{\mathrm{cal}}$. Distribution-shift checks compare the frozen-generator cohort $P_{\mathrm{gen}}$ with the calibration population. Portfolio selection then combines exact size, target coverage, redundancy and hard format constraints. [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]]

## 14. How the model learns, freezes and runs

### 14.1 One ordinary training step

[[figures/prompts/fig-14-training-lifecycle|Figure 14 — training lifecycle]]

**Figure 14. Shared optimiser mechanics coexist with stage-specific objectives and frozen component lifecycles.** **A,** an admitted training step preserves sample identifiers, residue masks and data digests from batch construction through forward computation, loss, backward propagation, distributed synchronization and the optimiser update. The displayed one-parameter gradient-descent calculation, $1.5-0.01(0.4)=1.496$, is a teaching example rather than the production AdamW rule. An invalid gradient detected during backward unscaling and checks causes a typed skipped step and diagnostic. Interface-JEPA updates its exponential-moving-average target after `optimiser.step()`. A scheduled checkpoint begins only at the resulting safe optimiser boundary. **B,** decoder qualification, generative-flow training and Interface-JEPA use the shared skeleton with different inputs, forwards, losses, frozen dependencies or boundaries, and emitted artifacts. External cofolders, physics protocols and deterministic construct checks remain outside this loop. **C,** thirteen component rows record their fit or defining source, their freeze or qualification boundary and their permitted campaign role. Learned components cannot consume later calibration or generator-evaluation objects. The Interface-JEPA teacher branch ends before runtime. Cross-reactivity thresholds are fixed on $P_{\mathrm{cal}}$ before $P_{\mathrm{gen}}$ is created. The portfolio rule is registered before candidate outcomes. Purple marks learned components; blue marks derived or calibrated components; amber marks external or conditional components; grey marks deterministic contracts. Solid arrows denote required execution; dashed arrows denote conditional events. Abbreviations: DDP, distributed data parallel; EMA, exponential moving average; JEPA, joint-embedding predictive architecture. Source record: [[Engine/00 Overview#14. How the model learns, freezes and runs]], [[Engine/01 Generative Substrate]], [[Engine/04 Interface-JEPA Predictive Layer]], and [[Error management/03 Numerical and interface contracts]]. Renderer: Python 3.12.13 and Matplotlib 3.10.8.


The shared deep-learning step has five operations:

1. **Batch:** load compatible examples and their masks, contexts and targets.
2. **Forward pass:** compute network outputs from the current parameters.
3. **Loss:** compare outputs with declared training targets.
4. **Backpropagation and synchronization:** use the chain rule to compute gradients; distributed data parallelism synchronizes those gradients across ranks.
5. **Optimizer update:** change parameters in a direction intended to reduce future loss.

Two events are conditional on the training stage and schedule. Interface-JEPA updates its EMA target after `optimiser.step()`. A scheduled checkpoint is published from the resulting safe optimiser boundary after its transaction checks pass.

For one parameter $\theta_j$, a simple gradient-descent update is

$$
\theta_j^{\mathrm{new}}
=\theta_j^{\mathrm{old}}
-\gamma_{\mathrm{lr}}
\frac{\partial\mathcal L}{\partial\theta_j},
$$

where $\gamma_{\mathrm{lr}}>0$ is the learning rate.

> [!example] One parameter
> If $\theta_j=1.5$, the gradient is $0.4$ and the learning rate is $0.01$, then
> $$
> \theta_j^{\mathrm{new}}=1.5-0.01(0.4)=1.496.
> $$

Modern optimizers maintain additional state, such as momentum and adaptive second moments. Their exact tensors and precision belong to the training contract.

### 14.2 Components have different lifecycles

Figure 14C records each component's source, freeze boundary and permitted campaign role.

| Component | Fitted from | Frozen before | Runtime role |
|---|---|---|---|
| encoder–decoder | sequences and all-atom structures | flow training | encode endpoints and decode samples |
| flow field | encoded endpoints and Gaussian bases | guided evaluation | generate and edit states |
| antigen conditioning | labelled complexes and epitope records | campaign evaluation | condition generation |
| Interface-JEPA | masked contact and complex targets | head calibration and $P_{\mathrm{gen}}$ creation | interface representation and triage |
| property heads | endpoint-compatible historical assays | calibration | admitted guidance or post-decode scoring |
| decoder metric | frozen decoder and feature weights | guided evaluation | precondition gradients |
| maturation controller | held-out parent/edit replay | campaign release | map mutation budgets to edit depth |
| reranker | native and decoy poses grouped by target | judge qualification | select among fixed-seed poses |
| external cofolders | external pretrained assets | platform qualification | inference-only pose ensembles |
| cross-reactivity thresholds | $P_{\mathrm{cal}}$ | $P_{\mathrm{gen}}$ creation | frozen-generator evaluation |
| immunoglobulin and motif rules | versioned deterministic contracts | campaign start | hard validation |
| portfolio rule | registered configuration | candidate outcomes | exact-size selection or infeasibility |

This lifecycle prevents training targets, calibration outcomes and generator-evaluation objects from flowing into consumers that would compromise their intended role.

## 15. Data and provenance

### 15.1 From source bytes to tensors

[[figures/prompts/fig-15-data-execution|Figure 15 — data curation and execution]]

**Figure 15. Immutable admission, leakage control and transactional publication connect source bytes to replayable execution.** **A,** all source families enter quarantine. The D0 boundary requires original checksums, consumer-needed source approvals, an action-scoped licence decision, schema and quality-control prerequisites and realised curation counts before any dependent consumer can allocate the object. Admitted objects pass schema normalisation, cross-source deduplication, ANARCI/IMGT numbering, sequence and structure quality control, epitope/paratope/contact annotation and leakage-component construction before temporal holdout and committed split hashes. Model-ready shards preserve padded tensors and the three residue masks. **B,** leakage components unite records over four registered biological axes: antigen sequence (A1), antigen structure (A2), epitope contact-set overlap (A3) and IMGT-numbered CDR-H3 sequence (A4). Component partition and temporal precedence occur before split commitment. Per-antigen MSA files and self/paralog surfaces retain separate manifests. $P_{\mathrm{gen}}$ is created later on Cluster B only after generator, guide, selector and signed panel policies are frozen. **C,** network-enabled Cluster A acquires, curates, packs shards and builds a signed image. Offline Cluster B verifies the image, qualifies the platform, trains and resumes, assembles weights, samples, judges, selects, benchmarks and reports. The handoff accepts manifest-verified files whose exact use and transfer actions have passed review; no cross-cluster service or shared-filesystem assumption is part of the contract. Each stage directory carries `manifest.json` and `run-card.json`. **D,** each rank writes its assigned distributed shards and rank-local state into a unique staging generation at a safe optimiser boundary. Those rank contributions collectively form the complete checkpoint payload: model, optimiser, scheduler, EMA and optional scaler state; counters and cursors; CPU and local-CUDA RNG state; sampler, data-pipe, shard and augmentation state; configuration, data, platform, precision, backend and compiler digests; and schema and checkpoint-format versions. The verifier requires the complete expected file set, checks hashes, load-checks staged state and synchronizes the storage boundary before atomically publishing `COMMITTED.json`. Loaders accept committed generations only. Rank death, disk exhaustion, missing or corrupt shards and stale markers leave the generation unpublished and unloadable; recovery creates a new unique generation and retains the complete resume cursor. A world-size transition remains unsupported until its reshard test passes. Solid arrows denote required execution. Abbreviations: D0, dataset admission boundary; MSA, multiple-sequence alignment. Source record: [[Data curation & availability/00 Dataset Registry]], [[Hardware/00 Compute Topology and Job Distribution]], [[File system/01 Data plane and provenance]], and [[Hardware/01 NVIDIA Training and Inference Qualification#10. Distributed checkpoint transaction]]. Renderer: Python 3.12.13 and Matplotlib 3.10.8.


The data plane preserves a lineage from original bytes to model input:

1. quarantine the source object;
2. write the checksum, source evidence, licence record, scoped review and manifest;
3. normalise the schema;
4. compute the canonical deduplication key and apply cross-source precedence;
5. assign ANARCI/IMGT numbering;
6. run structure and sequence quality control;
7. annotate epitopes, paratopes and contacts with the declared rule;
8. form leakage components on axes A1–A4;
9. assign the temporal holdout, then commit and hash the splits;
10. build feature stores and immutable model-ready shards.

Leakage controls operate at several biological levels:

| Group | Purpose |
|---|---|
| A1 antigen sequence identity and coverage | keep related antigen sequences in one leakage component |
| A2 antigen structural identity and coverage | keep structurally related antigens in one leakage component |
| A3 epitope | group related antigen patches |
| A4 CDR-H3 | control the most variable loop-family overlap |

Per-antigen MSAs, self-surface objects and other expensive derived data carry their own source and tool digests. $P_{\mathrm{gen}}$ begins later on the execution cluster after the complete generator policy is frozen. [[Data curation & availability/00 Dataset Registry]] [[File system/01 Data plane and provenance]]

### 15.2 Two clusters and immutable artifacts

Figure 15B–C shows how leakage components are committed before the verified Cluster A-to-B handoff.

Cluster A performs network-enabled acquisition and curation. Cluster B performs reproducible training, design and evaluation without public-network dependence. The transfer boundary accepts only manifest-verified objects.

The canonical command surface is:

| Stage | Commands |
|---|---|
| data | `acquire`, `curate`, `msa`, `pack-shards` |
| image and platform | `build-image`, `verify-image`, `qualify-platform` |
| model and artifact development | `train`, `resume`, `test`, `assemble` |
| campaign execution | `sample`, `judge`, `select` |
| evaluation and publication | `benchmark`, `report` |

Each command consumes and emits named artifacts such as `receipts/`, `curate/`, `msa/`, `shards/`, `ckpt/`, `eval/`, `weights/`, `design/` and `reports/`. The run card, data lock, image digest and manifest connect them into one replayable graph.

## 16. NVIDIA training and inference foundation

### 16.1 Begin with a numerical reference

[[figures/prompts/fig-16-platform|Figure 16 — platform and qualification]]

**Figure 16. NVIDIA platform qualification binds numerical equivalence, distributed execution and inference to one signed digest.** **A,** the realized hardware, driver, CUDA and library stack, CPU/NUMA placement and interconnect topology are inventoried before CUDA runtime and NCCL collective tests. An eager IEEE-FP32 single-GPU execution is the semantic reference. The production-precision candidate is compared against that reference before the four-GPU DDP baseline. FSDP enters only when it enables a required context bucket or wins the predeclared memory–throughput objective. The direct DDP-to-selected-profile path remains available when FSDP does not meet either condition. Activation checkpointing and input buckets complete the selected training profile. **B,** cross-cutting contracts preserve tensor-role precision, disjoint sample identity, measured memory reserve, transactional checkpoint state and per-rank telemetry. Every comparison holds global batch size, sample order, initialization, optimiser and logged steps fixed. The displayed 160-million-parameter FP32 AdamW ledger, $0.64+0.64+1.28=2.56$ GB in decimal units, is an accounting example that excludes activations, communication buffers and implementation copies. No fabricated throughput, memory ceiling or tolerance is shown. **C,** eager BF16/FP32 inference is the required, self-contained operational baseline. It yields its own profile record and remains admitted when every optional optimisation is excluded. `torch.compile`, CUDA Graph and Torch-TensorRT/TensorRT are feature-conditional profiles; each enabled profile must pass equivalence against eager execution and record its shape buckets, build and cache identity, cold and warm behaviour, memory, numerical error, ranking agreement and final gate-decision agreement. A quantized or distilled model receives a new profile identifier and full scientific validation. **D,** `Q-PLATFORM` passes only when ten arms point to evidence under one platform digest: inventory, CUDA runtime, NCCL, precision, distributed backend, memory, checkpoint, compiler, inference and telemetry. The compiler arm may be `not_enabled` when the capability manifest excludes every compiled profile. Optional optimised inference profiles may likewise be excluded, but the inference arm still requires the eager baseline to pass. Changes to driver, topology, PyTorch, CUDA, cuDNN, NCCL, backend, precision, compiler, checkpoint format or inference engine reopen the affected arms. Solid arrows denote required qualification; dashed arrows denote feature-conditional profiles. Abbreviations: DDP, distributed data parallel; FSDP, fully sharded data parallel; NCCL, NVIDIA Collective Communications Library; NUMA, non-uniform memory access. Source record: [[Hardware/01 NVIDIA Training and Inference Qualification]] and the local official documentation cited there. Renderer: Python 3.12.13 and Matplotlib 3.10.8.


Platform qualification proceeds as a measured ladder:

1. sign the GPU, driver, CUDA, library, CPU, NUMA and topology inventory;
2. run CUDA smoke tests and NCCL collective correctness/bandwidth tests;
3. establish an eager IEEE-FP32 single-GPU numerical reference;
4. qualify the production mixed-precision candidate against that reference;
5. establish a four-GPU DDP baseline;
6. admit FSDP only when the registered memory-throughput comparison or context requirement supports it;
7. qualify activation checkpointing, input buckets and input-pipeline settings;
8. measure compiler graph breaks, recompilations and warm throughput;
9. qualify eager inference before CUDA Graph or TensorRT profiles;
10. bind the result to `Q-PLATFORM`.

PyTorch DDP replicates the model and synchronizes gradients. The registered sampler supplies a disjoint local batch shard to each rank. [pytorch-ddp.html](../../literature/official-docs/pytorch-ddp.html) FSDP shards selected parameter, gradient and optimiser-state storage across ranks. [pytorch-fsdp2.html](../../literature/official-docs/pytorch-fsdp2.html)

The first mixed-precision candidate uses BF16 compute where the tensor-role contract permits it. Parameters and optimiser state retain their registered precision, and sensitive reductions or geometric calculations can remain FP32 or FP64. A100 Tensor Cores support BF16, FP16 and TF32 under the documented hardware modes. [nvidia-ampere-architecture-whitepaper.pdf](../../literature/official-docs/nvidia-ampere-architecture-whitepaper.pdf) [nvidia-mixed-precision.html](../../literature/official-docs/nvidia-mixed-precision.html)

### 16.2 Distributed data parallelism

For four GPUs, DDP uses four processes. Each process holds one model replica and receives a disjoint batch shard from the registered sampler. After backpropagation, gradient collectives combine the contributions so that every replica applies the same optimiser update.

If each rank uses local batch size $b$, the global batch size is

$$
B_{\mathrm{global}}=4b
$$

when one optimiser step follows each forward/backward pass. Gradient accumulation adds another declared factor.

### 16.3 Fully sharded training

FSDP distributes selected model state across the four ranks and gathers the needed pieces around computation. This can reduce per-GPU memory and introduces communication and implementation complexity. Omniverso benchmarks DDP first and records peak allocated/reserved memory, throughput, communication, numerics and failure recovery for the same length and MSA buckets.

### 16.4 Transactional checkpointing

Figure 15D gives the rank-complete staging, verification and atomic publication transaction.

At an optimiser-step boundary, every rank writes its state to a unique staging directory. The controller waits for all save futures, checks the expected files and hashes, performs a load check, completes the site-filesystem synchronization and publishes a small `COMMITTED.json` manifest atomically. Loaders accept committed generations. Missing, corrupt and uncommitted generations produce typed rejection. PyTorch Distributed Checkpoint supplies the distributed state-dictionary mechanisms used by this transaction. [pytorch-distributed-checkpoint.html](../../literature/official-docs/pytorch-distributed-checkpoint.html)

### 16.5 Profiling and inference

The platform record includes:

- NVTX ranges and PyTorch Profiler traces;
- Nsight Systems timelines and Nsight Compute kernels;
- DCGM telemetry for utilization, memory, thermals and errors;
- graph-break, guard, recompilation, cold-start and warm-throughput matrices;
- eager, compiler, CUDA Graph and TensorRT admission profiles;
- exact checkpoint, resume and fault-injection results.

[pytorch-profiler.html](../../literature/official-docs/pytorch-profiler.html) [nvidia-nsight-systems.html](../../literature/official-docs/nvidia-nsight-systems.html) [nvidia-nsight-compute.html](../../literature/official-docs/nvidia-nsight-compute.html) [nvidia-dcgm-feature-overview.html](../../literature/official-docs/nvidia-dcgm-feature-overview.html) [nvidia-tensorrt-optimization.html](../../literature/official-docs/nvidia-tensorrt-optimization.html)

The signed platform tuple binds hardware, driver, image, backend, topology, precision, compiler, checkpoint and inference profile. [[Hardware/01 NVIDIA Training and Inference Qualification]]

## 17. From evidence to an admitted capability

### 17.1 Six validation levels

| Level | Question | Evidence unit |
|---|---|---|
| algebra | Do shapes, units, masks, signs and limiting cases agree? | derivations and numerical fixtures |
| component | Does one module satisfy its declared contract? | cluster-disjoint examples and named falsifiers |
| interface | Do producer and consumer agree on type, scale, mask and provenance? | cross-module fixtures |
| system | Does a fixed campaign replay under one platform digest? | run card and complete artifacts |
| external | Does the frozen system transfer to registered benchmark populations? | independent complexes, panels or assay units |
| experimental | Do selected candidates satisfy measured biological endpoints? | predeclared laboratory protocols |

Figure 12D connects `Q-PLATFORM`, six validation levels and signed gate dispositions to capability admission.

Every gate records population, independent unit, terminal sample size, statistic, interval or estimator, error level, threshold, failure direction, multiplicity rule and evaluation-set digest. `Q-PLATFORM` is the engineering precondition for GPU-produced evidence.

Gate dispositions have distinct meanings:

| Disposition | Effect |
|---|---|
| required | failure withholds the named capability |
| feature-conditional | evaluated when the feature and its prerequisites are present |
| diagnostic | recorded for analysis and unable to admit production behaviour by itself |
| not applicable | schema-checked absence under the selected format or campaign |

The 53 scientific gates are grouped by owner:

| Owner group | Gate count |
|---|---:|
| foundations | 3 |
| substrate | 2 |
| conditioning | 4 |
| Interface-JEPA | 10 |
| steering | 6 |
| maturation | 6 |
| judge | 7 |
| coverage | 7 |
| immunoglobulin | 4 |
| liability and glycan | 4 |

The canonical identifiers, arms and dispositions live in [[Benchmarking/00 Overview]]. A capability manifest contains only the format, endpoint and population cleared by its own evidence.

## 18. Recurring symbol dictionary and collision guide

### 18.1 Greek letters

| Symbol | Pronunciation | Meaning in this guide |
|---|---|---|
| $\alpha(u)$ | alpha | clean-signal schedule in a Gaussian conditional path |
| $\alpha_i$ | alpha sub i | generic convex-combination coefficient in §2.9 |
| $\alpha_k$ | alpha sub k | fixed-horizon error level for evaluation consumer $k$ |
| $\beta_{\mathrm{chem}}$ | beta chemistry | relative chemical-cost weight in the contact ground cost |
| $\gamma(u)$ | gamma | stochastic-interpolant noise width |
| $\gamma_{\mathrm{lr}}$ | gamma learning-rate | optimiser learning rate in the elementary update example |
| $\Gamma$ | capital gamma | soft antibody–epitope contact plan |
| $\delta_a$ | delta at a | point mass enforcing a deterministic value |
| $\delta$ | delta | hard ambiguity-set radius when used locally |
| $\Delta q$ | capital delta q | finite state change |
| $\Delta_G$ | capital delta G | decoder metric trust radius; stored as `r_G` in the steering contract |
| $\varepsilon_{\mathrm{OT}}$ | epsilon O T | entropic contact plan weight |
| $\zeta$ | zeta | Gaussian path or interpolant noise vector |
| $\eta_{\mathrm{risk}}$ | eta risk | entropic risk-aversion parameter |
| $\theta$ | theta | parameters of the flow or named online network |
| $\bar\theta$ | theta bar | exponential-moving-average target parameters in JEPA |
| $\kappa(u)$ | kappa | master-time guidance gain |
| $\lambda_x,\lambda_z$ | lambda x, lambda z | coordinate and latent training-loss weights |
| $\lambda_i^{\mathrm{MGDA}}$ | lambda i M G D A | objective-mixture coefficient in multiple-gradient descent |
| $\lambda_{\mathrm{DRO}}$ | lambda D R O | ambiguity-dual multiplier |
| $\mu_z,\sigma_z$ | mu z, sigma z | latent mean and standard deviation |
| $\mu_R,\mu_E$ | mu R, mu E | antibody and epitope exposure masses |
| $\nu_j$ | nu sub j | alternative probability weight for surrogate world $j$ |
| $\nu_k^{\mathrm{panel}}$ | nu sub k panel | registered reference mass for signed panel member $k$ |
| $\pi_j$ | pi sub j | reference probability weight for surrogate world $j$ |
| $\rho_{\mathrm{OT}}$ | rho O T | marginal-relaxation weight in UOT |
| $\sigma(u)$ | sigma | Gaussian-path noise schedule |
| $\phi$ | phi | frozen decoder parameters |
| $\tau_{\mathrm{ridge}}$ | tau ridge | strictly positive decoder metric ridge; stored as `tau_G` in runtime contracts |
| $\tau_k$ | tau sub k | acceptance threshold and failure direction for evaluation consumer $k$ |
| $\omega_j$ | omega sub j | SMC incremental transition weight |
| $\chi_i$ | chi sub i | ordered improper torsion at decoded residue $i$ |
| $\xi_{\mathrm H}$ | xi H | Hutchinson random probe |

### 18.2 State, biology and architecture

| Symbol | Read as | Meaning |
|---|---|---|
| $A$ | A | antigen record |
| $E$ | E | requested epitope set or record |
| $F$ | F | fixed antibody/framework context |
| $L_{\max}$ | L max | padded residue length |
| $m_{\mathrm{res}}$ | m residue | assembled-residue mask |
| $e_{\mathrm{res}}$ | e residue | transported state mask |
| $d_{\mathrm{res}}$ | d residue | sequence-design mask |
| $n_m,n_e,n_d$ | n m, n e, n d | counts selected by the three masks |
| $g$ | g | coordinate-profile identifier |
| $\mathcal S_{\mathrm{state}}$ | calligraphic S state | complete state schema tuple |
| $c_{\mathrm{gen}}$ | c generation | direct model-conditioning record |
| $c_{\mathrm{guide}}$ | c guide | steering heads, gains and admitted negative-design members |
| $c_{\mathrm{eval}}$ | c evaluation | panel, fixed budgets, judge, evidence and selection record |
| $c_{\mathrm{run}}$ | c run | data, model, platform, random-state and provenance identity |
| $x_{C\alpha,e}$ | x C alpha e | transported $C_\alpha$ coordinates |
| $x^A_{j,C\alpha}$ | x A j C alpha | antigen $C_\alpha$ coordinate for epitope residue $j$ |
| $z_e$ | z e | transported eight-channel residue latent |
| $y_x$ | y x | profile-specific physical coordinate chart |
| $y_e$ | y e | non-$C_\alpha$ transported atom coordinates in the decoder factorization |
| $B_e$ | B e | deterministic sum-zero residue basis for the unanchored profile |
| $R_c,a_c$ | R c, a c | registered context rotation and origin |
| $\ell_0$ | ell zero | physical coordinate scale in ångströms |
| $\bar q$ | q bar | packed dimensionless state |
| $D$ | D | dimension of the packed state |
| $d_x$ | d x | dimension of the coordinate block |
| $D_h$ | D h | dimension of the continuous decoder feature vector |
| $s_m,s_d$ | s m, s d | assembled and designable sequence entries |
| $M_{\mathrm{atom}}$ | M atom | exact Atom37 mask |
| $N_{\mathrm{atom},e}^{\neg C\alpha}$ | N atom e non-C-alpha | count of present transported non-$C_\alpha$ atom slots |
| $h_\phi$ | h phi | continuous soft-token decoder feature map |
| $J_h$ | J h | decoder Jacobian |
| $G_\phi$ | G phi | decoder-feature metric |
| $W_h$ | W h | decoder-feature weight matrix; named `W_interface` or `W` in technical interfaces |
| $U$ | U | dimensionless utility, larger values preferred |
| $\widetilde L_i$ | L tilde i | scaled loss, smaller values preferred |
| $X$ | X | complete decoded antibody candidate |
| $\mathcal B$ | calligraphic B | selected portfolio |
| $N$ | N | committed portfolio size |
| $C$ | C | dimensionless antibody–epitope contact ground-cost matrix |
| $\Gamma$ | capital gamma | nonnegative soft contact plan |
| $P_E,R_E,F_1$ | P E, R E, F one | epitope precision, epitope coverage and their harmonic mean |

### 18.3 Flow, probability and evidence

| Symbol | Read as | Meaning |
|---|---|---|
| $u$ | u | master integration progress in $[0,1]$ |
| $t_x(u),t_z(u)$ | t x, t z | coordinate and latent schedules |
| $v_\theta^x,v_\theta^z$ | v theta x, v theta z | schedule-time velocity heads |
| $f_\theta$ | f theta | assembled master-time field |
| $p_u$ | p u | probability density at progress $u$ |
| $\mathcal A$ | calligraphic A | feasible set in an optimisation problem |
| $\mathcal Q$ | calligraphic Q | selected profile coordinate space |
| $\mathcal I$ | calligraphic I | deterministic endpoint interpolation in a stochastic interpolant |
| $Q_u^{\mathrm{seq}}$ | Q sequence u | CTMC rate matrix on admissible editable-sequence assignments |
| $\nabla_q$ | nabla q | gradient with respect to state $q$ |
| $\operatorname{div}$ | divergence | local expansion rate of a vector field |
| $\operatorname{tr}$ | trace | sum of diagonal matrix entries |
| $\mathsf K_j$ | script K j | reference stochastic transition kernel |
| $\mathsf R_j$ | script R j | guided proposal transition kernel |
| $\Psi_j$ | psi sub j | nonnegative SMC path or terminal potential |
| $N_{\mathrm p}$ | N p | particle count |
| $\bar w_k$ | w bar k | normalised particle weight |
| $\operatorname{ESS}$ | E S S | effective sample size |
| $n_f$ | n f | number of active MGDA objectives |
| $g_i,a_i,w$ | g i, a i, w | scaled-loss gradient, metric-preconditioned direction and combined MGDA direction |
| $\Delta_{n_f}$ | capital delta n f | simplex of valid MGDA coefficient vectors |
| $F_{\mathrm{cov}}$ | F coverage | fixed-size portfolio coverage objective |
| $p_j(X),w_j$ | p j of X, w j | candidate coverage value and registered target importance |
| $J_x,J_z$ | J x, J z | coordinate-block and latent-block velocity Jacobians |
| $P_{\mathrm{hist}}$ | P historical | historical fitting population |
| $P_{\mathrm{cal}}$ | P calibration | held-out calibration population |
| $P_{\mathrm{gen}}$ | P generated | untouched frozen-generator cohort |
| $\mathcal E_k$ | calligraphic E k | complete fixed-horizon evaluation record |
| $\mathcal P_k,\mathcal U_k$ | P k, U k | target population and independent unit for consumer $k$ |
| $n_k,T_k,I_k$ | n k, T k, I k | terminal unit count, statistic and uncertainty procedure |
| $\mathcal M_{\mathrm{mult},k}$ | M multiplicity k | multiplicity rule for consumer $k$ |
| $\mathcal F_t,\mathcal H_0$ | F t, H zero | information history and declared null family |
| $e_t$ | e t | one adapted evidence factor |
| $E_t$ | E t | cumulative e-process capital |

### 18.4 Same glyph, different local role

Mathematical writing reuses a small alphabet. A subscript or section changes the role, and each advanced equation provides a local symbol table.

| Glyph | Roles kept separate here |
|---|---|
| $I_D$, $\mathcal I$, $I_k$ | identity matrix; endpoint interpolation; uncertainty procedure |
| $\sigma(u)$, $\sigma_z$ | Gaussian-path noise schedule; latent-channel standard deviation |
| $\alpha(u)$, $\alpha_i$, $\alpha_k$ | clean-signal schedule; generic convex coefficient; evidence error level |
| $\tau_{\mathrm{ridge}}$, $\tau_k$ | decoder metric ridge; evidence threshold |
| $w$, $w_j$, $\bar w_k$ | MGDA direction; target importance; normalised particle weight |
| $F$, $F_{\mathrm{cov}}$, $\mathcal F_t$ | fixed framework context; portfolio objective; information history |
| $\otimes$ in §§3.5 and 7.3 | Kronecker repetition of a matrix operation; outer-product reference measure |

## 19. Reading routes

### 19.1 Generative mathematics

Read §§2–6 of this overview, then:

1. [[Engine/00 Mathematical Foundations#1. State, masks, shapes and units]]
2. [[Engine/00 Mathematical Foundations#2. Probability paths and continuous transport]]
3. [[Engine/00 Mathematical Foundations#3. Conditional flow matching]]
4. [[Engine/00 Mathematical Foundations#4. One master clock and two schedules]]
5. [[Engine/00 Mathematical Foundations#5. Partially latent factorisation and decoder]]
6. [[Engine/01 Generative Substrate]]

### 19.2 Antibody biology and interfaces

Read §§7 and 13, then:

1. [[Engine/02 Antigen Conditioning]]
2. [[Engine/04 Interface-JEPA Predictive Layer]]
3. [[Engine/06 Complex Prediction]]
4. [[Engine/08 Immunoglobulin Contract and Nanobody Constraints]]
5. [[Engine/09 Liability, Immunogenicity and Glycan Channels]]

### 19.3 Guidance, specificity and decisions

Read §§6, 8, 9 and 11, then:

1. [[Engine/03 A-Priori Property Steering]]
2. [[Engine/05 Maturation and Modification]]
3. [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]]
4. [[Engine/00 Mathematical Foundations#12. Utility under model ambiguity]]
5. [[Engine/00 Mathematical Foundations#13. Fixed-size portfolio design]]
6. [[Engine/00 Mathematical Foundations#16. Fixed-horizon evidence contract]]

### 19.4 Implementation and NVIDIA execution

Read §§14–17, then:

1. [[Data curation & availability/00 Dataset Registry]]
2. [[Architecture/00 Automation Controller]]
3. [[File system/01 Data plane and provenance]]
4. [[Error management/03 Numerical and interface contracts]]
5. [[Hardware/01 NVIDIA Training and Inference Qualification]]
6. [[Benchmarking/00 Overview]]
7. [[Workflow/00 Overview]]

The formal chapters use compact notation after their local definitions. Return to this overview for biological interpretation, tensor shapes, and hand calculations; consult the formal owner for proofs, limiting cases, and executable acceptance rules.

## References

1. Chen RTQ, Lipman Y. Flow Matching on General Geometries. 2023. arXiv:2302.03660 Local corpus: [riemannian-flow-matching_2302.03660.md](../../literature/full-text/riemannian-flow-matching_2302.03660.md).

2. Lipman Y, Chen RTQ, Ben-Hamu H, Nickel M, Le M. Flow Matching for Generative Modeling. 2022. arXiv:2210.02747 Local corpus: [flow-matching_2210.02747.md](../../literature/full-text/flow-matching_2210.02747.md).

3. Tong A, Fatras K, Malkin N, Huguet G, Zhang Y, Rector-Brooks J, et al.. Improving and generalizing flow-based generative models with minibatch optimal transport. 2023. arXiv:2302.00482 Local corpus: [ot-cfm_2302.00482.md](../../literature/full-text/ot-cfm_2302.00482.md).

4. Kapuśniak K, Potaptchik P, Reu T, Zhang L, Tong A, Bronstein M, et al.. Metric Flow Matching for Smooth Interpolations on the Data Manifold. 2024. arXiv:2405.14780 Local corpus: [metric-flow-matching_2405.14780.md](../../literature/full-text/metric-flow-matching_2405.14780.md).

5. Geffner T, Didi K, Cao Z, Reidenbach D, Zhang Z, Dallago C, et al.. La-Proteina: Atomistic Protein Generation via Partially Latent Flow Matching. 2025. arXiv:2507.09466 Local corpus: [la-proteina_2507.09466.md](../../literature/full-text/la-proteina_2507.09466.md).

6. Albergo MS, Boffi NM, Vanden-Eijnden E. Stochastic Interpolants: A Unifying Framework for Flows and Diffusions. 2023. arXiv:2303.08797 Local corpus: [stochastic-interpolants_2303.08797.md](../../literature/full-text/stochastic-interpolants_2303.08797.md).

7. Arvanitidis G, Hansen LK, Hauberg S. Latent Space Oddity: on the Curvature of Deep Generative Models. 2017. arXiv:1710.11379 Local corpus: [latent-space-oddity_1710.11379.md](../../literature/full-text/latent-space-oddity_1710.11379.md).

8. Wu L, Trippe BL, Naesseth CA, Blei DM, Cunningham JP. Practical and Asymptotically Exact Conditional Sampling in Diffusion Models. 2023. arXiv:2306.17775 Local corpus: [wu-twisted-diffusion-sampler_2306.17775.md](../../literature/full-text/wu-twisted-diffusion-sampler_2306.17775.md).

9. Séjourné T, Feydy J, Vialard F, Trouvé A, Peyré G. Sinkhorn Divergences for Unbalanced Optimal Transport. 2019. arXiv:1910.12958 Local corpus: [sejourne-unbalanced-sinkhorn_1910.12958.md](../../literature/full-text/sejourne-unbalanced-sinkhorn_1910.12958.md).

10. Ahmed M, Taj N, Khan IU, Venkateswara H, Patterson M. CHIMERA-Bench: A Benchmark Dataset for Epitope-Specific Antibody Design. 2026. arXiv:2603.13431 Local corpus: [chimera-bench_2603.13431.md](../../literature/full-text/chimera-bench_2603.13431.md).

11. Kuhn D, Esfahani PM, Nguyen VA, Shafieezadeh-Abadeh S. Wasserstein Distributionally Robust Optimization: Theory and Applications in Machine Learning. 2019. arXiv:1908.08729 Local corpus: [wasserstein-dro_1908.08729.md](../../literature/full-text/wasserstein-dro_1908.08729.md).

12. Wang R, Ramdas A. False discovery rate control with e-values. 2020. arXiv:2009.02824 Local corpus: [e-values-fdr_2009.02824.md](../../literature/full-text/e-values-fdr_2009.02824.md).

13. Assran M, Duval Q, Misra I, Bojanowski P, Vincent P, Rabbat M, et al.. Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture. 2023. arXiv:2301.08243 Local corpus: [i-jepa_2301.08243.md](../../literature/full-text/i-jepa_2301.08243.md).

14. Yaari G, Vander Heiden JA, Uduman M, Gadala-Maria D, Gupta N, Stern JNH, et al.. Models of Somatic Hypermutation Targeting and Substitution Based on Synonymous Mutations from High-Throughput Immunoglobulin Sequencing Data. Frontiers in Immunology. 2013. doi:10.3389/fimmu.2013.00358 Local corpus: [yaari-s5f-shm-targeting.md](../../literature/full-text/yaari-s5f-shm-targeting.md).

15. J D, CM D. ANARCI: antigen receptor numbering and receptor classification. Bioinformatics (Oxford, England). 2016. doi:10.1093/bioinformatics/btv552 PMC4708101 Local corpus: [PMC4708101.xml](../../literature/full-text/PMC4708101.xml).

16. J Y, N M, TL M, JM O. IgBLAST: an immunoglobulin variable domain sequence analysis tool. Nucleic acids research. 2013. doi:10.1093/nar/gkt382 PMC3692102 Local corpus: [PMC3692102.xml](../../literature/full-text/PMC3692102.xml).

17. Sydow JF, Lipsmeier F, Larraillet V, Hilger M, Mautz B, Mølhøj M, et al.. Structure-Based Prediction of Asparagine and Aspartate Degradation Sites in Antibody Variable Regions. PLoS ONE. 2014. doi:10.1371/journal.pone.0100736 Local corpus: [sydow-asn-asp-degradation-sites.md](../../literature/full-text/sydow-asn-asp-degradation-sites.md).

18. FS B, NIL D, P OH, KA S, S K, MA B, et al.. Adaptive antibody diversification through N-linked glycosylation of the immunoglobulin variable region. Proceedings of the National Academy of Sciences of the United States of America. 2018. doi:10.1073/pnas.1711720115 PMC5828577 Local corpus: [PMC5828577.html](../../literature/full-text/PMC5828577.html).

19. JB N, S K, H Y, MGD K, P B, WH H, et al.. Accurate prediction of HLA class II antigen presentation across all loci using tailored data acquisition and refined machine learning. Science advances. 2023. doi:10.1126/sciadv.adj6367 PMC10672173 Local corpus: [PMC10672173.xml](../../literature/full-text/PMC10672173.xml).

20. Author list recorded in local corpus header. GlycoSHIELD: grafting sampled glycan conformers onto protein structures. Local corpus: [glycoshield-preprint.md](../../literature/full-text/glycoshield-preprint.md). Note: locally held preprint; external DOI could not be verified in this build.

21. Author list recorded in local corpus header. Polyreactivity assay reagent for antibody profiling. Local corpus: [harvey-psr-polyreactivity.md](../../literature/full-text/harvey-psr-polyreactivity.md). Note: locally held preprint; external DOI could not be verified in this build.

