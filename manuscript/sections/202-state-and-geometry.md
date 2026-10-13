## State and geometry {#sec_state}

A molecule enters the model as a list of residues, and each residue carries a fixed set of numbers. The base model reads one protein complex at a time, with no antigen, no hotspot and no format token. {{REF:fig_state}}a to c draws the residue packet, the masks and the coordinate profiles.

**Residues and atoms.** Let $L_{\max}$ be the padded number of residue rows in one batch entry. Rows beyond the real length hold zeros and are excluded by the masks below. Each residue has a category $s$ coded 0 to 20, a block of atom coordinates and a latent vector $z\in\mathbb R^{8}$. Atoms follow the Atom37 layout of La-Proteina [@geffner2025laproteina]. Each residue owns 37 atom slots, and a slot holds three coordinates and a presence flag $M_{\mathrm{atom}}$. The C-alpha atom is slot 1 and is present in every residue. An absent atom has coordinates of zero after centring.

The coordinate block has $37\times3=111$ numbers per residue, and the category is a one-hot vector of width 21. Coordinates are stored in ångströms in the shards and used in nanometres inside the model. The chain index and the residue index identify each residue uniquely. The encoder computes the latent.

**Encoder, decoder and flow state.** The encoder reads, for each residue, the 111 centred coordinates in nanometres, the 37 presence flags and the 21-wide category vector, which is 169 numbers. It is deterministic: one input gives one latent $z_i\in\mathbb R^{8}$ per residue, computed in FP32. The decoder reads the C-alpha position in nanometres and the latent, 3 + 8 numbers, and writes 37 × 3 coordinates in nanometres and 21 category logits. The flow transports only the C-alpha position and the latent of each residue,

$$
q_{\mathrm{raw},i}=(x_{\mathrm{C}\alpha,i},\,z_i),\qquad x_{\mathrm{C}\alpha,i}\in\mathbb R^{3},\quad z_i\in\mathbb R^{8},
$$

which is 11 numbers per residue. The decoder is trained to rebuild the other atoms and the category from these 11 numbers. The latent channels are learned and carry no assigned chemical meaning. The denoiser also receives the chain index and the residue index of every row. It encodes the index with sinusoids and adds a pair feature, the signed index difference clipped to −128 through 128, with one extra category for residues on different chains.

**Masks and the state schema.** Three nested masks select residues:

$$
d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}},\qquad d_{\mathrm{res}},\,e_{\mathrm{res}},\,m_{\mathrm{res}}\in\{0,1\}^{L_{\max}}.
$$

The symbol $\preceq$ compares two masks entry by entry, and the sums of the masks are $n_d$, $n_e$ and $n_m$. The assembled-residue mask $m_{\mathrm{res}}$ marks the residues of the assembled molecule, and rows outside it are padding. The transported mask $e_{\mathrm{res}}$ marks the residues of the transported state, and only these move. The design mask $d_{\mathrm{res}}$ marks the residues whose category may change.

A residue in $e_{\mathrm{res}}$ and outside $d_{\mathrm{res}}$ moves while its category stays clamped. A residue in $m_{\mathrm{res}}$ and outside $e_{\mathrm{res}}$ is context: it is stored, carries zero velocity and zero loss, and adds no dimension to the state. Such a residue reaches the model through the condition $c$. {{REF:fig_state}}b draws the three masks on one VHH sequence with $n_m=130$, $n_e=20$ and $n_d=12$. The rules that derive the masks from IMGT regions are in {{SEC:sec_immunoglobulin_numbering}}.

The base model sets $e_{\mathrm{res}}=d_{\mathrm{res}}=m_{\mathrm{res}}$ for every complex. Every real residue moves and every category is decoded, so the code stores only $m_{\mathrm{res}}$, as a padding mask. Clamped framework residues need $e_{\mathrm{res}}\subsetneq m_{\mathrm{res}}$, which the full system introduces.

