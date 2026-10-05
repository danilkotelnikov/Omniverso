Published as a conference paper at ICLR 2026 

# SCALING ATOMISTIC PROTEIN BINDER DESIGN WITH GENERATIVE PRETRAINING AND TEST-TIME COMPUTE 

**Kieran Didi[1,2,*] Zuobai Zhang[1,3,4,*] Guoqing Zhou[1,*] Danny Reidenbach[1,*] Zhonglin Cao[1,*] Sooyoung Cha[8,9,*] Tomas Geffner[1] Christian Dallago[1] Jian Tang[3,5,6] Michael M. Bronstein[2,7] Martin Steinegger[8,9,10,11] Emine Kucukbenli[1,]**[♢] **Arash Vahdat[1,]**[♢] **Karsten Kreis[1,†]** 

1NVIDIA 2University of Oxford 3Mila - Qu´ebec AI Institute 4Universit´e de Montr´eal 5HEC Montr´eal 6CIFAR AI Chair 7AITHYRA 8School of Biological Sciences, Seoul National University 9Interdisciplinary Program in Bioinformatics, Seoul National University 10Institute of Molecular Biology and Genetics, Seoul National University 11Artificial Intelligence Institute, Seoul National University 

_Project page:_ https://research.nvidia.com/labs/genair/proteina-complexa/ 

## ABSTRACT 

Protein interaction modeling is central to protein design, which has been transformed by machine learning with applications in drug discovery and beyond. In this landscape, structure-based de novo binder design is cast as either conditional generative modeling or sequence optimization via structure predictors (“hallucination”). We argue that this is a false dichotomy and propose _Prote´ına-Complexa_ , a novel fully atomistic binder generation method unifying both paradigms. We extend recent flow-based latent protein generation architectures and leverage the domaindomain interactions of monomeric computationally predicted protein structures to construct _Teddymer_ , a new large-scale dataset of synthetic binder-target pairs for pretraining. Combined with high-quality experimental multimers, this enables training a strong base model. We then perform inference-time optimization with this generative prior, unifying the strengths of previously distinct generative and hallucination methods. Prote´ına-Complexa sets a new state of the art in computational binder design benchmarks: it delivers markedly higher in-silico success rates than existing generative approaches, and our novel test-time optimization strategies greatly outperform previous hallucination methods under normalized compute budgets. We also demonstrate interface hydrogen bond optimization, fold class-guided binder generation, and extensions to small molecule targets and enzyme design tasks, again surpassing prior methods. Code, models and new data will be publicly released. 

## 1 INTRODUCTION 

Designing binding proteins is a central challenge in computational biology. As protein interactions are mediated by structure, most binder design methods adopt a structure-centric view. Advances in machine learning for protein structure prediction (Jumper et al., 2021; Abramson et al., 2024) and structure generation (Watson et al., 2023; Ingraham et al., 2023) now enable increasingly accurate de novo binder design in silico (Bennett et al., 2023). Modern AI-based approaches fall into two classes: _generative methods_ , such as RFDiffusion (Watson et al., 2023), treat binder design as conditional generation, training on binder-target complex structures and producing new candidates for unseen targets; _hallucination methods_ , exemplified by BindCraft (Pacesa et al., 2025), use the confidence and alignment scores of structure predictors to assess interfaces and optimize binder sequences via gradient feedback. 

This dichotomy contrasts with large generation systems in language and image modeling, where a pretrained base model is combined with adaptive inference-time compute scaling and reasoning in a single framework (Wei et al., 2022; Snell et al., 2025; Ma et al., 2025). By analogy, current binder design methods resemble either pure training-time optimization (generative) or pure inference-time optimization without generative prior (hallucination). Inspired by inference-time scaling in language and vision, we argue this split is false and introduce _Prote´ına-Complexa_ (hereafter Complexa), to our knowl- 

> *Core contributor. ♢Equal advising. †Project lead. 

1 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 134] intentionally omitted <==**

Figure 1: _(Top)_ **Prote´ına-Complexa’s** target-conditioned generation process. _(Bottom)_ Scaling test-time compute, we use Complexa’s generative prior for more efficient optimization than previous hallucination methods (Sec. 3.4). We depict beam search, which steers stochastic generation toward high-quality binders, guided by structure prediction models’ interface scores or hydrogen bond energies. Intermediate candidate states (blue) are scored via rollouts (blue, dotted), promising candidates are kept, and new trajectories are launched (orange). 

edge the first binder design framework that unifies a strong flow-based base generative model with flexible inference-time optimization utilizing the generative prior, combining the strengths of both. 

Training an expressive generator for atomistic binder design requires large binder-target datasets, yet experimentally resolved multimers in the Protein Data Bank (PDB) are limited. To overcome this, we exploit domain-domain interactions from predicted monomer structures in the AlphaFold Database (AFDB). Using structural domain annotations from The Encyclopedia of Domains (TED) (Lau et al., 2024b), we partition proteins into domains and assemble artificial protein dimers. After clustering and filtering, we obtain _Teddymer_ , a new large-scale dataset of synthetic binder-target complexes. 

To train on this data, Complexa builds on La-Prote´ına (Geffner et al., 2026), which combines a scalable partially latent protein representation with flow matching (Lipman et al., 2023) and efficient transformer neural networks for accurate fully atomistic protein generation. We extend La-Prote´ına’s architecture to binder design through a novel latent target conditioning mechanism. Inspired by pretraining and post-training alignment strategies from language and image generation, we adopt a staged training scheme on diverse monomers, Teddymer, and experimental multimer structures. 

Next, we enhance performance by scaling inference-time compute. We adapt diffusion- and flowbased test-time scaling algorithms to binder design, including best-of-N sampling, beam search, Feynman–Kac steering, and Monte Carlo Tree Search (Fernandes et al., 2025; Ramesh & Mardani, 2025; Yoon et al., 2025; Singhal et al., 2025). Using interface confidence scores from structure predictors as rewards, we steer the base model to high-quality in-silico binders (Fig. 1). This unifies hallucination and generative modeling by efficiently searching within the generative prior. We also show that BindCraft-style hallucination can be accelerated by initializing from a generative model sample. In contrast to prior methods, Complexa does not require sequence re-design from backbone structures. 

We comprehensively evaluate Complexa on binder design tasks for protein as well as small molecule targets. Our base model outperforms all prior generative models on established in-silico binding success metrics, and when compared to hallucination methods we achieve higher success rates under normalized compute budgets, confirming Complexa’s state-of-the-art performance. Since strong binding between proteins and targets is often facilitated through hydrogen bonds, we also analyze and show how we can explicitly optimize interface hydrogen bonding, proving the flexibility of our framework. Moreover, we qualitatively demonstrate how fold class conditioning allows us to enhance binder diversity in a controllable manner—previous methods often produce primarily alpha helical outputs. A key task in computational biology is enzyme design, and we also test Complexa on a recent enzyme design benchmark (Ahern et al., 2025), where we again outperform prior work by a large margin. Ablation studies on modeling decisions and the Teddymer data provide further insights. 

Modern generative AI systems scale both data and compute; the former during training, the latter during inference. To our knowledge, Complexa is the first structure-based protein design method to follow this paradigm, bridging the false divide between generative vs. hallucination approaches. We hope to enable efficient in-silico protein generation and design of binders for previously inaccessible targets. 

**Key Contributions:** _(a)_ We propose to combine previously distinct generative and hallucination methods—a novelty in the field of protein design. _(b)_ We introduce Teddymer, a new large-scale synthetic dataset of protein dimers derived from domain-domain interactions. _(c)_ We present Complexa, which extends La-Prote´ına to binder design, utilizes Teddymer, and implements efficient inference- 

2 

Published as a conference paper at ICLR 2026 

**==> picture [392 x 113] intentionally omitted <==**

Figure 2: **Binders** generated by Complexa, passing in-silico success criteria (more visualizations in Sec. K). _(a)_ TNF- _α_ three-chain target. _(b)_ Claudin-1 target, red interface hydrogen bonds. _(c)_ OQO small molecule target. 

time optimization accelerated by the generative prior. _(d)_ We achieve state-of-the-art in-silico success rates for both protein and small molecule targets as well as in an enzyme design benchmark without the necessity for sequence re-design. _(e)_ We further optimize and analyze interface hydrogen bonding, carry out ablation studies, and showcase fold class guidance for binder diversity. _(f)_ We will publicly release source code, model weights and the Teddymer dataset to benefit the community. 

## 2 BACKGROUND AND RELATED WORK 

**Flow Matching and La-Prote´ına.** Complexa builds on top of La-Prote´ına (Geffner et al., 2026), whose core generation framework is flow-matching (Lipman et al., 2023; Albergo & Vanden-Eijnden, 2023), which models a probability path _pt_ ( **x** _t_ ) transforming tractable noise _pt_ =0 into data _pt_ =1 via an ordinary differential equation (ODE) _d_ **x** _t_ = **v** _[θ]_ ( **x** _t, t_ ) _dt_ defined by a learnable vector field **v** _[θ]_ . Training uses conditional flow matching (CFM), where conditional paths _pt_ ( **x** _t|_ **x** 1) make the target vector field **u** _t_ ( **x** _t|_ **x** 1) tractable for simple _p_ 0. The network is trained by regressing **v** _[θ]_ against **u** _t_ ( **x** _t|_ **x** 1), yielding in expectation the same gradients as regression on the intractable marginal field **u** _t_ ( **x** _t_ ). La-Prote´ına adopts the rectified flow formulation (Liu et al., 2023; Lipman et al., 2023; Geffner et al., 2025) with a linear interpolant **x** _t_ = _t_ **x** 1 + (1 _− t_ ) **x** 0 and target **x** 1 _−_ **x** 0 to model fully atomistic proteins using a _partially latent flow matching_ framework. Specifically, it performs joint flow matching over residues’ alpha carbon coordinates **x** _[C][α]_ and per-residue continuous latent variables **z** that encode amino acid identities **s** and the residues’ remaining atom coordinates **x** _[¬][C][α]_ . This partially latent representation emerges from La-Prote´ına’s variational autoencoder (VAE) framework with encoder _E_ ( **x** _[C][α] ,_ **x** _[¬][C][α] ,_ **s** ) and decoder _D_ ( **x** _[C][α] ,_ **z** ), corresponding to approximate posterior and conditional likelihood in the VAE formalism, respectively. La-Prote´ına’s decoder outputs atom coordinates in an Atom37 protein representation. See La-Prote´ına details in Sec. B. 

Geffner et al. (2026) introduces partially latent flow matching, shows high-quality fully atomistic monomer generation, analyzes biophysical validity and performs motif scaffolding. In contrast, our work is entirely focused on protein binder design and is therefore fully orthogonal and complementary. 

**Generation vs. Hallucination.** Structure-based protein binder design with deep learning has traditionally followed two distinct routes: _Generative methods_ train generative models, often flow or diffusion models (Ho et al., 2020; Song et al., 2021), on binder-target complexes and produce new binders conditioning on unseen targets. This was first shown for protein targets by the seminal RFDiffusion (Watson et al., 2023). RFDiffusion-AllAtom (Krishna et al., 2024) extended this to diverse target modalities. While these models generate backbone structures only, Protpardelle (Chu et al., 2024; Lu et al., 2025) and APM (Chen et al., 2025) enable fully atomistic binder generation. The _hallucination_ approach to binder design corresponds to directly optimizing binder amino acid sequences towards high confidence and alignment scores under structure prediction models without training any generators. The term was coined by Anishchenko et al. (2021), and recently BindCraft (Pacesa et al., 2025), building on Goverde et al. (2023), scaled the approach via gradient-based optimization, using AlphaFold2 (Jumper et al., 2021). BoltzDesign (Cho et al., 2025) uses Boltz-1 (Wohlwend et al., 2025) and extends to small molecules, DNA and other targets. These methods rely on complex and ad-hoc modifications and relaxations of the sequence representation to obtain gradients. AlphaDesign (Jendrusch et al., 2025) does not use gradients, leveraging genetic algorithms instead. BAGEL (Lala et al.´ , 2025) focuses on applications such as peptide design and intrinsically disordered targets. Many approaches, both generative and hallucination-based, apply inverse-folding methods ProteinMPNN (Dauparas et al., 2022) or LigandMPNN (Dauparas et al., 2025) to generated binder backbones for sequence re-design. Other binder design methods include PXDesign (Team et al., 2025c), LatentX (Team et al., 2025b), Chai-2 (Team et al., 2025a) and AlphaProteo (Zambaldi et al., 2024); these are proprietary models without available source code or model weights and in the last three cases lack methodological details. 

3 

Published as a conference paper at ICLR 2026 

## 3 PROTE´INA-COMPLEXA 

**Overview.** Our Complexa binder design framework consists of several key components: _(a)_ To train Complexa’s generative model to high performance, we first derive a new large-scale dataset of synthetic protein dimers, Teddymer. This is described in Sec. 3.1. _(b)_ Complexa’s base generative model builds on top of La-Prote´ına and conditions La-Prote´ına’s partially latent flow matching component on the binder target without the need for adapting La-Prote´ına’s autoencoder. This novel latent target conditioning mechanism as well as adjusted training objectives and strategies are presented in Sec. 3.2. _(c)_ We discuss in-silico success metrics, including interface hydrogen bonds, in Sec. 3.3. _(d)_ To enhance performance during inference and unify generation-based and optimization-based modeling, we adapt test-time compute scaling methods from the diffusion literature to Complexa—a first in the area of structure-based binder design to the best of our knowledge (see Sec. 3.4). To this end, rewards to guide the generation are derived from the previously discussed success criteria. 

## 3.1 TEDDYMER: BINDER-TARGET DATA FROM INTERACTING PROTEIN DOMAINS 

Training an expressive base generative model for binder design requires paired binder-target multimer data; however, such data is limited primarily to experimental structures in the protein data bank (PDB) (Berman et al., 2000). Meanwhile, the AlphaFold database (AFDB) (Varadi et al., 2021) provides a large set of computationally predicted monomers, but no similar repository of synthetic multimers exists. However, most AFDB monomers are multi-domain proteins, and recently Lau et al. (2024b) released The Encyclopedia of Domains (TED) of structural domain assignments for the AFDB (Lau et al., 2024a). Inspired by prior work (Sen & Madhusudhan, 2022), we argue that the biophysical interactions between structural domains of AFDB monomers are qualitatively similar to the interactions between chains in multimeric structures (see Fig. 3). Hence, we propose to split the AFDB multi-domain monomers into their individual domains and treat the resulting multimer structures as binder-target training data for Complexa. We start from AFDB50, a smaller, clustered version of the AFDB, and select the subset of structures with TED domain annotations, corresponding to 47M samples. We then split these structures into multimers, treating each domain as a separate chain. Next, we Figure 3: **Teddymer dimers** resemble realisextract dimers from those multimers, filtering for tic binder-target structures, including interface spatial proximity of the dimer chains, and we use only hydrogen bonding (zoom-in). Also see Sec. C. C.. structures with complete CAT annotations (Dawson 

Figure 3: **Teddymer dimers** resemble realistic binder-target structures, including interface hydrogen bonding (zoom-in). Also see Sec. C. C.. 

et al., 2016). This results in 10M dimers. Finally, we cluster the data to reduce redundancy, resulting in 3.5M clusters. We name this database of TED-based dimers _Teddymer_ . Please see Sec. C for data processing details and extended analyses comparing Teddymer interfaces with PDB multimers. 

Teddymer is substantially larger than the PDB, which consists of _≈_ 225k entries and requires further filtering to extract high-quality dimers suitable for training. As we show, our large-scale Teddymer provides a valuable additional resource for training at scale. In practice, we use four datasets in our experiments: ( _a_ ) Foldseek AFDB monomer cluster representatives (van Kempen et al., 2024; Barrio-Hernandez et al., 2023), also used in previous work on protein generation (Geffner et al., 2025; Lin et al., 

**==> picture [214 x 103] intentionally omitted <==**

Figure 4: Filtered **training datasets** used by Complexa. 

2024). ( _b_ ) Teddymer dimer cluster representatives, filtered with interface pLDDT _>_ 70, ipAE _<_ 10, interface length _>_ 10. ( _c_ ) Protein multimers filtered from PDB. ( _d_ ) Filtered PLINDER protein-ligand dataset (Durairaj et al., 2024). See Sec. D for data processing details and Fig. 4 for dataset sizes. 

4 

Published as a conference paper at ICLR 2026 

## 3.2 COMPLEXA’S BASE GENERATIVE MODEL 

We build on top of La-Prote´ına (Geffner et al., 2026) for two reasons: On the one hand, La-Prote´ına offers state-of-the-art accurate fully atomistic protein generation capabilities, necessary to produce precise atomistic binder-target interfaces. On the other hand, the framework is scalable and efficient, relying on fast transformer networks (Geffner et al., 2025) without slow triangular multiplicative or attention layers (Jumper et al., 2021). This is critical as binder design often involves in-silico generation of many candidates, especially when scaling compute during inference. Complexa introduces a series of adaptations to extend the La-Prote´ına framework to binder design, described below. 

**Target- and Hotspot-Conditioning.** We modify La-Prote´ına to generate partially latent representations of binder proteins only. Thus, only the partially latent flow matching model conditions on the target, while the autoencoder simply encodes and decodes monomeric binders. To represent the target, we use the Atom37 scheme: each residue is assigned up to 37 three-dimensional atomic coordinates, determined by its amino acid type. These residue-wise Atom37 features are combined with amino acid identity features and binary hotspot tokens that mark interface residues near which the binder should be generated. During training, we extract hotspots from interface residues of binder-target training pairs; during inference, hotspots are typically known (for all benchmarks and in most applications; otherwise, preprocessing could include hotspot identification). The resulting target-conditioning features, denoted as **c**[target] , are linearly embedded and concatenated in the token dimension to La-Prote´ına’s sequence of alpha carbon coordinates **x** _[C][α]_ and latent variables **z** that encode the binder. This extended sequence of noisy binder embeddings and clean target embeddings is then jointly processed by the transformer denoiser network of the partially latent flow model, which applies pair-biased attention (Geffner et al., 2025; Jumper et al., 2021). Pair representations are formed jointly over the extended sequence representation of binder and target. Our novel latent target conditioning mechanism is illustrated in Fig. 5 (note that a related architecture, but without the pair representation, was used by Geffner et al. (2026) for motif scaffolding tasks). 

For small molecule targets, we featurize at the atomic level, using atom type, 

Figure 5: Complexa’s **latent target conditioning** . When training the conditional denoiser, the encoder and decoder are frozen. 

atom name, 3D atom coordinates, charge, and graph Laplacian positional encodings as sequence features. These are embedded and concatenated to the binder embeddings as before. Pair features are derived both from bond order and bond masks within the small molecule, and from distances between target atoms and binder residues’ backbone atoms. Further architectural details in Sec. G. 

**Objective with Translation Noise.** Using our latent target conditioning architecture, the partially latent flow model’s training objective of Complexa’s extended La-Prote´ına component is 

**==> picture [373 x 48] intentionally omitted <==**

where **x** and **c**[target] denote binder and target drawn from the training data distribution _p_[data] , _E_ ( **x** ) is the monomer encoder applied to the binder **x** , and _tx_ and _tz_ are the interpolation times of alpha carbon coordinates and latents, respectively, drawn following Geffner et al. (2026) (the model uses separate schedules for _tx_ and _tz_ both during training and inference). Moreover, we have **x** _[C] tx[α]_[=] _[ t][x]_ **[x]** _[C][α]_[ + (1] _[ −] tx_ )( **x** _[C]_ 0 _[α]_[+] _[⃗d]_ **[ 1]** _[N]_[)][,] **[ z]** _[t] z_[=] _[ t][z][E]_[(] **[x]**[)+(1] _[−][t][z]_[)] **[z]**[0][,] _[ p][C]_ 0 _[α]_ = _N_ ( **x** _[C]_ 0 _[α][|]_ **[0]** _[,]_ _**[ I]**_[)][, and] _[ p]_ 0 **[z]**[=] _[ N]_[(] **[z]**[0] _[|]_ **[0]** _[,]_ _**[ I]**_[)][. In contrast] 

5 

Published as a conference paper at ICLR 2026 

to Geffner et al. (2026), we additionally perturb the binder’s _N_ alpha carbon coordinates with a random global translation _d[⃗] ∼ p[⃗d]_ 0[=] _[ N]_[(] _[⃗d][|][⃗]_[0] _[, c]_[2] _d[I][xyz]_[)][ in] _[ x, y, z]_[ dimensions, broadcast over the] _[ N]_[binder] residues, when applying the interpolant ( _cd_ = 0 _._ 2; units in _nm_ ). This explicit _translation noise_ forces the model to reason over global positioning of the binder. This is irrelevant in monomer generation, but critical when the model needs to accurately position the binder at the interface. We can also view this from a Fourier perspective: Regular flow and diffusion models generate the lowest data frequencies at the beginning of the generative process without further refinement (Falck et al., 2025). Global translation corresponds to the lowest frequency mode, and our translation noise forces the model to refine positioning throughout generation (a related technique was used by Ahern et al. (2025)). 

**Stagewise Training.** Inspired by the training strategies of large-scale generative AI systems, we adopt a multi-stage training pipeline. First, the autoencoder of Complexa’s La-Prote´ına component is trained on AFDB monomers and then fine-tuned on PDB structures, as synthetic AFDB structures alone are overly idealized, being generated by a folding model. Next, we also pretrain the partially latent flowmatching model on encoded AFDB Foldseek cluster representative monomers, enabling it to acquire general protein structure generation capabilities. Only afterwards we train on binder target pairs: for protein binders, using Teddymer and PDB multimers; for small molecule binders, using PLINDER and AFDB monomers via LoRA (Hu et al., 2022). In the latter case, we use LoRA to avoid overfitting considering the small size of PLINDER. Full architecture, training, and sampling details in Sec. G. 

**Complexa Design Considerations.** A key advantage of our model design is that the same autoencoder can be used regardless of the target type, as the autoencoder only needs to model monomeric chains— the de novo binders in our case. In fact, we employ the same autoencoder in all models, simplifying the framework. Our design parallels modern generation frameworks in vision, which are typically latent diffusion or flow models where only the latent generator, not the autoencoder, is conditioned on text or other signals (Rombach et al., 2022; Blattmann et al., 2023; Esser et al., 2024; Brooks et al., 2024), and where inference-time optimization of latent generation can likewise be applied (Fernandes et al., 2025; Singhal et al., 2025). Combined with our streamlined, fully transformer-based networks, this makes Complexa not only a modern, but also a fast and highly efficient binder design framework. 

## 3.3 IN-SILICO SUCCESS METRICS AND INTERFACE HYDROGEN BONDS 

**Protein Structure Prediction Scores.** Interface confidence and alignment scores from structure prediction models correlate with wet-lab success when evaluated on designed binder–target pairs (Overath et al., 2025). Consequently, such scores have become standard in-silico metrics for assessing binder quality. _Protein targets:_ Following Zambaldi et al. (2024), we use AlphaFold2-Multimer (Evans et al., 2022), implemented through ColabDesign (Ovchinnikov et al., 2025). A generated binder sequence **s** is considered successful if, together with the target sequence and structure (omitted), it satisfies _f_ pLDDT( **s** ) _>_ 90, _f_ ipAE( **s** ) _<_ 7 _._ 0, and _f_ Binder-RMSD( **s** ) _<_ 1 _._ 5A[˚] . _Small molecule targets:_ Following Cho et al. (2025), we use an AlphaFold3-like model, specifically RosettaFold-3 (RF3) (Corley et al., 2025), and define success by _f_ min-ipAE( **s** ) _<_ 2, _f_ Binder-RMSD( **s** ) _<_ 2A[˚] and _f_ Ligand-RMSD( **s** ) _<_ 5A[˚] . We generally directly evaluate Complexa’s generated sequences (co-generated with atomistic binder structures), in contrast to prior works which usually re-design the sequence with ProteinMPNN or LigandMPNN from backbones—this is not necessary in Complexa. 

**==> picture [123 x 174] intentionally omitted <==**

Figure 6: **Fold class-conditional binder generation.** Samples pass success criteria. IFNAR2 target. 

Importantly, structure prediction model confidence and alignment scores can also be used as rewards when searching for strong binders during inference. In particular, we use _f_ ipAE as reward (see Sec. 3.4). 

**Interface Hydrogen Bonding** is central in mediating strong protein-target interactions and its modeling can play a key role in protein structure prediction and design (O’Meara et al., 2015; Herschlag & Pinney, 2018). Therefore, we also explore optimizing interface hydrogen bond energies _f_ H-Bond( **s** ) of re-folded structures of our generated binder sequences **s** (again, we also use the target to fold and evaluate energies, but omit this for brevity). To calculate hydrogen bond energies, we follow Rosetta (Alford et al., 2017), implemented via Tmol (Leaver-Fay et al., 2025), and we use HBPlus (McDonald & Thornton, 1994) to detect hydrogen bonds in generated structures. See Sec. F for details on metrics. 

6 

Published as a conference paper at ICLR 2026 

## 3.4 INFERENCE-TIME OPTIMIZATION 

Prior hallucination methods can be seen as pure inference-time optimization _without_ use of a generative model. To _combine_ Complexa’s flow-based generative component with inference-time optimization, we adapt test-time scaling methods from the diffusion literature. We generally sample our partially latent flow model stochastically with reduced noise injection (see Geffner et al. (2026)). 

**Best-of-N Sampling** is the simplest version of test-time compute scaling: Given an increasing compute budget, we grow the number of generated samples _N_ and select all binders with _f_ ipAE( **s** ) _<_ 7 _._ 0. 

