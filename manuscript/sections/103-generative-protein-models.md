## Generative models of protein structure {#sec_intro_generative}

A generative model of protein structure learns the distribution of known structures and draws new samples from it. Two training recipes dominate the field: denoising diffusion and flow matching. Both turn random noise into a structure through many small steps, and they differ in what the network is asked to predict. The families below lead to La-Proteina and Proteina-Complexa, the two published models on which Omniverso builds. These papers supply architecture, dimensions and a reference for training scale.

**Diffusion and score models.** A diffusion model adds Gaussian noise to a training example in many small steps and trains a network to undo them [@ho2020denoising]. In the continuous-time view, the network learns the score, the direction in which the density of noisy data rises fastest. Sampling follows a reverse-time stochastic differential equation, or an equivalent ordinary one, from noise back to data [@song2020scorebased]. RFdiffusion brought this recipe to protein backbones. It fine-tuned the structure predictor RoseTTAFold to denoise residue frames and left sequence design to a second network, ProteinMPNN. Its authors tested binders to five targets in the laboratory [@watson2023de]. Chroma used a diffusion process matched to polymer statistics and samples structure and sequence together; its authors tested 310 designed proteins experimentally [@ingraham2023illuminating]. AlphaFold 3 places a diffusion-based architecture inside a predictor of complexes [@abramson2024accurate].

**Flow matching.** Flow matching trains the same kind of network on a simpler target. Draw a noise sample $\bar q_0$ and a data sample $\bar q_1$, join them by a straight line, and ask the network to predict the velocity along the line. Here $\bar q$ is the state of a design made dimensionless as the Methods describe, and $u\in[0,1]$ is the position on the line. The network output is $v_\theta$, and the expectation $\mathbb E$ runs over pairs and positions:

$$
\bar q_u=(1-u)\,\bar q_0+u\,\bar q_1,\qquad
\mathcal L=\mathbb E\,\bigl\|v_\theta(\bar q_u,u)-(\bar q_1-\bar q_0)\bigr\|_2^2 .
$$

The loss is the squared distance between the network output and the velocity of the line, which is $\bar q_1-\bar q_0$. Averaged over many pairs, the network learns the field that carries the noise distribution onto the data distribution. Generation integrates the learned field from $u=0$ to $u=1$ with an ordinary differential equation solver [@lipman2022flow; @albergo2022building; @liu2022flow].

Gaussian paths include the diffusion paths as special cases [@lipman2022flow]. For a straight path from independent Gaussian noise, the score can be read off the velocity $v$, where $p_u$ is the density of states at position $u$:

$$
\nabla_{\bar q}\log p_u(\bar q)=\frac{u\,v(\bar q,u)-\bar q}{1-u}.
$$

A trained flow can therefore also run as a stochastic sampler [@geffner2025proteina; @albergo2023stochastic]. Pairing noise and data samples by minibatch optimal transport shortens the lines [@tong2023improving]. Short lines allow few solver steps. FrameFlow used five times fewer steps than the diffusion model it was adapted from [@yim2023fast].

**Models with explicit rotations.** A backbone can be described by one rigid frame per residue: a position and a rotation. FrameDiff diffuses these frames on SE(3), the group of rotations and translations of three-dimensional space, so that the model does not depend on how a protein is oriented [@yim2023se3]. Riemannian flow matching carries the straight-line recipe over to curved spaces such as the rotation group [@chen2023flow]. FrameFlow and FoldFlow apply it to frames [@yim2023fast; @bose2023se3stochastic]. MultiFlow adds a discrete flow over the twenty amino-acid types, a continuous-time Markov chain, and generates sequence and backbone together; it leaves side chains out [@campbell2024generative]. FoldFlow-2 conditions on sequence through a frozen protein language model and reports a scaffolding task around the CDR loops of VHH nanobodies [@huguet2024sequenceaugmented].

Proteina takes the opposite route. It models C-alpha positions only and uses a transformer with no built-in rotation symmetry. Symmetry is taught by centring each protein and rotating it at random during training. The network keeps a table of features for every residue pair, the pair representation, which biases attention. Triangle layers that update this table are optional. Proteina trains models of 200 M and 400 M parameters on up to 20,874,485 predicted structures [@geffner2025proteina].

