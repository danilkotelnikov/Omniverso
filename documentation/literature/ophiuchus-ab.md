New Results Follow this preprint

, Jian Ma, Mingze Yin, Jialu Wu, Lin Tang, Zhiyun Zhang, Qiuyi Li, Shikun Feng, Haiguang Liu, Tao Qin, Junchi Yan, Chang-Yu Hsieh, Tingjun Hou

Abstract
--------

Antibodies exhibit extraordinary specificity and diversity in antigen recognition and have become a central class of therapeutics across a wide range of diseases. Despite this clinical success, antibody design remains fundamentally challenging. Antibody function emerges from intricate and highly coupled interactions between heavy and light chains, which complicate sequence-function relationships and limit the rational design of developable antibodies. Here, we reveal that modeling antibody sequence space at the level of paired heavy and light chains is essential to faithfully capture inter-chain dependencies, enabling a deeper understanding of antibody function and facilitating antibody discovery. We present Ophiuchus-Ab, a generative foundation model pre-trained on largescale paired antibody repertoires within a diffusion language modeling framework, unifying antibody generation and representation learning in a single probabilistic formulation. This framework excels diverse antibody design tasks, including CDR infilling, antibody humanization, and light-chain pairing. Beyond generation, diffusion-based pre-training yields transferable representations that enable accurate prediction of antibody properties, including developability, binding affinity, and specificity, even in low-data regimes. Together, these results establish Ophiuchus-Ab as a versatile foundation model for modeling antibodies, providing a foundation for next-generation antibody-based immunotherapy.

1 Introduction
--------------

