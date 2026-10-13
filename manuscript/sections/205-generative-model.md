## Generative model {#sec_model}

The generative model works in two steps. A velocity network moves random numbers towards the numbers that describe a real structure, and a decoder turns the result into amino acids and atom positions. Each residue carries 11 numbers. Three place its C-alpha atom, and eight are a learned latent vector from which the decoder recovers the residue type and the remaining atoms. Moving only the C-alpha atoms and the latent, instead of every atom, is the partially latent design of La-Proteina [@geffner2025laproteina].

The denoiser takes its depth, width and head count from the Proteina-Complexa denoiser [@didi2026scaling]. Both networks of the base model are implemented for training from random initialisation. The sampler, the master clock that drives it and the density formula belong to the full system, and the base model draws no sample. Panels a to e of {{REF:fig_flow}} show the mathematics of the flow, and panel f shows how the autoencoder splits a residue into explicit and latent parts. {{REF:fig_arch}} shows the networks.

{{IMG:fig_flow}}

### Probability paths and the training target {#sec_model_paths}

**Transport.** Let $q$ be the list of $D$ numbers that describes one complex, and let $u\in[0,1]$ measure progress along a path. A probability path is a family of densities $p_u$ over states. The density $p_0$ is a Gaussian that can be sampled, and $p_1$ is the density of encoded real structures. A velocity field $f_u$ moves each state, so that a state follows the ordinary differential equation

$$\frac{\mathrm{d}q}{\mathrm{d}u}=f_u(q),\qquad q(0)=q_0\sim p_0 .$$

When the field carries $p_0$ to $p_u$, the densities obey the continuity equation, which states that probability is neither created nor destroyed:

$$\partial_u p_u+\nabla\cdot\big(p_u f_u\big)=0 .$$

Where the field makes neighbouring states converge, the density rises, and where it makes them separate, the density falls. This is the construction of a continuous normalising flow [@chen2018neural]. For $f_u(q)=-q$ and $q_0=2$ the solution is $q_u=2e^{-u}$, so $q_1=2/e\approx0.736$, nearby states end closer by the factor $e^{-1}$, and the density rises by the factor $e$ (panel a of {{REF:fig_flow}}).

**Conditional paths.** The intermediate densities $p_u$ are unknown, so $f_u$ cannot be fitted to them directly. Flow matching replaces this problem with an easier one [@lipman2022flow]. For each data state $q_1$ one chooses a conditional path $p_u(q\mid q_1)$ whose velocity $b_u(q\mid q_1)$ has a closed form. Averaging over the data gives the marginal path $p_u(q)=\int p_u(q\mid q_1)\,p_{\mathrm{data}}(q_1)\,\mathrm{d}q_1$. The field that generates it is the mean of the conditional velocities over every data state that could have produced $q$ at progress $u$. The network $v_\theta$ is trained to match the conditional velocity at a sampled state:

$$\mathcal{L}_{\mathrm{CFM}}(\theta)=\mathbb{E}\,\big\|v_\theta(q_u,u)-b_u(q_u\mid q_1)\big\|^2 .$$

This loss has the same gradient with respect to $\theta$ as the loss on the marginal field, under the regularity conditions of the source [@lipman2022flow]; the proof is in Supplementary Section S1. Training therefore solves no ODE. It draws a data state, a base state and a progress value, builds the intermediate state and regresses a velocity.

A Gaussian conditional path mixes the data state with noise $\zeta\sim\mathcal{N}(0,I)$ as $q_u=\alpha(u)\,q_1+\sigma(u)\,\zeta$, with $\alpha(0)=0$, $\sigma(0)=1$, $\alpha(1)=1$ and $\sigma(1)=0$. Differentiating at fixed $q_1$ and $\zeta$ gives $b_u=\alpha'(u)\,q_1+\sigma'(u)\,\zeta$. For $\alpha(u)=u$, $\sigma(u)=1-u$, $q_1=2$, $\zeta=-1$ and $u=0.5$ the state is $0.5$ and the velocity is $3$.