**Latent models.** A latent model runs the generative process in the compressed space of an autoencoder, as latent diffusion does for images [@rombach2021highresolution]. For all-atom proteins the compression answers two difficulties. The number of atoms per residue depends on the residue type, so an atom array that follows the sequence has no fixed shape. The sequence is also categorical, while the flow above acts on continuous variables. A fixed-width continuous latent per residue removes both [@geffner2025laproteina]. PLAID runs diffusion in a shared sequence-structure latent space taken from a pretrained predictor. Its diffusion model is trained on sequences only, so it can use far more data than structure databases hold [@lu2024controllable]. LSD generates a coarse latent that decodes to a contact map, then diffuses coordinates conditioned on that map [@yim2025hierarchical]. La-Proteina differs from both: it moves an explicit C-alpha trace and a residue latent together in one flow.

**La-Proteina.** La-Proteina keeps the C-alpha coordinates $x\in\mathbb R^{n_e\times 3}$ explicit and gives each residue a latent $z\in\mathbb R^{n_e\times 8}$ of eight continuous numbers, for $n_e$ transported residues. Together they form 11 numbers per residue. A variational autoencoder learns the latent. Its encoder reads the sequence and all atoms. Its decoder reads $x$ and $z$ and returns residue-type probabilities and Atom37 coordinates, the 37 atom slots per residue, of which the decoded residue type selects the valid ones [@geffner2025laproteina].

A denoiser then learns a flow over $(x,z)$ with the autoencoder frozen. Each block has its own interpolation time, $t_x$ and $t_z$, drawn independently, and its own velocity head. Both heads see both times. Subscript 0 marks noise and subscript 1 data:

$$
x_{t_x}=(1-t_x)\,x_0+t_x\,x_1,\qquad
z_{t_z}=(1-t_z)\,z_0+t_z\,z_1,
$$

$$
\mathcal L=\mathbb E\Bigl[\bigl\|v^x_\theta-(x_1-x_0)\bigr\|_2^2+\bigl\|v^z_\theta-(z_1-z_0)\bigr\|_2^2\Bigr].
$$

Each block follows its own straight line, and the loss adds the two squared errors. The Methods divide each term by the size of its block. Two clocks let sampling move the backbone ahead of the latent. In the authors' ablations on monomers, sampling the backbone faster than the latent was needed for good all-atom co-designability, and a latent that also encoded the C-alpha trace gave worse results.

The paper gives the encoder and decoder 12 transformer blocks and about 130 M parameters each, and the denoiser 14 blocks and about 160 M. The main models use no triangle layers. The training data are cluster representatives of the AlphaFold Database, about 350 thousand to 550 thousand structures of up to 512 residues. A long-chain model draws on 46,942,694 structures grouped into 4,035,594 clusters. The paper reports unconditional monomers of up to 800 residues and atomistic motif scaffolding, and no antibody data.

**Proteina-Complexa.** Proteina-Complexa extends La-Proteina to binder design [@didi2026scaling]. The target enters the denoiser as extra tokens: Atom37 coordinates, residue identity and a flag that marks the hotspot residues near which the binder should form. These tokens are joined to the binder tokens, and the pair features cover binder and target together. The autoencoder is unchanged and encodes the binder alone, so one autoencoder serves every target. Training also adds a random global translation to the binder, with a standard deviation of 0.2 nm, so that the model must learn where the binder sits relative to the target.

Training runs in stages. The autoencoder learns on predicted monomers and then on PDB chains. The denoiser learns first on predicted monomers and then on Teddymer, a set of synthetic dimers made by splitting multidomain AlphaFold Database proteins (10 M dimers in 3.5 M clusters), mixed with PDB multimers at a Teddymer to PDB ratio of 8 to 2. At generation the model samples with reduced noise and adds test-time search: best-of-N, beam search, Feynman-Kac steering and Monte Carlo tree search, scored by the confidence of a structure predictor. The paper evaluates protein targets, small-molecule targets and enzyme design by in silico criteria only and tests no binder in the laboratory. It names antibodies only as a possible modality for future work.

### Why partially latent flow matching suits antibody-antigen design {#sec_intro_gen_fit}

This is an argument from the published constructions. Five properties of the construction match the problem.

First, an antibody-antigen interface is made of side chains. Which residue sits at a CDR position, and how its side chain points, decide the contacts. A backbone-only generator leaves sequence to a second network. The partially latent state yields sequence and all-atom coordinates from one flow [@geffner2025laproteina].

Second, the state has a fixed size. Eight latent numbers plus the three C-alpha numbers give 11 numbers per residue whatever the sequence, and every number is continuous. The main generator needs no categorical flow.

Third, the C-alpha trace stays explicit. Proteina-Complexa shows how target tokens, hotspot flags and translation noise place a binder against a target, and an antigen can enter the denoiser the same way.