**Beam Search** (visualization in Fig. 1). We maintain a set of _N_ (beam width) denoising trajectories _Btx,tz_ = _{_ ( **x** _[C] tx[α][,]_ **[ z]** _[t] z_[)] _[}][i] i_[=] =1 _[N]_[, the “beam”.][From each beam element] _[ i]_[, we initiate] _[ L]_[ (branching factor)] new stochastic denoising trajectories that we run for _K_ denoising steps to obtain a total of _N ×L_ new candidate states _Ctx_ +∆ _tKx[,t][z]_[+∆] _[t][K] z_[=] _[ {]_[(] **[x]** _t[C] x[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] _[i][}] i[i]_ =1[=] _[NL]_ . We now stochastically simulate all candidates _i_ towards clean partially latent states, decode, fold the resulting sequences, and calculate the candidates’ rewards _R_ (( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] _[i]_[)][, for instance using] _[ f]_[ipAE][ or] _[ f]_[H-Bond][.][We can now] select the top- _N_ candidates to form the updated beam after _K_ steps, which can be formalized as 

**==> picture [324 x 23] intentionally omitted <==**

This procedure is continued until we obtain fully denoised samples. In contrast to prior work (Fernandes et al., 2025; Ramesh & Mardani, 2025), we do not use Tweedie’s formula to estimate the reward of average one-shot denoising predictions and instead iteratively roll out all candidate states. While this leads to stochastic rewards, the resulting samples on which decoder and structure predictor operate are clean—this is necessary, because our structure prediction-based rewards are only reliable on realistic sequences. Due to the efficiency of Complexa’s generator, rolling out full generation trajectories is computationally inexpensive, and we perform this search only every _K_ steps. 

**Feynman–Kac Steering** (FKS) (Singhal et al., 2025) is related to beam search, but instead of top- _N_ uses importance sampling to sample the tilted distribution _p[ϕ]_ ( **x** _[C][α] ,_ **z** )exp _{βR_ ( **x** _[C][α] ,_ **z** ) _}_ , where _p[ϕ]_ denotes the model distribution and _β_ is an inverse temperature scaling (we omit indicating **c**[target] ). Specifically, we sub-sample _N_ new states from the _N ×L_ candidates _Ctx_ +∆ _tKx[,t][z]_[+∆] _[t][K] z_[with probability] 

**==> picture [323 x 16] intentionally omitted <==**

**Monte Carlo Tree Search** (MCTS) (Yoon et al., 2025; Ramesh & Mardani, 2025) treats the iterative generation process of flow and diffusion models as a tree, where different paths in the tree correspond to different stochastic denoising trajectories, and MCTS then searches within that tree. The method explores many possible denoising paths and then chooses the best next state along the tree. It is critical to balance exploration and exploitation when traversing the denoising tree (via parameter _C_ in Eq. (4)) and child states ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] _[i]_[are chosen according to the index selection criterion] 

**==> picture [348 x 52] intentionally omitted <==**

where ( **x** _[C] tx[α][,]_ **[ z]** _[t] z_[)] _[i]_[denotes the parent of][ (] **[x]** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] _[i]_[ and] _[ V]_[ (] _[·]_[)][ counts how often a (noisy)] partially latent state has already been visited during previous searches. Further technical innovations are necessary to meaningfully apply MCTS in our flow’s continuous state/action space; see Sec. H. 

**Generate and Hallucinate** (G&H). The above approaches integrate search directly into the model’s generative denoising process. We can also take a simpler approach to combine generative with hallucination methods: We propose to initialize a binder candidate with our generative model, and then refine its sequence through an established hallucination method, for which we choose the BindCraft framework (Pacesa et al., 2025). BindCraft uses several stages of optimization that partially rely on ad-hoc sequence relaxations to enable backpropagation through discrete sequences (in contrast to our Best-ofN, Beam Search, FKS, and MCTS variants, which are all principled and stable search algorithms). We study different optimization stages when combining BindCraft with generative model initialization. 

7 

Published as a conference paper at ICLR 2026 

Table 2: **Complexa’s generative performance for protein targets** without optimization vs. baselines. _Self_ denotes model sequence evaluation, _MPNN_ full backbone-based re-design, and _MPNN-FI_ the same with fixed interface amino acids. Note that RFDiffusion and Protpardelle only generate backbones and not their own sequences. Complete results in Sec. I. If methods tie on unique and absolute successes, we do not count this, see Sec. F. 

|Model|# Unique Successes_↑_|# Times Best Method_↑_<br>Time [s]_↓_<br>Novelty_↓_|
|---|---|---|
||Self<br>MPNN-FI<br>MPNN|Self<br>MPNN-FI<br>MPNN|
|RFDiffusion (Watson et al.,2023)|–<br>–<br>4.68|–<br>–<br>3<br>70.8<br>0.87|
|Protpardelle-1c (Lu et al.,2025)|–<br>–<br>0.73|–<br>–<br>0<br>**8.13**<br>**0.77**|
|APM (Chen et al.,2025)|0.31<br>1.52<br>3.15|1<br>0<br>1<br>73.1<br>0.86|
|Complexa_(ours)_|**9.10**<br>**13.6**<br>**14.4**|**14**<br>**14**<br>**14**<br>15.6<br>0.80|



To our knowledge, we are the first to systematically explore test-time scaling for protein design with generative models and search and optimization algorithms. Details & algorithms in Sec. H. 

|Table 1:<br>**Complexa’s generative performance for small**<br>**molecule targets**without optimization. RFDiffusion-AllAtom uses<br>LigandMPNN, we evaluate sequences produced by Complexa.<br>Model<br># Unique Successes_↑_<br>Times [s]_↓_<br>Novelty_↓_<br>SAM<br>OQO<br>FAD<br>IAI<br>RFDiffusion-AllAtom<br>2<br>3<br>5<br>8<br>87.4<br>0.72<br>Complexa_(ours)_<br>**10**<br>**6**<br>**17**<br>**19**<br>**13.5**<br>**0.71**<br>4<br>EXPERIMENTS<br>We train two Complexa generative<br>base models, one for protein targets,<br>one for small molecule targets, using<br>the stagewise training protocol and<br>latent target conditioning mechanism<br>(Sec. 3.2). Training and model de-<br>tails provided in Sec.G, selected test targets in Sec.E. Generated binders shown in Fig.2and Sec.K.|Table 1:<br>**Complexa’s generative performance for small**<br>**molecule targets**without optimization. RFDiffusion-AllAtom uses<br>LigandMPNN, we evaluate sequences produced by Complexa.|Table 1:<br>**Complexa’s generative performance for small**<br>**molecule targets**without optimization. RFDiffusion-AllAtom uses<br>LigandMPNN, we evaluate sequences produced by Complexa.|
|---|---|---|
||Model|# Unique Successes_↑_<br>Times [s]_↓_<br>Novelty_↓_<br>SAM<br>OQO<br>FAD<br>IAI|
||||
||RFDiffusion-AllAtom|2<br>3<br>5<br>8<br>87.4<br>0.72|
||Complexa_(ours)_|**10**<br>**6**<br>**17**<br>**19**<br>**13.5**<br>**0.71**|



## 4.1 GENERATIVE BASE MODEL BENCHMARKING 

**Protein Targets.** We first evaluate Complexa’s generative model without test-time optimization and compare to publicly available generative methods that similarly do not rely on hallucination: RFDiffusion, Protpardelle-1c, and APM. For each method and target, we generate 200 binders from 40 to 250 residues. As prior approaches often collapse into producing the same binder repeatedly, we report the average number of _unique_ successes, that is, we calculate success following Sec. 3.3, cluster successful samples, and count the clusters. We also report novelty against PDB, per-sample generation time, and the frequency with which each method achieves the best score across targets. In addition, we evaluate both self-generated model sequences and backbone-based re-design with ProteinMPNN, with and without preserving interface residues. Results in Tab. 2. Complexa significantly outperforms the baselines, producing more unique successful binders across all settings and winning on most targets. Its sampling time is substantially faster than RFDiffusion and APM, while also yielding more novel binders. Protpardelle is somewhat faster and favors novelty, but its success rates are poor. Importantly, while MPNN-based re-design can improve outcomes, even Complexa’s self-generated sequences outperform all baselines, including those relying on re-design, making such additional steps unnecessary. 

**Small Molecule Targets.** The only publicly available purely generative method for small molecule binder design is RFDiffusion-AllAtom (Krishna et al., 2024). We evaluate four molecules (SAM, OQO, FAD, IAI) following Cho et al. (2025), with results in Tab. 1, based on Complexa’s selfgenerated sequences (Sec. I for extended results). We again significantly surpass the baseline, matching novelty and achieving much faster sampling speed. Combined with the protein target benchmarks, these results underscore Complexa’s versatility and establish the state-of-the-art performance of its generative base model—without sequence re-design. Generated binders shown in Figs. 2 and 31. 

**Diverse Binders via Fold Class Guidance.** Previous protein generators often produce primarily alpha helical outputs. Recently, Geffner et al. (2025) used fold class guidance to enhance secondary structure control in monomer modeling. Here, we extend this conditioning to binder design and train a Complexa model conditioned on CAT labels (Dawson et al., 2016). Qualitative results in Figs. 6 and 32 show how we can explicitly control the model to output beta sheet or alpha helix binders. 

## 4.2 INFERENCE-TIME COMPUTE SCALING AND OPTIMIZATION 

**Protein Targets.** Next, we evaluate Complexa’s inference-time compute scaling techniques (we use only _f_ ipAE as reward, details in Sec. H) against hallucination baselines, which can be viewed as brute-force optimization. We compare to the publicly available BindCraft (Pacesa et al., 2025), BoltzDesign (Cho et al., 2025) and AlphaDesign (Jendrusch et al., 2025). As optimization can be run with varying compute and different targets imply different computational demands, we 

8 

Published as a conference paper at ICLR 2026 

**==> picture [396 x 115] intentionally omitted <==**

**----- Start of picture text -----**<br>
Best-of-NBeam Search FeynmanMonte Carlo Tree SearchKac Steering Generate and HallucinateBoltzDesign BindCraftAlphaDesign Figure 7: Scaling analysis of<br>140120 Easy Targets 25 Hard Targets inference-timeacross different optimizationtarget diffi-<br>100 20 culties. rate on 12 easy and 7 hard targetsAverage unique success<br>80 15 against test-time GPU hours.<br>60<br>10 Five inference-time optimization<br>40 5 algorithms from Sec. 3.4 are ap-<br>20 plied to Complexa and compared<br>0 0 with hallucination baselines<br>2.5 5.0 7.5 10.0 12.5 15.0 5 10 15 20 25 30<br>GPU Hours GPU Hours BoltzDesign and BindCraft.<br># Unique Successes # Unique Successes<br>**----- End of picture text -----**<br>


plot success as a function of runtime and group targets into easy and hard classes (see Sec. E). As shown in Fig. 7, for easy targets simple methods like _Best-of-N_ already outperform baselines, while on hard targets advanced searches such as _Beam Search_ , _FKS_ , and _MCTS_ are required. This aligns with intuition: brute-force sampling suffices for easy cases, but structured search is essential when sampling becomes inefficient. Across both target sets, BindCraft, BoltzDesign and AlphaDesign perform poorly under matched compute, while our approaches consistently lead (on some targets, BindCraft is ahead, but overall Complexa wins by a large margin, see Sec. I.6). Initializing BindCraft from our samples ( _G&H_ ) accelerates search on easy but not hard targets, which is expected 80 Best-of-N Beam Search (ours)(ours)Beam Search (ours)(ours)(ours)ours)) Feynman Kac Steering (ours) as the initial sample will often be poor for hard targets. Monte Carlo Tree Search (ours) Generate and Hallucinate (ours) VEGFA,Fig. 8 presentshighlightinga case studythe superioron the hardperformancetwo-chainoftargetour 60 ~~BoltzDesign~~ BindCraftAlphaDesignAlphaDesign inference-time optimization methods. Note that our 40 methods here generally use Complexa’s self-generated sequencesBindCraft and BoltzDesign, which rely on ProteinMPNNwithout requiring re-design, in contrast to 20 (note that BindCraft and BoltzDesign both achieve 0.80 novelty score, on-par with Complexa, Tab. 2). We attribute 0 5 10 15 20 25 30 Complexa’s superior performance to our direct integration GPU Hours of a strong generative prior with search, in contrast to the Figure 8: **Inference-time scaling for** hallucination baselines, which do naive optimization. **VEGFA** multi-chain target (hard). 

**==> picture [156 x 330] intentionally omitted <==**

**----- Start of picture text -----**<br>
80 Best-of-N Beam Search (ours)(ours)Beam Search (ours)(ours)(ours)ours))<br>Feynman Kac Steering (ours)<br>Monte Carlo Tree Search (ours)<br>Generate and Hallucinate (ours)<br>60 BoltzDesign<br>BindCraftAlphaDesignAlphaDesign<br>40<br>20<br>0<br>5 10 15 20 25 30<br>GPU Hours<br>Figure 8: Inference-time scaling for<br>VEGFA  multi-chain target (hard).<br> 9.. Again,<br> I.6..<br>Best-of-N (ours)<br>100 Beam Search (ours)<br>Feynman Kac Steering (ours)<br>Monte Carlo Tree Search (ours)<br>80 BoltzDesign<br>60<br>40<br>20<br>0<br>2.5 5.0 7.5 10.0 12.5 15.0 17.5 20.0 22.5<br>GPU Hours<br>Figure 9: Inference-time optimization<br>for small molecule targets.<br># Unique Successes<br># Unique Successes<br>**----- End of picture text -----**<br>


**Small Molecule Targets.** We compare Complexa to BoltzDesign, the only available hallucination baseline for small molecules; see averaged results over the four molecule targets in Fig. 9.. Again, Complexa’s scaling methods are far superior. Results for all individual targets can be found in Sec. I.6.. 

**Interface Hydrogen Bond Optimization.** In Tab. 3, we show results of optimizing not only with _f_ ipAE, but including an interface hydrogen bond energy reward _f_ H-Bond (cf. Sec. 3.3). Optimizing both _f_ ipAE and _f_ H-Bond can boost the average unique success rate. Importantly, including _f_ H-Bond significantly enhances the number of interface hydrogen bonds (also Fig. 11). These results highlight the generality of Complexa’s inference-time optimization framework and show that structure-based and physical energy-based rewards can be optimized, too—prior hallucination methods only considered folding model scores. This has promising future applications, for instance, when designing proteins with complex structural motif constraints. 

**TNF-** _**α**_ **, H1, IL17A** are challenging multi-chain targets (Team et al., 2025c), not part of the benchmark above. None of the publicly available baselines were able to achieve any successes on them within _<_ 32 GPU hours of optimization. To showcase Complexa’s scalability, we extended our search horizon for these targets beyond _>_ 100 GPU hours, allowing us to find 15 unique successes for TNF- _α_ , 7 for H1, and 1 for IL17A. This highlights Complexa’s ability 

Table 3: Inference-time optimization using beam search with different **combinations of folding and hydrogen bond rewards.** Details in Sec. I.6. 

||Model||# Unique<br>Successes_↑_|# H-Bonds<br>(avg.)_↑_|
|---|---|---|---|---|
||Complexa|(no reward)|77.00|5.271|
||Complexa|w/_f_ipAE|83.36|5.524|
||Complexa<br>Complexa|w/_f_H-Bond<br>w/_f_ipAE +_f_H-Bond|82.36<br>**86.26**|**7.154**<br>6.518|



to find in-silico binder candidates even for very difficult targets as well as the flexibility of our test-time optimization framework. Sec. I.4 for experiment details. Successful binders shown in Figs. 2 and 30. 

9 

Published as a conference paper at ICLR 2026 

**==> picture [317 x 127] intentionally omitted <==**

Figure 10: **Enzyme Design Benchmark.** Complexa significantly outperforms RFDiffusion2 in 38/41 AME benchmark tasks, both with re-designed and self-generated sequences. Extended results in Sec. I.9. 

## 4.3 ENZYME DESIGN 

A critical task in computational biology is enzyme design, where a protein is designed to catalyze a chemical reaction of a substrate target molecule. Recently, RFDiffusion2 (Ahern et al., 2025) introduced the Atomic Motif Enzyme (AME) benchmark, where an atomistic motif of the enzyme active site together with the substrate molecule are given, and a protein needs to be designed that reconstructs the motif and binds the substrate molecule. To tackle this task, we extended our Complexa model for small molecule targets with atomistic motif reconstruction capabilities. The AME benchmark consists of 41 tasks with varying numbers of catalytic residues that need to be reconstructed, organized in separated residue islands. A designed protein is considered successful, if the catalytic residues are reconstructed and there are no clashes with the ligand (Ahern et al., 2025). As previously, we only consider unique success. We find that Complexa significantly outperforms RFDiffusion2 on almost all tasks, both with self-generated sequences and re-designed sequences using LigandMPNN (Fig. 10). Sec. I.9 for implementation, evaluation details and extended results. 

## 4.4 ABLATION STUDIES 

In Sections I.1 and I.2, we perform ablation studies over our novel Teddymer data used for training Complexa and the translation noise (cf. Sec. 3.2). Please see Tab. 7 in the Appendix. We find that both are critical and hypothesize that without translation noise, the model cannot reason well over the binder’s positioning. In early experiments we observed poor binder placement without translation noise. Without Teddymer-based training data, performance plummets. The data is critical to learn diverse protein-protein interactions, and filtered PDB data alone is too small (cf. Fig. 4). Therefore, we attribute our strong generative performance reported in Tab. 2 in part to the Teddymer data. 

Please see our Appendix for extended results (Sec. I), additional visualization of generated binders (Sec. K), and complete training, model, architecture, algorithm, sampling, evaluation and data details. 

## 5 CONCLUSIONS 

We have introduced Prote´ına-Complexa, a fully atomistic framework for protein binder generation that bridges large-scale generative modeling with test-time compute scaling. Pretrained on Teddymer, a new dataset of synthetic dimers from AFDB domain–domain interactions, Complexa achieves state-of-the-art de novo binder design without the need for sequence re-design. Adapting test-time scaling techniques from the diffusion literature, we outperform prior hallucination methods by directly unifying generation and optimization. We also optimize interface hydrogen bonding, underscoring both the flexibility of our framework and opportunities for integrating physics- and learning-based 

**==> picture [199 x 127] intentionally omitted <==**

Figure 11: _(a)_ **Interface hydrogen bond optimization** can create binders with extended interacting regions, forming strong hydrogen bonding (red, zoom-in). _(b)_ Regular binders, even though passing success criteria, can be smaller with less interactions. Visualization shows successful binders for TrkA target. 

modeling. Future work could train a single unified model capable of targeting and generating different molecular modalities, similar to recent work on peptide, small molecule and antibody design (Kong et al., 2025). Complexa paves the way toward efficient and scalable binder design, unlocking new and challenging targets, and motivates systematic exploration of test-time scaling in AI for protein design. 

10 

Published as a conference paper at ICLR 2026 

## REPRODUCIBILITY STATEMENT 

To guarantee the reproducibility of our work, we provide complete details with respect to our novel methodology as well as training, evaluation and data processing. Moreover, we will release source code, models and the new dataset. In the following we describe each aspect in more detail. 

**Methodological Details.** We ensure that all methodological innovations are explained appropriately to enable their reimplementation. All methods are explained on a high level in the main text (Sec. 3), and details as well as complete algorithms (in particular for all inference-time optimization methods) are provided in the Appendix in Sections G and H. 

## Moreover, background on La-Prote´ına is provided in Sec. B. 

**Training Details.** Model training is discussed in Sec. 3.2 and complete training details and hyperparameters are provided in Sec. G. 

**Evaluation Details.** Evaluation is discussed throughout the main paper on a high level, while evaluation metric details are provided in Sec. F. Furthermore, Sec. G covers how we sample from our base generative model and Sec. J explains how we sampled all baselines. Algorithms for generation with our inference-time optimization framework are provided in Sec. H. The selected protein and small molecule targets are described in Sec. E. 

**Data Processing Details.** Training data and data processing details are explained in the main paper in Sec. 3.1 and in detail in Sections C and D. In that context, please note that our novel Teddymer data is based on the existing and publicly available datasets AFDB (Varadi et al., 2021) and TED (Lau et al., 2024a), and its careful processing is described in detail in Sec. C, making the process fully reproducible. 

**Code, Model, and Data Release.** Upon acceptance of the work we will publicly release source code, model weights, and the novel Teddymer dataset, under permissive licensing. 

## ETHICS STATEMENT 

Generative approaches to de novo protein binder design promise to unlock broad advances across science, technology, and society. In medicine, they could speed the discovery of vaccines, antibodies, and targeted therapeutics that address urgent health challenges such as infectious diseases and cancer. In biotechnology, they may enable more efficient and flexible enzyme engineering. Beyond applications, these models have the potential to transform basic science. For instance, by generating and testing large libraries of protein-target interactions, they offer powerful tools to probe the fundamental principles of biophysical interactions, molecular recognition and protein folding. While these tools hold enormous promise, it is equally critical to acknowledge that generative models for binder design could be misapplied in ways that pose risks. For this reason, their use demands prudent oversight and a strong emphasis on responsible deployment. 

## FUNDING ACKNOWLEDGMENTS 

M.B. is partially supported by the EPSRC Turing AI World-Leading Research Fellowship No. EP/X040062/1 and EPSRC AI Hub No. EP/Y028872/1. M.S is supported by the National Research Foundation of Korea grants (NRF) (2020M3-A9G7-103933, RS-2021- NR061659, RS2021- NR056571, RS-2024-00396026 and RS-2020-NR049543), the Novo Nordisk Foundation NNF24SA0092560 and the Creative-Pioneering Researchers Program. J.T. acknowledges funding from the Canada CIFAR AI Chair Program 

## REFERENCES 

Josh Abramson, Jonas Adler, Jack Dunger, Richard Evans, Tim Green, Alexander Pritzel, Olaf Ronneberger, Lindsay Willmore, Andrew J. Ballard, Joshua Bambrick, Sebastian W. Bodenstein, David A. Evans, Chia-Chun Hung, Michael O’Neill, David Reiman, Kathryn Tunyasuvunakool, Zachary Wu, Akvile Zemgulyte, Eirini Arvaniti, Charles Beattie, Ottavia Bertolli, Alex Bridgland,˙ 

11 

Published as a conference paper at ICLR 2026 

Alexey Cherepanov, Miles Congreve, Alexander I. Cowen-Rivers, Andrew Cowie, Michael Figurnov, Fabian B. Fuchs, Hannah Gladman, Rishub Jain, Yousuf A. Khan, Caroline M. R. Low, Kuba Perlin, Anna Potapenko, Pascal Savy, Sukhdeep Singh, Adrian Stecula, Ashok Thillaisundaram, Catherine Tong, Sergei Yakneen, Ellen D. Zhong, Michal Zielinski, Augustin Zidek, Victor Bapst, Pushmeet Kohli, Max Jaderberg, Demis Hassabis, and John M. Jumper. Accurate structure prediction of biomolecular interactions with alphafold 3. _Nature_ , 630:493–500, 2024. 1, 25, 27, 29, 50 

- Woody Ahern, Jason Yim, Doug Tischer, Saman Salike, Seth M. Woodbury, Donghyo Kim, Indrek Kalvet, Yakov Kipnis, Brian Coventry, Han Raut Altae-Tran, Magnus Bauer, Regina Barzilay, Tommi S. Jaakkola, Rohith Krishna, and David Baker. Atom level enzyme active site scaffolding using rfdiffusion2. _bioRxiv_ , 2025. doi: 10.1101/2025.04.09.648075. URL https://www. biorxiv.org/content/early/2025/04/10/2025.04.09.648075. 2, 6, 10, 27, 44, 46 

- Michael Samuel Albergo and Eric Vanden-Eijnden. Building normalizing flows with stochastic interpolants. In _The Eleventh International Conference on Learning Representations (ICLR)_ , 2023. 3 

- Rebecca F. Alford, Andrew Leaver-Fay, Jeliazko R. Jeliazkov, Matthew J. O’Meara, Frank P. DiMaio, Hahnbeom Park, Maxim V. Shapovalov, P. Douglas Renfrew, Vikram K. Mulligan, Kalli Kappel, Jason W. Labonte, Michael S. Pacella, Richard Bonneau, Philip Bradley, Roland L. Jr. Dunbrack, Rhiju Das, David Baker, Brian Kuhlman, Tanja Kortemme, and Jeffrey J. Gray. The rosetta all-atom energy function for macromolecular modeling and design. _Journal of Chemical Theory and Computation_ , 13(6):3031–3048, 2017. 6, 25, 50 

- Ivan Anishchenko, Samuel J. Pellock, Tamuka M. Chidyausiku, Theresa A. Ramelot, Sergey Ovchinnikov, Jingzhou Hao, Khushboo Bafna, Christoffer Norn, Alex Kang, Asim K. Bera, Frank DiMaio, Lauren Carter, Cameron M. Chow, Gaetano T. Montelione, and David Baker. De novo protein design by deep network hallucination. _Nature_ , 600:547–552, 2021. 3 

- Inigo Barrio-Hernandez, Jingi Yeo, Jurgen J¨ anes, Milot Mirdita, Cameron L. M. Gilchrist, Tanita¨ Wein, Mihaly Varadi, Sameer Velankar, Pedro Beltrao, and Martin Steinegger. Clustering predicted structures at the scale of the known protein universe. _Nature_ , 622:637–645, 2023. 4, 21, 23 

- Nathaniel R. Bennett, Brian Coventry, Inna Goreshnik, Buwei Huang, Aza Allen, Dionne Vafeados, Ying Po Peng, Justas Dauparas, Minkyung Baek, Lance Stewart, Frank DiMaio, Steven De Munck, Savvas N. Savvides, and David Baker. Improving de novo protein binder design with deep learning. _Nature Communications_ , 14:2625, 2023. 1, 24 

- Helen M. Berman, John D. Westbrook, Zukang Feng, Gary L Gilliland, Talapady N. Bhat, Helge Weissig, Ilya N. Shindyalov, and Philip E. Bourne. The protein data bank. _Nucleic Acids Research_ , 28(1):235–42, 2000. 4 

- Andreas Blattmann, Robin Rombach, Huan Ling, Tim Dockhorn, Seung Wook Kim, Sanja Fidler, and Karsten Kreis. Align your Latents: High-Resolution Video Synthesis with Latent Diffusion Models. In _Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)_ , 2023. 6 

- Tim Brooks, Bill Peebles, Connor Homes, Will DePue, Yufei Guo, Li Jing, David Schnurr, Joe Taylor, Troy Luhman, Eric Luhman, Clarence Wing Yin Ng, Ricky Wang, and Aditya Ramesh. Video generation models as world simulators, 2024. URL https://openai.com/research/ video-generation-models-as-world-simulators. 6 