The base model uses the simplest such path. It pairs a base state $q_0$ with a data state $q_1$ and draws the line between them:

$$q_u=(1-u)\,q_0+u\,q_1,\qquad b_u(q_u\mid q_0,q_1)=q_1-q_0 .$$

The same interpolation applies to the correlated Gaussian base law defined below. The target is constant along each line, and the learned field is the average of this target over all pairs whose lines cross at a point. For $q_0=(-1,2)$, $q_1=(3,0)$ and $u=0.25$ the state is $(0,1.5)$ and the target is $(4,-2)$. A network output of $(3.5,-1)$ would give a squared error of 1.25. Panel b of {{REF:fig_flow}} draws both worked paths. Each data state is paired with an independent noise draw. Minibatch optimal-transport pairing would choose shorter pairs [@tong2023improving], and the design does not use it.

**Flow state and base law.** For one complex of $n$ residues the state is $q=(x,z)$. The base model transports every present residue, so $n_e=n_m=n$ in the notation of {{SEC:sec_state}}. The array $x\in\mathbb{R}^{n\times3}$ holds C-alpha coordinates in nanometres, centred on the centroid of all present atoms of the complex. The shards store angstroms, so the code centres in angstroms and then multiplies by 0.1 ({{SEC:sec_state}}). The array $z\in\mathbb{R}^{n\times8}$ holds the latent that the frozen encoder returns for each residue, and the latent is used as the encoder returns it, with no standardisation. The state has $D=11n$ numbers, so a complex of 130 residues has $D=1{,}430$. The chart that removes the three global translations has $D=11n-3$ and is not used.

The base law is Gaussian, with independent blocks. The coordinate noise is $x_0=\varepsilon+\mathbf{1}\otimes d$, where $\varepsilon$ has independent standard normal entries, so its standard deviation is 1 nm per coordinate, and $d$ is one draw per complex from $\mathcal{N}(0,(0.2\,\text{nm})^2 I_3)$, added to every residue. The coordinate block therefore has covariance $(I_n+0.04\,\mathbf 1\mathbf 1^{\top})\otimes I_3$ in nm². The shared translation of 0.2 nm, which is 2 Å, is the value of the Proteina-Complexa binder model, which adds it so that the network reasons about global position and gives it in nanometres [@didi2026scaling]. The latent noise $z_0$ has independent standard normal entries. The velocity targets are $x_1-x_0$ and $z_1-z_0$, in nanometres for the coordinate block.

The denoiser is a transformer with no built-in rotational symmetry. The base model has no antigen frame and uses no rotation augmentation, and the field is learned in the centred frame of the input.

### Block loss and independent block clocks {#sec_model_clock}

**Block-normalised loss.** The two blocks differ in size, with $3n$ coordinate numbers and $8n$ latent numbers. A plain sum of squares would let the wider block dominate. The loss divides each block's squared error by the block size, so each block contributes its mean squared error:

$$\mathcal{L}_{\mathrm{block}}=\frac{\lambda_x}{d_x}\,\|r_x\|^2+\frac{\lambda_z}{d_z}\,\|r_z\|^2 .$$

Here $r_x$ and $r_z$ are the differences between predicted and target velocity in the coordinate and latent blocks, $d_x=3n$ and $d_z=8n$ are the block sizes, and $\lambda_x=\lambda_z=1$. With $d_x=60$, $\|r_x\|^2=30$, $d_z=160$ and $\|r_z\|^2=80$ the loss is $30/60+80/160=0.5+0.5=1$ (panel c of {{REF:fig_flow}}). In the code, the coordinate term of a complex is the masked sum of squared residuals (in nm²) divided by the number of present residues and by the block width 3. The latent term is the same sum over the latent block, divided by the number of present residues and by the block width 8. Padding is excluded. The update loss is the sum over complexes divided by the global batch of 48.

