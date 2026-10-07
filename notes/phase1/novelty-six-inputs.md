# Six-input novelty search for Omniverso

Search date: 2026-10-06. Evidence cut-off: pages and papers as they could be read on 2026-10-06. Worker: Sonnet 5.5 research worker. Read-only. Nothing in the Omniverso repository was changed.

Method: each atomic claim was searched on its own, nearest prior art was read in full text or repository text where reachable, and a difference table was built. A hit that was seen only in a search snippet is marked "snippet only" and is not used as evidence. Absence of a hit is not proof that nothing exists. Every verdict names the sources searched.

Status key used below: yes (documented in the primary source), partly (a related input exists, see the note), no (not found in the primary source that was read), unknown (primary source not readable or silent).

How the six inputs are read here (author's wording from HANDOFF section 2):

| # | Input | Reading used in this search |
|---|---|---|
| 1 | Antigen | Whole antigen (sequence and structure) as a conditioning object, not only epitope residues |
| 2 | Topology | Fold class or CATH label of the antigen, domain architecture, or a contact map or graph of the antigen. All three readings were searched. Where a system uses only one of them it is named |
| 3 | Physicochemistry | Per-residue or per-patch charge, hydrophobicity, polarity, electrostatics or glycans of the antigen or epitope, entering the model as a feature, guidance or loss |
| 4 | Chemical context | The residue types around the epitope (microenvironment, neighbours, hotspot identity) as an explicit input |
| 5 | Paratope 3D topology | A user-set shape or geometry of the antibody binding site (CDR loop geometry, canonical class, pocket shape, shape complementarity) as an input |
| 6 | Self-proteome-aware regime | Host proteome or an off-target panel as a generation-time input (condition, guidance or loss), not only a post-hoc filter |

---

## Part A. Proteina-Complexa: every input the model and its inference modes accept

Sources read in full or in the relevant parts on 2026-10-06:

- Method paper, ICLR 2026 version, arXiv v1 full text: [arXiv 2603.27950](https://arxiv.org/abs/2603.27950). Main text, Appendix A (limitations), E, F, G (architecture, training, sampling), H (search), I.9 (enzyme design).
- Repository, read through the GitHub reader: [NVIDIA-BioNeMo/Proteina-Complexa](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa). Files: [README.md](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/README.md), [model card](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/assets/model_card/overview.md), [docs/INFERENCE.md](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/docs/INFERENCE.md), [docs/CONFIGURATION_GUIDE.md](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/docs/CONFIGURATION_GUIDE.md), [docs/TRAINING.md](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/docs/TRAINING.md), the `configs/` folder, [gen_dataset.py](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/src/proteinfoundation/datasets/gen_dataset.py). The model card names the GitHub home as NVIDIA-Digital-Bio/Proteina-Complexa. Both paths resolved to the same project name; only the first was read.
- Wet-lab follow-up, bioRxiv full text, 2026-09-18: [Didi et al., doi 10.64898/2026.09.12.751118](https://www.biorxiv.org/content/10.64898/2026.09.12.751118v1). Read for inference modes and rewards used in practice.

Not read: Python source of the denoiser (`src/proteinfoundation/nn/`), the sampler code, and the NGC and Hugging Face checkpoint pages. Statements about what the code does with a config key are marked "unverified" where only the key was seen.

### A.1 Input list

T = training time, I = inference time. "Paper" means the arXiv full text above.

| # | Input | What it is | T or I | Where documented | Notes |
|---|---|---|---|---|---|
| 1 | Target structure and sequence (protein) | Per target residue: amino-acid identity (one-hot), full Atom37 coordinates, binned backbone torsions, binned side-chain angles. Pair features: backbone distances (1 to 30 A bins), relative separation, chain index. Several chains allowed. | T and I | Paper Sec. 3.2, App. G.1, G.2.1, G.2.2; config [`local_latents_score_nn_160M_binder.yaml`](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/configs/nn/local_latents_score_nn_160M_binder.yaml) (`enable_target: true`); class `TargetFeatures` in gen_dataset.py | The target is clean context. The model generates only the binder. In training the target is a crop: residues within 15 A of the binder, at least 50 target residues, at most 500 residues for binder plus target (App. G.5). At inference the user picks the crop with `target_input`, for example `A1-150` or `A1-100,B1-50` ([INFERENCE.md](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/docs/INFERENCE.md)). |
| 2 | Hotspot residues | Binary flag per target residue (sequence track) and a pair variable (0, 1 or 2 hotspots in the pair). | T and I | Paper Sec. 3.2, App. G.2.1 and G.2.2; `hotspot_residues` in [`targets_dict.yaml`](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/configs/targets/targets_dict.yaml) | Training hotspots come from interface residues of the training pair. Optional at inference: BBF-14 and CrSAS6 have an empty list. The wet-lab paper reports that the hotspot choice changed hit rates (its Supplement S3.2). |
| 3 | Binder length | Integer range per target, sampled uniformly. | I (T uses random crops of 1 to 250 residues) | `binder_length` in targets_dict.yaml; `UniformInt` in gen_dataset.py; paper Table 4 and App. G.5 | The protein-binder autoencoder was trained up to 256 residues ([model card](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/assets/model_card/overview.md)). |
| 4 | Binder centre | Optional [x, y, z] in nm for where the binder is placed. | I | Docstring of `TargetFeatures` in gen_dataset.py; `binder_center: null` in the generate config | Default is off. Use in the sampler: unverified (only the data-side code was read). |
| 5 | Fold-class label (CATH, C, A, T levels) | Learned embedding of the C, A and T labels, 3 x 256 dimensions, injected by adaptive layer norm and output scaling. | T and I | Paper Sec. 4.1 ("Diverse Binders via Fold Class Guidance"), App. G.1, G.3.1, G.4, Fig. 6 and 32, Table 14 ("Protein-Protein CAT"); config [`local_latents_score_nn_160M_binder_cat.yaml`](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/configs/nn/local_latents_score_nn_160M_binder_cat.yaml); class `CathCodes` in gen_dataset.py | Separate model, fine-tuned on Teddymer only for 200K steps. Paper App. G.1 says the label of "the target and binder proteins" is used. Only C-level labels (Mainly Alpha, Mainly Beta, Mixed Alpha Beta) were used for generation and the results are qualitative (figures). Conflict in the repository: the README and the model card list three checkpoints (protein, ligand, AME) and no CAT checkpoint, while TRAINING.md lists `complexa_cat.ckpt`. TRAINING.md also states a different architecture (384 wide, 24 layers) from the paper (768 wide, 14 layers), so it needs caution. Whether a CAT checkpoint is public: unverified. |
| 6 | Ligand target | Heavy-atom element, atom name, coordinates, heavy-atom charge, graph-Laplacian position code, bond mask and bond order. SMILES can regenerate bonds. | T and I | Paper App. G.2.3; class `LigandFeatures`; ligand pipeline in README | Separate LoRA checkpoint (`complexa_ligand.ckpt`), 50% target dropout in training. Charge is a per-atom input here, but only for ligands. |
| 7 | Motif (atomic motif enzyme, AME) | Atom37 coordinates and residue types of catalytic fragments, indexed or unindexed, set by a contig string or an atom list. | T and I | Paper App. I.9; class `MotifFeatures`; [`nn` config `unidx_motif_binder`](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/configs/nn/local_latents_score_nn_160M_unidx_motif_binder.yaml); README (AME pipeline, motif pipeline) | Separate LoRA checkpoint (`complexa_ame.ckpt`). Serves enzyme and monomer motif scaffolding. |
| 8 | Flow times t_x and t_z | Separate interpolation times for C-alpha coordinates and latents. | T and I | Paper Sec. 3.2, App. G.1 | Internal to the sampler. |
| 9 | Self-conditioning | Switch (`self_cond: True`). | T and I | [`model_sampling.yaml`](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/configs/pipeline/model_sampling.yaml) | |
| 10 | Guidance weight and autoguidance | `guidance_w: 1.0`, `ag_ratio: 0.0`, `ag_ckpt_path: null`. | I | model_sampling.yaml; CONFIGURATION_GUIDE.md labels `guidance_w` a classifier-free guidance weight | What is guided is not stated in the files read. Target dropout is 0% for the protein model (paper Table 14). Paper Sec. 4.1 cites fold-class guidance from Proteina (Geffner et al., 2025) for monomers and extends the conditioning to binders. Which condition `guidance_w` and `ag_ratio` act on in the binder sampler: unverified. |
| 11 | Sampler settings | 400 steps, SDE sampling with noise scale 0.1 for C-alpha and for latents, log and power schedules, global translation noise c_d = 0.2 nm, seed. | I | Paper App. G.4; model_sampling.yaml | |
| 12 | Search algorithm | `single-pass`, `best-of-n`, `beam-search`, `fk-steering` (Feynman-Kac), `mcts`; checkpoints at steps 0, 100, 200, 300, 400; beam width, branching factor. | I | Paper Sec. 3.4 and App. H; [`binder_generate.yaml`](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/configs/pipeline/binder/binder_generate.yaml); CONFIGURATION_GUIDE.md | Inference-time compute, not a conditioning input. |
| 13 | Reward models for search | AF2-Multimer (i_pae, plddt, con, dgram_cce, ipSAE variants), RF3 (min_ipAE, ipTM, ipSAE, clash), TMOL (hydrogen bonds, optional electrostatics), "bioinformatics" (interface shape complementarity, interface and surface hydrophobicity, delta SASA, interface residue count). | I | CONFIGURATION_GUIDE.md ("Reward Models", "Interface Reward Models"); paper Sec. 3.3 and 3.4 | These steer the search on the generated binder and its interface. They are not inputs describing the antigen. In the default protein config only the AF2 `i_pae` reward is active (weight -1.0). The TMOL and bioinformatics blocks are commented out, with interface shape complementarity and interface hydrophobicity at weight 1.0 in the example. Electrostatics is off in the example (`enable_elec: False`). |
| 14 | Rewards used in the wet-lab study | Hydrogen-bond terms, clash avoidance, shape complementarity, pocket burial, interface packing, structure-prediction confidence, Rosetta and TMOL energies, protein-language-model likelihood, hotspot engagement. | I | [Wet-lab paper](https://www.biorxiv.org/content/10.64898/2026.09.12.751118v1), Results (paragraph on rewards), Methods, Supplementary Table S5 | Different campaigns mix these in different proportions. Nipah used Boltz-2 interface score with shape complementarity, interface hydrophobicity and hydrogen-bond satisfaction. |
| 15 | Partial noising of an existing binder | Diffuse then denoise a given binder to co-design a related backbone and sequence. | I | Wet-lab paper, Results (Nipah scaffold re-engineering) and Methods | Described in the paper. Whether the released repository exposes it: unverified (not listed in the README). |
| 16 | Sequence refinement | ColabDesign AF2 hallucination after search, with loss weights (pae, plddt, i_pae, con, i_con, rg, i_ptm, helix_binder, nc_termini). | I | CONFIGURATION_GUIDE.md ("Refinement"); paper App. I | Post-search. Off by default. |
| 17 | Filtering | `filter_samples_limit`, `dedup_sequence`, `reward_threshold`. | I | binder_generate.yaml | Post-hoc selection. |

### A.2 What the documents say about antibodies and about specificity

- The method paper has no antibody task. Antibodies appear in two places. Appendix A: "it would be interesting to also train a single, unified model that can both condition on and flexibly generate different molecular modalities, including proteins, peptides, small molecules, nucleic acids, antibodies and more", with UniMoMo (Kong et al., 2025) named as earlier work on small molecule, peptide and antibody design. The conclusion repeats this as future work. See [arXiv 2603.27950](https://arxiv.org/abs/2603.27950).
- The README, model card, INFERENCE.md, CONFIGURATION_GUIDE.md and TRAINING.md (all read in full) contain no mention of antibody, nanobody, VHH, CDR or framework.
- The wet-lab follow-up has no antibody design either. It cites mBER ("Controllable de novo antibody design with million-scale experimental screening") in its reference list only. [Wet-lab paper](https://www.biorxiv.org/content/10.64898/2026.09.12.751118v1).
- Specificity: Appendix A names "specificity or thermostability" as properties that future work could target "by integrating suitable computational predictors into Complexa's inference-time search framework". The wet-lab paper screens designs against a 127-target panel by phage display and counts off-target hits, but this is an assay readout. It is not a model input and not a reward. See its Section 5 and Supplement S4.

### A.3 Which of the six inputs Complexa has, partly has, or lacks

| # | Input | Status in Complexa | Reason |
|---|---|---|---|
| 1 | Antigen (whole, sequence and structure) | Partly | Structure and sequence of a chosen target region enter as tokens. Training uses an interface crop, not the whole antigen. No global antigen embedding. A language model appears only as a reward (ESM2 path in `.env`, "protein-language-model likelihoods" in the wet-lab paper), not as input. |
| 2 | Topology | Partly | Fold-class label (CATH C, A, T) exists as an input in a separate model and was shown at C level only. It is a label for the binder (and, per the paper text, the target). It is not an antigen fold class given by the user for an antibody task. Contact topology is implicit in pair distances. Domain architecture: no input. |
| 3 | Physicochemistry | Mostly lacks | For protein targets there is no charge, hydrophobicity, polarity or electrostatic feature. Residue identity and atom coordinates let the network infer these. Heavy-atom charge is an input for ligand targets only. Interface hydrophobicity, shape complementarity and hydrogen bonds are search rewards on the generated binder. Glycans on a protein target: no mention. |
| 4 | Chemical context around the epitope | Partly (implicit) | Every target residue in the crop has identity and atoms, and hotspot flags mark the epitope. There is no separate descriptor of the residue environment. |
| 5 | Paratope 3D shape | Lacks | The binder is free. Inputs are length and an optional placement centre. |
| 6 | Self-proteome-aware regime | Lacks | Listed as future work. The panel in the wet-lab study is an assay readout. |

---

## Part B. Conditioning matrix across systems

How to read the table.

- Cells say yes, partly, no or unknown. "No" means the input is not among the documented inputs of the sources named in the first column. It does not mean the system could not be extended.
- "Where it enters": input = model input, guidance = search or sampling steering, loss = training or hallucination loss, post-hoc = selection after generation only.
- Each "yes" or "partly" cell carries a source tag (A to Z, listed under the table). A "no" cell rests on the row's primary sources in the first column.
- Input 2 (topology) appears only where a fold-class label, an antigen graph or contact topology is an input. "Topology-aware" in TFDesign-sdAb refers to the antibody framework and CDR, not the antigen.
- Input 5 (paratope shape) is marked "partly" when a user can set CDR loop lengths or choose a framework template. That is a weak form of the input: it fixes length and scaffold, not the shape of the loops.

### B.1 Main matrix

| System (primary sources read) | 1 Whole antigen | 2 Topology | 3 Physicochemistry | 4 Chemical context of the epitope | 5 Paratope 3D shape | 6 Self-proteome or off-target as input |
|---|---|---|---|---|---|---|
| **Proteina-Complexa** ([paper](https://arxiv.org/abs/2603.27950), [repo](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa)) | partly: Atom37 structure and sequence of a chosen crop, model input [A1] | partly: CATH C/A/T label embedding in a separate model, C level shown only, model input [A2] | partly: hydrophobicity, shape-complementarity and H-bond terms only as search rewards on the binder interface; ligand charge only for ligand targets [A3] | partly: every crop residue identity plus hotspot flags, model input (implicit) [A1] | no: binder free, length range and optional placement centre only | no: specificity listed as future work [A4] |
| **BoltzGen** ([paper](https://pure.mpg.de/rest/items/item_3694424/component/file_3694425/content), [repo](https://github.com/HannesStark/boltzgen)) | partly: target structure as template, user chooses which parts are structure-visible, model input [B1] | no | no: SASA and hydrophobicity appear only as filter metrics [B1] | partly: residues flagged "binding" or "not_binding", model input token [B1] | partly: secondary-structure labels and design-region lengths for designed residues; nanobody framework template fixed, CDRs of random length [B1] | no: a classifier-free-guidance route to steer away from off-targets is named as a limitation, not built; HSA screen is post-hoc [B1] |
| **RFantibody** ([README](https://github.com/RosettaCommons/RFantibody), [Nature 2025](https://doi.org/10.1038/s41586-025-09721-5)) | partly: user-truncated target PDB, model input [C1] | no | no: README advice to pick sites with about 3 or more hydrophobic residues, avoid charged and glycan-near sites; manual, not a model input [C1] | partly: hotspot flags (trained as targets within 8 A of CDR residues, 0 to 100% shown), model input [C1] | partly: framework template plus per-loop CDR length ranges, model input [C1] | no |
| **Germinal** ([bioRxiv v3](https://www.biorxiv.org/content/10.1101/2025.09.19.677421v3), [repo](https://github.com/SantiagoMille/germinal)) | partly: target structure template plus sequence for AF-Multimer or AF3, loss input [D1] | no | no | partly: hotspot residues enter the loss and a "binder near hotspot" filter [D1] | partly: framework template; CDR lengths kept equal to the framework; a paratope loss steers contacts to CDR rather than framework [D1] | no: polyreactivity measured, not optimised [D1] |
| **IgGM** ([ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/fa5b423e24b442180bcd4e13ae75a27f-Paper-Conference.pdf)) | partly: antigen plus framework sequence given, language-model sequence features, model input [E1] | no | no | partly: epitope encoded as sequence feature and contact map in single and pair tracks, model input [E1] | no: framework sequence given, framework structure not fixed; CDR length handling unknown | no |
| **TFDesign-sdAb** ([Cell Discovery 2025](https://doi.org/10.1038/s41421-025-00843-8)) | partly: target structure and sequence via IgGM [F1] | no ("topology-aware" refers to framework and CDR training) [F1] | no | partly: epitope via IgGM [F1] | no | no: the existing sdAb is edited and ranked by predicted function; no off-target input [F1] |
| **JAM-2** ([Nabla report](https://nabla-public.s3.us-east-1.amazonaws.com/2025_Nabla_JAM2.pdf)) | unknown for JAM-2; the Jan 2025 JAM preprint takes target sequence as a hard constraint and target structure as a flexible constraint, plus an epitope list [G2] | unknown | unknown: epitope hydrophobicity, charge and polarity are analysed after the fact (Supp. Fig. 5), not stated as inputs | partly: user-specified epitopes (20 patches per target); encoding unknown [G1] | unknown | no: ovalbumin and parental-cell tests are post-hoc [G1] |
| **Latent-X2** ([arXiv 2512.20263](https://arxiv.org/abs/2512.20263)) | partly: target structure, multi-chain, in the prompt [H1] | no | no | partly: hotspot residues in the prompt [H1] | partly: framework structure plus desired CDR lengths in the prompt [H1] | no: polyreactivity and immunogenicity assays only [H1] |
| **Chai-2** ([bioRxiv 2025](https://www.biorxiv.org/content/10.1101/2025.07.05.663018v1)) | partly: target structure in the prompt [I1] | no | no | partly: epitope residue list in the prompt [I1] | partly: choice of five VHH or five VH-VL frameworks, binder length ranges; all CDR residues designed [I1] | partly: several targets can be prompted together, shown for human plus cyno homologs (positive cross-reactivity); negative off-target prompting not shown [I1] |
| **Origin-1** (Absci; [bioRxiv 2026](https://www.biorxiv.org/content/10.64898/2026.01.14.699389v1)) | partly: antigen structure and sequence templates assumed known, model input [J1] | no | no: authors chose epitopes by hand using surface geometry and chemistry [J1] | partly: binary epitope vector (residues within 6 A, down-sampled), as in Boltz-1 pocket conditioning [J1] | no: CDR lengths sampled from empirical distributions; frameworks fixed [J1] | no: two off-target proteins screened in the lab [J1] |
| **mBER** ([bioRxiv 2025](https://www.biorxiv.org/content/10.1101/2025.09.26.678877v1), [repo](https://github.com/manifoldbio/mber-open)) | partly: target structure, automatically truncated to an epitope region, model input [K1] | no | no | partly: optional hotspots [K1] | partly: partially masked VHH framework sequence plus a NanoBodyBuilder2 template chosen by the user [K1] | no: all-against-all phage screen is an evaluation [K1] |
| **AgForce** ([arXiv 2605.21610](https://arxiv.org/abs/2605.21610)) | partly: antigen graph with frozen ESM-2 features, model input; antigen consistency loss [L1] | no (the antigen-fold split is an evaluation split) | unknown: "interface complementarity" and chemical features are named, definitions are in Appendix A.2, not in the text read [L1] | partly: epitope set with its own embedding and virtual-node links to the CDR [L1] | no: CDR design on a given framework | no |
| **DiffAb** ([NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/file/3fa7d76a0dc1179f1e98d1bc62403756-Paper-Conference.pdf)) | partly: antigen structure and antibody framework as bound complex, model input [M1] | no | no | no | no | no |
| **dyMEAN** ([arXiv 2302.00203](https://arxiv.org/abs/2302.00203)) | no: epitope plus incomplete antibody sequence only [N1] | no | no | partly: epitope residues, model input [N1] | no | no |
| **AbDiffuser** ([arXiv 2308.05027](https://arxiv.org/abs/2308.05027)) | unknown: main text conditions HER2 binders on a binder label from one antigen; antigen-conditioned CDR redesign is in Appendix N, not in the text read | no | no (antibody-side developability metrics such as CDR hydrophobicity and charge patches are used to evaluate samples, not as inputs) | no | no | no |
| **IgDiff** ([arXiv 2405.07622](https://arxiv.org/abs/2405.07622)) and **IgFlow** ([MLSB 2024](https://www.mlsb.io/papers_2024/IgFlow:_Flow_Matching_for_De_Novo_Antibody_Design.pdf)) | no: antigen-free variable-domain models; IgFlow lists antigen-aware design as future work | no | no | no | partly: CDR loops designed conditioned on a given framework, lengths fixed (IgDiff also changes the H3 length) [O1] | no |

Source tags.

- A1 to A4: Part A of this file (paper App. G.2, G.5; configs; model card).
- B1: BoltzGen paper, Sections 2, 3 (design specification language) and 6 (limitations), read through the link in the first column.
- C1: RFantibody README (Selecting a Target Site, Picking Hotspots, CDR lengths, Truncating your Target Protein) and Nature abstract (PubMed 41193805). The Nature paper body was not read.
- D1: Germinal bioRxiv v3 (Appendix A.1 and A.2) and README.
- E1: IgGM, Sections 1, 3.1.
- F1: TFDesign-sdAb page, Introduction and Results (Fig. 1).
- G1: JAM-2 report, Results and Supp. Fig. 5. G2: JAM preprint [bioRxiv 2025.01.21.633066](https://www.biorxiv.org/content/10.1101/2025.01.21.633066v1), overview section (search excerpt; the authors state they do not disclose method details).
- H1: Latent-X2, Sections 1, 3.
- I1: Chai-2 bioRxiv, Sections 2.1, 3.3, S2.1.
- J1: Origin-1, AbsciDiff featurization and Results 3.1.
- K1: mBER, Figure 1 and Results.
- L1: AgForce, Sections 3 and 4.
- M1: DiffAb, Sections 1, 3.4, 4.4.
- N1: dyMEAN, abstract and Section 8.
- O1: IgDiff and IgFlow abstracts and design-task sections.

### B.2 Systems added from the search (2024 to 2026) that touch one of the six inputs

These rows come from the Part C searches. Each was read in full text or in its repository unless marked.

| System (primary source) | 1 Whole antigen | 2 Topology | 3 Physicochemistry | 4 Chemical context | 5 Paratope shape | 6 Off-target as input |
|---|---|---|---|---|---|---|
| **Conditional sequence-structure integration** (Jamialahmadi et al.; [bioRxiv 2024.07.16.603820](https://www.biorxiv.org/content/10.1101/2024.07.16.603820v1)) | yes: GearNet encoding of the whole antigen, cross-attention into an antibody language model; no epitope needed | no | no | no | no | no |
| **GeoFlow-V3** (BioGeometry report; [PDF](https://open-res.biogeom.com/2025/geoflowv3/GeoFlow_V3_report_1117.pdf), search excerpt) | partly: noise-perturbed target-structure distance maps as conditioning | partly: optional pairwise contact or distance restraints | no | partly: epitope residue sets, subsampled during generation | partly: contact restraints can fix interface geometry; initial-guess seeding | no |
| **RAAD** ([arXiv 2501.00013](https://arxiv.org/abs/2501.00013), AAAI 2025) | yes: takes the complete antigen, not a given epitope; epitope found by a learned relation graph | no | no: node and edge geometry features only | no | no | partly: contrastive specificity loss that uses other antigens in the batch as negatives during ITA optimisation; SP-score uses non-target antigens |
| **AbFlow** ([arXiv 2602.07084](https://arxiv.org/abs/2602.07084), KDD 2026) | partly: epitope graph and epitope surface vertices | no | partly: MSMS surface vertices around the epitope injected as "geometric and chemical" information; explicit charge or hydrophobicity not stated | partly: epitope residues with surface vertices | partly: flow acts only on the CDR-H3 paratope; antibody sequence minus CDR-H3 given | no |
| **MIMOSA** ([bioRxiv 2026.09.24](https://www.biorxiv.org/content/10.64898/2026.09.24.753155v1)) | no | no | no: "chemistry" here means residue identities taken from a known cognate binder | no: the fixed identities sit on the antibody side, not in the antigen surroundings | partly: a user-supplied cognate-binder template sets residue identities and geometry for part of the paratope (one CDR, or dispersed over several CDRs); the rest is generated; inference-time constraint on RFantibody and BoltzGen | no |
| **ConformAb** ([bioRxiv 2025](https://www.biorxiv.org/content/10.1101/2025.11.12.688095v1)) | no | no | no | no | yes: guided discrete diffusion conforms the sequence to the CDR canonical class of a seed, six CDR classifiers as guidance; sequence only, no antigen | no |
| **Odin-Multi** ([bioRxiv 2026.09.08](https://www.biorxiv.org/content/10.64898/2026.09.08.749745v1), [repo](https://github.com/DigBioLab/odin_multi)) | partly: fixed on-target and off-target structures | no | no | no | no | yes: optional off-target structures with repulsive AF2-hallucination objectives; few off-targets, general binders (GPCR, toxin, pMHC), not antibodies |
| **Specificity-aware diffusion steering** ([arXiv 2610.00395](https://arxiv.org/abs/2610.00395), NeurIPS 2026) | partly: two conditions (desired and undesired complex) | no | no | no | no | yes: undesired target as a second condition in contrastive guidance on BoltzGen; one peptide-MHC pair, 64 binders, predicted ipTM only |
| **AlloGen** ([arXiv 2606.05474](https://arxiv.org/abs/2606.05474)) | partly: apo and holo target states | no | no | no | no | partly: undesired conformation as the negative state in a selectivity score used as guidance; not a proteome |
| **SOAPIA** ([ICML 2025 SIM workshop](https://openreview.net/forum?id=j0OpIG7leX)) | no | no | no | no | no | yes: Siamese decoy loss against off-target proteins steers a diffusion protein language model with tree search; peptides, 17 to 18 fusion oncoproteins; abstract read only |
| **GenCDR** ([bioRxiv 2026.09.06](https://www.biorxiv.org/content/10.64898/2026.09.06.749721v1)) | no: NanoGenCDR "uses no explicit antigen encoding"; antigen enters only through the co-folding reward | no | no | no | no | no |
| **AAMFM** ([arXiv 2607.20057](https://arxiv.org/abs/2607.20057)) | partly: "geometric interfaces and epitope annotations" through a cross-modal adapter; abstract read only | no | unknown | partly: epitope annotations | no | no |

---

## Part C. Per-input prior-art search

Search date 2026-10-06. Sources searched: arXiv (through alphaXiv, 18 queries), bioRxiv and medRxiv and journals (through Exa 9, Firecrawl research search 6, Consensus 4, Parallel 2 queries; the bioRxiv server tool has no keyword search and was used for one DOI lookup), PubMed (6 queries, four of which returned nothing; PubMed handles long natural-language queries badly), PMC and journal sites (Nature, Science, Cell Discovery, ICLR proceedings) through page reads, GitHub repositories and documentation. Every query is listed in Part E. Patents were not searched.

How to read the verdicts. They follow the required form: "prior art exists", "partly covered (which part)", or "no direct prior art found in the sources searched". A "no direct prior art" verdict is a statement about this search only.

How each hit was read: "full" means the full text or full repository text was read and searched; "report" means a structured summary of the paper was read; "abstract" means only the abstract or a search excerpt was read. Only "full" and "report" readings support claims about method details.

### C.1 Input 1: the whole antigen (sequence and structure), not only epitope residues

Queries aimed at this input: 7 (Q20 to Q24, Q44, Q45).

| Closest prior art | Year | What it conditions on | Read | Link |
|---|---|---|---|---|
| Conditional sequence-structure integration (Jamialahmadi, Chamankhah, Kohandel, Ghodsi) | 2024 (bioRxiv) | A pre-trained structural encoder (GearNet) encodes the whole antigen, sequence and conformation. Its output enters an antibody language model through cross-attention. No epitope and no docked framework are needed. Sequence output only. | full | [bioRxiv 2024.07.16.603820](https://www.biorxiv.org/content/10.1101/2024.07.16.603820v1) |
| RAAD, relation-aware equivariant graph network | 2025 (AAAI) | The complete antigen as graph input. No epitope is given. The antigen-antibody interaction graph is updated during generation. | full | [arXiv 2501.00013](https://arxiv.org/abs/2501.00013) |
| AgForce | 2026 | Antigen structure graph plus frozen ESM-2 features, epitope set with its own embedding. Shows that earlier models largely ignore the antigen. | full | [arXiv 2605.21610](https://arxiv.org/abs/2605.21610) |
| IgGM | 2025 (ICLR) | Antigen structure and an antibody framework sequence; epitope sequence and contact map when given; language-model sequence features. | full | [ICLR PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/fa5b423e24b442180bcd4e13ae75a27f-Paper-Conference.pdf) |
| AAMFM | 2026 | Antigen context with "geometric interfaces and epitope annotations" through a cross-modal adapter. | abstract | [arXiv 2607.20057](https://arxiv.org/abs/2607.20057) |
| Proteina-Complexa | 2026 | Atom37 structure and sequence of a target crop (not the whole antigen in training). | full | [arXiv 2603.27950](https://arxiv.org/abs/2603.27950) |

Related, not antibody models. PepEDiff (2026) generates peptide binders in the latent space of a protein embedding model, given the target receptor sequence and its pocket residues ([arXiv 2601.13327](https://arxiv.org/abs/2601.13327), abstract). MAGE (Cell 2025) is a sequence-based language model fine-tuned to generate paired antibody sequences "against targets of interest" ([PubMed 41192421](https://pubmed.ncbi.nlm.nih.gov/41192421/), abstract; how the target is encoded was not read). BOND-PEP (Adv Sci 2026) builds a protein-centric representation of the query protein by bipartite message passing for peptide binders ([PubMed 42598742](https://pubmed.ncbi.nlm.nih.gov/42598742/), abstract).

What the closest work does not do. The 2024 preprint above uses a whole-antigen structure-encoder embedding as the only antigen channel and generates sequences only. No hit uses such a whole-antigen embedding next to epitope tokens in an antibody or nanobody generator that also builds the 3D complex. AgForce reports "antigen blindness" for five earlier architectures: predictions barely change when the antigen is removed. A claim that the antigen is an input is therefore weak without an antigen-swap or antigen-removal test.

What stays open for Omniverso: (1) a whole-antigen embedding as its own channel next to epitope tokens in a structure-generating model; (2) evidence that the model uses it (antigen swap, antigen removal, shuffled-epitope controls); (3) both VHH and Fv with a free framework.

Verdict: **prior art exists** for a whole-antigen embedding as the conditioning channel of an antibody sequence generator (Jamialahmadi et al. 2024) and for whole-antigen structure input (RAAD, IgGM, AgForce). Partly covered for the Omniverso setting: a whole-antigen embedding used together with epitope tokens in an epitope-conditioned, structure-generating VHH and Fv model: no direct prior art found in the sources searched (alphaXiv, bioRxiv through Exa and Firecrawl, PubMed, Consensus; queries Q20 to Q24, Q44, Q45).

### C.2 Input 2: topology of the antigen

Reading used: three readings were searched. (a) A fold-class label such as CATH C, A, T for the antigen or the binder. (b) Domain architecture of the antigen. (c) Contact topology, meaning an antigen contact map or interface contact graph as input.

Queries aimed at this input: 6 (Q25 to Q29, Q45).

| Closest prior art | Year | What it conditions on | Read | Link |
|---|---|---|---|---|
| Proteina | 2025 (ICLR) | Hierarchical CATH fold-class labels for backbone generation; classifier-free guidance on them. | abstract | [cited in the Complexa README](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/README.md); abstract seen in a Consensus listing |
| Proteina-Complexa | 2026 | CAT label embedding in a separate binder model; C-level labels shown for generation. | full | [arXiv 2603.27950](https://arxiv.org/abs/2603.27950) |
| FoldCraft | 2025 (bioRxiv) | A user-defined binder fold through a contact-map similarity loss in AF2-Multimer hallucination; includes VHH design against four targets. | abstract | [bioRxiv 2025.07.02.662497](https://www.biorxiv.org/content/10.1101/2025.07.02.662497v1) |
| ConTact | 2026 | Contact-gated antigen features: an explicit CDR to antigen contact-prediction stage. This is contact topology of the interface. | abstract | [arXiv 2605.21600](https://arxiv.org/abs/2605.21600) |
| BOND-PEP | 2026 | "Topology-conditioned decoding" for peptide binders; the meaning of topology was not read. | abstract | [PubMed 42598742](https://pubmed.ncbi.nlm.nih.gov/42598742/) |

Notes. CHIMERA-Bench and AgForce hold out whole antigen folds as a test split. That uses fold as a split rule, not as an input ([arXiv 2603.13431](https://arxiv.org/abs/2603.13431), abstract). Teddymer in Complexa is built from TED domain annotations. That is training-data construction, not a conditioning input. In TFDesign-sdAb, "topology-aware training" refers to joint framework and CDR optimisation.

What stays open for Omniverso: the fold class or domain architecture of the antigen as an input to an antibody generator, and the antigen contact map as a separate channel next to the epitope.

Verdict: **partly covered.** Binder fold class as a label exists (Complexa, Proteina, FoldCraft). Interface contact topology as an explicit stage exists (ConTact). Antigen fold class or domain architecture as an input to an antibody or nanobody generator: no direct prior art found in the sources searched (queries Q25 to Q29, Q45).

### C.3 Input 3: physicochemical properties of the antigen and epitope

Queries aimed at this input: 7 (Q30 to Q35, Q39).

| Closest prior art | Year | What it conditions on | Read | Link |
|---|---|---|---|---|
| RFD2-MI (RoseTTAFold Diffusion 2 for molecular interfaces) | 2025 (bioRxiv; PubMed 2025) | A per-token 1D feature tensor: amino-acid identity (one-hot), secondary-structure tokens, motif flags, hotspot and anti-hotspot masks, solvent accessibility (RASA), and user-supplied conditions. Designed for protein, ligand and phosphorylated-peptide targets. Not an antibody model. | full (Methods and Results excerpts) | [bioRxiv 2025.09.29.678898](https://www.biorxiv.org/content/10.1101/2025.09.29.678898v2), [PubMed 41256494](https://pubmed.ncbi.nlm.nih.gov/41256494/) |
| SurfDesign | 2026 | A molecular surface as a point set with normals and per-point hydrophobicity, hydrogen-bond potential and charge; sequence design, evaluated on binder and enzyme tasks. | report | [arXiv 2606.07567](https://arxiv.org/abs/2606.07567) |
| MaSIF and MaSIF-seed | 2023 (Nature) | Learned surface fingerprints of geometric and chemical features used to find and design interface patches and seeds. Search and grafting, not a generator. | full (intro and design strategy) | [PMC10131520](https://pmc.ncbi.nlm.nih.gov/articles/PMC10131520/) |
| AbFlow | 2026 (KDD) | Epitope surface vertices (MSMS) injected through a surface encoder; the text says "geometric and chemical information" without listing charge or hydrophobicity. | full | [arXiv 2602.07084](https://arxiv.org/abs/2602.07084) |
| Proteina-Complexa | 2026 | Search-time rewards for interface hydrophobicity, shape complementarity, hydrogen bonds, optional electrostatics; heavy-atom charge for ligand targets. | full | [CONFIGURATION_GUIDE](https://github.com/NVIDIA-BioNeMo/Proteina-Complexa/blob/HEAD/docs/CONFIGURATION_GUIDE.md) |

Also seen. ConTact learns "surface complementarity fingerprints" inside its architecture (abstract only). AbGaze encodes distance, direction and surface-normal orientation of the antigen surface relative to antibody residue frames, which is geometry without a chemistry channel (abstract only, [arXiv 2609.35296](https://arxiv.org/abs/2609.35296)). RFantibody and Origin-1 leave epitope choice to the user, with advice on hydrophobic and charged sites in the README. JAM-2 analysed epitope hydrophobicity (SAP score) and polarity after the fact and found that binders were more likely on hydrophobic, less polar epitopes (Supp. Fig. 5 of the [report](https://nabla-public.s3.us-east-1.amazonaws.com/2025_Nabla_JAM2.pdf)). That is a result a conditioning input could use.

Glycans. Two searches (Q31 alphaXiv, Q33 PubMed) found no generative antibody method that takes antigen glycans as input. RFD2-MI states that the approach could extend to glycosylation (excerpt read). The Complexa wet-lab paper designs binders to a free pentasaccharide as a ligand target, not to glycans on a protein ([bioRxiv](https://www.biorxiv.org/content/10.64898/2026.09.12.751118v1)). RFantibody advises that sites with nearby glycans are hard ([README](https://github.com/RosettaCommons/RFantibody)).

What stays open for Omniverso: explicit per-residue charge, hydrophobicity, polarity and electrostatic channels of the antigen (and glycan occupancy) in an antibody or nanobody generator, with an ablation that holds the structure fixed and removes the channels.

Verdict: **partly covered.** Per-residue feature channels (identity, solvent accessibility) and region masks exist in a general binder model (RFD2-MI). Surface chemistry conditions sequence design (SurfDesign) and fingerprint-guided search (MaSIF). For antibody or nanobody generators: no direct prior art found in the sources searched for antigen charge, hydrophobicity or electrostatics as inputs, and none for glycans (queries Q30 to Q35, Q39).

### C.4 Input 4: chemical context and surroundings of the epitope (the amino acids around it)

Queries aimed at this input: 6 (Q32, Q36 to Q39, Q46).

| Closest prior art | Year | What it conditions on | Read | Link |
|---|---|---|---|---|
| RFD2-MI | 2025 | Residue-identity channel for target tokens, hotspot masks, anti-hotspot masks (residues far from the binder), and graded "hotspot values" that encode local contact density within 10 A. | full | [bioRxiv](https://www.biorxiv.org/content/10.1101/2025.09.29.678898v2) |
| BoltzGen | 2025 | Target residues flagged binding or not-binding; the model places design residues near the first and away from the second. | full | [paper](https://pure.mpg.de/rest/items/item_3694424/component/file_3694425/content) |
| MIMOSA | 2026 | Residue identities and geometry of a known cognate binder's hotspot residues, used as constraints at inference on RFantibody and BoltzGen. The fixed identities are on the antibody side. | full | [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.09.24.753155v1) |
| AgForce | 2026 | Epitope residues with a dedicated embedding; virtual nodes link epitope and CDR; ESM-2 features. | full | [arXiv 2605.21610](https://arxiv.org/abs/2605.21610) |
| Proteina-Complexa, RFantibody, Latent-X2, Chai-2, mBER, Germinal | 2025 to 2026 | Hotspot or epitope flags on target residues, with residue identity available only through the structure or sequence tokens. | full | see Part B |

What the closest work does not do. No hit gives the model an explicit descriptor of the residue-type composition around the epitope (a neighbourhood histogram or microenvironment vector) as a separate input. In the models above the surroundings are implicit in the target tokens. Search Q36 and Q38 (epitope microenvironment, residue types around the epitope) returned epitope prediction and antibody CDR papers; none made the surroundings an explicit condition.

What stays open for Omniverso: an explicit neighbourhood descriptor next to the epitope tokens, and anti-epitope or "avoid this patch" flags in an antibody generator (BoltzGen and RFD2-MI have them for general binders).

Verdict: **partly covered.** Residue identity of the target, hotspot flags and negative-region flags exist (RFD2-MI, BoltzGen). An explicit surroundings descriptor as a separate input: no direct prior art found in the sources searched (queries Q32, Q36 to Q39, Q46).

### C.5 Input 5: 3D topology of the paratope (user-set shape of the binding site)

Queries aimed at this input: 6 (Q14 to Q19).

| Closest prior art | Year | What it conditions on | Read | Link |
|---|---|---|---|---|
| MIMOSA | 2026 | A user-supplied cognate-binder template sets residue identities and geometry for part of the paratope: a contiguous motif in one CDR, or dispersed hotspots across CDRs. Inference-time steering of RFantibody and BoltzGen. Wet-lab hit rates of 20 to 26% on three targets are reported. | full | [bioRxiv 2026.09.24.753155](https://www.biorxiv.org/content/10.64898/2026.09.24.753155v1) |
| ConformAb | 2025 (bioRxiv) | Guided discrete diffusion keeps a seed's CDR canonical classes (six CDR classifiers act as guidance). Sequence design for lead optimisation; no antigen input. | full | [bioRxiv](https://www.biorxiv.org/content/10.1101/2025.11.12.688095v1) |
| Latent-X2, RFantibody, Chai-2, Germinal, mBER | 2025 to 2026 | Framework template or sequence choice plus CDR length ranges (RFantibody, Latent-X2, Chai-2) or fixed CDR lengths (Germinal). Loop shape is not set. | full | see Part B |
| RosettaAntibodyDesign | 2018 (manual) | CDR cluster library; the user chooses which CDRs are designed, which clusters are allowed, kinked-only H3, and paratope-epitope site constraints. Not a deep generative model. | manual page excerpt | [Rosetta documentation](https://new.rosettacommons.org/docs/latest/application_documentation/antibody/RosettaAntibodyDesign) |
| SurfDesign | 2026 | A target molecular surface as the condition for sequence design. General proteins, not antibodies. | report | [arXiv 2606.07567](https://arxiv.org/abs/2606.07567) |

Also seen. AbFlow generates only the CDR-H3 "paratope" with a flow and propagates it through the antibody; the shape is an output, not a user input ([arXiv 2602.07084](https://arxiv.org/abs/2602.07084)). BoltzGen and RFD2-MI accept secondary-structure labels for designed residues. AbDesign and AbDock (bioRxiv 2023) take a known paratope-epitope interface as input for CDR design and dock a paratope sequence onto an epitope pocket ([Exa excerpt](https://exa.ai/library/publication/r5677qbkp4c), not read in full). IgFlow and IgDiff condition CDR loops on a given framework with lengths fixed or changed by the user ([IgDiff arXiv 2405.07622](https://arxiv.org/abs/2405.07622)).

What stays open for Omniverso: a user-drawn 3D shape for the binding site (a pocket or surface descriptor, or a loop-geometry class per CDR) as a conditioning input that holds for VHH and Fv with a free framework, with a test that the generated paratope follows the requested shape.

Verdict: **partly covered.** Length and framework choice (several systems), canonical-class guidance on sequences (ConformAb), and a motif-level paratope template (MIMOSA) exist. A user-set 3D shape or surface of the whole binding site as a generator input: no direct prior art found in the sources searched (queries Q14 to Q19).

### C.6 Input 6: self-proteome-aware regime (host proteome or off-target panel as a generation-time input)

Queries aimed at this input: 10 (Q1 to Q7, Q41 to Q43).

| Closest prior art | Year | What it conditions on and how | Read | Link |
|---|---|---|---|---|
| Odin-Multi | 2026 (bioRxiv, Sept 9) | One or more fixed on-target structures and, optionally, off-target structures. AlphaFold2 hallucination with attractive objectives for on-targets and repulsive objectives for off-targets. Panels of a few structures (class B GPCR pairs, toxin pairs, pMHC pairs). General binders, not antibodies. | full | [bioRxiv 2026.09.08.749745](https://www.biorxiv.org/content/10.64898/2026.09.08.749745v1), [repo](https://github.com/DigBioLab/odin_multi) |
| Specificity-aware diffusion steering | 2026 (arXiv, Sept 30) | A desired and an undesired target as two conditions; contrastive guidance on BoltzGen with a likelihood-ratio gate and SMC. Tested on one peptide-MHC pair with 64 binders and predicted ipTM only. | full | [arXiv 2610.00395](https://arxiv.org/abs/2610.00395) |
| SOAPIA | 2025 (ICML SIM workshop) | A Siamese model with a log-sum-exp decoy loss against off-target proteins steers a diffusion protein language model through tree search. Peptides against fusion oncoproteins. | abstract | [OpenReview](https://openreview.net/forum?id=j0OpIG7leX) |
| RAAD | 2025 (AAAI) | A contrastive specificity loss that uses other antigens in the batch as negatives during iterative optimisation; SP-score over non-target antigens. | full | [arXiv 2501.00013](https://arxiv.org/abs/2501.00013) |
| Liu et al., pMHC-I binders | 2025 (Science) | Closely related peptides from the human proteome presented by the same HLA were used to select designs (delta pAE between on-target and off-target predictions). Selection after generation. | full (Results) | [PMC11623666](https://pmc.ncbi.nlm.nih.gov/articles/PMC11623666/) |

Also seen. AlloGen (2026) uses an undesired receptor conformation as the negative state in a differentiable selectivity score, applied as reranking or guidance on peptide binders ([arXiv 2606.05474](https://arxiv.org/abs/2606.05474), full). Chamaileon (2026) models multi-target and multi-state binder design ([arXiv 2607.23518](https://arxiv.org/abs/2607.23518), abstract). Chai-2 can be prompted with several targets at once; the reported case asks for binding to both human and cyno homologs, which is positive cross-reactivity ([bioRxiv](https://www.biorxiv.org/content/10.1101/2025.07.05.663018v1), full). BoltzGen names classifier-free guidance toward one target and away from off-targets as a possible extension, and screens against human serum albumin after design ([paper](https://pure.mpg.de/rest/items/item_3694424/component/file_3694425/content), full). The Complexa wet-lab study measures cross-reactivity across 127 targets by phage display as an evaluation ([bioRxiv](https://www.biorxiv.org/content/10.64898/2026.09.12.751118v1), full). mBER measures all-against-all binding for 1,153,241 designs and 145 targets, and SEPIA pairs 26 million on- and off-target affinities with designed VHH-epitope pairs; both are data, not generation inputs ([mBER](https://www.biorxiv.org/content/10.1101/2025.09.26.678877v1), [SEPIA](https://www.biorxiv.org/content/10.64898/2026.04.17.719295v1), full). The Aiki-GeNano nanobody generator ranks DPO training pairs by a composite that includes selectivity from mRNA-display data ([bioRxiv 2026.04.28.721526](https://www.biorxiv.org/content/10.64898/2026.04.28.721526v1), abstract only).

Scale and format. Every generation-time method found handles a handful of explicit off-targets, and none of the antibody generators found (Complexa, BoltzGen, RFantibody, Germinal, IgGM, Latent-X2, Chai-2, Origin-1, JAM-2, mBER) takes an off-target as input. The specificity-aware steering work from MIT uses BoltzGen as its base generator, so the step to an antibody scaffold is short.

Unresolved item from the notes: "BindCraft2 (detarget)". No primary text for a BindCraft negative-target option was found (queries Q5, Q6, Q42). The BindCraft wiki has a tip that an off-target site on the same protein can be mutated to lysines (search snippet only). Unverified.

What stays open for Omniverso: a panel of tens to thousands of host proteins (a proteome-derived panel with paralog neighbours) as a generation-time condition or guidance term for antibody and nanobody generators, with a family-clustered test of off-target margin at matched forbidden-hit rate.

Verdict: **prior art exists** for generation-time off-target steering (Odin-Multi, specificity-aware diffusion steering, SOAPIA, RAAD), in small panels and for non-antibody binders. Proteome-scale panel as a generation-time input for antibody or nanobody generators: no direct prior art found in the sources searched (queries Q1 to Q7, Q41 to Q43).

### C.7 Summary of verdicts

| # | Input | Verdict | Closest prior art |
|---|---|---|---|
| 1 | Whole antigen | prior art exists for a whole-antigen embedding in antibody sequence generation (2024) and for whole-antigen structure input; combination with epitope tokens in a structure-generating VHH and Fv model: no direct prior art found in the sources searched | Jamialahmadi et al. 2024, RAAD 2025, AgForce 2026, IgGM 2025 |
| 2 | Topology | partly covered: binder fold class and interface contact topology exist; antigen fold class or domain architecture for antibody generators: no direct prior art found in the sources searched | Complexa and Proteina (CATH), FoldCraft 2025, ConTact 2026 |
| 3 | Physicochemistry | partly covered: per-residue feature channels and surface chemistry exist for general binders and sequence design; for antibody generators and for glycans: no direct prior art found in the sources searched | RFD2-MI 2025, SurfDesign 2026, MaSIF 2023 |
| 4 | Chemical context | partly covered: residue identity, hotspot and negative-region flags exist; explicit surroundings descriptor: no direct prior art found in the sources searched | RFD2-MI 2025, BoltzGen 2025, MIMOSA 2026 |
| 5 | Paratope shape | partly covered: length, framework, canonical-class guidance, motif-level template exist; user-set 3D shape of the whole binding site: no direct prior art found in the sources searched | MIMOSA 2026, ConformAb 2025, Latent-X2 2025 |
| 6 | Self-proteome | prior art exists for off-target steering at small scale (non-antibody); proteome-scale panel for antibody generators: no direct prior art found in the sources searched | Odin-Multi 2026, steering paper 2026, SOAPIA 2025, RAAD 2025 |

---

## Part D. The combination

### D.1 Does one published system condition on three or more of the six inputs?

Two readings are needed. "Loose" counts a cell marked partly in Part B. "Strict" counts only an explicit, dedicated channel for the input (marked yes in Part B).

| Reading | Systems found | Inputs covered |
|---|---|---|
| Loose (three or more partly) | Proteina-Complexa | 1, 2, 3, 4 (inputs 2 and 3 are weak: a binder fold label, and search-time rewards only) |
| | AbFlow | 1, 3, 4, 5 (epitope surface vertices; flow acts on CDR-H3) |
| | GeoFlow-V3 (company report, excerpt) | 1, 2, 4, 5 (contact and distance restraints) |
| | Chai-2 | 1, 4, 5, 6 (input 6 is positive multi-target prompting only) |
| | RFantibody, Germinal, Latent-X2, mBER, BoltzGen | 1, 4, 5 (target structure, epitope or hotspot flags, framework and CDR lengths) |
| | RFD2-MI (general binders, not antibodies) | 3, 4, plus secondary-structure tokens and placement |
| Strict (three or more yes) | none found | |

In short. The common epitope-conditioned antibody generators already sit at three inputs in the loose reading, through target structure, epitope flags and a framework with CDR lengths. No system found has a dedicated channel for three or more of the six inputs. Inputs 2, 3 and 6 are the thinnest for antibody generators: no antibody generator found conditions on antigen fold or domain architecture, on antigen charge, hydrophobicity or glycans, or on an off-target panel.

Closed systems are a limit on this table. Chai-2, Latent-X2, JAM-2 and Origin-1 do not describe their architectures. Cells marked no for them mean "not documented", and a closed system could condition on more than it states.

### D.2 What combination claim is left, and its limits

Statement in the required form. Within the databases, date range and search strategy recorded in Part E (searched 2026-10-06, no patents), no prior work was identified that jointly combines, in one antibody and nanobody generator with a free framework: a whole-antigen embedding next to epitope tokens, an antigen topology input, per-residue physicochemical channels including glycans, an explicit epitope-surroundings descriptor, a user-set paratope shape, and a panel of host or off-target proteins as a generation-time input.

Limits of that statement.

1. Each piece has partial prior art. A whole-antigen embedding for antibody sequence generation (Jamialahmadi et al. 2024). Residue identity, solvent accessibility and anti-hotspot channels (RFD2-MI 2025). A motif-level paratope template (MIMOSA 2026). Off-target steering at generation time (Odin-Multi 2026, the MIT steering paper 2026, SOAPIA 2025). So the claim is about the combination, and it holds only if the combined model is shown to use each channel.
2. Antibody models often ignore the antigen. AgForce reports that five earlier architectures change little when the antigen is removed. The claim needs antigen-swap, epitope-shuffle and channel-ablation results, with a co-folder that did not train on the same data.
3. The field moves fast. Three of the closest items (Odin-Multi, MIMOSA, the steering paper) were posted between 2026-09-09 and 2026-09-30. A rerun before submission is needed.
4. Closed models may already hold some inputs. Part B marks these as unknown.
5. Free framework is itself partly covered: IgGM takes framework sequence and adapts framework structure, TFDesign-sdAb redesigns framework and CDR residues for a new function, JAM-2 generates CDRs plus a few framework 2 and 3 contact residues, and mBER lets the user unmask framework positions. Chai-2, Latent-X2, RFantibody, Germinal and BoltzGen fix the framework.
6. Compared with Proteina-Complexa. Complexa lacks inputs 5 and 6 and has no antibody task, so "enhancing Complexa" is a fair framing for those two. Inputs 1 to 4 are present in a weaker form in Complexa and must be shown to add accuracy on antibody targets.
7. The notes' wording "This whole software is defensibly novel" is not supported as a bare claim by this search. The supportable form is a system and benchmark claim: the combination, with measured gains, on held-out antigens.

### D.3 Items the notes flagged as unresolved

| Item | Result | Source |
|---|---|---|
| JAM-2 framework-residue claim | Resolved. The JAM-2 report says it "generates the full set of CDRs (IMGT definition), along with a small number of adjacent framework 2 and 3 residues that contact the antigen", and the authors speculate that these residues stabilise the CDRs. So JAM-2 designs CDRs plus a few framework contact residues. Whether the other framework positions are fixed, germline-derived or sampled is not stated in the text read (unverified). The report is a company document, not peer reviewed, and the JAM preprint says method details are not disclosed. | [JAM-2 report](https://nabla-public.s3.us-east-1.amazonaws.com/2025_Nabla_JAM2.pdf), [JAM preprint](https://www.biorxiv.org/content/10.1101/2025.01.21.633066v1) |
| How AbFlow uses optimal transport | Resolved from the arXiv text. AbFlow aligns the initialised paratope coordinates to the ground truth with Kabsch alignment, then applies residue-level Hungarian matching on C-alpha distances, then uses a linear path X_t = sigma_t X0 + t X1 in a one-step, paratope-restricted flow. That is a deterministic assignment, not an entropic or learned transport plan. The words "leverages optimal transport" appear in the KDD abstract listed by Consensus, not in the arXiv abstract. | [arXiv 2602.07084](https://arxiv.org/abs/2602.07084), [ACM DOI 10.1145/3770854.3780296](https://doi.org/10.1145/3770854.3780296) (abstract seen in a Consensus listing) |
| Chai-2 architecture | Still not described at layer level. The design module Chai-2d is "an all-atom generative protein model framework" citing Chu et al. 2024 (PNAS) and Qu et al. 2024 (P(all-atom)); the folding module Chai-2f "follows a similar architecture as Chai-1". The later whitepaper on full-length mAbs adds no architecture text in the passages searched. | [Chai-2 bioRxiv, Supplement S2](https://www.biorxiv.org/content/10.1101/2025.07.05.663018v1), [mAb whitepaper](https://www.biorxiv.org/content/10.1101/2025.11.29.691346v2) |
| IgGM as "free-framework" prior art (new point) | Framework sequence is an input and framework structure is adapted jointly. So IgGM is free in structure, fixed in sequence. | [IgGM, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/fa5b423e24b442180bcd4e13ae75a27f-Paper-Conference.pdf) |
| BindCraft2 "detarget" (notes, section 3) | Not resolved. No primary text found for a BindCraft negative-target option. | Queries Q5, Q6, Q42 |

---

## Part E. Search log

Search date 2026-10-06. Evidence cut-off: pages as read on that date. Dates in the filter column are the filters passed to the tool. "Results read" counts titles with abstract or excerpt seen in the result list, not full papers. Queries Q1 to Q46 are searches. The second table lists direct reads of full texts and repositories.

### E.1 Searches

| ID | Query | Tool | Date range or filter | Results read | Useful hits |
|---|---|---|---|---|---|
| Q1 | off-target / negative design / specificity / proteome in generative antibody or binder design | alphaXiv discover_papers | from 2024-06-01, recency | 10 | 2610.00395 (specificity-aware steering), 2501.00013 (RAAD), 2606.05474 (AlloGen), 2605.21610 (AgForce) |
| Q2 | anti-target, specificity-conditioned, cross-reactivity, polyspecificity binder design | alphaXiv discover_papers | from 2024-06-01, recency | 10 | 2610.00395, 2606.05474, 2605.06720 |
| Q3 | de novo antibody or nanobody generative model with negative design against off-target proteins or whole proteome during generation | Exa web_search_exa | none | 6 | Germinal v3, Origin-1, BoltzGen (pure.mpg.de), GenCDR, Aiki-GeNano, MMDesign, Human Bindome |
| Q4 | (antibody OR nanobody) AND (generative OR diffusion) AND (off-target OR specificity OR cross-reactivity) AND design | PubMed search_articles + get_article_metadata | 2024/06 to 2026/10 | 20 titles read | 3 of 20 relevant (RFantibody Nature, Cell LLM paired-chain, Nat Commun epitope-specific antibodies); rest ADC/review noise |
| Q5 | Odin-Multi 2026; SOAPIA 2025; SEPIA 26 million on/off-target; BindCraft 2 detarget | Parallel web_search | none | 10 | Odin-Multi bioRxiv, SOAPIA (ICML SIM workshop), SEPIA bioRxiv, IPI page |
| Q6 | detarget, BindCraft, negative design, off-target, binder | alphaXiv discover_papers | from 2024-01-01 | 9 | Chamaileon 2607.23518, SurfSpec, SpecOpt, AlloGen |
| Q7 | SOAPIA, Odin, SEPIA, specificity, off-target, antibody | alphaXiv discover_papers | from 2025-01-01, recency | 10 | AbGaze 2609.35296, 2607.20057, ABOPD, pCoMole |
| Q8 | IgGM, JAM-2, Latent-X2, IgFlow, IgDiff, DiffAb, antibody design | alphaXiv discover_papers | from 2023-01-01 | 8 | Latent-X2 2512.20263, Latent-Y, AbFlow 2602.07084, IgDiff 2405.07622 |
| Q9 | IgGM / TFDesign-sdAb / JAM-2 / Chai-2 primary sources | Parallel web_search | none | 10 | IgGM ICLR PDF, IgGM2 bioRxiv, JAM-2 PDF, Origin-1 openreview |
| Q10 | mBER controllable de novo antibody design | Exa web_search_exa | none | 4 | mBER bioRxiv + GitHub |
| Q11 | IgFlow, DiffAb primary text | Exa web_search_exa | none | 5 | IgFlow MLSB, IgDiff arXiv, DiffAb NeurIPS PDF |
| Q12 | IgFlow, flow matching, antibody CDR design, DiffAb | alphaXiv discover_papers | from 2022-01-01 | 10 | dyAb 2503.01910, AbFlow, ConTact 2605.21600, 2506.20957 |
| Q13 | TFDesign-sdAb single-domain antibody design | PubMed search_articles | from 2025 | 0 | none (query mistaken; used Nature page instead) |
| Q14 | paratope, conditioned, CDR loop geometry, canonical class (antibody generation) | alphaXiv discover_papers | from 2023-01-01 | 8 | AbFlow, ConTact, AbGaze, Tokenizing Loops 2509.08707 |
| Q15 | binder or antibody design conditioned on pocket shape, shape complementarity, surface geometry | alphaXiv discover_papers | from 2023-01-01 | 13 | SurfDesign 2606.07567, TorchCraft, Chamaileon, AlloGen |
| Q16 | antibody design with user-specified CDR loop conformation or canonical cluster as input condition | Exa web_search_exa | none | 5 | RosettaAntibodyDesign manual, AbDesign/AbDock (bioRxiv 2023), IgDiff, SCALOP |
| Q17 | antibody design conditioned on paratope geometry or CDR canonical class (generative) | Firecrawl research_search_papers | from 2023-01-01 | 10 | MIMOSA, ConformAb, AbFlow, AntibodyFlow, Kukulu, IgGM2 |
| Q18 | generative antibody design conditioned on CDR canonical structure or paratope shape | Consensus search | from 2023 | 10 | ConformAb, RFantibody Nature, AbFlow, Germinal NBT 2026, CHIMERA-Bench |
| Q19 | antibody design with user-supplied structural templates or motifs for the binding site (paratope motif scaffolding) | alphaXiv discover_papers | from 2024-06-01, recency | 10 | TorchCraft, ConTact, EasyNano, Retrieval-augmented diffusion 2410.15040 |
| Q20 | antibody or nanobody generation conditioned on the whole antigen rather than only epitope residues | alphaXiv discover_papers | from 2023-06-01 | 7 | AAMFM 2607.20057, AgForce, AbGaze, ConTact (RAAD found in Q1) |
| Q21 | antigen language-model or structure embedding as conditioning for antigen-specific antibody generation | alphaXiv discover_papers | from 2023-06-01 | 10 | AAMFM, EpiFormer, EvoStruct |
| Q22 | generation of antigen-specific antibodies using antigen sequence or structure embedding as condition for an LLM | Firecrawl research_search_papers | from 2024-01-01 | 8 | Conditional Sequence-Structure Integration (bioRxiv 2024), AAMFM, PALM-H3 (Nat Commun 2024), peleke-1, IgBlend |
| Q23 | antibody generation conditioned on antigen sequence using protein language model, whole antigen as input | Consensus search | from 2024 | 6 | MAGE (Cell 2025 and bioRxiv), PALM-H3, p-IgGen, IgBert |
| Q24 | antigen-conditioned antibody generation language model antigen sequence | PubMed search_articles | 2024/01 to 2026/10 | 0 | none (term "antigen-conditioned" too narrow) |
| Q25 | binder or antibody generation conditioned on fold class, CATH, topology | alphaXiv discover_papers | from 2023-01-01 | 10 | Complexa, TorchCraft, AlloGen, Chamaileon, TD3B |
| Q26 | antibody design using antigen fold, domain architecture or contact topology as conditioning signal | alphaXiv discover_papers | from 2023-01-01 | 8 | ConTact, AgForce, TopoBind (prediction), EpiFormer |
| Q27 | topology-conditioned or fold-specified de novo binder design, fold class guidance | Firecrawl research_search_papers | from 2023-06-01 | 8 | FoldCraft (bioRxiv 2025.07.02.662497), SeedProteo, beta-pairing RFdiffusion (Nat Commun 2026), BoltzGen |
| Q28 | (CATH OR fold class OR topology) AND conditioned AND (binder OR antibody) AND generative | PubMed search_articles + get_article_metadata | 2023 to 2026/10 | 4 read | BOND-PEP (Adv Sci 2026); rest not relevant |
| Q29 | CATH fold class conditioned protein structure generation binder topology guidance | Consensus search | from 2023 | 5 | Proteina (fold class conditioning), FoldCraft, CATH 2024, Complexa |
| Q30 | generative antibody/binder design conditioned on electrostatic potential, hydrophobicity or charge of target surface or epitope | alphaXiv discover_papers | from 2023-01-01 | 0 | none |
| Q31 | glycan-aware antibody or binder generation, glycans as input or constraint | alphaXiv discover_papers | from 2023-01-01 | 10 | none on glycans (AAMFM, AbGaze, AgForce, ABOPD returned as general) |
| Q32 | molecular surface fingerprints MaSIF patch descriptors conditioning generative design of binders or antibodies | Firecrawl research_search_papers | from 2023-01-01 | 8 | MaSIF-seed (Nature 2023), neosurfaces (Nature 2025), SurfBind, AutoBinder Agent |
| Q33 | glycan shield antibody design deep learning epitope glycosylation generative | PubMed search_articles | 2023 to 2026/10 | 0 | none (query too strict) |
| Q34 | diffusion/flow binder design conditioned on per-residue chemical features (charge, polarity, hydrophobicity) of the target | alphaXiv discover_papers | from 2024-01-01 | 9 | SurfDesign, A-CODE, PepEDiff, Chamaileon |
| Q35 | electrostatic complementarity or charge-aware guidance in generative antibody and binder design | Consensus search | from 2023 | 5 | none relevant for generation (Trp oxidation electrostatics paper; Germinal NBT; RFantibody; reviews) |
| Q36 | epitope microenvironment, residue environment, hotspot residue identity conditioning antibody generation | alphaXiv discover_papers | from 2023-01-01 | 8 | ConTact, AbGaze, EasyNano |
| Q37 | binder or antibody design guided by interaction fingerprints, hotspot residue identities or motif residues of known binder | alphaXiv discover_papers | from 2024-06-01, recency | 10 | TorchCraft, CODesign, Chamaileon, SurfBind |
| Q38 | epitope residue types and chemical environment conditioning nanobody or antibody generative model | Firecrawl research_search_papers | from 2024-01-01 | 8 | MIMOSA, EasyNano, CSBJ 2025 nanobody epitope landscape, agent-guided nanobody |
| Q39 | binder design conditioned on target pocket residue environment or surface patch descriptor, hotspot identity as input to diffusion | Exa web_search_exa | none | 3 | RFD2-MI (Baker lab), ProtFlow tutorial, BindCraft tutorial |
| Q40 | RFD2-MI primary source (phosphotyrosine peptide binders) | Exa web_search_exa | none | 3 | bioRxiv 2025.09.29.678898v2, PubMed 41256494 |
| Q41 | Liu et al. Science 2025 pMHC specificity; BindCraft detarget | Exa web_search_exa | none | 3 | PMC11623666, Science PDF, PubMed 39651227 |
| Q42 | BindCraft detarget negative target off-target option | Firecrawl developer_search | none | 4 | BindCraft wiki snippet only; Nature BindCraft; no 'detarget' primary found |
| Q43 | Chai-2 newer technical report, architecture, specificity | Exa web_search_exa | none | 3 | Chai-2 mAb whitepaper bioRxiv 2025.11.29.691346 |
| Q44 | de novo antibody design from antigen structure alone, no epitope specified, whole antigen as input | Exa web_search_exa | none | 3 | Origin-1 page, GeoFlow-V3 report, JAM preprint (Jan 2025) |
| Q45 | antigen domain architecture or CATH superfamily of the target used to condition antibody or binder generative model | Firecrawl research_search_papers | from 2024-01-01 | 6 | Conditional Sequence-Structure Integration (Jamialahmadi 2024), AgForce, MIMOSA, Origin-1, TFDesign-sdAb record |
| Q46 | surface fingerprint binder design epitope residue environment generative | PubMed search_articles | 2023 to 2026/10 | 0 | none (query too long for PubMed syntax) |

Saturation. The last queries for inputs 1 to 4 (Q44 to Q46) returned mostly items already seen (AgForce, MIMOSA, Origin-1, JAM preprint, GeoFlow-V3), with one new relevant item (Jamialahmadi et al. 2024, found through Q45). Searches for inputs 3 and 4 on glycans and on residue environment returned nothing directly on point.

### E.2 Direct reads of primary sources

| Source | Tool | Portion read |
|---|---|---|
| Proteina-Complexa paper, arXiv 2603.27950 | alphaXiv get_paper_content (full text, saved) | Main text; App. A, E, F, G, I.9; Table 14; App. H first part. Not read: H algorithm listings, I result tables, J baseline details |
| Proteina-Complexa repository (README, model card, INFERENCE, CONFIGURATION_GUIDE, TRAINING, configs for nn, pipeline, targets, training; gen_dataset.py) | alphaXiv read_files_from_github_repository | Whole files. Not read: denoiser and sampler source |
| Complexa wet-lab study, bioRxiv 2026.09.12.751118 | Firecrawl scrape | Full text, searched by term and read around hits |
| BoltzGen paper | Parallel web_fetch (excerpts of the full text) and Firecrawl scrape of GitHub README in query mode | Design specification, nanobody, limitations, appendix tables; README YAML options |
| RFantibody README; Germinal README | alphaXiv GitHub reader | Whole files |
| Germinal bioRxiv v3; Origin-1; Chai-2 (v1) and Chai-2 mAb whitepaper; mBER; IgGM (ICLR PDF); TFDesign-sdAb; Odin-Multi; SEPIA; MIMOSA; ConformAb; MaSIF (PMC); Jamialahmadi et al. | Firecrawl scrape, saved and searched by term | Full text, read around hits |
| AgForce; dyMEAN; AbDiffuser; IgDiff; Latent-X2; AbFlow | alphaXiv get_paper_content (full text, saved) | Full text searched by term. AbDiffuser appendices were not in the extracted text |
| RAAD; AlloGen; Specificity-aware diffusion steering | alphaXiv answer_pdf_queries | Pages returned for the questions asked (most of each paper) |
| SurfDesign | alphaXiv get_paper_content (structured report) | Report, not the full text |
| JAM-2 report | Parallel web_fetch (excerpts) | Results, Discussion, Supp. Fig. 5 |
| DiffAb; IgFlow; RFD2-MI; Liu et al. (Science 2025); AbDesign and AbDock; GeoFlow-V3; JAM preprint; Rosetta antibody manual | Exa web_search_exa highlights | Long excerpts of the primary text; not the whole document |
| AbGaze; ConTact; EasyNano; AAMFM; ABOPD; PepEDiff; TorchCraft; Chamaileon | Exa web_fetch (abstract page) | Abstract and first lines of the Introduction |
| SOAPIA; Odin-Multi (first look); Aiki-GeNano; GenCDR | Parallel and Exa search results | Abstract or excerpt |
| PubMed metadata (24 articles in total) | PubMed get_article_metadata | Abstracts |

### E.3 Firecrawl credits

About 33 credits. Breakdown: 14 page scrapes at 1 credit each; one scrape in query mode at 5 credits (returned "creditsUsed": 5, which was more than expected, and it was not repeated); 6 research searches and 1 developer search, counted at 2 credits each as a conservative estimate because the tool did not report a cost for them. The budget was about 200. The Exa, Parallel, alphaXiv, PubMed, Consensus and bioRxiv tools do not draw on Firecrawl credits.

### E.4 Tool problems

- Parallel Search (free tier) returned a rate-limit error after three calls ("You've hit the free-tier rate limit for Parallel Search MCP"). Later reads used Firecrawl, Exa and alphaXiv instead.
- alphaXiv get_paper_content returns the whole paper in one block for large papers; the tool output was saved to a file and searched by term. alphaXiv answer_pdf_queries returns many pages per call (about 10 to 15k tokens), so it was used for three papers only.
- The bioRxiv MCP server has no keyword search (category and date only). It was used for one DOI lookup.
- PubMed MCP: search with several AND terms often returned nothing, and every search prints a very long query translation. Four of six searches returned zero hits.
- Exa could not open OpenReview (a browser check page came back for IgFlow-LM). Not read.
- Composio and the Hugging Face sandbox were not needed. The sandbox hosts were not tested directly.
- Several MCP servers (biorxiv, pubmed and others under the bio-research plugin) failed to connect with proxy 403 errors at session start. The directly connected PubMed, bioRxiv, Exa, Parallel, alphaXiv, Consensus and Firecrawl tools worked.
- Scratch files: text conversions of fetched pages and a small search-log table were written under the scratchpad folder "work". The only deliverable is this file. Nothing in the Omniverso repository was changed.

### E.5 Items left unverified (18)

1. Complexa: whether a CAT-conditioned checkpoint is public. TRAINING.md lists `complexa_cat.ckpt`; the README and model card list three checkpoints without it.
2. Complexa: how `binder_center`, `guidance_w` and `ag_ratio` act in the binder sampler. Sampler source was not read.
3. Complexa: whether the partial-noising (scaffold re-engineering) mode described in the wet-lab paper is exposed in the repository.
4. RFantibody: the Nature paper body was not read; the README and abstract were.
5. IgGM: how CDR lengths are chosen, and which language model supplies features. IgGM2 was read as an abstract only.
6. JAM-2: whether non-contact framework positions are fixed, germline-derived or sampled, and any inputs beyond the epitope.
7. Chai-2, Latent-X2 and Origin-1: architectures are not disclosed; other inputs may exist.
8. AgForce: the definition of "chemical" and "interface complementarity" features (Appendix A.2 was not in the extracted text).
9. AbDiffuser: Appendix N (antigen-conditioned CDR redesign) was not in the extracted text.
10. DiffAb: how antigen residues are selected as context (excerpt only).
11. Abstract-only papers: SOAPIA, FoldCraft, BOND-PEP (meaning of "topology"), AAMFM, AbGaze, ConTact, IgGM2, Aiki-GeNano, GenCDR (partly), PepEDiff, TorchCraft, Chamaileon. Method details for these are not verified.
12. MAGE: how the target is encoded for generation.
13. BindCraft2 "detarget": no primary source found.
14. Glycan-aware generative antibody design: three searches found nothing; absence is weak evidence.
15. MaSIF: the per-feature list (charge, hydropathy, and so on) was not quoted from the text; only "geometric and chemical features" was.
16. Patents and conference abstracts were not searched.
17. GeoFlow-V3 and the JAM preprint: read through search excerpts only.
18. Origin-1 AbsciGen and IgDesign2 details beyond the bioRxiv text (the Absci product page was seen as a search excerpt only).