- Zhonglin Cao, Mario Geiger, Allan Dos Santos Costa, Danny Reidenbach, Karsten Kreis, Tomas Geffner, Franco Pellegrini, Guoqing Zhou, and Emine Kucukbenli. Efficient molecular conformer generation with SO(3)-averaged flow matching and reflow. In _Forty-second International Conference on Machine Learning (ICML)_ , 2025. 27 

- Ruizhe Chen, Dongyu Xue, Xiangxin Zhou, Zaixiang Zheng, Xiangxiang Zeng, and Quanquan Gu. An all-atom generative model for designing protein complexes. In _International Conference on Machine Learning_ , 2025. 3, 8, 46 

12 

Published as a conference paper at ICLR 2026 

- Yehlin Cho, Martin Pacesa, Zhidian Zhang, Bruno E. Correia, and Sergey Ovchinnikov. Boltzdesign1: Inverting all-atom structure prediction model for generalized biomolecular binder design. _bioRxiv_ , 2025. doi: 10.1101/2025.04.06.647261. URL https://www.biorxiv.org/content/ early/2025/04/06/2025.04.06.647261. 3, 6, 8, 24, 43 

- Alexander E. Chu, Jinho Kim, Lucy Cheng, Gina El Nesr, Minkai Xu, Richard W. Shuai, and Po-Ssu Huang. An all-atom protein generative model. _Proceedings of the National Academy of Sciences_ , 121(27):e2311500121, 2024. 3 