**Independent block times.** Coordinates and latent can move at different speeds, so each block has its own time. Training draws the coordinate time $t_x$ and the latent time $t_z$ independently and uniformly on $[0,1]$, once per complex. The published models draw them from mixtures of a uniform and a beta law that favour $t_x>t_z$: $0.02\,\mathrm{U}(0,1)+0.98\,\mathrm{Beta}(1.9,1)$ for $t_x$ and $0.02\,\mathrm{U}(0,1)+0.98\,\mathrm{Beta}(1,1.5)$ for $t_z$ [@geffner2025laproteina; @didi2026scaling]. The base model does not use the mixture.

The interpolated state is $q_t=(x_{t_x},z_{t_z})$ with $x_{t_x}=(1-t_x)\,x_0+t_x\,x_1$ and $z_{t_z}=(1-t_z)\,z_0+t_z\,z_1$. The network receives both times and returns a coordinate velocity $v^x_\theta$ and a latent velocity $v^z_\theta$. Their targets are the end differences. The network therefore learns a field over the whole unit square of times (panel d of {{REF:fig_flow}}).

**Master clock.** A sampler needs one curve through the square and one clock. Let $t_x(u)$ and $t_z(u)$ be non-decreasing, absolutely continuous schedules that equal 0 at $u=0$ and 1 at $u=1$. The heads give velocity per unit of their own time. The chain rule converts it to velocity per unit of the master clock $u$, and it is applied once:

$$\frac{\mathrm{d}q}{\mathrm{d}u}=f_\theta(q,u)=\begin{bmatrix}t_x'(u)\,v^x_\theta\big(q,t_x(u),t_z(u)\big)\\[2pt] t_z'(u)\,v^z_\theta\big(q,t_x(u),t_z(u)\big)\end{bmatrix}.$$

Training never applies these factors. For $t_x=2u-u^2$ and $t_z=u^2$ at $u=0.25$ the times are $0.4375$ and $0.0625$, and the slopes are $1.5$ and $0.5$. Head outputs of 4 and 2 then give master-clock velocities of 6 and 1.

The sampler of the full system compares three curves. The reference curve follows the exponential and quadratic schedules of the published sampler [@geffner2025laproteina]: $t_x(u)=(1-10^{-2u})/(1-10^{-2})$ with $t_z(u)=u^2$. The equal clock sets $t_x=t_z=u$. The geometry-leading candidate is the pair in the worked example. Panel d draws all three on the square, and panel e contrasts training, which has both ends of the path, with sampling, which has only noise and the frozen field.

### Autoencoder and decoder factorisation {#sec_model_ae}

The flow transports only the C-alpha coordinates and the latent, so a decoder must supply the rest. Let $s$ be the residue sequence, $M_{\mathrm{atom}}(s)$ the atom37 mask that marks which of the 37 atom slots exist for those residues, and $y$ the coordinates of the non-C-alpha atoms. Let $s_d$ be the designable residues and $s^{c}$ the clamped ones copied from the context. The joint density follows the order in which the pieces are needed:

$$p(q,s,M_{\mathrm{atom}},y)=p_\theta(q)\;p_\phi(s_d\mid x,z)\;\delta_{s^{c}}\;\delta_{M_{\mathrm{atom}}(s)}\;p_\phi(y\mid s,M_{\mathrm{atom}},x,z).$$

Read from left to right, the flow gives the state, and the decoder gives a probability for each designable residue. Clamped residues are copied. The atom mask is a fixed function of the sequence, so it is a point mass. The other atoms follow, given the sequence, the mask and the state. A serine and a tryptophan have different atoms, which fixes the order. The sequence factor uses counting measure and the coordinate factor uses Lebesgue measure on the present atoms. The base model has no context, so every residue is designable and the clamped factor is empty.

The base model implements the encoder and the decoder as two deterministic networks that train together (panel f of {{REF:fig_flow}}). The encoder reads the 169 numbers of each residue packet (111 centred coordinates in nanometres, 37 mask entries and 21 category entries; {{SEC:sec_state}}) and returns the latent. The decoder reads the centred C-alpha position and the latent, 11 numbers in all. It returns 37 by 3 coordinates in nanometres, with the C-alpha slot included, and 21 residue logits. Neither network sees the chain index. The loss of one complex with $n$ residues and $N_a$ present atoms is

