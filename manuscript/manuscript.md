---
lang: en-GB
---

::: {custom-style="Thesis Title"}
Omniverso: partially latent flow matching for de novo antibody and nanobody design
:::

::: {custom-style="Thesis Subtitle"}
Model, data, training and evaluation design, with the code of the base model
:::

::: {custom-style="Author"}
Danil Kotelnikov
:::

::: {custom-style="Author"}
Institute of Biomedical Chemistry (IBMC), Moscow
:::

::: {custom-style="Thesis Date"}
12 October 2026
:::

::: {custom-style="Figure Note"}
The Results, the Discussion and the Conclusions are blank because this paper specifies a design and reports no result. The Supplementary Information holds the mathematics, the data tables, the evaluation protocol, the code and the computational budget.
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Front Heading"}
Abstract
:::

**Background.** Antibodies and single-domain nanobodies bind a chosen epitope through a few hypervariable loops. Generative models for protein structure now propose binders on a computer. The published antibody generators differ in conditioning, in how they treat the framework, in training data and in evaluation, and their reported numbers do not come from one shared benchmark.

**Objective.** Omniverso is a system for the de novo design of VHH and Fv binders against a chosen antigen and epitope. This paper specifies the model, data, training and evaluation design of its base model and of the full system, and supplies the code of the base model, so that the work can be repeated from the text and the code package.

**Methods.** The base model is a partially latent flow-matching model configured for training from random initialisation on an unconditional task, and no released weights are loaded. An autoencoder with 255,873,676 parameters maps each residue to C-alpha coordinates and an 8-number latent. A denoiser with 153,102,091 parameters learns the velocity field of that state on independent coordinate and latent clocks. Both networks are configured for training on two A100 cards, and the number of updates follows from the measured update time. Trunk arithmetic is BF16, and coordinates, losses, optimiser state and averaged weights stay FP32. The full system adds antigen conditioning, an interface-prediction layer, steering, maturation, judging, a self-proteome specificity panel and fixed-size portfolio selection, specified as a design. Evaluation uses leakage-controlled splits with a temporal holdout and compares with other groups through their published numbers only. The panels are not matched.

**Results.**

**Conclusions.**

**Keywords.** antibody design; nanobody; flow matching; latent diffusion; specificity; in silico evaluation; reproducibility

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

::: {custom-style="Front Heading"}
Contents
:::

⟦TOC:toc⟧

::: {custom-style="Front Heading"}
List of figures
:::

⟦TOC:lof⟧

::: {custom-style="Front Heading"}
List of tables
:::