The random state is packed from the rows of $e_{\mathrm{res}}$ alone. The padded arrays are storage. Packing gathers the selected rows into one vector, and scattering returns the updated rows to their places beside the fixed rows. Fixed and padding rows therefore never become random dimensions. The padded length, the three masks and a coordinate profile $g$ (next subsection) form the state schema

$$
\mathcal S_{\mathrm{state}}=(L_{\max},\,m_{\mathrm{res}},\,e_{\mathrm{res}},\,d_{\mathrm{res}},\,g).
$$

The schema, the generation condition $c$ and the packing order together fix the probability space. Conditioning variables stay outside the transported density.

### Rigid motions and coordinate gauges {#sec_state_gauges}

A rigid motion applies one rotation $R\in\mathrm{SO}(3)$ and one translation $t\in\mathbb R^{3}$ to every atom, $x_i\mapsto Rx_i+t$. The set of such motions is the group $\mathrm{SE}(3)$. Reflections are excluded because a mirror image turns L-amino acids into D-amino acids. A quantity is invariant when a rigid motion leaves it unchanged, as it does an interatomic distance. A quantity is equivariant when it moves with the molecule, as a displacement vector does. Physical laws give no preference to a laboratory frame, so a gauge, a rule that fixes the frame, gives one physical object one numerical form.

Two situations need different gauges. For an isolated molecule, global translation is redundant and the gauge removes it. When an antigen is present, the position of the antibody relative to the antigen is the quantity being designed, and the gauge keeps it. Three coordinate profiles result. In the centred frame of the base model, positions are expressed relative to the atom centroid, the coordinate dimension is $d_x=3n$ for a complex of $n$ residues and the state dimension is $D=11n$. The unanchored monomer profile and the context-anchored profile are used by the full system, and $n_e$ denotes the number of transported residues.

The unanchored monomer profile applies when $e_{\mathrm{res}}=m_{\mathrm{res}}$ and the solve has no antigen, fixed framework or external frame. It removes the centroid of the transported C-alpha positions:

$$
y_x=(B_e^{\top}\otimes I_3)\,\operatorname{vec}(x_{\mathrm{C}\alpha,e}),\qquad d_x=3n_e-3.
$$

Here $x_{\mathrm{C}\alpha,e}$ holds the $n_e$ transported C-alpha positions and $\operatorname{vec}$ stacks them into one column. The matrix $B_e$ has $n_e$ rows and $n_e-1$ orthonormal columns that span the residue patterns summing to zero. $I_3$ is the $3\times3$ identity, and the Kronecker product $\otimes$ applies the same centring to the x, y and z components. A registered Helmert or QR construction with fixed column signs makes $B_e$ deterministic. In a one-dimensional example, three residues at 1, 4 and 7 Å have a centroid of 4 Å and centred positions of −3, 0 and 3 Å. Three numbers carry two degrees of freedom.

The context-anchored profile serves every solve with an antigen or a fixed framework, and every solve with $e_{\mathrm{res}}\subsetneq m_{\mathrm{res}}$. A registered context frame supplies an origin $a_c\in\mathbb R^{3}$ and a rotation $R_c\in\mathrm{SO}(3)$. Each transported position becomes

$$
y_{x,i}=R_c^{\top}(x_i-a_c),\qquad d_x=3n_e.
$$

The origin is subtracted first, and the result is rotated into the axes of the frame. The relative placement of antibody and antigen stays in the state. If antibody and context move together, $a_c$ and $R_c$ move with them and $y_{x,i}$ is unchanged (proof in Supplementary Section S1). The frame identifier and the rule for degenerate epitope geometry are recorded with the campaign.

The base model uses neither chart. The shard reader returns coordinates as stored, in ångströms, and the model code centres every complex whenever a batch is used. The reference point is the mean position of all present atoms of the complex. Centring runs in FP32 in ångströms, and the code then multiplies the coordinates by 0.1, so the model works in nanometres. The atom centroid differs slightly from the C-alpha centroid, so the C-alpha positions have close to, but generally not exactly, zero mean.