$$\mathcal{L}_{\mathrm{AE}}=\frac{1}{3N_a}\sum_{(i,a)}\big\|\hat y_{ia}-y_{ia}\big\|^2+\frac{1}{n}\sum_{i}\mathrm{CE}\big(s_i,\ell_i\big)+0.01\,\frac{1}{8n}\sum_{i}\|z_i\|^2 .$$

The first term is the mean squared error over present atoms, which corresponds to a Gaussian density of fixed variance. It is in nm² per coordinate, and the reconstruction report converts its mean to a per-coordinate root-mean-square error in angstroms ({{SEC:sec_eval_cycle1}}). The second is the cross-entropy of the residue category, with logits $\ell_i$. The third replaces the Kullback-Leibler term of a variational autoencoder. It keeps the latent from growing without bound, and its weight is 0.01. La-Proteina uses a Gaussian posterior with a Kullback-Leibler weight of $10^{-4}$ [@geffner2025laproteina], which the base model does not.

Training uses the atoms that are present in the data record. The mask of a decoded sequence is needed only for generation. The encoder is frozen before the denoiser trains, and the denoiser stage reads the latent that the frozen encoder gives for each structure ({{SEC:sec_training}}).

### Architecture and parameter counts {#sec_model_arch}

{{IMG:fig_arch}}

**Block.** The encoder, the decoder and the denoiser are stacks of one block ({{REF:fig_arch}}a to c). The encoder and decoder have 12 blocks and the denoiser has 14. Every block has width 768 and 12 attention heads of width 64, and has a modulation layer, a self-attention layer and a gated feed-forward layer. A condition vector of width 256 passes through one linear layer to six vectors of width 768: a shift, a scale and a gate for the attention half, and the same three for the feed-forward half. The layout is the adaptive layer norm of diffusion transformers [@peebles2022scalable], with a sigmoid gate. In the denoiser the condition is the time embedding. The encoder and decoder have neither time nor antigen, so their condition is a learned constant vector of width 256, initialised at zero.

**Feed-forward layer and masking.** The feed-forward layer widens 768 to 6144, splits into a value and a gate of 3072 and returns to 768. The value half is multiplied by the sigmoid-linear unit (SiLU) of the gate half, in the pattern of gated linear units [@shazeer2020glu], and the hidden width is not reduced to equalise parameters. No network has dropout or triangle layers. Keys of padded residues are masked, and padded positions are zeroed after each residual update.

**Inputs and outputs.** Each network projects its per-residue input to width 768 and adds a sinusoidal encoding of the residue index (256 to 768). The encoder reads 169 numbers and returns the latent through a map from 768 to 8. The decoder reads 11 numbers, the centred C-alpha position and the latent, and returns 37 by 3 coordinates through a map from 768 to 111 and 21 logits. The denoiser reads the 11 numbers of the noisy state and returns the velocities through two linear heads, 768 to 3 and 768 to 8. Each time is multiplied by 1,000 and passes through a sinusoidal encoding of width 256. The two encodings are joined to width 512 and mapped by linear layers 512 to 256 to 256 to give the condition.

**Pair representation.** Only the denoiser has one. Its attention logits receive a pair bias, one linear map of the pair representation to 12 heads. In the encoder and decoder the bias is zero. The pair representation is the sum of three terms.

**Pair features.** Each C-alpha distance of the noisy coordinates is computed in nanometres and assigned to the nearest of 30 bins whose centres are defined at 1, 2, up to 30 Å, and mapped from 30 to 256 numbers. The code converts the 29 midpoints between the centres to nanometres once, so the bins keep their definition in angstroms, and a distance equal to a midpoint falls in the lower bin. The signed index difference, clipped to the range from -128 to 128, selects one of 258 embedding rows of width 128, and a linear map takes it to 256. Pairs in different chains take the separate category 257. A two-row embedding of width 256 marks whether two residues share a chain. The published configuration also bins the distances of a predicted clean structure [@didi2026scaling]. The base model leaves them out because they need a second network pass.