⟦TOC:lot⟧

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Introduction {#sec_intro}

## Antibodies, nanobodies and the design problem {#sec_intro_biology}

Antibodies are the largest class of biotherapeutics [1]. Each one binds its target through a few loops on its variable domains. A design that aims at a chosen patch of a chosen antigen has to produce those loops, the scaffold that holds them, and a molecule that a cell can make and a patient can tolerate.

**Variable-domain architecture.** A conventional antibody variable domain folds from antiparallel $\beta$-strands. They form four framework regions (FR1 to FR4) and carry three hypervariable loops, the complementarity-determining regions CDR1 to CDR3 [2]. A heavy-chain domain (VH) and a light-chain domain (VL) pair to form the variable fragment (Fv), so its binding site has six loops [3]. The loops are the main route to the antigen but not the only one. Loop definitions from Kabat, Chothia or the international ImMunoGeneTics information system (IMGT) may miss about 20 percent of the antigen-binding residues, and framework residues contact the antigen in many complexes [3]. In the IMGT analysis, 15 of 19 canonical loop shapes of CDR1 and CDR2 correspond to a single loop length. The same analysis finds no such correspondence for CDR3, whose length, sequence and flexibility vary too much [2]. A generator therefore cannot draw CDR3 from a short list of known shapes.

Camelids also make antibodies that consist of heavy chains only [4]. Their antigen-binding domain, the VHH, works without a partner chain [5]. A VHH has the fold of a VH with three CDRs and a mass of about 12 to 15 kDa [6, 7]. Its CDR3 averages 18 residues, against 12 in mouse and 14 in human antibodies. Some VHH add a disulfide between CDR3 and CDR1 (camels) or CDR2 (llamas) [6].

In a conventional antibody, one face of the heavy-chain domain meets VL. Four FR2 positions (IMGT 42, 49, 50 and 52) lie on that face and usually carry Val 42, Gly 49, Leu 50 and Trp 52 in VH. In heavy-chain antibodies, where the face is exposed, they carry smaller or more hydrophilic residues, typically Phe or Tyr 42, Glu 49, Arg 50 and Gly 52 [2, 6]. IMGT uses the residues at these four positions to tell a VHH from a VH. The word nanobody is also used for constructs with more than one variable domain [2]; this manuscript uses VHH for the single domain. A VHH paratope draws on the framework more than a conventional one. Gordon et al. analysed 345 single-domain complexes and report that IMGT positions 66, 52, 55 and 42 lay in the interaction-defined paratope in 50.4, 31.6, 27.2 and 24.1 percent of the structures [8].

**Numbering the domain.** Insertions and deletions make a raw sequence index unreliable for comparing loops of different length. The same index can fall in a framework strand in one antibody and at a loop tip in another. The IMGT scheme gives corresponding positions the same label in heavy, light and VHH domains [9]. It divides the domain into four framework regions and three CDRs [2].

FR1 spans positions 1 to 26 and holds Cys 23. CDR1 spans 27 to 38, with gaps at the apex when it is shorter than 12 positions. FR2 spans 39 to 55 and holds Trp 41 and the four VHH hallmark positions. CDR2 spans 56 to 65, with gaps at the apex when it is shorter than 10. FR3 spans 66 to 104 and holds a hydrophobic residue at 89 and Cys 104. CDR3 spans 105 to 117. FR4 spans 118 to 128, and Phe or Trp 118 starts the J-segment motif F/W-G-X-G. The Methods give the region limits as the masks use them (⟦SEC:sec_immunoglobulin_numbering⟧).

A CDR3 longer than 13 residues gains positions between 111 and 112, added in the order 112.1, 111.1, 112.2, 111.2 [2]. Along the chain these read 111, 111.1, 111.2, 112.2, 112.1, 112, so sorting the labels as decimal numbers would scramble the sequence. The tool ANARCI assigns IMGT, Kabat, Chothia, Enhanced Chothia or AHo numbers by aligning a sequence to hidden Markov models of germline domains [10].

**Formats.** A design can take one of three formats. The format fixes how many variable domains the design must produce, whether a partner chain constrains them, and what a later measurement refers to. A VHH is one heavy-chain variable domain, so the design supplies three CDRs on a framework suited to a single domain. An Fv is a non-covalent VH/VL pair. It needs six CDRs, two frameworks and a consistent pairing. A single-chain variable fragment (scFv) joins VH and VL in one chain with a linker, and adds the linker length and the domain order to the design. The full system starts with VHH and adds Fv and scFv after their acceptance gates (⟦SEC:sec_immunoglobulin⟧).

Isolated VH or VL fragments are reported to be sticky and poorly soluble, with reduced affinity, although some keep their specificity. In an Fv, FR2 residues influence the VH/VL contact and so the relative orientation of the CDRs, which makes the pairing part of the design [3]. An scFv joins the domains with a flexible glycine- and serine-rich linker that has to span about 3.5 nm, and either domain can come first [11]. Antigen-binding fragments (Fab) and immunoglobulin G (IgG) add constant domains. In some systems these change the affinity or specificity of an unchanged variable domain [3]. A result for one construct needs justification before it is applied to another.

**Epitope and paratope.** The paratope is the binding site on the antibody. The epitope is the binding site on the antigen [3]. A complex structure supports a contact-based definition: an antigen residue belongs to the epitope when any of its heavy atoms lies within a cut-off distance of a heavy atom of the antibody. The set grows with the cut-off and depends on the conformation and assembly of the antigen. The design uses a cut-off of 4.5 Å.

An epitope is defined relative to the antibody that recognises it. The amino-acid composition of epitopes is nearly the same as that of other surface residues, and the epitope depends to a great extent on the antibody [3]. Registering an epitope states the surface patch a design should contact. It does not show that a candidate recognises that patch.

Contact is a weaker statement than energy. Binding energy can concentrate in a few interface residues, the hot-spot hypothesis [3]. Competition between two antibodies does not prove a shared epitope, because antibodies on closely adjacent or minimally overlapping epitopes can displace one another, reversibly and in a dose-dependent way [12]. Antigens may also carry mobile glycans that shield potentially large fractions of the protein surface [13]. An epitope read from a bare protein structure can be partly covered on the native molecule.

**What a binder design must satisfy.** A binder proposed for a registered antigen and epitope has to meet five requirements together. The full system assesses them through separate computational checks.

- **Sequence acceptance.** Complete numbering, region assignments that fit the format, the two conserved cysteines (23 and 104) and no unpaired cysteine. These rules screen sequences. They do not show that the domain folds or forms a disulfide bond.
- **Target contact.** A predicted pose that contacts the registered epitope and is accessible on the native antigen. Affinity and kinetics need measurement.
- **Specificity.** Low or no binding to a named off-target panel under stated conditions. Polyspecificity is a recognised obstacle to developing antibodies found by in vitro display [14].
- **Developability.** Raybould et al. describe five computed risk metrics: total CDR length, surface hydrophobicity, positive and negative charge in the CDRs, and asymmetry of heavy- and light-chain charge [15]. Asparagine (Asn) deamidation and aspartate (Asp) isomerisation in CDRs depend on local flexibility and structure [16]. A new N-glycosylation sequon, the motif that permits attachment of a glycan, can alter antigen binding [17].
- **Immunogenicity risk.** A repertoire-based humanness score, whose association with clinical immunogenicity its authors reported for their data [18], and a predictor of antigen presentation by major histocompatibility complex (MHC) class II molecules [19]. Both are proxies.

The published developability thresholds derive from clinical-stage antibodies, and one metric compares heavy- and light-chain charge [15]. Single-domain formats have no light chain, so applying the guideline to them needs separate justification.

**Why design is attempted and what a computation can show.** Discovery by immunisation or by in vitro display selects binders from an animal repertoire or a library. Display allows defined selection conditions and returns the sequence at once [20]. Design can start from the target instead. The epitope is stated first, and liabilities are screened before any molecule is made.

Computed results differ in what they can support. Some are exact checks of a rule, such as a cysteine count, or algorithmic assignments, such as a numbering. Others are model outputs checked against held-out reference data, which needs trustworthy labels and a stated split, or predicted structures with a confidence score. None of these results shows that a designed molecule binds, separates its target from other proteins or can be expressed. Those statements need assays on the exact construct. Confidence scores are easy to over-read: independent benchmarks report that the interface predicted TM-score of structure predictors often fails to separate cognate from shuffled antibody-antigen pairs (⟦SEC:sec_intro_structure⟧).

## Computational antibody design before generative models {#sec_intro_predesign}

Computational antibody design has long worked with two unequal data sets. The Observed Antibody Space database holds more than one billion antibody sequences from more than 80 studies [21]. The structural database SAbDab2 holds 22,550 antibody structures from 11,664 PDB entries [22, 23]. Both counts are from October 2026. The ratio is more than 40,000 sequences for each structure. The method families below use these two data sets in different ways. For each one we ask what it gives a designer of binders to a chosen epitope, and where it stops.

**Physics-based docking and Rosetta design.** Docking places a modelled antibody on an antigen and ranks the poses by an energy or a statistical potential. The docking program PIPER, behind the ClusPro server, was much less accurate for antibody-antigen pairs than for other complexes, and an asymmetric potential derived from antibody interfaces improved it [24]. Ambrosetti et al. tested four docking suites on 16 antibody-antigen complexes. HADDOCK, which takes restraints from the CDRs and from the epitope when known, gave the best success rate and model quality, with and without epitope information [25]. SnugDock lets the six CDR loops and the VH/VL orientation move during docking. On 15 test complexes it gave four medium and seven acceptable lowest-interface-energy predictions on the CAPRI rating [26].

Design adds sequence change to the search. Lippow and colleagues designed single mutations from electrostatic terms and combined them. They report a tenfold gain for cetuximab, to 52 pM, and a 140-fold gain for the model antibody D44.1, to 30 pM [27]. RosettaAntibodyDesign (RAbD) grafts CDRs from canonical structural clusters, designs their sequences from cluster profiles and samples backbones with a flexible-backbone protocol. It starts from an experimental or modelled antibody-antigen structure. On 60 native complexes its design risk ratios for the CDRs other than H3 lay between 2.4 and 4.0, and replacing single CDRs raised the affinity of two test complexes by 10 to 50 fold. The authors name sampling and design of the H3 loop as a major challenge for true de novo design [28].

These methods start from an antibody that is already known to bind, or from restraints that place the epitope. They locate or refine a binder. Proposing a binder from scratch for an epitope chosen in advance lies outside what these studies report.

**Antibody language models.** Antibody language models learn the distribution of natural sequences. AntiBERTy and IgLM were each trained on 558 million sequences [29, 30], and AbLang on sequences from the Observed Antibody Space database [31]. IgLM re-designs a span of the sequence, such as one CDR loop, using the residues on both sides. Its infilled CDR libraries had improved in silico developability profiles [30]. Sapiens, a language model trained on the same database, was benchmarked on 177 antibodies and gave humanisation results that the authors rate as comparable to those of human experts [18]. General protein language models also help: with no antigen or structure input, they suggested mutations that raised the affinity of four mature antibodies by up to sevenfold and of three unmatured antibodies by up to 160-fold, with 20 or fewer variants screened per antibody [32].

The limit follows from the input. A sequence model has no antigen, so it cannot choose an epitope. Its likelihood scores resemblance to natural sequences, and any link to binding has to be measured. A large part of each variable domain stays germline, which pulls models towards germline residues, yet mutations away from germline are often vital for specific binding. AbLang-2 was built to reduce this bias [33].

### Structure prediction {#sec_intro_structure}

Two kinds of predictor matter. Antibody-specific models predict the Fv from sequence. DeepAb [34], IgFold [35] and ABodyBuilder2 [36] are examples. IgFold predicts a structure in under 25 s and was run on 1.4 million paired sequences [35]. On 34 recently solved antibodies, the mean CDR-H3 RMSD was 2.81 Å for ABodyBuilder2, 2.90 Å for AlphaFold-Multimer and 3.28 to 3.46 Å for four other tools. CDR H3 was the least accurate loop for every tool in that comparison [36].

General complex predictors read the antibody and antigen sequences together. AlphaFold 2 reached accuracy competitive with experiment for most CASP14 targets [37], and AlphaFold-Multimer extended it to complexes [38]. An independent benchmark found a success rate of 11% for AlphaFold-Multimer on recently released antibody-antigen structures [39]. AlphaFold 3 reports substantially higher antibody-antigen accuracy than AlphaFold-Multimer v2.3 [40]. Boltz-1 and Chai-1 are models of the same class with released weights, and Boltz-2 followed [41–43]. In an independent test with one seed, AlphaFold 3 reached high-accuracy docking for 10.2% of antibodies and 13.3% of nanobodies, and Boltz-1 and Chai-1 for 5% or less [44].

Two further findings matter for design, and the section on evaluation gives the numbers (⟦SEC:sec_intro_evaluation⟧). First, a correct model is often among the samples but not at the top [45]. Second, confidence does not follow binding. The interface predicted TM-score (ipTM) of current predictors ranks cognate nanobody-antigen pairs only weakly above shuffled non-cognate pairs [46]. A design pipeline that filters candidates by these scores inherits both weaknesses: the best model is hard to pick, and cognate pairs are hard to separate from non-cognate ones.

**Inverse folding.** Inverse-folding models predict a sequence for a given backbone. ProteinMPNN recovered 52.4% of native residues on native backbones, against 32.9% for Rosetta, and rescued designs that had failed with Rosetta or AlphaFold [47]. ESM-IF1 recovered 51% on structurally held-out backbones after its training data were extended with AlphaFold2 predictions for 12 million sequences [48]. AntiFold fine-tunes ESM-IF1 on solved and predicted antibody structures. It outperforms existing tools on sequence recovery across the CDRs, and in zero-shot use its predictions correlate more strongly with antibody-antigen affinity [49]. An inverse-folding model needs a backbone, so another method must supply the backbone and its placement on the epitope. Recovery of native residues scores agreement with the natural sequence of a solved structure. Binding to a new antigen is a separate question.

**Chained pipelines.** The families can be chained. One published pipeline combined Ig-VAE scaffolds, ProteinMPNN and RFantibody for sequence design, tFold-Ab and tFold-Ag for structure prediction, four docking programmes, molecular dynamics and humanisation tools [50]. It was semi-automated and set cut-offs on ipTM, predicted aligned error (pAE) and RMSD. It reports computed binding free energies for three humanised nanobody candidates and no assay, and its authors name experimental validation as the next step.

Each family answers part of the design question. Docking and Rosetta design work around a binder that exists. Language models know no antigen. Structure predictors model complexes, and their scores are weak judges of binding. Inverse folding needs a backbone. The studies cited here use different antibodies, antigens, cut-off dates and success definitions, so their numbers cannot be ranked against one another. Several come from preprints that have not been peer reviewed. Generative structure models, covered next, attempt to combine these pieces in one model.

## Generative models of protein structure {#sec_intro_generative}

A generative model of protein structure learns the distribution of known structures and draws new samples from it. Two training recipes dominate the field: denoising diffusion and flow matching. Both turn random noise into a structure through many small steps, and they differ in what the network is asked to predict. The families below lead to La-Proteina and Proteina-Complexa, the two published models on which Omniverso builds. These papers supply architecture, dimensions and a reference for training scale.

**Diffusion and score models.** A diffusion model adds Gaussian noise to a training example in many small steps and trains a network to undo them [51]. In the continuous-time view, the network learns the score, the direction in which the density of noisy data rises fastest. Sampling follows a reverse-time stochastic differential equation, or an equivalent ordinary one, from noise back to data [52]. RFdiffusion brought this recipe to protein backbones. It fine-tuned the structure predictor RoseTTAFold to denoise residue frames and left sequence design to a second network, ProteinMPNN. Its authors tested binders to five targets in the laboratory [53]. Chroma used a diffusion process matched to polymer statistics and samples structure and sequence together; its authors tested 310 designed proteins experimentally [54]. AlphaFold 3 places a diffusion-based architecture inside a predictor of complexes [40].

**Flow matching.** Flow matching trains the same kind of network on a simpler target. Draw a noise sample $\bar q_0$ and a data sample $\bar q_1$, join them by a straight line, and ask the network to predict the velocity along the line. Here $\bar q$ is the state of a design made dimensionless as the Methods describe, and $u\in[0,1]$ is the position on the line. The network output is $v_\theta$, and the expectation $\mathbb E$ runs over pairs and positions:

$$
\bar q_u=(1-u)\,\bar q_0+u\,\bar q_1,\qquad
\mathcal L=\mathbb E\,\bigl\|v_\theta(\bar q_u,u)-(\bar q_1-\bar q_0)\bigr\|_2^2 .
$$

The loss is the squared distance between the network output and the velocity of the line, which is $\bar q_1-\bar q_0$. Averaged over many pairs, the network learns the field that carries the noise distribution onto the data distribution. Generation integrates the learned field from $u=0$ to $u=1$ with an ordinary differential equation solver [55–57].

Gaussian paths include the diffusion paths as special cases [55]. For a straight path from independent Gaussian noise, the score can be read off the velocity $v$, where $p_u$ is the density of states at position $u$:

$$
\nabla_{\bar q}\log p_u(\bar q)=\frac{u\,v(\bar q,u)-\bar q}{1-u}.
$$

A trained flow can therefore also run as a stochastic sampler [58, 59]. Pairing noise and data samples by minibatch optimal transport shortens the lines [60]. Short lines allow few solver steps. FrameFlow used five times fewer steps than the diffusion model it was adapted from [61].

**Models with explicit rotations.** A backbone can be described by one rigid frame per residue: a position and a rotation. FrameDiff diffuses these frames on SE(3), the group of rotations and translations of three-dimensional space, so that the model does not depend on how a protein is oriented [62]. Riemannian flow matching carries the straight-line recipe over to curved spaces such as the rotation group [63]. FrameFlow and FoldFlow apply it to frames [61, 64]. MultiFlow adds a discrete flow over the twenty amino-acid types, a continuous-time Markov chain, and generates sequence and backbone together; it leaves side chains out [65]. FoldFlow-2 conditions on sequence through a frozen protein language model and reports a scaffolding task around the CDR loops of VHH nanobodies [66].

Proteina takes the opposite route. It models C-alpha positions only and uses a transformer with no built-in rotation symmetry. Symmetry is taught by centring each protein and rotating it at random during training. The network keeps a table of features for every residue pair, the pair representation, which biases attention. Triangle layers that update this table are optional. Proteina trains models of 200 M and 400 M parameters on up to 20,874,485 predicted structures [58].

**Latent models.** A latent model runs the generative process in the compressed space of an autoencoder, as latent diffusion does for images [67]. For all-atom proteins the compression answers two difficulties. The number of atoms per residue depends on the residue type, so an atom array that follows the sequence has no fixed shape. The sequence is also categorical, while the flow above acts on continuous variables. A fixed-width continuous latent per residue removes both [68]. PLAID runs diffusion in a shared sequence-structure latent space taken from a pretrained predictor. Its diffusion model is trained on sequences only, so it can use far more data than structure databases hold [69]. LSD generates a coarse latent that decodes to a contact map, then diffuses coordinates conditioned on that map [70]. La-Proteina differs from both: it moves an explicit C-alpha trace and a residue latent together in one flow.

**La-Proteina.** La-Proteina keeps the C-alpha coordinates $x\in\mathbb R^{n_e\times 3}$ explicit and gives each residue a latent $z\in\mathbb R^{n_e\times 8}$ of eight continuous numbers, for $n_e$ transported residues. Together they form 11 numbers per residue. A variational autoencoder learns the latent. Its encoder reads the sequence and all atoms. Its decoder reads $x$ and $z$ and returns residue-type probabilities and Atom37 coordinates, the 37 atom slots per residue, of which the decoded residue type selects the valid ones [68].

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

**Proteina-Complexa.** Proteina-Complexa extends La-Proteina to binder design [71]. The target enters the denoiser as extra tokens: Atom37 coordinates, residue identity and a flag that marks the hotspot residues near which the binder should form. These tokens are joined to the binder tokens, and the pair features cover binder and target together. The autoencoder is unchanged and encodes the binder alone, so one autoencoder serves every target. Training also adds a random global translation to the binder, with a standard deviation of 0.2 nm, so that the model must learn where the binder sits relative to the target.

Training runs in stages. The autoencoder learns on predicted monomers and then on PDB chains. The denoiser learns first on predicted monomers and then on Teddymer, a set of synthetic dimers made by splitting multidomain AlphaFold Database proteins (10 M dimers in 3.5 M clusters), mixed with PDB multimers at a Teddymer to PDB ratio of 8 to 2. At generation the model samples with reduced noise and adds test-time search: best-of-N, beam search, Feynman-Kac steering and Monte Carlo tree search, scored by the confidence of a structure predictor. The paper evaluates protein targets, small-molecule targets and enzyme design by in silico criteria only and tests no binder in the laboratory. It names antibodies only as a possible modality for future work.

### Why partially latent flow matching suits antibody-antigen design {#sec_intro_gen_fit}

This is an argument from the published constructions. Five properties of the construction match the problem.

First, an antibody-antigen interface is made of side chains. Which residue sits at a CDR position, and how its side chain points, decide the contacts. A backbone-only generator leaves sequence to a second network. The partially latent state yields sequence and all-atom coordinates from one flow [68].

Second, the state has a fixed size. Eight latent numbers plus the three C-alpha numbers give 11 numbers per residue whatever the sequence, and every number is continuous. The main generator needs no categorical flow.

Third, the C-alpha trace stays explicit. Proteina-Complexa shows how target tokens, hotspot flags and translation noise place a binder against a target, and an antigen can enter the denoiser the same way.

Fourth, the autoencoder does not depend on the antigen. In Proteina-Complexa only the denoiser sees the target, so one autoencoder serves every antigen.

Fifth, the networks avoid triangle layers. The all-atom baseline P(all-atom), which uses them, ran out of 140 GB of GPU memory beyond 500 residues [68]. An antibody-antigen complex spans several hundred residues, so memory sets a limit.

Neither La-Proteina nor Proteina-Complexa reports an antibody or nanobody result, and neither handles IMGT numbering, framework and CDR roles or heavy-light pairing. Omniverso therefore applies a published construction to a new domain. Antibody generators built on related constructions are surveyed in the next section.

**Published training compute.** The reports state hardware, optimiser steps and batch size but no floating-point operation count for training. ⟦REF:tab_103_compute⟧ lists what each paper states.

| System and stage | Trainable parameters | Training set | Steps, GPUs, batch per GPU | Samples seen (millions) |
|---|---|---|---|---|
| FrameFlow [61] | 17.4 M | 3,938 SCOPe examples below 128 residues | steps n/r; 1 day on 2 A100 GPUs | n/r |
| MultiFlow [65] | n/r | 18,684 PDB proteins of 60 to 384 residues | 200 epochs; 3 days on 4 A6000 | n/r |
| FoldFlow-2 [66] | 21 M (frozen ESM2-650M excluded) | PDB plus filtered synthetic structures | 500 k steps; 4 days on 2 A100-40GB (192 GPU-hours) | n/r |
| RFdiffusion, as listed in [66] | n/r | PDB | 25 k steps; 64 + 8 GPUs; 28 + 3 days, with RoseTTAFold initialisation | n/r |
| Proteina M_FS, 5 triangle layers [58] | 200 M | 588,318 AFDB clusters, 32 to 256 residues | 200 k × 128 × 4 | 102.4 |
| Proteina M_FS, no triangle layers | 200 M | same | 360 k × 96 × 10 | 345.6 |
| Proteina M_21M, 4 triangle layers | 400 M | 20,874,485 AFDB structures, up to 256 residues | 180 k × 128 × 4 | 92.2 |
| La-Proteina autoencoder, 3 stages [68] | about 130 M each, encoder and decoder | AFDB clusters, up to 256, 512, 896 residues | 500 k × 16; 140 k × 32; 180 k × 32; batch n/r | n/r |
| La-Proteina denoiser, 3 models | about 160 M | AFDB clusters up to 512 residues; long-chain pool of 46,942,694 | 390 k × 48 (no triangle layers); 120 k × 96 (triangle layers); 140 k × 128 (long chains); batch n/r | n/r |
| Proteina-Complexa autoencoder, AFDB stage [71] | 256 M (encoder plus decoder) | AFDB monomers, up to 256 residues | 500 k × 16 × 14 | 112.0 |
| Proteina-Complexa autoencoder, PDB stage | 256 M | 110,976 PDB chains | 40 k × 16 × 12 | 7.7 |
| Proteina-Complexa denoiser, pretraining | 159 M | AFDB monomers, up to 256 residues | 540 k × 32 × 12 | 207.4 |
| Proteina-Complexa denoiser, fine-tuning | 159 M | Teddymer plus PDB multimers, 8 to 2 | 290 k × 96 × 6 | 167.0 |

::: {custom-style="Table Caption"}
⟦TAB:tab_103_compute⟧ Training scale stated by the papers behind the generative models in this section. Samples seen are steps × GPUs × batch per GPU, in millions, assuming one microbatch per update. The Proteina-Complexa and La-Proteina runs used A100-80GB cards; the card model of the Proteina runs is not stated. n/r, not reported in the passages read. AFDB, AlphaFold Database.
:::

The SE(3) backbone models trained in days on two to four cards, FoldFlow-2 with a language model pretrained elsewhere. The denoiser of Proteina-Complexa trained in two stages on 32 and then 96 A100-80GB cards and saw 374.4 M samples in total. Test-time search adds inference budgets: Proteina-Complexa uses 16 and 32 GPU-hours per target in its scaling tests and up to 1,100 GPU-hours in one case study. The RFdiffusion row gives the figure listed by the FoldFlow-2 authors.

The base model of this work has 255,873,676 autoencoder parameters and 153,102,091 denoiser parameters (⟦SEC:sec_model_arch⟧). Its budget rule is given in ⟦SEC:sec_training⟧. A sample count measures data seen, and compute also depends on sample length, so the comparison marks scale only.

## Published antibody and nanobody generators {#sec_intro_generators}

Since 2022, several groups have published generators that propose antibodies or nanobodies on a computer, and most report laboratory tests. We read the primary paper, preprint or technical report of each system in ⟦REF:tab_104_generators⟧ in October 2026. The numbers below are those the authors report; none was re-measured. Where versions of a paper differ, the version is named. Several sources are preprints or company reports that have not been peer reviewed. ⟦REF:fig_landscape⟧ places the systems by family, capability and compute.

::: {custom-style="Figure Holder"}
![](out/fig_landscape.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_landscape⟧ **Published antibody and nanobody generators differ in what they report and release, and the figure ranks none of them.** **a,** First public date of 35 published systems in three families. Antibody generators carry their row number from panel b; the mark shows whether the paper reports a laboratory test (filled, yes; half, expression only; open, no). JAM-2† has no date or registry identifier and is drawn as a dashed span over 2025. **b,** What the 21 generators report, by first public date. Half marks mean, by column: framework partly generated; epitope optional; narrower counter-screen; expression only; partial release. **c,** Published compute: GPU-hours (log axis) as stated by the source or calculated from stated cards and days, and Proteina training sample exposures in millions (steps × GPUs × batch per GPU). Origin-1 is read from a plot axis. Sixteen of 21 antibody generators give no GPU-hour figure. ABB2, ABodyBuilder2; AF, AlphaFold; Fab, antigen-binding fragment; Fv, variable fragment; IgG, immunoglobulin G; n/r, not reported; scFv, single-chain Fv; VHH, single-domain antibody variable domain.
:::
| System | Year | Conditioning | Framework | Training data | Laboratory test | Compute |
|---|---|---|---|---|---|---|
| DiffAb | 2022 | Antigen and bound-antibody framework; one CDR at a time | Fixed, from the native complex | 34,781 pseudo-CDR complexes added (v1); size otherwise n/r | None | One A100; hours n/r |
| Absci 2023 | 2023 | HER2, epitope, trastuzumab framework and CDR lengths | Fixed | n/r | About 10^6^ display variants; 421 SPR-confirmed binders; one target | n/r |
| AbDiffuser | 2023 | None; HER2 task on binder-labelled CDR-H3 mutants | Generated | n/r; 169 M parameters | 16 variants of trastuzumab; 37.5% bound HER2 | One A100 80 GB; hours n/r |
| IgDiff | 2024 | None, or all CDRs on a fixed framework | Generated | n/r | 28 sequences expressed; no binding assay | 144 A10G GPU-hours (fine-tuning) |
| IgGM | 2024 | Antigen, framework sequence, optional epitope | Sequence fixed | Structures to 2022-12-31 | 7 of 60 scFv bound PD-L1 (2025 preprint) | 1,920 A100 GPU-hours (two stages) |
| RFantibody | 2024 | Target, hotspots, framework, CDR lengths | Fixed | Antibody complexes; size n/r | Six targets; binders to four epitopes; cryo-EM | n/r |
| Germinal | 2025 | Predicted antigen structure, epitope, framework | Fixed by sequence bias | No network trained | Four targets; BLI binders; one cryo-EM | 200 to 500 H100 GPU-hours per 200 to 400 designs |
| mBER | 2025 | Target, one hotspot, partly masked VHH | Fixed (IGHV3-23 based) | No network trained | 145 targets by pooled phage display | n/r |
| BoltzGen | 2025 | Target, scaffold, optional binding site | Fixed (four scaffolds) | PDB to 2023-06-01 | Nine targets (v1); nanomolar binders for six | n/r |
| Chai-2 | 2025 | Target, up to four epitope residues | Fixed (five VHH, five VH-VL) | Structures before 2021-09-30 | 52 targets; 15.5% of tested designs bound; five cryo-EM structures | n/r |
| JAM-2† | 2025 | Target; epitope in the second set | CDRs plus a few FR2 and FR3 residues | n/r | 16 targets; mean success 39% (VHH-Fc), 18% (antibody) | n/r |
| Latent-X2 | 2025 | Target, one to four hotspots, framework, CDR lengths | Fixed (five VHH, five Fv) | n/r | 18 targets; validated binders for nine | n/r |
| Origin-1 | 2026 | Antigen, epitope, framework, CDR lengths | Fixed (four therapeutic) | Structures before 2024-01-01 | Ten targets; hits for four; cryo-EM | Search up to about 1,005 H200 GPU-hours per target (v2) |
| tFold system | 2025 | Antigen, epitope, framework | Fixed germline | Structures to 2021-12-31 | Four targets; pooled phage libraries | n/r |
| GeoFlow-V3 | 2025 | Antigen, up to 10 epitope residues | Fixed (h-NbBcII10 FGLA) | n/r | Five targets; up to 50 designs per campaign | n/r |
| GaluxDesign | 2025 | Target, two to six epitope residues | n/r | n/r | Six targets, eight epitopes; ELISA and BLI | n/r |
| UniMoMo | 2025 | Binding-site residues; optional framework | Fixed | 9,473 complexes | None | n/r |
| AgForce | 2026 | Antigen, epitope, framework | Fixed | 2,338 complexes (CHIMERA-Bench split) | None | About 2 H100 GPU-hours |
| Ophiuchus-Ab | 2026 | None | Fixed for infilling, generated for humanisation | 2,511,612 OAS pairs | None | 8 A100 GPUs, 100 k steps; hours n/r |

::: {custom-style="Table Caption"}
⟦TAB:tab_104_generators⟧ Published antibody and nanobody generators, as the primary texts report them (Germinal: version 3). Compute is training unless stated, in GPU-hours where cards and time are given. n/r, not reported. CDR, complementarity-determining region; FR, framework region; Fv, variable fragment; scFv, single-chain Fv; SPR, surface plasmon resonance; BLI, biolayer interferometry; OAS, Observed Antibody Space. †, technical report without a registry identifier.
:::

**CDRs on a given complex.** The first generators work on a complex or scaffold that already exists. DiffAb diffuses amino-acid types, positions and orientations to redesign one CDR at a time, given the antigen and the framework of the antibody bound to it. Its final test set holds 19 complexes from five CDR-H3 clusters, and it reports no laboratory test [72]. AbDiffuser and IgDiff generate the paired variable region, framework included, and take no antigen as input [73, 74]. Both tested few variants. For AbDiffuser, 37.5% of 16 submitted variants of trastuzumab bound HER2. For IgDiff, 28 sequences were expressed and no binding was measured. Absci's zero-shot study redesigned the heavy-chain CDRs of trastuzumab against HER2 with the epitope and framework given. The top 1,000 designs bound at 10.6% for CDR-H3 alone and 1.8% for all three heavy CDRs (version 4) [75].

IgGM generates CDR sequences and the structure of the whole variable region from the antigen structure, the framework sequence and an optional epitope [76]. Its benchmark uses 60 antibodies and 27 nanobodies released in the second half of 2023, after removal of sequences similar to the training set. A design counts as a success when DockQ exceeds 0.23, and the success rates are 0.433 for antibodies and 0.415 for nanobodies. A 2025 preprint adds one laboratory test: seven of 60 scFv designs against the PD-1 site of PD-L1 bound [77].

**Epitope-conditioned design with public models.** RFantibody fine-tunes RFdiffusion on antibody complexes. The user supplies the target structure, hotspot residues, a framework and the CDR lengths. ProteinMPNN designs the CDR sequences, and a fine-tuned RoseTTAFold2 filters the designs [78, 79]. Six targets were designed and binders to four epitopes were confirmed. Yeast display screened about 9,000 designs per target, and single-concentration SPR tested 95 per target. Success rates were 0 to 2% per target and the best affinities ran from 78 nM to 5.5 µM. A cryo-EM structure of one influenza haemagglutinin VHH matched its design at 3.0 Å. The authors classify the structure of one RBD VHH as a design failure. Later versions add scFvs, and the working scFvs came from heavy and light chains recombined across designs.

Germinal and mBER train no network. They optimise CDR sequences on a given framework by gradient descent through AlphaFold-Multimer. Germinal adds an antibody language-model term and a sequence-redesign step [80, 81]. It tested 43 to 101 nanobodies for each of four targets chosen by the authors. In version 3, BLI confirmed 7 of 25 PD-L1 designs taken to BLI, 2 of 11 for IL3, 4 of 11 for IL20 and 5 of 20 for BHRF1.

mBER designed 1,153,241 VHH sequences against 436 human cell-surface proteins and measured binding on 145 targets by pooled phage display [82]. On-design hit rates were significantly raised for 65 of the 145 targets (45%), and the median hit rate per design was about 0.4% among the 78 targets with any on-design binding. The paper reports no affinity and no structure.

BoltzGen is a binder-design model built on the Boltz-2 architecture. For nanobodies it fixes one of four default scaffolds and replaces the three CDRs with loops of random length [83]. In version 1, up to 15 nanobodies were tested for each of nine targets that the authors call novel, and nanomolar binders were found for six of the nine. Version 2 separates a screening hit from a confirmed binder and adds a tenth target.

**Company reports.** Chai Discovery, Nabla Bio, Latent Labs and Absci report antibody design. The first three offer access only through partnerships or a platform. Chai-2 designs VHH and scFv from a target structure and up to four epitope residues, and designs all CDR residues and their lengths on a scaffold chosen by the user [84]. On 52 targets, with up to 20 designs tested per target and format, 15.5% of tested designs bound by BLI (20.0% VHH, 13.7% scFv). At least one binder was found for 26 targets. A second report reformats scFv hits as 88 IgGs, compares their developability with clinical antibodies, and shows five Fab-antigen cryo-EM structures at 2.9 to 3.9 Å in version 2 [85].

JAM-2† is a technical report of Nabla Bio, a PDF on the company website (`nabla-public.s3.us-east-1.amazonaws.com/2025_Nabla_JAM2.pdf`). It has no DOI, arXiv number or PubMed entry, is named here by its location and is not in the reference list. It tests VHH-Fc and full-length antibodies. On 16 targets with 45 designs per format, the report gives a mean per-target success of 39% for VHH-Fc and 18% for antibody. A second set of 10 targets with 20 chosen epitopes each was screened by yeast display, with about 600 VHH designs per epitope. For the GPCRs CXCR4 and CXCR7, 86 of 736 and 28 of 728 designs bound. The first JAM paper tested pooled libraries of about 10,000 designs per target, with hit rates of 0.03 to 0.19% [86].

Latent-X2 designs VHH and scFv from the target structure, one to four hotspot residues and one of five VHH or five Fv frameworks [87]. On 18 targets, 4 to 24 designs per modality and target gave validated binders for nine. The preprint ties "validated" to a reproducible five-point BLI or SPR fit. It also reports immunogenicity assays on one target, with four VHH and ten donors.

Origin-1 combines an all-atom diffusion model fine-tuned from Boltz-1, a sequence-design model and a co-folding score. It designs six CDRs on four therapeutic frameworks and tests full-length antibodies [88]. Its ten targets have no complex structure in the PDB and at most 60% identity to any protein that has one. With at most 95 antibodies tested per target, hits were found for four targets, one to four each. Cryo-EM at 3.0 to 3.1 Å matched two designs (version 1). The authors state that their hit rates are lower than others have recently reported.

Other groups report related systems. The tFold system of Wu and colleagues selected scFv from pooled phage libraries of 10,000 designs for each of four targets [89]. GeoFlow-V3 and GaluxDesign report five and six targets, with up to 50 designs per campaign or epitope [90, 91]. TFDesign-sdAb adds Protein A binding to existing single-domain antibodies by mutating framework residues; it modifies a known antibody and proposes no binder from scratch [92]. UniMoMo, AgForce and Ophiuchus-Ab report computational benchmarks only, and the last has no antigen input [93–95].

**Framework handling.** The systems differ most in how they treat the framework. Of the 19 systems in ⟦REF:tab_104_generators⟧, twelve keep it fixed outright, and two more, IgGM and Germinal, hold it by its sequence or by a bias. Several draw it from a short list: four scaffolds for BoltzGen and Origin-1, five VHH and five Fv frameworks for Latent-X2, and five VHH and five VH-VL frameworks for Chai-2. Germinal's bias still permits mutation. IgGM takes the framework sequence from the user and generates its structure. JAM-2† generates the CDRs and a few adjacent framework 2 and 3 residues that contact the antigen; the first JAM paper does not state how the framework is chosen. AbDiffuser and IgDiff generate the framework but take no antigen.

The primary texts report no epitope-conditioned generation of the whole framework, and none compares fixed and generated frameworks at matched compute. A fixed framework lets the authors pick one with known properties; Chai-2 used VH3-23 and VH3-66 for their thermostability. Whether a fixed scaffold limits the reachable epitopes is not reported.

**Validation and specificity.** Binding is the usual readout, by BLI, SPR, yeast or phage display, or ELISA. Structures of designs are reported for RFantibody, Germinal (one scFv at 3.9 Å), Chai-2 (five complexes) and Origin-1 (two in version 1, three in version 2). No primary text reports a self-proteome panel, and the specificity tests are narrow. Chai-2 tested six antigens, and one of 23 designs bound above background. BoltzGen tested human serum albumin, JAM-2† ovalbumin, and Origin-1 two non-antigen proteins together with cross-design checks. The pooled mBER screen gives the widest view: among the 331,578 designs whose targets were screened, it found 2,207 on-design hits and 11,040 off-design hits. Chai-2, JAM-2†, Latent-X2 and Origin-1 report developability panels on expression yield, size-exclusion profile, hydrophobicity and polyspecificity. Compute is rarely stated, and GPU-hours do not transfer between card types; ⟦REF:tab_104_generators⟧ lists what each paper gives.

### Protocols behind the reported rates {#sec_intro_gen_protocol}

Six features of the study protocols determine the size of a reported rate.

- **Targets.** Each study chose its own, and overlap is rare. The examples span one-target studies and the pooled screen of mBER on 145 targets. Target counts must be read with the assay format and the candidate-selection procedure. JAM-2† tests 16 targets that overlap the Chai-2 study, in other formats. Epitopes were chosen by the authors, often from known complexes.
- **Novelty and cut-off.** Chai-2 excludes antigens above 70% identity over 80% coverage to antibody antigens released before 30 September 2021. BoltzGen excludes proteins above 30% identity in any bound PDB structure and trained on structures up to 1 June 2023. Origin-1 allows at most 60% identity to any protein with a complex and trained on structures before 1 January 2024. The tFold system trained on structures to 31 December 2021, and IgGM to 31 December 2022. The main texts of RFantibody, Germinal, mBER and Latent-X2 state no such criterion.
- **Designs tested.** Counts run from 4 to 24 per target and modality (Latent-X2) through 15 (BoltzGen) and up to 20 (Chai-2) to 43 to 101 (Germinal), and pooled libraries test 10,000 or more. A rate on individually tested designs and a rate on a pool are on different scales.
- **Selection before testing.** Tested designs are the best-ranked by structure-predictor confidence, so a rate depends on the filter and on the pool it drew from. The pass rate before filtering is rarely given.
- **Success definition.** Thresholds include a BLI response above 0.1 nm at one concentration (Chai-2 at 5 or 10 µM, JAM-2† at 500 nM), a reproducible five-point kinetic fit (Latent-X2) and an ELISA signal three times the negative control (tFold system). Origin-1 requires SPR above 10 RU at 2 µM with no off-target binding, and mBER uses pooled enrichment tested by Fisher's exact test. Formats also differ: monovalent VHH, dimeric VHH-Fc, scFv and IgG.
- **Level of the rate.** A rate per design, per epitope or per target answers different questions. At least one binder was found for 26 of 52 targets (Chai-2), 9 of 18 (Latent-X2), 6 of 9 (BoltzGen) and 4 of 10 (Origin-1).

Reported numbers also change between versions. Germinal's BHRF1 count fell from 11 of 20 in version 1 to 5 of 20 in version 3. BoltzGen redefined its hit between versions. The cryo-EM resolutions in the second Chai-2 report changed from 3.5 to 5.7 Å in version 1 to 2.9 to 3.9 Å in version 2. A rate is therefore quoted with its version.

**Independent comparisons.** The AIntibody challenge is a blinded, prospective comparison. It used a single antigen, the SARS-CoV-2 receptor-binding domain, asked for CDR redesign on fixed frameworks, and collected 511 sequences from 29 organisations [96]. Its authors report that design outside the library was highly variable and that many submissions did not outperform standard selections. The main text of that paper names none of the generators in ⟦REF:tab_104_generators⟧. CHIMERA-Bench retrains eleven earlier CDR generators on shared epitope-group, antigen-fold and temporal splits, and could not evaluate several methods under leakage control, RFantibody among them [97]. No shared benchmark connects the epitope-conditioned systems.

**Weights and licences.** Code and weights are released for DiffAb (Apache-2.0), IgGM, RFantibody, BoltzGen and mBER (MIT). Germinal's code is under Apache-2.0 but needs PyRosetta and IgLM, which carry non-commercial terms. The tFold code is under a non-commercial licence. Chai-2, JAM, JAM-2† and Latent-X2 are available only through partners or a platform. The Origin-1 repository holds designs and data; model weights were not found. The base model described here loads no released weights.

## Evaluation, specificity and developability {#sec_intro_evaluation}

A generated antibody is typically judged in three steps. A structure-prediction model scores the designed sequence against the antigen, property predictors screen the survivors, and a small set goes to the laboratory. The first step does most of the filtering, and the scoring model is a trained network with its own error rate. One benchmark paper describes the common workflow as generating thousands to millions of candidates and filtering them on internal confidence scores such as pLDDT, ipTM and PAE [46]. Such filters help: using AlphaFold2 or RoseTTAFold to assess whether a designed sequence folds and binds as designed raised de novo binder success nearly 10-fold [98].

**Leakage and temporal holdouts.** A result is only as informative as the separation between the test set and everything the model has seen. One analysis reports major leakage under common splits by sequence or metadata similarity and recommends splitting on the three-dimensional similarity of interfaces [99]. A model can also meet the test set in pretraining: for protein melting-point prediction, a split that accounts for the pretraining corpus changed the measured performance consistently against a naive split [100]. For antibody design, CHIMERA-Bench states that methods are evaluated on different SAbDab snapshots, non-overlapping test sets and incompatible metrics, and provides splits for unseen epitopes, unseen antigen folds and later-deposited targets [97]. A temporal holdout works only when its date belongs to the right model. One benchmark of 110 antibody-antigen complexes was cut at 30 September 2021, the training cut-off its authors state for all four methods tested [45]. Another used public entries deposited after May 2024 plus confidential structures [101]. A date alone does not exclude an old antibody redeposited with a new antigen variant, so identity and structure checks accompany it.

This study uses four leakage axes. Antigen sequence identity is limited to 40% at 80% coverage and antigen structure to a TM-score of 0.50 at 80% coverage. Epitope overlap is limited to a Jaccard index of 0.30 on residues within 4.5 Å of the partner, and CDR-H3 identity to 80% at 80% coverage. Records linked on any axis go to the same side of the split, and a temporal cut-off of 1 January 2025 by PDB deposition date sends records deposited on or after it to the holdout (⟦SEC:sec_data_leakage⟧). These checks are a floor. They miss shared interface geometry, overlap with a foundation model's pretraining corpus, and group-level links such as lineages, assay plates and campaigns. A claim that a model has not memorised its answer needs a prospective cohort collected after the model is frozen.

**Co-folding judges and their calibration.** A co-folding judge predicts the antibody-antigen complex and returns a confidence score. Three questions decide whether it can be used: does it find a correct pose, can it pick that pose among its own samples, and does its confidence separate binders from non-binders?

Pose accuracy for antibodies is low. FoldBench reports antibody-antigen failure rates above 50% for current methods [102]. On a benchmark of structures deposited after May 2024, the success rates of seven predictors rarely exceed 25% [101].

Picking the pose is the second weakness. For AlphaFold 3 on 110 antibody-antigen complexes unseen in training, the mean DockQ of the best of 200 models rose above 0.5, while the model ranked first by the judge's own confidence reached about 0.37. The authors trace the gap to errors in the predicted aligned error [45]. SNAC-DB finds the same pattern for Boltz-2 on 101 nanobody complexes. Across 1 to 1,000 samples per target, oracle selection improves from 11.9% to 50.5% success, while confidence ranking stays between 10.9% and 14.9% [101]. More samples raise the best pose the judge could return and leave the pose it does return largely unchanged.

Separating binders from non-binders is the third. Smorodina and colleagues paired 106 cognate nanobody-antigen complexes with 11,342 shuffled pairings. The average precision with which ipTM ranked cognate above shuffled pairs was 0.187 for AlphaFold 3, 0.067 for Chai-1 and 0.026 for Boltz-2, against a random baseline near 0.011. More sampling improved the structures without improving the separation [46]. The authors assume the shuffled pairs do not bind and note that a small share may. The score also depends on the input construct. ipTM falls when disordered or accessory regions are included although the interface is unchanged, and an interface-restricted score, ipSAE, separates true from false complexes better than ipTM does [103]. Across 3,766 designed binders against 15 targets, ipSAE outperformed ipAE and ipTM, and performance varied by target [104].

Designs chosen by a model are not an independent sample of the data that model was fitted on, and finite-sample confidence sets exist for that dependence [105]. Calibration is therefore measured on the population being judged. A judge report states the model, version, seeds, construct, score and threshold, with its error rate on decoys and on designs. The share of all designs that the judge admits and an external assay then fails is the quantity of interest (⟦SEC:sec_judging⟧).

### Specificity, developability and immunogenicity {#sec_intro_eval_specificity}

**Specificity.** Specificity is relative to a panel. A candidate is specific if it binds the target and does not bind a named set of other proteins under a stated assay. Panels hold orthologs from the pharmacology species, paralogs, abundant circulating proteins and, for a systemic drug, membrane and secreted human proteins. A panel samples the proteome, so a clean result holds for its members only. Polyreactivity belongs to the candidate alone. The polyspecificity-reagent assay is a flow-cytometric readout compatible with yeast display, and it correlates with cross-interaction chromatography, a solubility surrogate, and with a baculovirus-particle ELISA, a surrogate for clearance [14]. For nanobodies the reagent was a detergent-solubilised insect-cell membrane preparation, and a sequence model trained on the readout reached an AUC above 0.8; over 90% of its predicted substitutions reduced polyreactivity in three scaffolds [106].

Pair-specific off-target binding belongs to a candidate and one named protein. A clean polyreactivity score does not show that a given paralog is unbound. A pair-specific panel does not detect general stickiness. A report needs both.

Computed panels are younger. SurfDiff scores target surface patches against related proteins before any binder exists, which ranks epitopes by selectivity without scoring any candidate [107]. Odin-Multi, for protein binders, treats cross-reactivity and specificity as explicit design objectives [108]. Co-folding confidence is a weak pair-specific oracle, as the shuffled-pair results above show, and a pair oracle needs matched assay labels for candidate-antigen pairs and a split by antigen family. The full system reports panel coverage beside every risk estimate (⟦SEC:sec_judging_panel⟧).

**Developability.** Developability is a vector of measurements: expression, monomeric purity, thermal stability, self-association, polyreactivity, viscosity, chemical stability and immunogenicity risk. Reference distributions come from clinical-stage antibodies. Jain and colleagues expressed 137 clinical-stage antibodies as IgG1 and measured them in a dozen assays to set empirical boundaries [109]. The Therapeutic Antibody Profiler derives five computed guideline metrics from clinical-stage therapeutics, one of which is the asymmetry between heavy- and light-chain surface charge [15]. A single-domain VHH has no light chain, so that metric has no counterpart, and IgG1 boundaries do not carry over to other formats. A sequence motif only nominates a chemical liability: for Asn deamidation and Asp isomerisation in CDRs, conformational flexibility, the size of the next residue and secondary structure characterise the hotspots [16].

**Immunogenicity.** The humanness score OASis was reported to correlate with clinical immunogenicity [18]. NetMHCIIpan predicts peptide binding to MHC class II [19], yet an industry commentary names the missing correlation between predicted epitope content and anti-drug-antibody outcome as a clear limit on its use [110]. Scans cover the final assembled construct, because a junction creates peptides that neither domain contains.

**Glycans.** Glycans act on both sides of the interface. On the antigen, mobile glycans can shield a large share of the protein surface [13], so an epitope that looks accessible on a bare structure may be blocked on the glycoprotein. On the binder, an N-linked glycan in the variable domain can raise or lower affinity depending on its position [111] and adds chemical heterogeneity [112]. A designed binder with an Asn-X-Ser/Thr sequon (X is any residue except Pro) therefore needs a sequon-free sequence or measured occupancy before its contacts are read (⟦SEC:sec_liability⟧).

**What a benchmark reports.** Two hit rates can be compared only if both state the targets, with their identifiers, deposit dates and similarity to the training sets of generator and judge. Both must also state the cut-off date, the model it is measured against, and the numbers of designs generated, scored and tested. They also state the judge (model, version, seeds, construct, score and threshold) and the success rule (assay, construct, concentration, threshold and replicate rule). Controls include shuffled and non-cognate decoys, an antigen swap and a reference binder. Specificity needs a panel manifest, the assay and the polyreactivity readout, and developability needs assays and references in the tested format. The statistics state the resampling unit, the interval and the number of targets. With 30 targets, the normal-approximation 95% margin near a 50% hit rate is about 18 percentage points. Any comparison with a published number states which of these differences apply and that the panels are not matched (⟦SEC:sec_evaluation⟧).

## Gaps, aims and scope {#sec_intro_gaps}

**Gaps in the published record.** Generators of antibodies and nanobodies exist, and most report laboratory tests (⟦SEC:sec_intro_generators⟧). Among the systems we read, four features of the record bear on this study. The first is the framework. Twelve of the 19 systems in ⟦REF:tab_104_generators⟧ keep it fixed outright, and several draw it from a short list of scaffolds. IgGM takes the framework sequence from the user [76], TFDesign-sdAb mutates framework residues of a known antibody [92], and the two systems that generate the framework, AbDiffuser and IgDiff, take no antigen [73, 74]. The primary texts report no epitope-conditioned generation of the framework, the CDRs and their placement together, and no comparison of fixed and generated frameworks at matched compute.

The second is the generator. La-Proteina and Proteina-Complexa report no antibody result [68, 71] (⟦SEC:sec_intro_gen_fit⟧), and UniMoMo, a latent diffusion model that includes antibodies among its benchmark domains, reports computational benchmarks only [93]. The third is specificity. No primary text reports a self-proteome panel, the specificity tests that exist are narrow, and co-folding confidence is a weak pair-specific oracle (⟦SEC:sec_intro_eval_specificity⟧). Odin-Multi treats cross-reactivity as a design objective and SurfDiff ranks epitopes by selectivity [107, 108].

The fourth is evaluation. Reported hit rates come from different targets, cut-off dates, numbers of designs, judges and success rules, and no shared benchmark connects the epitope-conditioned systems (⟦SEC:sec_intro_gen_protocol⟧). CHIMERA-Bench retrains earlier CDR generators on shared splits and covers CDR generators only [97]. Training compute is rarely stated, and Chai-2, JAM-2† and Latent-X2 are available only through partners or a platform.

**Aims.** This study has three aims. The first is to specify an unconditional generative base model, with its data format, autoencoder, denoiser, training procedure and compute rule, in enough detail to repeat the work, and to supply its code. The second is to specify the full system that would turn the base model into an antigen-conditioned design tool for VHH and Fv binders, with a free framework, typed evidence channels and a fixed-size selection. The third is to fix the evaluation design in advance, so that a later result is read against a protocol set beforehand: four leakage axes, a temporal holdout, a rule for comparison with published numbers, and the hypotheses H1 to H6 (⟦SEC:sec_eval_hypotheses⟧).

**Scope.** This paper specifies a system and releases the code of its base model. The base model is an autoencoder and a flow-matching denoiser configured for training from random initialisation on an unconditional task (⟦SEC:sec_overview⟧). It is implemented, and its code is supplied. Antigen-conditioned generation, guidance, maturation, judging, liability channels and portfolio selection are specified as the design of the full system. The work is computational and contains no laboratory step. It reports no result and makes no claim about the binding, specificity, safety or accuracy of a designed molecule. Other systems enter through their published numbers only, and a comparison states the protocol differences between the studies (⟦SEC:sec_eval_published⟧). The Supplementary Information holds the mathematical derivations, the data tables, the evaluation protocol and the explanation of the code.

# Materials and Methods {#sec_methods}

## System overview {#sec_overview}

Omniverso is a computational system for the de novo design of antibody and nanobody binders against a registered antigen and epitope. The design connects molecular generation, decoding into sequences and structures, evaluation in typed channels and the selection of a fixed-size portfolio. It ties every output to the data, the model state, the numerical settings and the evaluation procedure that produced it. All outputs are computational predictions, and the work contains no wet-lab step.

**Scope.** This paper specifies the full system and releases the code of its base model. The base model (cycle 1) is an autoencoder and a flow-matching denoiser, configured for training from random initialisation on an unconditional task. It takes no antigen, no hotspot and no format token, and loads no released weight. The full system adds antigen conditioning, guidance, maturation, judging, liability channels and portfolio selection. These parts are specified as a design and are not implemented. The manuscript reports no result and makes no claim about the binding, specificity, safety or accuracy of a designed molecule or of the model.

⟦REF:fig_system⟧ draws the design problem (panel a), the design inputs and typed outputs (b) and the division between the base model and the full system (c).

::: {custom-style="Figure Holder"}
![](out/fig_system.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_system⟧ **The figure shows the design problem, the system inputs and outputs, the base-model implementation and the full-system design.** **a,** The design problem (schematic, not a structure). An antigen carries an epitope patch. A VHH is one variable domain with three CDR loops. An Fv has two domains, VH and VL, with three loops each. The loops face the patch, and double arrows mark the interface. **b,** Six design inputs act through generation, steering and selection; the self-proteome panel acts through steering and selection. Independent evaluation of each decoded proposal returns outputs of eight types, and no type converts into another. **c,** The base model (solid outline) is the data, an autoencoder with 255,873,676 parameters and a denoiser with 153,102,091 parameters, configured for training from random initialisation without conditioning. The full system (dashed outline) adds six modules. Dashed arrows are links of the full system. CDR, complementarity-determining region; Fv, variable fragment; MHC-II, major histocompatibility complex class II; SMC, sequential Monte Carlo; VH and VL, heavy-chain and light-chain variable domains; VHH, variable domain of a heavy-chain-only antibody.
:::
**Base model.** The autoencoder maps each residue to a deterministic latent of 8 numbers. Its encoder reads 169 numbers per residue: centred atom37 coordinates (111), an atom mask (37) and a residue category (21). Its decoder reads the C-alpha coordinates (3) and the latent (8), and returns atom37 coordinates and residue logits. The shards store coordinates in ångströms. The code centres each complex and multiplies the coordinates by 0.1, so the networks, the noise and the coordinate losses work in nanometres (⟦SEC:sec_state⟧). Encoder and decoder each have 12 blocks of width 768, and the autoencoder has 255,873,676 parameters (encoder 127,949,832, decoder 127,923,844).

The denoiser learns a velocity field on the flow state, which holds 11 numbers per residue: the C-alpha coordinates (3) and the latent (8). It has 14 blocks of width 768 with 12 heads, a pair stream of width 256 and no triangle layers. With a pair update in every layer it has 153,102,091 parameters. The reference denoiser of the same family has about 159 M parameters [71], so the count here is 3.7 percent lower. The construction follows partially latent flow matching [68]: coordinates and latent are transported from noise to data on independent times. The base model is a design of the same kind as the published networks and is not claimed to match them in architecture or quality.

Training has two stages. The encoder and decoder train first. The encoder is then frozen, and the denoiser trains on its latents (⟦SEC:sec_training⟧). Training losses describe training behaviour and are not measures of model quality (⟦SEC:sec_evaluation⟧).

**Full system.** The full system is designed to turn the base model into a campaign tool. A campaign defines the antigen, the epitope, the antibody format, the movable and sequence-design regions, a specificity panel and the size $N$ of the final portfolio. The generator draws many molecular proposals, each as one numerical state. Independent channels then answer different questions about each decoded proposal. The selector returns a set of exactly $N$ candidates, or the typed outcome `INFEASIBLE_PORTFOLIO` when no set meets the constraints.

The base model is specified in ⟦SEC:sec_state⟧ to ⟦SEC:sec_training⟧. The parts that only the full system has are the immunoglobulin contract (⟦SEC:sec_immunoglobulin⟧), antigen conditioning and Interface-JEPA (⟦SEC:sec_conditioning⟧), guidance and sequential Monte Carlo (⟦SEC:sec_guidance⟧), maturation (⟦SEC:sec_maturation⟧), the judge and cross-reactivity instrument (⟦SEC:sec_judging⟧), the liability, presentation and glycan channels (⟦SEC:sec_liability⟧), the decision layer (⟦SEC:sec_selection⟧) and the evaluation design (⟦SEC:sec_evaluation⟧).

**Design inputs.** Six design inputs act through generation, steering and selection: the antigen, its topology, its physicochemistry, its surroundings, the shape of the paratope and the regime of the self-proteome panel. The first five enter the generator, and the self-proteome panel acts through steering and selection (⟦SEC:sec_conditioning⟧).

**Typed outputs.** Each biological question has its own output type (panel b of ⟦REF:fig_system⟧). The eight types are the pose score, the epitope metrics, the pair-binding probability, the affinity value, a generic polyspecificity readout, a named off-target result, a chemical liability and a predicted MHC-II presentation load. Each answers one question about one required object, for example one antibody-antigen pose or one named antibody-antigen pair. Types are validated before ranking or aggregation, and no report converts one type into another.

**Evidence channels.** The design condition (what the campaign asked the generator to satisfy), the model prediction (what a computational judge reported) and the experimental observation (what a physical measurement recorded) stay distinct. This work has no experimental observation, and a report shows a missing measurement as missing.

**Formats.** VHH de novo is the first format admitted. Paired Fv de novo is added when its gates pass, and editing is inactive in version 1. A component returns a typed failure when its inputs are absent and never substitutes another dataset, model, numbering scheme, threshold or unit.

## State and geometry {#sec_state}

A molecule enters the model as a list of residues, and each residue carries a fixed set of numbers. The base model reads one protein complex at a time, with no antigen, no hotspot and no format token. ⟦REF:fig_state⟧a to c draws the residue packet, the masks and the coordinate profiles.

**Residues and atoms.** Let $L_{\max}$ be the padded number of residue rows in one batch entry. Rows beyond the real length hold zeros and are excluded by the masks below. Each residue has a category $s$ coded 0 to 20, a block of atom coordinates and a latent vector $z\in\mathbb R^{8}$. Atoms follow the Atom37 layout of La-Proteina [68]. Each residue owns 37 atom slots, and a slot holds three coordinates and a presence flag $M_{\mathrm{atom}}$. The C-alpha atom is slot 1 and is present in every residue. An absent atom has coordinates of zero after centring.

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

A residue in $e_{\mathrm{res}}$ and outside $d_{\mathrm{res}}$ moves while its category stays clamped. A residue in $m_{\mathrm{res}}$ and outside $e_{\mathrm{res}}$ is context: it is stored, carries zero velocity and zero loss, and adds no dimension to the state. Such a residue reaches the model through the condition $c$. ⟦REF:fig_state⟧b draws the three masks on one VHH sequence with $n_m=130$, $n_e=20$ and $n_d=12$. The rules that derive the masks from IMGT regions are in ⟦SEC:sec_immunoglobulin_numbering⟧.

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

The coordinate noise of the base model is a Gaussian with a standard deviation of 1 nm per coordinate, plus one translation per complex with a standard deviation of 0.2 nm (2 Å) per axis. The shared translation follows the training recipe of Proteina-Complexa, which gives it in nanometres. That recipe uses it to place a binder at an interface and describes it as irrelevant for monomer generation [71]. No likelihood is computed in the base model, so the full-dimensional support that the reduction by three secures for densities does not arise there.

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

For $n_e=130$ the latent block has $8\times130=1{,}040$ numbers. The unanchored coordinate block has $3\times129=387$, so $D=1{,}427$. The anchored block has 390, so $D=1{,}430$. For $n_e=20$ the anchored state has $D=220$. ⟦REF:fig_state⟧c shows the first two counts. Rows in $m_{\mathrm{res}}$ outside $e_{\mathrm{res}}$ add nothing. The base model pads complexes to 300, 400 and 500 residues, so a full bucket holds 3,300, 4,400 and 5,500 flow numbers per complex. These figures give storage size and not state dimension, because padded rows are masked. Whether 8 latent numbers per residue keep enough side-chain and category information is a property of the trained autoencoder and is assessed with the reconstruction diagnostics of ⟦SEC:sec_evaluation⟧.

## Immunoglobulin contract {#sec_immunoglobulin}

The immunoglobulin contract is the set of rules that the full system applies to every antibody or nanobody that it reads or generates. The base model trains on an unconditional task and does not number, mask or admit residues by these rules.

### Numbering, regions and the CDR3 prior {#sec_immunoglobulin_numbering}

**Numbering record.** Every variable domain keeps three coordinate systems. The raw index is the zero-based offset of a residue in the submitted sequence. The tool position is the pair (base number, insertion letter) that the numbering tool returns. The IMGT label is the canonical site name, with insertions written as decimal ranks. The raw index shifts with every insertion, whereas an IMGT label names the same site in every domain. The tool output is kept, and normalisation appends a field and the converter version.

**Numbering tools.** The numbering of record comes from ANARCII, version 2.0.8 [113]. ANARCI [10] with HMMER runs as an independent cross-check and keeps its own record. We set the independent ANARCI/HMMER cross-check threshold to a bit score of 100. The cross-check does not replace the numbering of record, and a difference between the two position maps is stored as a discrepancy. The IMGT scheme [9] annotates 128 positions [10]. Curation rejects and counts every record that cannot be numbered (⟦SEC:sec_data_qc⟧). The supplied support code (Supplementary Section S4) calls ANARCI with the package defaults to read CDR ranges, and it applies neither ANARCII nor the bit-score rule.

**Insertions.** The third CDR holds 13 positions, 105 to 117, in the basic scheme. A longer loop receives extra positions between 111 and 112, created in the order 112.1, 111.1, 112.2, 111.2 and so on. The numbering output writes them as letters, such as (112, A). The converter reads a letter as a spreadsheet-style rank (A is 1, Z is 26, AA is 27), so (112, A) becomes 112.1 and (111, B) becomes 111.2. The allocation rank, the order of creation, is

$$
\operatorname{alloc}(112.r)=2r-1,\qquad \operatorname{alloc}(111.r)=2r .
$$

Four extra residues read 111, 111.1, 111.2, 112.2, 112.1, 112 from the N terminus. Creation order differs from chain order, so records are sorted by chain order; a lexical sort would reverse the right-hand labels. An insertion syntax outside the registered roster returns `numbering_unavailable`, and a round-trip test requires that decoding an encoded position returns the position.

**Numbering audit.** Gate F-IMGT audits the numbering caller on at least 600 independently annotated solved domains (VH, VL, VHH and documented insertion cases). A domain passes when its position map, region map and conserved anchors all agree with the reference. Acceptance needs a one-sided 95 percent exact-binomial lower limit of 0.995 on the pass fraction, no disagreement outside the documented conventions, and no mask index outside the numbered domain. With 600 domains the lower limit is $0.05^{1/600}=0.99502$ when all pass and 0.9921 with one failure, so a single failure fails the gate at that size. The thresholds are engineering settings.

**Reference identity.** For a protein sequence, IgBLAST [114] aligns the V region to translated germline references. The record stores the best reference and the aligned identity, which is the fraction of aligned V-region positions where the two residues match, under the declared gap policy. The result is typed `nearest_translated_V_reference`. An edit toward that reference is named `aa_reference_reversion`. The name `germline_allele_reversion` is reserved for assignments resolved from nucleotide sequence.

**Regions and masks.** Masks are built from IMGT labels and chain identifiers, never from raw indices (⟦REF:tab_203_regions⟧) [9]. Conserved anchors sit at fixed positions, among them cysteine 23, tryptophan 41, cysteine 104, and phenylalanine or tryptophan 118.

| Region | IMGT positions | Number of positions |
|---|---|---:|
| FR1 | 1 to 26 | 26 |
| CDR1 | 27 to 38 | 12 |
| FR2 | 39 to 55 | 17 |
| CDR2 | 56 to 65 | 10 |
| FR3 | 66 to 104 | 39 |
| CDR3 | 105 to 117, plus insertions | 13 plus insertions |
| FR4 | 118 to 128 | 11 |

::: {custom-style="Table Caption"}
⟦TAB:tab_203_regions⟧ IMGT framework (FR) and complementarity-determining (CDR) regions used by the region masks. Positions are IMGT numbers; the counts sum to 128 before insertions.
:::

The labels select residues into the three nested masks $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$ for design-mutable, transported and assembled residues (⟦REF:fig_state⟧, panel b; ⟦SEC:sec_state⟧). When a profile names a position that a sequence lacks, the profile returns `edit_profile_unavailable` for that sequence. A record with a missing CDR residue is rejected at curation, so no mask is built from an incomplete loop.

**CDR3 length prior.** The prior for format $p$, chain $c$ and analysis stratum $r$ is a smoothed count of CDR3 lengths in an admitted repertoire:

$$
P(\ell\mid p,c,r)=\frac{n_{pcr\ell}+\alpha_0}{\sum_{j\in\mathcal L_{pcr}}n_{pcrj}+\alpha_0|\mathcal L_{pcr}|}.
$$

Count the clonotypes of length $\ell$, add a pseudo-count $\alpha_0>0$ to every permitted length so that none has probability zero, and divide by the total. Here $n_{pcr\ell}$ is the clonotype-weighted count, so read depth does not inflate it, and $\mathcal L_{pcr}$ is the set of observed, policy-approved lengths. The repertoire manifest records organism, tissue, disease status, filters, deduplication, sequencing technology, chain type and split. The prior applies when its repertoire files and count table exist. A hand-written range is typed `engineering_length_bound`. As an illustration, counts of 20, 50 and 30 at lengths 12, 13 and 14 with $\alpha_0=1$ give $(21,51,31)/103\approx(0.204,0.495,0.301)$.

### Scaffold profiles, cysteines and pairing {#sec_immunoglobulin_scaffold}

**Scaffold profile.** A scaffold profile is a versioned record tied to one construct. It names the format (VHH, VH, VL or paired Fv), the source construct, the residues allowed at each required IMGT position, the protected positions, the supported CDR3 lengths, the disulfide topology, the free-cysteine mode, the framework reference set and the assembly requirements. The label VHH selects a format, and the registered profile supplies the constraints. A VHH profile may protect positions that faced the light chain in a conventional VH, such as framework-2 positions 42, 49, 50 and 52 [6], or specify a disulfide between loops. A profile needs its own scaffold experiments and construct definition, and no universal site map is inferred. Gate F-VHH enumerates the whole exported panel against the profile and needs a conformance fraction of 1.000.

**Cysteine table.** Every decoded molecule carries a residue-level cysteine table. For each cysteine it records the chain and IMGT position, the role (canonical disulfide, profile disulfide, conjugation handle, unresolved or free), the partner position, the sulphur geometry when a structure exists, the source (parent, generated or edit) and a status. The canonical disulfide joins cysteine 23 in framework 1 to cysteine 104 in framework 3 [9]. A profile declares one of two free-cysteine modes. In `FREE_CYS_PROHIBITED`, every cysteine outside the profile fails admission. In `CONJUGATION_HANDLE`, named positions are reserved for a stated chemistry and every other unpaired cysteine fails; this mode needs assays of accessibility, scrambling, occupancy, heterogeneity and retained function on the assembled construct. The design uses the first mode.

**VH/VL pairing.** Paired formats add the chain identity, the provenance of the pair, the interface pose and a pairing-likeness score. ImmunoMatch [115] supplies $S_{\mathrm{pair}}(\mathrm{VH},\mathrm{VL})\in\mathbb R$, typed `pairing_likeness`. It estimates how closely a heavy and light chain resemble the paired chains used in training. Physical association, expression-level pairing and binding keep separate endpoints. ImmunoMatch was trained on paired human repertoires and reports an AUC-ROC of 0.75 on a withheld set and 0.66 on three unseen donors. Paired-Fv admission also needs an interface pose check, a clash and buried-polar analysis and, where relevant, experimental evidence of chain pairing or product purity. A single-chain construct also needs a linker profile. Gate F-PAIR tests cognate-versus-shuffled discrimination and the agreement between pairing-likeness and interface evidence.

**Admission predicate.** The predicate combines five checks for candidate $X$ under profile $p$, which fixes the format:

$$
\operatorname{IgPass}(X;p)=N(X)\land R(X;p)\land L(X;p)\land C(X;p)\land A(X;p).
$$

Here $N$ is numbering completeness, $R$ reference and scaffold compliance, $L$ CDR3 length support, $C$ cysteine topology and $A$ the assembled-format checks. These letters are local to the predicate. A candidate is admitted only when every required numbering, scaffold, length, cysteine and assembly check is available and passes. A check that the profile excludes is left out of the conjunction, and a descriptive result is labelled as such. A missing check is never read as a pass or a fail.

Each candidate emits its numbering record, reference identity, profile and prior identifiers, cysteine table and the result of every check. A canonical-class field for CDR loops is optional and cannot gate, train or reject a design.

VHH de novo is the first format admitted. Paired Fv de novo is added when its gates pass, and editing is inactive in version 1. Until a registered profile exists, the design screens sequences before scoring with an interim filter. It needs bonded cysteines at IMGT 23 and 104 (sulphur distance 1.9 to 2.2 Å in the decoded structure), no other free cysteine, no N-X-S/T sequon (X other than proline) inside CDR1 to CDR3, and a CDR3 of 5 to 25 residues. A registered profile replaces this filter, and the repertoire count table replaces the CDR3 bound.

## Data {#sec_data}

The base model is trained on protein structures. Source bytes arrive in quarantine. A source enters curation only after the admission check D0 passes. Curation then removes duplicate structures, numbers the antibody domains, applies structural quality control, annotates contacts, assigns each record to four leakage groups, applies the temporal holdout, freezes the splits and packs shards.

::: {custom-style="Figure Holder"}
![](out/fig_state.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_state⟧ **The molecular state is a packed residue packet, and source records reach the model as shards.** **a,** Each residue enters the encoder as 169 numbers (111 coordinates, 37 mask values, 21 categories). The flow state keeps 11: 3 C-alpha and 8 latent. Shards store ångström; the model multiplies by 0.1 and works in nanometres. **b,** Nested masks on a schematic VHH strip: assembled $m$ (130 residues), transported $e$ (20) and sequence-design $d$ (12), with $d \preceq e \preceq m$ (illustrative positions). **c,** The unanchored profile removes the centroid and carries $D = 11\,n_e - 3$ numbers. The anchored profile keeps a registered frame ($a_c$, $R_c$) and carries $D = 11\,n_e$. For $n_e = 130$ the counts are 1,427 and 1,430; for 20 anchored residues, 220. **d,** Source bytes pass admission check D0, numbering, contact detection (4.5 Å) and leakage grouping (A1 to A4); records deposited on or after $T^{*}$ = 2025-01-01 are held out; shards are then packed. Solid outline: base model; dashed: full system. CDR, complementarity-determining region; IMGT, ImMunoGeneTics numbering; QC, quality control; VHH, variable domain of a heavy-chain-only antibody.
:::
### Sources and licences {#sec_data_sources}

Each dataset has one of six roles. Pretraining sets are unsupervised corpora. Supervised sets serve later tasks. Calibration sets fix a threshold that a gate reads. Benchmarks are held out from training by construction. Panels supply off-target or self background. References are term lists, annotation tables and contracts. Every training role serves a model trained from scratch, and no released weights are loaded.

The sources of the base-model corpus are structures: experimental ones from the Protein Data Bank (PDB) [116], AlphaFold models [117], and synthetic dimers built from them. The Teddymer dimers come from splitting AlphaFold DB monomers at the domain boundaries of the TED annotation [118] and clustering the pairs with Foldseek [71]. ⟦REF:tab_204_cycle1⟧ lists the sources.

| Source | Content and count | Reported licence |
|---|---|---|
| PDB | Dated mmCIF snapshot of 2026-05-28; first biological assembly of each entry | CC0 1.0 |
| AlphaFold DB, release v6 of 2025-09-15 | 241,070,489 structures | CC BY 4.0 |
| AlphaFold DB, Foldseek-clustered subset | About 3 M cluster representatives; about 550 k after the pLDDT, length and coil filters; about 350 k after the β-sheet filter | CC BY 4.0 |
| TED domain assignments | Domain boundaries of AlphaFold DB models | CC BY 4.0 |
| Teddymer synthetic dimers | 3,556,223 clusters before the quality filter; 510,454 representatives after interface length above 10, interface pAE below 10 and interface pLDDT above 70 [71] | CC BY-NC 4.0 |
| PDB multimers, filtered | 45,856 structures after all filters [71] | CC0 1.0 |

::: {custom-style="Table Caption"}
⟦TAB:tab_204_cycle1⟧ Sources of the base-model corpus. Counts are numbers of structures, clusters or representatives as reported by each source or by [71]. The licence is the one stated by the source.
:::

**Base-model corpus.** The corpus is drawn from the sources of ⟦REF:tab_204_cycle1⟧ through a filter ladder that the corpus manifest records. The temporal cut-off $T^\ast$ applies to PDB entries by deposition date, and AlphaFold models and TED assignments carry no PDB deposition date. The code package also contains a generator of synthetic complexes that passes through the same reader and carries no biological content. Each complex is a seeded random walk of C-alpha positions with a step of 0.7 Å per axis. Atoms scatter 0.15 Å about the C-alpha, 8 percent of the other atom slots are masked, and categories are drawn at random from 0 to 20.

The antibody-specific datasets of the full system are SAbDab [22], SNAC-DB [101], Chimera-Bench [97], FoldBench [102], the Observed Antibody Space [21], IMGT/GENE-DB, CoV-AbDab, Thera-SAbDab, PLAbDab, SKEMPI 2.0, the polyspecificity reagent corpus [106] and Absolut! [119]. Supplementary Section S2 gives their counts, versions, roles and licence classes, together with the cut-off dates of published systems.

Licences were read from the release page of each source on 5 and 6 October 2026. Terms attach to the dataset and not to the article that describes it, so an article under CC BY does not make its dataset CC BY. The AGPL-3.0 licence of the code grants nothing on a dataset. Sources under CC0 1.0 or CC BY 4.0 are admitted with attribution. They are the PDB, AlphaFold DB, TED, SAbDab, OAS, IMGT/GENE-DB, UniProt and its reference proteomes, Human Protein Atlas v25.1, SKEMPI 2.0, CoV-AbDab and the polyspecificity reagent corpus. OAS gathers data from many studies, and the terms of each study apply.

Four classes are excluded from the training lineage of weights that may be released. Non-commercial terms apply to Teddymer, Absolut! data, ASD v2, AbAgym, INDI2, PairedAbNGS, AbNatiV and NanoMelt. No-derivative or share-alike terms apply to SURFY, UniCarbKB, OMA, OpenCell images and the Adaptyv competition data. SNAC-DB reserves training to its authors. Custom or paid terms apply to GDPa1, PDBbind, NetMHCIIpan 4.3k and the IgFold OAS models. Sources with no stated licence serve as references or evaluation material until written terms exist. They are AB-Bind, Mason 2021, the Absolut! repository, TEMPRO, the Jain supplement, PLAbDab, PLAbDab-nano, Thera-SAbDab, cAb-Rep and FoldBench (whose article carries CC BY-NC-ND terms).

Training data for weights that may be released must lie under CC BY 4.0, CC0, MIT, Apache 2.0 or public-domain terms. Before a source is used, its licence is reviewed for the object and for the action (training, evaluation or redistribution). The review ends in one of three outcomes (allow, restrict or blocked) and is valid only with the digest of the governing terms. Every weight file carries a lineage record with its datasets, their licences and their file hashes.

### Curation, quality control and deduplication {#sec_data_qc}

For each dataset, record its release, retrieval date, licence terms, inclusion criteria, deduplication rule and retained counts by split. Distinguish counts reported by the source from counts obtained after acquisition and filtering. For deduplication, the input count equals the retained count plus the number of duplicate exclusions.

D0 halts curation of the source on a checksum or schema failure, on a licence decision that does not permit the action, on a count that does not conserve, on a substituted snapshot and on a derivation that disagrees with its filter. Changed upstream bytes produce a new digest and stop D0.

Quality control decides whether a record may enter a contact annotation, a mask or a pretraining example. The rules are fixed before use and bound to a content digest. Records are kept at a resolution of 4.0 Å or better when they serve as supervised or benchmark rows or enter the contact annotation of PDB records. Geometry used only for pretraining is recorded separately. The R-free value is recorded and not gated. Atoms enter the 4.5 Å contact set only above an occupancy of 0.50, in all sources. Among alternate locations the one with the highest occupancy is kept.

Missing density that touches the interface rejects a supervised or benchmark row. In pretraining-only rows, where no interface is read, the gap is modelled. A missing CDR residue rejects the record in every source. All antibody records are numbered with the IMGT scheme, and a numbering failure rejects the record, is counted and keeps the invocation.

The numbering of record comes from ANARCII, version 2.0.8 [113]. ANARCI [10] with HMMER runs as an independent cross-check with its own record. A record whose cross-check alignment has a bit score below 100 is rejected and counted, and a difference between the two position maps is stored as a discrepancy. ⟦SEC:sec_immunoglobulin⟧ describes the numbering record. Each rejection raises a manifest counter and creates a discrepancy record, and the accepted count enters the conservation check.

Contact annotation applies a 4.5 Å atom-to-atom rule between antibody and antigen atoms whose occupancy passes the gate. It emits a contact-set bitmap per antigen and a rectangular antibody-to-epitope contact matrix. The bitmap seeds the A3 leakage axis below, and the matrix seeds the contact loss of the full system.

**Cross-source deduplication.** Several structural sources are views of the PDB and may share depositions: SAbDab, SAbDab-nano, SNAC-DB, AbDb, AACDB, Chimera-Bench, FoldBench, the Smorodina panel and the Hitawala–Gray benchmark. Deduplication runs before clustering, so that one deposition receives one set of group identifiers. A structure-derived record is reduced to the key

$$
k = \mathrm{SHA256}\big(\mathit{pdb}\,\|\,\mathit{asm}\,\|\,\mathit{Ab}\,\|\,\mathit{Ag}\big),
$$

where $\mathit{pdb}$ is the entry identifier, $\mathit{asm}$ the biological-assembly identifier, and $\mathit{Ab}$ and $\mathit{Ag}$ the sorted author chain identifiers of the antibody and antigen chains. The key is computed on the biological assembly of the admitted PDB snapshot and never on the identifier of a source. Chain identifiers are normalised to the snapshot, so a renaming by a curator does not change the key. A record without a structure is keyed on the SHA-256 of its numbered VH and VL sequence pair.

Two orders resolve a shared key. Annotation precedence decides which source supplies the record: SNAC-DB, then SAbDab and SAbDab-nano, then AbDb, then AACDB, then the raw PDB snapshot. SNAC-DB leads because its assembly-based curation resolves multi-chain epitopes. It reports multi-chain antigens in 33.5 percent of its complexes against 15.3 percent in its SAbDab comparison [101]. Its records serve for training only where its terms permit that use.

Partition precedence decides which split a shared key lands in, and it overrides annotation precedence. The order is benchmark and temporal holdout first, then calibration, then training. A key claimed by any admitted benchmark is removed from every training and pretraining manifest and from the calibration designs. Each realised manifest lists, for every other source, the shared keys before precedence and those removed by it, with the query that produced them. D0 requires zero benchmark overlap with training after precedence.

### Leakage axes, temporal holdout and split freezing {#sec_data_leakage}

Leakage means that information about a test record reaches training by a route that the split does not cut. The design uses four axes: antigen sequence (A1), antigen structure (A2), the set of antigen residues in contact with the antibody (A3) and the CDR-H3 sequence (A4). Whole-Fv identity is left out because conserved frameworks dominate that comparison while the antigen-contacting loops may still differ. ⟦REF:tab_204_axes⟧ gives the rule and threshold of each axis.

| Axis | Object | Rule | Threshold |
|---|---|---|---|
| A1 | Antigen sequence | MMseqs2 clustering [120] | Identity at least 40 percent, coverage at least 80 percent |
| A2 | Antigen structure | Foldseek clustering [121] | TM-score at least 0.50, coverage at least 80 percent |
| A3 | Epitope residue set | Jaccard index over mapped antigen residues within 4.5 Å of the antibody, single-linkage | Jaccard index at least 0.30 |
| A4 | CDR-H3 | MMseqs2 clustering over IMGT positions 105 to 117, single-linkage | Identity at least 80 percent, coverage at least 80 percent |

::: {custom-style="Table Caption"}
⟦TAB:tab_204_axes⟧ Leakage axes: clustering rule and threshold. Identity and coverage are in percent; the Jaccard index and the TM-score are dimensionless.
:::

A3 uses the Jaccard index of epitope residue sets after mapping them into a shared antigen residue coordinate system, with contacts defined at 4.5 Å, a threshold of 0.30 and single-linkage clustering. The Jaccard index of two epitopes is the size of the intersection of their residue sets divided by the size of the union. An A3 comparison is defined only when that mapping specifies antigen equivalence, reference alignment, insertion handling, unmapped residues and multichain correspondence. A split cannot be declared A3-disjoint where a required comparison is undefined. The value 0.30 is a setting chosen for discontinuous epitopes. Chimera-Bench groups only identical residue sets, which is a Jaccard index of 1 [97]. The clustering commands for A1, A2 and A4 are:

```bash
# A1, antigen sequence
mmseqs easy-cluster antigens.fasta clust/ag_seq tmp/ag_seq \
  --min-seq-id 0.40 -c 0.80 --cov-mode 0 --cluster-mode 0
# A2, antigen structure
foldseek easy-cluster antigen_pdbs/ clust/ag_str tmp/ag_str \
  --alignment-type 1 --tmscore-threshold 0.50 -c 0.80 -e 0.001
# A4, CDR-H3 extracted at IMGT 105-117
mmseqs easy-cluster cdrh3.fasta clust/h3 tmp/h3 \
  --min-seq-id 0.80 -c 0.80 --cov-mode 1 --cluster-mode 1
```

Coverage mode 0 measures coverage against the longer sequence of a pair, and mode 1 against the target. Cluster mode 1 joins sequences through transitive links, which is single-linkage clustering, whereas mode 0 is a greedy set cover.

Each curated record carries four labels, $(g_{A1}, g_{A2}, g_{A3}, g_{A4})$. Two records are joined if they share a label on any axis, and the split operates over the connected components of that union graph. A component is therefore never divided between test and training, and one very large component would reduce the material available for holding out.

A committed split must satisfy a disjointness predicate between a test partition $T$ and the union $C$ of training, pretraining and calibration partitions. Four conditions each hold under a deterministic pass over the frozen split. Every record of $T$ was deposited on or after the cut-off $T^\ast$. No pair across $T$ and $C$ exceeds the A1 identity threshold on antigen sequence or the A4 threshold on CDR-H3. No pair exceeds the A2 TM-score threshold. No pair with a defined A3 comparison exceeds the A3 Jaccard threshold, and no required A3 comparison is undefined.

The conditions are conjunctive because each alone misses a route. Identity misses remote structural homologues. Structure misses high-identity sequences with unsolved structures. A date misses re-deposition of older entities.

Three further channels pass all four conditions. Splits by sequence or metadata similarity let pairs with similar interface structure cross the split [99]. A test record can sit in the pretraining corpus of an encoder that the model uses [100]. Lineages, epitope families, assay plates, campaigns and retrieval databases couple records in groups, and leakage-reduced splitting can be posed as an optimisation problem [122]. The design therefore adds interface-structure clustering and a record of pretraining provenance for every checkpoint. The base model loads no outside weights, so the second channel does not arise there. A claim that a model has not memorised its answer needs a prospective cohort collected after the model is frozen. Metadata checks are a necessary floor and give no guarantee.

**Temporal holdout.** The corpus-wide cut-off is $T^\ast = $ 2025-01-01 by PDB initial deposition date. A record deposited on or after $T^\ast$ belongs to the temporal holdout. It is excluded from every training, pretraining and calibration manifest, whichever source supplied it. Each record stores a temporal label and a component label, and a record in the holdout removes its whole A1 to A4 component from training. This is the protocol of the full system. The support code of the base model applies the temporal rule and two local checks, whole-chain identity and similarity of C-alpha distance histograms, and drops the leaking test record instead (Supplementary Section S4). The date is later than the last deposit in the released training list of Proteina-Complexa, 2024-08-02 [71], so it controls overlap with the disclosed training set of that system and supports no other claim. SNAC-DB builds its public benchmark from PDB deposits of the preceding year, up to 31 March 2025, and lists the training cut-off dates of the models it evaluates [101]. Chimera-Bench and FoldBench keep their own date rules.

**Split freezing.** The frozen split file stores, for each record, its split, its temporal label and its four component labels. It also stores six named evaluation splits, each with its parent source and its disjointness condition: `pairing-eval-donor-disjoint` (gate F-PAIR), `tts-holdout-12ag` (F-TTS), `jepa-consequence-stream` (F-J7), `chi-ref-holdout` (F-CHI), `imgt-heldout-independent` (F-IMGT) and `glycan-contact-heldout` (F-GLY). The pairing split also carries donor identifiers, so that no donor stands on both sides. The split file is committed and hashed before training, and its digest is recorded with every run, so the exact membership of each split can be reproduced and audited.

### Shard format and sampling {#sec_data_shards}

The packer of the full system writes a deterministic sample index with one row per sample. The row holds the sample identifier, the source-record digest, the split, the length bucket, the MSA-depth bucket, the format and coordinate profiles, the digest of the state schema, the shard identifier, the member offset and the payload hash. The payload stores full padded arrays and the three masks of ⟦SEC:sec_state⟧. The loader assigns samples disjointly to ranks and workers, keeps a bounded shuffle buffer with a recorded generator state, conserves sample counts at epoch boundaries and restarts from a saved sampler state.

A base-model shard is an uncompressed NPZ archive of ragged complexes concatenated along the residue axis. Let $N$ be the total number of residues in the shard and $C$ the number of complexes. The arrays are `atom37` (float32, $N\times37\times3$, in Å), `atom_mask` (bool, $N\times37$), `aatype` (int8, $N$, categories 0 to 20), `chain` (int16, $N$), `residx` (int32, $N$), `offsets` (int64, $C+1$, the row range of each complex) and `complex_id` (Unicode, $C$). The C-alpha sits at slot 1 of the 37 atom slots. A JSON manifest of schema 1, in ångström units, lists the file name and the SHA-256 of every shard. The reader converts nothing: shards and manifests stay in ångströms, and the model multiplies the centred coordinates by 0.1 at its entry (⟦SEC:sec_state⟧). The format costs 488 bytes per residue (444 for coordinates, 37 for the mask and 7 for the three index fields), so ten million residues take 4.88 GB.

The reader refuses a manifest if a shard is missing, lies outside the manifest directory or has a different SHA-256, or if any array has the wrong type or shape. It also refuses non-finite coordinates, categories outside 0 to 20, offsets that do not start at zero or do not increase strictly, a residue without a C-alpha, a repeated pair of chain and residue index within a complex, and a repeated complex identifier. It reads every shard into memory once per rank, so a random draw never rereads a file, and the host memory needed is the shard bytes multiplied by the number of ranks plus the model and optimiser state (Supplementary Section S5).

Complexes fall into three disjoint length buckets: up to 300, 301 to 400 and 401 to 500 residues. Each bucket is padded to its upper limit, and masks exclude the padding. The global batch is 48 complexes in every update. The product of microbatch, accumulation steps and ranks gives 48 in each bucket: $8\times3\times2$ for 300, $6\times4\times2$ for 400 and $4\times6\times2$ for 500. In each update the sampler draws a bucket uniformly at random, unless a smoke schedule forces one, and then draws 48 complexes from it with replacement. The draw is seeded by the run identifier and the update index through the first 32 bits of a SHA-256 hash, so a resumed run repeats the same draws. Both ranks use one bucket per update and take separate slices of the 48 draws. A complex longer than 500 residues falls in no bucket and is never drawn, because the reference configuration applies no crop. ⟦SEC:sec_training⟧ describes the procedure that consumes these batches.

## Generative model {#sec_model}

The generative model works in two steps. A velocity network moves random numbers towards the numbers that describe a real structure, and a decoder turns the result into amino acids and atom positions. Each residue carries 11 numbers. Three place its C-alpha atom, and eight are a learned latent vector from which the decoder recovers the residue type and the remaining atoms. Moving only the C-alpha atoms and the latent, instead of every atom, is the partially latent design of La-Proteina [68].

The denoiser takes its depth, width and head count from the Proteina-Complexa denoiser [71]. Both networks of the base model are implemented for training from random initialisation. The sampler, the master clock that drives it and the density formula belong to the full system, and the base model draws no sample. Panels a to e of ⟦REF:fig_flow⟧ show the mathematics of the flow, and panel f shows how the autoencoder splits a residue into explicit and latent parts. ⟦REF:fig_arch⟧ shows the networks.

::: {custom-style="Figure Holder"}
![](out/fig_flow.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_flow⟧ **Conditional flow matching trains a velocity field on two block clocks, and the autoencoder splits each residue into explicit and latent parts.** **a,** For dq/du = −q, q0 = 2 reaches q1 = 2/e ≈ 0.736; a Gaussian density p0 contracts by e^−1. **b,** Paired linear path (q0 = (−1, 2), q1 = (3, 0); at u = 0.25, qu = (0, 1.5), target (4, −2)) and Gaussian conditional path (α = u, σ = 1 − u; slope 3); arrows, target velocity. **c,** Squared errors 30 over 60 coordinate numbers and 80 over 160 latent numbers give 0.5 + 0.5 = 1. **d,** Training times tx and tz are independent and uniform (400 draws, grey). Sampling curves: candidate (blue), La-Proteina sampler (red, dashed), equal clock (dotted); at u = 0.25 the candidate has ṫx = 1.5 and ṫz = 0.5. **e,** Training uses both endpoints; sampling uses q0 only. **f,** The encoder maps 169 numbers to 8; the C-alpha position (3 numbers) is copied from the input; the 11 numbers decode to atom37 coordinates and residue logits. Solid outline, base model; dashed, full system. Panels a to c are worked examples, e and f schematics. ODE, ordinary differential equation.
:::
### Probability paths and the training target {#sec_model_paths}

**Transport.** Let $q$ be the list of $D$ numbers that describes one complex, and let $u\in[0,1]$ measure progress along a path. A probability path is a family of densities $p_u$ over states. The density $p_0$ is a Gaussian that can be sampled, and $p_1$ is the density of encoded real structures. A velocity field $f_u$ moves each state, so that a state follows the ordinary differential equation

$$\frac{\mathrm{d}q}{\mathrm{d}u}=f_u(q),\qquad q(0)=q_0\sim p_0 .$$

When the field carries $p_0$ to $p_u$, the densities obey the continuity equation, which states that probability is neither created nor destroyed:

$$\partial_u p_u+\nabla\cdot\big(p_u f_u\big)=0 .$$

Where the field makes neighbouring states converge, the density rises, and where it makes them separate, the density falls. This is the construction of a continuous normalising flow [123]. For $f_u(q)=-q$ and $q_0=2$ the solution is $q_u=2e^{-u}$, so $q_1=2/e\approx0.736$, nearby states end closer by the factor $e^{-1}$, and the density rises by the factor $e$ (panel a of ⟦REF:fig_flow⟧).

**Conditional paths.** The intermediate densities $p_u$ are unknown, so $f_u$ cannot be fitted to them directly. Flow matching replaces this problem with an easier one [55]. For each data state $q_1$ one chooses a conditional path $p_u(q\mid q_1)$ whose velocity $b_u(q\mid q_1)$ has a closed form. Averaging over the data gives the marginal path $p_u(q)=\int p_u(q\mid q_1)\,p_{\mathrm{data}}(q_1)\,\mathrm{d}q_1$. The field that generates it is the mean of the conditional velocities over every data state that could have produced $q$ at progress $u$. The network $v_\theta$ is trained to match the conditional velocity at a sampled state:

$$\mathcal{L}_{\mathrm{CFM}}(\theta)=\mathbb{E}\,\big\|v_\theta(q_u,u)-b_u(q_u\mid q_1)\big\|^2 .$$

This loss has the same gradient with respect to $\theta$ as the loss on the marginal field, under the regularity conditions of the source [55]; the proof is in Supplementary Section S1. Training therefore solves no ODE. It draws a data state, a base state and a progress value, builds the intermediate state and regresses a velocity.

A Gaussian conditional path mixes the data state with noise $\zeta\sim\mathcal{N}(0,I)$ as $q_u=\alpha(u)\,q_1+\sigma(u)\,\zeta$, with $\alpha(0)=0$, $\sigma(0)=1$, $\alpha(1)=1$ and $\sigma(1)=0$. Differentiating at fixed $q_1$ and $\zeta$ gives $b_u=\alpha'(u)\,q_1+\sigma'(u)\,\zeta$. For $\alpha(u)=u$, $\sigma(u)=1-u$, $q_1=2$, $\zeta=-1$ and $u=0.5$ the state is $0.5$ and the velocity is $3$.

The base model uses the simplest such path. It pairs a base state $q_0$ with a data state $q_1$ and draws the line between them:

$$q_u=(1-u)\,q_0+u\,q_1,\qquad b_u(q_u\mid q_0,q_1)=q_1-q_0 .$$

The same interpolation applies to the correlated Gaussian base law defined below. The target is constant along each line, and the learned field is the average of this target over all pairs whose lines cross at a point. For $q_0=(-1,2)$, $q_1=(3,0)$ and $u=0.25$ the state is $(0,1.5)$ and the target is $(4,-2)$. A network output of $(3.5,-1)$ would give a squared error of 1.25. Panel b of ⟦REF:fig_flow⟧ draws both worked paths. Each data state is paired with an independent noise draw. Minibatch optimal-transport pairing would choose shorter pairs [60], and the design does not use it.

**Flow state and base law.** For one complex of $n$ residues the state is $q=(x,z)$. The base model transports every present residue, so $n_e=n_m=n$ in the notation of ⟦SEC:sec_state⟧. The array $x\in\mathbb{R}^{n\times3}$ holds C-alpha coordinates in nanometres, centred on the centroid of all present atoms of the complex. The shards store angstroms, so the code centres in angstroms and then multiplies by 0.1 (⟦SEC:sec_state⟧). The array $z\in\mathbb{R}^{n\times8}$ holds the latent that the frozen encoder returns for each residue, and the latent is used as the encoder returns it, with no standardisation. The state has $D=11n$ numbers, so a complex of 130 residues has $D=1{,}430$. The chart that removes the three global translations has $D=11n-3$ and is not used.

The base law is Gaussian, with independent blocks. The coordinate noise is $x_0=\varepsilon+\mathbf{1}\otimes d$, where $\varepsilon$ has independent standard normal entries, so its standard deviation is 1 nm per coordinate, and $d$ is one draw per complex from $\mathcal{N}(0,(0.2\,\text{nm})^2 I_3)$, added to every residue. The coordinate block therefore has covariance $(I_n+0.04\,\mathbf 1\mathbf 1^{\top})\otimes I_3$ in nm². The shared translation of 0.2 nm, which is 2 Å, is the value of the Proteina-Complexa binder model, which adds it so that the network reasons about global position and gives it in nanometres [71]. The latent noise $z_0$ has independent standard normal entries. The velocity targets are $x_1-x_0$ and $z_1-z_0$, in nanometres for the coordinate block.

The denoiser is a transformer with no built-in rotational symmetry. The base model has no antigen frame and uses no rotation augmentation, and the field is learned in the centred frame of the input.

### Block loss and independent block clocks {#sec_model_clock}

**Block-normalised loss.** The two blocks differ in size, with $3n$ coordinate numbers and $8n$ latent numbers. A plain sum of squares would let the wider block dominate. The loss divides each block's squared error by the block size, so each block contributes its mean squared error:

$$\mathcal{L}_{\mathrm{block}}=\frac{\lambda_x}{d_x}\,\|r_x\|^2+\frac{\lambda_z}{d_z}\,\|r_z\|^2 .$$

Here $r_x$ and $r_z$ are the differences between predicted and target velocity in the coordinate and latent blocks, $d_x=3n$ and $d_z=8n$ are the block sizes, and $\lambda_x=\lambda_z=1$. With $d_x=60$, $\|r_x\|^2=30$, $d_z=160$ and $\|r_z\|^2=80$ the loss is $30/60+80/160=0.5+0.5=1$ (panel c of ⟦REF:fig_flow⟧). In the code, the coordinate term of a complex is the masked sum of squared residuals (in nm²) divided by the number of present residues and by the block width 3. The latent term is the same sum over the latent block, divided by the number of present residues and by the block width 8. Padding is excluded. The update loss is the sum over complexes divided by the global batch of 48.

**Independent block times.** Coordinates and latent can move at different speeds, so each block has its own time. Training draws the coordinate time $t_x$ and the latent time $t_z$ independently and uniformly on $[0,1]$, once per complex. The published models draw them from mixtures of a uniform and a beta law that favour $t_x>t_z$: $0.02\,\mathrm{U}(0,1)+0.98\,\mathrm{Beta}(1.9,1)$ for $t_x$ and $0.02\,\mathrm{U}(0,1)+0.98\,\mathrm{Beta}(1,1.5)$ for $t_z$ [68, 71]. The base model does not use the mixture.

The interpolated state is $q_t=(x_{t_x},z_{t_z})$ with $x_{t_x}=(1-t_x)\,x_0+t_x\,x_1$ and $z_{t_z}=(1-t_z)\,z_0+t_z\,z_1$. The network receives both times and returns a coordinate velocity $v^x_\theta$ and a latent velocity $v^z_\theta$. Their targets are the end differences. The network therefore learns a field over the whole unit square of times (panel d of ⟦REF:fig_flow⟧).

**Master clock.** A sampler needs one curve through the square and one clock. Let $t_x(u)$ and $t_z(u)$ be non-decreasing, absolutely continuous schedules that equal 0 at $u=0$ and 1 at $u=1$. The heads give velocity per unit of their own time. The chain rule converts it to velocity per unit of the master clock $u$, and it is applied once:

$$\frac{\mathrm{d}q}{\mathrm{d}u}=f_\theta(q,u)=\begin{bmatrix}t_x'(u)\,v^x_\theta\big(q,t_x(u),t_z(u)\big)\\[2pt] t_z'(u)\,v^z_\theta\big(q,t_x(u),t_z(u)\big)\end{bmatrix}.$$

Training never applies these factors. For $t_x=2u-u^2$ and $t_z=u^2$ at $u=0.25$ the times are $0.4375$ and $0.0625$, and the slopes are $1.5$ and $0.5$. Head outputs of 4 and 2 then give master-clock velocities of 6 and 1.

The sampler of the full system compares three curves. The reference curve follows the exponential and quadratic schedules of the published sampler [68]: $t_x(u)=(1-10^{-2u})/(1-10^{-2})$ with $t_z(u)=u^2$. The equal clock sets $t_x=t_z=u$. The geometry-leading candidate is the pair in the worked example. Panel d draws all three on the square, and panel e contrasts training, which has both ends of the path, with sampling, which has only noise and the frozen field.

### Autoencoder and decoder factorisation {#sec_model_ae}

The flow transports only the C-alpha coordinates and the latent, so a decoder must supply the rest. Let $s$ be the residue sequence, $M_{\mathrm{atom}}(s)$ the atom37 mask that marks which of the 37 atom slots exist for those residues, and $y$ the coordinates of the non-C-alpha atoms. Let $s_d$ be the designable residues and $s^{c}$ the clamped ones copied from the context. The joint density follows the order in which the pieces are needed:

$$p(q,s,M_{\mathrm{atom}},y)=p_\theta(q)\;p_\phi(s_d\mid x,z)\;\delta_{s^{c}}\;\delta_{M_{\mathrm{atom}}(s)}\;p_\phi(y\mid s,M_{\mathrm{atom}},x,z).$$

Read from left to right, the flow gives the state, and the decoder gives a probability for each designable residue. Clamped residues are copied. The atom mask is a fixed function of the sequence, so it is a point mass. The other atoms follow, given the sequence, the mask and the state. A serine and a tryptophan have different atoms, which fixes the order. The sequence factor uses counting measure and the coordinate factor uses Lebesgue measure on the present atoms. The base model has no context, so every residue is designable and the clamped factor is empty.

The base model implements the encoder and the decoder as two deterministic networks that train together (panel f of ⟦REF:fig_flow⟧). The encoder reads the 169 numbers of each residue packet (111 centred coordinates in nanometres, 37 mask entries and 21 category entries; ⟦SEC:sec_state⟧) and returns the latent. The decoder reads the centred C-alpha position and the latent, 11 numbers in all. It returns 37 by 3 coordinates in nanometres, with the C-alpha slot included, and 21 residue logits. Neither network sees the chain index. The loss of one complex with $n$ residues and $N_a$ present atoms is

$$\mathcal{L}_{\mathrm{AE}}=\frac{1}{3N_a}\sum_{(i,a)}\big\|\hat y_{ia}-y_{ia}\big\|^2+\frac{1}{n}\sum_{i}\mathrm{CE}\big(s_i,\ell_i\big)+0.01\,\frac{1}{8n}\sum_{i}\|z_i\|^2 .$$

The first term is the mean squared error over present atoms, which corresponds to a Gaussian density of fixed variance. It is in nm² per coordinate, and the reconstruction report converts its mean to a per-coordinate root-mean-square error in angstroms (⟦SEC:sec_eval_cycle1⟧). The second is the cross-entropy of the residue category, with logits $\ell_i$. The third replaces the Kullback-Leibler term of a variational autoencoder. It keeps the latent from growing without bound, and its weight is 0.01. La-Proteina uses a Gaussian posterior with a Kullback-Leibler weight of $10^{-4}$ [68], which the base model does not.

Training uses the atoms that are present in the data record. The mask of a decoded sequence is needed only for generation. The encoder is frozen before the denoiser trains, and the denoiser stage reads the latent that the frozen encoder gives for each structure (⟦SEC:sec_training⟧).

### Architecture and parameter counts {#sec_model_arch}

::: {custom-style="Figure Holder"}
![](out/fig_arch.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_arch⟧ **The base model is a 12 + 12 block autoencoder and a 14-block denoiser built from one sequence block.** **a,** The autoencoder maps 169 numbers per residue to 8 latent numbers and back; the decoder reads the centred C-alpha position (3 numbers) and the latent, and returns atom37 coordinates and 21 logits. **b,** The denoiser takes 11 numbers per residue. A pair builder makes a 256-wide pair representation from distance bins, chain separation and a same-chain flag; a small network makes a 256-wide condition from the two block times. Fourteen sequence blocks feed two velocity heads. **c,** One sequence block; the condition gives six modulation vectors of width 768 (shift, scale and gate for attention and for the feed-forward layer). Only the denoiser has a pair path. **d,** Parameters per module and block part, in millions. **e,** The three pair-update options; a filled square marks a block with a pair update (263,424 parameters each). Panels a to c are schematics. Counts come from the module shapes. QKV, query, key and value; SiLU, sigmoid linear unit.
:::
**Block.** The encoder, the decoder and the denoiser are stacks of one block (⟦REF:fig_arch⟧a to c). The encoder and decoder have 12 blocks and the denoiser has 14. Every block has width 768 and 12 attention heads of width 64, and has a modulation layer, a self-attention layer and a gated feed-forward layer. A condition vector of width 256 passes through one linear layer to six vectors of width 768: a shift, a scale and a gate for the attention half, and the same three for the feed-forward half. The layout is the adaptive layer norm of diffusion transformers [124], with a sigmoid gate. In the denoiser the condition is the time embedding. The encoder and decoder have neither time nor antigen, so their condition is a learned constant vector of width 256, initialised at zero.

**Feed-forward layer and masking.** The feed-forward layer widens 768 to 6144, splits into a value and a gate of 3072 and returns to 768. The value half is multiplied by the sigmoid-linear unit (SiLU) of the gate half, in the pattern of gated linear units [125], and the hidden width is not reduced to equalise parameters. No network has dropout or triangle layers. Keys of padded residues are masked, and padded positions are zeroed after each residual update.

**Inputs and outputs.** Each network projects its per-residue input to width 768 and adds a sinusoidal encoding of the residue index (256 to 768). The encoder reads 169 numbers and returns the latent through a map from 768 to 8. The decoder reads 11 numbers, the centred C-alpha position and the latent, and returns 37 by 3 coordinates through a map from 768 to 111 and 21 logits. The denoiser reads the 11 numbers of the noisy state and returns the velocities through two linear heads, 768 to 3 and 768 to 8. Each time is multiplied by 1,000 and passes through a sinusoidal encoding of width 256. The two encodings are joined to width 512 and mapped by linear layers 512 to 256 to 256 to give the condition.

**Pair representation.** Only the denoiser has one. Its attention logits receive a pair bias, one linear map of the pair representation to 12 heads. In the encoder and decoder the bias is zero. The pair representation is the sum of three terms.

**Pair features.** Each C-alpha distance of the noisy coordinates is computed in nanometres and assigned to the nearest of 30 bins whose centres are defined at 1, 2, up to 30 Å, and mapped from 30 to 256 numbers. The code converts the 29 midpoints between the centres to nanometres once, so the bins keep their definition in angstroms, and a distance equal to a midpoint falls in the lower bin. The signed index difference, clipped to the range from -128 to 128, selects one of 258 embedding rows of width 128, and a linear map takes it to 256. Pairs in different chains take the separate category 257. A two-row embedding of width 256 marks whether two residues share a chain. The published configuration also bins the distances of a predicted clean structure [71]. The base model leaves them out because they need a second network pass.

**Pair update.** A residual MLP with a layer norm, 256 to 512 to 256, updates the pair representation before the attention of its layer. The default updates it in all 14 layers. Variants update it in every second layer or never (⟦REF:tab_205_counts⟧), and with no update the pair features still bias attention in every layer. The use of pair-biased attention follows La-Proteina [68].

**Precision.** The trunk runs in BF16, and coordinates, losses, the optimiser and the averaged weights stay in FP32 (⟦SEC:sec_training⟧).

**Parameter counts.** ⟦REF:tab_205_counts⟧ gives parameter counts obtained by building each module on the meta device, which allocates shapes and no storage, and summing the tensors. A block without a pair path holds 10,634,496 parameters. The pair bias adds 3,072 and each pair update adds 263,424. The feed-forward layers hold about two thirds of each network, attention about a fifth and modulation about a tenth (panel d of ⟦REF:fig_arch⟧). Panel e marks the layers that carry a pair update. The per-tensor table is in Supplementary Section S5.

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
⟦TAB:tab_205_counts⟧ Number of trainable parameters of the base-model networks. The last row is the pair that a sampler loads, the decoder plus the denoiser. Updating the pair representation in every second layer removes 1,843,968 parameters from the default denoiser, and omitting the update removes 3,687,936.
:::

The Proteina-Complexa denoiser has 159 M parameters and its autoencoder 256 M [71]. The denoiser here has 5,897,909 parameters, or 3.7 percent, fewer than 159 M, and the autoencoder is within 0.1 percent of 256 M. The remaining gap comes from details that the published tables do not give, such as the width of the pair MLP and the module list. La-Proteina reports about 160 M for its denoiser in its text [68]. A pair update adds few parameters but acts on a tensor of size $L$ by $L$ by 256, so its cost in time and memory cannot be read from the count (⟦SEC:sec_training⟧).

**Flow density.** For a continuously differentiable velocity field whose flow is a diffeomorphism, the log density of a state follows from the change of variables. Along a trajectory the log density changes at a rate equal to minus the divergence of the field, and integrating from the base state to the endpoint gives

$$\log p_1(q_1)=\log p_0(q_0)-\int_0^1 \operatorname{div} f_\theta(q_u,u)\,\mathrm{d}u .$$

The divergence is the trace of the Jacobian of the field. With the master clock it equals $t_x'(u)\,\mathrm{tr}(\partial v^x_\theta/\partial x)+t_z'(u)\,\mathrm{tr}(\partial v^z_\theta/\partial z)$, because the coupling terms between coordinates and latent lie off the diagonal. A Hutchinson estimator replaces the trace by the mean of $\xi^{\top}J\xi$ over random probe vectors $\xi$ whose covariance is the identity [126]. A density in angstroms differs from one in standardised units by the determinant of the change of units, so a report states which one it gives. The base-model denoiser assigns distances to hard bins, so its field is not continuously differentiable in the coordinates, and the base model computes no likelihood. The derivations of the density formula, the clock rule and the change of units are in Supplementary Section S1.

## Training of the base model {#sec_training}

The base model is specified for training from random initialisation in two stages, one after the other. No released weight is loaded. In stage `ae`, the encoder and the decoder train together to turn each residue of a complex into eight latent numbers and to decode them into atoms. The encoder is then frozen. In stage `denoiser`, the velocity network learns the field of the flow over C-alpha coordinates and latents (⟦SEC:sec_model⟧) from the latents that the frozen encoder returns in evaluation mode. The decoder takes no part in the second stage, and no gradient reaches the encoder. Both stages read the same shards (⟦SEC:sec_data_shards⟧). The model is unconditional: it has no antigen, hotspot or format input. Panel a of ⟦REF:fig_training⟧ shows the order of the stages, panel b the length buckets and panel c one distributed update.

::: {custom-style="Figure Holder"}
![](out/fig_training.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_training⟧ **The base model is trained in two stages, with 48 complexes per update.** **a,** The autoencoder is trained first; its encoder is then frozen while the denoiser is trained on the resulting latents. **b,** Both ranks use one bucket per update. Microbatch × accumulation steps × 2 ranks gives 48 complexes for up to 300, 400 and 500 residues. **c,** One distributed update. Each microstep loss is divided by 48. Microsteps 1 to k-1 skip the gradient exchange, and the last sums gradients over the two ranks in FP32. After clipping to a global norm of 1, the ranks share a finite flag. A non-finite update is skipped on every rank, and three skips in a row stop the run. Otherwise AdamW steps; the moving average is initialised at successful update 1,001 and subsequently updated with decay 0.999. EMA, exponential moving average; FP32, 32-bit floating point; RNG, random number generator.
:::
**Units and losses.** Unit conversion follows ⟦SEC:sec_state⟧. The autoencoder uses the objective of ⟦SEC:sec_model_ae⟧ and receives the true centred C-alpha positions. The denoiser uses the noise and interpolation of ⟦SEC:sec_model_paths⟧ and the block-normalised loss of ⟦SEC:sec_model_clock⟧, with independent uniform coordinate and latent times. Padding is excluded from both objectives. Reconstruction reporting follows ⟦SEC:sec_eval_cycle1⟧.

**Optimiser and schedule.** Both stages use AdamW [127] with the settings of ⟦REF:tab_206_settings⟧. With zero weight decay AdamW reduces to Adam. The learning rate is $10^{-4}$ after a linear warm-up: the update that follows $k$ successful updates uses $10^{-4}\min\{1,(k+1)/500\}$, so the first update uses $2\times10^{-7}$ and the 500th reaches $10^{-4}$. No decay follows. Skipped updates do not advance the schedule. Gradients are clipped to a global 2-norm of 1.

| Setting | Value |
|---|---|
| Optimiser | AdamW, betas 0.9 and 0.999, epsilon $10^{-8}$, weight decay 0 |
| Learning rate | $10^{-4}$ after 500 warm-up updates, then constant |
| Gradient clipping | global 2-norm 1 |
| Moving average | decay 0.999, first copy after step 1,000 |
| Global batch | 48 complexes per update, on two ranks |
| Loss weights | coordinate 1, latent 1, latent penalty 0.01 |
| Block times | $t_x$, $t_z$ independent, uniform on $[0,1]$ |
| Checkpoint interval | 1,000 updates |

::: {custom-style="Table Caption"}
⟦TAB:tab_206_settings⟧ Training settings shared by both stages. The learning rate applies to each optimiser update. Loss weights and block times are dimensionless.
:::

**Moving average.** A moving average of the parameters is kept for later use. Its decay is 0.999, so it averages over about 1,000 updates. The copy is taken at the first successful update whose step count exceeds 1,000, so that the average starts from weights that have left the warm-up. After the copy, each successful update sets the average to 0.999 times itself plus 0.001 times the current parameters. Only parameters are averaged, and the average is stored in every checkpoint.

**Length buckets and batch composition.** Complexes fall into three disjoint length buckets, up to 300, 301 to 400 and 401 to 500 residues. Each bucket is padded to its upper limit and masked (⟦SEC:sec_data_shards⟧). Every update uses 48 complexes from one bucket. Two ranks share the work, each with a microbatch $m$ and $a$ accumulation steps, so that $2ma=48$ (⟦REF:tab_206_batch⟧). The code derives $a$ as $48/(\text{ranks}\times m)$, so a single process doubles it and still uses 48 complexes. A bucket is drawn uniformly at random for each update. All ranks obtain the same bucket and the same 48 indices, drawn with replacement inside the bucket, and each rank takes its own slices.

| Bucket (residues) | Padded length | Microbatch per rank | Accumulation steps | Ranks | Complexes per update |
|---|---|---|---|---|---|
| up to 300 | 300 | 8 | 3 | 2 | 48 |
| 301 to 400 | 400 | 6 | 4 | 2 | 48 |
| 401 to 500 | 500 | 4 | 6 | 2 | 48 |

::: {custom-style="Table Caption"}
⟦TAB:tab_206_batch⟧ Batch composition by length bucket. Lengths are in residues; the microbatch is counted in complexes per rank and per accumulation step.
:::

**Distributed update.** The loss of a microstep is the sum of the per-complex losses divided by 48. Summed over microsteps and ranks, it is the mean over the 48 complexes of the update, whatever the bucket. The data-parallel wrapper of PyTorch averages gradients over ranks by default [128], which would halve them under this scale. A communication hook therefore replaces the average by an FP32 sum and refuses a buffer of any other type. Only the last microstep exchanges gradients. The earlier ones run without synchronisation and accumulate locally.

**Non-finite gradients.** After the last microstep the gradient is clipped, and every rank checks that its norm and every entry are finite. The ranks share one flag, the minimum over ranks. If it is false, gradients are cleared, and the weights, optimiser state, moving average, schedule and data cursor stay as they were. The random state saved at the start of the update is restored, so the retry uses the same batch and the same noise. Three consecutive skips stop the run.

**Mixed precision.** Trunk matrix products and attention run in BF16 under autocast. BF16 has the exponent range of FP32 [129]. The specified configuration uses BF16 trunk arithmetic without loss scaling and retains the stated optimiser settings. Attention softmax is accumulated in FP32 inside the kernel, and the attention bias is computed in FP32. BF16 keeps 8 significant bits, so a coordinate of 3 nm would be rounded on a grid of 0.016 nm, or 0.16 Å, and for this reason no coordinate enters BF16. Parameters, accumulated gradients, optimiser state, the moving average and both residual streams stay in FP32. So do layer normalisation, centring, unit conversion, noise, interpolation, distances, the output heads, the losses, the latent penalty, clipping and the gradient exchange between ranks. TF32 is off.

**Activation checkpointing.** Activation checkpointing recomputes the intermediate tensors of each layer in the backward pass, at the cost of one extra forward pass [130, 131]. It is applied to every layer of the trunks.

**Latents and seeds.** The frozen encoder supplies the latent of each complex from the canonical input, with no rotation and no crop before encoding, because the encoder reads the whole complex. A cache of these latents may replace the live encoder pass, and it is valid only under that condition. Every random draw derives from a SHA-256 hash of the run identifier, the rank and the update index (⟦SEC:sec_compute⟧).

**Run record, checkpoints and resume.** Each base-model training run records its data manifest and configuration and writes checkpoints and a training log. A checkpoint is written after a completed optimiser, moving-average and scheduler step, every 1,000 updates and at the last update. It holds the model, optimiser state, moving average, scheduler, step, data cursor and the random state of every rank, and the model file is renamed last, as the commit marker. Resume restores all of these and requires the same stage, configuration, device type and number of ranks.

**Number of updates.** The number of successful updates of stage $s$ follows from the measured update time. For an allocated stage time $T_s$ it is

$$N_s=\left\lfloor\frac{T_s}{\bar t_s}\right\rfloor,\qquad \bar t_s=\frac{1}{3}\sum_{b}t_{s,b}+\frac{c_s}{I}.$$

Here $t_{s,b}$ is the measured time of one complete update of stage $s$ in length bucket $b$ on the two cards, the sum runs over the three buckets, $c_s$ is the time of one checkpoint write and $I=1{,}000$ is the checkpoint interval. Compute each bucket mean from complete-update wall times after subtracting the corresponding `checkpoint_ms`, converting milliseconds to seconds. The supplied timing-summary means include checkpoint writes and must not be used directly. The term $c_s/I$ then adds the amortised checkpoint cost once. $N_s$ is calculated before launch and supplied to the training script through the option `--updates`. A skipped update does not advance the count. We estimate the matrix-product work of the checkpointed denoiser blocks as four times their forward work: a forward pass, a backward pass of twice that cost and one recomputed forward pass. Including the modulation layers, this is about 3.0, 5.3 and 8.1 TFLOP for one complex at lengths 300, 400 and 500, and it excludes the forward pass of the frozen encoder (derivation in Supplementary Section S5). The pair update takes 88 to 92 percent of the forward arithmetic and only 2.4 percent of the parameters, so the measured time, and not the parameter count, sets the number of updates.

## Antigen conditioning and Interface-JEPA {#sec_conditioning}

The full system adds an antigen channel and a predictive critic, Interface-JEPA, to the base model. The base model takes no antigen, hotspot or format token as input. Where a value comes from a published configuration it serves as a reference value for a model trained from scratch, and no released weight or code is loaded. Panel a of ⟦REF:fig_modules⟧ shows the conditioning path and panel b shows Interface-JEPA.

**Conditioning contract.** The antigen channel tells the generator where an antibody may touch the antigen and which chemistry the touching residues offer. Let $A$ be the antigen structure, $E$ the requested epitope (a set of antigen residues), $F$ the fixed antibody context and $X$ the generated antibody state. Let $C_{\mathrm{pred}}$ be a predicted soft contact plan, with weights in $[0,1]$ between movable antibody residues and epitope residues (loop residues with a fixed framework, the whole variable domain with a free one). Let $\chi_E(A)$ be the chemical features of the epitope residues. The model generates through the plan, in the context-anchored coordinate profile of ⟦SEC:sec_state⟧. Only the movable antibody residues are transported, and the rest of the antibody and the antigen are conditioning data:

$$
p_\theta(X\mid A,E,F)=\int p_\theta\!\big(X\mid C_{\mathrm{pred}},\,C_{\mathrm{pred}}\odot\chi_E(A),\,F\big)\,p_\theta(C_{\mathrm{pred}}\mid A,E,F)\,\mathrm{d}C_{\mathrm{pred}}.
$$

The symbol $\odot$ stands for a plan-gated message, $g_i=\sum_{j\in E}C_{\mathrm{pred},ij}\,\chi_j(A)$ for antibody position $i$. A contact that the plan proposes passes the charge, polarity and hydrogen-bonding geometry of the epitope residue to the decoder. A global antigen embedding without this gate is excluded, because the identity of the target could then bypass the plan.

Four antigen schemas are specified: protein epitope, peptide epitope, glycoprotein epitope (usable after gate F-GLY passes) and small molecule (which needs an atom-and-bond schema and a ligand-bearing validation set). An epitope record carries one provenance type: experimental contact, experimental mapping, computational pose, predicted patch or user-declared patch. The types stay separate in training and evaluation. A report finds that baseline CDR generators return nearly identical CDRs whatever the target [94], so gate F-CB compares generation under the true antigen with generation under a decoy, with the antigen removed and with a renumbered copy. A separate complex predictor scores each output against the true antigen.

**Residue encoder and cross-attention.** Each epitope residue becomes one token $c_j$ that a rigid motion of the antigen leaves unchanged. The token omits deposited residue numbers, which shift under harmless renumbering and can encode target identity. It is built from amino-acid identity, chain and signed within-chain offset. For each of the atom slots N, C, O and C-beta it adds a presence mask, a radial-basis encoding of the distance to C-alpha (in units of the coordinate scale $\ell_0$) and the unit direction to C-alpha in the local residue frame. A masked sum over the slots and a linear map give $c_j$. The local frame uses N, C-alpha and C, with fallbacks at peptide termini and for glycine, and flags for the fallbacks are embedded in the token.

Antibody residues read the tokens by cross-attention in an epitope-centred frame whose origin is the mean C-alpha position of $E$. Let $\bar x_i$ and $r_j$ be the scaled coordinates of antibody residue $i$ and epitope residue $j$, $q_i$ a query, $k_j$ a key, $d_h$ the head width and $\epsilon_C$ a small constant. The weight is

$$
\alpha_{ij}=\operatorname{softmax}_{j\in E}\!\Big(\tfrac{q_i^\top k_j}{\sqrt{d_h}}+b_{\mathrm{geo}}(\lVert\bar x_i-r_j\rVert_2)+\log(C_{\mathrm{pred},ij}+\epsilon_C)\Big).
$$

The first term compares content, the second is a bias that depends on distance, and the third lets the plan raise or lower a pair. Pair distances are unchanged by a joint rotation and translation, and gate F-CB checks this together with invariance to renumbering. The geometric bias is ablated by master-clock interval (⟦SEC:sec_model⟧), because it may carry little signal near noise.

**Contact-plan objective.** A solver may refine the learned output $C_{\mathrm{pred}}$, starting from $\Gamma^{(0)}$ and returning an accepted plan $\Gamma^{\star}$. The plan $\Gamma^{\star}$ minimises an unbalanced transport objective. Let $\mu_R$ and $\mu_E$ be normalised exposure weights on movable antibody positions and epitope residues, and let $C=C^{\mathrm{geom}}+\beta_{\mathrm{chem}}C^{\mathrm{chem}}$ be the dimensionless ground cost, with a geometric and a chemical term. Then

$$
\Gamma^{\star}=\arg\min_{\Gamma\ge0}\ \langle\Gamma,C\rangle+\rho_{\mathrm{OT}}\operatorname{KL}(\Gamma\mathbf 1\mid\mu_R)+\rho_{\mathrm{OT}}\operatorname{KL}(\Gamma^{\top}\mathbf 1\mid\mu_E)+\varepsilon_{\mathrm{OT}}\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E).
$$

The first term charges transport cost. The two middle terms charge mass created or destroyed at the margins, so part of a declared patch may stay unmatched. The last term smooths the plan and makes the minimiser unique. KL is the generalised divergence for positive vectors of unequal mass. The solver works in the log domain [132, 133]. For this unbalanced family, Sinkhorn divergences remove the entropic bias when two measures are compared [134].

For $\varepsilon_{\mathrm{OT}}>0$, $\rho_{\mathrm{OT}}>0$, finite $C$ and strictly positive marginals, the minimiser exists and is unique. The smoothing changes the optimal value by at most $\varepsilon_{\mathrm{OT}}\operatorname{KL}(\Gamma^{\star}_{0}\mid\mu_R\otimes\mu_E)$, where $\Gamma^{\star}_{0}$ minimises the objective at $\varepsilon_{\mathrm{OT}}=0$ (Theorem 4.2 and Proposition 4.5 of Supplementary Section S1).

**Fidelity controls.** Two training controls address a shortcut in which the generator copies framework context and ignores the antigen. Framework dropout zeroes the input features of a framework residue with probability $p_{\mathrm{drop}}$, except at positions that the format profile protects. For a VHH, the protected set may include the FR2 positions that formerly met the light chain. Framework masks use the retained ANARCII numbering map described in ⟦SEC:sec_immunoglobulin_numbering⟧. The probability is chosen by a sweep that includes 0.3.

Same-antigen patch contrast adds a retrieval loss. It asks the model to tell the requested patch from non-overlapping patches of matched area and accessibility on the same antigen:

$$
\mathcal L_{\mathrm{patch}}=-\log\frac{\exp(r^\top e_+/\tau)}{\sum_{k=1}^{K}\exp(r^\top e_k/\tau)}.
$$

Here $r$ summarises the continuous decoder logits, $e_k$ embeds patch $k$ among $K$ patches that include the requested patch $e_+$, and $\tau$ is a temperature. Gate F-CYC reports retrieval accuracy by antigen-fold cluster, patch area, accessibility, CDR-H3 length and format, and the loss is active once the gate accepts.

**The six design inputs.** Six design inputs act through generation, steering and selection: the antigen, its topology, its physicochemistry, its surroundings, the shape of the paratope and the regime of the self-proteome panel. The first four enter the generator as one antigen description. The antigen is given as atom37 coordinates, amino-acid identity and a hotspot indicator, as in the published recipe [71]. Topology enters through pair features and the frame features of the residue token, and physicochemistry through amino-acid identity, atom37 features and the plan-gated chemistry. The surroundings are the antigen residues inside the crop, and hotspot tokens mark the epitope. The crop holds at most 500 residues in total and at least 50 antigen residues, with candidates within 15 Å of the antibody taken in contiguous stretches [71]. For each example, hotspots are drawn uniformly from 3 to 12 interface residues (heavy-atom contact within 4.5 Å), or all of them with probability 0.2.

The paratope shape is set by the fixed framework clamped as context, or by a free framework, together with a CDR length prior. The prior comes from the empirical nanobody distribution in SAbDab by IMGT numbering, from the 5th to the 95th percentile with add-one smoothing [22]. The self-proteome regime is the declared panel. It acts through selection and through negative potentials in steering, and the generator has no tensor for it. Global translation noise with a spread of 0.2 nm is added to the antibody coordinates in training [71]. This equals the spread of the shared translation in the base-model noise (0.2 nm, 2 Å). A format token selects the format profile. VHH de novo is the first admitted format, and the paired Fv format follows once its gates pass.

**Epitope registration.** Registration measures whether a decoded pose occupies the requested patch. The contacted antigen residues $\mathcal C$ are those with a heavy atom within $d_c=4.5$ Å of a heavy atom of the full antibody variable domain $R_V$, framework included. Precision, coverage and their harmonic mean are

$$
P_E=\frac{|\mathcal C\cap E|}{|\mathcal C|},\qquad
R_E=\frac{|\mathcal C\cap E|}{|E|},\qquad
\operatorname{EpiF1}=\frac{2P_ER_E}{P_E+R_E},
$$

and each is zero when its denominator is zero.
The scope is the full domain because framework residues often contact antigen in single-domain antibodies. In 345 non-redundant single-domain complexes, IMGT position 66 lies in 50.4 percent of interaction-defined paratopes, and positions 52, 55 and 42 in 31.6, 27.2 and 24.1 percent [8]. A loop-only footprint can therefore hide a miss. Take an epitope of ten residues that loop contacts cover completely, with framework contacts on ten further antigen residues outside it. The loop-only footprint scores $P_E=R_E=\operatorname{EpiF1}=1$, and the full-domain footprint scores $P_E=0.5$ and $\operatorname{EpiF1}=2/3$. The loop-only value is a diagnostic and is not the admission criterion.

Training labels ($Y_{ij}=1$ when antibody residue $i$ and antigen residue $j$ lie within $d_c$), the contact target of Interface-JEPA and gate F-EPI share one residue scope, one atom mask and one cutoff. The metrics describe a structure proposal and become native-pose metrics when $E$ and the reference geometry come from an experimental complex. Gate F-EPI reports each provenance stratum separately.

**Glycan-aware accessibility.** A glycan can hide an epitope. A declared set $\mathcal H$ of glycosylation scenarios fixes the protein conformer, occupied sites, glycoforms, glycan library and a seed. The accessibility $\sigma_j^{(h)}$ of epitope residue $j$ in scenario $h$ is the fraction of grafted glycan conformers through which a probe still reaches the residue. Grafting follows GlycoSHIELD [13]. The envelope over scenarios is $\underline\sigma_j=\min_{h\in\mathcal H}\sigma_j^{(h)}$ and $\overline\sigma_j=\max_{h\in\mathcal H}\sigma_j^{(h)}$.

The antigen token carries a central value, the interval width and a support mask, and the gate reads the lower envelope over required residues. Scenarios on both sides of a floor leave the accessibility unresolved. Until gate F-GLY accepts, the feature is descriptive. The scenarios cover antigen glycosylation only, so a binder with an N-glycan sequon is unresolved for glycan effects (⟦SEC:sec_liability⟧).

### Interface-JEPA {#sec_jepa_heads}

Interface-JEPA (joint-embedding predictive architecture) is a predictive representation layer for antibody-antigen interfaces. It reconstructs masked interface targets in latent space and exposes four typed heads. It acts as critic and conditioner and generates no molecules. Following I-JEPA [135], an online context encoder and a predictor see the visible context. A target encoder, an exponential moving average of the online encoder, sees the masked native target and passes no gradient. A structure-aware joint-embedding predictive architecture has been combined with diffusion to reconstruct antibody CDR loops [136].

**Targets.** The contact target holds, for antibody residue $i$ and antigen residue $j$, the contact indicator $y_{ij}$, the clipped minimum distance over $\ell_0$, a distance-bin vector, orientation features and the exposure of each residue. Here $\ell_0$ is the length scale of the full system, which differs from the base-model factor of 0.1 nm per ångström. The set $V_B$ holds the antibody residues of the labelled complex, taken over the full variable domain $R_V$ and not the loops alone, and $V_A$ holds its antigen residues. The target has shape $|V_B|\times|V_A|\times(4+B_d+B_o)$ for $B_d$ distance bins and $B_o$ orientation channels. A complex of 120 antibody and 180 antigen residues gives 21,600 pairs. The complex target adds both residue tensors and the relative pose after antigen-frame anchoring.

**Objective.** The target parameters $\bar\theta$ follow the online parameters $\theta$ by $\bar\theta_{k+1}=\mu_k\bar\theta_k+(1-\mu_k)\theta_k$, where $k$ counts successful optimiser updates. A step skipped for a non-finite gradient advances neither $k$ nor $\bar\theta$, and all ranks share that decision. The target starts as a copy of the online network, projector included. The momentum $\mu_k$ rises linearly from 0.996 to 1.0 over the training steps, the schedule reported for I-JEPA [135]. For masked units $r\in\mathcal M$ with predictions $\hat h_r$ and target latents $h_r$, the main loss is

$$
\mathcal L_{\mathrm{pred}}=\frac1{|\mathcal M|}\sum_{r\in\mathcal M}\big\lVert\operatorname{norm}(\hat h_r)-\operatorname{stopgrad}(\operatorname{norm}(h_r))\big\rVert_2^2,
$$

where $\operatorname{norm}(x)=x/\max(\lVert x\rVert_2,\epsilon_n)$ with $\epsilon_n=10^{-6}$. Anchor terms keep the information that the heads need: a clipped binary cross-entropy on contacts, a Huber loss on distances and a residue term, with weights $\lambda_c$, $\lambda_d$ and $\lambda_r$. The clip uses $\epsilon_b=10^{-6}$, because the excess-risk bound below needs a bounded loss. The full objective is $\mathcal L_{\mathrm{JEPA}}=\mathcal L_{\mathrm{pred}}+\mathcal L_{\mathrm{anchor}}+\lambda_v\mathcal L_{\mathrm{var}}+\lambda_{\mathrm{cov}}\mathcal L_{\mathrm{cov}}$, with the last two terms defined below.

**Heads.** The four heads are contact, complex, comparative maturation and generic polyspecificity. The contact head predicts the contact indicator, distance bins and orientation, and is calibrated pairwise by antigen cluster and label provenance. The complex head scores a proposed complex and is judged by ranking within an antigen and by cognate discrimination. The comparative maturation head orders two variants from one assay context by $\Pr(a\succ b)=\sigma(r_\eta(a)-r_\eta(b))$, with logistic $\sigma$ and scalar score $r_\eta$ [137]. The generic polyspecificity head predicts the assay response to a polyspecificity reagent, and an isotonic regression fitted after freezing calibrates it. Binding probability and affinity belong to separate assay heads and are not outputs of this layer. Each head has its own target schema, calibration cohort and gate.

Data are split into $P_{\mathrm{hist}}$ for training and selection, $P_{\mathrm{cal}}$ for calibration, and $P_{\mathrm{gen}}$, an untouched cohort for a frozen generator. The calibration population is divided into a map-fitting subset and a risk-calibration subset (⟦SEC:sec_judging_thresholds⟧). A head is admitted when its gates hold. Gates F-J1a, F-J1b and F-J1c compare one cognate antigen with ten nested decoys on at least 200 independent designs, and all three must hold.

**Anti-collapse terms.** A latent predictor can collapse to a constant. Two terms act on a batch of $B$ raw projection outputs $z\in\mathbb R^{d}$ in FP32, before normalisation, because the trace of normalised vectors is at most $B/(B-1)$ and cannot reach the covariance margin. The variance term $\mathcal L_{\mathrm{var}}$ is a hinge that pushes the standard deviation of each dimension, computed with a small constant $\delta$ under the square root, to at least $\tau$. The covariance term $\mathcal L_{\mathrm{cov}}$ penalises the squared off-diagonal entries of the batch covariance. Both follow VICReg [138], whose target standard deviation is 1.

Two properties are stated for these terms. First (Theorem 6.1 of Supplementary Section S1), if $\mathcal L_{\mathrm{var}}\le\eta$, $\mathcal L_{\mathrm{cov}}\le\kappa$ and $B\ge d+1$, the smallest eigenvalue of the batch covariance $\hat\Sigma$ satisfies $\lambda_{\min}(\hat\Sigma)\ge(\tau-d\eta)_+^{2}-\delta-\sqrt{(d-1)\kappa}$, where $(x)_+=\max(x,0)$. The floor constrains the minimum per-dimension variance, so gate F-J3 reads the minimum and not the median. Second (Theorem 6.3), for a loss bounded by $M$, the optimal risk of a predictor of a label $Y$ that sees only the representation $h$ of an input $X$ exceeds the optimal risk given $X$ by at most $M\sqrt{2\,I(X;Y\mid h)}$, with $I$ the conditional mutual information. A small prediction loss does not bound this information (Example 6.4), so the anchor terms provide the empirical handle on it.

The design values are in ⟦REF:tab_207_params⟧. The weights follow the VICReg defaults of 25, 25 and 1 once the prediction weight is set to 1. The vector counts equal $1+(d-1)^2/0.80982$ at $\tau=1$, $\delta=10^{-4}$ and margin 0.1. At $d=32$ the gate requires $(1-32\eta)_+^{2}-10^{-4}-\sqrt{31\kappa}\ge0.1$. The two ceilings in ⟦REF:tab_207_params⟧ are one-at-a-time limits, each with the other penalty at zero. A pair of values is checked against the joint requirement. Gate F-J3 evaluates the bounds on a fixed random projection of the head input to 32 dimensions, on at least 200 untouched complexes, with one vector per interface residue, equal weight per complex and a cluster bootstrap over complexes and antigen families.

| Item | Value |
|---|---|
| Representation width read by the heads | 256 |
| Width $d$ of the regularised projection | 32 |
| Variance floor $\tau$; constant $\delta$ | 1; $10^{-4}$ |
| Weights of $\mathcal L_{\mathrm{var}}$ and $\mathcal L_{\mathrm{cov}}$ relative to $\mathcal L_{\mathrm{pred}}$ | 1 and 0.04 |
| Anchor weights $\lambda_c,\lambda_d,\lambda_r$ | each from 0.25, 0.5, 1, 2 |
| Momentum schedule | 0.996 to 1.0, linear |
| Vectors needed at $d=16,32,64,256$ | 279; 1,188; 4,903; 80,297 |
| One-at-a-time ceilings at $d=32$, margin 0.1 | $\eta^{\max}=(1-\sqrt{0.1001})/32=0.02136$; $\kappa^{\max}=0.8999^{2}/31=0.02612$ |

::: {custom-style="Table Caption"}
⟦TAB:tab_207_params⟧ Design values of Interface-JEPA: widths in numbers of channels, loss weights and variance floor dimensionless, vector counts in numbers of independent unit-variance Gaussian vectors, ceilings dimensionless. The anchor weights are chosen on $P_{\mathrm{hist}}$.
:::

## Guidance and sequential Monte Carlo {#sec_guidance}

The full system steers the sampler towards a declared utility in two ways. Guidance moves each trajectory along a preconditioned utility direction, and sequential Monte Carlo (SMC) weights and resamples a population of trajectories. The base model includes neither guidance nor a generation sampler. Panel c of ⟦REF:fig_modules⟧ outlines the components. Supplementary Figure S3 shows the guided step (panel a), a two-objective example (panel b), the support condition (panel c) and the effective sample size (panel d).

**Stochastic interpolants and the score.** Steering needs a stochastic sampler and a score. A stochastic interpolant adds a Gaussian bridge term to a deterministic path from a base state $\bar q_0$ to a data state $\bar q_1$:

$$
\bar q_u=\mathcal I(u,\bar q_0,\bar q_1)+\gamma(u)\,\zeta,\qquad \zeta\sim\mathcal N(0,I_D).
$$

Here $\mathcal I$ is the deterministic interpolation, $\gamma(u)$ is the noise width, zero at both ends and positive between them, and $D$ is the dimension of the packed state of ⟦SEC:sec_state⟧. The score of the density $p_u$ is the average hidden noise divided by the width, with its sign reversed:

$$
\nabla_q\log p_u(q)=-\frac{1}{\gamma(u)}\,\mathbb E\!\left[\zeta\mid\bar q_u=q\right],\qquad 0<u<1 .
$$

For any diffusion coefficient $\epsilon(u)\ge0$, adding $\epsilon\,\nabla\log p_u$ to the velocity and injecting noise $\sqrt{2\epsilon}\,\mathrm dW_u$ keeps the same one-time marginals [59]. Velocity and score must belong to the same interpolant. Under independent pairing of base and data states the score follows from the velocity heads, so no score head is trained. The published La-Proteina sampler integrates this equation by the Euler-Maruyama method in 400 steps, with a noise scale of 0.1 for both blocks [68]. The design takes these values as starting settings and registers one bridge-noise profile and one diffusion profile per block, because one scalar does not serve both clocks.

**Clean-endpoint utilities.** A property model needs a nearly finished molecule, and a state in mid-path is far from one. Every utility therefore acts on an estimate of the clean endpoint. For the linear block paths of the base model the estimate adds the rest of the velocity:

$$
\widehat x_1=x_u+[1-t_x(u)]\,v^x_\theta,\qquad
\widehat z_1=z_u+[1-t_z(u)]\,v^z_\theta .
$$

Here $x_u$ and $z_u$ are the coordinate and latent blocks at master-clock progress $u$, $t_x(u)$ and $t_z(u)$ are the schedules of ⟦SEC:sec_model_clock⟧, and $v^x_\theta$, $v^z_\theta$ are the velocity heads. A frozen decoder maps $\widehat q_1=(\widehat x_1,\widehat z_1)$ to soft decoded features $h_\phi(\widehat q_1,c_{\mathrm{gen}})$, and a utility head $\widetilde U_j$ scores them:

$$
U_j=\widetilde U_j\big(h_\phi(\widehat q_1,c_{\mathrm{gen}}),\,c_{\mathrm{guide}}\big).
$$

The condition $c_{\mathrm{gen}}$ is the generation condition, and $c_{\mathrm{guide}}$ names the admitted heads, gains, negative-design panel members, feature weights and trust limits. Each head is trained on such estimates at the corruption times of the generator and takes the time as input, so its gradient exists at intermediate states. The gradient is taken with the denoiser output held fixed, so a step needs no backward pass through the denoiser.

Each head declares an endpoint type, for example a contact prediction, a pose score or a generic polyspecificity response. Scores combine only within one type, unit, assay mapping and target condition. A named off-target needs its own calibrated pair oracle, and without one the term is unavailable. Hard chemical, scaffold and assembly rules stay outside the optimiser as projections or rejections. The pose and polyspecificity heads of Interface-JEPA (⟦SEC:sec_jepa_heads⟧) are candidate utilities. The guided field adds a preconditioned utility direction to the learned master-time field $f_\theta$:

$$
\frac{\mathrm d\bar q}{\mathrm du}=f_\theta(\bar q,u,c_{\mathrm{gen}})+\kappa(u;c_{\mathrm{guide}})\,G_\phi(\bar q)^{-1}\,\nabla_{\bar q}U .
$$

The gain $\kappa(u)$ and the utility $U$ are dimensionless, larger $U$ is preferred, and $G_\phi$ is the decoder metric defined next.

**Decoder-feature metric and trust region.** Equal latent steps can change the decoded molecule by unequal amounts, so the design measures a step by its effect on decoded features. A soft-token adapter $h_\phi:\mathbb R^D\to\mathbb R^{D_h}$ replaces each designable residue by the probability-weighted mixture of the 20 amino acids and runs the decoder once. For $n_m$ assembled residues it returns $D_h=131\,n_m$ features: per residue 3 for the $C_\alpha$ position, 108 for the other atom means and 20 for the residue probabilities. Let $J_h=\partial h_\phi/\partial\bar q$ be its Jacobian, $W_h$ a symmetric non-negative feature weight matrix set by the steering task, and $\tau_{\mathrm{ridge}}>0$ a ridge. The metric is

$$
G_\phi=J_h^{\top}W_hJ_h+\tau_{\mathrm{ridge}}\,I_D .
$$

A smooth decoder induces the pullback $J_h^{\top}J_h$ as a Riemannian metric on the latent space [139]. The ridge gives $v^{\top}G_\phi v\ge\tau_{\mathrm{ridge}}\lVert v\rVert^2>0$, so $G_\phi$ is positive definite and the solve $G_\phi d=\nabla U$ is defined.

The cap bounds the guided increment in the local decoder-feature metric. For solver step $h$, gain $\kappa$ and ascent direction $d=G_\phi^{-1}\nabla U$, the guided increment is $\Delta_{\mathrm{guide}}=h\kappa\alpha d$ with

$$
\alpha=\min\!\left(1,\ \frac{\Delta_G}{h\kappa\sqrt{d^{\top}G_\phi d}+\epsilon}\right),
$$

where $\epsilon$ is a small constant. The cap holds the metric norm of the increment at or below the trust radius $\Delta_G$, so the increment stays small in that metric even when the inverse is ill-conditioned. Acceptance additionally uses checks on the hard-decoded candidate, and a failed molecular check rejects the step.

**Several objectives.** A fixed weighted sum can push against a conflicting objective. The multiple-gradient descent algorithm (MGDA) takes the weights from the gradients themselves [140, 141]. Guided diffusion samplers have used the same Pareto idea for multi-objective generation [142]. Write each criterion as a scaled loss $\widetilde f_i=(f_i-b_i)/r_i$ with registered baseline $b_i$ and scale $r_i>0$, where a utility enters as its negative. Let $g_i=\nabla\widetilde f_i$ and $a_i=G_\phi^{-1}g_i$. The weights solve a small quadratic programme over the simplex $\Delta_{n_f}$ of $n_f$ non-negative weights that sum to one:

$$
\lambda^\star=\arg\min_{\lambda\in\Delta_{n_f}}\Big\lVert\sum_{i}\lambda_ia_i\Big\rVert_{G_\phi}^{2},\qquad w=\sum_i\lambda^\star_ia_i .
$$

This projects the origin onto the convex hull of the preconditioned gradients in the metric $G_\phi$. For every $i$, $g_i^{\top}w\ge\lVert w\rVert_{G_\phi}^2$, so $-w$ lowers every scaled loss to first order when $w\ne0$, and $w=0$ marks a state that is Pareto-stationary to first order [140]. As a check of this property, $G=I$, $g_1=(1,0)$ and $g_2=(0,2)$ give the weights $(0.8,0.2)$ and $w=(0.8,0.4)$, and both inner products equal $\lVert w\rVert^2=0.8$ (Supplementary Figure S3b).

A finite step is accepted when every scaled loss falls by at least $c_{\mathrm A}h\lVert w\rVert_{G_\phi}^2$ for a constant $0<c_{\mathrm A}<1$ (Armijo condition) and $h\lVert w\rVert_{G_\phi}\le\Delta_G$. Backtracking shortens $h$ until both hold. The weights change with the state, so the combined field is a controlled vector field and not the gradient of one potential. Gate F-MN compares min-norm steering with a fixed-weight sum at matched seeds and compute before activation.

### Sequential Monte Carlo {#sec_guidance_smc}

Guidance moves particles without correcting the law that results. SMC runs $N_p$ trajectories together, weights each move by how far the proposal differs from the base process, and resamples when a few weights dominate [143]. The design uses SMC for the stochastic profile only, because two deterministic updates are point masses on different states and have no density ratio. The deterministic guided field (the controlled-ODE pushforward) has no correctness proposition.

Choose checkpoints $0=u_0<\dots<u_M=1$. Let $\mathsf K_j$ be the base transition kernel, $\mathsf R_j$ the proposal kernel and $\Psi_j\ge0$ a potential that carries the preference. The target is the base path law re-weighted by the product of the potentials, with normaliser $Z_M$. The twisted construction follows Wu and colleagues [144]. The incremental weight is

$$
\omega_j(q_{j-1},q_j)=\Psi_j(q_{j-1},q_j)\,\frac{\mathrm d\mathsf K_j(q_{j-1},\cdot)}{\mathrm d\mathsf R_j(q_{j-1},\cdot)}(q_j).
$$

The ratio exists when $\mathsf K_j(q,\cdot)$ is absolutely continuous with respect to $\mathsf R_j(q,\cdot)$. Every move the base kernel can make must be open to the proposal, because no finite weight restores missing support (Supplementary Figure S3c).

**First configuration.** The base kernel serves as proposal, so $\omega_j=\Psi_j$ for $j\ge1$, and $\Psi_0\equiv1$. Rewards are evaluated at steps 100, 200, 300 and 400 of 400, so $M=4$. Set $R_0=0$ and use $\Psi_j=\exp\{\beta(R_j-R_{j-1})\}$, where $R_j$ is the interface confidence of the complex-prediction judge (⟦SEC:sec_judging⟧) at check $j$, computed on the clean-endpoint estimate of the state, and $\beta$ is an inverse temperature. The product telescopes to $\exp\{\beta(R_M-R_0)\}=\exp\{\beta R_M\}$, a tilt by the final reward, as in the Feynman-Kac steering of Proteina-Complexa, whose reward is an interface score from a structure predictor [71]. The settings are $N_p\in\{8,16,32\}$ and $\beta\in\{0.5,1,2\}$, chosen on a validation set before any evaluation set is read. Guided proposals can be added later, and the support condition is then checked for each configuration. The normaliser $Z_M$ belongs to this fixed, discrete, reduced-noise model.

**Weights and resampling.** Weights are held as logarithms and normalised by a shifted log-sum-exp, which stays finite where the exponentials underflow. Missing support, all log weights equal to $-\infty$ and a NaN or $+\infty$ are failures, whereas finite log weights never abort a run. The effective sample size $\mathrm{ESS}=1/\sum_k(\bar w^{(k)})^2$ lies between 1 and $N_p$ (Supplementary Figure S3d). Resampling is stratified, runs when ESS falls below $N_p/2$ and is skipped at the last step. The ancestor indices, the weights before and after resampling, the ESS and the log normaliser are stored.

**Estimator.** The normaliser is estimated by the product, over the steps, of the mean incremental weight:

$$
\widehat Z_M=\prod_{j=1}^{M}\bar\ell_j,\qquad
\bar\ell_j=\sum_{k=1}^{N_p}\bar w_{j-1}^{(k)}\,\omega_j\big(q_{j-1}^{(a_k)},q_j^{(k)}\big).
$$

Here $\bar w_{j-1}^{(k)}$ is the normalised weight with which particle $k$ enters step $j$, and $a_k$ is its ancestor. The first particles come from the initial law with equal weights. The untwisted configuration has no step-0 factor, because $\Psi_0\equiv1$ and the initial proposal is the initial law. Just after resampling the weights are equal and $\bar\ell_j$ is the plain mean. When resampling is skipped, the carried weights are generally unequal, and replacing them by equal weights can bias the estimate. If some $\bar\ell_j=0$, then $\widehat Z_M=0$. The normalised estimate of an expectation is $\widehat\eta_M(\varphi)=\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$.

A twist $h_j(q)$ is the expected product of the remaining potentials from state $q$ at checkpoint $j$, with $h_M\equiv1$. Keep $\mathsf K_j$ as the reference kernel. For positive functions $h_j$ define $\Psi_0^{h}=h_0$ and $\Psi_j^{h}(q,q')=\Psi_j(q,q')\,h_j(q')/h_{j-1}(q)$. Compute the weights as $\omega_0=h_0\,\mathrm dp_0/\mathrm d\mathsf R_0$ and $\omega_j=\Psi_j^{h}\,\mathrm d\mathsf K_j/\mathrm d\mathsf R_j$, and include the initial factor in $\widehat Z_M=\prod_{j=0}^{M}\bar\ell_j$. For exact backward functions choose the proposal $\mathsf R_j=\mathsf K_j^{h}=\mathsf K_j\Psi_jh_j/h_{j-1}$ and $\mathsf R_0=p_0h_0/Z_M$. Then $\omega_0=Z_M$ and $\omega_j=1$ for $j\ge1$, which gives zero variance (Theorem 4.10 of Supplementary Section S1). Approximate positive twists retain unbiasedness under the stated importance-weighting and resampling assumptions. The first configuration omits twisting.

The statements about this estimator are mathematical results on idealised or finite models, and Supplementary Section S1 gives the assumptions and proofs. Under the support condition, bounded incremental weights and offspring counts whose mean given the past is $N_p\bar w$, $\mathbb E[\widehat Z_M]=Z_M$ for every $N_p\ge1$ and every resampling schedule that depends only on the past, an ESS trigger included. With the exact twist and that initial proposal, $\widehat Z_M=Z_M$ on every realisation, and with an approximate positive twist $\widehat Z_M$ stays unbiased. The logarithm $\log\widehat Z_M$ is biased low by Jensen's inequality, and $\widehat\eta_M$ is a ratio that is biased in general at finite $N_p$. Consistency of the weighted particles is shown for resampling before every step by a multinomial, residual or stratified scheme [145]. It is not shown for systematic resampling on unordered particles, whose offspring counts are not negatively associated, or for an adaptive schedule. No usable a-priori constant for a bias of order $1/N_p$ is available, the controlled-ODE pushforward has no correctness proposition, and no single guarantee composes the SMC bias with head calibration and specificity control.

**Replicates and diagnostics.** Because no a-priori error constant is available, the design runs $R\ge32$ independent replicates from independent seeds and reports their mean, the empirical standard error and a 95 percent percentile interval. The floor of 32 is a setting of the design. When the estimator is biased, a percentile interval over replicates does not certify coverage of the true value. ESS is a diagnostic that reads the weights only [146], and it equals $N_p$ right after resampling even when every particle descends from one ancestor, so the stored ancestor indices are inspected too.

## Maturation and editing {#sec_maturation}

Maturation edits one existing antibody or nanobody, the parent, within a declared mutation budget. The base model has no parent input, no editing mask and no maturation step. The full system adds them by partial noising: a generative model restarted from a noised copy of a sample and run on to the data end returns a variant of that sample, as SDEdit does for images [147]. The restart point lies on the master clock of the flow (⟦SEC:sec_model⟧). Corruption, guidance, solver, hard decoding, context restoration and rejection together form one proposal kernel $K_{\mathrm{edit}}$ (⟦REF:fig_modules⟧, panel d). Published methods steer discrete sequence models with a predictor or classifier [148–150]. The editor here also moves structure, and the design excludes fine-tuning.

**Editing contract.** Three nested masks decide what an edit may touch (⟦SEC:sec_state⟧): $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$ for design-mutable, transported and assembled residues. Rows in $m_{\mathrm{res}}$ outside $e_{\mathrm{res}}$ are fixed context. Rows in $e_{\mathrm{res}}$ outside $d_{\mathrm{res}}$ move in space while their amino-acid identity stays clamped. The frozen encoder supplies the packed parent state $q^{\mathrm{par}}=(x_e^{\mathrm{par}},z_e^{\mathrm{par}})$, the C-alpha positions and 8-number latents of the $n_e$ transported residues. One edit draws

$$
q'\sim K_{\mathrm{edit}}\!\left(\cdot\mid q^{\mathrm{par}},m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}},\mathcal S,c_{\mathrm{gen}},u^*,c_{\mathrm{guide}},\omega\right).
$$

Here $\mathcal S_i$ is the set of amino acids allowed at position $i$, which holds only the parent residue where $d_{\mathrm{res},i}=0$. The symbol $c_{\mathrm{gen}}$ is the antigen and format context, $u^*$ the re-entry point, $c_{\mathrm{guide}}$ the guidance configuration and $\omega$ the noise and decoding seeds. Edits use the context-anchored profile (⟦SEC:sec_state_gauges⟧), so the flow state has $11n_e$ numbers and fixed rows add no dimension, loss or velocity. Positions follow IMGT labels (⟦SEC:sec_immunoglobulin_numbering⟧).

Four format profiles set the masks. `VHH_CDR_EDIT` designs selected VHH CDR positions, transports them with registered seam neighbours and fixes the remaining framework and scaffold, with a VHH scaffold and cysteine table as an additional gate. `FV_CDR_EDIT` does the same for selected VH and VL CDR positions, fixes the frameworks, the chain register and protected interface anchors, and adds the assembled VH/VL pairing and pose as a gate (⟦SEC:sec_immunoglobulin_scaffold⟧). `FRAMEWORK_HUMANIZE` designs listed framework positions, transports them with local geometry neighbours, fixes the parental CDRs, and gates on humanness and retention of the parental binding mode. `LIABILITY_REPAIR` designs the residues of one liability window and gates on liability removal without introduced liabilities.

**Partial corruption on the master clock.** The flow moves a state from noise at master time $u=0$ to data at $u=1$. The schedules $t_x(u)$ and $t_z(u)$ give the share of the data endpoint that coordinates and latents have reached. An edit enters part-way. It picks one re-entry point $u^*\in(0,1)$, draws base noise $(x_e^0,z_e^0)\in\mathbb R^{11n_e}$ and mixes noise and parent on the linear path used in training:

$$
x_{e,u^*}=(1-t_x(u^*))\,x_e^0+t_x(u^*)\,x_e^{\mathrm{par}},\qquad
z_{e,u^*}=(1-t_z(u^*))\,z_e^0+t_z(u^*)\,z_e^{\mathrm{par}}.
$$

A larger $u^*$ keeps more of the parent. One master clock keeps the edit on the sampling curve, while the two schedules still corrupt coordinates and latents to different degrees. With the schedules $t_x(u)=2u-u^2$ and $t_z(u)=u^2$ and $u^*=0.75$, the edit keeps $t_x=0.9375$ of the parent coordinates and $t_z=0.5625$ of the parent latents.

After each solver step the fixed context is written back. This inserts conditioning data and leaves the transported density unchanged. A hard decode then turns the category logits into one amino acid per residue inside $\mathcal S_i$, which restores parent identities outside $d_{\mathrm{res}}$. Atom-mask, bond, chirality, assembly and profile checks decide acceptance. A seam check measures bond geometry, clashes and decoder residuals around every mask boundary, and a mask and profile pair that fails it is disabled.

**Mutation-budget controller.** A user asks for $k$ mutations, but the editor controls $u^*$, so a controller learns the link. For each $u^*$ on a grid it decodes $R$ unguided proposals per calibration parent and averages the number of design positions that differ from the parent:

$$
\widehat k(u^*;L,p)=\frac1R\sum_{r=1}^{R}d_H\!\left(s^{(r)}|_{d_{\mathrm{res}}},s^{\mathrm{par}}|_{d_{\mathrm{res}}}\right).
$$

Here $d_H$ is the Hamming distance, $s^{(r)}$ the $r$-th decoded sequence, $L$ the editable length and $p$ the format profile. For a requested expected budget $k$ the controller interpolates this curve inside the calibration grid where it is monotone. An exact budget is a separate mode that accepts only decodes with $d_H=k$ and reports the rejection rate. If no $u^*$ yields $k$, the controller reports the budget as unavailable, with the realised edit-count distribution. Gate F-M4 tests fidelity on held-out parents, by length and format stratum. It requires an upper confidence limit of the deviation within $\tau(k)=\max\{1,0.2k\}$ mutations in every cell, and monotonicity and invertibility of the curve over each qualified length band. The protocol uses 300 parents per length decile and budgets $k=1$ to 10.

**Guided editing.** Guidance follows the endpoint, metric and trust-region contracts of ⟦SEC:sec_guidance⟧. Affinity change uses the thermodynamic sign $\Delta\Delta G=\Delta G_{\mathrm{variant}}-\Delta G_{\mathrm{parent}}$, so a negative value predicts stronger binding, and the affinity utility is $U_{\mathrm{aff}}=-\widehat{\Delta\Delta G}$. The utility gradient, preconditioned by the decoder-feature metric $G_\phi$, gives the direction $d=G_\phi^{-1}\nabla U_{\mathrm{aff}}$ on the packed $e_{\mathrm{res}}$ axes, with coordinate part $d^x$ and latent part $d^z$. The edit solver adds it to the schedule-scaled base field, with the arguments of the heads left out:

$$
\frac{\mathrm d}{\mathrm du}\begin{bmatrix}x_e\\z_e\end{bmatrix}=
\begin{bmatrix}t_x'(u)\,v_\theta^x\\ t_z'(u)\,v_\theta^z\end{bmatrix}+
\begin{bmatrix}\kappa_x(u)\,I&0\\0&\kappa_z(u)\,I\end{bmatrix}
\begin{bmatrix}d^x\\d^z\end{bmatrix}.
$$

The heads give velocity per unit block time, and the schedule derivatives convert it to master time once. The gains $\kappa_x(u)$ and $\kappa_z(u)$ are stored with the edit profile. The trust cap of ⟦SEC:sec_guidance⟧ limits the metric norm of each guided increment. A property model trained on finished molecules can be unreliable on partly corrupted states. A guidance-depth check therefore compares matched guided and unguided edits on a frozen grid of $u^*$ values for soft-to-hard score agreement, enrichment by an independent ranker, validity and seam failures, pose retention and diversity. A schedule is active only where $u$ clears every check.

**Mutation supply.** The default editor proposes amino-acid changes at $d_{\mathrm{res}}$ positions through the learned latent kernel. Real hypermutation rates depend on neighbouring nucleotides, which the S5F branch supplies when the parent has an observed nucleotide sequence, a species and chain class inside the model scope and a compatible lineage. It uses the 5-mer targeting and substitution models of Yaari et al. [151], whose stated scope is human heavy chains. A change is weighted by how often its site mutates, how often the base becomes the new base, and how much the model prefers the translated result. For nucleotide position $i$ and substitution $b\to b'$,

$$
Q_{\mathrm{S5F}}(i,b\to b')\propto\mu_{\mathrm{mut}}(c_5(i))\,\sigma(b\to b'\mid c_5(i))\,\exp\{\beta_{\mathrm S}\,U(\operatorname{translate}(s_{\mathrm{nt}}^{i\to b'}))\}.
$$

Here $c_5(i)$ is the 5-mer around $i$, $\mu_{\mathrm{mut}}$ the relative mutability of that context, $\sigma$ the substitution probability given it, $s_{\mathrm{nt}}^{i\to b'}$ the nucleotide sequence after the change, $U$ a model utility and $\beta_{\mathrm S}$ its strength. Stop codons, frameshifts, forbidden cysteine changes and protected residues get zero weight. Gate F-M5 admits the branch once motif assets, source scope and a fixed-horizon comparison against uniform targeting are fixed, and targeting is uniform until then.

**Holding the framework and revising it on purpose.** Hard preservation covers chain register, identities outside $d_{\mathrm{res}}$, coordinates outside $e_{\mathrm{res}}$, disulfide topology, required scaffold positions, and atom and chemistry validity. A violation rejects the draw. Soft preservation adds a cost on the distance from the parent in the decoder-feature metric, so a move that barely changes the decoded molecule costs little: $\delta_G(X,X^{\mathrm{par}})=\sqrt{\Delta q^{\top}G_\phi(q^{\mathrm{par}};c_{\mathrm{gen}})\,\Delta q}$ for the change $\Delta q$ of the packed state.

Revising the framework is a separate act. With protein sequence only, IgBLAST returns the nearest translated germline V reference [114], and an edit toward it is named `aa_reference_reversion`. For a candidate reversion set $R$ the editor chooses at most $k_R$ reversions that raise humanness most while pose, affinity and liabilities stay acceptable:

$$
\max_{S\subseteq R,\ |S|\le k_R}U_{\mathrm{human}}(X_S)\quad\text{subject to}\quad
\operatorname{PosePass}(X_S)=1,\ \ \widehat{\Delta\Delta G}(X_S)\le\tau_{\Delta\Delta G},\ \ \operatorname{LiabilityPass}(X_S)=1,
$$

where $X_S$ is the candidate with the reversions in $S$, $U_{\mathrm{human}}$ a humanness score and $\tau_{\Delta\Delta G}$ an affinity-loss limit. Because mutation effects interact, the editor enumerates exactly for small $|R|$, otherwise uses a bounded beam, and evaluates the final subset jointly. Gate F-M6 uses at least 100 held-out parents under one declared affinity assay. It requires a lower parent-cluster-bootstrap limit of 0.05 on the median OASis humanness gain [18], a lower exact-binomial limit of 0.90 on the fraction with non-inferior measured affinity, and no newly introduced structure-confirmed liability.

**Liability-aware editing.** Every hard-decoded proposal is scanned by the liability channel (⟦SEC:sec_liability⟧). Motifs inherited from the parent stay apart from motifs the edit adds:

$$
\mathcal L_{\mathrm{new}}(X',X^{\mathrm{par}})=\mathcal L(X')\setminus\mathcal L(X^{\mathrm{par}}),
$$

where $\mathcal L(X)$ is the set of liability motifs in $X$. A sequence motif only nominates a site for a structural check, because motif matching over-predicts. In 37 therapeutic antibodies it gave false-positive rates of 0.31 for aspartate and 0.41 for asparagine sites, against 0.02 and 0.04 for a structure-based classifier [16]. Structure-confirmed liabilities drive rejection. Gate F-M7 takes 500 accepted variants and requires a one-sided binomial upper limit of at most 0.02 on the fraction that introduce a structure-confirmed CDR liability. It reports its rejection yield, so rejecting every variant cannot pass. Generic polyspecificity is measured again after every round, for example with a sequence-based nanobody predictor [106]. Pair-specific off-targets use their own panel (⟦SEC:sec_judging⟧).

**Rounds and acceptance.** Rounds, mutation budgets, guidance schedules and judge budgets are fixed before the evaluation that decides release. Gate F-MAT compares matured candidates with the parent and a declared baseline on seven co-primary endpoints, with the parent as statistical unit. They cover affinity change, pose and epitope retention, off-target margin, polyspecificity response, budget fidelity, liability and scaffold compliance, and diversity. AbBiBench supplies affinity-ranking tasks once its data, licence and splits are admitted [152]. ⟦SEC:sec_evaluation⟧ places these gates in the evaluation design.

## Judging and specificity {#sec_judging}

The judging layer of the full system has two parts. The complex judge proposes and ranks antibody-antigen poses, which is a question of geometry. The specificity instrument measures cross-reactivity against a named panel of other proteins. Panel e of ⟦REF:fig_modules⟧ draws both. The co-folding models and physics programs named below are published systems that the design calls as external tools. Their outputs sit in separate fields, and no field is converted into another.

**Input and output.** The judge reads a candidate, a protein antigen record, a declared epitope and an antigen-state profile. It returns an ensemble of proposed complexes, one selected pose and the registration of that pose against the epitope. The profiles cover a VHH or a paired Fv against one protein state, several registered antigen conformers with one report per state, and a peptide antigen. An antigen residue is identified by six items: structure checksum, model, chain, author residue number, insertion code and a normalised index. A chain letter and an integer are insufficient, because a revised structure or an insertion code can move the atoms that a number points to. The epitope uses the same identifier. A judge version binds the weights, the template cut-off, the alignment databases, the sampling settings, the seed algorithm and the numerical precision. The native complex of a test case is excluded from the antibody templates.

**Seed ensembles and clusters.** For candidate $i$ and a roster of $S$ registered seeds, the co-folder returns poses $x_{ij}$, $j=1,\dots,S$. The number $S$ is fixed for a profile, and a different $S$ needs a new calibration. Seed replicates measure the variability of the algorithm for one pair. They carry no information on binding, which needs independent candidates with measured endpoints. In the benchmark reviewed in the Introduction, more samples per target improved structure and left the separation of cognate from shuffled pairs unchanged [46] (⟦SEC:sec_intro_evaluation⟧), so the design spends compute on seeds and negative controls. The comparator is $S=15$, and qualification selects the smallest fixed $S$ that meets the registered pose margin at matched compute.

Poses are clustered by interface RMSD after antigen alignment, with the algorithm, cut-off, linkage, atom mask and handling of missing residues fixed in advance. Write $C_{i1},\dots,C_{im}$ for the clusters of candidate $i$. The largest cluster $C_{ic_i^\ast}$ is selected, with ties broken by the best reranker score and then the smallest seed index. The pose is a seed majority when $|C_{ic_i^\ast}|>S/2$. Otherwise the pose is called multimodal, and the largest cluster supplies a descriptive representative that no downstream gate treats as a majority.

**Reranking.** A reranker $r_\eta$ picks a pose inside the selected cluster. It trains on reference complexes, where each sampled pose has a geometric label $Y$ such as DockQ, a continuous score from 0 to 1 that combines the fraction of native contacts with two RMSD terms [153]. Training pairs $(u,v)$ come from one target and satisfy $Y_u>Y_v$. The loss rewards a higher score for the better pose of every pair:

$$
\mathcal L_{\mathrm{rank}}=-\sum_t\sum_{(u,v)\in\mathcal O_t}w_{uv}\log\sigma\big(r_\eta(x_u)-r_\eta(x_v)\big).
$$

Here $t$ runs over targets, $\mathcal O_t$ is the set of ordered pose pairs of target $t$, $w_{uv}$ is a pair weight and $\sigma$ is the logistic function. The reranker learns the order of seeds for one antibody-antigen pair. Ordering different candidates by binding is a separate task that needs assayed candidates under one protocol. The emitted pose score is a frozen monotone readout of the reranker and the ensemble features, with a model-specific scale. Search quality (does the ensemble hold a good pose) and ranking quality (does the rule pick it) are reported separately, because benchmarks show a gap between them. The internal confidence of a co-folder often fails to identify the best sampled model, and the reported success on recent antibody and VHH complexes is low [45, 101] (⟦SEC:sec_intro_evaluation⟧).

**Epitope registration and state margin.** Registration reuses $P_E$, $R_E$ and EpiF1 of ⟦SEC:sec_conditioning⟧, computed on the selected pose. They describe placement against a declared patch. With a native complex the report adds interface and ligand RMSD, the fraction of native contacts and DockQ. For antigen conformers the judge runs the same seeds on each and reports a state margin, the pose score on the intended state minus the best score on any other state. A margin describes geometry. Selectivity between states needs assays on both.

**Admission error and yield.** A pose gate admits some candidates, and an external endpoint later succeeds or fails for each. Let $A_i=1$ when candidate $i$ passes the gate, $Y_i=1$ when the registered endpoint succeeds and $B_i=1-Y_i$. Over $n$ candidates the report gives the bad-admission incidence, the admission yield, the bad share among admitted candidates and the good yield:

$$
\widehat{\mathrm{BAI}}=\frac1n\sum_iA_iB_i,\quad
\widehat y_{\mathrm{admit}}=\frac1n\sum_iA_i,\quad
\widehat\pi_{\mathrm{bad}\mid\mathrm{admit}}=\frac{\sum_iA_iB_i}{\sum_iA_i},\quad
\widehat y_{\mathrm{good}}=\frac1n\sum_iA_iY_i .
$$

The third quantity is undefined when nothing is admitted. The four are reported together, because the incidence alone reaches zero for a gate that admits nothing. The cohort is an untouched set from a frozen generator, steering policy, triage rule and judge profile, and the endpoint $Y_i$ is an assay outcome. Acceptance limits for each judge component are listed in Supplementary Section S3.

**Co-folders and physics tools.** The judge draws on three published co-folders. AlphaFold 3 predicts the joint structure of proteins, nucleic acids, small molecules and ions with a diffusion-based network [40]. Boltz-2 is a structure and affinity model with open weights, and its affinity head is described for small-molecule binders, so the judge uses it for geometry only [43]. Chai-1 predicts complexes with or without sequence alignments [42]. Boltz-2 is the primary co-folder and Chai-1 adds a second model family. Antibody chains enter with empty alignments and the antigen reads a precomputed alignment. Each invocation draws one diffusion sample with 3 recycling steps and 200 sampling steps. Co-folders from different families are not independent judges, because their training sets overlap, so the design measures their dependence.

Physics tools run as a cascade on a shortlist, and each tier has an admitting rule and its own endpoint type (⟦REF:tab_210_cascade⟧). Short molecular dynamics with OpenMM [154] tests whether the pose is retained. MM-GBSA gives a protocol-bound end-state energy rank [155], and Flex ddG ranks mutations from a backrub ensemble in Rosetta [156]. Well-tempered metadynamics [157] gives a one-dimensional free-energy profile along the interface distance, which is read as a rank and is not a binding free energy. None of the four outputs enters a field for pose, pair binding or affinity. With $S$ seeds over $M$ survivors the campaign needs $S\cdot M$ co-fold inferences, and a pre-triage by the complex head of Interface-JEPA (⟦SEC:sec_conditioning⟧) could reduce this number.

| Tier | Settings | Admitting rule |
|---|---|---|
| Co-fold ensemble | 15 seeds | Every survivor |
| Reranked shortlist | Ensemble poses ranked by the reranker | Top decile of reranker score and cross-tool ipTM agreement within 0.15 |
| Short MD | 5 ns at 300 K, 4 fs step, first 1 ns discarded | At least 20 interface heavy atoms |
| MM-GBSA | Protocol-bound end-state energy rank | Mean interface RMSD below 3.0 Å and upper bound of the Theil-Sen slope at most 0.25 Å per ns |
| Flex ddG | Backrub ensemble | MM-GBSA rank in the top third and a mutation question from the maturation loop |
| Metadynamics | 50 ns, well-tempered | Top 8 by rank |

::: {custom-style="Table Caption"}
⟦TAB:tab_210_cascade⟧ Tiers of the physics cascade. Distances are in angstrom and times in nanoseconds. The slope bound is a one-sided 95% moving-block bootstrap bound.
:::

### The signed panel and pair-specific losses {#sec_judging_panel}

**Panel.** Specificity is relative to a panel, and the instrument reports risk for a named panel only. For a candidate $X$ with intended antigen $A^{+}$, the signed panel is $\Pi=\Pi_{\mathrm{req}}\,\dot\cup\,\Pi_{\mathrm{forbid}}$, the disjoint union of required members, which the binder should bind (for example orthologs of the pharmacology species), and forbidden members, which it should not bind (for example human paralogs). The panel is built from the campaign and the target and never from the candidate. Its inputs are the indication, route, species, target family, reference proteome, tissue-exposure rules, isoform policy and available structures. The campaign profile sets the tiers: for systemic use the forbidden tiers hold accessible human paralogs and membrane, extracellular and secreted self proteins, and for a reagent antibody they hold proteins of the sample matrix and common homologs. Each member records its sign and tier with the rationale, its identifier, release, isoform and sequence checksum, the source of its structure, its exposure class, the rule that builds its surface patch, its reference mass $\nu_k^{\mathrm{panel}}$ and, when it is sampled, its sampling probability $q_k$. Linear peptides, folded proteins and computed surface patches test different interaction modes and keep different tier labels. A peptide-negative result holds for the linear tier only.

**Readouts.** Three readouts are kept apart. The pair-binding probability $o_{\mathrm{pair}}(X,\pi)$ belongs to a candidate and one named panel member. The pose score belongs to a proposed pair and measures geometric plausibility. The generic polyspecificity $o_{\mathrm{PSR}}(X)$ belongs to the candidate alone: it is the response to a polyspecificity reagent, a detergent-solubilised insect-cell membrane preparation in the nanobody assay [14, 106]. It flags broadly sticky candidates and cannot say whether a given paralog is bound. Co-folder confidence does not estimate a pair-binding probability. In the nanobody benchmark reviewed in the Introduction, ipTM separated cognate from shuffled pairs only weakly [46] (⟦SEC:sec_intro_evaluation⟧). An admissible pair oracle therefore consumes both $X$ and $\pi$, predicts a named binding endpoint and is calibrated on held-out pair labels.

**Losses.** Let $p_k=o_{\mathrm{pair}}(X,\pi_k)\in[0,1]$ be a calibrated pair-binding probability under one assay family. The forbidden-hit mass is the weight of forbidden members predicted to bind above a threshold $\lambda_f$. The required-miss mass is the weight of required members predicted to bind at or below a threshold $\lambda_r$:

$$
\ell_f(X)=\sum_{k\in\Pi_{\mathrm{forbid}}}w_k^{f}\,\mathbb 1[p_k>\lambda_f],\qquad
\ell_r(X)=\sum_{k\in\Pi_{\mathrm{req}}}w_k^{r}\,\mathbb 1[p_k\le\lambda_r].
$$

The weights are non-negative and sum to one within each sign, and $\mathbb 1[\cdot]$ is 1 when its condition holds and 0 otherwise. The hit mass falls as $\lambda_f$ rises and the miss mass rises with $\lambda_r$, so the thresholds are separate. The two numbers keep off-target binding apart from missing intended breadth. When members are sampled with probability $q_k$ to stand for a reference measure with masses $\nu_k^{\mathrm{panel}}$, each carries the importance ratio $\nu_k^{\mathrm{panel}}/q_k$, and the estimate is the ratio-weighted mean of the indicators. Support ($q_k>0$ wherever $\nu_k^{\mathrm{panel}}>0$) is checked first. The report lists the normalised weights $\tilde w_k$ and the effective panel size $K_{\mathrm{eff}}=1/\sum_k\tilde w_k^{2}$, which falls from the number of members towards 1 as one member takes all the weight. Uncertainty comes from repeated, independently seeded panel draws and from resampling candidates, stored apart.

**Coverage.** Every panel risk is reported with the number of members per tier, the reference mass covered (defined only for a finite, normalised member frame) and the fraction of sequence clusters represented. It adds the fraction of members with compatible structural inputs, the fraction with a pair-specific assay or calibrated oracle, the reference mass whose exposure class is unresolved, and $K_{\mathrm{eff}}$.

**Oracles and delivered sets.** Pose, pair-binding and generic polyspecificity oracles stay in separate fields. Two oracles are combined only when they measure the same endpoint under compatible conditions and a declared measurement model defines the combination. Agreement of two oracles is a diagnostic, since both can agree while ranking the measured outcomes in reverse. A combined risk summary counts as panel risk only after its frozen form has been checked against held-out, construct-matched measured outcomes. 

Candidates chosen for a portfolio form a delivered set, which differs from the off-target panel. Epitope competition between binders is stored as a directed graph, and each edge records whether one binder blocks, displaces or sandwiches another under the protocol of the assay. Competition is not transitive. Antibodies at adjacent or slightly overlapping epitopes can displace one another [12], so $A$ may compete with $B$ and $B$ with $C$ while $A$ and $C$ do not compete. Epitope bins are therefore a derived view under a named rule, either identical blocking fingerprints or complete-linkage clustering at a fixed cut height. ⟦SEC:sec_selection⟧ describes the selection.

### Thresholds and conformal risk control {#sec_judging_thresholds}

**Populations.** The three populations $P_{\mathrm{hist}}$, $P_{\mathrm{cal}}$ and $P_{\mathrm{gen}}$ are those of ⟦SEC:sec_jepa_heads⟧. Oracles train on $P_{\mathrm{hist}}$. The calibration population $P_{\mathrm{cal}}$ is divided into a map-fitting subset and a risk-calibration subset. The score-calibration map is fitted on the map-fitting subset and then frozen, and thresholds are chosen on the risk-calibration subset, which is exchangeable with the candidates it serves. A map fitted on the same candidates would make the losses depend on one another and void the exchangeability that the guarantee below needs. The cohort $P_{\mathrm{gen}}$ comes from one frozen generator, guide, selector, panel profile and assay protocol, and it measures risk after the shift to generated designs. It keeps every selected candidate, including failures of synthesis, expression or assay, because removal by outcome would change the quantity measured. The deployment gap is the empirical risk on $P_{\mathrm{gen}}$ minus that on the risk-calibration subset at the chosen threshold, reported with a cluster-bootstrap interval.

**Two-threshold grid.** Thresholds are first chosen on the risk-calibration subset from finite grids. The grids, the ceilings $\alpha_f$ and $\alpha_r$, a cluster bootstrap and a tie rule are fixed before calibration. A pair of thresholds is acceptable when the bootstrap upper endpoints of both mean losses lie at or below their ceilings. If none is, panel export is blocked. This rule carries no coverage guarantee, because the two losses move in opposite directions. The reference configuration therefore uses one alarm threshold on the whole panel, since a false-alarm rate of 10 percent per pair would raise an alarm on 88 percent of designs against 20 independent negatives if the alarms are independent.

**Conformal risk control.** A guarantee needs a different construction. Conformal risk control picks a threshold $\widehat\lambda$ from $n$ risk-calibration examples so that the expected loss on a new example is at most $\alpha$ [158]. The loss is $L_i(\lambda)=\mathbb 1[X_i\in\widehat{\mathcal D}_\lambda]\,B_i$, with the failure indicator $B_i=1-Y_i$: candidate $i$ is called designable at threshold $\lambda$ and later found bad. The theorem needs four conditions. The loss is right-continuous in $\lambda$, which an admission rule $s(X)>\lambda$ with a strict inequality secures. It is non-increasing in $\lambda$. It is at most $B_L$, with some $\lambda_{\max}$ at which it is at most $\alpha$. And the $n+1$ losses are exchangeable. The threshold is

$$
\widehat\lambda=\inf\Big\{\lambda:\ \widehat R_n(\lambda)\le\alpha-\frac{B_L-\alpha}{n}\Big\},\qquad
\widehat R_n(\lambda)=\frac1n\sum_{i=1}^{n}L_i(\lambda),
$$

If the feasible set is empty, set $\widehat\lambda=\lambda_{\max}$, where $\lambda_{\max}$ admits no candidate; otherwise use the displayed infimum. Then $\mathbb E[L_{n+1}(\widehat\lambda)]\le\alpha$. For $B_L=1$ and $\alpha=0.10$ the empirical inequality can be feasible only when $n\ge9$. Independently tuned thresholds do not define the required nested scalar family. A fixed scalar score, such as the minimum of two scores oriented so that larger values favour admission, defines nested sets through $s(X)>\lambda$. Supplementary Section S1 gives the proof and the fallback rule (Theorem 5.6).

**Limits of the guarantee.** Two limits remain for a valid path. First, the guarantee controls the marginal rate of candidates that are called and bad. The share of bad candidates among those selected can differ from it by an arbitrary factor. A guarantee on that share needs Learn then Test [159] or conformal selection [160]. 

Second, a prospective campaign is a shifted population. Let $Q$ be the campaign distribution and $W$ a bound on the density ratio $\mathrm dQ/\mathrm dP$. The threshold chosen on the risk-calibration subset then has risk at most $\min(W\alpha,B_L)$ under $Q$. The bound is uninformative once $W\ge B_L/\alpha$, which is 10 at $B_L=1$ and $\alpha=0.10$. Weights for the design procedure can restore control in a weighted version of the rule, if they can be computed and the rule that labels a candidate bad is unchanged [105, 158]. The second condition can fail when the antigen changes, because a candidate is bad by its binding to the deployment antigen.

## Liability, immunogenicity and glycan channels {#sec_liability}

The full system evaluates three typed channels on the final assembled construct: chemical-liability flags, a predicted presentation load on major histocompatibility complex class II (MHC-II), and glycan-occlusion scenarios. A sequence screen nominates sites, and a structural or measured endpoint decides what a campaign does with them. No channel output is a claim about stability, immunogenicity or binding, which would need a matched assay. Guidance (⟦SEC:sec_guidance⟧) and maturation (⟦SEC:sec_maturation⟧) read the scores. Panel e of ⟦REF:fig_modules⟧ marks the three channels beside the judging lanes.

**Scanned sequence.** The scanned sequence is the product as it would be made: VH and VL domains or the VHH, linkers, tags, junctions, cleavage remnants, any Fc sequence, and every arm of a multispecific assembly. An isolated variable domain would miss peptides and motifs that form across a junction, so every window that crosses a component boundary is labelled.

**Chemical liabilities.** A sequence motif only nominates a site. Let $s_1\ldots s_L$ be the final sequence and $r$ a liability family. A deterministic scanner returns $m_r(i;s)\in\{0,1\}$ for the window anchored at position $i$, with value 1 when a susceptible context is present. A structural hotspot model returns $h_{\psi,r}(i;X,\kappa)\in[0,1]$, where $X$ is the hard-decoded structure and $\kappa$ holds the conditions: pH, temperature, buffer, stress duration, redox state and construct format. The structural liability score sums the product over positions:

$$
L_r(X;\kappa)=\sum_{i=1}^{L} m_r(i;s)\,h_{\psi,r}(i;X,\kappa).
$$

The hotspot term estimates whether the structure around a motif resembles that of known hotspots. A score is interpretable only under the conditions and calibration cohort of $h_{\psi,r}$. An exposed Asn in an NG window with $h_{\psi,r}=0.8$ is therefore ranked for confirmation ahead of a buried one with $h_{\psi,r}=0.1$ (illustrative values). Structure-aware evidence exists for Asn deamidation and Asp isomerisation. In a large uniform set of antibody variable-domain residues, degradation hotspots measured by mass spectrometry were characterised by conformational flexibility, the size of the following residue and secondary-structure parameters. A CDR predictor was derived from them [16]. Other families (Met and Trp oxidation, N-terminal cyclisation, fragmentation) give sequence flags only. A site keeps the label of a sequence motif or a structural estimate until a site-resolved forced-degradation assay on the product, with binding retention after stress, replaces it.

The scanner also reports every N-X-S/T sequon (X is any residue except Pro) in the binder. Its occupancy is unknown until a glycopeptide mass-spectrometry measurement on the same construct and host exists, and no occupancy probability is computed. Surface charge patches at a declared pH are developability descriptors, and a gate may use one only after calibration against a named assay. Steering uses a smooth expectation of each motif indicator, whereas admission uses the hard-decoded sequence.

**Predicted MHC-II presentation load.** The load summarises predicted peptide presentation by a declared panel of human leukocyte antigen (HLA) class-II molecules. It serves as a sequence-level design penalty and as an input to immunogenicity assessment. It does not measure an anti-drug antibody response, and an industry commentary names the missing correlation between predicted T-cell epitope content and clinical anti-drug antibody outcome as a limit of such tools [110]. Humanness is a separate field.

The final sequence $s$ is cut into overlapping windows of $L_p=15$ residues, so the window set is $\mathcal W_{15}(s)=\{s_{i:i+14}:i=1,\ldots,|s|-14\}$. NetMHCIIpan-4.0 supports variable peptide lengths and defaults to 15-mers for FASTA input, and it reports the binding core it identifies [19]. The design pins one release (4.3k), and every threshold names that release. The 4.3 update adds inverted peptide binders and covers HLA-DR, DP and DQ [161]. Strong-binder and weak-binder labels are release defaults with no clinical meaning: version 4.0 uses ranks below 2 and 10 percent [19], and the 4.3k service lists 1 and 5 percent.

The panel $H$ lists complete molecule identifiers, with alpha and beta chains for HLA-DP and HLA-DQ. The weight $\pi_h$ of molecule $h$ comes with its source population, frequency data and normalisation. Let $r_{wh}$ be the tool rank of window $w$ for molecule $h$, $\varphi$ a monotone transform of it oriented so that larger values mean more burden, and $\omega_{\mathrm{region}}(w)$ the weight of the region that contains $w$. The load averages the burdens of each window with the panel weights, scales them by region weight and sums over windows:

$$
L_{\mathrm{MHCII}}(s;H)=\sum_{w\in\mathcal W_{L_p}(s)}\omega_{\mathrm{region}}(w)\sum_{h\in H}\pi_h\,\varphi(r_{wh}).
$$

A weight vector is a population weight when it has a population source and a design weight otherwise. Region weights separate CDR, framework, constant-region, linker, tag and junction windows, and a window that crosses two components takes the junction weight. Burdens 0.7 and 0.2 on two molecules weighted 0.6 and 0.4 give $0.6(0.7)+0.4(0.2)=0.50$ for one 15-mer before its region weight. The adapter also counts the deduplicated physical core and HLA events that the pinned release labels strong. A change in this load supports a lower predicted core load and nothing more.

**Glycan occlusion.** Antigen glycans are mobile and can shield large parts of a protein surface. GlycoSHIELD grafts sampled glycan conformers onto a static structure in minutes, and its authors apply it to N-cadherin, coronavirus spike proteins and gamma-aminobutyric acid receptors [13]. Let $\mathcal H=\{h_1,\ldots,h_M\}$ be a finite set of glycosylation scenarios for antigen $A$. Each fixes the protein conformer, occupied sites, site-specific glycoforms, conformer-library version and sampling seed. For epitope residue $j$, the accessibility in scenario $h$ is the fraction of $N_h$ sampled conformers that leave the residue reachable to a probe:

$$
\sigma_j^{(h)}=\frac1{N_h}\sum_{n=1}^{N_h}\mathbb 1[\text{probe reaches residue }j\text{ in conformer }(h,n)].
$$

Because $N_h$ is finite, every value carries Monte Carlo uncertainty. Scenarios stay unweighted until independent occupancy and glycoform evidence supplies weights. The envelope of residue $j$ runs from the minimum $\underline\sigma_j$ to the maximum $\overline\sigma_j$ over scenarios. For an epitope $E$ with residue weights $a_j$, the aggregate is $S_E^{(h)}=\sum_{j\in E}a_j\sigma_j^{(h)}\big/\sum_{j\in E}a_j$, with lower envelope $\underline S_E=\min_h S_E^{(h)}$. Required residues $E_{\mathrm{req}}$ also receive $\underline\sigma_{\mathrm{req}}=\min_{h,\,j\in E_{\mathrm{req}}}\sigma_j^{(h)}$, which is not applicable for an empty set. The channel sends central accessibility, envelope width, sampling uncertainty and a support mask to antigen conditioning (⟦SEC:sec_conditioning⟧).

Floors for $\underline S_E$ and $\underline\sigma_{\mathrm{req}}$ are set before evaluation. An epitope is accessible when its lower envelope clears both floors and occluded when its upper envelope lies below a floor. It is unresolved when the envelope or the Monte Carlo interval crosses a floor, and out of scope when the site, glycoform, chemistry or antigen class lacks library support. These states describe accessibility in the registered ensemble and make no statement on measured binding.

The scenario set covers glycosylation of the antigen only. A candidate that carries a binder sequon is therefore unresolved for glycan effects, because its contact scenarios omit binder glycoforms. A variable-domain glycan can raise or lower affinity depending on its position [111] and adds chemical heterogeneity [112]. Admission needs a sequon-free sequence, a qualified aglycosylated format, or measured occupancy with matched binding data. The admission predicate of ⟦SEC:sec_immunoglobulin⟧ already rejects sequons inside the CDRs.

**Order of evaluation.** The hard-decoded candidate passes six steps in a fixed order. The first is validity of sequence, atoms and disulfides (⟦SEC:sec_immunoglobulin⟧). The next three are the chemical motif and structure-context label with binder sequons, the MHC-II presentation load of the final construct, and glycan occlusion of the antigen epitope. The fifth is the pose, pair-binding, affinity and panel-risk endpoints (⟦SEC:sec_judging⟧), and the last is experimental confirmation where the campaign profile specifies one. A missing required input leaves the result unavailable, and an interval that crosses a decision floor leaves it unresolved. Each channel acts on steering or admission only after a pre-specified comparison of channel-active against channel-inactive designs under the same conditioning, seeds and step budget (Supplementary Section S3). The liability comparison tests the structural proxy and measures no degradation.

**Developability predictors.** Developability is treated as a vector of axes, and a missing axis stays missing: it is filled with neither zero nor a mean. The axes come from published predictors: AbNatiV for VHH nativeness [162], NanoMelt [163] and TEMPRO [164] for the apparent melting temperature $T_m$, BioPhi with OASis for humanness [18], the sequence-liability scanner above, and the MHC-II load. Disagreement between the two $T_m$ predictors is descriptive. Each predictor returns, for every registered metric, a value, units, an interval and a flag that states whether it is calibrated. A registry fixes the orientation of each metric (higher is better, lower is better or two-sided), its units and its valid range, and a value outside the range is an error. A predictor whose output is unavailable gives no admission decision.

Intervals follow an empirical rule on a named held-out set of natural antibodies. For a predictor $\hat f$ with residuals $\hat f(x_i)-y_i$ on $n$ held-out items, the lower endpoint for a higher-is-better metric is the prediction minus the residual order statistic of rank $\lceil (n+1)(1-\alpha)\rceil$, with $\alpha=0.10$. A lower-is-better metric uses the mirrored rule. The rank exists only if it does not exceed $n$, which at this $\alpha$ needs $n\ge 9$. Otherwise the predictor is flagged as uncalibrated, and a percentile filter serves as an engineering screen. These intervals apply to the stated reference population, and application to generated designs requires calibration on that population. A coverage statement needs a procedure whose assumptions hold for the population, such as conformal risk control [158].

Five metrics use clinical-stage reference bands. Raybould and colleagues modelled 242 clinical-stage therapeutics and derived guidelines for five metrics [15]. An amber flag marks the extremes of that distribution and a red flag a value not seen in it (⟦REF:tab_211_bands⟧). Percentiles from one assay, buffer and format are not universal limits, and a VHH has no light chain, so charge symmetry does not apply to it.

| Metric (orientation) | Amber | Red |
|---|---|---|
| Total CDR length (two-sided) | 54 to 60 | above 60 |
| Surface hydrophobicity patches, `psh` (two-sided) | 83.84 to 100.71 and 156.20 to 173.85 | below 83.84 or above 173.85 |
| Positive-charge patches, `ppc` (lower is better) | 1.25 to 3.16 | above 3.16 |
| Negative-charge patches, `pnc` (lower is better) | 1.84 to 3.50 | above 3.50 |
| Fv charge symmetry, `sfvcsp` (higher is better) | $-20.40$ to $-6.30$ | below $-20.40$ |

::: {custom-style="Table Caption"}
⟦TAB:tab_211_bands⟧ Reference bands of the Therapeutic Antibody Profiler for five metrics, derived from 242 clinical-stage therapeutics [15]. Total CDR length is in residues, and the patch metrics and charge symmetry are in the units of the profiler.
:::

A framework residue rule becomes a hard constraint only inside a hashed scaffold profile backed by a primary experiment (⟦SEC:sec_immunoglobulin_scaffold⟧). Without an executable checker no universal residue set is substituted.

## Decisions under ambiguity and portfolio selection {#sec_selection}

The selection layer reads scored candidates and returns a set of exactly $N$ designs, or no set when none is feasible or the search budget ends. It first combines the scores of several plausible models into one cautious utility, then chooses the set. ⟦REF:fig_modules⟧ is a schematic of the six modules of the full system. Panels a and b show antigen conditioning and Interface-JEPA (⟦SEC:sec_conditioning⟧), panel c guidance and sequential Monte Carlo (⟦SEC:sec_guidance⟧), panel d maturation (⟦SEC:sec_maturation⟧) and panel e judging with the specificity panel (⟦SEC:sec_judging⟧). Panel f shows this layer: worlds give a utility, gated candidates enter an integer programme, and the solver returns a set or a refusal.

::: {custom-style="Figure Holder"}
![](out/fig_modules.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_modules⟧ **Six modules of the full system extend a base-model generator; the figure is a schematic.** **a,** Antigen and requested epitope enter a residue encoder, giving a soft contact plan and epitope chemistry. A gate passes both to the generator, so no global antigen embedding reaches it. **b,** Interface-JEPA predicts the latent of the masked target. The target encoder is a moving average of the online encoder, without gradient. Four heads read the online encoder's representation. **c,** A guided step estimates the clean endpoint at master time $u$, takes the utility gradient, applies a metric and MGDA with a trust-radius cap, and weights particles. **d,** Maturation corrupts a parent to $u^*$, solves to the data end, restores context, and accepts or rejects. **e,** Poses are clustered and reranked; thumbnails are schematic poses, not predicted complexes. A signed panel feeds an oracle with losses $\ell_r$ and $\ell_f$. **f,** Gated candidates enter an integer programme that returns a set or a typed refusal. Dashed outline, full system; solid, base model; grey, inputs and outputs. JEPA, joint embedding predictive architecture; MGDA, multiple-gradient descent algorithm.
:::
**Model ambiguity.** Calibrated predictors can disagree, and a design that ranks first under one checkpoint can rank tenth under another. The layer therefore scores each design in every one of a declared set of plausible worlds and aggregates the scores with caution. Let $\Omega=\{1,\dots,M\}$ index the worlds. A world is one surrogate checkpoint, assay mapping, panel perturbation or antigen-family scenario. World $j$ has a reference weight $\pi_j>0$, with $\sum_j\pi_j=1$. For candidate $X$ and antigen $A$, a registered transform puts the raw score of world $j$ on one dimensionless scale, the utility $U_j(X,A)$, where larger is better. The entropic pessimistic utility lets poor worlds count for more. It multiplies each reference weight by $e^{-\eta U_j}$, which grows as the utility falls, sums, and maps the result back to the utility scale:

$$
U_{\mathrm{ent}}(X,A)=-\frac1\eta\log\Big(\sum_{j=1}^{M}\pi_j\,e^{-\eta U_j(X,A)}\Big),\qquad \eta>0.
$$

The risk aversion $\eta$ is dimensionless. As $\eta\to0$ the value tends to the reference-weighted mean $\sum_j\pi_jU_j$, and as $\eta$ grows it tends to $\min_jU_j$. An identity gives the meaning. Let $\nu$ be any weights over the worlds, and let $\operatorname{KL}(\nu\mid\pi)=\sum_j\nu_j\log(\nu_j/\pi_j)$ be the Kullback-Leibler divergence (KL) from the reference weights. Then

$$
U_{\mathrm{ent}}=\min_{\nu}\Big\{\sum_j\nu_jU_j+\tfrac1\eta\operatorname{KL}(\nu\mid\pi)\Big\},\qquad \nu^\star_j=\frac{\pi_je^{-\eta U_j}}{\sum_k\pi_ke^{-\eta U_k}}.
$$

An adversary shifts weight towards the poor worlds and pays a KL price, scaled by $1/\eta$, for leaving the reference. The minimiser is $\nu^\star$, and the identity follows from $\operatorname{KL}(\nu\mid\nu^\star)\ge0$ (Supplementary Section S1). To check the identity by hand, take $\pi=(0.5,0.5)$, $U=(0.9,0.3)$ and $\eta=2$. Then $U_{\mathrm{ent}}\approx0.515$ and $\nu^\star\approx(0.231,0.769)$, against a plain mean of 0.6.

A hard KL ball caps how far the adversary may move: $U_{\mathrm{KL\text{-}ball}}(\delta)=\min\{\sum_j\nu_jU_j:\operatorname{KL}(\nu\mid\pi)\le\delta\}$. For $\delta>0$ the point $\nu=\pi$ is strictly feasible, and convex duality gives

$$
U_{\mathrm{KL\text{-}ball}}(\delta)=\sup_{\lambda_{\mathrm{DRO}}\ge0}\Big[-\lambda_{\mathrm{DRO}}\log\sum_j\pi_je^{-U_j/\lambda_{\mathrm{DRO}}}-\lambda_{\mathrm{DRO}}\,\delta\Big].
$$

The entropic form fixes $\lambda_{\mathrm{DRO}}=1/\eta$. The ball chooses $\lambda_{\mathrm{DRO}}$ and adds the radius term, so $\eta$ and $\delta$ describe different families. Both forms reweight only the listed worlds, so a plausible world missing from the list stays out. The Wasserstein set moves probability mass between nearby world descriptions. For a nominal law $\widehat P$ on a declared world space, a ground cost $c_W$ and a radius $\rho_W$, $U_{\mathrm W}=\inf\{\mathbb E_Q[U]:W_{c_W}(Q,\widehat P)\le\rho_W\}$. The ground cost decides which shifts count as near. The duality that makes the set tractable needs $U$ to be lower semicontinuous, with integrability and growth conditions, and a finite reformulation needs more structure [165]. Guidance (⟦SEC:sec_guidance⟧) uses the entropic utility, and the Wasserstein value is evaluated offline. Every campaign stores the world membership, the utility transforms, the reference weights and a leave-one-world-out sensitivity.

### Fixed-size portfolio {#sec_selection_portfolio}

**Coverage objective.** A campaign carries a fixed number of designs forward. The layer fixes an integer $N$ before any candidate score is read, then chooses the best set of that size. The $N$ highest scores can be near copies that share one epitope, and one poor epitope would then lose the whole set. Let $\mathcal V$ be a finite candidate pool. A target specification $\mathcal T=\{(A_j,E_j,w_j)\}_{j=1}^{n_T}$ lists antigens $A_j$, epitopes $E_j$ and weights $w_j\ge0$. Let $p_j(X)\in[0,1]$ be the binding-utility input of candidate $X$ for target $j$, obtained from the utilities above by a registered map. The coverage of a set $\mathcal B\subseteq\mathcal V$ is

$$
F_{\mathrm{cov}}(\mathcal B)=\sum_{j=1}^{n_T}w_j\log\Big(1+\sum_{X\in\mathcal B}p_j(X)\Big).
$$

For each target, the inputs of all chosen designs are added, one is added to the sum, and the logarithm is weighted. The logarithm flattens, so a design aimed at a target that is already covered adds little. Write $S_j(\mathcal B)=\sum_{X\in\mathcal B}p_j(X)$. Adding $X$ raises the coverage by $\sum_jw_j\log\big(1+p_j(X)/(1+S_j(\mathcal B))\big)$, which cannot grow when $\mathcal B$ grows. Hence $F_{\mathrm{cov}}$ is monotone and submodular by direct calculation. As a check of diminishing returns, take two targets of weight 1 and $p(A)=(0.8,0.1)$, $p(B)=(0.2,0.7)$. Candidate $B$ alone adds 0.713, and added to $\{A\}$ it adds $1.281-0.683=0.598$.

**Selection problem.** The selection solves

$$
\max_{\mathcal B\subseteq\mathcal V}F_{\mathrm{cov}}(\mathcal B)\quad\text{subject to}\quad |\mathcal B|=N,\ \ R_{\mathrm{self}}(\mathcal B)\le r_{\max},\ \ \sum_{i<k}\operatorname{collision}(X_i,X_k)\le c_{\max},\ \ \mathcal B\in\mathcal F_{\mathrm{format}}.
$$

$R_{\mathrm{self}}$ is a set-level self-risk. The collision sum counts each unordered pair once. The family $\mathcal F_{\mathrm{format}}$ holds the chain-pairing, valency, linker and assembly rules of the chosen format (⟦SEC:sec_immunoglobulin⟧). Every member also passes the per-candidate gates $\ell_f(X)\le\alpha_f$ and $\ell_r(X)\le\alpha_r$ on the forbidden-hit and required-miss masses (⟦SEC:sec_judging⟧). The reference configuration uses one alarm threshold, because the coverage guarantee of conformal risk control holds for a scalar nested family of thresholds and a grid over two thresholds carries none [158]. A candidate with a missing evaluation is never counted as cleared. The reference configuration sets $N=5$, $c_{\max}=2$ and $R_{\mathrm{self}}\equiv0$, and counts a collision when two designs lie in one CDR-H3 cluster at 80 percent identity. For $N=5$ this allows at most two designs per cluster.

**Integer programme.** Each candidate $i$ gets a binary variable $z_i$, with $z_i=1$ when it is chosen. The reference configuration has one target, so $F_{\mathrm{cov}}$ is an increasing function of $\sum_iz_ip(X_i)$. The programme maximises that sum subject to $\sum_iz_i=N$, at most two chosen designs per CDR-H3 cluster, and $z_i=0$ for any candidate that fails a gate. HiGHS [166] solves it through the `milp` routine of SciPy [167], with a time limit of 60 s, a relative gap of $10^{-4}$ and a pool limit of 1,000 candidates. With several targets, the concave logarithm enters through tangent lines: each target gets an auxiliary variable bounded above by tangents of $\log(1+s)$ at fixed points. Tangents lie above the curve, so the solver bound stays an upper bound on the exact objective, and the incumbent is re-scored exactly. Greedy forward selection reaches at least $1-(1-1/N)^N$ of the optimum under a size constraint alone, which is 0.672 at $N=5$ and tends to 0.632 as $N$ grows [168]. No such factor is claimed once self-risk, collision and format constraints apply, and the solver supplies a proved bound instead.

**Outcomes.** The solver returns one of four outcomes, and each is a statement about proof. It returns an incumbent set whose upper bound is proved equal to it, or an incumbent set with a proved upper bound and the relative gap. It returns no set when a solver certificate or presolve proves that no feasible set of size $N$ exists, or when the budget ends with neither an incumbent nor a proof. A heuristic that finds no feasible set therefore cannot report infeasibility. The report of a returned set lists the committed $N$, the realised coverage, every constraint value and, for each member, the removal contribution $\Delta_X^{\mathrm{remove}}=F_{\mathrm{cov}}(\mathcal B)-F_{\mathrm{cov}}(\mathcal B\setminus\{X\})$, with members in canonical identifier order. An empty acceptable threshold grid upstream blocks panel export before selection (⟦SEC:sec_judging⟧).

**Scope of the guarantees.** The entropic identity, the dual of the KL ball and the submodularity of $F_{\mathrm{cov}}$ are proved (Supplementary Section S1). No guarantee covers a greedy rule under the added constraints. The Wasserstein duality holds for a given utility only after its conditions are checked. The marginal control of false-designable calls is a rate over candidates, and the share of failing designs among the $N$ chosen ones can differ from it by an arbitrary factor. These guarantees do not compose into an end-to-end rate.

## Evaluation design {#sec_evaluation}

The evaluation design fixes, before any outcome is read, how the data are split, how the system is compared with published work, how evidence is counted and which claims the evidence can carry. ⟦REF:fig_evidence⟧ shows it in six panels. Panel a draws the leakage axes, b the temporal holdout against published cut-offs, c the items that a comparison must name, d the six validation levels, e the fixed-horizon record and f the claim boundary. The base model generates no structure, so its logged quantities describe the course of training and do not measure the quality of a design.

::: {custom-style="Figure Holder"}
![](out/fig_evidence.png){width=16.00cm}
:::

::: {custom-style="Image Caption"}
⟦FIG:fig_evidence⟧ **The evaluation design controls leakage, names the protocol of every comparison and limits the claim.** **a,** Records linked on any of four axes (A1 to A4, thresholds in the key) form one component; a component goes wholly to training, calibration or test (schematic). **b,** Dates of published panels against the temporal holdout from $T^{*}$. A dot is one date, a bar a deposit window, the arrow an open start. **c,** Five items named beside a published number, for the source and this work. The panels are not matched. **d,** Six validation levels; solid outlines mark checks of the base model, dashed outlines additional evaluation categories specified for the full system. **e,** Eight fields of a fixed-horizon record; example: 18 failures in 200 domains give a point estimate of 0.09 and a one-sided 95% exact upper bound of 0.131 (Beta quantile 0.95, parameters 19 and 182), above the ceiling of 0.10, so the gate fails. **f,** Proxies may rank or quarantine candidates; assay-family claims are not made. CDR-H3, third heavy-chain complementarity-determining region; MHC-II, major histocompatibility complex class II; TM-score, template-modelling score.
:::
### Reporting for the base model {#sec_eval_cycle1}

The training script prints one line on rank 0 after every tenth successful update. The line holds the loss summed over the updates since the previous line, the terms of that loss, the global gradient norm and the mean wall time per update. In the autoencoder stage the terms are the masked coordinate error over present atoms, in nm², the masked residue cross-entropy and the latent penalty, which is 0.01 times the masked mean square of the latent. In the denoiser stage the terms are the coordinate flow loss, in nm², and the latent flow loss. Each is the masked sum of squared residuals divided by the number of present residues and the block width, 3 for coordinates and 8 for the latent. Component means are taken over the successful updates of each logging window.

Shards store coordinates in ångströms. After centring, the code multiplies them by 0.1, so that the networks, the noise and the coordinate losses work in nanometres. The autoencoder reconstruction is reported as a root-mean-square error per coordinate in ångströms. The script averages the coordinate term over the successful updates of each window and converts the mean to a length:

$$
\mathrm{RMSE}_{\text{Å}}=10\sqrt{\mathrm{MSE}_{\mathrm{nm}^2}} .
$$

The square root turns a squared error into a length, and the factor 10 turns nanometres into ångströms. A mean squared error of 0.01 nm² gives 1 Å. The result is an error per coordinate, and the root-mean-square distance over atoms is $\sqrt{3}$ times larger. The mean squared error is averaged over the window before the root is taken, and roots of single complexes are not averaged. The mean runs over all present atoms, including the C-alpha atoms, which the decoder receives as input. Because 1 nm² equals 100 Å², the coordinate term is 100 times smaller than in ångström units for the same structure, and its weight against the cross-entropy depends on the unit.

The minimum population squared-error loss is the expected conditional variance of the target velocity given the noisy state and times [55]; this term can be zero. Logged losses fluctuate because noise and times are sampled, so each value is a Monte Carlo estimate and the curve is read over windows.

### Comparison with published numbers {#sec_eval_published}

Other systems enter only as published numbers, cited as reported. The design runs no competitor and loads no competitor weight. Published numbers of BoltzGen, for example, can be cited as reported [83].

A published number belongs to one panel, one cut-off, one judge and one success rule, and these differ between papers. ⟦REF:tab_213_panels⟧ lists the panels of four published works. ⟦REF:fig_evidence⟧b sets their dates against $T^\ast$ = 2025-01-01, the temporal cut-off of this study (⟦SEC:sec_data_leakage⟧). A number measured on one of these panels cannot be moved to another. A published panel older than $T^\ast$ is held out of Omniverso training only through the benchmark rule of ⟦SEC:sec_data_qc⟧.

| Source | Panel | Date rule |
|---|---|---|
| Fromm et al. [45] | 110 antibody-antigen complexes | Training cut-off of 30 September 2021, shared by all tested methods |
| FoldBench [102] | 172 antibody-antigen pairs | Entries deposited after 13 January 2023 and before 1 November 2024 |
| SNAC-DB benchmark [101] | Public entries | Entries deposited up to 31 March 2025 |
| Origin-1 [88] | Ten targets, fewer than 100 designs per target | Training on entries released before 1 January 2024 |

::: {custom-style="Table Caption"}
⟦TAB:tab_213_panels⟧ Panels of published works that the design cites: panel size (complexes, pairs or targets) and calendar date rule, as reported by the sources.
:::

Every comparison reports five items beside the published number, once for the source and once for Omniverso. The target set gives the targets, their number and how they were chosen. The cut-off date gives the deposit date after which a test complex counts as unseen, and the training cut-off of each model. The designs per target give the number generated and the number tested or scored. The judge model gives the model that scored the designs, its version and its training cut-off. The success definition gives the metric, its threshold and its unit, and whether it is a computational score or an assay result. A difference in any item is stated next to the comparison. A published number whose protocol cannot be read from its source is not compared.

The base model generates no design, so only size and budget can sit side by side. The denoiser has 153,102,091 parameters, against about 159 M for the published reference denoiser [71]. That model saw about 374 M training samples, computed from the step counts and batch sizes in its tables (⟦REF:tab_103_compute⟧). The training budget of the base model follows the rule of ⟦SEC:sec_training⟧. Size and budget say nothing about accuracy.

The panels are not matched, so a comparison cannot establish equal accuracy or a competitive win, and the report makes no paired claim of superiority or non-inferiority. Sampling noise adds a second limit. With 30 targets, the normal-approximation 95% margin near a 50% hit rate is about 18 percentage points, and 200 independent units give about 7 points. A gap on targets that are not shared does not identify a cause. A comparison sentence takes one form: "System S reports a rate of r on its own panel of m targets. The panels are not matched to those of this study."

### Splits and statistical rules for the full system {#sec_eval_later}

**Splits.** Leakage control uses the four axes of ⟦SEC:sec_data_leakage⟧ (A1 to A4, thresholds set by the design). Records linked on any axis form one component, and a component goes wholly to training, calibration or test (⟦REF:fig_evidence⟧a). Records deposited on or after $T^\ast$ leave training with their component (⟦SEC:sec_data_leakage⟧). Three populations keep roles apart. Historical data fit models. Held-out calibration objects set thresholds. Outputs created after the generator, the selector and the compute policy are frozen are the only population on which a claim about the generator is read. Further routes of leakage are shared interface geometry [99], overlap with the pretraining corpus of a judge [100] and group-level links such as lineages and assay plates [122]. A claim that a model has not memorised its answer therefore needs a prospective cohort collected after the model is frozen, as blinded challenges with experimental readouts provide for antibodies [96].

**Fixed-horizon record.** Every gate fixes its evidence record before an outcome is read. The record names the target population and sampling rule, the independent unit, the committed number of units, the statistic, the interval procedure, the error level, the threshold with its failure direction and the multiplicity rule (⟦REF:fig_evidence⟧e):

$$
\mathcal E_k=(\mathcal P_k,\mathcal U_k,n_k,T_k,I_k,\alpha_k,\tau_k,\mathcal M_{\mathrm{mult},k}).
$$

The statistic is computed once, at the committed $n_k$. Early looks and stopping are not allowed, and sequential methods form a separate research interface with other error rules [169]. A floor reads a lower bound and a ceiling reads an upper bound.

A worked example shows why the bound decides and the point estimate does not. A gate commits 200 independent domains and a ceiling of 0.10 on a failure rate. If 18 domains fail, the point estimate is 0.09. The one-sided 95% exact upper bound is the 0.95 quantile of a beta distribution with parameters 19 and 182:

$$
\widehat R_{200}=\frac{18}{200}=0.09,\qquad \operatorname{Beta}^{-1}(0.95;\,19,\,182)\approx 0.131 .
$$

The bound lies above the ceiling, so the gate fails. The registry of the full system lists 53 gates. Each carries one of four dispositions. A required gate withholds its capability when it fails. A feature-conditional gate removes its feature. A diagnostic gate is reported and cannot admit anything. A not-applicable gate is a checked absence. Supplementary Section S3 lists the gates.

**Sample size.** Take a rate with baseline 0.80 and a one-sided exact binomial test at level 0.05. With 200 independent Bernoulli units, the test has 80% power at a true success rate of approximately 0.726, a drop of 7.4 points. Smaller departures from 0.80 have lower power. Failure to reject does not establish equivalence or adequate performance. With 1,000 units, a decrease of approximately 3.3 percentage points gives 80% power, and with 2,400 units a decrease of approximately 2.1 points does. The record marks an arm whose power at the effect of interest is below 80% as underpowered.

**Endpoint statistics.** Two yields per antigen score the top-ranked designs of an arm. For antigen $i$, arm $m$ and design rank $k\le 5$, let $a_{ikm}=1$ if the design passes every frozen on-target criterion and 0 otherwise, and let a missing design score 0. Let $h_{ikm}=1$ if any member of the off-target panel exceeds the frozen alarm threshold or its evaluation is incomplete. The on-target yield of the top five and the yield that also clears the panel are:

$$
Y^{\mathrm{on}}_{im}=\frac15\sum_{k=1}^{5}a_{ikm},\qquad
Y^{\mathrm{clean}}_{im}=\frac15\sum_{k=1}^{5}a_{ikm}\,(1-h_{ikm}).
$$

The second yield is a computational surrogate and measures no specificity. For the full arm and a comparator, let $\Delta^{\mathrm{on}}$ and $\Delta^{\mathrm{clean}}$ be the means over antigens of the paired differences, and let $L(\cdot)$ be the lower one-sided bound. The acceptance bar is $L(\Delta^{\mathrm{on}})>-0.10$ and $L(\Delta^{\mathrm{clean}})>0$, both required. The margin lets the full arm lose half a passing design per portfolio of five on average, in return for a panel-clean selection.

The bound has level 97.5% on a final panel and 90% on a go or no-go panel, with Holm adjustment across comparisons. A yield takes only six values, so the bound inverts a conservative test, with a bootstrap-t interval as a check. Coverage is simulated on at least 100,000 data sets per scenario before a protocol is frozen.

Panel size sets the power. With a standard deviation of 0.25 for the paired difference and 25 antigens, the standard error is 0.05. Under a normal approximation, a true gain of 0.10 in the clean yield passes its bound 52% of the time and a gain of 0.15 passes 85% of the time. Any new panel needs its own calculation. The comparators in these tests are the own arms of the ablations below, and other groups enter through published numbers only.

### Hypotheses, ablations and validation levels {#sec_eval_hypotheses}

**Hypotheses.** Six hypotheses give the programme its questions (⟦REF:tab_213_hyp⟧). Each names an estimand, a population and split, a comparator, metrics, a refuting condition, a compute tier and a promotion gate. H5 requires assay-family data.

| Id | Question | Comparator | Refuting condition |
|---|---|---|---|
| H1 | Does the candidate depend on the true antigen? | Framework-only baseline; ungated antigen embedding. Controls: antigen ablation, shuffle, same-antigen epitope swap | A control has a non-positive lower bound, or the framework-only baseline matches the full conditioner on contact quality |
| H2 | Do predicted contact probabilities match observed contacts? | Direct antigen embedding without a contact plan | Calibration slope or error outside the registered limits on a primary split |
| H3 | Does sequence diversity rise without loss of specificity? | Reference decoder, contact-first arm, discrete-sequence arm | Diversity rises while antigen dependence or pose margins fail |
| H4 | Does frame transport add value over C-alpha plus latent transport? | Partially latent flow at matched candidate count and GPU-hours | No lower-bound gain on pose metrics, or a memory or runtime penalty beyond the hardware profile |
| H5 | Do proxy gates track assay outcomes? | Proxy-only triage against an assay-confirmed endpoint | Proxy success with assay failure above the registered ceiling, or a denominator changed after outcomes |
| H6 | Does quality transfer from VHH to paired Fv? | VHH profile, paired-Fv extension | Paired Fv gains on one proxy by breaking pairing, humanness or polyreactivity gates |

::: {custom-style="Table Caption"}
⟦TAB:tab_213_hyp⟧ Hypotheses H1 to H6 with their comparators and refuting conditions.
:::

**Ablations.** Six axes isolate one cause each, and a missing separation on an axis has a stated meaning, so that no arm is read as a general result.

- *Antigen channel:* true antigen, ablation, shuffle and same-antigen epitope swap. A missing gain means that target conditioning is unavailable.
- *Framework shortcut:* full framework, framework dropout and framework only. A missing gain means that antigen evidence is too weak for admission.
- *Contact object:* none, predicted plan, transport-refined plan and contact first. A missing gain means that a miscalibrated plan cannot drive chemistry.
- *Decoder:* continuous latent, discrete sequence and paired Fv. A decoder-specific gain does not transfer across formats.
- *Geometry:* partially latent flow and frame flow. A geometry gain must beat its cost and numerical risk.
- *Evidence mode:* fixed horizon and sequential preview. A preview cannot serve as release evidence.

A failed hypothesis is reported with the split on which it failed and is not averaged into a larger result.

**Validation levels.** A capability enters the manifest of the full system only through evidence at the level that matches its claim (⟦REF:fig_evidence⟧d). Six levels are used. At the algebra level, shapes, units, masks, signs and limiting cases are checked by derivations and numerical fixtures. At the component level, one module is checked against its declared contract on cluster-disjoint examples with named gates. At the interface level, cross-module fixtures check that producer and consumer agree on type, scale, mask and provenance. At the system level, a fixed campaign is replayed end to end under one configuration. At the external level, the frozen system is tested on registered benchmark populations of independent complexes, panels or assay units. At the experimental level, selected candidates are tested against measured biological endpoints under predeclared laboratory protocols.

For the base-model code the specified checks lie at the algebra level (shapes, masks, units and parameter counts) and at parts of the interface and system levels (shard reader and resume). Two outcome classes are defined. A computational nomination has passed every active computational gate and carries no experimental statement. An experimental release needs a laboratory evidence package.

**Claim boundary.** The boundary holds at every level (⟦REF:fig_evidence⟧f). Results are computational. A pose score, contact calibration, humanness score, predicted MHC-II rank and generic polyreactivity prediction may rank or quarantine candidates inside their endpoint scope. Binding, affinity, specificity, immunogenicity, aggregation and developability remain assay-family claims, and this manuscript makes none of them for a designed molecule or for the model.

## Computing, software and availability {#sec_compute}

**Hardware and software.** The training configuration uses one node with two NVIDIA A100 cards of 40 GB each, with one process per card and data-parallel gradient sums [128]. The code is written in Python 3.11 with PyTorch 2.11 built for CUDA 12.8 [170] and NumPy [171]. The number of updates follows from the measured update time (⟦SEC:sec_training⟧).

**Code.** The base-model code is supplied as an archive with the Supplementary Information; Supplementary Section S4 describes its contents and use. The archive holds the training code: the autoencoder, the denoiser, the flow path and losses, the shard reader, the precision policy, the update loop, checkpoints and run records. It also holds three configurations, the scripts that launch a run and the unit tests that run on a CPU. Support code retrieves and cleans PDB entries and performs temporal, duplicate-identity and structural-fingerprint checks. The four-axis split protocol is specified in ⟦SEC:sec_data_leakage⟧. Numerical checks cover the statements of Supplementary Section S1. The archive contains no trained weight, no structure data and no code of other systems. The code is licensed under AGPL-3.0 (⟦SEC:sec_scope⟧).

**Data.** The base model reads public protein structures. The sources and their licence classes are given in ⟦SEC:sec_data_sources⟧. No dataset is redistributed with this paper. The unit tests use synthetic complexes that a seeded function generates, so that they need no download.

**Weights.** No trained weights accompany this paper. A weight set is released only if the licences of all its training sources allow it (⟦SEC:sec_scope⟧).

**Determinism.** Every random draw starts from a SHA-256 hash of the run identifier together with a role label. The initial weights and the global generators use the label for the model, the noise generator of each rank uses the rank, and the batch of update $u$ uses the update index. The run identifier and the update cursor alone therefore fix the length bucket and the draws of an update, and the data order is fixed. Both ranks draw the same indices and take separate slices. A resumed run restores the random state of each rank from the checkpoint, and a skipped update restores the state it started from, so the retry draws the same noise. The seed fixes sample selection and random-number streams. The code does not enable deterministic GPU kernels, and nondeterministic GPU operations can produce differences between repeated training runs. Integer outputs such as shard hashes, manifests, sample order and bucket choice are exact.

### Scope, ethics and licence {#sec_scope}

**Scope.** The work is computational, and no wet-lab experiment is reported. Predictions of the full system would remain predictions until an experiment tests them. A comparison with another group uses its published numbers, names the differences in protocol and states that the panels are not matched.

**Dual use and biosafety.** A tool that designs binders can be misused, as can any generative model for biochemistry. A drug-discovery model proposed toxic molecules once its objective was inverted [172]. AI-redesigned variants of proteins of concern evaded the screens of nucleic acid synthesis providers until those screens were patched [173]. Synthesis is therefore the control point, and one proposal keeps synthesis records in repositories that are queried only in emergencies [174]. The study takes three positions. The base model contains no component that conditions on a target or emits an antibody sequence. The manuscript prints no designed sequence, and no sequence is released; the only data in the code package are synthetic complexes. Any later release of an antigen-conditioned generator would first need a review of misuse and a screen of requested targets against curated lists of controlled pathogen accessions. These positions reduce risk and do not amount to a safety claim.

**Licences and data.** The code package is licensed under the GNU Affero General Public License, version 3 (AGPL-3.0). Its section 13 requires that a modified version offered to users over a network make its source available. The licence covers code and grants nothing on weights or data. Third-party libraries keep their own licences, and the main ones are named in ⟦SEC:sec_compute⟧. Third-party papers are cited and not reproduced. The licence of trained weights follows the licences of the training data (⟦SEC:sec_data_sources⟧). The base model reads public protein structures only and no personal, clinical or patient data, and each downloaded file is stored with its SHA-256 digest (⟦SEC:sec_data_shards⟧).

# Results {#sec_results}

# Discussion {#sec_discussion}

# Conclusions {#sec_conclusions}

::: {custom-style="Heading Unnumbered"}
Declarations
:::

**Author contributions.** D.K. is the sole author and carried out the conception, design, code and writing of the work.

**Competing interests.** [To be provided by the author.]

**Funding.** [To be provided by the author.]

**Data and code availability.** The training code, its tests, the configuration files and the container definition are supplied as Supplementary Information and described in Supplementary Section S4. The code is licensed under the GNU Affero General Public License, version 3. No dataset is released with this manuscript. The public sources and their licences are listed in Section ⟦SEC:sec_data⟧ and Supplementary Section S2, and each is available from its provider.

**Use of language models.** [To be provided by the author in line with the journal policy.]

**Artwork.** The schematic pictures of antigens and antibody variable domains in ⟦REF:fig_system⟧ and ⟦REF:fig_modules⟧ and in Supplementary Figure S4 were created with BioRender (BioRender.com). They are schematic and do not show measured or predicted structures.

**Acknowledgements.** [To be provided by the author.]

**Author affiliation.** Danil Kotelnikov, Institute of Biomedical Chemistry (IBMC), Moscow.


::: {custom-style="Heading Unnumbered"}
References
:::

::: {custom-style="Reference Entry"}
[1] Norman RA, Ambrosetti F, Bonvin AMJJ, Colwell LJ, Kelm S, Kumar S, et al. Computational approaches to therapeutic antibody design: established methods and emerging trends. Briefings in Bioinformatics. 2020;21:1549–1567. doi:10.1093/bib/bbz095
:::

::: {custom-style="Reference Entry"}
[2] Lefranc MP, Lefranc G. IMGT® and 30 Years of Immunoinformatics Insight in Antibody V and C Domain Structure and Function. Antibodies. 2019;8:29. doi:10.3390/antib8020029
:::

::: {custom-style="Reference Entry"}
[3] Sela-Culang I, Kunik V, Ofran Y. The Structural Basis of Antibody-Antigen Recognition. Frontiers in Immunology. 2013;4:302. doi:10.3389/fimmu.2013.00302
:::

::: {custom-style="Reference Entry"}
[4] Hamers-Casterman C, Atarhouch T, Muyldermans S, Robinson G, Hammers C, Songa EB, et al. Naturally occurring antibodies devoid of light chains. Nature. 1993;363:446–448. doi:10.1038/363446a0
:::

::: {custom-style="Reference Entry"}
[5] Muyldermans S. Nanobodies: Natural Single-Domain Antibodies. Annual Review of Biochemistry. 2013;82:775–797. doi:10.1146/annurev-biochem-063011-092449
:::

::: {custom-style="Reference Entry"}
[6] Jovčevska I, Muyldermans S. The Therapeutic Potential of Nanobodies. BioDrugs. 2020;34(1):11–26. doi:10.1007/s40259-019-00392-z
:::

::: {custom-style="Reference Entry"}
[7] Mitchell LS, Colwell LJ. Comparative analysis of nanobody sequence and structure data. Proteins: Structure, Function, and Bioinformatics. 2018;86:697–706. doi:10.1002/prot.25497
:::

::: {custom-style="Reference Entry"}
[8] Gordon GL, Capel HL, Guloglu B, Richardson E, Stafford RL, Deane CM. A comparison of the binding sites of antibodies and single-domain antibodies. Frontiers in Immunology. 2023;14:1231623. doi:10.3389/fimmu.2023.1231623
:::

::: {custom-style="Reference Entry"}
[9] Lefranc MP, Pommié C, Ruiz M, Giudicelli V, Foulquier E, Truong L, et al. IMGT unique numbering for immunoglobulin and T cell receptor variable domains and Ig superfamily V-like domains. Developmental & Comparative Immunology. 2003;27(1):55–77. doi:10.1016/s0145-305x(02)00039-3
:::

::: {custom-style="Reference Entry"}
[10] Dunbar J, Deane CM. ANARCI: antigen receptor numbering and receptor classification. Bioinformatics. 2016;32(2):298–300. doi:10.1093/bioinformatics/btv552
:::

::: {custom-style="Reference Entry"}
[11] Ahmad ZA, Yeap SK, Ali AM, Ho WY, Alitheen NBM, Hamid M. scFv Antibody: Principles and Clinical Application. Clinical and Developmental Immunology. 2012;2012:980250. doi:10.1155/2012/980250
:::

::: {custom-style="Reference Entry"}
[12] Abdiche YN, Yeung AY, Ni I, Stone D, Miles A, Morishige W, et al. Antibodies Targeting Closely Adjacent or Minimally Overlapping Epitopes Can Displace One Another. PLOS ONE. 2017;12(1):e0169535. doi:10.1371/journal.pone.0169535
:::

::: {custom-style="Reference Entry"}
[13] Tsai YX, Chang NE, Reuter K, Chang HT, Yang TJ, von Bülow S, et al. Rapid simulation of glycoprotein structures by grafting and steric exclusion of glycan conformer libraries. Cell. 2024;187(5):1296–1311.e26. doi:10.1016/j.cell.2024.01.034
:::

::: {custom-style="Reference Entry"}
[14] Xu Y, Roach W, Sun T, Jain T, Prinz B, Yu T-Y, et al. Addressing polyspecificity of antibodies selected from an in vitro yeast presentation system: a FACS-based, high-throughput selection and analytical tool. Protein Engineering Design and Selection. 2013;26:663–670. doi:10.1093/protein/gzt047
:::

::: {custom-style="Reference Entry"}
[15] Raybould MIJ, Marks C, Krawczyk K, Taddese B, Nowak J, Lewis AP, et al. Five computational developability guidelines for therapeutic antibody profiling. Proceedings of the National Academy of Sciences. 2019;116(10):4025–4030. doi:10.1073/pnas.1810576116
:::

::: {custom-style="Reference Entry"}
[16] Sydow JF, Lipsmeier F, Larraillet V, Hilger M, Mautz B, Mølhøj M, et al. Structure-Based Prediction of Asparagine and Aspartate Degradation Sites in Antibody Variable Regions. PLoS ONE. 2014;9(6):e100736. doi:10.1371/journal.pone.0100736
:::

::: {custom-style="Reference Entry"}
[17] van de Bovenkamp FS, Derksen NIL, Ooijevaar-de Heer P, van Schie KA, Kruithof S, Berkowska MA, et al. Adaptive antibody diversification through N-linked glycosylation of the immunoglobulin variable region. Proceedings of the National Academy of Sciences. 2018;115(8):1901–1906. doi:10.1073/pnas.1711720115
:::

::: {custom-style="Reference Entry"}
[18] Prihoda D, Maamary J, Waight A, Juan V, Fayadat-Dilman L, Svozil D, et al. BioPhi: A platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning. mAbs. 2022;14(1):2020203. doi:10.1080/19420862.2021.2020203
:::

::: {custom-style="Reference Entry"}
[19] Reynisson B, Alvarez B, Paul S, Peters B, Nielsen M. NetMHCpan-4.1 and NetMHCIIpan-4.0: improved predictions of MHC antigen presentation by concurrent motif deconvolution and integration of MS MHC eluted ligand data. Nucleic Acids Research. 2020;48(W1):W449–W454. doi:10.1093/nar/gkaa379
:::

::: {custom-style="Reference Entry"}
[20] Bradbury ARM, Sidhu S, Dübel S, McCafferty J. Beyond natural antibodies: the power of in vitro display technologies. Nature Biotechnology. 2011;29:245–254. doi:10.1038/nbt.1791
:::

::: {custom-style="Reference Entry"}
[21] Olsen TH, Boyles F, Deane CM. Observed Antibody Space: A diverse database of cleaned, annotated, and translated unpaired and paired antibody sequences. Protein Science. 2022;31(1):141–146. doi:10.1002/pro.4205
:::

::: {custom-style="Reference Entry"}
[22] Dunbar J, Krawczyk K, Leem J, Baker T, Fuchs A, Georges G, et al. SAbDab: the structural antibody database. Nucleic Acids Research. 2014;42(D1):D1140–D1146. doi:10.1093/nar/gkt1043
:::

::: {custom-style="Reference Entry"}
[23] Capel HL, Vavourakis O, Williams BH, Taylor CR, Deane CM. SAbDab2: The structural antibody database in the age of machine learning. bioRxiv. 2026. doi:10.64898/2026.06.16.732554
:::

::: {custom-style="Reference Entry"}
[24] Brenke R, Hall DR, Chuang GY, Comeau SR, Bohnuud T, Beglov D, et al. Application of asymmetric statistical potentials to antibody–protein docking. Bioinformatics. 2012;28:2608–2614. doi:10.1093/bioinformatics/bts493
:::

::: {custom-style="Reference Entry"}
[25] Ambrosetti F, Jiménez-García B, Roel-Touris J, Bonvin AMJJ. Modeling Antibody-Antigen Complexes by Information-Driven Docking. Structure. 2020;28:119–129.e2. doi:10.1016/j.str.2019.10.011
:::

::: {custom-style="Reference Entry"}
[26] Sircar A, Gray JJ. SnugDock: Paratope Structural Optimization during Antibody-Antigen Docking Compensates for Errors in Antibody Homology Models. PLoS Computational Biology. 2010;6:e1000644. doi:10.1371/journal.pcbi.1000644
:::

::: {custom-style="Reference Entry"}
[27] Lippow SM, Wittrup KD, Tidor B. Computational design of antibody-affinity improvement beyond in vivo maturation. Nature Biotechnology. 2007;25:1171–1176. doi:10.1038/nbt1336
:::

::: {custom-style="Reference Entry"}
[28] Adolf-Bryfogle J, Kalyuzhniy O, Kubitz M, Weitzner BD, Hu X, Adachi Y, et al. RosettaAntibodyDesign (RAbD): A general framework for computational antibody design. PLOS Computational Biology. 2018;14:e1006112. doi:10.1371/journal.pcbi.1006112
:::

::: {custom-style="Reference Entry"}
[29] Ruffolo JA, Gray JJ, Sulam J. Deciphering antibody affinity maturation with language models and weakly supervised learning. arXiv:2112.07782. 2021.
:::

::: {custom-style="Reference Entry"}
[30] Shuai RW, Ruffolo JA, Gray JJ. IgLM: Infilling language modeling for antibody sequence design. Cell Systems. 2023;14:979–989.e4. doi:10.1016/j.cels.2023.10.001
:::

::: {custom-style="Reference Entry"}
[31] Olsen TH, Moal IH, Deane CM. AbLang: an antibody language model for completing antibody sequences. Bioinformatics Advances. 2022;2(1):vbac046. doi:10.1093/bioadv/vbac046
:::

::: {custom-style="Reference Entry"}
[32] Hie BL, Shanker VR, Xu D, Bruun TUJ, Weidenbacher PA, Tang S, et al. Efficient evolution of human antibodies from general protein language models. Nature Biotechnology. 2024;42:275–283. doi:10.1038/s41587-023-01763-2
:::

::: {custom-style="Reference Entry"}
[33] Olsen TH, Moal IH, Deane CM. Addressing the antibody germline bias and its effect on language models for improved antibody design. Bioinformatics. 2024;40:btae618. doi:10.1093/bioinformatics/btae618
:::

::: {custom-style="Reference Entry"}
[34] Ruffolo JA, Sulam J, Gray JJ. Antibody structure prediction using interpretable deep learning. Patterns. 2022;3:100406. doi:10.1016/j.patter.2021.100406
:::

::: {custom-style="Reference Entry"}
[35] Ruffolo JA, Chu LS, Mahajan SP, Gray JJ. Fast, accurate antibody structure prediction from deep learning on massive set of natural antibodies. Nature Communications. 2023;14:2389. doi:10.1038/s41467-023-38063-x
:::

::: {custom-style="Reference Entry"}
[36] Abanades B, Wong WK, Boyles F, Georges G, Bujotzek A, Deane CM. ImmuneBuilder: Deep-Learning models for predicting the structures of immune proteins. Communications Biology. 2023;6:575. doi:10.1038/s42003-023-04927-7
:::

::: {custom-style="Reference Entry"}
[37] Jumper J, Evans R, Pritzel A, Green T, Figurnov M, Ronneberger O, et al. Highly accurate protein structure prediction with AlphaFold. Nature. 2021;596:583–589. doi:10.1038/s41586-021-03819-2
:::

::: {custom-style="Reference Entry"}
[38] Evans R, O’Neill M, Pritzel A, Antropova N, Senior A, Green T, et al. Protein complex prediction with AlphaFold-Multimer. bioRxiv. 2021. doi:10.1101/2021.10.04.463034
:::

::: {custom-style="Reference Entry"}
[39] Yin R, Feng BY, Varshney A, Pierce BG. Benchmarking AlphaFold for protein complex modeling reveals accuracy determinants. Protein Science. 2022;31:e4379. doi:10.1002/pro.4379
:::

::: {custom-style="Reference Entry"}
[40] Abramson J, Adler J, Dunger J, Evans R, Green T, Pritzel A, et al. Accurate structure prediction of biomolecular interactions with AlphaFold 3. Nature. 2024;630(8016):493–500. doi:10.1038/s41586-024-07487-w
:::

::: {custom-style="Reference Entry"}
[41] Wohlwend J, Corso G, Passaro S, Getz N, Reveiz M, Leidal K, et al. Boltz-1 Democratizing Biomolecular Interaction Modeling. bioRxiv. 2024. doi:10.1101/2024.11.19.624167
:::

::: {custom-style="Reference Entry"}
[42] Chai Discovery, Boitreaud J, Dent J, McPartlon M, Meier J, Reis V, et al. Chai-1: Decoding the molecular interactions of life. bioRxiv. 2024. doi:10.1101/2024.10.10.615955
:::

::: {custom-style="Reference Entry"}
[43] Passaro S, Corso G, Wohlwend J, Reveiz M, Thaler S, Somnath VR, et al. Boltz-2: Towards Accurate and Efficient Binding Affinity Prediction. bioRxiv. 2025. doi:10.1101/2025.06.14.659707
:::

::: {custom-style="Reference Entry"}
[44] Hitawala FN, Gray JJ. What does AlphaFold3 learn about antibody and nanobody docking, and what remains unsolved? mAbs. 2025;17:2545601. doi:10.1080/19420862.2025.2545601
:::

::: {custom-style="Reference Entry"}
[45] Fromm S, Ludaic M, Elofsson A. Evaluating deep learning based structure prediction methods on antibody–antigen complexes. Bioinformatics. 2026;42(4):btag136. doi:10.1093/bioinformatics/btag136
:::

::: {custom-style="Reference Entry"}
[46] Smorodina E, Ali M, Kropivšek Brumat K, Salicari L, Miklavc S, Kappassov A, et al. Structural Plausibility Without Binding Specificity: Limits of AI-Based Antibody-Antigen Structure Prediction Confidence Scores. bioRxiv. 2026. doi:10.64898/2026.03.02.709004
:::

::: {custom-style="Reference Entry"}
[47] Dauparas J, Anishchenko I, Bennett N, Bai H, Ragotte RJ, Milles LF, et al. Robust deep learning–based protein sequence design using ProteinMPNN. Science. 2022;378:49–56. doi:10.1126/science.add2187
:::

::: {custom-style="Reference Entry"}
[48] Hsu C, Verkuil R, Liu J, Lin Z, Hie B, Sercu T, et al. Learning inverse folding from millions of predicted structures. bioRxiv. 2022. doi:10.1101/2022.04.10.487779
:::

::: {custom-style="Reference Entry"}
[49] Høie MH, Hummer AM, Olsen TH, Aguilar-Sanjuan B, Nielsen M, Deane CM. AntiFold: improved structure-based antibody design using inverse folding. Bioinformatics Advances. 2025;5:vbae202. doi:10.1093/bioadv/vbae202
:::

::: {custom-style="Reference Entry"}
[50] Kotelnikov DD, Tatarinova KS, Zhdanov DD. NanoDeNovo: De Novo Design of Anti-Poliovirus I Sabin Strain Nanobodies by Semi-Automated Computational Pipeline. International Journal of Molecular Sciences. 2025;26(19):9262. doi:10.3390/ijms26199262
:::

::: {custom-style="Reference Entry"}
[51] Ho J, Jain A, Abbeel P. Denoising Diffusion Probabilistic Models. arXiv:2006.11239. 2020.
:::

::: {custom-style="Reference Entry"}
[52] Song Y, Sohl-Dickstein J, Kingma DP, Kumar A, Ermon S, Poole B. Score-Based Generative Modeling through Stochastic Differential Equations. arXiv:2011.13456. 2020.
:::

::: {custom-style="Reference Entry"}
[53] Watson JL, Juergens D, Bennett NR, Trippe BL, Yim J, Eisenach HE, et al. De novo design of protein structure and function with RFdiffusion. Nature. 2023;620(7976):1089–1100. doi:10.1038/s41586-023-06415-8
:::

::: {custom-style="Reference Entry"}
[54] Ingraham JB, Baranov M, Costello Z, Barber KW, Wang W, Ismail A, et al. Illuminating protein space with a programmable generative model. Nature. 2023;623:1070–1078. doi:10.1038/s41586-023-06728-8
:::

::: {custom-style="Reference Entry"}
[55] Lipman Y, Chen RTQ, Ben-Hamu H, Nickel M, Le M. Flow Matching for Generative Modeling. arXiv:2210.02747. 2022.
:::

::: {custom-style="Reference Entry"}
[56] Albergo MS, Vanden-Eijnden E. Building Normalizing Flows with Stochastic Interpolants. arXiv:2209.15571. 2022.
:::

::: {custom-style="Reference Entry"}
[57] Liu X, Gong C, Liu Q. Flow Straight and Fast: Learning to Generate and Transfer Data with Rectified Flow. arXiv:2209.03003. 2022.
:::

::: {custom-style="Reference Entry"}
[58] Geffner T, Didi K, Zhang Z, Reidenbach D, Cao Z, Yim J, et al. Proteina: Scaling Flow-based Protein Structure Generative Models. arXiv:2503.00710. 2025.
:::

::: {custom-style="Reference Entry"}
[59] Albergo MS, Boffi NM, Vanden-Eijnden E. Stochastic Interpolants: A Unifying Framework for Flows and Diffusions. arXiv:2303.08797. 2023.
:::

::: {custom-style="Reference Entry"}
[60] Tong A, Fatras K, Malkin N, Huguet G, Zhang Y, Rector-Brooks J, et al. Improving and generalizing flow-based generative models with minibatch optimal transport. arXiv:2302.00482. 2023.
:::

::: {custom-style="Reference Entry"}
[61] Yim J, Campbell A, Foong AYK, Gastegger M, Jiménez-Luna J, Lewis S, et al. Fast protein backbone generation with SE(3) flow matching. arXiv:2310.05297. 2023.
:::

::: {custom-style="Reference Entry"}
[62] Yim J, Trippe BL, De Bortoli V, Mathieu E, Doucet A, Barzilay R, et al. SE(3) diffusion model with application to protein backbone generation. arXiv:2302.02277. 2023.
:::

::: {custom-style="Reference Entry"}
[63] Chen RTQ, Lipman Y. Flow Matching on General Geometries. arXiv:2302.03660. 2023.
:::

::: {custom-style="Reference Entry"}
[64] Bose AJ, Akhound-Sadegh T, Huguet G, Fatras K, Rector-Brooks J, Liu CH, et al. SE(3)-Stochastic Flow Matching for Protein Backbone Generation. arXiv:2310.02391. 2023.
:::

::: {custom-style="Reference Entry"}
[65] Campbell A, Yim J, Barzilay R, Rainforth T, Jaakkola T. Generative Flows on Discrete State-Spaces: Enabling Multimodal Flows with Applications to Protein Co-Design. arXiv:2402.04997. 2024.
:::

::: {custom-style="Reference Entry"}
[66] Huguet G, Vuckovic J, Fatras K, Thibodeau-Laufer E, Lemos P, Islam R, et al. Sequence-Augmented SE(3)-Flow Matching For Conditional Protein Backbone Generation. arXiv:2405.20313. 2024.
:::

::: {custom-style="Reference Entry"}
[67] Rombach R, Blattmann A, Lorenz D, Esser P, Ommer B. High-Resolution Image Synthesis with Latent Diffusion Models. arXiv:2112.10752. 2021.
:::

::: {custom-style="Reference Entry"}
[68] Geffner T, Didi K, Cao Z, Reidenbach D, Zhang Z, Dallago C, et al. La-Proteina: Atomistic Protein Generation via Partially Latent Flow Matching. arXiv:2507.09466. 2025.
:::

::: {custom-style="Reference Entry"}
[69] Lu AX, Yang J, Long Y, Lambert T, Yan W, Robinson SA, et al. Controllable All-Atom Protein Generation with Latent Diffusion. bioRxiv. 2024. doi:10.1101/2024.12.02.626353
:::

::: {custom-style="Reference Entry"}
[70] Yim J, Jaakik M, Liu G, Gershon J, Kreis K, Baker D, et al. Hierarchical protein backbone generation with latent and structure diffusion. arXiv:2504.09374. 2025.
:::

::: {custom-style="Reference Entry"}
[71] Didi K, Zhang Z, Zhou G, Reidenbach D, Cao Z, Cha S, et al. Scaling Atomistic Protein Binder Design with Generative Pretraining and Test-Time Compute. arXiv:2603.27950. 2026.
:::

::: {custom-style="Reference Entry"}
[72] Luo S, Su Y, Peng X, Wang S, Peng J, Ma J. Antigen-Specific Antibody Design and Optimization with Diffusion-Based Generative Models for Protein Structures. bioRxiv. 2022. doi:10.1101/2022.07.10.499510
:::

::: {custom-style="Reference Entry"}
[73] Martinkus K, Ludwiczak J, Cho K, Liang WC, Lafrance-Vanasse J, Hotzel I, et al. AbDiffuser: Full-Atom Generation of in vitro Functioning Antibodies. arXiv:2308.05027. 2023.
:::

::: {custom-style="Reference Entry"}
[74] Cutting D, Dreyer FA, Errington D, Schneider C, Deane CM. De novo antibody design with SE(3) diffusion. arXiv:2405.07622. 2024.
:::

::: {custom-style="Reference Entry"}
[75] Shanehsazzadeh A, Bachas S, McPartlon M, Kasun G, Sutton JM, Steiger AK, et al. Unlocking de novo antibody design with generative artificial intelligence. bioRxiv. 2023. doi:10.1101/2023.01.08.523187
:::

::: {custom-style="Reference Entry"}
[76] Wang R, Wu F, Gao X, Wu J, Zhao P, Yao J. IgGM: A Generative Model for Functional Antibody and Nanobody Design. bioRxiv. 2024. doi:10.1101/2024.09.19.613838
:::

::: {custom-style="Reference Entry"}
[77] Wang R, Wu F, Shi J, Song Y, Kong Y, Ma J, et al. A Generative Foundation Model for Antibody Design. bioRxiv. 2025. doi:10.1101/2025.09.12.675771
:::

::: {custom-style="Reference Entry"}
[78] Bennett NR, Watson JL, Ragotte RJ, Borst AJ, See DL, Weidle C, et al. Atomically accurate de novo design of antibodies with RFdiffusion. Nature. 2026;649(8095):183–193. doi:10.1038/s41586-025-09721-5
:::

::: {custom-style="Reference Entry"}
[79] Bennett NR, Watson JL, Ragotte RJ, Borst AJ, See DL, Weidle C, et al. Atomically accurate de novo design of antibodies with RFdiffusion. bioRxiv. 2024. doi:10.1101/2024.03.14.585103
:::

::: {custom-style="Reference Entry"}
[80] Mille-Fragoso LS, Driscoll CL, Wang JN, Dai H, Widatalla T, Zhang JL, et al. Efficient generation of epitope-targeted antibodies with Germinal. Nature Biotechnology. 2026. doi:10.1038/s41587-026-03187-0
:::

::: {custom-style="Reference Entry"}
[81] Mille-Fragoso LS, Driscoll CL, Wang JN, Dai H, Widatalla T, Zhang JL, et al. Efficient generation of epitope-targeted de novo antibodies with Germinal. bioRxiv. 2025. doi:10.1101/2025.09.19.677421
:::

::: {custom-style="Reference Entry"}
[82] Swanson E, Nichols M, Ravichandran S, Ogden P. mBER: Controllable de novo antibody design with million-scale experimental screening. bioRxiv. 2025. doi:10.1101/2025.09.26.678877
:::

::: {custom-style="Reference Entry"}
[83] Stark H, Faltings F, Choi M, Xie Y, Hur E, O’Donnell T, et al. BoltzGen: Toward Universal Binder Design. bioRxiv. 2025. doi:10.1101/2025.11.20.689494
:::

::: {custom-style="Reference Entry"}
[84] Chai Discovery Team, Boitreaud J, Dent J, Geisz D, McPartlon M, Meier J, et al. Zero-shot antibody design in a 24-well plate. bioRxiv. 2025. doi:10.1101/2025.07.05.663018
:::

::: {custom-style="Reference Entry"}
[85] Chai Discovery Team, Boitreaud J, Chen R, Dent J, Fairweather L, Geisz D, et al. Drug-like antibody design against challenging targets with atomic precision. bioRxiv. 2025. doi:10.1101/2025.11.29.691346
:::

::: {custom-style="Reference Entry"}
[86] Nabla Bio, Biswas S. De novo design of epitope-specific antibodies against soluble and multipass membrane proteins with high specificity, developability, and function. bioRxiv. 2025. doi:10.1101/2025.01.21.633066
:::

::: {custom-style="Reference Entry"}
[87] Latent Labs Team, Kenlay H, Pretorius D, Crabbé J, Bridgland A, Schmon SM, et al. Drug-like antibodies with low immunogenicity in human panels designed with Latent-X2. arXiv:2512.20263. 2025.
:::

::: {custom-style="Reference Entry"}
[88] Levine S, King JE, Stern J, Grayson D, Wang R, Yin R, et al. Origin-1: a generative AI platform for de novo antibody design against novel epitopes. bioRxiv. 2026. doi:10.64898/2026.01.14.699389
:::

::: {custom-style="Reference Entry"}
[89] Wu F, Zhao Y, Wu J, Jiang B, He B, Huang L, et al. De novo design of epitope-specific antibodies via a structure-driven computational workflow. Nature Communications. 2025;17(1):625. doi:10.1038/s41467-025-67361-9
:::

::: {custom-style="Reference Entry"}
[90] BioGeometry Team, Tang J. Rapid De Novo Antibody Design with GeoFlow-V3. bioRxiv. 2025. doi:10.1101/2025.10.20.682964
:::

::: {custom-style="Reference Entry"}
[91] Cha H, Cho K, Gu J, Gwak D, Ham SW, Hong M, et al. Precision at Every Scale: Efficiency in AI-Driven De Novo Antibody Design. bioRxiv. 2025. doi:10.1101/2025.11.21.689414
:::

::: {custom-style="Reference Entry"}
[92] Kong Y, Shi J, Wu F, Zhao T, Wang R, Zhu X, et al. A synergistic generative-ranking framework for tailored design of therapeutic single-domain antibodies. Cell Discovery. 2025;11(1):85. doi:10.1038/s41421-025-00843-8
:::

::: {custom-style="Reference Entry"}
[93] Kong X, Zhang Z, Zhang Z, Jiao R, Ma J, Huang W, et al. UniMoMo: Unified Generative Modeling of 3D Molecules for De Novo Binder Design. arXiv:2503.19300. 2025.
:::

::: {custom-style="Reference Entry"}
[94] Ahmed M, Patterson M. AgForce Enables Antigen-conditioned Generative Antibody Design. arXiv:2605.21610. 2026.
:::

::: {custom-style="Reference Entry"}
[95] Zhu Y, Ma J, Yin M, Wu J, Tang L, Zhang Z, et al. Ophiuchus-Ab: A Versatile Generative Foundation Model for Advanced Antibody-Based Immunotherapy. bioRxiv. 2026. doi:10.64898/2026.02.02.703197
:::

::: {custom-style="Reference Entry"}
[96] Erasmus MF, Bedinger D, Hopkins E, Ferguson G, Strickler J, Graff CP, et al. A blinded, prospective benchmark of in silico antibody discovery anchored to experimental affinity and developability. Nature Biotechnology. 2026. doi:10.1038/s41587-026-03238-6
:::

::: {custom-style="Reference Entry"}
[97] Ahmed M, Taj N, Khan IU, Venkateswara H, Patterson M. CHIMERA-Bench: A Benchmark Dataset for Epitope-Specific Antibody Design. arXiv:2603.13431. 2026.
:::

::: {custom-style="Reference Entry"}
[98] Bennett NR, Coventry B, Goreshnik I, Huang B, Allen A, Vafeados D, et al. Improving de novo protein binder design with deep learning. Nature Communications. 2023;14:2625. doi:10.1038/s41467-023-38328-5
:::

::: {custom-style="Reference Entry"}
[99] Bushuiev A, Bushuiev R, Sedlar J, Pluskal T, Damborsky J, Mazurenko S, et al. Revealing data leakage in protein interaction benchmarks. arXiv:2404.10457. 2024.
:::

::: {custom-style="Reference Entry"}
[100] Hermann L, Fiedler T, Nguyen HA, Nowicka M, Bartoszewicz JM. Beware of Data Leakage from Protein LLM Pretraining. bioRxiv. 2024. doi:10.1101/2024.07.23.604678
:::

::: {custom-style="Reference Entry"}
[101] Gupta A, Rivero BM, Li R, Roel‐Touris J, Nanfack YF, Wendt M, et al. SNAC-DB: An ML-ready database for antibody and NANOBODY® VHH–antigen complexes with expanded structural diversity and real-world benchmarking. Protein Science. 2026;35(7):e70655. doi:10.1002/pro.70655
:::

::: {custom-style="Reference Entry"}
[102] Xu S, Feng Q, Qiao L, Wu H, Shen T, Cheng Y, et al. Benchmarking all-atom biomolecular structure prediction with FoldBench. Nature Communications. 2025;17(1):442. doi:10.1038/s41467-025-67127-3
:::

::: {custom-style="Reference Entry"}
[103] Dunbrack RL. Res ipSAE loquuntur: What's wrong with AlphaFold's ipTM score and how to fix it. bioRxiv. 2025. doi:10.1101/2025.02.10.637595
:::

::: {custom-style="Reference Entry"}
[104] Overath MD, Rygaard A, Jacobsen CP, Brasas V, Morell O, Sormanni P, et al. Predicting Experimental Success in De Novo Binder Design: A Meta-Analysis of 3,766 Experimentally Characterised Binders. bioRxiv. 2025. doi:10.1101/2025.08.14.670059
:::

::: {custom-style="Reference Entry"}
[105] Fannjiang C, Bates S, Angelopoulos AN, Listgarten J, Jordan MI. Conformal prediction under feedback covariate shift for biomolecular design. Proceedings of the National Academy of Sciences. 2022;119(43):e2204569119. doi:10.1073/pnas.2204569119
:::

::: {custom-style="Reference Entry"}
[106] Harvey EP, Shin JE, Skiba MA, Nemeth GR, Hurley JD, Wellner A, et al. An in silico method to assess antibody fragment polyreactivity. Nature Communications. 2022;13(1):7554. doi:10.1038/s41467-022-35276-4
:::

::: {custom-style="Reference Entry"}
[107] Jedlitzke B, Wissett O, Nguyen TH, Ghedin E, Sormanni P. SurfDiff: protein surface profiling for selective or broadly reactive epitope prioritisation in binder and immunogen design. bioRxiv. 2025. doi:10.64898/2025.12.23.696170
:::

::: {custom-style="Reference Entry"}
[108] Brasas V, Christensen CR, Björnsson KH, Møller VE, Scapolo B, Benard-Valle M, et al. Specificity-driven protein binder design with Odin-Multi. bioRxiv. 2026. doi:10.64898/2026.09.08.749745
:::

::: {custom-style="Reference Entry"}
[109] Jain T, Sun T, Durand S, Hall A, Houston NR, Nett JH, et al. Biophysical properties of the clinical-stage antibody landscape. Proceedings of the National Academy of Sciences. 2017;114(5):944–949. doi:10.1073/pnas.1616408114
:::

::: {custom-style="Reference Entry"}
[110] Gokemeijer J, Jawa V, Mitra-Kaushik S. How Close Are We to Profiling Immunogenicity Risk Using In Silico Algorithms and In Vitro Methods?: an Industry Perspective. The AAPS Journal. 2017;19:1587–1592. doi:10.1208/s12248-017-0143-z
:::

::: {custom-style="Reference Entry"}
[111] Wright A, Tao MH, Kabat EA, Morrison SL. Antibody variable region glycosylation: position effects on antigen binding and carbohydrate structure. The EMBO Journal. 1991;10:2717–2723. doi:10.1002/j.1460-2075.1991.tb07819.x
:::

::: {custom-style="Reference Entry"}
[112] Chuang GY, Asokan M, Ivleva VB, Pegu A, Yang ES, Zhang B, et al. Removal of variable domain N-linked glycosylation as a means to improve the homogeneity of HIV-1 broadly neutralizing antibodies. mAbs. 2020;12:1836719. doi:10.1080/19420862.2020.1836719
:::

::: {custom-style="Reference Entry"}
[113] Greenshields-Watson A, Agarwal P, Robinson SA, Williams BH, Gordon GL, Capel HL, et al. ANARCII enables alignment-free antigen receptor numbering using a generalised language model. Communications Biology. 2026;9(1):1085. doi:10.1038/s42003-026-10186-z
:::

::: {custom-style="Reference Entry"}
[114] Ye J, Ma N, Madden TL, Ostell JM. IgBLAST: an immunoglobulin variable domain sequence analysis tool. Nucleic Acids Research. 2013;41(W1):W34–W40. doi:10.1093/nar/gkt382
:::

::: {custom-style="Reference Entry"}
[115] Guo D, Dunn-Walters DK, Fraternali F, Ng JCF. ImmunoMatch learns and predicts cognate pairing of heavy and light immunoglobulin chains. Nature Methods. 2026;23(1):106–117. doi:10.1038/s41592-025-02913-x
:::

::: {custom-style="Reference Entry"}
[116] Berman HM. The Protein Data Bank. Nucleic Acids Research. 2000;28(1):235–242. doi:10.1093/nar/28.1.235
:::

::: {custom-style="Reference Entry"}
[117] Varadi M, Anyango S, Deshpande M, Nair S, Natassia C, Yordanova G, et al. AlphaFold Protein Structure Database: massively expanding the structural coverage of protein-sequence space with high-accuracy models. Nucleic Acids Research. 2022;50(D1):D439–D444. doi:10.1093/nar/gkab1061
:::

::: {custom-style="Reference Entry"}
[118] Lau AM, Bordin N, Kandathil SM, Sillitoe I, Waman VP, Wells J, et al. Exploring structural diversity across the protein universe with The Encyclopedia of Domains. Science. 2024;386:eadq4946. doi:10.1126/science.adq4946
:::

::: {custom-style="Reference Entry"}
[119] Robert PA, Akbar R, Frank R, Pavlović M, Widrich M, Snapkov I, et al. Unconstrained generation of synthetic antibody–antigen structures to guide machine learning methodology for antibody specificity prediction. Nature Computational Science. 2022;2(12):845–865. doi:10.1038/s43588-022-00372-4
:::

::: {custom-style="Reference Entry"}
[120] Steinegger M, Söding J. Clustering huge protein sequence sets in linear time. Nature Communications. 2018;9(1):2542. doi:10.1038/s41467-018-04964-5
:::

::: {custom-style="Reference Entry"}
[121] van Kempen M, Kim SS, Tumescheit C, Mirdita M, Lee J, Gilchrist CLM, et al. Fast and accurate protein structure search with Foldseek. Nature Biotechnology. 2024;42(2):243–246. doi:10.1038/s41587-023-01773-0
:::

::: {custom-style="Reference Entry"}
[122] Joeres R, Blumenthal DB, Kalinina OV. Data splitting to avoid information leakage with DataSAIL. Nature Communications. 2025;16(1):3337. doi:10.1038/s41467-025-58606-8
:::

::: {custom-style="Reference Entry"}
[123] Chen RTQ, Rubanova Y, Bettencourt J, Duvenaud D. Neural Ordinary Differential Equations. arXiv:1806.07366. 2018.
:::

::: {custom-style="Reference Entry"}
[124] Peebles W, Xie S. Scalable Diffusion Models with Transformers. arXiv:2212.09748. 2022.
:::

::: {custom-style="Reference Entry"}
[125] Shazeer N. GLU Variants Improve Transformer. arXiv:2002.05202. 2020.
:::

::: {custom-style="Reference Entry"}
[126] Grathwohl W, Chen RTQ, Bettencourt J, Sutskever I, Duvenaud D. FFJORD: Free-form Continuous Dynamics for Scalable Reversible Generative Models. arXiv:1810.01367. 2018.
:::

::: {custom-style="Reference Entry"}
[127] Loshchilov I, Hutter F. Decoupled Weight Decay Regularization. arXiv:1711.05101. 2017.
:::

::: {custom-style="Reference Entry"}
[128] Li S, Zhao Y, Varma R, Salpekar O, Noordhuis P, Li T, et al. PyTorch Distributed: Experiences on Accelerating Data Parallel Training. arXiv:2006.15704. 2020.
:::

::: {custom-style="Reference Entry"}
[129] Kalamkar D, Mudigere D, Mellempudi N, Das D, Banerjee K, Avancha S, et al. A Study of BFLOAT16 for Deep Learning Training. arXiv:1905.12322. 2019.
:::

::: {custom-style="Reference Entry"}
[130] Chen T, Xu B, Zhang C, Guestrin C. Training Deep Nets with Sublinear Memory Cost. arXiv:1604.06174. 2016.
:::

::: {custom-style="Reference Entry"}
[131] Korthikanti V, Casper J, Lym S, McAfee L, Andersch M, Shoeybi M, et al. Reducing Activation Recomputation in Large Transformer Models. arXiv:2205.05198. 2022.
:::

::: {custom-style="Reference Entry"}
[132] Chizat L, Peyré G, Schmitzer B, Vialard FX. Scaling algorithms for unbalanced optimal transport problems. Mathematics of Computation. 2018;87(314):2563–2609. doi:10.1090/mcom/3303
:::

::: {custom-style="Reference Entry"}
[133] Peyré G, Cuturi M. Computational Optimal Transport. arXiv:1803.00567. 2018.
:::

::: {custom-style="Reference Entry"}
[134] Séjourné T, Feydy J, Vialard FX, Trouvé A, Peyré G. Sinkhorn Divergences for Unbalanced Optimal Transport. arXiv:1910.12958. 2019.
:::

::: {custom-style="Reference Entry"}
[135] Assran M, Duval Q, Misra I, Bojanowski P, Vincent P, Rabbat M, et al. Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture. arXiv:2301.08243. 2023.
:::

::: {custom-style="Reference Entry"}
[136] Rabinowitz S, Nigam P, Santolla N, Ford CT. Kukulu: Diffusion-Based Reconstruction of Antibody CDR Loops using a Structure-Aware Joint Embedding Predictive Architecture. bioRxiv. 2026. doi:10.64898/2026.08.03.742168
:::

::: {custom-style="Reference Entry"}
[137] Bradley RA, Terry ME. Rank Analysis of Incomplete Block Designs: I. The Method of Paired Comparisons. Biometrika. 1952;39(3/4):324. doi:10.2307/2334029
:::

::: {custom-style="Reference Entry"}
[138] Bardes A, Ponce J, LeCun Y. VICReg: Variance-Invariance-Covariance Regularization for Self-Supervised Learning. arXiv:2105.04906. 2021.
:::

::: {custom-style="Reference Entry"}
[139] Arvanitidis G, Hansen LK, Hauberg S. Latent Space Oddity: on the Curvature of Deep Generative Models. arXiv:1710.11379. 2017.
:::

::: {custom-style="Reference Entry"}
[140] Désidéri JA. Multiple-gradient descent algorithm (MGDA) for multiobjective optimization. Comptes Rendus. Mathématique. 2012;350(5-6):313–318. doi:10.1016/j.crma.2012.03.014
:::

::: {custom-style="Reference Entry"}
[141] Sener O, Koltun V. Multi-Task Learning as Multi-Objective Optimization. arXiv:1810.04650. 2018.
:::

::: {custom-style="Reference Entry"}
[142] Yao Y, Pan Y, Li J, Tsang I, Yao X. PROUD: PaRetO-gUided diffusion model for multi-objective generation. Machine Learning. 2024;113:6511–6538. doi:10.1007/s10994-024-06575-2
:::

::: {custom-style="Reference Entry"}
[143] Naesseth CA, Lindsten F, Schön TB. Elements of Sequential Monte Carlo. Foundations and Trends® in Machine Learning. 2019;12(3):187–306. doi:10.1561/2200000074
:::

::: {custom-style="Reference Entry"}
[144] Wu L, Trippe BL, Naesseth CA, Blei DM, Cunningham JP. Practical and Asymptotically Exact Conditional Sampling in Diffusion Models. arXiv:2306.17775. 2023.
:::

::: {custom-style="Reference Entry"}
[145] Gerber M, Chopin N, Whiteley N. Negative association, ordering and convergence of resampling methods. The Annals of Statistics. 2019;47(4):2236–2260. doi:10.1214/18-aos1746
:::

::: {custom-style="Reference Entry"}
[146] Elvira V, Martino L, Robert CP. Rethinking the Effective Sample Size. International Statistical Review. 2022;90(3):525–550. doi:10.1111/insr.12500
:::

::: {custom-style="Reference Entry"}
[147] Meng C, He Y, Song Y, Song J, Wu J, Zhu JY, et al. SDEdit: Guided Image Synthesis and Editing with Stochastic Differential Equations. arXiv:2108.01073. 2021.
:::

::: {custom-style="Reference Entry"}
[148] Xiong J, Gaur I, Lukarska M, Nisonoff H, Oltrogge LM, Savage DF, et al. ProteinGuide: On-the-fly property guidance for protein sequence generative models. arXiv:2505.04823. 2025.
:::

::: {custom-style="Reference Entry"}
[149] Sanders J, Giancardo L, Guo L, Zhao Y, Sonmez K, Cheng N, et al. Conditional generation of antibody sequences with classifier-guided germline-absorbing discrete diffusion. arXiv:2605.06720. 2026.
:::

::: {custom-style="Reference Entry"}
[150] Sinha I, Stanton S, Lillington S, Robinson SA, Nerli S, Zadorozhny K, et al. CDR Conformation Aware Antibody Sequence Design with ConformAb. bioRxiv. 2025. doi:10.1101/2025.11.12.688095
:::

::: {custom-style="Reference Entry"}
[151] Yaari G, Vander Heiden JA, Uduman M, Gadala-Maria D, Gupta N, Stern JNH, et al. Models of Somatic Hypermutation Targeting and Substitution Based on Synonymous Mutations from High-Throughput Immunoglobulin Sequencing Data. Frontiers in Immunology. 2013;4. doi:10.3389/fimmu.2013.00358
:::

::: {custom-style="Reference Entry"}
[152] Zhao X, Tang YC, Singh A, Cantu VJ, An K, Lee J, et al. AbBiBench: A Benchmark for Antibody Binding Affinity Maturation and Design. arXiv:2506.04235. 2025.
:::

::: {custom-style="Reference Entry"}
[153] Basu S, Wallner B. DockQ: A Quality Measure for Protein-Protein Docking Models. PLOS ONE. 2016;11(8):e0161879. doi:10.1371/journal.pone.0161879
:::

::: {custom-style="Reference Entry"}
[154] Eastman P, Galvelis R, Peláez RP, Abreu CRA, Farr SE, Gallicchio E, et al. OpenMM 8: Molecular Dynamics Simulation with Machine Learning Potentials. The Journal of Physical Chemistry B. 2024;128:109–116. doi:10.1021/acs.jpcb.3c06662
:::

::: {custom-style="Reference Entry"}
[155] Miller BR, McGee TD, Swails JM, Homeyer N, Gohlke H, Roitberg AE. MMPBSA.py: An Efficient Program for End-State Free Energy Calculations. Journal of Chemical Theory and Computation. 2012;8:3314–3321. doi:10.1021/ct300418h
:::

::: {custom-style="Reference Entry"}
[156] Barlow KA, Ó Conchúir S, Thompson S, Suresh P, Lucas JE, Heinonen M, et al. Flex ddG: Rosetta Ensemble-Based Estimation of Changes in Protein–Protein Binding Affinity upon Mutation. The Journal of Physical Chemistry B. 2018;122:5389–5399. doi:10.1021/acs.jpcb.7b11367
:::

::: {custom-style="Reference Entry"}
[157] Barducci A, Bussi G, Parrinello M. Well-Tempered Metadynamics: A Smoothly Converging and Tunable Free-Energy Method. Physical Review Letters. 2008;100:020603. doi:10.1103/PhysRevLett.100.020603
:::

::: {custom-style="Reference Entry"}
[158] Angelopoulos AN, Bates S, Fisch A, Lei L, Schuster T. Conformal Risk Control. arXiv:2208.02814. 2022.
:::

::: {custom-style="Reference Entry"}
[159] Angelopoulos AN, Bates S, Candès EJ, Jordan MI, Lei L. Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control. arXiv:2110.01052. 2021.
:::

::: {custom-style="Reference Entry"}
[160] Jin Y, Candès EJ. Selection by Prediction with Conformal p-values. arXiv:2210.01408. 2022.
:::

::: {custom-style="Reference Entry"}
[161] Nilsson JB, Kaabinejadian S, Yari H, Kester MGD, van Balen P, Hildebrand WH, et al. Accurate prediction of HLA class II antigen presentation across all loci using tailored data acquisition and refined machine learning. Science Advances. 2023;9(47):eadj6367. doi:10.1126/sciadv.adj6367
:::

::: {custom-style="Reference Entry"}
[162] Ramon A, Ali M, Atkinson M, Saturnino A, Didi K, Visentin C, et al. Assessing antibody and nanobody nativeness for hit selection and humanization with AbNatiV. Nature Machine Intelligence. 2024;6(1):74–91. doi:10.1038/s42256-023-00778-3
:::

::: {custom-style="Reference Entry"}
[163] Ramon A, Ni M, Predeina O, Gaffey R, Kunz P, Onuoha S, et al. Prediction of protein biophysical traits from limited data: a case study on nanobody thermostability through NanoMelt. mAbs. 2025;17:2442750. doi:10.1080/19420862.2024.2442750
:::

::: {custom-style="Reference Entry"}
[164] Alvarez JAE, Dean SN. TEMPRO: nanobody melting temperature estimation model using protein embeddings. Scientific Reports. 2024;14:19074. doi:10.1038/s41598-024-70101-6
:::

::: {custom-style="Reference Entry"}
[165] Kuhn D, Esfahani PM, Nguyen VA, Shafieezadeh-Abadeh S. Wasserstein Distributionally Robust Optimization: Theory and Applications in Machine Learning. arXiv:1908.08729. 2019.
:::

::: {custom-style="Reference Entry"}
[166] Huangfu Q, Hall JAJ. Parallelizing the dual revised simplex method. Mathematical Programming Computation. 2018;10:119–142. doi:10.1007/s12532-017-0130-5
:::

::: {custom-style="Reference Entry"}
[167] Virtanen P, Gommers R, Oliphant TE, Haberland M, Reddy T, Cournapeau D, et al. SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods. 2020;17(3):261–272. doi:10.1038/s41592-019-0686-2
:::

::: {custom-style="Reference Entry"}
[168] Nemhauser GL, Wolsey LA, Fisher ML. An analysis of approximations for maximizing submodular set functions—I. Mathematical Programming. 1978;14(1):265–294. doi:10.1007/bf01588971
:::

::: {custom-style="Reference Entry"}
[169] Ramdas A, Grünwald P, Vovk V, Shafer G. Game-Theoretic Statistics and Safe Anytime-Valid Inference. Statistical Science. 2023;38(4):576–601. doi:10.1214/23-sts894
:::

::: {custom-style="Reference Entry"}
[170] Paszke A, Gross S, Massa F, Lerer A, Bradbury J, Chanan G, et al. PyTorch: An Imperative Style, High-Performance Deep Learning Library. arXiv:1912.01703. 2019.
:::

::: {custom-style="Reference Entry"}
[171] Harris CR, Millman KJ, van der Walt SJ, Gommers R, Virtanen P, Cournapeau D, et al. Array programming with NumPy. Nature. 2020;585:357–362. doi:10.1038/s41586-020-2649-2
:::

::: {custom-style="Reference Entry"}
[172] Urbina F, Lentzos F, Invernizzi C, Ekins S. Dual use of artificial-intelligence-powered drug discovery. Nature Machine Intelligence. 2022;4:189–191. doi:10.1038/s42256-022-00465-9
:::

::: {custom-style="Reference Entry"}
[173] Wittmann BJ, Alexanian T, Bartling C, Beal J, Clore A, Diggans J, et al. Strengthening nucleic acid biosecurity screening against generative protein design tools. Science. 2025;390:82–87. doi:10.1126/science.adu8578
:::

::: {custom-style="Reference Entry"}
[174] Baker D, Church G. Protein design meets biosecurity. Science. 2024;383:349. doi:10.1126/science.ado1671
:::