The coordinate noise of the base model is a Gaussian with a standard deviation of 1 nm per coordinate, plus one translation per complex with a standard deviation of 0.2 nm (2 Å) per axis. The shared translation follows the training recipe of Proteina-Complexa, which gives it in nanometres. That recipe uses it to place a binder at an interface and describes it as irrelevant for monomer generation [@didi2026proteinacomplexa]. No likelihood is computed in the base model, so the full-dimensional support that the reduction by three secures for densities does not arise there.

The base-model networks have no symmetry guarantee. The denoiser projects raw coordinates into its feature stream and builds its pair features from distances, which are invariant. The architecture is not equivariant by construction, and the code applies no rotation augmentation. The full system requires the velocity field to satisfy $f_u(g\cdot x,\,g\cdot c)=\rho_g f_u(x,c)$, where $\rho_g$ rotates the velocity of every residue by $R$ and $u\in[0,1]$ is the master clock of the flow. With an invariant base law, such a field gives a flow that commutes with every rigid motion, so moving the antigen moves the generated antibody with it (proof in Supplementary Section S1). Equivariance is a consistency condition on the model and is not evidence of binding.

**Scaling and the dimension of the state.** Coordinates arrive in ångströms and latents have learned scales. The full system converts both to dimensionless numbers, so that one loss can weigh them:

$$
\bar y_x=\frac{y_x}{\ell_0},\qquad \bar z_{ir}=\frac{z_{ir}-\mu_{z,r}}{\sigma_{z,r}}.
$$

Coordinates are divided by a registered length $\ell_0>0$ in ångströms. For channel $r$ of residue $i$, the latent has the training-set mean $\mu_{z,r}$ subtracted and is divided by the training-set standard deviation $\sigma_{z,r}$. With $\ell_0=3$ Å, a coordinate of 6 Å becomes 2. A latent value of 5 with mean 3 and standard deviation 1 also becomes 2. The packed dimensionless state is $\bar q=(\bar y_x,\bar z_e)\in\mathbb R^{D}$. Its default base law is a standard Gaussian in each block, $\bar y_{x,0}\sim\mathcal N(0,I_{d_x})$ and $\operatorname{vec}_e(\bar z_0)\sim\mathcal N(0,I_{8n_e})$.

The base model applies one fixed length scale. The factor of 0.1 from ångströms to nanometres equals $\ell_0=10$ Å, so a coordinate of 6 Å enters the model as 0.6 nm. The latent is not standardised, which equals $\mu_z=0$ and $\sigma_z=1$, and the output of the encoder enters the flow unchanged. A penalty of weight 0.01 on the mean squared latent controls its scale. Each profile of the full system registers its own $\ell_0$.

The state dimension adds the coordinate block to the latent block, $D=d_x+8n_e$, so

$$
D=\begin{cases}11n_e-3, & \text{unanchored monomer},\\ 11n_e, & \text{context anchored or base-model frame}.\end{cases}
$$

For $n_e=130$ the latent block has $8\times130=1{,}040$ numbers. The unanchored coordinate block has $3\times129=387$, so $D=1{,}427$. The anchored block has 390, so $D=1{,}430$. For $n_e=20$ the anchored state has $D=220$. {{REF:fig_state}}c shows the first two counts. Rows in $m_{\mathrm{res}}$ outside $e_{\mathrm{res}}$ add nothing. The base model pads complexes to 300, 400 and 500 residues, so a full bucket holds 3,300, 4,400 and 5,500 flow numbers per complex. These figures give storage size and not state dimension, because padded rows are masked. Whether 8 latent numbers per residue keep enough side-chain and category information is a property of the trained autoencoder and is assessed with the reconstruction diagnostics of {{SEC:sec_evaluation}}.