Antibodies are large, Y-shaped proteins produced by B cells that play a central role in the adaptive immune system by specifically recognizing and neutralizing foreign antigens, such as pathogens or malignant cells \[[1](#ref-1)\]. In most mammals, antibodies comprise paired heavy and light chains with variable and constant domains, and a flexible hinge region connecting the heavy chains \[[2](#ref-2)\]. The variable domains of the heavy and light chains associate to form the Fv fragment, within which three complementaritydetermining regions (CDRs) on each chain collectively define the antigen-binding site, enabling highly specific and high-affinity recognition of diverse epitopes.

Owing to these properties, antibodies have become an indispensable class of therapeutics in modern immunotherapy \[[3](#ref-3)–[6](#ref-6)\]. Antibodies can directly target tumorassociated antigens \[[7](#ref-7)\], modulate immune checkpoints \[[8](#ref-8)\], or deliver cytotoxic payloads with high specificity \[[9](#ref-9)\]. Clinically approved examples include trastuzumab \[[10](#ref-10)\] for HER2-positive breast cancer and immune checkpoint inhibitors such as pembrolizumab \[[11](#ref-11)\] and nivolumab \[[12](#ref-12)\], which enhance T-cell-mediated antitumor responses by blocking PD-1 signaling. Beyond conventional monoclonal antibodies, bispecific antibodies \[[13](#ref-13)\] and antibody–drug conjugates \[[14](#ref-14)\] have further expanded therapeutic modalities by engaging multiple immune mechanisms or improving targeted cytotoxic delivery. These advances have positioned antibodies at the forefront of treatments for cancer, infectious diseases, and autoimmune disorders.

Despite their success, the discovery and optimization of therapeutic antibodies remain a complex puzzle. Traditional antibody discovery pipelines rely primarily on _in vivo_ animal immunization or _in vitro_ display technologies such as phage display \[[15](#ref-15), [16](#ref-16)\]. Although effective, these approaches are time-consuming, labor-intensive, and costly, often requiring extensive experimental iteration. Moreover, antibody development poses unique challenges beyond those encountered in general protein engineering, including long production cycles, batch-to-batch variability, and the need for humanization to reduce immunogenicity \[[17](#ref-17), [18](#ref-18)\]. These constraints limit the speed and scalability of antibody discovery and complicate the rational optimization of affinity, specificity, and developability.

Recent advances in artificial intelligence (AI) have begun to reshape antibody development by enabling data-driven modeling of antibody sequences, structures, and functions \[[19](#ref-19)\]. In parallel, rapid progress in experimental techniques—including cryogenic electron microscopy, deep mutational scanning, and single-cell sequencing—has produced unprecedented volumes of high-quality antibody data \[[20](#ref-20), [21](#ref-21)\]. The concurrent maturation of algorithms and large-scale experimental datasets creates a timely opportunity to apply deep learning for uncovering the principles governing antibody recognition and for complementing or reinforcing traditional experimental discovery pipelines.

Inspired by the impressive success of large language models (LLMs) \[[22](#ref-22), [23](#ref-23)\] in natural language processing \[[24](#ref-24), [25](#ref-25)\], the conceptual analogy between protein sequences and natural language has motivated the development of protein language models (PLMs) for sequence modeling \[[26](#ref-26), [27](#ref-27)\]. Most existing PLMs adopt one of two pre-training paradigms: bidirectional masked language modeling or autoregressive causal language modeling, exemplified by BERT-and GPT-based architectures \[[24](#ref-24), [25](#ref-25)\]. Representative BERT-based models, including ProtBert \[[28](#ref-28)\] and the ESM family \[[29](#ref-29), [30](#ref-30)\], learn rich contextual representations that support downstream tasks such as fitness, function, and structure prediction \[[29](#ref-29)–[31](#ref-31)\]. Complementarily, GPT-based models, such as Prot-GPT2 \[[32](#ref-32)\], ProGen2 \[[33](#ref-33)\], and xTrimoPGLM \[[34](#ref-34)\], excel at generating coherent and biochemically plausible protein sequences for design applications \[[35](#ref-35), [36](#ref-36)\]. Building on these advances, antibody-specific PLMs have emerged to capture the distinctive statistical and functional properties of immunoglobulin sequences \[[37](#ref-37)–[40](#ref-40)\]. Representative models such as AbLang \[[38](#ref-38)\], AntiBERTa \[[39](#ref-39)\], and IgLM \[[40](#ref-40)\] are trained either from scratch on antibody repertoires or by fine-tuning general PLMs on antibody-specific data, enabling the modeling of sequence patterns shaped by antibody diversification processes, including V(D)J recombination and somatic hypermutation. By incorporating functional and mutational characteristics largely absent from general protein corpora, antibody-specific pre-training yields representations that are more appropriate for immunoglobulins. Consistent with this, antibody-specific PLMs achieve improved performance across diverse antibody-centered tasks \[[40](#ref-40)–[42](#ref-42)\], underscoring the importance of antibody-specific pre-training for data-driven antibody engineering.

Although antibody-specific PLMs have shown promising results, fully exploiting their potential for antibody modeling remains challenging. First, most existing models are pre-trained on single antibody chains, treating heavy and light chains independently and therefore failing to capture their native heterodimeric organization and co-evolutionary dependencies \[[33](#ref-33), [37](#ref-37), [38](#ref-38), [40](#ref-40)\]. Although recent studies have begun to explore modeling natively paired antibody sequences \[[43](#ref-43)–[45](#ref-45)\], these approaches introduce only limited network architectural and modeling adaptations, leading to relatively modest improvements. Second, prevailing BERT-like and GPT-like pretraining paradigms are not well aligned with the biological characteristics of antibodies. Because antibody hypervariable regions are not evolutionarily conserved, BERT-style models that emphasize evolutionary context are suboptimal for capturing antibodyspecific sequence variability \[[30](#ref-30)\]. Meanwhile, GPT-style autoregressive models are inherently ill-suited for sequence infilling tasks, such as CDR redesign, which are central to antibody engineering \[[33](#ref-33)\]. Finally, existing approaches typically emphasize either antibody sequence understanding \[[37](#ref-37), [38](#ref-38)\] or generation \[[40](#ref-40)\], but rarely unify both capabilities within a single framework, limiting their generality across diverse antibody discovery applications.

To bridge the gap, we propose Ophiuchus-Ab ([Fig. 1](#F1)), a generative antibody foundation model pre-trained on large-scale paired antibody repertoires that unifies antibody generation and representation learning within a single probabilistic framework. Ophiuchus-Ab formulates antibody sequence space at the level of paired heavy and light chains, explicitly modeling their coupled evolution and inter-chain dependencies. Built upon diffusion language modeling \[[46](#ref-46), [47](#ref-47)\], Ophiuchus-Ab simultaneously learns joint, marginal, and conditional distributions over antibody sequences, enabling flexible generation and editing under arbitrary conditioning. The bidirectional, noncausal nature of diffusion modeling is particularly well suited to antibody design, where functionally critical regions are distributed across the sequence and governed by global constraints. Beyond generation, diffusion-based pre-training endows Ophiuchus-Ab with transferable representations that support accurate prediction of antibody properties, even in low-data regimes.

[![Fig. 1:](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F1.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F1.large.jpg?width=800&height=600&carousel=1 "Overview of Ophiuchus-Ab, a versatile foundation model for unified antibody generation and understanding. (a) Ophiuchus-Ab is pre-trained on large-scale paired antibody repertoires within the generative probabilistic formulation of masked diffusion models. (b) Ophiuchus-Ab performs sampling by iteratively denoising masked regions of the paired sequence. By masking different regions, the same generative process supports multiple antibody design tasks, including CDR infilling, humanization, and light-chain pairing. (c) Beyond generation, diffusion-based pre-training yields transferable representations of paired antibody sequences, which are leveraged for downstream property prediction tasks, including developability, binding affinity, and binding specificity.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F1.large.jpg?download=true "Download Fig. 1:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F1.large.jpg)

Fig. 1: Overview of Ophiuchus-Ab, a versatile foundation model for unified antibody generation and understanding.

(a) Ophiuchus-Ab is pre-trained on large-scale paired antibody repertoires within the generative probabilistic formulation of masked diffusion models. (b) Ophiuchus-Ab performs sampling by iteratively denoising masked regions of the paired sequence. By masking different regions, the same generative process supports multiple antibody design tasks, including CDR infilling, humanization, and light-chain pairing. (c) Beyond generation, diffusion-based pre-training yields transferable representations of paired antibody sequences, which are leveraged for downstream property prediction tasks, including developability, binding affinity, and binding specificity.

We systematically evaluate Ophiuchus-Ab across a broad range of antibody generation and understanding tasks, with results summarized in [Fig. 2](#F2). Across antibody design applications, Ophiuchus-Ab consistently exhibits strong performance in CDR infilling, humanization, and light-chain pairing, demonstrating its ability to flexibly generate and edit antibody sequences under diverse constraints. In antibody understanding tasks, the representations learned by Ophiuchus-Ab enable accurate prediction of key antibody properties, including developability, binding affinity, and specificity. Notably, Ophiuchus-Ab consistently outperforms both general PLMs and existing antibody-specific PLMs across these tasks, highlighting the advantages of jointly modeling paired antibody chains within a unified diffusion-based framework. Together, these results establish Ophiuchus-Ab as a versatile antibody foundation model that advances both antibody design and understanding, providing a principled and effective framework for next-generation antibody-based immunotherapy.

[![Fig. 2:](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F2.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F2.large.jpg?width=800&height=600&carousel=1 "Ophiuchus-Ab outperforms previous state-of-the-art models across a wide range of generation and understanding tasks.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F2.large.jpg?download=true "Download Fig. 2:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F2.large.jpg)

Fig. 2:

Ophiuchus-Ab outperforms previous state-of-the-art models across a wide range of generation and understanding tasks.

2 Results
---------

### 2.1 Ophiuchus-Ab as a versatile antibody foundation model

Ophiuchus-Ab is developed as a versatile antibody foundation model, as illustrated in [Fig. 1](#F1), through self-supervised learning on around 2.5 million paired antibody sequences from the Observed Antibody Space (OAS) database \[[21](#ref-21)\] (see [section 4.1](#sec-19)), enabling effective adaptation to a wide range of downstream understanding and generation tasks that are critical for antibody design. To achieve this purpose, we pre-train Ophiuchus-Ab within the generative probabilistic formulation of diffusion language models \[[46](#ref-46), [47](#ref-47)\]. After pre-training, Ophiuchus-Ab exhibits the ability to generate plausible, novel, and diverse antibody sequences in arbitrary orders, enabling a range of antibody design tasks, including CDR infilling, humanization, and light-chain pairing. Moreover, the diffusion-based generative pre-training endows Ophiuchus-Ab with a deeper understanding of antibody sequence patterns. Consequently, Ophiuchus-Ab can extract meaningful and generalizable representations for characterizing antibody functions and properties, even when labeled data are scarce, thereby providing a powerful tool for elucidating antibody mechanisms in a data-driven manner.

#### Paired antibody modeling with the inter-chain-aware backbone

A key design principle of Ophiuchus-Ab is to treat paired antibody sequences as the fundamental modeling unit. Because antibody function arises from tightly coupled interactions between heavy and light chains, modeling them independently obscures critical inter-chain dependencies. To capture these relationships, Ophiuchus-Ab is trained directly on natively paired antibody sequences and is equipped with a cross-chain attention mechanism built upon the pre-trained ESM-2 650M \[[30](#ref-30), [48](#ref-48)\]. This design preserves the rich intra-chain representations learned through large-scale protein pre-training while enabling explicit information exchange between chains. By jointly modeling intra- and inter-chain dependencies, Ophiuchus-Ab provides a more faithful representation of antibodies than single-chain formulations. Further architectural details are provided in [section 4.2.1](#sec-23).

#### Diffusion language modeling as a unified probabilistic framework

Another key design principle of Ophiuchus-Ab is the adoption of a diffusion-based language modeling framework \[[46](#ref-46), [47](#ref-47)\] for antibody sequence modeling (see [section 4.2.2](#sec-24)). Unlike conventional BERT-like or GPT-like paradigms, diffusion language models define a flexible generative process that enables modeling of antibody sequences in arbitrary orders. In this formulation, Ophiuchus-Ab is cast as a masked token predictor for both heavy- and light-chain tokens, parametrized as _p__θ_(_·_|_x__t_), which takes a partially masked sequence _x__t_ as input and predicts all masked tokens simultaneously. The model is trained using a cross-entropy loss computed only on the masked tokens: ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-3.gif) where _x_0 is ground truth, the timestep _t_ is sampled uniformly from \[0, 1\], and _x__t_ is obtained by masking _x_0. **I**\[_·_\] denotes the indicator function to ensure that the loss is computed only over the masked tokens.

To further improve modeling flexibility, learning efficiency, and robustness, we introduce three complementary design choices within the diffusion language modeling framework. First, we assign independent noise levels to the heavy and light chains, enabling flexible sampling across diverse antibody design tasks ([section 4.2.3](#sec-25)). Second, to emphasize functionally relevant, non-germline residues \[[49](#ref-49)\], we replace the standard cross-entropy objective used in diffusion language models with focal loss \[[50](#ref-50)\], which down-weights well-predicted tokens ([section 4.2.4](#sec-26)). Third, we adopt complementary masking \[[51](#ref-51)\] to improve data efficiency by ensuring that each token position contributes to training, thereby enhancing sample efficiency and optimization stability ([section 4.2.5](#sec-27)).

#### Unified generation and understanding for generalist antibody design

Enabled by diffusion-based probabilistic learning and strengthened by inter-chain modeling, Ophiuchus-Ab unifies antibody sequence generation and representation learning within a single foundation model. As a generative model, Ophiuchus-Ab samples novel antibody sequences using a diffusion-based process ([section 4.2.6](#sec-28)) rather than a left-to-right autoregressive scheme. Generation is achieved by reversing the diffusion process from fully or partially masked inputs ([Fig. 1b](#F1)). At intermediate steps, Ophiuchus-Ab simultaneously predicts all masked tokens and preferentially re-masks low-confidence predictions until all positions are resolved \[[52](#ref-52)\]. This inference flexibility enables both unconditional sequence generation and targeted infilling of regions such as CDRs, supporting a wide range of antibody design tasks without requiring taskspecific sampling strategies. As a representation model, Ophiuchus-Ab maps paired antibody sequences to informative embeddings that capture sequence-level characteristics ([Fig. 1c](#F1)). Given a paired antibody sequence as input, the pre-trained model produces token-level representations that are mean-pooled to yield a fixed-length vector. These embeddings encode both local sequence features and global paired antibody context, providing a compact and transferable representation for downstream prediction tasks.

### 2.2 Ophiuchus-Ab generates natural, novel, and diverse antibodies _in silico_

Our proposed Ophiuchus-Ab, built upon diffusion language models, provides more flexible inference than autoregressive PLMs in two key aspects. First, Ophiuchus-Ab is not limited to left-to-right generation and can generate outputs in arbitrary orders, enabling a wider range of antibody design tasks, from sequence infilling to _de novo_ design. Second, the number of tokens generated at each step can be adjusted dynamically, offering a tunable trade-off between computational efficiency and sample quality. This flexibility constitutes distinct advantages over traditional autoregressive frameworks.

In this section, we demonstrate the generative capabilities of Ophiuchus-Ab across several practically meaningful antibody design scenarios, including CDR infilling, humanization, and light-chain pairing.

#### 2.2.1 CDR infilling

Each antibody chain contains three CDRs, which play a critical role in determining binding affinity to a target antigen, while having relatively minor effects on other structural properties of the antibody. Thus far, antibody design methods have focused on redesigning the CDRs while leaving the rest of the antibody fixed, essentially treating it as an infilling task \[[40](#ref-40), [53](#ref-53), [54](#ref-54)\]. Redesigning the CDRs is a crucial aspect of antibody development. This process not only optimizes existing antibodies to improve their binding affinity and specificity \[[53](#ref-53)\], but also facilitates the creation of diverse loop libraries \[[40](#ref-40)\]. Such strategy holds substantial promise for advancing antibody-based therapeutics with enhanced precision.

The any-order nature of generation enables Ophiuchus-Ab to be applied in a zero-shot manner to the CDR infilling task, despite not being specifically trained for this conditional generation task. Specifically, we first mask the CDR regions and then decode the masked regions of the sequence, without requiring fine-tuning or modifications to the sampling strategy.

The ability of Ophiuchus-Ab to recover CDRs is evaluated on the Structural Antibody Database (SAbDab) \[[20](#ref-20)\]. We consider two test sets derived from the SAbDab in our analysis: (i) the SAb23H2 \[[55](#ref-55)\] which includes 60 antigen-antibody complexes determined experimentally and published between June 30, 2023, and December 30, 2023, respectively. (ii) The SAbDab dataset collected in Kong et al. \[[56](#ref-56)\], which contains 3,127 antigen-antibody complexes after filtering structures that lack light chains or antigens. To prevent data leakage, our pre-training dataset is filtered to remove sequences similar to those in either test set. For dataset details, see [section 4.1](#sec-19). We evaluate performance using Amino Acid Recovery (AAR), defined as the fraction of correctly recovered amino acids in the infilled regions relative to the ground-truth sequence.

As shown in [table 1](#T1) and [table 2](#T2), Ophiuchus-Ab exhibits strong zero-shot capability for the CDR infilling task. On the SAb23H2 dataset, the model achieves the highest AAR across both light- and heavy-chain CDRs, outperforming existing approaches such as dyMEAN \[[57](#ref-57)\] and IgGM \[[55](#ref-55)\]. Notably, whereas several competing methods rely on antibody structures predicted by external models (e.g., IgFold \[[58](#ref-58)\] or AlphaFold3 \[[59](#ref-59)\]), Ophiuchus-Ab operates purely at the sequence level and nonetheless attains superior performance, highlighting the effectiveness of paired heavy–light chain pre-training. On the SAbDab benchmark, which evaluates CDR infilling exclusively on the heavy chain, Ophiuchus-Ab achieves state-of-the-art performance on CDR-H3 and yields competitive results on CDR-H1 and CDR-H2. Although BERT-based PLMs such as AntiBERTy \[[37](#ref-37)\] and AbLang2 \[[49](#ref-49)\] report slightly higher AAR on CDR-H1 and CDR-H2, this advantage may arise from their orders-of-magnitude larger unpaired heavy-chain pre-training datasets, which particularly favor the less diverse CDR-H1 and CDR-H2 regions, as well as from potential overlap between their pre-training data and SAbDab.

Table 1:

Results of CDR infilling on the SAb23H2 dataset. Methods annotated with (IgFold) or (AF3) use antibody structures predicted by IgFold or AlphaFold3, respectively, as the initial input. H1-H3 indicate the CDRs of heavy chain while L1-L3 indicate the CDRs of light chain. **Bold** and underline denote the best and second metrics.

Table 2:

Mean CDR infilling performance on the SAbDab dataset evaluated using 10-fold cross-validation. “Train/Test Overlap” indicates whether a model’s pre-training data were filtered to prevent data leakage. “Fine-tuned” indicates whether the model was subsequently fine-tuned on the nine training folds corresponding to each test fold.

#### 2.2.2 Humanization

Non-human–derived antibodies can elicit anti-drug immune responses, making humanization a critical step in therapeutic antibody development \[[60](#ref-60)\]. Traditional antibody engineering strategies typically humanize non-human antibodies through framework residue substitution or CDR grafting onto human scaffolds \[[17](#ref-17), [18](#ref-18)\]. Although these approaches have enabled many successful therapeutics, they often require substantial expert knowledge and iterative experimental refinement to reduce immunogenicity while preserving affinity, specificity, and overall developability \[[61](#ref-61)\]. More recently, deep learning–based approaches have emerged as an alternative paradigm for antibody humanization. Representative examples include AbNatiV \[[59](#ref-59)\], Humatch \[[62](#ref-62)\], and CUMAb \[[63](#ref-63)\]. AbNatiV and Humatch formulate humanization primarily as a sequence-level residue substitution problem, whereas CUMAb explicitly incorporates structural constraints to account for three-dimensional context.

Building on these advances, we examine the humanization capability of Ophiuchus-Ab. Inspired by Ma et al. \[[64](#ref-64)\], we cast antibody humanization as a conditional infilling task in which the CDRs are fixed and the framework residues are generated by the model. To promote human-like sequence characteristics and avoid the introduction of non-human patterns, we fine-tune Ophiuchus-Ab exclusively on human antibody sequences. This training strategy enforces a human-specific prior over antibody sequence space, minimizing cross-species signal leakage and guiding the reconstruction of framework regions toward human-compatible solutions.

We benchmark the humanization performance of Ophiuchus-Ab against HuDiff \[[64](#ref-64)\] and IgCraft \[[65](#ref-65)\]. Following Greenig et al. \[[65](#ref-65)\], we evaluate all methods on a test set of 27 murine antibodies from SAbDab \[[20](#ref-20)\]. Given IMGT-annotated CDRs as fixed inputs, Ophiuchus-Ab further generates the corresponding framework regions. Humanization quality is assessed using the OASis humanness score \[[66](#ref-66)\] and the AbNatiV score \[[67](#ref-67)\], with results summarized in [Fig. 3](#F3). Across all test antibodies, Ophiuchus-Ab achieves substantially higher humanness than both baselines, increasing the OASis score from 47.3 for the original murine sequences to 83.4, compared with 74.6 for HuDiff and 77.9 for IgCraft. Consistent trends are observed with AbNatiV score, where Ophiuchus-Ab attains state-of-the-art scores on both chains. This indicates that, under identical CDR constraints, the frameworks generated by Ophiuchus-Ab are consistently closer to human antibody repertoires. In addition, Ophiuchus-Ab exhibits lower sequence identity to the original murine antibodies than baseline methods (approximately 65% versus 80%), reflecting broader framework substitutions that accompany the observed gains in humanness. Overall, Ophiuchus-Ab produces highly human-like framework design while introducing a controlled and biologically plausible degree of sequence divergence under fixed CDR constraints.

[![Fig. 3:](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F3.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F3.large.jpg?width=800&height=600&carousel=1 "Humanization benchmarking on 27 murine antibodies from SAbDab comparing IgCraft, HuDiff, and Ophiuchus-Ab (Oph-Ab), with VH/VL sequence identity to the parental murine sequences, AbNatiV humanness scores for each chain, and OASis humanness scores for the full antibody sequence.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F3.large.jpg?download=true "Download Fig. 3:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F3.large.jpg)

Fig. 3:

Humanization benchmarking on 27 murine antibodies from SAbDab comparing IgCraft, HuDiff, and Ophiuchus-Ab (Oph-Ab), with VH/VL sequence identity to the parental murine sequences, AbNatiV humanness scores for each chain, and OASis humanness scores for the full antibody sequence.

#### 2.2.3 Light-chain pairing

The adaptive immune system generates a highly diverse antibody repertoire to recognize a wide range of antigens. This diversity arises from V(D)J recombination and somatic mutation in both heavy and light chains. Although antibodies are often treated as modular assemblies, the specificity of heavy–light pairing remains incompletely understood \[[68](#ref-68)\]. Accumulating evidence shows that productive antibody function depends on coordinated interactions between the CDRs and framework regions of both chains, which jointly shape antigen recognition and binding stability \[[69](#ref-69)\]. At the same time, immunological studies indicate that during B-cell maturation, a given heavy chain can transiently pair with multiple light chains before a functional combination is selected \[[2](#ref-2)\]. Together, these observations reveal a fundamental tension between pairing flexibility and functional constraint, underscoring the importance of accurately identifying cognate light-chain partners in therapeutic antibody design. Accordingly, computational approaches have been developed to address this challenge either by predicting compatible heavy–light pairs or by generating complementary light chains from its pairing partner \[[44](#ref-44), [68](#ref-68), [70](#ref-70)\].

To assess whether Ophiuchus-Ab captures heavy–light pairing constraints, we evaluate its performance on the light-chain pairing task, in which the model designs cognate light-chain partners conditioned on a given heavy chain. We benchmark Ophiuchus-Ab against p-IgGen \[[44](#ref-44)\] and LiChen \[[70](#ref-70)\] using a comprehensive evaluation protocol. Pairwise complementarity between generated light chains and their conditioned heavy chains is quantified using ImmunoMatch scores \[[68](#ref-68)\], and we report the proportion of cases in which the generated pair exceeds the corresponding reference pair. We further assess biological consistency by evaluating agreement with the reference chain type (_λ_ versus _κ_) and V/J gene assignments at both the gene and family levels. Antibody likeness is assessed using statistical metrics that capture sequence diversity and validity, defined by the successful annotation of sequences by ANARCI \[[71](#ref-71)\], as well as the normalized average Wasserstein distance Wproperty between generated and reference distributions of antibody-related properties, including hydrophobicity, charge, and sequence length, among other properties derived from the sequence with Biopython \[[72](#ref-72), [73](#ref-73)\].

We evaluate all methods on a held-out test set comprising 500 sequences. For each heavy chain, eight candidate light-chain sequences are generated by each model, and the results are summarized in [table 3](#T3). We begin by considering the setting in which light-chain sequences are generated conditioned solely on the heavy chain. Ophiuchus-Ab consistently outperforms p-IgGen and LiChen in ImmunoMatch score, indicating stronger heavy–light compatibility. Agreement with the reference light chains, however, remains low across all methods, consistent with the intrinsic diversity of antibody pairing, whereby a single heavy chain can associate with multiple functionally compatible light-chain partners. These results demonstrate that Ophiuchus-Ab can generate a diverse set of plausible light-chain partners for a given heavy chain, capturing the inherent flexibility of heavy–light pairing in the absence of light-chain constraints. We further evaluate a partially conditioned setting in which light-chain generation is guided by the heavy chain together with the first three residues of the light chain. This minimal prompting substantially increases agreement with the reference across all methods, with the most pronounced gains observed in V-family matching, indicating that short N-terminal cues effectively constrain chain-type and germline usage. Under this setting, Ophiuchus-Ab remains consistently stronger than the baselines and continues to achieve the highest ImmunoMatch score.

Table 3:

Light-chain pairing performance with and without initial three-residue prompting. Ophiuchus-Ab is benchmarked against p-IgGen \[[44](#ref-44)\] and LiChen \[[70](#ref-70)\] using metrics that assess pairing compatibility, biological consistency, and antibody likeness.

Comparing the unconditioned and partially conditioned settings reveals a trade-off. While first three-residue prompting improves agreement with the reference, it leads to a modest reduction in ImmunoMatch score, indicating that additional conditioning narrows the space of compatible light chains toward the recorded reference sequence. Importantly, these results indicate that the reference light chain represents only one of multiple biologically plausible partners for a given heavy chain. By capturing this intrinsic flexibility, Ophiuchus-Ab is well suited for practical antibody discovery, enabling the exploration of alternative compatible light chains and the systematic expansion of paired antibody repertoires beyond those observed in existing datasets.

### 2.3 Ophiuchus-Ab learns meaningful and generalizable representations for understanding antibody

Recently, PLMs pre-trained on natural protein sequences have been remarkably successful at learning rich, context-dependent representations of amino acid sequences, enabling a deeper understanding of the proteins \[[30](#ref-30)\]. These learned representations have been shown to capture evolutionary relationships and support a wide range of downstream tasks, from function annotation \[[29](#ref-29)\] and structure prediction \[[30](#ref-30)\] to protein engineering \[[74](#ref-74)\].

In this section, we evaluate whether Ophiuchus-Ab can extract meaningful and generalizable representations for characterizing antibody functions and properties. We systematically assess the model’s performance on a series of property prediction tasks that are critical to antibody design, including developability \[[75](#ref-75)\], binding affinity \[[76](#ref-76)\], and specificity \[[77](#ref-77)\]. This structured evaluation, progressing from fundamental to increasingly complex properties, is intended to comprehensively determine the model’s ability to capture essential aspects of antibody functionality and overall viability.

#### 2.3.1 Developability

As development progresses from clinical trials to commercialization, the antibody developability significantly influences the speed, cost, and likelihood of successful commercialization \[[78](#ref-78)\]. Consequently, conducting developability assessments early in the drug discovery process is vital for risk mitigation \[[75](#ref-75), [79](#ref-79)\]. Antibody developability encompasses both _in vitro_ properties, such as high-titer expression in heterologous systems, high solubility, thermostability, and minimal self-association and viscosity, as well as _in vivo_ characteristics, including low immunogenicity, reduced non-specific “sticky” binding, and a prolonged half-life \[[80](#ref-80), [81](#ref-81)\]. These attributes are crucial for ensuring manufacturability and clinical suitability \[[82](#ref-82)\].

Experimental assessment of developability profiles is both costly and timeconsuming. Traditional computational tools, such as the Therapeutic Antibody Profiler (TAP) \[[75](#ref-75)\], provide five descriptors for antibody variable regions, capturing features such as the total length of the CDRs, the surface hydrophobicity, positive charge and negative charge in the CDRs, and asymmetry in the net heavy- and light-chain surface charges. However, these hand-crafted features are insufficient for accurately predicting developability, which is why deep learning methods have become increasingly important.

To demonstrate that Ophiuchus-Ab can play a critical role in early-stage risk assessment of therapeutic antibody candidates, we conduct experiments on the GDPa1 benchmark \[[83](#ref-83)\] to evaluate whether the antibody representations learned by Ophiuchus-Ab enable accurate developability prediction. The GDPa1 dataset comprises paired heavy- and light-chain variable regions from 246 clinical-stage antibodies, along with biophysical assay measurements characterizing their developability profiles. We consider four key antibody developability properties: (1) AC-SINS at pH 7.4 (**AC-SINS****pH7.4**), which measures self-interaction propensity; (2) hydrophobic interaction chromatography (**HIC**), a proxy for hydrophobicity and aggregation propensity; (3) polyreactivity in Chinese hamster ovary (CHO) cells (**PR****CHO**), which reflects non-specific binding to off-target proteins; and (4) **titer**, representing antibody expression yield in mammalian cells.

The pre-trained Ophiuchus-Ab takes paired antibody sequences as input and outputs representations. For each developability property, a ridge regression model is trained on these representations. We employ 5-fold cross-validation with isotypestratified folds, ensuring that evaluation is conducted on novel antibody families. Model performance is measured using Spearman’s rank correlation coefficient. We systematically compare Ophiuchus-Ab against three families of baselines. One-hot encoding, TAP \[[75](#ref-75)\], and DeepSP \[[84](#ref-84)\] are descriptor-based methods. ESM-2 \[[30](#ref-30)\] is a general PLM. p-IgGen \[[44](#ref-44)\] and AbLang-2 \[[49](#ref-49)\] are antibody-specific PLMs.

As presented in [table 4](#T4), Ophiuchus-Ab consistently outperforms all baseline methods across the four tasks, achieving an average relative improvement of 11.9% over the previous state-of-the-art model, AbLang-2. We highlight the following observations. (1) Both general PLMs and antibody-specific PLMs substantially outperform descriptor-based methods, indicating that large-scale pre-training enables effective transfer to antibody-related tasks. In contrast, one-hot encoding and TAP perform poorly across all properties. DeepSP, which introduces spatial features derived from antibody sequences, shows some advantage in predicting HIC but still underperforms relative to PLMs overall. (2) Antibody-specific PLMs achieve superior overall performance compared with general PLMs, suggesting that focused pre-training on antibody sequences is critical for improving developability prediction. Across all four properties, in addition to Ophiuchus-Ab, AbLang-2 also demonstrates promising performance.

Table 4:

Mean results of 5-fold cross-validation with isotype-stratified folds on the GDPa1 dataset, where bold and underline denote the best and second metrics.

#### 2.3.2 Binding affinity

Beyond antibody developability, we evaluate the performance of Ophiuchus-Ab in predicting binding affinity, an immune-related property that is critical for therapeutic development. Binding affinity prediction is a central task in computational antibody design and optimization, particularly in low-N settings, where the objective is to extrapolate the effects of combinatorial mutations from a limited set of assay-labeled antibodies to a broad space of candidate variants \[[85](#ref-85)\]. Accurate and reliable affinity predictions enable the prioritization of promising mutations and guide subsequent experimental assays \[[86](#ref-86)\].

We apply Ophiuchus-Ab to predict changes in binding affinity for m396 antibody mutants against SARS-CoV-2, using experimental data from Desautels et al. \[[87](#ref-87)\]. The wild-type m396 antibody targets the receptor binding domain (RBD) of the SARS-CoV-1 spike protein \[[88](#ref-88)\], and extensive in silico mutagenesis was performed to assess its potential binding to the SARS-CoV-2 RBD. In total, approximately 90,000 mutants were evaluated, with binding affinities estimated via ΔΔ_G_ scores computed using five established energy functions: FoldX Whole, FoldX Interface Only \[[89](#ref-89)\], Statium \[[90](#ref-90)\], Rosetta Flex, and Rosetta Total Energy \[[91](#ref-91)\].

We compare Ophiuchus-Ab with AbMAP \[[41](#ref-41)\], a transfer learning framework that adapts general PLMs to antibody-specific tasks, and with MINT \[[48](#ref-48)\], a PLM specifically designed to model protein–protein interactions. To align with the low-N setting characteristic of real-world antibody design, we adopt the dataset splitting strategy used by AbMAP. This involves training on a small subset of the data and evaluating performance on the remaining portions, with results measured using Spearman’s rank correlation coefficient. As shown in [Fig. 4](#F4), Ophiuchus-Ab outperforms AbMAP and MINT across all data splits, with the improvement becoming increasingly pronounced under limited-data conditions. Remarkably, when trained on only 0.5% of the data, Ophiuchus-Ab exceeds the previous state-of-the-art model, MINT, by over 6%. This result highlights the strong potential of Ophiuchus-Ab for effective antibody design in low-data regimes.

[![Fig. 4:](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F4.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F4.large.jpg?width=800&height=600&carousel=1 "Comparative evaluation of protein representations for binding affinity prediction in a low-N context. AbMAP-P refers to AbMAP with the ProtBert model and AbMAP-E refers to the ESM-1b version. The two AbMAP models are also evaluated using MLP and ridge regression models for prediction.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F4.large.jpg?download=true "Download Fig. 4:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2026/02/04/2026.02.02.703197/F4.large.jpg)

Fig. 4:

Comparative evaluation of protein representations for binding affinity prediction in a low-N context. AbMAP-P refers to AbMAP with the ProtBert model and AbMAP-E refers to the ESM-1b version. The two AbMAP models are also evaluated using MLP and ridge regression models for prediction.

#### 2.3.3 Antibody specificity

Antibody specificity reflects the immune system’s ability to selectively recognize antigens while avoiding nonspecific or off-target interactions, and is therefore central to the identification and optimization of therapeutic antibodies targeting specific pathogens \[[92](#ref-92)\]. We evaluate this capability using a three-way classification task that distinguishes coronavirus (CoV)-targeting antibodies, influenza (Flu)-targeting antibodies, and nonspecific healthy donor (HD) antibodies \[[93](#ref-93)\]. In this setting, CoV- and Flu-specific antibodies represent pathogen-targeted responses, whereas HD antibodies serve as negative controls to assess specificity and exclude nonspecific binding.

We evaluate Ophiuchus-Ab using linear classification on frozen representations, training a lightweight classification head while keeping all pre-trained parameters fixed. This setup isolates the quality of the learned representations and enables a fair assessment of antibody specificity. The model is evaluated on 4,398 paired antibody sequences with equal numbers per class, and the dataset is split using 5-fold stratified cross-validation. Performance is measured using accuracy, F1 score, and Matthews correlation coefficient (MCC). We compare Ophiuchus-Ab against a range of antibodyspecific PLMs, including IgBERT \[[45](#ref-45)\], IgT5 \[[45](#ref-45)\], AbLang2 \[[49](#ref-49)\], AntiBERTa2 \[[94](#ref-94)\], and CurrAb \[[93](#ref-93)\].

As shown in [table 5](#T5), Ophiuchus-Ab achieves state-of-the-art performance on antibody specificity classification, outperforming most existing antibody language models across evaluation metrics. Notably, Ophiuchus-Ab attains performance comparable to the strongest baseline, CurrAb, despite substantial differences in training complexity. While CurrAb relies on large unpaired datasets, curriculum learning, and extensive hyperparameter optimization, Ophiuchus-Ab achieves competitive results without task-specific tuning, indicating that it learns robust and transferable representations for antibody specificity.

Table 5:

Performance comparison for antibody specificity classification (HD vs Flu vs CoV). Models are evaluated using Accuracy, F1 score, and Matthews correlation coefficient (MCC). Bold and underline denote the best and second-best results.

3 Discussion
------------

In this work, we present Ophiuchus-Ab, an antibody foundation model built on diffusion language modeling \[[46](#ref-46), [47](#ref-47)\] that formulates antibody sequence space at the level of paired heavy and light chains and unifies antibody generation and representation learning through a probabilistic denoising process. Ophiuchus-Ab supports diverse antibody design tasks, including CDR infilling, humanization, and light-chain pairing, while producing transferable representations for downstream property prediction in low-data regimes.

### Limitations

Despite these advances, several limitations remain. First, like most masked diffusion models, Ophiuchus-Ab has limited capacity for controlled variable-length generation \[[95](#ref-95)\], making it challenging to model the insertions and deletions that commonly arise during antibody evolution. Second, the standard masked diffusion formulation lacks an inherent self-correction mechanism, whereby decoded tokens remain fixed during inference, restricting the model’s ability to correct suboptimal predictions that may compromise residue compatibility, inter-chain interactions, or functional motifs in antibody sequences. Third, Ophiuchus-Ab is trained to solve an exponentially large space of infilling problems under diverse masking patterns, whereas inference typically proceeds via a single, heuristically chosen decoding order \[[52](#ref-52)\]. In the context of antibody design, determining task-adaptive generation orders that improve sample quality remains an open question.

### Future directions

There are several promising directions for future research. Incorporating structural information into Ophiuchus-Ab could support more comprehensive antibody understanding and generation \[[42](#ref-42)\], for example by augmenting the model with structural constraints for inverse folding \[[96](#ref-96)–[98](#ref-98)\]. Moreover, the generation process of Ophiuchus-Ab can be naturally viewed as a Markov decision process, enabling integration with reinforcement learning \[[99](#ref-99)\] to support goal-directed antibody design by explicitly optimizing objectives such as binding affinity, specificity, and developability \[[100](#ref-100)\]. Finally, extending Ophiuchus-Ab to antigen-specific antibody design would facilitate practical applications by directly conditioning generation on target antigens \[[101](#ref-101)\].

4 Methods
---------

### 4.1 Dataset curation

We collected paired antibody variable-region sequences from the Observed Antibody Space (OAS) database \[[21](#ref-21)\], comprising heavy-chain (VH) and light-chain (VL) variable domains.

#### Sequence filtering

Records containing ambiguous or non-standard amino acid residues were removed, and the remaining sequences were deduplicated based on exact VH–VL pairs. All VH and VL sequences were numbered using ANARCI with the IMGT scheme. We then applied sequential quality-control filters, first requiring the presence of conserved cysteines at IMGT positions 23 and 104 in both VH and VL chains, and subsequently enforcing terminus completeness by allowing at most three missing residues within the N- and C-terminal framework regions (FR1 and FR4) of each chain. To prevent data leakage in downstream evaluations, all remaining sequences were compared against the Structural Antibody Database (SAbDab) using MMseqs2 \[[102](#ref-102)\], and any sequence with greater than 95% identity to a SAbDab entry was excluded. After filtering, the final pre-training dataset comprised 2,511,612 unique paired VH–VL sequences.

#### Sequence Clustering

To construct non-redundant data splits, we clustered the filtered sequences following the protocol used in AbLang2 \[[49](#ref-49)\] and AbBFN2 \[[103](#ref-103)\]. Briefly, CDR3 sequences were extracted and used to define initial clusters, with each unique CDR3 forming a cluster. Within each CDR3 cluster, full-length variable domains were further clustered using Linclust at a 95% sequence identity threshold with cov-mode 1 \[[104](#ref-104)\]. Heavy and light chains were then paired, and two antibodies were considered to belong to the same final cluster if they shared identical CDR-H3 and CDR-L3 loops and exhibited greater than 95% sequence identity in both VH and VL domains. Based on these final clusters, we constructed the training, validation, and hold-out test sets by sampling 99%, 0.5%, and 0.5% of the unique clusters, respectively.

### 4.2 Overview of Ophiuchus-Ab

#### 4.2.1 Model Architecture

Ophiuchus-Ab is a Transformer-based antibody language model that explicitly models paired heavy–light chains as a single unit, enabling the capture of inter-chain interaction patterns. We build on the pre-trained ESM-2 650M model \[[30](#ref-30)\], which provides strong single-chain protein representations and has been widely adopted in protein modeling.

Given a paired antibody consisting of a heavy chain ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-1.gif) and a light chain ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-2.gif), we tokenize the two chains independently using the standard vocabulary of ESM-2. We pad heavy and light chains to fixed maximum lengths _T__H_ and _T__L_, respectively (e.g., _T__H_ = 150 for VH and _T__L_ = 128 for VL), using special |EOS| tokens: ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-11.gif) The final model input is formed by concatenating the two padded chains, ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-12.gif) The |EOS| token is treated as a normal token during training and is removed during sampling, enabling Ophiuchus-Ab to automatically control chain length.

When paired antibody sequences are modeled by ESM-2 in a simple concatenated form, the model is applied outside its single-chain pre-training distribution. In this setting, residues from the heavy and light chains are handled by a shared self-attention mechanism, preventing the model from distinguishing inter-chain from intra-chain interactions and thereby entangling the two. Following Ullanat et al. \[[48](#ref-48)\], Liu et al. \[[105](#ref-105)\], we address this limitation by explicitly decoupling intra-chain and inter-chain attention. We introduce separate attention parameters for residue pairs within the same chain and across different chains, both initialized from the ESM-2 checkpoint and optimized independently during training. This design allows Ophiuchus-Ab to progressively capture heavy–light interaction patterns while retaining the strong single-chain representations inherited from ESM-2.

#### 4.2.2 Diffusion Language Modeling

Diffusion models define generative processes through a gradual noising of data followed by a learned denoising procedure that recovers samples from noise \[[106](#ref-106), [107](#ref-107)\]. For continuous variables, this is formalized as a forward Markov chain: ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-13.gif) with a corresponding learned reverse process ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-14.gif) While originally developed for continuous domains such as images, a class of discrete variants, including D3PM \[[46](#ref-46)\] and ARDMs \[[108](#ref-108)\], extends this framework to sequences and other symbolic data \[[109](#ref-109), [110](#ref-110)\].

Recent work on Masked Diffusion Language Models (MDLM) \[[47](#ref-47)\] shows that a simple masked discrete diffusion process is highly competitive for language modeling. Building on this paradigm, large diffusion language models such as Dream \[[111](#ref-111)\], LLaDA \[[95](#ref-95)\], and MMaDA \[[112](#ref-112)\] further demonstrate that discrete diffusion can be scaled to large models and can match or even surpass strong left-to-right autoregressive baselines across a broad range of language and multimodal tasks.

Importantly, antibody sequences differ fundamentally from natural language in that they do not admit a semantically meaningful left-to-right ordering. Functional regions such as CDRs and framework residues are distributed across the sequence, and antigen binding arises from their collective paratope–epitope interactions under global structural and biophysical constraints. Moreover, long-range epistatic couplings, especially between heavy and light chains, play a critical role in determining specificity. These properties align naturally with diffusion language models, which avoid a fixed generation order and instead learn to recover globally consistent sequences through iterative denoising over randomly masked positions. As a result, diffusion language modeling provides a principled and flexible framework for learning, representing, and generating antibody sequences.

Let ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-3.gif) denote the concatenated paired antibody sequence defined in the previous section, where each ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-4.gif) is a one-hot token over the vocabulary. The forward noising process independently corrupts each token by replacing it with the special \[MASK\] symbol: ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-15.gif) where _m_ denotes the one-hot vector corresponding to \[MASK\], and _α__t_ ∈ \[0, 1\] is a monotonically decreasing noise schedule. This produces a partially masked paired sequence ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-5.gif). Ophiuchus-Ab is trained as denoiser to recover the original residues at masked positions, yielding the denoising objective ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/graphic-16.gif) where _t_ is sampled uniformly from \[0, 1\], _x_0 is the ground-truth paired antibody sequence, and **I**\[_·_\] denotes the indicator function.

To further improve modeling flexibility, learning efficiency, and robustness, we introduce three complementary design choices within the diffusion language modeling framework.

#### 4.2.3 Unified Training

To facilitate flexible sampling and accommodate diverse downstream design tasks, we assign independent noise levels, _t__h_ and _t__l_, to the heavy and light chains, respectively. This allows the model to observe and learn from asymmetric corruption patterns between the two chains, enabling it to model joint, marginal, and conditional distributions over paired antibody sequences. As a result, Ophiuchus-Ab naturally supports a wide range of applications, including CDR infilling, antibody humanization, and light-chain pairing.

During training, with a probability of 0.125, we randomly mask all tokens from either the heavy or light chain. This allows the model to handle both full antibody sequences and single-chain data, as the missing chain is masked when only one chain is available. This flexibility enables our model to tackle tasks involving singlechain sequences. Moreover, this approach facilitates the use of classifier-free guidance (CFG) \[[113](#ref-113)\] during inference to further improve sampling performance.

#### 4.2.4 Emphasize the modeling of the non-germline residues

To prioritize the learning of non-germline residues, particularly those within the CDR regions, we replace the standard cross-entropy loss used in traditional diffusion language models \[[109](#ref-109), [110](#ref-110)\] with focal loss \[[50](#ref-50)\]. Focal loss dynamically down-weights the loss for well-predicted labels, thereby focusing the model’s attention on more challenging predictions, such as the CDR regions \[[49](#ref-49)\]. This approach ensures that the model effectively learns the crucial non-germline mutations, which are essential for antibody understanding.

#### 4.2.5 Complementary Masking

The random masking in diffusion training means that each noised sample provides only a partial learning signal. To improve data efficiency, we adopt complementary masking \[[51](#ref-51)\], which ensures 100% token utilization and accelerates convergence. The core principle is to generate two antithetical training instances from a single source sequence _x_0. Specifically, for each source sequence _x_0, we generate two complementary noised sequences: a primary sequence _x__t_ using a random mask, and a complementary sequence ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-6.gif) using its logical inverse. Training on both _x__t_ and ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-7.gif) in the same batch guarantees that every token is observed in its unmasked form exactly once. This eliminates token-level sampling bias and provides a more uniform and robust learning signal at each optimization step.

#### 4.2.6 Sampling

As illustrated in [Fig. 1b](#F1), we discretize the reverse diffusion process to sample from the model distribution _p__θ_(_x_0), starting from a fully masked sequence. The total number of sampling steps is treated as a hyperparameter, providing a natural trade-off between sampling efficiency and generation quality. By default, timesteps are uniformly spaced. At each reverse step from time _t_ ∈ (0, 1\] to _s_ ∈ \[0, _t_), the current sequence _x__t_ is fed into Ophiuchus-Ab to simultaneously predict all masked tokens. To obtain the next state _x__s_, we then remask a fraction ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2026/02/04/2026.02.02.703197/embed/inline-graphic-8.gif) of the predicted tokens in expectation, ensuring that the reverse transition remains consistent with the forward noising process \[[46](#ref-46), [47](#ref-47)\].

In principle, the remasking operation is performed uniformly at random. However, recent work \[[52](#ref-52)\] has shown that diffusion language models can suffer from imbalanced learning across subproblems of varying difficulty. As a consequence, naive random unmasking during inference may over-rely on poorly trained marginals, leading to unstable or suboptimal generations. To mitigate this issue, we adopt adaptive sampling strategies that prioritize the unmasking of low-confidence predictions, resulting in more reliable and stable generation.

This sampling framework naturally generalizes to a wide range of antibody design tasks. Unconditional sequence generation is achieved by initializing the process from a fully masked sequence, while conditional tasks such as CDR or other region infilling are realized by masking only the target regions and keeping the remaining tokens fixed. The reverse diffusion process then fills in the masked positions in a globally consistent manner, without requiring task-specific model modifications or specialized decoding procedures.

### 4.3 Implementation details

The models were trained on 8 NVIDIA A100 GPUs with mixed-precision training enabled. The global batch size was set to 128, corresponding to a per-GPU batch size of 16. Optimization was performed using AdamW with a learning rate of 4 × 10−5, _β_1 = 0.9, _β_2 = 0.98, and a weight decay of 0.01. We employed a polynomial learningrate scheduler with 2k warm-up steps, and trained the model for a total of 100k optimization steps.

Declarations
------------

### Data availability

We pre-trained Ophiuchus-Ab on paired antibody sequences from the OAS database \[[21](#ref-21)\] using custom training splits, and evaluated it on the following datasets:

*   SAbDab \[[20](#ref-20)\]
    
*   GDPa1 \[[83](#ref-83)\]
    
*   Binding affinity \[[87](#ref-87)\]
    
*   Antibody specificity \[[93](#ref-93)\]
    

References
----------

1.  \[1\].[↵](#xref-ref-1-1 "View reference [1] in text")
    
    Mhanna, V., Bashour, H., Lê Quý, K., Barennes, P., Rawat, P., Greiff, V., Mariotti-Ferrandiz, E.: Adaptive immune receptor repertoire analysis. Nature Reviews Methods Primers 4(1), 6 (2024)
    
2.  \[2\].[↵](#xref-ref-2-1 "View reference [2] in text")
    
    Jaffe, D.B., Shahi, P., Adams, B.A., Chrisman, A.M., Finnegan, P.M., Raman, N., Royall, A.E., Tsai, F., Vollbrecht, T., Reyes, D.S., et al: Functional antibodies exhibit light chain coherence. Nature 611(7935), 352–357 (2022)
    
3.  \[3\].[↵](#xref-ref-3-1 "View reference [3] in text")
    
    Nelson, A.L., Dhimolea, E., Reichert, J.M.: Development trends for human mon-oclonal antibody therapeutics. Nature reviews drug discovery 9(10), 767–774 (2010)
    
4.  \[4\].
    
    Lu, R.-M., Hwang, Y.-C., Liu, I.-J., Lee, C.-C., Tsai, H.-Z., Li, H.-J., Wu, H.-C.: Development of therapeutic antibodies for the treatment of diseases. Journal of biomedical science 27, 1–30 (2020)
    
5.  \[5\].
    
    Chandran, S.S., Klebanoff, C.A.: T cell receptor-based cancer immunotherapy: emerging efficacy and pathways of resistance. Immunological reviews 290(1), 127–147 (2019)
    
6.  \[6\].[↵](#xref-ref-6-1 "View reference [6] in text")
    
    Dhillon, S.: Tebentafusp: first approval. Drugs 82(6), 703–710 (2022)
    
7.  \[7\].[↵](#xref-ref-7-1 "View reference [7] in text")
    
    Tan, E.M., Zhang, J.: Autoantibodies to tumor-associated antigens: reporters from the immune system. Immunological reviews 222(1), 328–340 (2008)
    
8.  \[8\].[↵](#xref-ref-8-1 "View reference [8] in text")
    
    Simpson, R.C., Shanahan, E.R., Scolyer, R.A., Long, G.V.: Towards modulating the gut microbiota to enhance the efficacy of immune-checkpoint inhibitors. Nature Reviews Clinical Oncology 20(10), 697–715 (2023)
    
9.  \[9\].[↵](#xref-ref-9-1 "View reference [9] in text")
    
    Goldmacher, V.S., Kovtun, Y.V.: Antibody–drug conjugates: using monoclonal antibodies for delivery of cytotoxic payloads to cancer cells. Therapeutic delivery 2(3), 397–416 (2011)
    
10.  \[10\].[↵](#xref-ref-10-1 "View reference [10] in text")
     
     Hudis, C.A.: Trastuzumab—mechanism of action and use in clinical practice. New England journal of medicine 357(1), 39–51 (2007)
     
11.  \[11\].[↵](#xref-ref-11-1 "View reference [11] in text")
     
     Garon, E.B., Rizvi, N.A., Hui, R., Leighl, N., Balmanoukian, A.S., Eder, J.P., Patnaik, A., Aggarwal, C., Gubens, M., Horn, L., et al: Pembrolizumab for the treatment of non–small-cell lung cancer. New England journal of medicine 372(21), 2018–2028 (2015)
     
12.  \[12\].[↵](#xref-ref-12-1 "View reference [12] in text")
     
     Ansell, S.M., Lesokhin, A.M., Borrello, I., Halwani, A., Scott, E.C., Gutierrez, M., Schuster, S.J., Millenson, M.M., Cattry, D., Freeman, G.J., et al: Pd-1 blockade with nivolumab in relapsed or refractory hodgkin’s lymphoma. New England Journal of Medicine 372(4), 311–319 (2015)
     
13.  \[13\].[↵](#xref-ref-13-1 "View reference [13] in text")
     
     Labrijn, A.F., Janmaat, M.L., Reichert, J.M., Parren, P.W.: Bispecific antibod-ies: a mechanistic review of the pipeline. Nature reviews Drug discovery 18(8), 585–608 (2019)
     
14.  \[14\].[↵](#xref-ref-14-1 "View reference [14] in text")
     
     Chau, C.H., Steeg, P.S., Figg, W.D.: Antibody–drug conjugates for cancer. The Lancet 394(10200), 793–804 (2019)
     
15.  \[15\].[↵](#xref-ref-15-1 "View reference [15] in text")
     
     Smith, G.P.: Filamentous fusion phage: novel expression vectors that display cloned antigens on the virion surface. Science 228(4705), 1315–1317 (1985)
     
16.  \[16\].[↵](#xref-ref-16-1 "View reference [16] in text")
     
     Laustsen, A.H., Greiff, V., Karatt-Vellatt, A., Muyldermans, S., Jenkins, T.P.: Animal immunization, in vitro display technologies, and machine learning for antibody discovery. Trends in Biotechnology 39(12), 1263–1273 (2021)
     
17.  \[17\].[↵](#xref-ref-17-1 "View reference [17] in text")
     
     Lo, B.K.: Antibody humanization by cdr grafting. In: Antibody Engineering: Methods and Protocols, pp. 135–159. Springer, ??? (2004)
     
18.  \[18\].[↵](#xref-ref-18-1 "View reference [18] in text")
     
     Winter, G., Harris, W.J.: Humanized antibodies. Immunology today 14(6), 243– 246 (1993)
     
19.  \[19\].[↵](#xref-ref-19-1 "View reference [19] in text")
     
     Kim, J., McFee, M., Fang, Q., Abdin, O., Kim, P.M.: Computational and artificial intelligence-based methods for antibody development. Trends in pharmacological sciences 44(3), 175–189 (2023)
     
20.  \[20\].[↵](#xref-ref-20-1 "View reference [20] in text")
     
     Dunbar, J., Krawczyk, K., Leem, J., Baker, T., Fuchs, A., Georges, G., Shi, J., Deane, C.M.: Sabdab: the structural antibody database. Nucleic acids research 42(D1), 1140–1146 (2014)
     
21.  \[21\].[↵](#xref-ref-21-1 "View reference [21] in text")
     
     Olsen, T.H., Boyles, F., Deane, C.M.: Observed antibody space: A diverse database of cleaned, annotated, and translated unpaired and paired antibody sequences. Protein Science 31(1), 141–146 (2022)
     
22.  \[22\].[↵](#xref-ref-22-1 "View reference [22] in text")
     
     Zhao, W.X., Zhou, K., Li, J., Tang, T., Wang, X., Hou, Y., Min, Y., Zhang, B., Zhang, J., Dong, Z., et al: A survey of large language models. arXiv preprint arxiv:2303.18223 1(2) (2023)
     
23.  \[23\].[↵](#xref-ref-23-1 "View reference [23] in text")
     
     Naveed, H., Khan, A.U., Qiu, S., Saqib, M., Anwar, S., Usman, M., Akhtar, N., Barnes, N., Mian, A.: A comprehensive overview of large language models. ACM Transactions on Intelligent Systems and Technology 16(5), 1–72 (2025)
     
24.  \[24\].[↵](#xref-ref-24-1 "View reference [24] in text")
     
     Devlin, J., Chang, M.-W., Lee, K., Toutanova, K.: Bert: Pre-training of deep bidirectional transformers for language understanding. In: Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies, Volume 1 (long and Short Papers), pp. 4171–4186 (2019)
     
25.  \[25\].[↵](#xref-ref-25-1 "View reference [25] in text")
     
     Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J.D., Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G., Askell, A., et al: Language models are few-shot learners. Advances in neural information processing systems 33, 1877–1901 (2020)
     
26.  \[26\].[↵](#xref-ref-26-1 "View reference [26] in text")
     
     Xiao, Y., Zhao, W., Zhang, J., Jin, Y., Zhang, H., Ren, Z., Sun, R., Wang, H., Wan, G., Lu, P., et al: Protein large language models: A comprehensive survey. arXiv preprint arxiv:2502.17504 (2025)
     
27.  \[27\].[↵](#xref-ref-27-1 "View reference [27] in text")
     
     Fan, W., Zhou, Y., Wang, S., Yan, Y., Liu, H., Zhao, Q., Song, L., Li, Q.: Computational protein science in the era of large language models (llms). arXiv preprint arxiv:2501.10282 (2025)
     
28.  \[28\].[↵](#xref-ref-28-1 "View reference [28] in text")
     
     Elnaggar, A., Heinzinger, M., Dallago, C., Rehawi, G., Wang, Y., Jones, L., Gibbs, T., Feher, T., Angerer, C., Steinegger, M., et al: Prottrans: Toward understanding the language of life through self-supervised learning. IEEE transactions on pattern analysis and machine intelligence 44(10), 7112–7127 (2021)
     
29.  \[29\].[↵](#xref-ref-29-1 "View reference [29] in text")
     
     Rives, A., Meier, J., Sercu, T., Goyal, S., Lin, Z., Liu, J., Guo, D., Ott, M., Zitnick, C.L., Ma, J., et al: Biological structure and function emerge from scaling unsupervised learning to 250 million protein sequences. Proceedings of the National Academy of Sciences 118(15), 2016239118 (2021)
     
30.  \[30\].[↵](#xref-ref-30-1 "View reference [30] in text")
     
     Lin, Z., Akin, H., Rao, R., Hie, B., Zhu, Z., Lu, W., Smetanin, N., Verkuil, R., Kabeli, O., Shmueli, Y., et al: Evolutionary-scale prediction of atomic-level protein structure with a language model. Science 379(6637), 1123–1130 (2023)
     
31.  \[31\].[↵](#xref-ref-31-1 "View reference [31] in text")
     
     Meier, J., Rao, R., Verkuil, R., Liu, J., Sercu, T., Rives, A.: Language models enable zero-shot prediction of the effects of mutations on protein function. Advances in neural information processing systems 34, 29287–29303 (2021)
     
32.  \[32\].[↵](#xref-ref-32-1 "View reference [32] in text")
     
     Ferruz, N., Schmidt, S., Höcker, B.: Protgpt2 is a deep unsupervised language model for protein design. Nature communications 13(1), 4348 (2022)
     
33.  \[33\].[↵](#xref-ref-33-1 "View reference [33] in text")
     
     Nijkamp, E., Ruffolo, J.A., Weinstein, E.N., Naik, N., Madani, A.: Progen2: exploring the boundaries of protein language models. Cell systems 14(11), 968– 978 (2023)
     
34.  \[34\].[↵](#xref-ref-34-1 "View reference [34] in text")
     
     Chen, B., Cheng, X., Li, P., Geng, Y.-a., Gong, J., Li, S., Bei, Z., Tan, X., Wang, B., Zeng, X., et al: Xtrimopglm: unified 100-billion-parameter pretrained transformer for deciphering the language of proteins. Nature Methods, 1–12 (2025)
     
35.  \[35\].[↵](#xref-ref-35-1 "View reference [35] in text")
     
     Ferruz, N., Höcker, B.: Controllable protein design with language models. Nature Machine Intelligence 4(6), 521–532 (2022)
     
36.  \[36\].[↵](#xref-ref-36-1 "View reference [36] in text")
     
     Zhu, Y., Kong, Z., Wu, J., Liu, W., Han, Y., Yin, M., Xu, H., Hsieh, C.-Y., Hou, T.: Generative ai for controllable protein sequence design: A survey. arXiv preprint arxiv:2402.10516 (2024)
     
37.  \[37\].[↵](#xref-ref-37-1 "View reference [37] in text")
     
     Ruffolo, J.A., Gray, J.J., Sulam, J.: Deciphering antibody affinity maturation with language models and weakly supervised learning. arXiv preprint arxiv:2112.07782 (2021)
     
38.  \[38\].[↵](#xref-ref-38-1 "View reference [38] in text")
     
     Olsen, T.H., Moal, I.H., Deane, C.M.: Ablang: an antibody language model for completing antibody sequences. Bioinformatics Advances 2(1), 046 (2022)
     
39.  \[39\].[↵](#xref-ref-39-1 "View reference [39] in text")
     
     Leem, J., Mitchell, L.S., Farmery, J.H., Barton, J., Galson, J.D.: Deciphering the language of antibodies using self-supervised learning. Patterns 3(7) (2022)
     
40.  \[40\].[↵](#xref-ref-40-1 "View reference [40] in text")
     
     Shuai, R.W., Ruffolo, J.A., Gray, J.J.: Iglm: Infilling language modeling for antibody sequence design. Cell Systems 14(11), 979–989 (2023)
     
41.  \[41\].[↵](#xref-ref-41-1 "View reference [41] in text")
     
     Singh, R., Im, C., Qiu, Y., Mackness, B., Gupta, A., Joren, T., Sledzieski, S., Erlach, L., Wendt, M., Fomekong Nanfack, Y., et al: Learning the language of antibody hypervariability. Proceedings of the National Academy of Sciences 122(1), 2418918121 (2025)
     
42.  \[42\].[↵](#xref-ref-42-1 "View reference [42] in text")
     
     Yin, M., Zhou, H., Wu, J., Zhu, Y., Zhan, Y., Kong, Z., Xu, H., Hsieh, C.-Y., Chen, J., Hou, T., et al: S2alm: Sequence-structure pre-trained large language model for comprehensive antibody representation learning. Research 8, 0721 (2025)
     
43.  \[43\].[↵](#xref-ref-43-1 "View reference [43] in text")
     
     Burbach, S.M., Briney, B.: Improving antibody language models with native pairing. Patterns 5(5) (2024)
     
44.  \[44\].[↵](#xref-ref-44-1 "View reference [44] in text")
     
     Turnbull, O.M., Oglic, D., Croasdale-Wood, R., Deane, C.M.: p-iggen: a paired antibody generative language model. Bioinformatics 40(11), 659 (2024)
     
45.  \[45\].[↵](#xref-ref-45-1 "View reference [45] in text")
     
     Kenlay, H., Dreyer, F.A., Kovaltsuk, A., Miketa, D., Pires, D., Deane, C.M.: Large scale paired antibody language models. PLOS Computational Biology 20(12), 1012646 (2024)
     
46.  \[46\].[↵](#xref-ref-46-1 "View reference [46] in text")
     
     Austin, J., Johnson, D.D., Ho, J., Tarlow, D., Van Den Berg, R.: Structured denoising diffusion models in discrete state-spaces. Advances in neural information processing systems 34, 17981–17993 (2021)
     
47.  \[47\].[↵](#xref-ref-47-1 "View reference [47] in text")
     
     Sahoo, S.S., Arriola, M., Gokaslan, A., Marroquin, E.M., Rush, A.M., Schiff, Y., Chiu, J.T., Kuleshov, V.: Simple and effective masked diffusion language models. In: The Thirty-eighth Annual Conference on Neural Information Processing Systems (2024). [https://openreview.net/forum?id=L4uaAR4ArM](https://openreview.net/forum?id=L4uaAR4ArM)
     
48.  \[48\].[↵](#xref-ref-48-1 "View reference [48] in text")
     
     Ullanat, V., Jing, B., Sledzieski, S., Berger, B.: Learning the language of proteinprotein interactions. bioRxiv (2025)
     
49.  \[49\].[↵](#xref-ref-49-1 "View reference [49] in text")
     
     Olsen, T.H., Moal, I.H., Deane, C.M.: Addressing the antibody germline bias and its effect on language models for improved antibody design. Bioinformatics 40(11), 618 (2024)
     
50.  \[50\].[↵](#xref-ref-50-1 "View reference [50] in text")
     
     Lin, T.-Y., Goyal, P., Girshick, R., He, K., Dollár, P.: Focal loss for dense object detection. In: Proceedings of the IEEE International Conference on Computer Vision, pp. 2980–2988 (2017)
     
51.  \[51\].[↵](#xref-ref-51-1 "View reference [51] in text")
     
     Li, S., Kallidromitis, K., Bansal, H., Gokul, A., Kato, Y., Kozuka, K., Kuen, J., Lin, Z., Chang, K.-W., Grover, A.: Lavida: A large diffusion language model for multimodal understanding. arXiv preprint arxiv:2505.16839 (2025)
     
52.  \[52\].[↵](#xref-ref-52-1 "View reference [52] in text")
     
     Kim, J., Shah, K., Kontonis, V., Kakade, S.M., Chen, S.: Train for the worst, plan for the best: Understanding token ordering in masked diffusions. In: Forty-second International Conference on Machine Learning (2025). [https://openreview.net/forum?id=DjJmre5IkP](https://openreview.net/forum?id=DjJmre5IkP)
     
53.  \[53\].[↵](#xref-ref-53-1 "View reference [53] in text")
     
     Jin, W., Wohlwend, J., Barzilay, R., Jaakkola, T.S.: Iterative refinement graph neural network for antibody sequence-structure co-design. In: International Conference on Learning Representations (2022). [https://openreview.net/forum?id=LI2bhrE\_2A](https://openreview.net/forum?id=LI2bhrE_2A)
     
54.  \[54\].[↵](#xref-ref-54-1 "View reference [54] in text")
     
     Atkinson, T., Barrett, T.D., Cameron, S., Guloglu, B., Greenig, M., Tan, C.B., Robinson, L., Graves, A., Copoiu, L., Laterre, A.: Protein sequence modelling with bayesian flow networks. Nature Communications 16(1), 3197 (2025)
     
55.  \[55\].[↵](#xref-ref-55-1 "View reference [55] in text")
     
     Wang, R., Wu, F., Gao, X., Wu, J., Zhao, P., Yao, J.: IgGM: A generative model for functional antibody and nanobody design. In: The Thirteenth International Conference on Learning Representations (2025). [https://openreview.net/forum?id=zmmfsJpYcq](https://openreview.net/forum?id=zmmfsJpYcq)
     
56.  \[56\].[↵](#xref-ref-56-1 "View reference [56] in text")
     
     Kong, X., Huang, W., Liu, Y.: Conditional antibody design as 3d equivariant graph translation. In: The Eleventh International Conference on Learning Representations (2023). [https://openreview.net/forum?id=LFHFQbjxIiP](https://openreview.net/forum?id=LFHFQbjxIiP)
     
57.  \[57\].[↵](#xref-ref-57-1 "View reference [57] in text")
     
     Kong, X., Huang, W., Liu, Y.: End-to-end full-atom antibody design. In: International Conference on Machine Learning, pp. 17409–17429 (2023). PMLR
     
58.  \[58\].[↵](#xref-ref-58-1 "View reference [58] in text")
     
     Ruffolo, J.A., Chu, L.-S., Mahajan, S.P., Gray, J.J.: Fast, accurate antibody structure prediction from deep learning on massive set of natural antibodies. Nature communications 14(1), 2389 (2023)
     
59.  \[59\].[↵](#xref-ref-59-1 "View reference [59] in text")
     
     Abramson, J., Adler, J., Dunger, J., Evans, R., Green, T., Pritzel, A., Ronneberger, O., Willmore, L., Ballard, A.J., Bambrick, J., et al: Accurate structure prediction of biomolecular interactions with alphafold 3. Nature 630(8016), 493–500 (2024)
     
60.  \[60\].[↵](#xref-ref-60-1 "View reference [60] in text")
     
     Choi, Y., Hua, C., Sentman, C.L., Ackerman, M.E., Bailey-Kellogg, C.: Antibody humanization by structure-based computational protein design. In: MAbs, vol. 7, pp. 1045–1057 (2015). Taylor & Francis
     
61.  \[61\].[↵](#xref-ref-61-1 "View reference [61] in text")
     
     Gordon, G.L., Raybould, M.I., Wong, A., Deane, C.M.: Prospects for the computational humanization of antibodies and nanobodies. Frontiers in Immunology 15, 1399438 (2024)
     
62.  \[62\].[↵](#xref-ref-62-1 "View reference [62] in text")
     
     Chinery, L., Jeliazkov, J.R., Deane, C.M.: Humatch-fast, gene-specific joint humanisation of antibody heavy and light chains. In: MAbs, vol. 16, p. 2434121 (2024). Taylor & Francis
     
63.  \[63\].[↵](#xref-ref-63-1 "View reference [63] in text")
     
     Tennenhouse, A., Khmelnitsky, L., Khalaila, R., Yeshaya, N., Noronha, A., Lindzen, M., Makowski, E.K., Zaretsky, I., Sirkis, Y.F., Galon-Wolfenson, Y., et al: Computational optimization of antibody humanness and stability by systematic energy-based ranking. Nature biomedical engineering 8(1), 30–44 (2024)
     
64.  \[64\].[↵](#xref-ref-64-1 "View reference [64] in text")
     
     Ma, J., Wu, F., Xu, T., Xu, S., Liu, W., Yan, L., Qu, M., Yang, X., Bai, Q., Xiao, J., et al: An adaptive autoregressive diffusion approach to design active humanized antibodies and nanobodies. Nature Machine Intelligence, 1–15 (2025)
     
65.  \[65\].[↵](#xref-ref-65-1 "View reference [65] in text")
     
     Greenig, M., Zhao, H., Radenkovic, V., Ramon, A., Sormanni, P.: Igcraft: A versatile sequence generation framework for antibody discovery and engineering. In: ICLR 2025 Workshop on Generative and Experimental Perspectives for Biomolecular Design
     
66.  \[66\].[↵](#xref-ref-66-1 "View reference [66] in text")
     
     Prihoda, D., Maamary, J., Waight, A., Juan, V., Fayadat-Dilman, L., Svozil, D., Bitton, D.A.: Biophi: A platform for antibody design, humanization, and humanness evaluation based on natural antibody repertoires and deep learning. In: MAbs, vol. 14, p. 2020203 (2022). Taylor & Francis
     
67.  \[67\].[↵](#xref-ref-67-1 "View reference [67] in text")
     
     Ramon, A., Ali, M., Atkinson, M., Saturnino, A., Didi, K., Visentin, C., Ricagno, S., Xu, X., Greenig, M., Sormanni, P.: Assessing antibody and nanobody nativeness for hit selection and humanization with abnativ. Nature Machine Intelligence 6(1), 74–91 (2024)
     
68.  \[68\].[↵](#xref-ref-68-1 "View reference [68] in text")
     
     Guo, D., Dunn-Walters, D.K., Fraternali, F., Ng, J.C.: Immunomatch learns and predicts cognate pairing of heavy and light immunoglobulin chains. Nature Methods, 1–12 (2025)
     
69.  \[69\].[↵](#xref-ref-69-1 "View reference [69] in text")
     
     Sela-Culang, I., Kunik, V., Ofran, Y.: The structural basis of antibody-antigen recognition. Frontiers in immunology 4, 302 (2013)
     
70.  \[70\].[↵](#xref-ref-70-1 "View reference [70] in text")
     
     Capel, H.L., Ellmen, I., Murray, C.J., Mignone, G., Black, M., Clarke, B., Breen, C., Tierney, S., Dougan, P., Buick, R.J., et al: Lichen: Light-chain immunoglobulin sequence generation conditioned on the heavy chain and experimental needs. bioRxiv, 2025–08 (2025)
     
71.  \[71\].[↵](#xref-ref-71-1 "View reference [71] in text")
     
     Dunbar, J., Deane, C.M.: Anarci: antigen receptor numbering and receptor classification. Bioinformatics 32(2), 298–300 (2016)
     
72.  \[72\].[↵](#xref-ref-72-1 "View reference [72] in text")
     
     Cock, P.J., Antao, T., Chang, J.T., Chapman, B.A., Cox, C.J., Dalke, A., Friedberg, I., Hamelryck, T., Kauff, F., Wilczynski, B., et al: Biopython: freely available python tools for computational molecular biology and bioinformatics. Bioinformatics 25(11), 1422 (2009)
     
73.  \[73\].[↵](#xref-ref-73-1 "View reference [73] in text")
     
     Frey, N.C., Berenberg, D., Zadorozhny, K., Kleinhenz, J., Lafrance-Vanasse, J., Hotzel, I., Wu, Y., Ra, S., Bonneau, R., Cho, K., Loukas, A., Gligorijevic, V., Saremi, S.: Protein discovery with discrete walk-jump sampling. In: The Twelfth International Conference on Learning Representations (2024). [https://openreview.net/forum?id=zMPHKOmQNb](https://openreview.net/forum?id=zMPHKOmQNb)
     
74.  \[74\].[↵](#xref-ref-74-1 "View reference [74] in text")
     
     Jiang, K., Yan, Z., Di Bernardo, M., Sgrizzi, S.R., Villiger, L., Kayabolen, A., Kim, B., Carscadden, J.K., Hiraizumi, M., Nishimasu, H., et al: Rapid in silico directed evolution by a protein language model with evolvepro. Science 387(6732), 6006 (2024)
     
75.  \[75\].[↵](#xref-ref-75-1 "View reference [75] in text")
     
     Raybould, M.I., Marks, C., Krawczyk, K., Taddese, B., Nowak, J., Lewis, A.P., Bujotzek, A., Shi, J., Deane, C.M.: Five computational developability guidelines for therapeutic antibody profiling. Proceedings of the National Academy of Sciences 116(10), 4025–4030 (2019)
     
76.  \[76\].[↵](#xref-ref-76-1 "View reference [76] in text")
     
     Hawkins, R.E., Russell, S.J., Winter, G.: Selection of phage antibodies by binding affinity: mimicking affinity maturation. Journal of molecular biology 226(3), 889–896 (1992)
     
77.  \[77\].[↵](#xref-ref-77-1 "View reference [77] in text")
     
     Michaud, G.A., Salcius, M., Zhou, F., Bangham, R., Bonin, J., Guo, H., Snyder, M., Predki, P.F., Schweitzer, B.I.: Analyzing antibody specificity with whole proteome microarrays. Nature biotechnology 21(12), 1509–1512 (2003)
     
78.  \[78\].[↵](#xref-ref-78-1 "View reference [78] in text")
     
     Bailly, M., Mieczkowski, C., Juan, V., Metwally, E., Tomazela, D., Baker, J., Uchida, M., Kofman, E., Raoufi, F., Motlagh, S., et al: Predicting antibody developability profiles through early stage discovery screening. In: MAbs, vol. 12, p. 1743053 (2020). Taylor & Francis
     
79.  \[79\].[↵](#xref-ref-79-1 "View reference [79] in text")
     
     Zhang, W., Wang, H., Feng, N., Li, Y., Gu, J., Wang, Z.: Developability assessment at early-stage discovery to enable development of antibody-derived therapeutics. Antibody Therapeutics 6(1), 13–29 (2023)
     
80.  \[80\].[↵](#xref-ref-80-1 "View reference [80] in text")
     
     Jain, T., Sun, T., Durand, S., Hall, A., Houston, N.R., Nett, J.H., Sharkey, B., Bobrowicz, B., Caffry, I., Yu, Y., et al: Biophysical properties of the clinicalstage antibody landscape. Proceedings of the National Academy of Sciences 114(5), 944–949 (2017)
     
81.  \[81\].[↵](#xref-ref-81-1 "View reference [81] in text")
     
     Ahmed, L., Gupta, P., Martin, K.P., Scheer, J.M., Nixon, A.E., Kumar, S.: Intrinsic physicochemical profile of marketed antibody-based biotherapeutics. Proceedings of the National Academy of Sciences 118(37), 2020577118 (2021)
     
82.  \[82\].[↵](#xref-ref-82-1 "View reference [82] in text")
     
     Jain, T., Boland, T., Vásquez, M.: Identifying developability risks for clinical progression of antibodies using high-throughput in vitro and in silico approaches. In: MAbs, vol. 15, p. 2200540 (2023). Taylor & Francis
     
83.  \[83\].[↵](#xref-ref-83-1 "View reference [83] in text")
     
     Arsiwala, A., Bhatt, R., Yang, Y., Quintero Cadena, P., Anderson, K., Ao, X., Niekerk, L., Rosenbaum, A., Bhatt, A., Smith, A., et al: A high-throughput platform for biophysical antibody developability assessment to enable ai/ml model training. bioRxiv, 2025–05 (2025)
     
84.  \[84\].[↵](#xref-ref-84-1 "View reference [84] in text")
     
     Kalejaye, L., Wu, I.-E., Terry, T., Lai, P.-K.: Deepsp: Deep learning-based spatial properties to predict monoclonal antibody stability. Computational and Structural Biotechnology Journal 23, 2220–2229 (2024)
     
85.  \[85\].[↵](#xref-ref-85-1 "View reference [85] in text")
     
     Biswas, S., Khimulya, G., Alley, E.C., Esvelt, K.M., Church, G.M.: Low-n protein engineering with data-efficient deep learning. Nature methods 18(4), 389–396 (2021)
     
86.  \[86\].[↵](#xref-ref-86-1 "View reference [86] in text")
     
     Hie, B.L., Shanker, V.R., Xu, D., Bruun, T.U., Weidenbacher, P.A., Tang, S., Wu, W., Pak, J.E., Kim, P.S.: Efficient evolution of human antibodies from general protein language models. Nature Biotechnology 42(2), 275–283 (2024)
     
87.  \[87\].[↵](#xref-ref-87-1 "View reference [87] in text")
     
     Desautels, T., Zemla, A., Lau, E., Franco, M., Faissol, D.: Rapid in silico design of antibodies targeting sars-cov-2 using machine learning and supercomputing. BioRxiv, 2020–04 (2020)
     
88.  \[88\].[↵](#xref-ref-88-1 "View reference [88] in text")
     
     Zhu, Z., Chakraborti, S., He, Y., Roberts, A., Sheahan, T., Xiao, X., Hensley, L.E., Prabakaran, P., Rockx, B., Sidorov, I.A., et al: Potent cross-reactive neutralization of sars coronavirus isolates by human monoclonal antibodies. Proceedings of the National Academy of Sciences 104(29), 12123–12128 (2007)
     
89.  \[89\].[↵](#xref-ref-89-1 "View reference [89] in text")
     
     Delgado, J., Radusky, L.G., Cianferoni, D., Serrano, L.: Foldx 5.0: working with rna, small molecules and a new graphical interface. Bioinformatics 35(20), 4168– 4169 (2019)
     
90.  \[90\].[↵](#xref-ref-90-1 "View reference [90] in text")
     
     Leaver-Fay, A., O’meara, M.J., Tyka, M., Jacak, R., Song, Y., Kellogg, E.H., Thompson, J., Davis, I.W., Pache, R.A., Lyskov, S., et al: Scientific benchmarks for guiding macromolecular energy function improvement. In: Methods in Enzymology vol. 523, pp. 109–143. Elsevier, ??? (2013)
     
91.  \[91\].[↵](#xref-ref-91-1 "View reference [91] in text")
     
     Barlow, K.A., Conchúir, S.O., Thompson, S., Suresh, P., Lucas, J.E., Heinonen, M., Kortemme, T.: Flex ddg: Rosetta ensemble-based estimation of changes in protein-protein binding affinity upon mutation. The journal of physical chemistry. B 122(21), 5389 (2018)
     
92.  \[92\].[↵](#xref-ref-92-1 "View reference [92] in text")
     
     Ausserwöger, H., Schneider, M.M., Herling, T.W., Arosio, P., Invernizzi, G., Knowles, T.P., Lorenzen, N.: Non-specificity as the sticky problem in therapeutic antibody development. Nature Reviews Chemistry 6(12), 844–861 (2022)
     
93.  \[93\].[↵](#xref-ref-93-1 "View reference [93] in text")
     
     Burbach, S.M., Briney, B.: A curriculum learning approach to training antibody language models. PLOS Computational Biology 21(9), 1–16 (2025) doi:10.1371/journal.pcbi.1013473
     
94.  \[94\].[↵](#xref-ref-94-1 "View reference [94] in text")
     
     Barton, J., Galson, J.D., Leem, J.: Enhancing antibody language models with structural information. BioRxiv, 2023–12 (2024)
     
95.  \[95\].[↵](#xref-ref-95-1 "View reference [95] in text")
     
     Nie, S., Zhu, F., You, Z., Zhang, X., Ou, J., Hu, J., Zhou, J., Lin, Y., Wen, J.-R., Li, C.: Large language diffusion models. arXiv preprint arxiv:2502.09992 (2025)
     
96.  \[96\].[↵](#xref-ref-96-1 "View reference [96] in text")
     
     Dauparas, J., Anishchenko, I., Bennett, N., Bai, H., Ragotte, R.J., Milles, L.F., Wicky, B.I., Courbet, A., Haas, R.J., Bethel, N., et al: Robust deep learning– based protein sequence design using proteinmpnn. Science 378(6615), 49–56 (2022)
     
97.  \[97\].
     
     Zhu, Y., Wu, J., Li, Q., Yan, J., Yin, M., Wu, W., Li, M., Ye, J., Wang, Z., Wu, J.: Bridge-if: Learning inverse protein folding with markov bridges. Advances in Neural Information Processing Systems 37, 39901–39922 (2024)
     
98.  \[98\].[↵](#xref-ref-98-1 "View reference [98] in text")
     
     Sun, Z.-Y., Yuan, J., Jaiswal, D., Ge, J., Liang, T., Wei, J., Cao, J., Li, Y., Chu, X., Chen, Y., et al: Antibmpnn: Structure-guided graph neural networks for precision antibody engineering. Advanced Science, 04278 (2025)
     
99.  \[99\].[↵](#xref-ref-99-1 "View reference [99] in text")
     
     Sutton, R.S., Barto, A.G., et al: Reinforcement Learning: An Introduction vol. MIT press Cambridge, ??? (1998)
     
100.  \[100\].[↵](#xref-ref-100-1 "View reference [100] in text")
      
      Zhu, Y., Wu, J., Hu, C., Yan, J., Hou, T., Wu, J., et al: Sample-efficient multi-objective molecular optimization with gflownets. Advances in Neural Information Processing Systems 36, 79667–79684 (2023)
      
101.  \[101\].[↵](#xref-ref-101-1 "View reference [101] in text")
      
      Wasdin, P.T., Johnson, N.V., Janke, A.K., Held, S., Marinov, T.M., Jordaan, G., Gillespie, R.A., Vandenabeele, L., Pantouli, F., Powers, O.C., et al: Generation of antigen-specific paired-chain antibodies using large language models. Cell 188(25), 7206–7221 (2025)
      
102.  \[102\].[↵](#xref-ref-102-1 "View reference [102] in text")
      
      Steinegger, M., Söding, J.: Mmseqs2 enables sensitive protein sequence searching for the analysis of massive data sets. Nature biotechnology 35(11), 1026–1028 (2017)
      
103.  \[103\].[↵](#xref-ref-103-1 "View reference [103] in text")
      
      Guloglu, B., Bragança, M., Graves, A., Cameron, S., Atkinson, T., Copoiu, L., Laterre, A., Barrett, T.D.: Abbfn2: A flexible antibody foundation model based on bayesian flow networks. bioRxiv, 2025–04 (2025)
      
104.  \[104\].[↵](#xref-ref-104-1 "View reference [104] in text")
      
      Steinegger, M., Söding, J.: Clustering huge protein sequence sets in linear time. Nature communications 9(1), 2542 (2018)
      
105.  \[105\].[↵](#xref-ref-105-1 "View reference [105] in text")
      
      Liu, J., Chen, H., Zhang, Y.: A corporative language model for protein–protein interaction, binding affinity, and interface contact prediction. bioRxiv, 2025–07 (2025)
      
106.  \[106\].[↵](#xref-ref-106-1 "View reference [106] in text")
      
      Sohl-Dickstein, J., Weiss, E., Maheswaranathan, N., Ganguli, S.: Deep unsupervised learning using nonequilibrium thermodynamics. In: International Conference on Machine Learning, pp. 2256–2265 (2015). pmlr
      
107.  \[107\].[↵](#xref-ref-107-1 "View reference [107] in text")
      
      Ho, J., Jain, A., Abbeel, P.: Denoising diffusion probabilistic models. Advances in neural information processing systems 33, 6840–6851 (2020)
      
108.  \[108\].[↵](#xref-ref-108-1 "View reference [108] in text")
      
      Hoogeboom, E., Gritsenko, A.A., Bastings, J., Poole, B., Berg, R.v.d., Salimans, T.: Autoregressive diffusion models. arXiv preprint arxiv:2110.02037 (2021)
      
109.  \[109\].[↵](#xref-ref-109-1 "View reference [109] in text")
      
      Wang, X., Zheng, Z., Ye, F., Xue, D., Huang, S., Gu, Q.: Diffusion language models are versatile protein learners. arXiv preprint arxiv:2402.18567 (2024)
      
110.  \[110\].[↵](#xref-ref-110-1 "View reference [110] in text")
      
      Hayes, T., Rao, R., Akin, H., Sofroniew, N.J., Oktay, D., Lin, Z., Verkuil, R., Tran, V.Q., Deaton, J., Wiggert, M., et al: Simulating 500 million years of evolution with a language model. Science 387(6736), 850–858 (2025)
      
111.  \[111\].[↵](#xref-ref-111-1 "View reference [111] in text")
      
      Ye, J., Xie, Z., Zheng, L., Gao, J., Wu, Z., Jiang, X., Li, Z., Kong, L.: Dream 7b: Diffusion large language models. arXiv preprint arxiv:2508.15487 (2025)
      
112.  \[112\].[↵](#xref-ref-112-1 "View reference [112] in text")
      
      Yang, L., Tian, Y., Li, B., Zhang, X., Shen, K., Tong, Y., Wang, M.: Mmada: Multimodal large diffusion language models. arXiv preprint arxiv:2505.15809 (2025)
      
113.  \[113\].[↵](#xref-ref-113-1 "View reference [113] in text")
      
      Ho, J., Salimans, T.: Classifier-free diffusion guidance. arXiv preprint arxiv:2207.12598 (2022)