Fourth, the autoencoder does not depend on the antigen. In Proteina-Complexa only the denoiser sees the target, so one autoencoder serves every antigen.

Fifth, the networks avoid triangle layers. The all-atom baseline P(all-atom), which uses them, ran out of 140 GB of GPU memory beyond 500 residues [@geffner2025laproteina]. An antibody-antigen complex spans several hundred residues, so memory sets a limit.

Neither La-Proteina nor Proteina-Complexa reports an antibody or nanobody result, and neither handles IMGT numbering, framework and CDR roles or heavy-light pairing. Omniverso therefore applies a published construction to a new domain. Antibody generators built on related constructions are surveyed in the next section.

**Published training compute.** The reports state hardware, optimiser steps and batch size but no floating-point operation count for training. {{REF:tab_103_compute}} lists what each paper states.

| System and stage | Trainable parameters | Training set | Steps, GPUs, batch per GPU | Samples seen (millions) |
|---|---|---|---|---|
| FrameFlow [@yim2023fast] | 17.4 M | 3,938 SCOPe examples below 128 residues | steps n/r; 1 day on 2 A100 GPUs | n/r |
| MultiFlow [@campbell2024generative] | n/r | 18,684 PDB proteins of 60 to 384 residues | 200 epochs; 3 days on 4 A6000 | n/r |
| FoldFlow-2 [@huguet2024sequenceaugmented] | 21 M (frozen ESM2-650M excluded) | PDB plus filtered synthetic structures | 500 k steps; 4 days on 2 A100-40GB (192 GPU-hours) | n/r |
| RFdiffusion, as listed in [@huguet2024sequenceaugmented] | n/r | PDB | 25 k steps; 64 + 8 GPUs; 28 + 3 days, with RoseTTAFold initialisation | n/r |
| Proteina M_FS, 5 triangle layers [@geffner2025proteina] | 200 M | 588,318 AFDB clusters, 32 to 256 residues | 200 k × 128 × 4 | 102.4 |
| Proteina M_FS, no triangle layers | 200 M | same | 360 k × 96 × 10 | 345.6 |
| Proteina M_21M, 4 triangle layers | 400 M | 20,874,485 AFDB structures, up to 256 residues | 180 k × 128 × 4 | 92.2 |
| La-Proteina autoencoder, 3 stages [@geffner2025laproteina] | about 130 M each, encoder and decoder | AFDB clusters, up to 256, 512, 896 residues | 500 k × 16; 140 k × 32; 180 k × 32; batch n/r | n/r |
| La-Proteina denoiser, 3 models | about 160 M | AFDB clusters up to 512 residues; long-chain pool of 46,942,694 | 390 k × 48 (no triangle layers); 120 k × 96 (triangle layers); 140 k × 128 (long chains); batch n/r | n/r |
| Proteina-Complexa autoencoder, AFDB stage [@didi2026scaling] | 256 M (encoder plus decoder) | AFDB monomers, up to 256 residues | 500 k × 16 × 14 | 112.0 |
| Proteina-Complexa autoencoder, PDB stage | 256 M | 110,976 PDB chains | 40 k × 16 × 12 | 7.7 |
| Proteina-Complexa denoiser, pretraining | 159 M | AFDB monomers, up to 256 residues | 540 k × 32 × 12 | 207.4 |
| Proteina-Complexa denoiser, fine-tuning | 159 M | Teddymer plus PDB multimers, 8 to 2 | 290 k × 96 × 6 | 167.0 |

::: {custom-style="Table Caption"}
{{TAB:tab_103_compute}} Training scale stated by the papers behind the generative models in this section. Samples seen are steps × GPUs × batch per GPU, in millions, assuming one microbatch per update. The Proteina-Complexa and La-Proteina runs used A100-80GB cards; the card model of the Proteina runs is not stated. n/r, not reported in the passages read. AFDB, AlphaFold Database.
:::

The SE(3) backbone models trained in days on two to four cards, FoldFlow-2 with a language model pretrained elsewhere. The denoiser of Proteina-Complexa trained in two stages on 32 and then 96 A100-80GB cards and saw 374.4 M samples in total. Test-time search adds inference budgets: Proteina-Complexa uses 16 and 32 GPU-hours per target in its scaling tests and up to 1,100 GPU-hours in one case study. The RFdiffusion row gives the figure listed by the FoldFlow-2 authors.

The base model of this work has 255,873,676 autoencoder parameters and 153,102,091 denoiser parameters ({{SEC:sec_model_arch}}). Its budget rule is given in {{SEC:sec_training}}. A sample count measures data seen, and compute also depends on sample length, so the comparison marks scale only.