- Nathaniel Corley, Simon Mathis, Rohith Krishna, Magnus S. Bauer, Tuscan R. Thompson, Woody Ahern, Maxwell W. Kazman, Rafael I. Brent, Kieran Didi, Andrew Kubaney, Lilian McHugh, Arnav Nagle, Andrew Favor, Meghana Kshirsagar, Pascal Sturmfels, Yanjing Li, Jasper Butcher, Bo Qiang, Lars L. Schaaf, Raktim Mitra, Katelyn Campbell, Odin Zhang, Roni Weissman, Ian R. Humphreys, Qian Cong, Jonathan Funk, Shreyash Sonthalia, Pietro Lio, David Baker, and` Frank DiMaio. Accelerating biomolecular modeling with atomworks and rf3. _bioRxiv_ , 2025. doi: 10.1101/2025.08.14.670328. URL https://www.biorxiv.org/content/early/ 2025/08/14/2025.08.14.670328. 6, 24, 29, 35, 46 

Remi Coulom.´ Efficient selectivity and backup operators in monte-carlo tree search. In _International conference on computers and games_ , pp. 72–83. Springer, 2006. 31 

- Julian Cremer, Tuan Le, Mohammad M. Ghahremanpour, Emilia Sługocka, Filipe Menezes, and Djork-Arne Clevert.´ Flowr.root: A flow matching based foundation model for joint multi-purpose structure-aware 3d ligand generation and affinity prediction. _arXiv preprint arXiv:2510.02578_ , 2025. 49 

- Justas Dauparas, Ivan Anishchenko, Nathaniel Bennett, Hua Bai, Robert J Ragotte, Lukas F Milles, Basile IM Wicky, Alexis Courbet, Rob J de Haas, Neville Bethel, et al. Robust deep learning–based protein sequence design using proteinmpnn. _Science_ , 378(6615):49–56, 2022. 3, 24 

- Justas Dauparas, Gyu Rie Lee, Robert Pecoraro, Linna An, Ivan Anishchenko, Cameron Glasscock, and David Baker. Atomic context-conditioned protein sequence design using ligandmpnn. _Nature Methods_ , 22:717–723, 2025. 3, 24, 46, 50 

- Natalie L. Dawson, Tony E. Lewis, Sayoni Das, Jonathan G. Lees, David A. Lee, Paul Ashford, Christine A. Orengo, and Ian P. W. Sillitoe. Cath: an expanded resource to predict protein function through structure and sequence. _Nucleic Acids Research_ , 45:D289 – D295, 2016. 4, 8, 53 

- Janani Durairaj, Yusuf Adeshina, Zhonglin Cao, Xuejin Zhang, Vladas Oleinikovas, Thomas Duignan, Zachary McClure, Xavier Robin, Danny Kovtun, Emanuele Rossi, Guoqing Zhou, Srimukh Veccham, Clemens Isert, Yuxing Peng, Prabindh Sundareson, Mehmet Akdel, Gabriele Corso, Hannes Stark, Zachary Carpenter, Michael Bronstein, Emine Kucukbenli, Torsten Schwede, and¨ Luca Naef. Plinder: The protein-ligand interactions dataset and evaluation resource. _bioRxiv_ , 2024. doi: 10.1101/2024.07.17.603955. URL https://www.biorxiv.org/content/early/ 2024/07/17/2024.07.17.603955. 4, 23 

- Patrick Esser, Sumith Kulal, Andreas Blattmann, Rahim Entezari, Jonas Muller, Harry Saini, Yam¨ Levi, Dominik Lorenz, Axel Sauer, Frederic Boesel, Dustin Podell, Tim Dockhorn, Zion English, Kyle Lacey, Alex Goodwin, Yannik Marek, and Robin Rombach. Scaling rectified flow transformers for high-resolution image synthesis. In _International Conference on Machine Learning (ICML)_ , 2024. 6 

- Richard Evans, Michael O’Neill, Alexander Pritzel, Natasha Antropova, Andrew Senior, Tim Green, Augustin Z[ˇ] ´ıdek, Russ Bates, Sam Blackwell, Jason Yim, Olaf Ronneberger, Sebastian Bodenstein, Michal Zielinski, Alex Bridgland, Anna Potapenko, Andrew Cowie, Kathryn Tunyasuvunakool, Rishub Jain, Ellen Clancy, Pushmeet Kohli, John Jumper, and Demis Hassabis. Protein complex prediction with alphafold-multimer. _bioRxiv_ , 2022. doi: 10.1101/2021.10.04.463034. URL https: //www.biorxiv.org/content/early/2022/03/10/2021.10.04.463034. 6, 35 

- Fabian Falck, Teodora Pandeva, Kiarash Zahirnia, Rachel Lawrence, Richard Turner, Edward Meeds, Javier Zazo, and Sushrut Karmalkar. A fourier space perspective on diffusion models. _arXiv preprint arXiv:2505.11278_ , 2025. 6, 27 

13 

Published as a conference paper at ICLR 2026 

- Guilherme Fernandes, Vasco Ramos, Regev Cohen, Idan Szpektor, and Joao Magalh˜ aes.˜ Latent beam diffusion models for decoding image sequences. _arXiv preprint arXiv:2503.20429_ , 2025. 2, 6, 7, 30 

- Tomas Geffner, Kieran Didi, Zuobai Zhang, Danny Reidenbach, Zhonglin Cao, Jason Yim, Mario Geiger, Christian Dallago, Emine Kucukbenli, Arash Vahdat, and Karsten Kreis. Proteina: Scaling flow-based protein structure generative models. In _International Conference on Learning Representations (ICLR)_ , 2025. 3, 4, 5, 8, 26, 27, 30, 53 

- Tomas Geffner, Kieran Didi, Zhonglin Cao, Danny Reidenbach, Zuobai Zhang, Christian Dallago, Emine Kucukbenli, Karsten Kreis, and Arash Vahdat. La-proteina: Atomistic protein generation via partially latent flow matching. In _The Fourteenth International Conference on Learning Representations_ , 2026. 2, 3, 5, 6, 7, 19, 30 

- Casper A. Goverde, Benedict Wolf, Hamed Khakzad, Stephane Rosset, and Bruno E. Correia.´ De novo protein design by inversion of the alphafold structure prediction network. _Protein Science_ , 32(6):e4653, 2023. doi: https://doi.org/10.1002/pro.4653. URL https://onlinelibrary. wiley.com/doi/abs/10.1002/pro.4653. 3 

- Scott R Granter, Andrew H Beck, and David J Papke Jr. Alphago, deep learning, and the future of the human microscopist. _Archives of pathology & laboratory medicine_ , 141(5):619–621, 2017. 32 

- Daniel Herschlag and Margaux M. Pinney. Hydrogen bonds: Simple after all? _Biochemistry_ , 57(24): 3338–3352, 2018. 6 

- Jonathan Ho, Ajay Jain, and Pieter Abbeel. Denoising diffusion probabilistic models. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2020. 3 

- Edward J Hu, yelong shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, and Weizhu Chen. LoRA: Low-rank adaptation of large language models. In _International Conference on Learning Representations (ICLR)_ , 2022. 6, 28 

- John Ingraham, Max Baranov, Zak Costello, Vincent Frappier, Ahmed Ismail, Shan Tie, Wujie Wang, Vincent Xue, Fritz Obermeyer, Andrew Beam, and Gevorg Grigoryan. Illuminating protein space with a programmable generative model. _Nature_ , 623:1070–1078, 2023. 1 

- Michael A Jendrusch, Alessio L J Yang, Elisabetta Cacace, Jacob Bobonis, Carlos G P Voogdt, Sarah Kaspar, Kristian Schweimer, Cecilia Perez-Borrajero, Karine Lapouge, Jacob Scheurich, Kim Remans, Janosch Hennig, Athanasios Typas, Jan O Korbel, and S Kashif Sadiq. Alphadesign: a de novo protein design framework based on alphafold. _Molecular Systems Biology_ , 21(9):1166–1189, 2025. doi: https://doi.org/10.1038/s44320-025-00119-z. URL https://www.embopress. org/doi/abs/10.1038/s44320-025-00119-z. 3, 8 

- John Jumper, Richard Evans, Alexander Pritzel, Tim Green, Michael Figurnov, Olaf Ronneberger, Kathryn Tunyasuvunakool, Russ Bates, Augustin Zidek, Anna Potapenko, Alex Bridgland, Clemens Meyer, Simon A. A. Kohl, Andrew J. Ballard, Andrew Cowie, Bernardino RomeraParedes, Stanislav Nikolov, Rishub Jain, Jonas Adler, Trevor Back, Stig Petersen, David Reiman, Ellen Clancy, Michal Zielinski, Martin Steinegger, Michalina Pacholska, Tamas Berghammer, Sebastian Bodenstein, David Silver, Oriol Vinyals, Andrew W. Senior, Koray Kavukcuoglu, Pushmeet Kohli, and Demis Hassabis. Highly accurate protein structure prediction with alphafold. _Nature_ , 596:583–589, 2021. 1, 3, 5, 25, 35 

- Felix Kallenborn, Alejandro Chacon, Christian Hundt, Hassan Sirelkhatim, Kieran Didi, Sooyoung Cha, Christian Dallago, Milot Mirdita, Bertil Schmidt, and Martin Steinegger. Gpu-accelerated homology search with mmseqs2. _Nature Methods_ , 22(10):2024–2027, 2025. 21 

- Woosub Kim, Milot Mirdita, Eli Levy Karin, Cameron LM Gilchrist, Hugo Schweke, Johannes Soding, Emmanuel D Levy, and Martin Steinegger.¨ Rapid and sensitive protein complex alignment with foldseek-multimer. _Nature methods_ , 22(3):469–472, 2025. 21 

- Diederik P Kingma. Adam: A method for stochastic optimization. _arXiv preprint arXiv:1412.6980_ , 2014. 28 

14 

Published as a conference paper at ICLR 2026 

- Levente Kocsis and Csaba Szepesvari.´ Bandit based monte-carlo planning. In _European conference on machine learning_ , pp. 282–293. Springer, 2006. 31 

- Xiangzhe Kong, Zishen Zhang, Ziting Zhang, Rui Jiao, Jianzhu Ma, Wenbing Huang, Kai Liu, and Yang Liu. Unimomo: Unified generative modeling of 3d molecules for de novo binder design. In _Forty-second International Conference on Machine Learning_ , 2025. 10, 19 

- Rohith Krishna, Jue Wang, Woody Ahern, Pascal Sturmfels, Preetham Venkatesh, Indrek Kalvet, Gyu Rie Lee, Felix S. Morey-Burrows, Ivan Anishchenko, Ian R. Humphreys, Ryan McHugh, Dionne Vafeados, Xinting Li, George A. Sutherland, Andrew Hitchcock, C. Neil Hunter, Alex Kang, Evans Brackenbrough, Asim K. Bera, Minkyung Baek, Frank DiMaio, and David Baker. Generalized biomolecular modeling and design with rosettafold all-atom. _Science_ , 384(6693): eadl2528, 2024. doi: 10.1126/science.adl2528. URL https://www.science.org/doi/ abs/10.1126/science.adl2528. 3, 8, 24 

- Jakub Lala, Ayham Al-Saffar, and Stefano Angiolleti-Uberti.´ Bagel: Protein engineering via exploration of an energy landscape. _bioRxiv_ , 2025. doi: 10.1101/2025.07.05.663138. URL https: //www.biorxiv.org/content/early/2025/07/08/2025.07.05.663138. 3 

- A. M. Lau, N. Bordin, S. M. Kandathil, I. Sillitoe, V. P. Waman, J. Wells, C. A. Orengo, and D. T. Jones. The encyclopedia of domains (ted) structural domains assignments for alphafold database v4 [data set]. _Zenodo_ , 2024a. 4, 11, 21 

- A. M. Lau, N. Bordin, S. M. Kandathil, I. Sillitoe, V. P. Waman, J. Wells, C. A. Orengo, and D. T. Jones. Exploring structural diversity across the protein universe with the encyclopedia of domains. _bioRxiv_ , 2024b. 2, 4 

- Andrew Leaver-Fay, Jeff Flatten, Alex Ford, Joseph Kleinhenz, Henry Solberg, David Baker, Andrew M. Watkins, Brian Kuhlman, and Frank DiMaio. tmol: a gpu-accelarated, pytorch implementation of rosetta’s relax protocol. https://github.com/uw-ipd/tmol, 2025. 6, 25 

- Yeqing Lin, Minji Lee, Zhao Zhang, and Mohammed AlQuraishi. Out of many, one: Designing and scaffolding proteins at the scale of the structural universe with genie 2. _arXiv preprint arXiv:2405.15489_ , 2024. 4, 25 

- Yaron Lipman, Ricky T. Q. Chen, Heli Ben-Hamu, Maximilian Nickel, and Matthew Le. Flow matching for generative modeling. In _The Eleventh International Conference on Learning Representations (ICLR)_ , 2023. 2, 3 

- Xingchao Liu, Chengyue Gong, and qiang liu. Flow straight and fast: Learning to generate and transfer data with rectified flow. In _The Eleventh International Conference on Learning Representations (ICLR)_ , 2023. 3 

- Tianyu Lu, Richard Shuai, Petr Kouba, Zhaoyang Li, Yilin Chen, Akio Shirali, Jinho Kim, and Po-Ssu Huang. Conditional protein structure generation with protpardelle-1c. _bioRxiv_ , 2025. doi: 10.1101/2025.08.18.670959. URL https://www.biorxiv.org/content/early/ 2025/08/18/2025.08.18.670959. 3, 8 

- Nanye Ma, Mark Goldstein, Michael S. Albergo, Nicholas M. Boffi, Eric Vanden-Eijnden, and Saining Xie. Sit: Exploring flow and diffusion-based generative models with scalable interpolant transformers. _arXiv preprint arXiv:2401.08740_ , 2024. 20 

- Nanye Ma, Shangyuan Tong, Haolin Jia, Hexiang Hu, Yu-Chuan Su, Mingda Zhang, Xuan Yang, Yandong Li, Tommi Jaakkola, Xuhui Jia, and Saining Xie. Inference-time scaling for diffusion models beyond scaling denoising steps. _arXiv preprint arXiv:2501.09732_ , 2025. 1 

- Ian K McDonald and Janet M Thornton. Satisfying hydrogen bonding potential in proteins. _Journal of molecular biology_ , 238(5):777–793, 1994. 6, 25 

- Pierre Moral. _Feynman-Kac formulae: genealogical and interacting particle systems with applications_ . Springer, 2004. 31 

15 

Published as a conference paper at ICLR 2026 

- Sergey Ovchinnikov, Stephen Rettie, Andrew Favor, Hunar Batra, and Keaun Amani. sokrypton/colabdesign: v1.1.3. _Zenodo_ , 2025. 6, 35 

- Max D. Overath, Andreas S.H. Rygaard, Christian P. Jacobsen, Valentas Brasas, Oliver Morell, Pietro Sormanni, and Timothy P. Jenkins. Predicting experimental success in de novo binder design: A meta-analysis of 3,766 experimentally characterised binders. _bioRxiv_ , 2025. doi: 10. 1101/2025.08.14.670059. URL https://www.biorxiv.org/content/early/2025/ 09/17/2025.08.14.670059. 6 

- Matthew J. O’Meara, Andrew Leaver-Fay, Michael D. Tyka, Amelie Stein, Kevin Houlihan, Frank DiMaio, Philip Bradley, Tanja Kortemme, David Baker, Jack Snoeyink, and Brian Kuhlman. Combined covalent-electrostatic model of hydrogen bonding improves structure prediction with rosetta. _Journal of Chemical Theory and Computation_ , 11(2):609–622, 2015. 6 

- Martin Pacesa, Lennart Nickel, Christian Schellhaas, Joseph Schmidt, Ekaterina Pyatova, Lucas Kissling, Patrick Barendse, Jagrity Choudhury, Srajan Kapoor, Ana Alcaraz-Serna, Yehlin Cho, Kourosh H. Ghamary, Laura Vinue, Brahm J. Yachnin, Andrew M. Wollacott, Stephen Buckley,´ Adrie H. Westphal, Simon Lindhoud, Sandrine Georgeon, Casper A. Goverde, Georgios N. Hatzopoulos, Pierre Gonczy, Yannick D. Muller, Gerald Schwank, Daan C. Swarts, Alex J. Vecchio,¨ Bernard L. Schneider, Sergey Ovchinnikov, and Bruno E. Correia. One-shot design of functional protein binders with bindcraft. _Nature_ , 2025. doi: https://doi.org/10.1038/s41586-025-09429-6. 1, 3, 7, 8, 23, 33 

- Saro Passaro, Gabriele Corso, Jeremy Wohlwend, Mateo Reveiz, Stephan Thaler, Vignesh Ram Somnath, Noah Getz, Tally Portnoi, Julien Roy, Hannes Stark, et al. Boltz-2: Towards accurate and efficient binding affinity prediction. _BioRxiv_ , pp. 2025–06, 2025. 22, 35, 49 

- William Peebles and Saining Xie. Scalable diffusion models with transformers. In _Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)_ , 2023. 21, 26 

- Vignav Ramesh and Morteza Mardani. Test-time scaling of diffusion models via noise trajectory search. _arXiv preprint arXiv:2506.03164_ , 2025. 2, 7, 30, 32 

- Robin Rombach, Andreas Blattmann, Dominik Lorenz, Patrick Esser, and Bjorn¨ Ommer. HighResolution Image Synthesis with Latent Diffusion Models. In _Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)_ , 2022. 6 

- Neeladri Sen and Mallur S. Madhusudhan. A structural database of chain–chain and domain–domain interfaces of proteins. _Protein Science_ , 31(9):e4406, 2022. doi: https://doi.org/10.1002/pro.4406. URL https://onlinelibrary.wiley.com/doi/abs/10.1002/pro.4406. 4 

- Raghav Singhal, Zachary Horvitz, Ryan Teehan, Mengye Ren, Zhou Yu, Kathleen McKeown, and Rajesh Ranganath. A general framework for inference-time scaling and steering of diffusion models. In _Forty-second International Conference on Machine Learning_ , 2025. 2, 6, 7, 30 

- Charlie Victor Snell, Jaehoon Lee, Kelvin Xu, and Aviral Kumar. Scaling LLM test-time compute optimally can be more effective than scaling parameters for reasoning. In _The Thirteenth International Conference on Learning Representations_ , 2025. 1 

- Yang Song, Jascha Sohl-Dickstein, Diederik P Kingma, Abhishek Kumar, Stefano Ermon, and Ben Poole. Score-Based Generative Modeling through Stochastic Differential Equations. In _International Conference on Learning Representations (ICLR)_ , 2021. 3 

- Martin Steinegger and Johannes Soding.¨ Mmseqs2 enables sensitive protein sequence searching for the analysis of massive data sets. _Nature biotechnology_ , 35(11):1026–1028, 2017. 35 

- Chai Discovery Team, Jacques Boitreaud, Jack Dent, Danny Geisz, Matthew McPartlon, Joshua Meier, Zhuoran Qiao, Alex Rogozhnikov, Nathan Rollins, Paul Wollenhaupt, and Kevin Wu. Zero-shot antibody design in a 24-well plate. _bioRxiv_ , 2025a. doi: 10.1101/2025.07.05.663018. URL https: //www.biorxiv.org/content/early/2025/07/06/2025.07.05.663018. 3 

16 

Published as a conference paper at ICLR 2026 

- Latent Labs Team, Alex Bridgland, Jonathan Crabbe, Henry Kenlay, Daniella Pretorius, Sebastian M.´ Schmon, Agrin Hilmkil, Rebecca Bartke-Croughan, Robin Rombach, Michael Flashman, Tomas Matteson, Simon Mathis, Alexander W. R. Nelson, David Yuan, Annette Obika, and Simon A. A. Kohl. Latent-x: An atom-level frontier model for de novo protein binder design. _arXiv preprint arXiv:2507.19375_ , 2025b. 3 

- Protenix Team, Milong Ren, Jinyuan Sun, Jiaqi Guan, Cong Liu, Chengyue Gong, Yuzhe Wang, Lan Wang, Qixu Cai, Xinshi Chen, and Wenzhi Xiao. Pxdesign: Fast, modular, and accurate de novo design of protein binders. _bioRxiv_ , 2025c. doi: 10.1101/2025.08.15.670450. URL https: //www.biorxiv.org/content/early/2025/08/16/2025.08.15.670450. 3, 9 

- Michel van Kempen, Stephanie S. Kim, Charlotte Tumescheit, Milot Mirdita, Jeongjae Lee, Cameron L. M. Gilchrist, Johannes Soding, and Martin Steinegger.¨ Fast and accurate protein structure search with foldseek. _Nat Biotechnol._ , 42:243–246, 2024. 4, 25 

- Mihaly Varadi, Stephen Anyango, Mandar Deshpande, Sreenath Nair, Cindy Natassia, Galabina Yordanova, David Yuan, Oana Stroe, Gemma Wood, Agata Laydon, Augustin Z[ˇ] ´ıdek, Tim Green, Kathryn Tunyasuvunakool, Stig Petersen, John Jumper, Ellen Clancy, Richard Green, Ankur Vora, Mira Lutfi, and Sameer Velankar. Alphafold protein structure database: Massively expanding the structural coverage of protein-sequence space with high-accuracy models. _Nucleic Acids Research_ , 50:D439–D444, 2021. 4, 11, 35 

- Douglas Vestal, Rene Carmona, and Jean-Pierre Fouque.´ Interacting particle systems for the computation of CDO tranche spreads with rare defaults. _preprint_ , 2008. 31 

- Yuyang Wang, Ahmed A Elhag, Navdeep Jaitly, Joshua M Susskind, and Miguel Angel Bautista. Swallowing the bitter pill: Simplified scalable conformer generation. _arXiv preprint arXiv:2311.17932_ , 2023. 27 

- Joseph L. Watson, David Juergens, Nathaniel R. Bennett, Brian L. Trippe, Jason Yim, Helen E. Eisenach, Woody Ahern, Andrew J. Borst, Robert J. Ragotte, Lukas F. Milles, Basile I. M. Wicky, Nikita Hanikel, Samuel J. Pellock, Alexis Courbet, William Sheffler, Jue Wang, Preetham Venkatesh, Isaac Sappington, Susana Vazquez Torres, Anna Lauko, Valentin De Bortoli, Emile´ Mathieu, Regina Barzilay, Tommi S. Jaakkola, Frank DiMaio, Minkyung Baek, and David Baker. De novo design of protein structure and function with rfdiffusion. _Nature_ , 620:1089–1100, 2023. 1, 3, 8 

- Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, brian ichter, Fei Xia, Ed H. Chi, Quoc V Le, and Denny Zhou. Chain of thought prompting elicits reasoning in large language models. In _Advances in Neural Information Processing Systems_ , 2022. 1 

- Jeremy Wohlwend, Gabriele Corso, Saro Passaro, Noah Getz, Mateo Reveiz, Ken Leidal, Wojtek Swiderski, Liam Atkinson, Tally Portnoi, Itamar Chinn, Jacob Silterra, Tommi Jaakkola, and Regina Barzilay. Boltz-1 democratizing biomolecular interaction modeling. _bioRxiv_ , 2025. doi: 10.1101/2024.11.19.624167. URL https://www.biorxiv.org/content/early/ 2025/05/06/2024.11.19.624167. 3 

- Jaesik Yoon, Hyeonseo Cho, Doojin Baek, Yoshua Bengio, and Sungjin Ahn. Monte carlo tree diffusion for system 2 planning. In _Forty-second International Conference on Machine Learning (ICML)_ , 2025. 2, 7, 32 

- Vinicius Zambaldi, David La, Alexander E. Chu, Harshnira Patani, Amy E. Danson, Tristan O. C. Kwan, Thomas Frerix, Rosalia G. Schneider, David Saxton, Ashok Thillaisundaram, Zachary Wu, Isabel Moraes, Oskar Lange, Eliseo Papa, Gabriella Stanton, Victor Martin, Sukhdeep Singh, Lai H. Wong, Russ Bates, Simon A. Kohl, Josh Abramson, Andrew W. Senior, Yilmaz Alguel, Mary Y. Wu, Irene M. Aspalter, Katie Bentley, David L. V. Bauer, Peter Cherepanov, Demis Hassabis, Pushmeet Kohli, Rob Fergus, and Jue Wang. De novo design of high-affinity protein binders with alphaproteo, 2024. 3, 6, 23, 24, 35 

- Yang Zhang and Jeffrey Skolnick. Scoring function for automated assessment of protein structure template quality. _Proteins: Structure, Function, and Bioinformatics_ , 57(4):702–710, 2004. 25 

17 

Published as a conference paper at ICLR 2026 

## **Appendix** 

|**A **|**Limitations and Future Work**|**Limitations and Future Work**|**19**|
|---|---|---|---|
|**B**|**La-Prote´ına Background**||**19**|
||B.1|Overview<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|19|
||B.2|Autoencoder . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|20|
||B.3|Partially Latent Flow Matching . . . . . . . . . . . . . . . . . . . . . . . . . .|20|
||B.4|Sampling. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|20|
||B.5|Architectures. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|21|
|**C **|**Teddymer Data**||**21**|
||C.1|Comparison to Protein-Protein Interfaces from Protein Databank . . . . . . . . .|21|
|**D **|**Other Datasets**||**22**|
||D.1|PDB Data . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|22|
||D.2|PLINDER . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|23|
||D.3|AFDB Monomer Pretraining Data . . . . . . . . . . . . . . . . . . . . . . . . .|23|
|**E**|**Protein and Small Molecule Targets**||**23**|
|**F**|**Evaluation Metrics**||**24**|
|**G **|**Architecture, Model, Training and Sampling Details**||**25**|
||G.1|Denoiser Architecture . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|25|
||G.2|Features used as input to the Denoiser . . . . . . . . . . . . . . . . . . . . . . .|26|
||G.3|Training . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|27|
||G.4|Sampling. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|28|
||G.5|Cropping . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|28|
|**H **|**Inference-time Optimization Method Details**||**29**|
||H.1|Best-of-N Sampling . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|29|
||H.2|Beam Search . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|29|
||H.3|Feynman–Kac Steering (FK Steering) . . . . . . . . . . . . . . . . . . . . . . .|30|
||H.4|Monte Carlo Tree Search (MCTS). . . . . . . . . . . . . . . . . . . . . . . . .|31|
||H.5|Generate & Hallucinate (G&H) . . . . . . . . . . . . . . . . . . . . . . . . . .|33|
|**I**|**Ablation Studies and Additional Experiments**||**34**|
||I.1|Ablation Experiment: Training without Teddymer<br>. . . . . . . . . . . . . . . .|34|
||I.2|Ablation Experiment: Training without Translation Noise<br>. . . . . . . . . . . .|36|
||I.3|Ablation Experiment: BindCraft Stages in Generate & Hallucinate . . . . . . . .|36|
||I.4|Inference-time Scaling for Very Hard Targets . . . . . . . . . . . . . . . . . . .|39|
||I.5|Extended Results: Generative Model Benchmark with Sequence Re-Design . . .|39|
||I.6|Extended Results: Inference-time Search for all Protein Targets<br>. . . . . . . . .|41|
||I.7|Extended Results: Inference-time Search for all Ligand Targets<br>. . . . . . . . .|42|
||I.8|Extended Results: Interface Hydrogen Bond Optimization for All Targets . . . .|43|
||I.9|Extended Results: Enzyme Design<br>. . . . . . . . . . . . . . . . . . . . . . . .|44|
||I.10|Case Study: Long Inference-time Search and Plateau Behavior . . . . . . . . . .|47|
||I.11|ipAE Scores and Hydrogen Bond Correlations . . . . . . . . . . . . . . . . . .|48|
||I.12|Binding Affnities for Small Molecule Targets<br>. . . . . . . . . . . . . . . . . .|49|



18 

Published as a conference paper at ICLR 2026 

||I.13 Biophysical Interface Analyses for Protein Targets . . . . . . . . . . . . . . . .|49|
|---|---|---|
|**J**|**Baseline Evaluations**|**49**|
|**K **|**Additional Visualizations**|**51**|
|**L**|**Declaration on Usage of Large Language Models**|**51**|



## A LIMITATIONS AND FUTURE WORK 

The focus of this work is to introduce and validate Complexa’s novel atomistic binder design framework, which unifies state-of-the-art generative modeling with modern inference-time optimization, combining the strengths of previously separate generative and hallucination approaches. To this end, we restrict our applications to designing binders and enzymes for protein and small molecule targets. A natural extension would be to apply Complexa to other molecular modalities, such as DNA and RNA. To this end, it would be interesting to also train a single, unified model that can both condition on and flexibly generate different molecular modalities, including proteins, peptides, small molecules, nucleic acids, antibodies and more. Joint training on diverse molecules may also boost overall performance due to transfer learning across the modalities. This idea was recently explored by UniMoMo in the context of small molecule, peptide and antibody design (Kong et al., 2025). 

While our evaluations are limited to in-silico success metrics, an important next step will be experimental validation of generated binders in the wet lab. Future work could also target additional molecular properties—such as specificity or thermostability—by integrating suitable computational predictors into Complexa’s inference-time search framework. We leave these directions to future investigation. 

## B LA-PROTE´INA BACKGROUND 

Below, we describe La-Prote´ına (Geffner et al., 2026) on a high-level. This section is purely for reference purposes. We adopt their notation, and emphasize that all content here is explained in more detail in Geffner et al. (2026). 

## B.1 OVERVIEW 

La-Prote´ına is a generative model of atomistic proteins, producing both the amino acid sequence and fully atomistic three dimensional structures. It was developed for unconditional monomer generation and atomistic motif scaffolding tasks. The model achieves state-of-the-art performance, generates structures with higher biophysical validity than baseline methods, and is designed to be efficient and scalable (by avoiding the use of computationally expensive triangular update layers). 

The core modeling choice in La-Prote´ına is its partially latent representation of proteins. In this scheme, the coordinates of the _α_ -carbon atoms ( _Cα_ ) are modeled explicitly, while the sequence and all other atomistic details (non- _Cα_ atoms and side chains) are encoded into continuous, fixed-size, per-residue latent variables using an autoencoder. La-Prote´ına then trains a flow matching model in this continuous, fixed-size space to serve as its main generative component. This partially latent approach offers several key advantages: (1) It transforms the complex generative problem from a mixed discrete/continuous space (sequence and coordinates) with variable dimensionality (different number of side chains atoms for different residue types) into a more manageable, fixed-size (per residue), and fully continuous space. La-Prote´ına then uses flow matching in this partially latent space as its generative model. (2) Separately modeling the _α_ -carbon coordinates allows for the use of distinct generation schedules during inference. This enables a faster generation scheme for _α_ -carbon backbone than the latent variables, which has been observed to be critical to achieve high performance in the La-Prote´ına empirical evaluation. (3) This design enhances scalability. The per-residue latent variables function as additional channels on top of the _α_ -carbon coordinates, which enables the use of powerful transformer architectures without increasing the model’s sequence length representations. 

La-Prote´ına is composed of three neural networks: an _encoder_ that maps fully atomistic proteins to their partially latent representation; a _decoder_ that reconstructs fully atomistic proteins from these la- 

19 

Published as a conference paper at ICLR 2026 

tent variables and the corresponding _α_ -carbon coordinates; and a _denoiser_ network that predicts clean samples from noisy latent variables and _α_ -carbon coordinates as part of the flow matching process. 

## B.2 AUTOENCODER 

The autoencoder in La-Prote´ına is a Variational Autoencoder (VAE), responsible for mapping between the full protein structure and its partially latent representation. Following the notation used in LaProte´ına, we use _L_ to denote number of residues in a protein, **x** _[C][α] ∈_ R _[L][×]_[3] for _α_ -carbon coordinates, **x** _[¬][C][α] ∈_ R _[L][×]_[36] _[×]_[3] for non- _α_ -carbon atom coordinates (using the Atom37 representation without _α_ -carbon atoms), **s** _∈{_ 0 _, ...,_ 19 _}[L]_ for the protein sequence, and **z** _∈_ R _[L][×]_[8] for the latent variables. 

**Decoder.** The VAE decoder takes latent variables **z** and _α_ -carbon coordinates **x** _[C][α]_ as input and outputs a distribution over sequences and coordinates of non- _Cα_ atoms. Formally, the decoder is defined by the conditionally independent distribution 

_pϕ_ ( **x** _[¬][C][α] ,_ **s** _|_ **x** _[C][α] ,_ **z** ) = _pϕ_ ( **s** _|_ **x** _[C][α] ,_ **z** ) _pϕ_ ( **x** _[¬][C][α] |_ **x** _[C][α] ,_ **z** ) _,_ (5) 

where _pϕ_ ( **s** _|_ **x** _[C][α] ,_ **z** ) is modeled as a factorized categorical distribution for the sequence (the decoder network outputs the logits) and _pϕ_ ( **x** _[¬][C][α] |_ **x** _[C][α] ,_ **z** ) is a factorized Gaussian with unit variance for the atomic coordinates (the decoder network outputs the mean). 

**Encoder.** The encoder maps a fully atomistic protein to its corresponding latent representation. Formally, the encoder parameterizes _qψ_ ( **z** _|_ **x** _[C][α] ,_ **x** _[¬][C][α] ,_ **s** ), a factorized Gaussian. The network inputs the complete protein and outputs the mean and log-scale parameters for this distribution. 

**VAE training.** The encoder and decoder are trained jointly by maximizing the _β_ -ELBO 

max _ϕ,ψ_[E] _[p]_[data][(] **[x]** _[Cα][,]_ **[x]** _[¬][Cα][,]_ **[s]**[)] _[,q][ψ]_[(] **[z]** _[|][...]_[)][[log] _[ p][ϕ]_[(] **[x]** _[¬][C][α][,]_ **[ s]** _[|]_ **[x]** _[C][α][,]_ **[ z]**[)]] _[ −][βKL]_[(] _[q][ψ]_[(] **[z]** _[|]_ **[x]** _[C][α][,]_ **[ x]** _[¬][C][α][,]_ **[ s]**[)] _[||][p]_[(] **[z]**[))] _[,]_[(6)] 

where the prior over latent variables _p_ ( **z** ) is a standard Gaussian distribution. 

## B.3 PARTIALLY LATENT FLOW MATCHING 

With the trained autoencoder, the primary generative task is simplified to learning the joint distribution over _α_ -carbon coordinates and latent variables, _p_ ( _xCα , z_ ), defined in a continuous, per-residue, fixedsize space. La-Prote´ına employs a flow matching model for this purpose, which learns to transport samples from a standard Gaussian distribution to the target data distribution. This is achieved by training a denoiser network _vθ_ minimizing the conditional flow matching objective 

**==> picture [373 x 16] intentionally omitted <==**

where the expectation is taken over ( **x** _[C][α] ,_ **z** ) _∼ p_ data, noise variables **x** _[C]_ 0 _[α] ∼N_ (0 _, I_ ) and **z** 0 _∼ N_ (0 _, I_ ), and interpolation time distributions _ptx_ ( _tx_ ) and _ptz_ ( _tz_ ). For the latter La-Prote´ına uses 

_ptx_ = 0 _._ 02 Unif(0 _,_ 1) + 0 _._ 98 Beta(1 _._ 9 _,_ 1) and _ptz_ = 0 _._ 02 Unif(0 _,_ 1) + 0 _._ 98 Beta(1 _,_ 1 _._ 5) _._ (8) 

## B.4 SAMPLING 

La-Prote´ına generates new protein samples by numerically simulating a system of stochastic differential equations (SDEs) from ( _tx, tz_ ) = (0 _,_ 0) to ( _tx, tz_ ) = (1 _,_ 1). These equations use the score, denoted by _ζ_ , which represents the gradient of the log-probability of the intermediate densities (this score can be computed directly from the learned velocity field _vθ_ (Ma et al., 2024)). The SDEs are given by: 

**==> picture [372 x 31] intentionally omitted <==**

La-Prote´ına uses scaling functions _βx_ ( _tx_ ) = 1 _/tx_ and _βz_ ( _tz_ ) = _[π]_ 2[tan(] _[π]_ 2[(1] _[ −][t][z]_[))][ to modulate the] Langevin-like term in the SDEs. It also employs noise scaling parameters _ηx, ηz <_ 1 (typically set to 0.1), which functions as a form of ”low temperature” sampling, which improves (co-)designability. 

20 

Published as a conference paper at ICLR 2026 

La-Prote´ına discretizes the SDEs using the Euler-Maruyama scheme. A critical aspect of the sampling process is the use of different schedules for the _α_ -carbons and latent variables **z** ; specifically, an _exponential_ schedule is used for **x** _[C][α]_ and a _quadratic_ schedule for **z** , which effectively means that the alpha carbon coordinates are denoised at a faster rate than the the latent variables. 

After the flow matching model generates a pair of ( **x** _[C][α] ,_ **z** ), these are passed through the VAE decoder to produce the final, fully atomistic protein structure and sequence. While the decoder defines a distribution over sequence and coordinates, La-Prote´ına deterministically selects the final output by taking the mean of the Gaussian distribution for the non- _Cα_ -carbon coordinates and the argmax of the categorical distribution’s logits for the amino acid sequence **s** . 

## B.5 ARCHITECTURES 

All three neural networks in La-Prote´ına (encoder, decoder, denoiser) are built upon the architecture of Proteina, which relies on transformers with pair-biased attention mechanisms. The denoiser network additionally conditions on the interpolation times ( _tx, tz_ ) by integrating adaptive layer normalization and output scaling techniques directly into its transformer blocks (Peebles & Xie, 2023). 

## C TEDDYMER DATA 

For Teddymer, we first processed the entire AlphaFold database (AFDB) with TED annotations (Lau et al., 2024a), treating each domain as a chain. Since the database contains about 203M structures, which is extremely large, we filtered the database to retain only the structures belonging to AFDB50, a clustered version of AFDB generated by MMseqs2 at 50% sequence identity (Barrio-Hernandez et al., 2023). We then extracted dimers from the database and filtered those where both chains were annotated by CATH at least up to the C.A.T. level. Finally, we clustered the database to reduce redundancy, resulting in 3,556,223 clusters. The detailed procedure is described as below. 

1. Teddb can be downloaded from foldseek. This database contains 203,057,497 structures and a total of 364,806,077 chains. To provide a smaller version, we generated teddb ~~a~~ fdb50. This database contains 47,180,623 structures and a total of 77,743,546 chains. 

2. Dimers in teddb ~~a~~ fdb50 (123M entries): We extracted 123,606,001 dimers from multimers in teddb ~~a~~ fdb50. Here, a dimer is defined as a pair of chains in which each chain has at least 4 residues within 10 A[˚] of the other in terms of CA-CA distance. To ensure reliable and precise structures, we used CATH annotations. We generated a subset of this dimer database in which both chains (originally domains) are annotated by CATH at least up to the C.A.T. level. The final database contains 10,089,503 dimers. 

3. Clustered dimerdb (3.5M clusters): We clustered the dimer database with GPU-accelerated Foldseek-Multimer (Kallenborn et al., 2025; Kim et al., 2025) using both chain-level structural similarity and interface similarity. This resulted in 3,556,223 clusters: 587,687 nonsingletons and 2,968,536 singletons. The clustering was performed with the following command: foldseek easy-multimercluster teddb ~~a~~ fdb50 ~~d~~ imerdb ~~c~~ ath teddb ~~a~~ fdb50 ~~d~~ imerdb ~~c~~ ath ~~c~~ lustered tmp -c 0.6 –chain-tm-threshold 0.7 –interface-lddt-threshold 0.3 –cluster-mode 0 

From this database, we generate the final _Teddymer_ -based training dataset by filtering for interface length _>_ 10, interface-pAE _<_ 10 and interface-pLDDT _>_ 70, leading to 510.454 cluster reps and 7.112.609 overall datapoints. We only train on the cluster representatives. 

## C.1 COMPARISON TO PROTEIN-PROTEIN INTERFACES FROM PROTEIN DATABANK 

To quantitatively compare the synthetic protein-protein interfaces of Complexa with experimental PDB multimers, we compute 6 metrics on the complex structures. Those metrics include: number of hydrogen bonds across the interface, hydrophobicity of the binder interface, hydrophobicity of the binder surface, shape complementarity of the binder interface, delta Solvent Accessible Surface Area (dSASA) of the binder interface, and the number of binder residues on the interface. We randomly selected 2,000 complexes from both PDB multimers and Teddymer and plot the distributions of the metrics in Fig. 12. On some metrics, we notice slightly more diversity of the PDB data, which is expected as Teddymer was created from the domain-domain interactions of synthetic AFDB 

21 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 219] intentionally omitted <==**

**----- Start of picture text -----**<br>
Teddymer PDB Multimer<br>300<br>600 300<br>200<br>400 200<br>200 100 100<br>0 0 0<br>0 20 40 60 80 0 25 50 75 100 0.00 0.25 0.50 0.75 1.00<br># Interface H-Bonds Binder interface hydrophobicity (%) Binder surface hydrophobicity (%)<br>400<br>200 400<br>100 200 200<br>0 0 0<br>0.0 0.2 0.4 0.6 0.8 0 5000 10000 15000 0 50 100 150 200<br>Binder interface  Binder interface dSASA (Å [2] ) # Binder interface residues<br>shape complementarity<br>Count<br>Count<br>**----- End of picture text -----**<br>


Figure 12: **Experimental vs. synthetic interfaces.** Comparison between Teddymer and PDB multimer on various protein-protein interface metrics. 

monomers. Importantly, we find that there is nonetheless significant overlap in the distributions, indicating that Teddymer can serve as a source of data augmentation when training large-scale protein binder generative models like Complexa. This is aligned with our numerical results and ablations studies (Sec. I.1), which demonstrate that including Teddymer during training dramatically boosts performance. 

## D OTHER DATASETS 

We also create multiple other datasets for training as outlined below; for PDB multimer and PLINDER data, we use cropping to crop and extract binder-target complexes as detailed in Sec. G.5. 

## D.1 PDB DATA 

We utilized the PDB multimer dataset for training protein binder models, with particular emphasis on the multimer aspect to handle not just dimers but complex multi-chain targets. We applied a rigorous three-stage filtering strategy to ensure the quality of PDB data. Firstly, the dataset was processed to only include binders with lengths between 50 and 250 residues and target chains with minimum length of 50 residues. Next, we filtered structures based on crystallographic resolution, retaining only entries with resolution better than 5 A to ensure high-quality structural data.[˚] Thirdly, we leveraged the power of folding models to filter the PDB multimer dataset based on predicted metrics. Specifically, we folded the remaining samples after the second stage of filtering using Boltz2 (Passaro et al., 2025) and computed the ipAE (inter-chain predicted Aligned Error), complex ~~i~~ pLDDT (complex predicted Local Distance Difference Test with interface residues being upweighted), and ipTM (inter-chain predicted Template Modeling score) of the folded complex structures. We then keep only the samples that satisfy _{_ ipAE _≤_ 10 A[˚] _,_ complex ~~i~~ pLDDT _≥_ 0 _._ 8 _,_ ipTM _≥_ 0 _._ 5 _}_ and have _≥_ 1 residue at the predicted interface given 8 A cutoff.[˚] This stage served as an alignment of the training data to the predictive power of the state-of-the-art folding models, because these metrics provide confidence estimates for the accuracy of predicted protein-protein interfaces. We want to emphasize that we included the original PDB structures in the training data and only used the folding model as a filtering tool. The final size of PDB multimer dataset is 45,856 after all filtering stages. 

22 

Published as a conference paper at ICLR 2026 

Table 4: Selected protein targets with their structural information, binding specifications, and data source. 

|**Target Name**|**PDB ID**|**Target Chain & Residues**|**Hotspot Residues**|**Binder Length**|**Source**|
|---|---|---|---|---|---|
|BBF-14|9HAG|A1-112|–|70-250|BindCraft|
|Betv1|AF2 prediction|A1-159|A24|70-185|BindCraft|
|CbAgo (PAZ)|AF2 prediction|A180-276|A268|70-160|BindCraft|
|CD45|AF2 prediction|d1 domain|A1|80-200|BindCraft|
|Claudin1|AF2 prediction|A1-188|A31, A46, A55, A152|80-175|BindCraft|
|CrSAS6|AF2 prediction|A1-145|–|90-200|BindCraft|
|Derf21|AF2 prediction|A1-118|A10|70-185|BindCraft|
|Derf7|AF2 prediction|A1-196|A115|70-185|BindCraft|
|HER2-AAV|1N8Z|C23-268|C165, C170|60-100|BindCraft|
|IFNAR2|2LAG|A1-103|A45, A73, A75, A77, A89, A91|60-175|BindCraft|
|PD-1|AF2 prediction|A1-115|A33, A95, A97, A102|80-150|BindCraft|
|SpCas9|AF2 prediction|A96-174, A306-446|A360|70-150|BindCraft|
|BHRF1|2WH6|A2-158|A65, A74, A77, A82, A85, A93|80-120|AlphaProteo|
|H1|5VLI|A1-50, A76-80, A107-111, A258-322, B1-68, B80-170|B21, B45, B52|40-120|AlphaProteo|
|IL7RA|3DI3|B17-209|B58, B80, B139|50-120|AlphaProteo|
|IL17A|4HSA|A17-29, A41-131, B19-127|A94, A116, B67|50-140|AlphaProteo|
|Insulin|4ZXB|E6-155|E64, E88, E96|40-120|AlphaProteo|
|PD-L1|5O45|A17-132|A56, A115, A123|50-120|AlphaProteo|
|SARS-CoV-2 RBD|6M0J|E333-526|E485, E489, E494, E500, E505|80-120|AlphaProteo|
|TNF-_α_|1TNF|A12-157, B12-157, C12-157|A113, C73|50-120|AlphaProteo|
|TrkA|1WWW|X282-382|X294, X296, X333|50-120|AlphaProteo|
|VEGFA|1BJ1|V14-107, W14-107|W81, W83, W91|50-140|AlphaProteo|



## D.2 PLINDER 

For training small molecule binder models, we employed the PLINDER (Protein-Ligand INteraction Dataset and Evaluation Resource) dataset (Durairaj et al., 2024). Starting with the full PLINDER dataset, we applied similar filtering procedures used by the PLINDER authors for DiffDock training. 

Following the established PLINDER curation protocol, we used their pre-filtered data and applied additional filtering for sanitized SMILES strings and ligands processable by RDKit. The curation process involved identifying small molecules that are not considered PLINDER ligands, including artifacts and single non-hydrogen atom or ion entities. Entities containing single atoms (excluding basic organic elements C, H, N, O, P, S) were retained as auxiliary entities referred to as “ions,” regardless of oxidation state (e.g., Fe[2+] , Xe, Cl _[−]_ ). 

To enrich for biologically and therapeutically relevant ligands, we excluded molecules with fewer than 2 carbons or fewer than 5 non-hydrogen atoms, those that are highly charged (absolute charge _>_ 2), contain long unbranched hydrocarbon linkers ( _>_ 12 atoms), contain unspecified atoms, or are common experimental buffer artifacts. Artifact identification was based on common definitions and included additional buffer reagents while excluding biologically relevant cofactors and sugars. 

Each detected ligand was assigned a unique canonical SMILES representation. For single residue ligands, we used the Chemical Component Dictionary (CCD) for SMILES identification. 

## D.3 AFDB MONOMER PRETRAINING DATA 

We utilized cluster representatives from the AlphaFold Database (AFDB) (Barrio-Hernandez et al., 2023) for both autoencoder training and latent model pretraining. The AFDB monomer data was also incorporated in a mixed manner when training small molecule binders. This dataset was filtered for a minimum average pLDDT of 80 and lengths between 32 and 256. 

## E PROTEIN AND SMALL MOLECULE TARGETS 

For protein targets, we aggregated the 10 protein targets from the main results of AlphaProteo (Zambaldi et al., 2024), including BHRF1, SC2RBD, IL-7RA, PD-L1, TrkA, IL-17A, VEGF-A, insulin, H1 and TNF- _α_ . We then added 12 of the 14 protein targets from BindCraft (Pacesa et al., 2025), including BBF-14, Betv1, CbAgo(PAZ), Claudin1, CrSAS6, Derf21, Derf7, IFNAR2, PD-1 and SpCas9) to create a total set of 22 targets (we excluded the two PD-L1 targets since PD-L1 was already represented in the AlphaProteo targets). Details below in Table 4, for each target we chose the corresponding hotspots and croppings from the relevant papers; if there were multiple hotspot specifications available we chose one of them as listed below in the table. 

23 

Published as a conference paper at ICLR 2026 

Table 5: Selected small molecule targets with their structural information, binding specifications, and data source. 

|**Target Name**|**PDB ID**|**Target Chain**|**Binder Length**|
|---|---|---|---|
|SAM|A|A|100|
|FAD|B|A|100|
|IAI|C|A|100|
|OQO|D|A|100|



From the original publications we exclude H1, IL17A and TNF- _α_ from AlphaProteo from our main benchmarks since none of the methods achieve success in 20h runtime as indicated in the target table. 

This way, we end up with 19 targets in our final benchmarks. For CD45 from BindCraft, the intended hotspots are different domains instead of specific residues, which does not align with the rest of our benchmark; we therefore choose the d1 domain as the specified target and residue A1 as hotspot as indicated in the table. 

For inference time scaling experiments, we consider targets either as easy or hard targets depending on the performance of all generative methods in the fixed sample budget benchmark. Based on the results of the sample budget benchmark (Fig. 20), we choose the following categories: 

- Easy: IFNAR2, BHRF1, BBF14, DerF21, TrkA, PD1, Insulin, DerF7, PDL1, IL7RA, CrSAS6, Claudin1 

- Hard: VEGFA, SpCas9, SC2RBD, CbAgo, CD45, BetV1, HER2-AAV 

For small molecule targets, we adapt the same targets as chosen in RFDiffusion-AllAtom (Krishna et al., 2024) and BoltzDesign1 (Cho et al., 2025) as described in the table below and adopt the benchmark setup of generating 200 structures of length 100 per target. 

## F EVALUATION METRICS 

**Protein target evaluation pipeline:** We generate 200 samples for every target. For each sample, we generate 8 re-designed binder sequences using ProteinMPNN (Dauparas et al., 2022), and call those them _MPNN_ sequences. For models that generate all-atom binders, we additionally generate another 8 re-designed binder sequences with the interface residue identity fixed ( _MPNN-FI_ sequences). The re-designed sequences, plus the self-generated sequence by model ( _Self_ sequences, both _MPNN-FI_ and _Self_ sequences are exclusively to all-atoms models) are then folded by structure prediction model. We used ColabDesign implementation of AF2 for protein-protein complex folding. For this we enable target templating as well as the initial guess option in line with previous work (Bennett et al., 2023) that initialises the AF2 pair representation with the pairwise distances of the designed binder. Inter-chain predicted alignment error (ipAE, _↓_ ), complex predicted local distance difference test (complex ~~p~~ LDDT, _↑_ ), and self-consistent RMSD of the binder (binder ~~s~~ cRMSD, _↓_ ) metrics are then calculated for each folded structure. Next, we apply AlphaProteo (Zambaldi et al., 2024) filters on the best metric values of all sequences in each one of the MPNN/MPNN-FI/Self categories. A sample is considered to be _successful_ in a category if it satisfies all three requirements: 

1. ipAE _<_ 7 A[˚] 

2. complex ~~p~~ LDDT _>_ 0 _._ 9 

3. binder scRMSD _<_ 1 _._ 5 A[˚] 

**Ligand target evaluation pipeline:** We generate 200 samples for every target. For each sample we generate a single re-designed binder sequence with LigandMPNN (Dauparas et al., 2025) ( _MPNN_ sequence) as well as a re-designed binder sequences with the interface (within 6A) residue identity[˚] fixed ( _MPNN-FI_ sequence). The _MPNN_ , the _MPNN-FI_ , and self-generated sequences by model ( _MPNN-FI_ and _Self_ sequences are exclusively to all-atoms models), are then folded by RF3 (Corley et al., 2025) for ligand-protein complex co-folding. A protein-ligand sample is considered to be _successful_ in a category if it satisfies all three requirements: 

1. min ipAE _<_ 2 

2. binder C _α_ scRMSD _<_ 2 A[˚] 

24 

Published as a conference paper at ICLR 2026 

## 3. binder aligned ligand scRMSD _<_ 5 A[˚] 

where min ipAE calculates the minimum entry of the cross-chain elements in the pAE matrix predicted by RF3. The ligand scRMSD is calculated after the complex has been aligned to the binder structure to make sure that the ligand pose/pocket is not altered significantly. 

The successes are clustered by Foldseek (van Kempen et al., 2024) based on the binder structures, and the number of clusters are reported as the unique successes. The novelty metrics is based on the TM-Score (Zhang & Skolnick, 2004), which measures the structural similarity between generated successes and a reference set. TM-Score ranges from 0 to 1 and lower score indicates lower structural similarity hence higher novelty. In this work, we use the PDB database from Foldseek as the reference set. The novelty values reported in Tab. 2 are the averaged TM-Score of all successes for each target. 

**Sampling time:** For each diffusion-based models, we set the sampling batch size as 1 and recorded the sampling time of each sample. For hallucination-based model such as BindCraft and BoltzDesign1, we recorded the sampling time as the time the algorithm took to generate 1 final optimized design. The sampling time of each target was the averaged sampling time of all 200 samples of various length. We set a time limit of 4 hours on 1 NVIDIA A100 GPU for each sample. The sampling time of AlphaDesign sometimes exceeded the time limit for large target complexes. Therefore, the averaged sampling time of AlphaDesign is the averaged sampling time of all finished samples for each target. 

For evaluation of hydrogen bonds, we utilise HBPlus (McDonald & Thornton, 1994) during evaluation and search. For search we also tested tmol (Leaver-Fay et al., 2025), an open-source GPU implementation of the Rosetta energy function (Alford et al., 2017) and calculate the hydrogen bond energy at the interface of binder and target chains via this. 

## G ARCHITECTURE, MODEL, TRAINING AND SAMPLING DETAILS 

In this work we introduce Complexa, an extension of the La-Prote´ına framework to the task of de novo binder design. Complexa operates in a conditional setting: it receives a target protein structure as input and generates a novel, fully atomistic protein binder predicted to interact with that target. Our methodology closely follows La-Prote´ına. We leverage exactly the same VAE architecture, trained on monomeric proteins, to learn a partially latent representation of proteins. The core modification lies in the partially latent flow matching model, which is now trained to generate a binder protein conditioned on a given target. We emphasize that our approach does not generate the full target-binder complex; the target protein serves exclusively as conditioning information. While our neural network architecture processes the binder and target jointly to learn their structural relationship, the generative output of our flow matching model is solely the binder. 

## G.1 DENOISER ARCHITECTURE 

Following La-Prote´ına, our model’s denoiser is built upon a transformer architecture that uses pair-biased attention mechanisms. The denoiser network is designed to process a target protein (coordinates and sequence) alongside a potentially noisy, partially latent representation of a binder ( _α_ -carbon coordinates and latent variables). These inputs are jointly featurized into two tensors: a sequence representation with shape [ _L_ binder + _L_ target _, c_ seq] and a pair representation with shape [ _L_ binder + _L_ target _, L_ binder + _L_ target _, c_ pair]. Intuitively, the sequence representation encodes residue-level features, while the pair representation captures features between pairs of residues (e.g., inter-atomic distances). The transformer blocks iteratively update the sequence representation, with the pair representation used to bias the attention logits through linear layers (Jumper et al., 2021). Following La-Prote´ına, the pair representation remains static throughout the network. While prior work in structural biology has used triangular update layers to refine the pair representation (Lin et al., 2024; Abramson et al., 2024), these layers are computationally and memory-expensive, which severely limits architectural scalability. By omitting them, our model is highly efficient, a property that is particularly advantageous for applying inference-time scaling techniques. We use _c_ seq = 768, _c_ pair = 256, and 14 transformer layers. This leads to a denoiser architecture of _∼_ 160 _M_ parameters. 

Although the denoiser network processes a joint representation of the target and binder, its generative output is the velocity field for the binder. This architectural choice mirrors the approach used for unindexed motif scaffolding in La-Prote´ına. In that context, features corresponding to the structural 

25 

Published as a conference paper at ICLR 2026 

motif were concatenated to the input representation of the protein being generated, yet the model’s output was similarly restricted to the generated scaffold, not the motif itself. 

**Conditioning on diffusion times and CAT embeddings.** The denoiser is conditioned on several inputs beyond the protein structures themselves. First, it receives the diffusion times, _tx_ and _tz_ , which correspond to the noise levels of the binder’s _α_ -carbon coordinates and latent variables, respectively. Following La-Prote´ına, these time values are integrated into the network’s transformer blocks using adaptive layer normalization and output scaling techniques (Peebles & Xie, 2023). Additionally, we condition the model on the structural class of the target and binder proteins using their CAT labels. Each CAT label is mapped to a learnable embedding, which is then incorporated into the network using the same adaptive normalization and output scaling layers, as done by Geffner et al. (2025). 

## G.2 FEATURES USED AS INPUT TO THE DENOISER 

## G.2.1 INITIAL SEQUENCE REPRESENTATION. 

The initial sequence representation is a concatenation of two independently constructed tensors: one for the binder, with shape [ _L_ binder _, c_ seq], and one for the target, with shape [ _L_ target _, c_ seq]. For the binder, the per-residue feature vector is derived from three sources: (i) the raw coordinates of the noisy _α_ -carbons, (ii) the raw values of the noisy latent variables, and (iii) a Fourier embedding of the residue index. These features are concatenated and projected through a linear layer to produce the initial binder feature tensor. For the target, the feature vector is constructed from five sources: (i) a one-hot representation of the amino acid sequence, (ii) the full-atom structure (Atom37 representation), (iii) a binary indicator for hotspot residues, (iv) backbone torsion angles, binned into 20 bins between _−π_ and _π_ , and (v) side chain angles, also binned into 20 bins between _−π_ and _π_ . These are similarly concatenated and passed through a linear layer to yield the target’s feature tensor. Finally, the binder and target sequence representations are concatenated along the length dimension to form a single input tensor of shape [ _L_ binder + _L_ target _, c_ seq]. 

## G.2.2 INITIAL PAIR REPRESENTATION. 

A similar modular construction is used for the initial pair representation, which has a final shape of [ _L_ binder + _L_ target _, L_ binder + _L_ target _, c_ pair]. This tensor is assembled from three distinct sub-tensors: one describing interactions within the binder, one for interactions within the target, and one for the cross-interactions between the binder and target. 

The **binder-binder pair representation** , with shape [ _L_ binder _, L_ binder _, c_ pair], is constructed following La-Proteina. Its features include (i) the relative sequence separation, one-hot encoded and limited to _±_ 64 residues, and (ii) the pairwise distances between the noisy _α_ -carbon coordinates, bucketized into 1 A bins between 1[˚] A and 30[˚] A. These features are concatenated and projected through a linear layer.[˚] 

The **target-target pair representation** , with shape [ _L_ target _, L_ target _, c_ pair], is derived from features that describe intra-target residue pairs. These include: (i) the relative sequence separation, one-hot encoded and limited to _±_ 64 residues, (ii) the pairwise distances between backbone atoms, bucketized into 1A bins between 1[˚] A and 30[˚] A, (iii) a binary chain index (0 if residues are from the same chain, 1[˚] if different), and (iv) a hotspot pair variable (0 if neither residue is a hotspot, 1 if one is, and 2 if both are). These features are concatenated and fed into a linear layer for the target pair representation. 

The **cross-pair representation** , describing binder-target interactions with shape [ _L_ binder _, L_ target _, c_ pair], is built from features capturing inter-protein residue relationships. (Note: these features are analogous to the target-target features but are computed between binder-target residue pairs). They include: (i) the pairwise distances between the binder’s noisy _α_ -carbon coordinates and the target’s backbone atoms, bucketized into 1A bins between 1[˚] A and 30[˚] A, (ii) a binary chain index, and (iii) a hotspot pair[˚] variable (note that there are no hotspots in the binder, therefore in this case this variable can only be 0 or 1). These features are concatenated and fed into a linear layer for the cross-pair representation. 

Finally, these three tensors are assembled into the full initial pair representation that is passed to the network. We note that this feature construction scheme is inherently compatible with multi-chain targets; such targets are simply treated as a single entity, where the chain index feature naturally distinguishes between residues belonging to different chains. 

26 

Published as a conference paper at ICLR 2026 

## G.2.3 SMALL MOLECULES AS CONDITIONING INFORMATION 

Small molecule conditioning largely follows that of protein targets, with the key difference being that we directly featurize the fully atomistic structure, as small molecules do not have a natural sequence representation (Abramson et al., 2024). 

The sequence length of our protein-ligand complexes (binder-ligand pairs) is _L_ binder + _N_ target, where _N_ target is the number of ligand heavy atoms. The protein, or binder, components of both the sequence and pair representations are largely similar to those described in the prior section, with a minor modification: we replace residue indices with binary chain break features. 

The key differences from our protein-target approach lies in how we enable fully atomistic target sequence conditioning and binder-target pair conditioning. Specifically, we focus on featurizing the target and the interactions between the binder and target. 

The target feature vector is constructed from five sources: (i) a one-hot representation of the heavy atom element type, (ii) the full-atom structure ( _N_ target _×_ 3), (iii) heavy atom charges, (iv) graph Laplacian positional encoding (Cao et al., 2025; Wang et al., 2023), and (v) one-hot representation of the atom name (Abramson et al., 2024). These features are concatenated and passed through a linear layer to yield the target’s feature tensor of shape [ _N_ target _, c_ seq], which is then concatenated with that of the binder along the sequence dimension. 

Similar to protein targets, the pair tensor is assembled from interactions within the binder, interactions within the target, and cross-interactions between the binder and target. 

The **target-target pair representation** , with shape [ _N_ target _, N_ target _, c_ pair], is derived from features that describe intra-target atom pairs, including (i) pairwise distances between all atoms bucketized into 1 A[˚] bins between 1 A[˚] and 30 A[˚] , (ii) the bond adjacency matrix, and (iii) the bond order matrix to indicate how atoms are bonded, if at all. These features are concatenated and fed through a linear layer to obtain the target pair representation. 

The **cross-pair representation** , describing binder-target interactions with shape [ _L_ binder _, N_ target _, c_ pair], is built from features capturing inter-chain residue relationships, specifically the protein binder backbone (N-CA-C-CB)-ligand target pairwise distances. These features are concatenated and fed into a linear layer for the cross-pair representation. The binder-binder, binder-target, and target-target pair representations are then combined to obtain a final shape of [ _L_ binder + _N_ target _, L_ binder + _N_ target _, c_ pair]. 

## G.3 TRAINING 

**Time sampling distributions.** We follow the time sampling distribution from Eq. (8) in La-Prote´ına. 

**Data centering / translation noise.** During training, we center the complex so that the target lies at the origin. However, if we directly add noise to the binder using linear interpolation, **x** _[C] tx[α]_ = _tx_ **x** _[C][α]_ + (1 _− tx_ ) **x** _[C]_ 0 _[α]_ with random Gaussian noise **x** _[C]_ 0 _[α]_[, then the center of mass becomes] _[ C]_[(] **[x]** _t[C] x[α]_[) =] _txC_ ( **x** _[C][α]_ ) + (1 _− tx_ ) _C_ ( **x** _[C]_ 0 _[α]_[) =] _[ t][x][C]_[(] **[x]** _[C][α]_[)][, where] _[ C]_[(] _[·]_[)][ denotes the center of mass.][In this setting,] the center of the clean binder can be trivially recovered asallows the model to bypass learning how to position the binder relative to the target in a generalizable _C_ ( **x** _[C][α]_ ) = _C_ ( **x** _[C] tx[α]_[)] _[/t][x]_[.][This shortcut] way. Such an issue does not arise in monomer generation, where the model only needs to learn protein structure without reasoning about global placement (Geffner et al., 2025). To mitigate this problem, we perturb the binder’s _Cα_ coordinates with a random global translation _d ∼ p[d]_ 0[=] _[ N]_[(] _[d][|]_[0] _[, c]_[2] _d_[)][ during interpolation (we set] _[ c][d]_[= 0] _[.]_[2][ nm).][The interpolated states then become] **x** and _[C] tx[α] p_[=] **[z]** 0 _[ t]_[=] _[x][ N]_ **[x]** _[C]_[(] _[α]_ **[z]**[ +(1][0] _[|]_ **[0]** _[,]_ **[ I]** _[−]_[)][.] _[t]_[During training, the model predicts velocities relative to this globally perturbed] _[x]_[)(] **[x]** 0 _[C][α]_ + _d_ **1** ) _,_ **z** _tz_ = _tzE_ ( **x** )+(1 _− tz_ ) **z** 0 _,_ with priors _p[C]_ 0 _[α]_ = _N_ ( **x** _[C]_ 0 _[α][|]_ **[0]** _[,]_ **[ I]**[)] noise. This explicit _translation noise_ breaks the aforementioned shortcut and forces the model to reason about the binder’s global positioning. Conceptually, this can be viewed as applying an additional diffusion or flow-matching process over the binder’s center of mass, gradually moving it toward the correct global position. From a Fourier perspective, standard flow and diffusion models generate low-frequency components first (Falck et al., 2025), and global translation corresponds to the lowest-frequency mode. By injecting translation noise, we force the model to refine the global position throughout generation, a technique related to prior work (Ahern et al., 2025). 

27 

Published as a conference paper at ICLR 2026 

## G.3.1 STAGEWISE TRAINING 

This section describes the main choices regarding model training. Full training hyperparameters details can be found in Tab. 14. All models are trained using Adam (Kingma, 2014). 

**Training VAE.** We train the VAE in two stages. First, on the AFDB monomer pretraining dataset (Sec. D.3) for 500k steps on 16 NVIDIA A100-80GB GPUs. Besides pretraining on synthetic monomer data, in a second stage we also finetune it on a realistic PDB dataset. The dataset is constructed by extracting single chains from monomers and multimers with max. 10 oligomeric states from PDB. We filter out chains shorter than 50, longer than 256, or resolution worse than 5.0A,[˚] with over 50% loops or with radius of gyration over 3.0A. This results in a dataset with 110,976[˚] chains. We fine-tune the VAE on this dataset for 40k steps on 16 GPUs with batch size 16 per GPU. 

**Training Latent Diffusion for Protein Targets.** We also use a two-stage approach to train the partially latent flow matching model. In the first stage we train on the AFDB monomer pretraining dataset for 540K steps on 32 NVIDIA A100-80GB GPUs (in this stage there is no target). On the second stage we further fine-tune the model checkpoint for 290K steps using 96 NVIDIA A100-80GB GPUs on the mixture of Teddymer and PDB dataset, filtered as detailed in App. C and App. D.1. The mixture coefficient of Teddymer and PDB is 8:2. We also fine-tune the same model checkpoint from the first stage on Teddymer-only data with additional CAT label conditioning. The CAT-conditioning model is fine-tuned on Teddymer dataset for 200K steps with 96 NVIDIA A100-80GB GPUs. 

**Stagewise Training for Small Molecule Targets.** In contrast to protein targets, we employ a 3-stage training protocol for ligand conditioning. In the first stage, we pretrain our VAE on AFDB monomers with lengths in the range [32 _,_ 512] for 140K steps on 32 NVIDIA A100-80GB GPUs. We increase the maximum length from the protein target variant due to our filtered PLINDER subset having an average system size of 400. In the second stage, we train the partially latent flow matching model on the same AFDB subset for 270K steps on 48 NVIDIA A100-80GB GPUs. In the third and final stage, we leverage LoRA (Hu et al., 2022) fine-tuning on a mixture of AFDB monomers and PLINDER protein-ligand complexes cropped to a length of 512 for 60K steps on 96 NVIDIA A100-80GB GPUs. Additionally, we mask out all ligand target features 50% of the time to prevent overfitting to the ligand due to the low ligand diversity of the training data. 

## G.4 SAMPLING 

For all protein and ligand targets we follow the same sampling algorithm used by La-Prote´ına (see Sec. B.4), using 400 steps to simulate the corresponding SDEs, the same Langevin scaling terms _βx_ ( _tx_ ) and _βz_ ( _tz_ ), noise scaling factors _ηx_ = 0 _._ 1 and _ηz_ = 0 _._ 1, and the exponential schedule for the binder’s alpha carbon coordinates and the quadratic schedule for its latent variables. To align with the translation noise perturbing scheme in training, during inference we also sample a global translation noise _d ∼ p[d]_ 0[=] _[ N]_[(] _[d][|]_[0] _[, c]_[2] _d_[)][ with] _[ c][d]_[= 0] _[.]_[2][ nm, and add it to the initial noisy structure.] 

**CAT-Conditioned Sampling.** We follow Prote´ına to provide CAT labels during inference to support CAT conditioning. In this work, we only consider C-level conditioning for generation, _i.e._ , Mainly Alpha, Mainly Beta and Mixed Alpha Beta. Visualizations are shown in Fig. 6 and Fig. 32. 

## G.5 CROPPING 

Protein samples were cropped using a hierarchical procedure designed to preserve binding interfaces while limiting the number of residues for model input. The process operated as follows: 

For binder chain selection, residues at intermolecular interfaces were identified based on backbone C _α_ distances, using an 8.0 A[˚] cutoff to define interface contacts. One interface residue was then selected at random as a _binder seed_ , and the chain containing this residue was designated the binder chain. All other chains were considered target chains. 

After that, a contiguous subsequence of the binder chain was extracted. The subsequence length was randomly chosen between 1 and 250 residues, and the binder seed residue was required to lie within this subsequence. No additional flanking residues were enforced on either side of the seed residue. 

28 

Published as a conference paper at ICLR 2026 

## **Algorithm 1** Protein Binder Best-of-N Sampling 

1: **Input:** Model _p[ϕ]_ , success criterion function _S_ ( _·_ ), number of samples _N_ 

- 2: **Output:** Set of successful designs _S_ 

- 3: Initialize success set _S ←∅_ 

- 4: **for** _i_ = 1 **to** _N_ **do** 

5: Generate candidate ( **x** _[C][α] ,_ **z** ) _i ∼ p[ϕ]_ ( **x** _,_ **z** ) 6: Decode ( **x** _[C][α] ,_ **z** ) _i_ into structure-sequence tuple ( **x** _i,_ **s** _i_ ) 7: Fold and score to compute metrics for ( **x** _i,_ **s** _i_ ) 8: **if** _S_ ( **x** _i,_ **s** _i_ ) = True **then** 9: Add ( **x** _i,_ **s** _i_ ) to _S_ 10: **end if** 11: **end for** 12: **Return:** _S_ 

Then, cropping of the target chains was performed in two sequential stages: 

- **Spatial cropping:** Candidate target residues were identified as those lying within 15 A of any[˚] residue in the cropped binder subsequence. 

- **Contiguous cropping:** From these candidates, contiguous stretches of residues were selected to fit into the remaining budget. At least 50 target residues were retained, and when more residues were available than required, those closest to the binder subsequence were prioritized. 

Globally, the combined binder and target were restricted to a maximum of 500 residues in total. The number of target chains was not limited, and the cropped structure retained atomic coordinates. 

This procedure ensured that cropped protein samples emphasized interfacial regions while maintaining a controlled and computationally tractable input size for model training. 

In the case of small molecules, we perform a spatial cropping similar to AF3 (Abramson et al., 2024) and use a modified implementation of the atomworks transform (Corley et al., 2025). First, we perform the standard spatial crop until a system size of 512 (binder residues + ligand heavy atoms). We then identify all connected components in the binder and discard any fragment with length _<_ 20 that has no atom in that fragment within 15 A of the ligand.[˚] 

## H INFERENCE-TIME OPTIMIZATION METHOD DETAILS 

In the following, we explain our inference-time optimization approaches in detail, provide algorithms, and describe how the methods are adapted for protein binder generation in Complexa and differ from their typical implementations in the literature. 

## H.1 BEST-OF-N SAMPLING 

Best-of-N sampling is the simplest form of inference-time scaling. We generate _N_ independent samples from the generative model, evaluate each using a folding model, and return the subset of designs that meet pre-defined success criteria. In practice, we gradually increase the total number of generated samples _N_ up to a maximum of 51,200. Generation is performed in batch mode, while evaluation (folding and scoring) is run in single-sample inference mode following the implementation of ColabDesign and RF3. Sampling is stopped early if the wall-clock time limit is reached. Pseudocode of the algorithm is shown in Algorithm 1. 

## H.2 BEAM SEARCH 

Beam search is a structured inference-time search strategy that balances exploration and exploitation by maintaining a fixed-size set of the top _N_ partial trajectories, referred to as the _beam_ . Starting from _N_ independent noise samples at _tx_ = 0 _, tz_ = 0, the algorithm proceeds iteratively by advancing each trajectory by _K_ denoising steps. At each search step, every trajectory in the beam is branched _L_ times, yielding _N × L_ intermediate candidates. These candidates form the set _Ctx_ +∆ _tKx[,t][z]_[+∆] _[t][K] z_[=] 

29 

Published as a conference paper at ICLR 2026 

**Algorithm 2** Protein Binder Beam Search with Reward Approximation 

1: **Input:** Generative model _p[ϕ]_ , success criterion function _S_ ( _·_ ), reward function _R_ ( _·_ ), beam width _N_ , branch factor _L_ , denoising step length _K_ 

2: **Output:** Set of successful designs _S_ 

3: Initialize success set _S ←∅_ 5:4: **while** Initialize beam _tx <_ 1 or _B tz←{<_ 1( **dox** _[C] tx[α]_ =0 _[,]_ **[ z]** _[t] z_[=0][)] _[i][}][N] i_ =1 // _N_ initial noise samples 6: Initialize candidate set _C ←∅_ 7: **for** each state ( **x** _[C] tx[α][,]_ **[ z]** _[t] z_[)][ in beam] _[ B]_ **[ do]** 8: **for** _j_ = 1 **to** _L_ **do** 9: Run denoising for _K_ steps with _p[ϕ]_ to obtain intermediate state ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] 10: Roll out from ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)][ to][ (] _[t][x]_[= 1] _[, t][z]_[= 1)][ to get clean sample][ (] **[x]** _[,]_ **[ s]**[)] 11: Compute reward _r_ = _R_ ( **x** _,_ **s** ) 12: Add ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K][, r]_[)][ to candidate set] _[ C]_ 13: **if** _S_ ( **x** _,_ **s** ) = True **then** 14: Add ( **x** _,_ **s** ) to success set _S_ 15: **end if** 16: **end for** 17: **end for** 18: Update beam: _B ←_ Top _N_ ( _C_ ) by reward 19: Update time index _tx ← tx_ + ∆ _t[K] x_[,] _[ t][z][←][t][z]_[+ ∆] _[t][K] z_ 20: **end while** 21: // Evaluate final beam 22: **for** each state ( **x** _[C][α] ,_ **z** ) in beam _B_ **do** 23: Decode ( **x** _[C][α] ,_ **z** ) into structure–sequence pair ( **x** _,_ **s** ) 24: Compute reward _r_ = _R_ ( **x** _,_ **s** ) 25: **if** _S_ ( **x** _,_ **s** ) = True **then** 26: Add ( **x** _,_ **s** ) to success set _S_ 27: **end if** 28: **end for** 29: **Return:** _S_ 

_NL_ �( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] _[i]_ � _i_ =1[, where][ ∆] _[t] x[K]_[and][ ∆] _[t][K] z_[correspond to a block of] _[ K]_[discretized denoising] steps for both backbones and latent states. We then approximate the rewards of these candidates, for example using _f_ ipAE or _f_ H-Bond, and select the top _N_ candidates to form the updated beam. This procedure is repeated until fully denoised samples are obtained. 

In contrast to prior work (Fernandes et al., 2025; Ramesh & Mardani, 2025), we do not use Tweedie’s formula to estimate rewards from one-shot denoising predictions, as intermediate states are too noisy for direct evaluation. Instead, we roll out all candidates to fully denoised samples using low-temperature sampling (Geffner et al., 2025; 2026). Different from standard beam search, instead of discarding these clean samples simulated during reward estimation, we add them into the success set if they meet the criteria. This significantly improves the total number of successes. 

In practice, we set _N_ = 4, _L_ = 4, and use 400 discretized denoising steps following the LaProteina schedule, with _K_ = 100 steps per beam search update. To further scale inference-time compute, the entire beam search procedure is repeated multiple times until the wall-clock time limit is reached. Pseudo-code of the algorithm is shown in Algorithm 2. 

## H.3 FEYNMAN–KAC STEERING (FK STEERING) 

Feynman–Kac Steering (FK Steering) (Singhal et al., 2025) is a flexible framework for guiding diffusion-based generative models with arbitrary reward functions. The key idea is to sample from a _tilted distribution_ that up-weights high-reward samples and down-weights low-reward samples: _p_ ˜( **x** _,_ **s** ) _∝ p[ϕ]_ ( **x** _,_ **s** ) exp _{β R_ ( **x** _,_ **s** ) _}_ , where _R_ ( **x** _,_ **s** ) is the reward and _β_ is an inverse temperature controlling the bias toward high-reward trajectories. Instead of relying on fine-tuning or gradient- 

30 

Published as a conference paper at ICLR 2026 

## **Algorithm 3** Protein Binder Feynman–Kac Steering with Reward Approximation 

1: **Input:** Generative model _p[ϕ]_ , success criterion _S_ ( _·_ ), reward function _R_ ( _·_ ) 

2: **Input:** Beam width _N_ , branch factor _L_ , denoising step length _K_ , inverse temperature _β_ 

3: **Output:** Set of successful designs _S_ 

4: Initialize success set _S ←∅_ 6:5: **while** Initialize beam _tx <_ 1 or _B tz←{<_ 1( **dox** _[C] tx[α]_ =0 _[,]_ **[ z]** _[t] z_[=0][)] _[i][}][N] i_ =1 // _N_ initial noise samples 7: Initialize candidate set _C ←∅_ 8: **for** each state ( **x** _[C] tx[α][,]_ **[ z]** _[t] z_[)][ in beam] _[ B]_ **[ do]** 9: **for** _j_ = 1 **to** _L_ **do** 10: Run denoising for _K_ steps with _p[ϕ]_ to obtain intermediate state ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] 11: Roll out from ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)][ to][ (] _[t][x]_[= 1] _[, t][z]_[= 1)][ to get clean sample][ (] **[x]** _[,]_ **[ s]**[)] 12: Compute reward _r_ = _R_ ( **x** _,_ **s** ) 13: Add ( **x** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K][, r]_[)][ to candidate set] _[ C]_ 14: **if** _S_ ( **x** _,_ **s** ) = True **then** 15: Add ( **x** _,_ **s** ) to success set _S_ 16: **end if** 17: **end for** 18: **end for** 19: Compute sampling probabilities for candidates _c ∈C_ : exp _{β R_ ( _c_ ) _} p_ ( _c_ ) = � _c[′] ∈C_[exp] _[{][β R]_[(] _[c][′]_[)] _[}]_ 20: Sample _N_ candidates from _C_ according to _p_ ( _c_ ); update beam _B ←_ sampled candidates 21: Update time index _tx ← tx_ + ∆ _t[K] x_[,] _[ t][z][←][t][z]_[+ ∆] _[t][K] z_ 22: **end while** 23: // Evaluate final beam 24: **for** each state ( **x** _[C][α] ,_ **z** ) in beam _B_ **do** 25: Decode ( **x** _[C][α] ,_ **z** ) into structure–sequence pair ( **x** _,_ **s** ) 26: Compute reward _r_ = _R_ ( **x** _,_ **s** ) 27: **if** _S_ ( **x** _,_ **s** ) = True **then** 28: Add ( **x** _,_ **s** ) to success set _S_ 29: **end if** 30: **end for** 31: **Return:** _S_ 

based guidance, FK Steering uses a particle-based inference-time procedure inspired by Feynman– Kac interacting particle systems (FK-IPS) (Moral, 2004; Vestal et al., 2008). Multiple stochastic diffusion trajectories ( _particles_ ) are simulated in parallel, scored using intermediate reward potentials, and resampled according to their potentials at intermediate steps. This resampling eliminates lowreward particles and preferentially propagates high-reward trajectories, making it effective even when high-reward samples are rare under the original generative model. 

In practice, FK Steering can be implemented similarly to beam search, but instead of selecting the top- _N_ candidates deterministically, _N_ particles are resampled according to probabilities computed from their rewards. Here we use the same hyperparameters as our beam search ( _N_ = 4, _L_ = 4, _K_ = 100), and set the inverse temperature to _β_ = 10 to strongly favor high-reward trajectories. Pseudo-code of the algorithm is shown in Algorithm 3. H.4 MONTE CARLO TREE SEARCH (MCTS) 

Monte Carlo Tree Search (MCTS) (Coulom, 2006) is an algorithm that incrementally builds a search tree by simulating possible future outcomes. Each iteration consists of four steps: _selection_ , where the tree is traversed with a strategy to balance exploration and exploitation (Kocsis & Szepesvari´ , 2006); _expansion_ , where a new node for an unexplored action is added; _simulation_ , where a rollout estimates the expected reward from that state; and _backpropagation_ , where the results are propagated 

31 

Published as a conference paper at ICLR 2026 

## **Algorithm 4** Protein Binder MCTS with Stochastic Expansion 

1: **Input:** Generative model _p[ϕ]_ , success criterion _S_ ( _·_ ), reward _R_ ( _·_ ), number of simulations _N_ sim, roll-out length _K_ , exploration probability _ϵ_ 

2: **Output:** Set of successful designs _S_ 

3: Initialize success set _S ←∅_ 

4: Initialize root node _v_ cur _←_ ( **x** _[C] tx[α]_ =0 _[,]_ **[ z]** _[t] z_[=0][)] 5: Initialize global time indices _tx, tz ←_ 0 6: **while** _tx <_ 1 or _tz <_ 1 **do** 7: **for** simulation _s_ = 1 **to** _N_ sim **do** 8: Set node _v ← v_ cur 9: Initialize local simulation time _t_[sim] _x[, t]_[sim] _z ← tx, tz_ 10: **while** _t_[sim] _x <_ 1 or _t_[sim] _z <_ 1 **do** 11: **if** With probability _ϵ_ or if _v_ has no children / near _t_ = 1 **then** 12: Expand new child by running _K_ denoising steps as _v_ new with our model _p[ϕ]_ : 13: ( **x** _[C] t_[sim] _x[α][,]_ **[ z]** _[t] z_[sim][)] _[ →]_[(] **[x]** _t[C]_[sim] _x[α]_[+∆] _[t][K] x[,]_ **[ z]** _[t] z_[sim][+∆] _[t][K] z_[)] 14: Add _v_ new to the children set of node _v_ . 15: **else** 16: Select child of _v_ with highest UCB score as _v_ new 17: **end if** 18: _v ← v_ new 19: Update local simulation time _t_[sim] _x ← t_[sim] _x_ + ∆ _t[K] x_[,] _[ t]_[sim] _z ← t_[sim] _z_ + ∆ _t[K] z_ 20: **end while** 21: Decode fully denoised state ( **x** _[C] t_[sim] _x[α][,]_ **[ z]** _[t] z_[sim][)] _[ →]_[(] **[x]** _[,]_ **[ s]**[)] 22: Compute reward _r_ = _R_ ( **x** _,_ **s** ) 23: **if** _S_ ( **x** _,_ **s** ) = True **then** 24: Add ( **x** _,_ **s** ) to success set _S_ 25: **end if** 26: Backpropagate reward _r_ to update statistics of ancestor nodes 27: **end for** 28: Move current node _v_ cur to child with highest expected reward 29: Update global time indices _tx ← tx_ + ∆ _t[K] x[, t][z][←][t][z]_[+ ∆] _[t][K] z_ 30: **end while** 

31: **Return:** _S_ 

back up the tree to update visit counts and reward estimates. Repeating this process focuses the search on promising actions, making MCTS effective for complex tasks (Granter et al., 2017). 

Monte Carlo Tree Diffusion (Yoon et al., 2025; Ramesh & Mardani, 2025) treats the denoising process as a tree, where each node corresponds to a partial latent state ( **x** _[C] tx[α][,]_ **[ z]** _[t] z_[)][.][Starting from] the root node at _tx_ = _tz_ = 0, the algorithm iteratively selects, expands, and evaluates trajectories while balancing exploration and exploitation (via a exploration constant _C_ ) with a modified Upper Confidence Bound (UCB) score: 

**==> picture [394 x 52] intentionally omitted <==**

where ( **x** _[C] tx[α][,]_ **[ z]** _[t] z_[)] _[i]_[denotes][the][parent][state][of][(] **[x]** _[C] tx[α]_ +∆ _t[K] x[,]_ **[ z]** _[t][z]_[+∆] _[t] z[K]_[)] _[i]_[and] _[V]_[ (] _[·]_[)][counts][how][often][a] (noisy) partially latent state has already been visited during previous searches. Empirically, each node maintains a set of children representing possible next states. When expanding a leaf node, several denoising steps are performed to generate a new child, which is then added to the node’s children set. For every node, we record both the visit count and the average reward obtained after visiting that node. Once a trajectory is fully simulated to completion, its final reward is backpropagated to all ancestor nodes, updating their visit counts and average rewards to guide future search decisions. 

In classical MCTS with a finite action space, each node has a fixed number of children (branching factor _L_ ), and the search iteratively explores these discrete options. However, in flow matching, the 

32 

Published as a conference paper at ICLR 2026 

state space is effectively continuous and unbounded, making traditional MCTS with a fixed branching factor inefficient. To address this, our implementation merges selection and expansion into a single stochastic decision at each node. At each step, with probability _ϵ_ , a new child is expanded by running _K_ denoising steps from the current node; with probability 1 _− ϵ_ , the child with the highest expected reward is selected. If the current node has no children or the next step reaches _tx_ = _tz_ = 1, a new child is always expanded. Once the current node reaches ( _tx, tz_ ) = 1, it will be decoded into a structure–sequence pair ( **x** _,_ **s** ), and the reward is computed. This reward is then backpropagated to all ancestor nodes to update visit counts and expected rewards. Fully denoised states meeting the success criteria are added to a success set _S_ , similar to beam search. 

Here, the probability _ϵ_ plays a role analogous to _L_ : instead of deterministically expanding every possible child, we stochastically control the growth of the tree. Specifically, if a node is visited _V_ times, it will have, in expectation, _V · ϵ_ children over the course of the search. Thus, _ϵ_ acts as a soft, probabilistic branching factor, balancing between aggressive exploration (large _ϵ_ ) and focused refinement of promising states (small _ϵ_ ). The constant _C_ , by contrast, governs the exploration-exploitation trade-off among the children that have already been expanded. A larger _C_ encourages exploration of less-visited children, while a smaller _C_ prioritizes selecting the currently best-performing states based on their rewards. Together, _ϵ_ and _C_ jointly determine the behavior of the search. 

Another advantage of the modified stochastic MCTS is its _compatibility with batched inference_ . In practice, our neural network implementation only supports denoising a batch of samples at the same time step. In standard MCTS, different trajectories in the search tree may be at different time steps, making it difficult to perform batched denoising efficiently. By using the same _ϵ_ across all states in a batch, our algorithm ensures that the denoising steps for multiple nodes can be executed in parallel, even when expanding different children stochastically. This design not only preserves the exploration–exploitation behavior of MCTS but also maintains the computational efficiency required for diffusion models that rely on synchronized batched evaluation. 

In practice, we set _K_ = 100, _ϵ_ = 0 _._ 5, _C_ = 1 _._ 0, and run _N_ sim = 20 simulations per decision step. After each round of simulations, the current node is moved to the child with the highest expected reward, and the global time indices _tx, tz_ are updated to match the selected child. This procedure repeats until the state reaches ( _tx, tz_ ) = 1, producing a set of successful fully denoised states. Pseudo-code of the algorithm is presented in Algorithm 4. 

## H.5 GENERATE & HALLUCINATE (G&H) 

In addition to search-based inference methods, we explore a simpler approach that combines generative initialization with sequence refinement, which we call _Generate & Hallucinate (G&H)_ . We first generate candidate binder sequences using our generative model, and then refine these sequences using the BindCraft hallucination framework (Pacesa et al., 2025). 

BindCraft optimizes binder sequences using the ColabDesign implementation of AlphaFold2 (AF2), minimizing a multi-term loss that accounts for binder confidence, interface confidence, predicted alignment errors (pAE) within the binder and between binder and target, residue contact constraints, radius of gyration, backbone helicity, and optional termini constraints. Gradients are backpropagated through AF2 to iteratively update the sequence, with loss weights set according to the original BindCraft. The number of recycles in AF2 prediction is set to 3 to ensure accurate approximation. 

After generating sequences with our model, BindCraft is initialized in “wild type” mode using the generated sequence and refines it through staged optimization. We focus on the last three stages, which are used in our implementation: 

- **Stage 2 (Softmax normalization):** Sequence logits are converted to probabilities via softmax with temperature annealing, softmax(logits _/T_ ), where the temperature _T_ decreases over iterations as _T_ = 1 _×_ 10 _[−]_[2] + (1 _−_ 1 _×_ 10 _[−]_[2] ) _·_ (1 _−_ (step + 1) _/_ iterations). Learning rates are scaled according to this schedule. This stage runs for 45 iterations. 

- **Stage 3 (Straight-through estimator):** One-hot discrete representations are used for forward passes while gradients are backpropagated through softmax. This allows refinement of discrete sequences while maintaining differentiability. This stage runs for 5 iterations. 

- **Stage 4 (Discrete sequence optimization):** Sequences are fully discretized. Random mutations are sampled from the softmax distribution of the previous stage, and only mutations that 

33 

Published as a conference paper at ICLR 2026 

Table 6: **Translation noise and Teddymer ablation studies.** average unique successes and the number of times each method ranks best across 19 targets. Results are shown for Complexa, and variants without Teddymer data and without translation noise. 

|hout translation noise.|||
|---|---|---|
|Model|# Unique Successes_↑_|# Times Best Method_↑_|
||Self<br>MPNN-FI<br>MPNN|Self<br>MPNN-FI<br>MPNN|
|Complexa|**9.10**<br>**13.5**<br>**14.4**|**19**<br>**13**<br>**14**|
|Complexa w/o Teddymer|0.15<br>1.68<br>3.84|0<br>0<br>0|
|Complexa w/o Translation Noise|1.47<br>3.89<br>3.73|0<br>6<br>5|



Table 7: **Translation noise and Teddymer ablation studies (detailed results).** Unique successes across 19 targets for Complexa and its variants without Teddymer data or translation noise, evaluated with different sequence redesign methods. Results are visualized in Fig. 13. 

|**Target**|**Complexa**|**Complexa w/o Teddymer**|**Complexa w/o Translation Noise**|
|---|---|---|---|
||MPNN<br>MPNN-FI<br>Self|MPNN<br>MPNN-FI<br>Self|MPNN<br>MPNN-FI<br>Self|
|PD-L1|16<br>14<br>9|8<br>4<br>0|1<br>4<br>1|
|BHRF1|26<br>29<br>21|18<br>7<br>2|28<br>28<br>14|
|IFNAR2|51<br>52<br>39|5<br>2<br>0|4<br>2<br>0|
|BBF14|24<br>25<br>20|12<br>10<br>0|4<br>4<br>0|
|DerF7|24<br>16<br>10|7<br>0<br>0|1<br>2<br>2|
|DerF21|35<br>31<br>22|5<br>4<br>1|3<br>4<br>1|
|PD1|27<br>21<br>15|2<br>0<br>0|6<br>4<br>4|
|Insulin|16<br>20<br>8|1<br>0<br>0|3<br>1<br>0|
|IL7RA|6<br>12<br>6|2<br>2<br>0|1<br>0<br>0|
|Claudin1|4<br>4<br>2|0<br>0<br>0|2<br>0<br>0|
|CrSAS6|12<br>8<br>3|4<br>1<br>0|0<br>1<br>0|
|TrkA|25<br>20<br>16|4<br>1<br>0|3<br>4<br>0|
|SC2RBD|0<br>0<br>0|0<br>0<br>0|1<br>1<br>0|
|CbAgo|0<br>0<br>0|0<br>0<br>0|1<br>2<br>0|
|CD45|0<br>0<br>0|2<br>0<br>0|3<br>3<br>0|
|BetV1|0<br>0<br>0|1<br>0<br>0|2<br>1<br>2|
|HER2-AAV|0<br>0<br>0|0<br>0<br>0|0<br>0<br>0|
|SpCas9|3<br>4<br>1|0<br>0<br>0|2<br>7<br>1|
|VEGFA|5<br>2<br>1|0<br>1<br>0|2<br>3<br>1|



improve the design loss are retained. The number of mutations per iteration is proportional to the binder length (0 _._ 01 _×_ binder length). This stage is performed for 15 iterations. 

In our implementation, generative samples are refined using either (i) stages 2+3+4 or (ii) stage 4 alone. In the main paper, we use (ii) as our optimization method and we show a comparison between the two choices in Sec. I.3. This approach provides a simple and computationally efficient combination of generative initialization with principled hallucination-based sequence refinement, and can be flexibly integrated with any of the search algorithms described above. 

## I ABLATION STUDIES AND ADDITIONAL EXPERIMENTS 

In this section, we present our ablation studies and additional experimental results. We perform two experiments to assess the importance of two core choices in our Complexa model training: the impact of the Teddymer training data in Sec. I.1, and translation noise in Sec. I.2. We also explore different choices of using BindCraft optimization stages in Generate and Hallucinate in Sec. I.3. Finally, we provide detailed results for designing binders for very challenging targets in Sec. I.4, generative model benchmark results in Sec. I.5, inference-time scaling results across all targets in Sec. I.6 and Sec. I.7, and interface hydrogen-bond optimization results for all targets in Sec. I.8. 

## I.1 ABLATION EXPERIMENT: TRAINING WITHOUT TEDDYMER 

To assess the impact of Teddymer on model performance, we conduct an ablation study in which the model is trained only on the PDB data described in Sec. D.1. All other model configurations and training hyperparameters are kept identical to the base Complexa; only the dataset is changed. The model is trained for 235k steps with 64 GPUs and batch size 6 per GPU and evaluated using the same protocol as the base model. Overall results are reported in Tab. 6, per-target results are shown in 

34 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 295] intentionally omitted <==**

**----- Start of picture text -----**<br>
Complexa Complexa w/o Teddymer Complexa w/o Translation Noise<br>50 MPNN<br>40<br>30<br>20<br>10<br>0<br>50 MPNN-FI<br>40<br>30<br>20<br>10<br>0<br>40<br>Self<br>30<br>20<br>10<br>0<br>IFNAR2BHRF1 BBF14DerF21 TrkA PD1 Insulin DerF7 PDL1 IL7RA CrSAS6Claudin1VEGFASpCas9SC2RBDCbAgo CD45 BetV1HER2_AAV<br>Unique successes<br>Unique successes<br>Unique successes<br>**----- End of picture text -----**<br>


Figure 13: **Translation noise and Teddymer ablation studies.** Unique successes of different Complexa variants (base, without Teddymer data, and without translation noise) on easy targets (left of the dashed line) and hard targets (right of the dashed line). 

Tab. 7 and visualized in Fig. 13. As clearly shown, the number of unique successes drops significantly across most targets, demonstrating the critical importance of including Teddymer in training. 

## I.1.1 TEDDYMER ABLATION WITH SEPARATE FOLDING MODELS FOR SCORING 

Teddymer is derived from structures from the AFDB (Varadi et al., 2021), which were predicted using AlphaFold2 (Jumper et al., 2021), and our main in-silico success criteria use ipAE scores calculated with the ColabDesign implementation (Ovchinnikov et al., 2025) of AlphaFold2-Multimer (Evans et al., 2022) (following Zambaldi et al. (2024)). To alleviate concerns that we are overly relying on AlphaFold2-type models for both data creation (Teddymer) and model evaluation, we additionally assess the benefit of including Teddymer in the training data by evaluating two variants of our model (training with and without Teddymer) with distinct third-generation structure prediction models RosettaFold-3 (Corley et al., 2025) (RF3) and Boltz-2 (Passaro et al., 2025), instead of AlphaFold2Multimer. In other words, we are repeating the Teddymer ablation study using ipAE scores from RF3 and Boltz-2 for evaluation, applied to the same generated binders as before. See detailed per target unique success results in Fig. 14 for Boltz-2 and Fig. 15 for RF3. The aggregated results across all targets are in Tab. 8 for Boltz-2 and Tab. 9 for RF3. Multiple sequence alignments (MSAs) (Steinegger & Soding¨ , 2017) are used for the targets when folding with Boltz-2. Template conditioning is used for targets when folding with RF3. We use the same threshold values for all metrics described in Sec. F to filter for success. We find through this additional ablation study that training on Teddymer shows clear benefits, even when evaluating with either RF3 or Boltz-2, thereby alleviating concerns about relying too much on AlphaFold2-type models specifically. 

Note that overall absolute success rates vary between the evaluations with the different folding models. This is in part because we used the same ipAE success thresholds as before, without recalibration specifically for RF3 and Boltz-2. Also the use of MSAs and target structure templates affects ipAE scores. We did not bother to adjust and re-calibrate ipAE thresholds here, because we are only 

35 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 295] intentionally omitted <==**

**----- Start of picture text -----**<br>
Complexa (Boltz2) Complexa w/o Teddymer (Boltz2)<br>80 MPNN<br>60<br>40<br>20<br>0<br>MPNN-FI<br>60<br>40<br>20<br>0<br>Self<br>40<br>30<br>20<br>10<br>0<br>IFNAR2BHRF1 BBF14DerF21 TrkA PD1 Insulin DerF7 PDL1 IL7RA CrSAS6Claudin1VEGFASpCas9SC2RBDCbAgo CD45 BetV1HER2_AAV<br># Unique successes<br># Unique successes<br># Unique successes<br>**----- End of picture text -----**<br>


Figure 14: **Teddymer ablation study with Boltz-2.** Boltz-2-based evaluation of the unique successes of different Complexa variants (trained with vs. without Teddymer data) on easy targets (left of the dashed line) and hard targets (right of the dashed line). 

Table 8: **Teddymer ablation study with Boltz-2.** Boltz-2-based evaluation of the average unique successes across 19 targets. Results are shown for Complexa and the variant trained without Teddymer data. 

|Model|# Unique Successes_↑_|
|---|---|
||MPNN<br>MPNN-FI<br>Self|
|Complexa|**34.4**<br>**31.4**<br>**14.8**|
|Complexa w/o Teddymer|16.2<br>13.1<br>2.2|



interested in the relative performance of models trained with and without Teddymer for the same RF3-based or Boltz-2-based evaluations. 

## I.2 ABLATION EXPERIMENT: TRAINING WITHOUT TRANSLATION NOISE 

As introduced in Sec. 3.2, the base Complexa objective incorporates translation noise to encourage reasoning over the global positioning of the protein. To evaluate its effect, we train the model using the same dataset and hyperparameters as the base model, but without the translation noise. Evaluation results are reported in Tab. 6, with per-target results in Tab. 7 and visualizations in Fig. 13. The results show that, in general, removing translation noise substantially reduces the number of unique successes across most targets. Some hard targets show minor improvements, likely because the additional noise in the objective can make learning already difficult structures even harder. Overall, these findings confirm that the translation noise component is beneficial for model generalization. 

## I.3 ABLATION EXPERIMENT: BINDCRAFT STAGES IN GENERATE & HALLUCINATE 

For our Generate & Hallucinate algorithm proposed in Sec. 3.2 (detailed in Sec. H.5), we choose to use our generated sequence as a prior instead of from some random initialization and run discrete sequence optimization through mutation (stage 4 only) with BindCraft. Here we explore the options 

36 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 295] intentionally omitted <==**

**----- Start of picture text -----**<br>
Complexa (RF3) Complexa w/o Teddymer (RF3)<br>30 MPNN<br>20<br>10<br>0<br>MPNN-FI<br>15<br>10<br>5<br>0<br>15 Self<br>10<br>5<br>0<br>IFNAR2BHRF1 BBF14DerF21 TrkA PD1 Insulin DerF7 PDL1 IL7RA CrSAS6Claudin1VEGFASpCas9SC2RBDCbAgo CD45 BetV1HER2_AAV<br># Unique successes<br># Unique successes<br># Unique successes<br>**----- End of picture text -----**<br>


Figure 15: **Teddymer ablation study with RF3.** RF3-based evaluation of the unique successes of different Complexa variants (trained with vs. without Teddymer data) on easy targets (left of the dashed line) and hard targets (right of the dashed line). 

Table 9: **Teddymer ablation study with RF3.** RF3-based evaluation of the average unique successes across 19 targets. Results are shown for Complexa and the variant trained without Teddymer data. 

**==> picture [258 x 170] intentionally omitted <==**

**----- Start of picture text -----**<br>
Model # Unique Successes  ↑<br>MPNN MPNN-FI Self<br>Complexa 4.9 4.3 2.4<br>Complexa w/o Teddymer 1.2 0.5 0.1<br>Generate and Hallucinate Generate and Hallucinate w/ logit opt. BindCraft<br>80 Easy Targets 12 Hard Targets<br>10<br>60<br>8<br>40<br>6<br>20 4<br>2<br>2.5 5.0 7.5 10.0 12.5 15.0 5 10 15 20 25 30<br>GPU Hours GPU Hours<br># Unique Successes # Unique Successes<br>**----- End of picture text -----**<br>


Figure 16: **Generate & Hallucinate ablation study.** Numbers of unique successes against inference-time GPU hours, for Generate & Hallucinate, its variant with logit optimization, and BindCraft, averaged over 12 easy and 7 hard targets. 

whether to do the sequence logits optimization (stages 2+3+4). We run the experiments with the same setting as Generate & Hallucinate, but also add the logit optimization stages. We compare the two methods under the same inference-time compute budget following our experiments in Sec. 4.2. The averaged results are shown in Fig. 16 and per-target results are shown in Fig. 17 and Fig. 18. On easy targets, we see that our Generate & Hallucinate outperforms its variant with logit optimization 

37 

Published as a conference paper at ICLR 2026 

**==> picture [396 x 502] intentionally omitted <==**

**----- Start of picture text -----**<br>
Generate and Hallucinate Generate and Hallucinate w/ logit opt. BindCraft<br>PDL1 BHRF1 IFNAR2 DerF21<br>40 350<br>100 150<br>35 300<br>30 250 80 125<br>25 200 60 100<br>20 150 75<br>15 100 40 50<br>10 50 20 25<br>5<br>0 0<br>2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>TrkA DerF7 BBF14 PD1<br>50<br>70<br>40 50<br>40 60<br>30 50 40<br>30 40 30<br>20 20 30 20<br>20<br>10 10 10 10<br>0 0 0<br>2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>Insulin IL7RA CrSAS6 Claudin1<br>60<br>50 20 40 20<br>40 15 30 15<br>30 10 20 10<br>20<br>5 10 5<br>10<br>0 0 0<br>2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>Figure 17: Generate & Hallucinate ablation study (easy targets). Number of unique successes over 12 easy<br>targets against inference-time GPU hours, for Generate & Hallucinate, its variant with logit optimization, and<br>BindCraft. Successes are measured with self-generated sequences and inference-time compute includes both<br>generation and evaluation time.<br>Generate and Hallucinate Generate and Hallucinate w/ logit opt. BindCraft<br>SC2RBD CbAgo 12 BetV1 20 HER2_AAV<br>20 15.0<br>12.5 10 15<br>15 10.0 8<br>10 7.5 6 10<br>5 5.0 4 5<br>2.5<br>2<br>0 0.0 0<br>5 10 15 20 25 30 5 10 15 20 25 30 5 10 15 20 25 30 5 10 15 20 25 30<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>CD45 SpCas9 VEGFA<br>10 30<br>12<br>8 25 10<br>6 20 8<br>15 6<br>4<br>10 4<br>2 5 2<br>0 0 0<br>5 10 15 20 25 30 5 10 15 20 25 30 5 10 15 20 25 30<br>GPU Hours GPU Hours GPU Hours<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes<br>**----- End of picture text -----**<br>


Figure 17: **Generate & Hallucinate ablation study (easy targets).** Number of unique successes over 12 easy targets against inference-time GPU hours, for Generate & Hallucinate, its variant with logit optimization, and BindCraft. Successes are measured with self-generated sequences and inference-time compute includes both generation and evaluation time. 

Figure 18: **Generate & Hallucinate ablation study (hard targets).** Number of unique successes over 7 hard targets against inference-time GPU hours, for Generate & Hallucinate, its variant with logit optimization, and BindCraft. Successes are measured with self-generated sequences and inference-time compute includes both generation and evaluation time. 

and BindCraft on most targets and by a large margin on the average performance, which proves that our generative model provides a strong prior for sequence optimization without the need to run logit optimization. On hard targets, these three methods compare on par in terms of average performance and shine on different targets. We argue that this is highly affected by whether our generative model can provide a good prior on these challenging targets. Overall, we find adding logit optimization stages does not show clear advantages, so we decide not to include them. 

38 

Published as a conference paper at ICLR 2026 

Having presented our numerical ablation results on the hallucination stages of Generate & Hallucinate, we would now like to discuss them in more detail. Why is logit optimization not universally helpful, even on easy targets when starting from a good initial binder candidate? The logit optimization stages of hallucination are intrinsically slow as they rely on gradients that need to be backpropagated through the structure prediction model that provides the reward. Moreover, the logit optimization corresponds to an approximate discrete sequence relaxation, which is necessary for the gradient-based updates. Therefore, the logit optimization is an approximate and coarse process, but it can help steering a random input towards reasonable sequence logits relatively quickly, and these logits can then be further refined with the later stages. But in our case, especially for easy targets, we already start the optimization from a good sequence generated by the base model. The approximate early logit optimization stages of hallucination therefore do not offer additional benefits, and the corresponding compute is better spent on carefully refining the sequence via stage 4 mutations instead. For hard targets, the situation can change: The initial binder candidate by Complexa’s generative model is often not strong and significant refinement is necessary, for which the early logit optimization stages that more radically update the sequence can be helpful as well, before switching to stage 4 mutationbased refinement. Note, however, that these mutations are random and unguided. This stands in contrast to the efficient inference-time search algorithms developed for Complexa. The optimization in algorithms like Beam Search is effectively guided by Complexa’s pre-trained generative prior, and the generation trajectories are steered early on. Hallucination can only ever modify a potentially flawed initial sample. This is exactly a key point of Complexa’s framework: Directly integrating generative pre-training with inference-time optimization for binder design enables enhanced and more scalable binder design compared to previous hallucination methods. 

## I.4 INFERENCE-TIME SCALING FOR VERY HARD TARGETS 

In Sec. 4.2, we explore inference-time search for three highly challenging multi-chain targets: TNF- _α_ , H1, and IL17A. For these targets, we observe that AlphaFold2-Multimer often produces low-confidence predictions, resulting in many binders with ipAE _<_ 7 but plddt _<_ 90. To address this issue, we incorporate plddt into our reward function. Specifically, we normalize the ipAE score to the range [0 _,_ 1] by dividing it by 31, then add it to plddt to form the final reward. For TNF- _α_ and H1, we run MCTS with parameters _K_ = 100, _ϵ_ = 0 _._ 5, _C_ = 1, and _N_ sim = 20. After the MCTS search, we apply Generate and Hallucinate for local sequence optimization, increasing the number of mutations per iteration to 0 _._ 05 _×_ the binder length to fully explore the local sequence neighborhood. For IL17A, we use _K_ = 50, _ϵ_ = 0 _._ 5, _C_ = 1, and _N_ sim = 20, allowing for a deeper search tree that more effectively leverages the available inference-time compute. The subsequent Generate and Hallucinate steps use the same 0 _._ 05 _×_ binder length mutation rate. 

Using this approach, we identify 15 unique successes for TNF- _α_ within 475 GPU hours, 7 unique successes for H1 within 604 GPU hours, and 1 unique success for IL17A within 387 GPU hours. The inference-time search scaling curves for the three very hard targets are shown in Fig. 19. Note that for IL17A, we found one in-silico success early on during the process, but not another one. We show visualizations of these binders in Fig. 30. Note that as all samples go through BindCraft refinement for sequence optimization, which changes the underlying sequences, we visualize the refolded structures predicted by AlphaFold2-Multimer instead of our generated structure. These results highlight the strength and flexibility of our framework for tackling extremely challenging binder design tasks through inference-time search and optimization. 

## I.5 EXTENDED RESULTS: GENERATIVE MODEL BENCHMARK WITH SEQUENCE RE-DESIGN 

In the generative model benchmark we generate 200 samples per model for each of the 19 targets and evaluate them in three different ways: for backbone design models RFDiffusion and Protapardelle-1c we just run ProteinMPNN eight times for each backbone and choose the best refolded sequence; for APM and Complexa we also test MPNN-redesign but keeping the interface fixed or just evaluation of the full generated sequence. 

For MPNN-redesign (Fig. 20 top plot), one can see that Complexa clearly outperforms the baselines on most tasks. For MPNN-redesign with fixed interface, performance for Complexa is similar, while APM performs significantly worse, indicating that our generated interfaces are of higher quality. Finally, for model generated sequences the relevant APM baseline collapses for most targets to zero 

39 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 106] intentionally omitted <==**

**----- Start of picture text -----**<br>
3<br>8 H1 15 TNF- IL17A<br>6 12 2<br>9<br>4<br>1<br>6<br>2<br>3<br>0<br>0 0<br>0 100 200 300 400 500 600 0 100 200 300 400 0 100 200 300 400<br>GPU Hours GPU Hours GPU Hours<br># Unique Successes # Unique Successes # Unique Successes<br>**----- End of picture text -----**<br>


Figure 19: **H1, TNF-** _α_ **, and IL17A targets.** Inference-time optimization compute scaling plots for three very hard targets. See Sec. I.4 for details. 

Table 10: **De novo binder design performance for all protein targets** . Unique successes for different models and three sequence redesign methods per target. 

|**Target**|**RFDiffusion**|**Protpardelle-1c**|**APM**|**Complexa (Ours)**|
|---|---|---|---|---|
||MPNN|MPNN|MPNN<br>MPNN-FI<br>Self|MPNN<br>MPNN-FI<br>Self|
|PD-L1|8|2|1<br>0<br>0|16<br>14<br>9|
|BHRF1|5|4|20<br>10<br>5|26<br>29<br>21|
|IFNAR2|11|2|3<br>3<br>1|51<br>52<br>39|
|BBF14|2|0|0<br>0<br>0|24<br>25<br>20|
|DerF7|5|0|0<br>0<br>0|24<br>16<br>10|
|DerF21|4|4|11<br>8<br>0|35<br>31<br>22|
|PD1|7|0|1<br>0<br>0|27<br>21<br>15|
|Insulin|8|1|5<br>3<br>0|16<br>20<br>15|
|IL7RA|4|0|1<br>1<br>0|6<br>12<br>6|
|Claudin1|2|0|11<br>1<br>0|4<br>4<br>2|
|CrSAS6|8|0|1<br>1<br>0|12<br>8<br>3|
|TrkA|7|0|0<br>0<br>0|25<br>20<br>16|
|SC2RBD|2|0|0<br>0<br>0|0<br>0<br>0|
|CbAgo|0|0|3<br>1<br>0|0<br>0<br>0|
|CD45|1|0|0<br>1<br>0|0<br>0<br>0|
|BetV1|3|0|3<br>0<br>0|0<br>0<br>0|
|HER2-AAV|1|0|0<br>0<br>1|0<br>0<br>0|
|SpCas9|3|1|0<br>0<br>0|3<br>4<br>1|
|VEGFA|0|0|0<br>0<br>0|5<br>2<br>1|



Table 11: **De novo binder design performance of models for all small molecule targets** . RFdiffusionAA only produces backbones and as a result can only be evaluated under full LigandMPNN re-design. We report the number of FoldSeek clusters out of the successful subset of 200 samples of length 100. 

|Target|Model|#|Unique Successes_↑_|Unique Successes_↑_|
|---|---|---|---|---|
|||Self|MPNN-FI|MPNN|
|SAM|RFdiffusionAA<br>Complexa|-<br>**10**|-<br>**8**|2<br>**15**|
|OQO|RFdiffusionAA<br>Complexa|-<br>**6**|-<br>**12**|3<br>**9**|
|FAD|RFdiffusionAA<br>Complexa|-<br>**17**|-<br>**14**|5<br>**17**|
|IAI|RFdiffusionAA<br>Complexa|-<br>**19**|-<br>**14**|8<br>**22**|



successes, while Complexa still produces many diverse successes for a variety of targets, highlighting that it is actually a practically useful co-design model. 

Tab. 11 provides the per-target unique successes for Complexa compared to RFDiffusion-AllAtom. Here we report the unique successes for a single LigandMPNN re-design (both full and fixed interface). For some tasks, using LigandMPNN to re-design the interface or the entire sequence is beneficial, however the sequences generated by Complexa always perform well and outperform the baseline. RFDiffusion-AllAtom can only be evaluated with full sequence re-design since the model only generates backbones. Overall we find that the sequences generated from Complexa score well, with performance scaling as a function of inference-time compute (see Fig. 23). 

40 

Published as a conference paper at ICLR 2026 

**==> picture [393 x 295] intentionally omitted <==**

**----- Start of picture text -----**<br>
Complexa APM RFDiffusion Protpardelle-1c<br>50 MPNN<br>40<br>30<br>20<br>10<br>0<br>50 MPNN-FI<br>40<br>30<br>20<br>10<br>0<br>40<br>Self<br>30<br>20<br>10<br>0<br>IFNAR2BHRF1 BBF14DerF21 TrkA PD1 Insulin DerF7 PDL1 IL7RA CrSAS6Claudin1VEGFASpCas9SC2RBDCbAgo CD45 BetV1HER2_AAV<br>Unique successes<br>Unique successes<br>Unique successes<br>**----- End of picture text -----**<br>


Figure 20: **Unique successes for different models with three sequence redesign methods** on easy targets (left of the dashed line) and hard targets (right of the dashed line). Detailed results are in Tab. 10 

## I.6 EXTENDED RESULTS: INFERENCE-TIME SEARCH FOR ALL PROTEIN TARGETS 

Accompanied by the averaged inference-scaling results shown in Sec. 4.2, we present per-target results for 12 easy targets (Fig. 21) and 7 hard targets (Fig. 22). We use the ipAE value from AlphaFold2-Multimer as the reward and run different algorithms to a fixed inference-time compute budget. We use 16 GPU hours for easy targets and 32 GPU hours for hard targets at maximum. 

For the easy targets, our inference-time search algorithms consistently outperform the three hallucination baselines. This is expected: while hallucination-based methods such as BindCraft often achieve high success rates, they require significantly more compute due to the large number of backpropagations through AlphaFold2. Among the 12 easy targets, the Best-of-N strategy achieves the highest number of unique successes on 8 targets. This suggests that for easy cases where our base model already performs well, advanced algorithms like beam search may be unnecessary, as they risk wasting compute on generating redundant successes. In these scenarios, simply sampling repeatedly with Best-of-N is both efficient and effective. 

For moderately challenging targets, such as BHRF1, IL7RA, and Claudin1, where the base model produces fewer successes under a fixed budget, more sophisticated algorithms become beneficial. By fully exploiting promising regions of the search space, methods like Beam Search or Monte Carlo Tree Search can discover additional high-quality solutions. This effect is even more pronounced on the 7 hard targets (Fig. 22), where the base model alone struggles to generate successes. Here, advanced search algorithms, including Beam Search, Feynman-Kac Steering, and MCTS, demonstrate clear advantages by systematically exploring and refining candidate solutions. 

However, on two extremely difficult targets, SARS-CoV-2 RBD and HER2-AAV, our approach yields fewer unique successes than BindCraft, and on BetV1, BoltzDesign is more efficient. These results highlight the complementary strengths of different methods. While our inference-time search framework is the most effective across most targets, hallucination-based approaches remain valuable. Because they do not require training and directly optimize for the final success criteria, they avoid potential overfitting and can occasionally outperform trained models on highly challenging targets. 

41 

Published as a conference paper at ICLR 2026 

**==> picture [397 x 481] intentionally omitted <==**

**----- Start of picture text -----**<br>
Best-of-N (ours) Feynman Kac Steering (ours) Generate and Hallucinate (ours) BindCraft<br>Beam Search (ours) Monte Carlo Tree Search (ours) BoltzDesign AlphaDesign<br>PDL1 BHRF1 IFNAR2 DerF21<br>100 350300 300<br>80 250 250 150<br>60 200 200<br>100<br>40 150 150<br>100 100 50<br>20 50 50<br>0 0 0 0<br>2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>TrkA DerF7 BBF14 PD1<br>140 150 140<br>120 120 125 120<br>100 100 100<br>80 80 100 80<br>60 60 75 60<br>40 40 50 40<br>20 20 25 20<br>0 0 0 0<br>2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>Insulin IL7RA CrSAS6 Claudin1<br>175 40<br>150 80<br>125 30 60 30<br>10075 20 40 20<br>50 10 20 10<br>25<br>0 0 0 0<br>2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0 2.5 5.0 7.5 10.0 12.5 15.0<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>Figure 21: Unique successes against inference-time GPU hours on 12 easy targets. Successes are measured<br>with self-generated sequences and inference-time compute includes both generation and evaluation time.<br>Best-of-N (ours) Feynman Kac Steering (ours) Generate and Hallucinate (ours) BindCraft<br>Beam Search (ours) Monte Carlo Tree Search (ours) BoltzDesign AlphaDesign<br>SC2RBD 15.0 CbAgo 14 BetV1 20 HER2_AAV<br>20 12.5 12<br>15 10.0 10 15<br>8<br>10 7.5 6 10<br>5 5.0 4 5<br>2.5 2<br>0 0.0 0 0<br>5 10 15 20 25 30 5 10 15 20 25 30 5 10 15 20 25 30 5 10 15 20 25 30<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>CD45 SpCas9 VEGFA<br>25 60 80<br>20 50 60<br>40<br>15<br>30 40<br>10<br>20<br>5 10 20<br>0 0 0<br>5 10 15 20 25 30 5 10 15 20 25 30 5 10 15 20 25 30<br>GPU Hours GPU Hours GPU Hours<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br># Unique Successes # Unique Successes # Unique Successes<br>**----- End of picture text -----**<br>


Figure 21: **Unique successes against inference-time GPU hours on 12 easy targets.** Successes are measured with self-generated sequences and inference-time compute includes both generation and evaluation time. 

Figure 22: **Unique successes against inference-time GPU hours on 7 hard targets.** Successes are measured with self-generated sequences and inference-time compute includes both generation and evaluation time. 

## I.7 EXTENDED RESULTS: INFERENCE-TIME SEARCH FOR ALL LIGAND TARGETS 

In addition to the target-averaged inference-scaling results shown in Fig. 9, we plot the per-target results for four ligand targets in Fig. 23. While the SAM target proves challenging in Table 11, we observe significant success for inference-scaling methods best-of-N, beam search, and FK-steering. For the other three targets, best-of-N yields the highest unique success rate, with beam search as a close second. Notably, Monte Carlo tree search performs the worst across all targets. Overall across all targets both Complexa with best-of-N and beam-search significantly outperform BoltzDesign. 

We hypothesize that best-of-N performs the strongest due to the reward function used in all Complexa ligand-conditional inference-scaling experiments, which is the 0-1 normalized RF3 min ipAE, and the 

42 

Published as a conference paper at ICLR 2026 

**==> picture [396 x 390] intentionally omitted <==**

**----- Start of picture text -----**<br>
Best-of-N (ours) Beam Search (ours) Feynman Kac Steering (ours) Monte Carlo Tree Search (ours) BoltzDesign<br>SAM 120 FAD 120 IAI 70 OQO<br>120<br>100 100 100 6050<br>80 80 80 40<br>60 60 60 30<br>40 40 40 20<br>20 20 20 10<br>0 0 0 0<br>5 10 15 20 5 10 15 20 5 10 15 20 5 10 15 20<br>GPU Hours GPU Hours GPU Hours GPU Hours<br>Figure 23: Unique successes against inference-time GPU hours on 4 small molecule targets. Successes are<br>measured with self-generated sequences and inference-time compute includes both generation and evaluation<br>time.<br>Complexa (no reward) Complexa (ipAE) Complexa (H-Bond) Complexa (ipAE+H-Bond)<br>300<br>250<br>200<br>150<br>100<br>50<br>0<br>12<br>10<br>8<br>6<br>4<br>2<br>0<br>IFNAR2 BHRF1 BBF14 DerF21 TrkA PD1 Insulin DerF7 PDL1 IL7RA CrSAS6Claudin1VEGFA SpCas9SC2RBDCbAgo CD45 BetV1HER2_AAV<br># Unique Successes # Unique Successes # Unique Successes # Unique Successes<br>Unique Successes<br>Interface H-bonds<br>**----- End of picture text -----**<br>


Figure 24: **Unique successes and number of interface hydrogen bonds on 19 targets using Beam Search with different combinations of folding and hydrogen bond rewards.** Successes are measured with self-generated sequences and hydrogen bond counts are computed on refolded structures over successful designs. 

fact that, despite passing min ipAE and binder backbone scRMSD, the majority of samples fail due to having a ligand scRMSD _≥_ 5. As a result, our reward function, while a component of the success criteria, does not fully capture the primary challenge of protein-ligand co-design: maintaining binding site specificity. Generating protein binders with good pLDDT and PAE is relatively straightforward, as seen in Cho et al. (2025). However, imposing a stronger interface criterion via min ipAE and enforcing ligand binding site conservation during refolding significantly filters out samples. We leave extending rewards to incorporate both confidence and structural metrics as a direction for future work. 

## I.8 EXTENDED RESULTS: INTERFACE HYDROGEN BOND OPTIMIZATION FOR ALL TARGETS 

In addition to the standard folding reward-guided inference-time optimization, we further investigate interface hydrogen bond (H-Bond) optimization, as introduced in Sec. 4.2. Alongside the averaged results reported in Tab. 3, we provide per-target visualizations of both the number of unique successes and the number of interface hydrogen bonds in Fig. 24. 

For this experiment, we run beam search with a fixed initial budget of 200 samples per target, using the standard setup of _N_ = 4, _L_ = 4, and _K_ = 100 as described in Sec. H.2. This ensures that each target produces the same total number of generated samples, preventing any single target from dominating the hydrogen bond metric. However, because of differences in sequence lengths, this setup naturally results in varying inference-time compute across targets. 

43 

Published as a conference paper at ICLR 2026 

To establish a fair comparison, we also include a zero-reward baseline, which is conceptually equivalent to Best-of-N but follows the same sampling protocol to maintain consistency across methods. We then evaluate beam search with four reward configurations: (1) ipAE-only, (2) H- Bond-only, (3) a combined reward of ipAE and H-Bond with equal weights, and (4) the zero-reward baseline. Here, the H-Bond reward is defined as the number of interface hydrogen bonds. 

As shown in Fig. 24, optimizing solely for the H-Bond reward yields the highest number of interface hydrogen bonds. Moreover, combining the H-Bond reward with the ipAE reward consistently increases the number of hydrogen bonds compared to ipAE-only optimization. Interestingly, this combined objective sometimes also improves the number of unique successes, suggesting that optimizing for hydrogen bonds can indirectly encourage successful binder generation and increase diversity. Across most targets, all three reward-guided strategies outperform the zero-reward baseline, showing the effectiveness of incorporating hydrogen bond information into inference-time optimization. 

Overall, these results highlight the potential of interface hydrogen bond optimization as a complementary objective, improving both interface quality and design success rates. 

I.9 EXTENDED RESULTS: ENZYME DESIGN 

**Atomic Motif Enzyme Design.** Building on the strong performance of Complexa in small moleculeconditioned tasks, we extend its capabilities to the more challenging domain of atomic motif enzyme (AME) design. Following Ahern et al. (2025), we assess the efficacy of our model on a diverse set of 41 tasks, which target the complexity and variability of the theozyme (active site) scaffolding problem. Specifically, we generate a protein binder conditioned on the ligand target(s), protein functional groups, and relevant reaction cofactors. The goal is to generate unique successful binders that preserve the enzymatic geometry of the theozyme. 

**Modeling Details.** Following Sec. G.2.3, we extend the conditioning in the sequence dimension to accommodate the catalytic residue fragments, similar to our approach for the target. This results in a total sequence length of _L_ binder + _L_ target + _L_ catalytic. In contrast to the target featurization, we only require the Atom37 coordinates of the catalytic residue fragments, along with their corresponding amino acid types. The pair representation remains unchanged. By extending the sequence conditioning, Complexa is able to jointly infer the optimal positions in both sequence and 3D space to place and complete these fragments, while preserving co-designability and overall binder success. 

**Training Details.** Similar to the base Complexa, we follow a 3-stage training protocol. In the first stage, we reuse the original atomistic autoencoder used to train the base protein-conditioned model, which has a maximum protein length of 256. We then pretrain the flow model on the AFDB cluster representatives, randomly selecting 1-8 pseudo-catalytic residues to condition on for 400k steps on 96 NVIDIA A100-80GB GPUs. Next, we fine-tune on an even ratio of AFDB and PLINDER with 50% target dropout for 100k steps on 48 NVIDIA A100-80GB GPUs. During this final fine-tuning stage, when a ligand is present, we restrict the choice of catalytic residues to those with _Cα_ atoms within 10 A of any ligand atom.[˚] 

To accurately scaffold a diverse set of residue fragments, we randomly sample one of the possible functional groups for each residue in the set defined by the AME benchmark. While we condition on raw Atom37 representations, we found that restricting to a specific diverse subset of atom configurations works better in practice than randomly sampling a subset of the residue’s atoms. The specific configurations used are provided below: 

44 

Published as a conference paper at ICLR 2026 

PHE: _{_ C _,_ O _} {_ CB _,_ CD1 _,_ CD2 _,_ CE1 _,_ CE2 _,_ CG _,_ CZ _}_ ALA: _{_ C _,_ CA _,_ CB _,_ N _} {_ CA _,_ N _} {_ CA _,_ CB _} {_ C _,_ CA _,_ O _} {_ C _,_ O _}_ HIS: _{_ CD2 _,_ CE1 _,_ CG _,_ ND1 _,_ NE2 _} {_ CB _,_ CD2 _,_ CE1 _,_ CG _,_ ND1 _,_ NE2 _} {_ CD2 _,_ CE1 _,_ NE2 _} {_ CE1 _,_ CG _,_ ND1 _} {_ CE1 _,_ ND1 _,_ NE2 _}_ GLY: _{_ CA _,_ N _} {_ C _,_ CA _,_ N _}_ TRP: _{_ CD1 _,_ CD2 _,_ CE2 _,_ CG _,_ CZ2 _,_ NE1 _} {_ CB _,_ CD1 _,_ CD2 _,_ CE2 _,_ CE3 _,_ CG _,_ CH2 _,_ CZ2 _,_ CZ3 _,_ NE1 _}_ ASP: _{_ CB _,_ CG _,_ OD1 _,_ OD2 _} {_ CG _,_ OD2 _} {_ CG _,_ OD1 _} {_ C _,_ CA _,_ CB _,_ N _} {_ C _,_ CA _,_ CB _,_ CG _,_ N _,_ O _}_ ARG: _{_ CZ _,_ NE _,_ NH1 _,_ NH2 _} {_ C _,_ CA _,_ CB _,_ N _} {_ CZ _,_ NH1 _} {_ CD _,_ CZ _,_ NE _} {_ CD _,_ CG _,_ CZ _,_ NE _,_ NH1 _,_ NH2 _} {_ CB _,_ CD _,_ CG _,_ CZ _,_ NE _} {_ CZ _,_ NH2 _} {_ C _,_ O _} {_ CD _,_ CZ _,_ NE _,_ NH1 _,_ NH2 _}_ LYS: _{_ CD _,_ CE _,_ NZ _} {_ CE _,_ NZ _}_ THR: _{_ CA _,_ CB _,_ CG2 _,_ OG1 _} {_ C _,_ CA _,_ CB _,_ N _} {_ CB _,_ OG1 _}_ GLU: _{_ C _,_ CA _,_ O _} {_ CA _,_ N _} {_ CD _,_ OE2 _} {_ CD _,_ OE1 _} {_ CD _,_ CG _,_ OE1 _,_ OE2 _}_ ILE: _{_ C _,_ CA _,_ O _} {_ C _,_ CA _,_ CB _,_ N _} {_ CB _,_ CD1 _,_ CG1 _,_ CG2 _}_ SER: _{_ CB _,_ OG _} {_ C _,_ CA _,_ O _} {_ CA _,_ CB _,_ OG _} {_ C _,_ O _} {_ CA _,_ N _} {_ C _,_ CA _,_ CB _,_ N _}_ ASN: _{_ CB _,_ CG _,_ ND2 _,_ OD1 _} {_ CA _,_ N _} {_ CG _,_ ND2 _}_ CYS: _{_ CA _,_ CB _,_ SG _} {_ CB _,_ SG _}_ GLN: _{_ CA _,_ N _} {_ CD _,_ OE1 _} {_ CD _,_ CG _,_ NE2 _,_ OE1 _}_ TYR: _{_ CE1 _,_ CE2 _,_ CZ _,_ OH _} {_ CZ _,_ OH _} {_ CB _,_ CD1 _,_ CD2 _,_ CE1 _,_ CE2 _,_ CG _,_ CZ _,_ OH _}_ PRO: _{_ CD _,_ CG _,_ N _} {_ CA _,_ CB _,_ CD _,_ CG _,_ N _}_ LEU: _{_ CB _,_ CD1 _,_ CD2 _,_ CG _}_ MET: _{_ CE _,_ CG _,_ SD _}_ VAL: _{_ CB _,_ CG1 _,_ CG2 _}_ 

45 

Published as a conference paper at ICLR 2026 

**==> picture [358 x 142] intentionally omitted <==**

Figure 25: **Enzyme Design Benchmark—Best-of-8 Re-designs.** Complexa significantly outperforms RFDiffusion2 in 38/41 AME enzyme design benchmark tasks. Both methods use best-of-8 re-designed sequences. 

**AME Benchmark Results.** Following the success criteria introduced in Ahern et al. (2025), we consider an enzymatic design a success if it meets the following criteria. Note that we use the recent RosettaFold-3 (Corley et al., 2025) (RF3) for co-folding due to its ability to template the input ligand conformation, which is critical for maintaining the geometry of the theozyme that the models are conditioned on. Criteria: 

1. The catalytic residue types are recovered. 

2. The generated binder backbone has a scRMSD of _≤_ 2A after refolding with RF3.[˚] 

3. The all-atom catalytic functional groups are recovered with a scRMSD of _≤_ 1 _._ 5A[˚] after refolding with RF3. 

4. There are no clashes with the ligand(s), defined as no binder atom within 1 _._ 5A.[˚] 

In this unindexed task, we infer catalytic residue indices from the generated output using a greedy matching procedure (Chen et al., 2025). Specifically, for each residue in the ground-truth theozyme, we find its closest structural counterpart in the generated protein and compute the RMSD using this matched set of residues. This matching process is performed independently for each generated protein, accounting for potential shifts in motif placement across samples. As in our prior evaluations, we cluster the generated proteins with FoldSeek to report the number of unique successful designs. 

We evaluate our model against RFDiffusion2, which generates protein backbones without sequences. To obtain full-atom complexes, RFDiffusion2 relies on LigandMPNN (Dauparas et al., 2025) for sequence generation, followed by refolding with RF3. We compare our model, using both self-generated sequences and single-shot LigandMPNN, to RFDiffusion2 with LigandMPNN. Additionally, we report the best-of-8 LigandMPNN re-designs, as per the original evaluation protocol (Ahern et al., 2025). 

Following Ahern et al. (2025), we separate the design tasks by the number of residue islands, i.e. the number of contiguous segments of catalytic residues in the original PDB structure. As shown in Table 12, our model achieves a success rate of 41/41 with self-generated sequences and 40/41 with a single LigandMPNN re-design, outperforming RFDiffusion2’s 30/41. Moreover, when considering the best-of-8 LigandMPNN sequence re-designs, our model surpasses RFDiffusion2 on 38/41 tasks, including all tasks with _≥_ 4 residue islands. Notably, in the three tasks where we underperform, our model achieves higher raw success rates, with the difference attributed to only 1-2 unique samplelevel losses. We visualize these results in Fig. 10 (single sequence), Fig. 25 (best-of-8), and Fig. 26 (average results by residue island count). 

Note that we did not sample RFDiffusion2 ourselves, but were provided the generated RFDiffusion2 samples directly by the RFDiffusion2 authors (Ahern et al., 2025). 

46 

Published as a conference paper at ICLR 2026 

Table 12: **Enzyme Design Benchmark—Detailed Quantitative Results.** “All” indicates total number of successes produced by the model (we produce 100 samples per task), while “Unique” indicates number of unique successes, obtained by clustering all successes. The method with the most unique successes for 8 sequence re-designs (LigandMPNN(8)) is highlighted in blue and for single sequence methods is highlighted in red. 

|**AME Task**<br>**# residue**<br>**islands**|**RFDiffusion2**|**RFDiffusion2**|**Complexa**_(ours)_|**Complexa**_(ours)_|**Complexa**_(ours)_|
|---|---|---|---|---|---|
||LigandMPNN(8)|LigandMPNN(1)|LigandMPNN(8)|LigandMPNN(1)|Self-Generated|
||All<br>Unique|All<br>Unique|All<br>Unique|All<br>Unique|All<br>Unique|
|M0630<br>1|78<br>37|55<br>22|88<br>**38**|76<br>**32**|70<br>27|
|M0663<br>1|1<br>1|0<br>0|62<br>**38**|36<br>**26**|31<br>24|
|M0710<br>2|72<br>**42**|39<br>22|91<br>40|67<br>**34**|64<br>31|
|M0717<br>2|55<br>**28**|27<br>12|65<br>26|39<br>**16**|28<br>11|
|M0664<br>2|72<br>38|36<br>19|88<br>**49**|70<br>**47**|60<br>42|
|M0555<br>2|59<br>23|11<br>6|80<br>**39**|38<br>**20**|42<br>19|
|M0636<br>3|39<br>25|17<br>16|52<br>**34**|24<br>**18**|19<br>17|
|M0674<br>3|11<br>10|2<br>2|42<br>**25**|20<br>**13**|19<br>12|
|M0739<br>3|13<br>8|4<br>3|52<br>**22**|17<br>**7**|13<br>**7**|
|M0096<br>3|39<br>22|11<br>6|49<br>**29**|15<br>10|20<br>**14**|
|M0738<br>3|31<br>21|8<br>8|59<br>**39**|29<br>**19**|23<br>16|
|M0209<br>3|40<br>23|9<br>9|92<br>**36**|37<br>18|43<br>**25**|
|M0054<br>3|31<br>17|7<br>4|49<br>**31**|24<br>**16**|15<br>13|
|M0188<br>3|15<br>7|2<br>2|49<br>**39**|15<br>14|24<br>**17**|
|M0711<br>3|10<br>5|3<br>3|57<br>**42**|35<br>**29**|31<br>25|
|M0179<br>3|15<br>13|6<br>4|45<br>**36**|18<br>**15**|17<br>**15**|
|M0110<br>3|19<br>16|6<br>6|35<br>**23**|15<br>**12**|14<br>11|
|M0731<br>3|5<br>**5**|1<br>1|6<br>4|1<br>1|2<br>**2**|
|M0097<br>4|41<br>24|17<br>12|34<br>**30**|19<br>**18**|16<br>15|
|M0349<br>4|17<br>13|5<br>4|30<br>**28**|8<br>**8**|7<br>7|
|M0129<br>4|20<br>15|6<br>6|26<br>**22**|13<br>**12**|5<br>5|
|M0255<br>4|17<br>12|5<br>4|58<br>**42**|32<br>**24**|26<br>20|
|M0500<br>4|6<br>5|1<br>1|34<br>**25**|14<br>**14**|16<br>13|
|M0151<br>4|9<br>9|1<br>1|25<br>**15**|16<br>**11**|3<br>3|
|M0058<br>4|2<br>2|0<br>0|12<br>**11**|1<br>1|2<br>**2**|
|M0584<br>4|6<br>4|1<br>1|32<br>**17**|7<br>3|9<br>**5**|
|M0040<br>4|7<br>2|3<br>1|32<br>**15**|6<br>**4**|5<br>2|
|M0093<br>4|8<br>8|2<br>2|20<br>**18**|6<br>**6**|5<br>4|
|M0315<br>4|3<br>3|0<br>0|18<br>**18**|4<br>4|6<br>**6**|
|M0907<br>5|2<br>2|0<br>0|11<br>**11**|3<br>**3**|1<br>1|
|M0870<br>5|7<br>7|2<br>2|34<br>**14**|11<br>**5**|9<br>4|
|M0732<br>5|4<br>3|1<br>1|32<br>**17**|11<br>**8**|4<br>4|
|M0552<br>5|0<br>0|0<br>0|9<br>**6**|1<br>**1**|1<br>**1**|
|M0078<br>5|2<br>2|1<br>1|6<br>**6**|1<br>1|5<br>**4**|
|M0904<br>6|2<br>2|0<br>0|12<br>**5**|2<br>**2**|3<br>1|
|M0157<br>6|1<br>1|0<br>0|16<br>**10**|9<br>**7**|5<br>5|
|M0050<br>6|5<br>5|1<br>1|23<br>**16**|7<br>**5**|6<br>**5**|
|M0365<br>6|1<br>1|0<br>0|21<br>**11**|6<br>2|7<br>**3**|
|M0024<br>6|0<br>0|0<br>0|22<br>**20**|5<br>5|7<br>**7**|
|M0092<br>6|0<br>0|0<br>0|10<br>**9**|1<br>1|2<br>**2**|
|M0375<br>7|0<br>0|0<br>0|3<br>**1**|0<br>0|1<br>**1**|



**==> picture [358 x 142] intentionally omitted <==**

Figure 26: **Enzyme Design Benchmark—Aggregated Results.** Complexa significantly outperforms RFDiffusion2 across all sequence modes. 

## I.10 CASE STUDY: LONG INFERENCE-TIME SEARCH AND PLATEAU BEHAVIOR 

In addition to the relatively short-term inference-time optimization analysis on easy and hard targets shown in Fig. 7, we further investigate long-term behavior and explore whether it is possible to exhaustively generate and search for valid binders for a hard target. For this computationally expensive case study, we selected a single target, **SpCas9** . In Fig. 27, we analyze the solution space and long-term scaling by examining unique success counts using the standard template modeling score (TM-score) clustering threshold of 0.5, alongside coarser thresholds. We conducted an extensive beam search on the SpCas9 target to generate binders of varying lengths. We use the standard setup 

47 

Published as a conference paper at ICLR 2026 

**==> picture [189 x 148] intentionally omitted <==**

**----- Start of picture text -----**<br>
250<br>Beam Search (0.4)<br>Beam Search (0.45)<br>200 Beam Search (0.5)<br>150<br>100<br>50<br>SpCas9<br>0<br>0 200 400 600 800 1000 1200<br>GPU Hours<br># Unique Successes<br>**----- End of picture text -----**<br>


Figure 27: **Extensive Search Case Study.** Number of unique successes on the target **SpCas9** against inferencetime GPU hours with different TM-score clustering thresholds used in the unique success calculation (green: 0 _._ 4, red: 0 _._ 45 and blue: 0 _._ 5). Successes are measured with self-generated sequences and inference-time compute includes both generation and evaluation time. 

**==> picture [235 x 175] intentionally omitted <==**

Figure 28: **Interface hydrogen bonding and interface predicted aligned error correlations.** The number of interface hydrogen bonds increases with decreasing ipAE values of ColabDesign during inference-time search with negative ipAE as a reward (Sec. I.11). 

of _N_ = 4, _L_ = 4, and _K_ = 100, as detailed in Sec. H.2. Within a computational budget of 1,100 GPU hours for optimization and evaluation, the model produced 13,596 successful binders, resulting in 246 unique successes under the above default unique success clustering criteria. 

As illustrated in Fig. 27, the number of unique successes continues to increase up to 1,100 GPU hours when using tighter clustering thresholds, indicating a vast potential solution space. Interestingly, when the threshold is lowered to 0.4 for coarser clustering, a plateau slowly emerges after 600 GPU hours (at which point over 8,000 successful binders had been generated). While the total number of successful binders continues to rise, the discovery of structurally distinct clusters slows. Overall, we find that while Complexa can generate diverse successes, it eventually approaches saturation within the solution space. 

## I.11 IPAE SCORES AND HYDROGEN BOND CORRELATIONS 

To investigate whether inference-time optimization of one property like ipAE score can lead to adversarial effects such as degradation in biophysical metrics like hydrogen bonds, we investigated both ipAE scores and the number of hydrogen bonds in Complexa samples that were generated by optimisation for low ipAE only (Fig. 28). The results show that no adversarial optimization seems to 

48 

Published as a conference paper at ICLR 2026 

Table 13: **Binding affinity comparison of unique small molecule binders.** We report the average and best pK _d_ in kcal/mol predicted by FLOWR-ROOT. _‡_ denotes redesign of the binder sequence using LigandMPNN. _†_ denotes co-folding with RosettaFold3, otherwise the model-generated structure is used. RFDiffusionAA requires both LigandMPNN redesign and co-folding as it generates a backbone without sequence. 

|Target|Model|pK_d ↑_||#of Samples|
|---|---|---|---|---|
|||Mean_±_Std|Best||
||RFDiffusionAA_‡†_|**5.65**_±_0.15|**5.76**|2|
|SAM|Complexa_(ours)_|4.81_±_0.49|5.49|10|
||Complexa_(ours) †_|4.94_±_0.54|5.74|10|
||RFDiffusionAA_‡†_|7.01_±_0.31|7.35|3|
|OQO|Complexa_(ours)_|7.19_±_0.14|7.37|6|
||Complexa_(ours) †_|**7.51**_±_0.28|**8.05**|6|
||RFDiffusionAA_‡†_|6.49_±_0.76|7.39|5|
|FAD|Complexa_(ours)_|6.52_±_0.59|7.39|17|
||Complexa_(ours) †_|**6.66**_±_0.59|**7.65**|17|
||RFDiffusionAA_‡†_|5.67_±_0.40|6.47|8|
|IAI|Complexa_(ours)_|5.58_±_0.49|6.71|19|
||Complexa_(ours) †_|**5.77**_±_1.05|**8.25**|19|



take place, but rather the opposite: reducing the ipAE scores leads to an increase in hydrogen bond interactions between binder and target, with a Spearman correlation of -0.69. 

## I.12 BINDING AFFINITIES FOR SMALL MOLECULE TARGETS 

To further assess the physical validity of the ligand-conditioned protein binders generated by Complexa, we evaluate the predicted binding affinity of the unique protein-ligand complexes reported in Table 1. We utilize FLOWR.ROOT (Cremer et al., 2025), a recent machine learning-based affinity predictor trained on one of the largest combinations of datasets to date, offering state-of-the-art accuracy while being orders of magnitude faster than Boltz-2 (Passaro et al., 2025). Additionally, FLOWR.ROOT can predict affinity for given structures without requiring re-co-folding. 

In Tab. 13, we compare our results with RFDiffusion-AllAtom, using the same generated samples that also underly the results presented in the table in the main text. We outperform RFDiffusionAllAtom on 3 out of 4 targets, generating the highest affinity binders on average. Notably, for SAM, RFDiffusion-AllAtom only generates 2 successful binders, and our best binder matches their best, demonstrating that we overall generate physically plausible binders. It worth noting that, as shown in Tab. 1, Complexa outperforms RFDiffusion-AllAtom by a large margin in terms of ipAE-based success metrics and does so while maintaining a much higher sampling efficiency. 

## I.13 BIOPHYSICAL INTERFACE ANALYSES FOR PROTEIN TARGETS 

To enrich the analysis of the generated Complexa binders beyond folding score metrics, we conducted an analysis of the biophysical properties of the generated binder-target interfaces and compared them to the interfaces in the PDB multimers we used for training, specifically the same subset as depicted in Fig. 12 for the Teddymer analysis (this is, we used the same 2,000 PDB multimer samples as reference and analyze the same metrics). Please see Fig. 29 for the results. 

As one can see in these metrics, for most properties the generated binders follow the same trend as the PDB reference set, with the general trend being that the generated interfaces and binders are slightly less hydrophobic and smaller, which is also reflected in the reduced interface shape complementarity. Overall, this indicates that our model generates realistic target-binder interfaces. 

## J BASELINE EVALUATIONS 

**BindCraft** We used the code and checkpoints provided in the public BindCraft repository. For binder generation, we directly used the default ~~4~~ stage ~~m~~ ultimer ~~h~~ ardtarget configuration for the advanced setting and the default filter provided in the repository. Hotspot conditioning was set according to Table 4. The original full pipeline of BindCraft included re-designing the hallucinated 

49 

Published as a conference paper at ICLR 2026 

**==> picture [396 x 212] intentionally omitted <==**

**----- Start of picture text -----**<br>
Complexa (ours) PDB Multimer<br>0.14<br>0.25 0.25<br>0.12<br>0.20 0.10 0.20<br>0.15 0.08 0.15<br>0.06<br>0.10 0.10<br>0.04<br>0.05 0.05<br>0.02<br>0.00 0.00 0.00<br>0 10 20 30 40 50 60 0 20 40 60 80 100 0.0 0.2 0.4 0.6 0.8 1.0<br># Interface H-Bonds Binder interface hydrophobicity % Binder surface hydrophobicity %<br>0.25<br>0.25<br>0.25<br>0.20<br>0.20 0.20<br>0.15 0.15 0.15<br>0.10 0.10 0.10<br>0.05 0.05 0.05<br>0.00 0.00 0.00<br>0.0 0.2 0.4 0.6 0.8 1.0 0 2k 4k 6k 8k 10k 0 25 50 75 100 125 150<br>Binder interface Binder interface dSASA (Å²) # Binder interface residues<br>shape complementarity<br>Fraction Fraction Fraction<br>Fraction Fraction Fraction<br>**----- End of picture text -----**<br>


Figure 29: **Generated binder interfaces vs. PDB multimer inferfaces.** Comparison of bioinformatic metrics between the PDB Multimer reference distribution and successful binders generated by Complexa. 

sequence with ProteinMPNN 20 times and filtering for the best. In our evaluation pipeline, we had a similar workflow of re-designing the sequence 8 times and filtered for the best. Therefore, we skipped the BindCraft built-in sequence re-designing stage after structure relaxation, so that the evaluation of BindCraft samples was consistent with our model and other baselines. The reported sampling time of BindCraft did not include the sequence re-designing stage. 

**RFdiffusion** We used the code and checkpoint provided in the public RFdiffusion repository. We used the default setting in the repository for target-conditioned binder generation. Hotspot conditioning was turned on. We sampled with noise ~~s~~ cale ~~c~~ a and noise ~~s~~ cale ~~f~~ rame set to both 0 and 1 and report the results for noise 0 since these consistently outperformed the noise 1 setting. 

**ProtPardelle-1c** We used the code and checkpoints provided on the public Protpardelle-1c repository. Specifically, we used the cc83 ~~e~~ poch2616 checkpoint for target-conditioned binder generation. The sampling parameters were default: step ~~s~~ cale=1.2, schurns=200, crop ~~c~~ ond ~~s~~ tarts=0.0, and translations=[0.0, 0.0, 0.0]. Hotspot conditioning was set according to Table 4. 

**APM** We used the code and checkpoints provided on the public APM repository. We set both the direction ~~c~~ ondition and direction ~~s~~ urface to null, following the instruction from authors for binder generation. 

**BoltzDesign1** We used the code and checkpoints provided in the public BoltzDesign1 repository. For protein targets, we set the flag use ~~m~~ sa=true while generating binders. We turned off the built-in LigandMPNN (Dauparas et al., 2025) sequence re-design and AlphaFold (Abramson et al., 2024) and rather used the identical fixed interface LigandMPNN re-design in our evaluation pipeline. We turned off the Rosetta (Alford et al., 2017) energy scoring because it was redundant in our evaluation. 

**AlphaDesign** We used the AlphaDesign code released publicly on Zenodo. We used the default setting provided for the target-conditioned binder generation. We set the parameter design ~~m~~ ax ~~i~~ ter=200 as instructed. We skipped the AlphaDesign built-in sequence re-designing model and used the best-of-8 ProteinMPNN strategy in our evaluation pipeline to be consistent with other baselines. For the sampling of all baselines and our Complexa model, we set a computation budget of 4 NVIDIA A100 hours for each sample. AlphaDesign could exceed the budget for large targets. For example, only 1 of the 200 samples of target VEGFA finished within 4 hours. Those unfinished samples were unfortunately considered as fail cases during the benchmark of # unique successes with certain GPU hours budget (e.g. Table 7). 

50 

Published as a conference paper at ICLR 2026 

**==> picture [392 x 388] intentionally omitted <==**

Figure 30: Binders generated by Complexa for the challenging large multi-chain targets TNF- _α_ (three-chain target), IL17A (two-chain target), and H1 (two-chain target; two different binders visualized). All shown binders meet the in-silico success criteria. Binders are visualized in cartoon representation, including side chains, multi-chain targets in surface representation. See Sec. I.4. 

## K ADDITIONAL VISUALIZATIONS 

In Fig. 30, we show successful de novo binders generated by Complexa for the challenging multi-chain targets TNF- _α_ (three-chain target), IL17A (two-chain target), and H1 (two-chain target). 

In Fig. 31, we show successful small molecule binders generated by Complexa for the four small molecules SAM, IAI, FAD and OQO. 

In Fig. 32, we show fold class-conditioned binder generation with Complexa for five different targets, controlling secondary structure content. 

## L DECLARATION ON USAGE OF LARGE LANGUAGE MODELS 

Large Language Models were used during the preparation of the manuscript exclusively to catch typographical and grammatical errors and to improve writing style. Beyond that, no LLMs were involved in the research or the project in any way. 

51 

Published as a conference paper at ICLR 2026 

**==> picture [392 x 467] intentionally omitted <==**

Figure 31: Binders generated by Complexa for small molecule targets SAM, IAI, FAD and OQO (see Sec. E). All shown binders meet the in-silico success criteria. 

52 

Published as a conference paper at ICLR 2026 

**==> picture [392 x 451] intentionally omitted <==**

Figure 32: Fold class-conditioned binders generated by Complexa for five different targets. We control the secondary structure content through conditioning on C-level CAT labels “Mainly Alpha”, “Mainly Beta” or “Mixed Alpha Beta” (Dawson et al., 2016; Geffner et al., 2025). We can observe that the generated binders follow the conditioning, exhibiting primarily alpha helices, beta sheets, or both. All shown binders meet the in-silico success criteria. Binders are visualized in cartoon representation, including side chains, targets in surface representation. 

53 

Published as a conference paper at ICLR 2026 

Table 14: Hyperparameters for Complexa model training. We denote two versions of Complexa that specialized in generating binders for protein targets and small molecule ligand target as **ProteinProtein** and **Ligand-Protein** , respectively. **Protein-Protein CAT** refers to the model that can generate binders to protein target conditioned on CAT labels. 

|**Hyperparameters**|**Complexa**|**Complexa**|**Complexa**|
|---|---|---|---|
||**Protein-Protein**|**Protein-Protein CAT**|**Ligand-Protein**|
|**Model Architecture**||||
|**Partially Latent Flow Matching**||||
|sequence repr dim|768|768|768|
|sequence cond dim|256|256|256|
|_t_sinusoidal enc dim|256|256|256|
|idx. sinusoidal enc dim|256|256|256|
|fold class cond dim|0|256|0|
|pair repr dim|256|256|256|
|seq separation dim|128|128|128|
|pair distances dim (**x**_t_)|30|30|30|
|pair distances dim (ˆ**x**(**x**_t_))|30|30|30|
|pair distances min (˚A)|1|1|1|
|pair distances max (˚A)|30|30|30|
|# attention heads|12|12|12|
|# transformer layers|14|14|14|
|# trainable parameters|159 M|159 M|159 M|
|**VAE**||||
|enc/dec sequence repr dim|768|768|768|
|enc/dec # attention heads|12|12|12|
|enc/dec # transformer layers|12|12|12|
|enc/dec sequence cond dim|128|128|128|
|enc/dec idx. sinusoidal enc dim|128|128|128|
|enc/dec pair repr dim|256|256|256|
|latent dimension|8|8|8|
|# trainable parameters|256 M|256 M|256 M|
|**Training Details**||||
|**VAE AFDB training**||||
|Dataset|AFDB monomer|AFDB monomer|AFDB monomer|
|max sequence length|256|256|512|
|# train steps|500k|500k|140K|
|train batch size per GPU|14|14|5|
|learning rate|1e-4|1e-4|1e-4|
|optimizer|Adam|Adam|Adam|
|# GPUs|16|16|32|
|**VAE PDB fne-tuning**||||
|Dataset|PDB|PDB|N/A|
|# train steps|40k|40k|N/A|
|train batch size per GPU|12|12|N/A|
|learning rate|1e-4|1e-4|N/A|
|optimizer|Adam|Adam|N/A|
|# GPUs|16|16|N/A|
|**Partially Latent pre-training**||||
|Dataset|AFDB monomer|AFDB monomer|AFDB monomer|
|max sequence length|256|256|512|
|# train steps|540K|540K|270K|
|train batch size per GPU|12|12|5|
|learning rate|1e-4|1e-4|1e-4|
|optimizer|Adam|Adam|Adam|
|# GPUs|32|32|48|
|**Partially Latent fne-tuning**||||
|Dataset|Teddymer+PDB|Teddymer|PLINDER+AFDB monomer|
|# train steps|290K|200K|60K|
|target dropout|0%|0%|50%|
|use LoRA|False|False|True|
|LoRA rank|N/A|N/A|32|
|LoRA_α_|N/A|N/A|64|
|train batch size per GPU|6|6|5|
|learning rate|1e-4|1e-4|1e-4|
|optimizer|Adam|Adam|Adam|
|# GPUs|96|96|96|



54 