**Pair update.** A residual MLP with a layer norm, 256 to 512 to 256, updates the pair representation before the attention of its layer. The default updates it in all 14 layers. Variants update it in every second layer or never ({{REF:tab_205_counts}}), and with no update the pair features still bias attention in every layer. The use of pair-biased attention follows La-Proteina [@geffner2025laproteina].

**Precision.** The trunk runs in BF16, and coordinates, losses, the optimiser and the averaged weights stay in FP32 ({{SEC:sec_training}}).

**Parameter counts.** {{REF:tab_205_counts}} gives parameter counts obtained by building each module on the meta device, which allocates shapes and no storage, and summing the tensors. A block without a pair path holds 10,634,496 parameters. The pair bias adds 3,072 and each pair update adds 263,424. The feed-forward layers hold about two thirds of each network, attention about a fifth and modulation about a tenth (panel d of {{REF:fig_arch}}). Panel e marks the layers that carry a pair update. The per-tensor table is in Supplementary Section S5.

| Module | Pair updates | Parameters |
|---|---|---|
| Encoder | none | 127,949,832 |
| Decoder | none | 127,923,844 |
| Autoencoder (encoder plus decoder) | none | 255,873,676 |
| Denoiser, every layer (default) | all 14 layers | 153,102,091 |
| Denoiser, every second layer | layers 2, 4, 6, 8, 10, 12, 14 | 151,258,123 |
| Denoiser, no pair update | none | 149,414,155 |
| Decoder plus denoiser (default) | all 14 layers | 281,025,935 |

::: {custom-style="Table Caption"}
{{TAB:tab_205_counts}} Number of trainable parameters of the base-model networks. The last row is the pair that a sampler loads, the decoder plus the denoiser. Updating the pair representation in every second layer removes 1,843,968 parameters from the default denoiser, and omitting the update removes 3,687,936.
:::

The Proteina-Complexa denoiser has 159 M parameters and its autoencoder 256 M [@didi2026scaling]. The denoiser here has 5,897,909 parameters, or 3.7 percent, fewer than 159 M, and the autoencoder is within 0.1 percent of 256 M. The remaining gap comes from details that the published tables do not give, such as the width of the pair MLP and the module list. La-Proteina reports about 160 M for its denoiser in its text [@geffner2025laproteina]. A pair update adds few parameters but acts on a tensor of size $L$ by $L$ by 256, so its cost in time and memory cannot be read from the count ({{SEC:sec_training}}).

**Flow density.** For a continuously differentiable velocity field whose flow is a diffeomorphism, the log density of a state follows from the change of variables. Along a trajectory the log density changes at a rate equal to minus the divergence of the field, and integrating from the base state to the endpoint gives

$$\log p_1(q_1)=\log p_0(q_0)-\int_0^1 \operatorname{div} f_\theta(q_u,u)\,\mathrm{d}u .$$

The divergence is the trace of the Jacobian of the field. With the master clock it equals $t_x'(u)\,\mathrm{tr}(\partial v^x_\theta/\partial x)+t_z'(u)\,\mathrm{tr}(\partial v^z_\theta/\partial z)$, because the coupling terms between coordinates and latent lie off the diagonal. A Hutchinson estimator replaces the trace by the mean of $\xi^{\top}J\xi$ over random probe vectors $\xi$ whose covariance is the identity [@grathwohl2018ffjord]. A density in angstroms differs from one in standardised units by the determinant of the change of units, so a report states which one it gives. The base-model denoiser assigns distances to hard bins, so its field is not continuously differentiable in the coordinates, and the base model computes no likelihood. The derivations of the density formula, the clock rule and the change of units are in Supplementary Section S1.
