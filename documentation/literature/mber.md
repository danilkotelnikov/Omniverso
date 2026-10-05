Abstract
--------

Recent machine learning approaches have achieved high success rates in designing protein binders that demonstrate _in vitro_ binding to their targets. While open models for unconstrained “minibinder” design have shown great experimental promise, methods for designing binders in specific formats, such as antibodies, have lagged behind in experimental success rates. In this work, we present mBER, an open-source protein binder design system capable of designing antibody-format binders with state-of-the-art experimental success rates. mBER builds on the ColabDesign framework, achieving successful antibody design primarily through the inclusion of informative sequence and structure conditioning information. Using mBER, we designed two libraries comprising over 1 million VHH binders against 436 diverse targets. We experimentally screened the two libraries against 145 of these targets, resulting in a dataset of over 100 million binding interactions. We achieved specific and significant design success against 45% of targets. In a filtered set of designs, we detect binding rates to specific epitopes as high as 38%. Through mBER, we demonstrate that format-specific binder design is possible with no additional training of underlying folding and language models. This work represents the largest reported _de novo_ protein design and validation campaign, and one of the first open-source methods to demonstrate double-digit percentage experimental success rates for antibody binder design.

1 Introduction
--------------

In the development of protein therapeutics, discovery of binders with specific affinity against targets of interest is a critical step. It has long been a goal of protein engineering to achieve rational design of such binders, enabling fine-grained control over biophysical properties relevant to developability and clinical efficacy \[[1](#ref-1)\].

Traditional methods for binder discovery often involve large-scale _in vitro_ screening of naive or immunization-derived libraries \[[2](#ref-2), [3](#ref-3), [4](#ref-4)\]. These methods produce binders with little control over sequence composition, epitope, or paratope, all of which can determine the success or failure of a drug in the clinic. Performing a series of follow-up assays to determine and filter on these properties is costly and time-consuming and offers no guarantee of reaching an optimal candidate from an initial set of binders.

Recent advances in AI for molecular modeling have opened up new avenues of binder discovery, enabling _de novo_ design of structure and sequence for epitope-targeted binders. To date, diffusion- and loss optimization-based methods have demonstrated the ability to design binders against diverse target sets with high experimental hit rates. Popular design methods such as RFDiffusion \[[5](#ref-5)\] and BindCraft \[[6](#ref-6)\] excel at generating unconstrained “minibinders”, small proteins with completely novel structures and sequences.

While these methods offer control over epitope targeting and some control over binder geometry, they fall short in their ability to impose constraints on binder sequence and structure. These design constraints are necessary for format-specific protein design, specifically the design of antibody-format drugs, which contain large, highly conserved framework regions, as well as structured diversity within variable regions \[[4](#ref-4), [7](#ref-7)\].

Antibodies represent the dominant format for protein therapeutics, with over 100 FDA-approved antibody drugs and established manufacturing, regulatory, and clinical development pathways. Decades of clinical experience have established predictable pharmacokinetics, immunogenicity profiles, and safety characteristics for antibody scaffolds \[[8](#ref-8)\]. Diverse antibody modalities such as single-domain VHHs are popular therapeutic formats for their small size and developability \[[9](#ref-9), [10](#ref-10)\]. The ability to design antibodies thus represents a more immediately translatable advance relative to minibinder design, combining the control and epitope-specificity of structural design with the proven therapeutic utility of the antibody format.

Multiple groups have reported success in generating _de novo_ antibodies with some _in vitro_ experimental success, including JAM and Chai-2 \[[11](#ref-11), [12](#ref-12)\]. To date, RFAntibody \[[13](#ref-13)\] and Germinal \[[14](#ref-14)\] are the only open-source models with experimental evidence supporting claims of successful _de novo_ antibody design. Germinal appeared contemporaneously with this work and presents similar methods and experimental success rates to our own; RFAntibody, in contrast, remains more computationally intensive with lower yields.

In this work, we present Manifold Binder Engineering and Refinement (mBER), a protein binder design system building on the work of ColabDesign and BindCraft that enables design of antibody binders with partially constrained sequences and structures. As our core contribution, we provide structural templates and sequence priors for VHH-format binders to AlphaFold-Multimer, and show that this conditioning is sufficient to guide backpropagation-based binder design of high-confidence multimeric folded structures. Using mBER, we design a pair of libraries totaling more than 1 million VHH-format binders to a set of 436 diverse targets, and experimentally screen these libraries against 145 of these targets, resulting in a rich dataset of on- and off-target binding interactions. Our libraries achieve specific and significant success against 65 of these targets, with per-binder success rates as high as 38% for some epitopes. We propose mBER as a method to generalize protein design to novel formats without requiring additional model training or finetuning to formats of interest.

2 Results
---------

### Building on AlphaFold2 Backpropagation Design Methods

The experimental success of minibinders generated by BindCraft \[[6](#ref-6)\] has drawn attention towards backpropagation-based protein design methods. BindCraft is based on ColabDesign, a framework with utilities for preparing inputs to AlphaFold2, computing losses on outputs from the model, and backpropagating gradients from those losses to the input space for continuous and discrete sequence design. Prior to BindCraft, several approaches leveraged ColabDesign or related AlphaFold-based methods for protein design, but until very recently none had achieved experimentally validated antibody design \[[15](#ref-15), [16](#ref-16), [17](#ref-17), [18](#ref-18), [19](#ref-19)\]. Concurrently with our work, Germinal \[[14](#ref-14)\] independently reported a similar backpropagation-based approach with experimental success, underscoring the rapid emergence of this design paradigm.

Given the general success of AlphaFold-based protein design methods, we reasoned that antibody design may be possible by incorporating informative structure and sequence conditioning at design time. To this end, we developed mBER—a versatile framework for creating binders that integrates sequence and structural constraints to achieve precise control over the resulting proteins.

In [Figure 1](#F1), we show a schematic of the mBER design system for VHH. As inputs, a target structure with optional hotspots is provided, alongside a partially-masked VHH framework sequence. mBER prepares an informative structural template and sequence prior from these inputs and uses them to produce high-quality binder designs via backpropagation through AlphaFold-Multimer \[[20](#ref-20)\]. The final designs are then re-folded and scored with _in silico_ confidence metrics. We test designs against targets in an all-against-all fashion, obtaining a rich matrix of on-target and off-target binding data.

[![Figure 1:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F1.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F1.large.jpg?width=800&height=600&carousel=1 "Schematic Overview of the mBER design system for VHH. (A) An input state consisting of a target structure (with optional hotspot) and a partially masked framework sequence are provided by the user. (B) mBER performs automated truncation of target proteins to a smaller, easily foldable epitope. The input masked sequence is passed through ESM2 to generate a probability distribution over the masked tokens in the form of sequence logits. A single sequence is sampled and folded with NanoBodyBuilder2 to produce a structural VHH template. (C) Template features are provided, along with a continuous sequence representation, to AlphaFold-Multimer. We compute losses based on AF2’s confidence module and predicted structure. The input sequence is iteratively optimized with respect to these losses. (D) A final forward pass through AlphaFold-Multimer yields a folded structure and confidence for each generated sequence. We experimentally validate our designs across a large set of targets.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F1.large.jpg?download=true "Download Figure 1:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F1.large.jpg)

Figure 1: Schematic Overview of the mBER design system for VHH.

**(A)** An input state consisting of a target structure (with optional hotspot) and a partially masked framework sequence are provided by the user. **(B)** mBER performs automated truncation of target proteins to a smaller, easily foldable epitope. The input masked sequence is passed through ESM2 to generate a probability distribution over the masked tokens in the form of sequence logits. A single sequence is sampled and folded with NanoBodyBuilder2 to produce a structural VHH template. **(C)** Template features are provided, along with a continuous sequence representation, to AlphaFold-Multimer. We compute losses based on AF2’s confidence module and predicted structure. The input sequence is iteratively optimized with respect to these losses. **(D)** A final forward pass through AlphaFold-Multimer yields a folded structure and confidence for each generated sequence. We experimentally validate our designs across a large set of targets.

### Experimental Validation of More Than 1 million VHH Binder Designs

We selected 436 human cell-surface proteins as candidate targets for tissue-specific drug delivery vehicles. Across two large-scale phage-display experiments, we designed 1,153,241 unique VHH binders against this target set. Of the 145 targets evaluated experimentally, 65 (45%) exhibited significantly elevated on-design hit rates under Fisher’s exact test ([Figure 2B](#F2); Supplementary Information A.11). These results demonstrate that _de novo_ computational design can reliably generate VHH binders to a substantial fraction of diverse targets in a multiplexed setting.

[![Figure 2:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F2.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F2.large.jpg?width=800&height=600&carousel=1 "Large-scale validation of over 1 million designed VHH binders. (A) Schematic of the multiplexed phage screening pipeline: designed VHH sequences are displayed on phage, panned against immobilized targets, and sequenced by NGS to assess binding. (B) Statistical outcomes across 145 tested targets: pie chart summarizes significance levels of on-design binding relative to off-design background (significance level α = 0.05; Bonferroni correction n = 145). (C) All-against-all hit rate matrix for designs and targets in both experiments. Strong diagonal enrichment highlights targets where large fractions of designed binders produced on-design hits. Bars show on-design hit rates for targets with any on-design hits, split by experiment and by intersection. *Off-design hit count is normalized by target count.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F2.large.jpg?download=true "Download Figure 2:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F2.large.jpg)

Figure 2: Large-scale validation of over 1 million designed VHH binders.

**(A)** Schematic of the multiplexed phage screening pipeline: designed VHH sequences are displayed on phage, panned against immobilized targets, and sequenced by NGS to assess binding. **(B)** Statistical outcomes across 145 tested targets: pie chart summarizes significance levels of on-design binding relative to off-design background (significance level _α_ = 0.05; Bonferroni correction _n_ = 145). **(C)** All-against-all hit rate matrix for designs and targets in both experiments. Strong diagonal enrichment highlights targets where large fractions of designed binders produced on-design hits. Bars show on-design hit rates for targets with any on-design hits, split by experiment and by intersection. \*Off-design hit count is normalized by target count.

Our validation pipeline ([Figure 2A](#F2)) leverages a phage-based, all-against-all binding assay: each library of designed VHHs is expressed on phage, panned against immobilized target proteins in 96-well format, and sequenced by NGS to recover the identities of bound binders. This yields comprehensive readouts of binding signal across both intended and off-targets. To interpret these data, we apply a stringent order-statistics–based hit-calling criterion (Supplementary Information A.10), which ensures hits are detectable, consistent across replicates, and specific relative to background and off-target binding. Parameters are chosen such that the expected number of false positives per target is less than one across the entire library.

The two phage experiments provide complementary views of mBER performance. In the first, _Library 1_, we generated 565,982 binders against 370 targets and screened them against 61 proteins, yielding hits to 56 targets, including 22 (36%) with significantly elevated on-design hit rates. Building on this success, we expanded to a second library, _Library 2_, comprising 587,259 binders against 389 targets, screened against 116 proteins. Here, 115 of 116 targets yielded at least one hit, and 49 (42%) showed significantly elevated on-design hit rates. Together, these experiments underpin the robustness of our binder design and screening pipeline.

Due to the all-against-all nature of our binding assay, we observe a large number of binding interactions between binders and targets which they were not explicitly designed against. We designate hits where the designed target matches the hit target “on-design” and hits where the designed target does not match the hit target “off-design”. We distinguish this notion from off-target binding, as both on- and off-design hits are typically specific in signal to their hit targets ([Supplementary Figure S1](#F5)).

From 1,153,241 designs, we observe 36,008 off-design hits, many of which arise from a handful of seemingly “sticky” targets, which appear as column-like striations in a heatmap of design targets against hit targets ([Figure 2C](#F2)). A subset of 331,578 designs had targets in the experimental set, accounting for 11,040 off-design hits and 2,207 on-design hits. While the large number of off-design hits is at first surprising, we reconcile it by noting that the probability of discovering an off-design binding interaction increases dramatically with the number of targets tested. As on-design hits can only be called to a single target, and off-design hits can be called to 145, we normalize the 11,040 by the number of targets and note that the appropriate comparison is about 76 off-design hits to 2,207 on-design hits.

### Per-target hit rates under ipTM filtering

The principal distinction between the _Library 1_ and _Library 2_ libraries lies in their ipTM distributions. AlphaFold-Multimer’s ipTM metric has previously been shown to correlate with binding success when used as a filter for _de novo_ binder designs \[[6](#ref-6), [5](#ref-5), [13](#ref-13), [21](#ref-21)\]. To assess the utility of ipTM in our multiplexed binding assays, we systematically examined how these metrics tracked with experimental outcomes.

78 of the 145 experimentally tested targets showed some degree of on-design binding, with a wide variation in hit rates per designed binder. These hit rates range between approximately 0.02% and 8%, with a median hit rate of approximately 0.4%. Applying successive ipTM filters substantially increases effective hit rates on a per-binder and per-target basis, with hit rates in the double-digit percent range when filtering to designs with ipTM scores greater than 0.7, and a majority of hit rates surpassing 1% under an ipTM filter of 0.8 ([Figure 3A](#F3)).

[![Figure 3:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F3.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F3.large.jpg?width=800&height=600&carousel=1 "AlphaFold-Multimer metrics as effective filters for extracting on-design hits. (A) Effective on-design hit rates for 78 targets under different filtering criteria (67 targets with no designed hits are not shown). The median hit rate in each set is shown in black. (B) Distribution of on- and off-design hit rates binned by ipTM cutoffs of width 0.05. We filter out bins containing less than 0.1% of each library. Off-design hit rates are normalized by the number of unique targets tested in each library experiment. (C, D) Effective on-design hit rates for all targets with significantly elevated on-design hit rates under different filtering criteria. Off-design hit rates are shown in red. Proprietary targets are anonymized with names of the form TX_N.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F3.large.jpg?download=true "Download Figure 3:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F3.large.jpg)

Figure 3: AlphaFold-Multimer metrics as effective filters for extracting on-design hits.

**(A)** Effective on-design hit rates for 78 targets under different filtering criteria (67 targets with no designed hits are not shown). The median hit rate in each set is shown in black. **(B)** Distribution of on- and off-design hit rates binned by ipTM cutoffs of width 0.05. We filter out bins containing less than 0.1% of each library. Off-design hit rates are normalized by the number of unique targets tested in each library experiment. **(C, D)** Effective on-design hit rates for all targets with significantly elevated on-design hit rates under different filtering criteria. Off-design hit rates are shown in red. Proprietary targets are anonymized with names of the form TX\_N.

In _Library 1_, the ipTM distribution closely followed that of naive mBER generations, with a bimodal profile: one population of low-confidence binders centered around 0.15 and another of high-confidence binders centered around 0.8. By intentionally sampling across this range, we confirmed that experimental hit rates rise sharply at higher ipTM values, reaching 3.9% for binders in the 0.85–0.9 range. Importantly, off-design hit rates remained relatively flat across ipTM bins, supporting the conclusion that ipTM filtering enriches for functional binders without elevating polyspecific binding ([Figure 3B](#F3)).

Building on these findings, we constructed _Library 2_ by restricting to designs with ipTM > 0.66, yielding a unimodal high-confidence distribution. Although absolute hit rates in the top ipTM bins were slightly reduced relative to _Library 1_, ipTM remained a strong predictor of success. In both libraries, we also investigated pLDDT (averaged across all residues) as a predictor of on- and off-design binding. While pLDDT performed comparably or worse than ipTM as a predictor of on-design hits, there appears to be a weak correlation between pLDDT scores and off-design binding ([Supplementary Figure S2](#F6)). We speculate that pLDDT, being largely reflective of monomeric fold quality, tends to favor generally well-structured VHHs, which may display higher baseline binding propensity regardless of the intended target.

Finally, we evaluated ipTM filtering on a per-target basis. Applying thresholds of ipTM > 0.7 and > 0.8 consistently increased effective hit rates, in some cases by an order of magnitude relative to the unfiltered libraries. In _Library 2_, ipTM scores for most binders already exceeded 0.7, resulting in minimal change at that cutoff, but applying the 0.8 filter boosted effective success rates for several targets. Despite this enrichment, the overall library-wide on-design hit rate increased only modestly from 0.5% in _Library 1_ to 0.7% in _Library 2_. Nonetheless, for individual targets such as TX\_77 and LTBP4, strict filtering produced hit rates exceeding 30% ([Figure 3C,D](#F3)).

### mBER generates binders to multiple epitopes with differential success rates

During design of both _Library 1_ and _Library 2_, we selected hotspots randomly from highly exposed surface residues on the target protein structures and truncated the target at design time to a set of residues containing the selected hotspot (Supplementary Information A.4). This hotspot selection strategy was chosen to maximize the number of unique epitopes targeted by mBER designs. We evaluated binders with both high and low _in silico_ confidence scores across these hotspot choices to assess mBER’s ability to achieve epitope-specific success.

Generally, we find that experimental success with mBER designs is highly sensitive to the choice of epitope, with on-design hits to only a few hotspots per target. For some targets, such as TFRC ([Figure 4A](#F4)), we observed binders to multiple epitopes, but low _in silico_ scores and small sample sizes limit confidence in these hits. By contrast, for FCRN ([Figure 4](#F4)) we recovered a large number of high-confidence binders spanning three distinct epitopes, and in one hotspot we detected multiple distinct binding geometries—demonstrating mBER’s capacity to diversify paratopes as well as epitopes. In other cases, hotspotting did not fully constrain binder positioning. In the case of PDL1 ([Figure 4C](#F4)), nearly all successful binders clustered to a single epitope and geometry despite designs targeting multiple hotspots, including those positioned on the opposite side of the domain.

[![Figure 4:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F4.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F4.large.jpg?width=800&height=600&carousel=1 "Epitope-specific behavior of mBER. A subset of de-anonymized target structures are shown. Hotspots with any number of experimentally successful designs are shown in green, while hotspots with no successes are shown in red. For each successful hotspot, a single binder to that hotspot is shown in orange. Experimental success rates for designs against each hotspot are shown to the right, under successive ipTM filters. The total binder success rates to these targets are also shown as nested circles, where the outer circle represents the total number of designs, and the inner circle represents the total number of experimental hits. (A) Against TFRC, we achieve experimental success for a few binders to 3 distinct epitopes. However, the ipTM scores for some binders are low, and the total number of successful binders in this set is small. (B) Against FCRN, we call hits from binders designed against 3 unique epitopes, with high ipTM score. For one epitope, multiple distinct paratopes are visible. (C) PDL1 shows high design success rates, close to 40% for the best hotspot under strict ipTM filtering. However, all the binders group to a single site, even when designed against hotspots on the opposite side of the targeted domain.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F4.large.jpg?download=true "Download Figure 4:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F4.large.jpg)

Figure 4: Epitope-specific behavior of mBER.

A subset of de-anonymized target structures are shown. Hotspots with any number of experimentally successful designs are shown in green, while hotspots with no successes are shown in red. For each successful hotspot, a single binder to that hotspot is shown in orange. Experimental success rates for designs against each hotspot are shown to the right, under successive ipTM filters. The total binder success rates to these targets are also shown as nested circles, where the outer circle represents the total number of designs, and the inner circle represents the total number of experimental hits. **(A)** Against TFRC, we achieve experimental success for a few binders to 3 distinct epitopes. However, the ipTM scores for some binders are low, and the total number of successful binders in this set is small. **(B)** Against FCRN, we call hits from binders designed against 3 unique epitopes, with high ipTM score. For one epitope, multiple distinct paratopes are visible. **(C)** PDL1 shows high design success rates, close to 40% for the best hotspot under strict ipTM filtering. However, all the binders group to a single site, even when designed against hotspots on the opposite side of the targeted domain.

These results highlight the strong epitope dependence of design outcomes. Because each hotspot functions effec-tively as a distinct target, success rates are substantially higher when measured at the epitope level compared to the aggregate target level reported in [Figure 2](#F2). For instance, the overall success rate for TFRC without filtering was only 0.4% (10/2317), yet its best-performing hotspot achieved 7.5% (6/80). Under strict ipTM filtering, highly favorable epitopes reached success rates as high as 38% (8/21), underscoring the importance of epitope selection in determining design efficiency.

3 Discussion
------------

In this work, we have presented mBER, an open-source protein binder design system that leverages backpropagation through AlphaFold-Multimer to enable highly controllable, format-specific binder design. We employed mBER to design 1,153,241 binders against 436 human cell-surface protein targets using computational predictions of their structures. In our experimental validation, we raised thousands of specific binders with prospective epitope information against 78 of 145 tested targets, 65 of which display statistically elevated on-design hit rates. These binders form a large candidate set of tissue-targeted delivery vehicles for further exploration _in vivo_.

Our results validate ipTM as an effective computational filter for design selection, achieving success rates up to 38% for the most favorable epitopes after strict ipTM filtering. This finding supports the use of AlphaFold-Multimer’s confidence metrics as predictive indicators of design quality. These experimental success rates are comparable to state-of-the-art closed-source models such as JAM and Chai-2 and the open source method Germinal \[[11](#ref-11), [12](#ref-12), [14](#ref-14)\]. Our approach demonstrates that successful antibody-format binder design can be achieved without requiring additional training or fine-tuning of underlying folding and language models.

A key innovation of our approach is the effective combination of protein language model priors with structural templating to guide AlphaFold-Multimer toward generating functional VHH binders. By using protein language models to generate sequence distributions for masked CDR regions while maintaining fixed framework residues, we successfully balance the need for sequence diversity in binding regions with the structural constraints required for proper antibody folding. The addition of partial structural templates further stabilizes the design process, enabling AlphaFold-Multimer to produce high-confidence folds in the absence of MSA information.

### Limitations

Successful designs with mBER are limited to a subset of epitopes on a subset of targets. This constraint is shared across existing binder design methods, which remain unable to reliably generate binders to all epitopes on all targets. This introduces both practical and translational challenges. From a practical perspective, large amounts of computational and experimental effort are invested in epitopes that yield no productive binders. From a translational perspective, many therapeutic applications demand targeting of specific epitopes to block defined protein–protein interactions or to avoid competition with endogenous ligands. Overcoming these limitations will require mechanistic insight into why current methods fail on particular epitopes, enabling more effective epitope selection and informing the development of improved design algorithms.

Computational cost also represents a key limitation. While deeper sampling can improve _in silico_ metrics such as ipTM and pLDDT that correlate with experimental success, this approach becomes prohibitively expensive at scale. Similar trends have been observed in other generative binder design methods, where increased test-time computation enhances accuracy \[[22](#ref-22)\]. These findings highlight the importance of reducing computational demands and improving sampling efficiency, which could yield higher design success rates without increasing overall cost.

Our library-based screening approach offers both notable strengths and clear limitations. It enables us to evaluate binding for an unprecedented number of de novo designs against hundreds of targets in an all-versus-all format. This dataset, comprising over 100 million protein–protein interactions, provides rare insight into off-design binding, an underexplored but important consideration in binder engineering. Our large target set allows us to directly assess and avoid non-specific binding instead of relying on polyreactivity reagents. The statistical enrichment of on-design over off-design hits strongly supports epitope-specific engagement; however, we cannot confirm the predicted binding modes without structural validation, and more direct experimental measurements will be necessary to verify agreement between designed and actual binding conformations. In addition, our phage-display assays do not permit precise quantification of binding affinities. We expect affinities for our binders lie primarily in the micromolar to nanomolar range, as millimolar interactions would not survive selection \[[23](#ref-23)\]. The specificity observed in our binders supports the view that very weak interactions are not captured by our screen, since these would be expected to appear as widespread cross-reactivity across targets.

### Future Directions

The mBER framework opens several avenues for future research and development. mBER’s loss functions and hyperparameters are largely inherited from ColabDesign and BindCraft with few modifications beyond mBER’s structure and sequence templating. This hyperparameter space has not been exhaustively explored, leaving open the possibility that significant improvements could be achieved by refinement. Key parameters including loss function weights, optimization schedules, hotspot selection, and target truncation could all impact design success. Moreover, optimal parameters likely vary by target, epitope, and binder format, suggesting that adaptive hyperparameter selection could improve performance.

Beyond hyperparameter optimization, the control mBER affords over binder format presents opportunities for expanding the designable epitope space. Different epitope topologies may be better addressed by different binder formats. mBER’s templating and masking approach can be applied to any protein scaffold by supplying appropriate structural templates and sequence priors. Extending design beyond VHHs may therefore broaden the spectrum of accessible epitopes and targets. Larger antibody formats such as scFv or Fab fragments could provide additional paratope surface area, while non-antibody scaffolds like designed ankyrin repeat proteins (DARPins), fibronectin domains, or novel formats invented with computational designability in mind may each offer distinct geometric and biophysical properties \[[24](#ref-24), [25](#ref-25)\]. mBER’s format-controlled approach enables matching scaffold characteristics to epitope topology, an underexplored dimension of rational binder design.

Because backpropagation-based design methods depend on the accuracy of the underlying protein folding model, advances in folding models can be expected to directly improve design outcomes. AlphaFold2’s folding accuracy has been surpassed by models such as AlphaFold3 and Boltz-2, particularly in the domain of antibody folding \[[26](#ref-26), [27](#ref-27)\]. Molecular design by backpropagation on these models has been explored \[[28](#ref-28)\]; however, both AlphaFold3 and Boltz-2 utilize diffusion-based structure modules that complicate gradient propagation from predicted structures back to input sequences. The highly controllable and successful backpropagation process demonstrated by mBER may motivate training of improved protein folding models with gradient-based design applications in mind.

### Conclusion

mBER represents a significant advance in controllable protein binder design, demonstrating that format-specific binders can be successfully designed without requiring specialized model training. By combining the strengths of protein language models, structural templates, and AlphaFold2’s folding and confidence capabilities, we provide a flexible framework that can be adapted to various binder formats and design constraints. As the field continues to evolve with improved folding models and design strategies, approaches like mBER that leverage existing models in novel ways will be crucial for democratizing access to protein design capabilities and accelerating therapeutic discovery.

Author Contributions
--------------------

E.S., M.N., and P.O. conceived the work. E.S. and M.N. wrote the manuscript, which was edited by all authors. Analysis and code development were performed by E.S., with support from M.N. and P.O. E.S. and M.N. ran design campaigns and selected designs for experiments. S.R. performed all experimental work, including protein sourcing, library preparation, binding assay, and sequencing.

A Supplementary Information
---------------------------

### A.1 mBER _in silico_ VHH design protocol

The core design workflow of mBER consists of 4 distinct steps: input preparation, template preparation, design, and evaluation. In the mBER codebase, we provide a set of default configurations and a default design pipeline so that users may run VHH design in an identical fashion to how we designed the libraries reported here.

An mBER VHH design run is initialized from a target UniProt ID \[[29](#ref-29)\], RCSB PDB ID \[[30](#ref-30)\], or custom .pdb filepath. For UniProt IDs, a structure is downloaded from the AlphaFold Protein Structure Database \[[31](#ref-31)\]. In addition to the target structure, users can optionally provide strings indicating subregions and hotspots of the target, which will be used in the truncation process and during design to guide binders towards specific epitopes. A partially-masked VHH sequence is also required to initialize a design run. For the libraries reported in this paper, we use a set of VHH frameworks based on the human IGHV3-23 germline framework, which is commonly used for VHH humanization campaigns \[[32](#ref-32)\]. As our frameworks differ by only a few mutations from the human germline sequence, we expect a low risk of immunogenicity for our designed VHH binders. We provide a table of VHH frameworks and their comparison to IGHV3-23 in Table S1.

During template preparation, the target protein structure is truncated based on provided region and hotspot configurations. In the VHH protocol, ESM2 is used to generate a set of logits over masked regions of the VHH framework, which are converted to position-wise probabilities under a softmax operation. From these probabilities, we randomly sample a single sequence and produce a folded structure using NanoBodyBuilder2. The folded structure is combined with the truncated target structure into a single .pdb file and passed along with the ESM2 sequence logits to the design stage.

The design stage follows the design\_3stage method in ColabDesign, with modifications from the binder protocol to enable separate templating of target and binder structures, while masking inter-chain contact maps. Sequence bias is incorporated as a logits vector which is added to the design logits prior to each design step. The sequence vector,![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-1.gif), used to prepare inputs at each step for AlphaFold-Multimer can be written as ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-5.gif) where λ_t_ is a schedule parameter which increases over design steps, _T__t_ is a temperature parameter which decreases over design steps ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-2.gif) is the logits vector which is directly updated in the backpropagation design process, ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-3.gif) is the sequence bias logits vector generated by ESM2, and _T_bias is a temperature parameter to scale the effect of sequence bias. As in BindCraft \[[6](#ref-6)\], we optimize primarily on the predicted aligned error (pAE) matrix across our binder and target chains, with auxiliary loss functions based on other AF2 confidence metrics, residue contacts, and sequence features. We use weights from 4 of 5 pre-trained AlphaFold-Multimer models for design, saving the last weight set for the evaluation stage. We find that providing antibody sequence bias and partial templates is sufficient to direct ColabDesign towards the design of functional VHH binders.

After the design stage, candidate binder sequences are passed along with the initial binder and target templates to an AlphaFold-Multimer model, initialized with the unused set of weights. Other than the weight set, our evaluation model is prepared with the same configuration as our design model, including template information for the binder and target structures. For both the design and evaluation stage, we use 3 recycles.

### A.2 Antibody Templates Guide AlphaFold Towards Successful VHH Binder Generation

Empirically, we have found that AlphaFold-Multimer, which struggles to accurately predict antibody-antigen interactions \[[20](#ref-20), [26](#ref-26)\], can be biased towards high-confidence folds by supplying an informative template, without any MSA information. In particular, templating enables the generation of designs with high ipTM scores, which have been shown to correlate well with binding for _de novo_ designs \[[13](#ref-13), [6](#ref-6)\].

In mBER, we use templates to guide folding of both target and binder proteins. For target proteins, we select hotspots and truncate to a subset of target residues in order to improve design speed and targeting. We describe the truncation process in Supplementary Information A.4. For binders, we provide a single template in the form of a reference structure, matching the desired binder framework. For VHH, we typically generate the reference structure using the VHH-specific folding model NanoBodyBuilder2 \[[33](#ref-33)\], which runs quickly and does not rely on MSA information. Generating reference structures on the fly enables the use of arbitrary VHH frameworks, for maximal flexibility of design constraints. We combine the VHH and the truncated target structures into a single .pdb file and provide them as templates to AlphaFold-Multimer during both design and evaluation. We mask inter-chain information, as well as template information in CDR loops, to allow for flexible binding.

In [Figure S4A](#F8), we show the effect of providing target and VHH templates at design time, initializing the design sequence as a uniform distribution over amino acids in every position. We find that templating alone is insufficient to steer AlphaFold-Multimer towards effective VHH design, and does not strongly constrain the secondary structure of the predicted binder. Better sequence priors are required to guide successful binder generation.

### A.3 Protein Language Models Provide Flexible Sequence Priors for Antibody Binder Formats

A major challenge in _de novo_ antibody design is the application of sequence constraints. Antibody variable chains are made up of fixed framework sequences interspersed with highly variable complementarity determining regions (CDRs) \[[4](#ref-4), [7](#ref-7)\]. In general, the antibody design problem requires one to fix certain framework residues, while designing realistic CDRs which fold well in the context of their frameworks. Previous work has shown that common structure-to-sequence design tools like ESM-IF and ProteinMPNN fail to capture the natural distribution of amino acids in antibody CDRs \[[34](#ref-34)\], but that such methods can be rescued by ensembling with sequence-to-sequence predictions from protein language models (PLMs) \[[35](#ref-35)\].

In mBER, we use ESM2 \[[36](#ref-36)\] to provide sequence guidance during binder design. As inputs to our VHH design protocol, a partially-masked VHH framework sequence is provided. Typically, we choose to mask all 3 CDR regions, while fixing framework residues, although mBER can also accommodate masking of additional framework positions and fixing of CDR residues. We run a single forward pass of the partially masked sequence through a chosen PLM and extract the logits over the masked positions. After scaling by some temperature, these logits are converted to position-wise probabilities, resulting in a _L_ × 20 vector, where _L_ is the length of the full VHH sequence and each of 20 dimensions represents the probability of the corresponding amino acid occupying that position. The sequence logos in [Figure 1B](#F1) represent the positional probability distributions over amino acids in a set of CDRs. The resulting sequence vector is used to initialize the ColabDesign optimization process. The logits are further used as a bias term to steer sequence design across all optimization steps. We describe the sequence guidance process in more detail in A.1. In our code, we also provide the option to use AbLang2 \[[37](#ref-37)\] for sequence guidance.

In [Figure S4B](#F8), we show the effect of providing a VHH sequence prior during design, while providing structural templates only for the target protein. While the resulting design is somewhat VHH-like in structure, it contains more disordered loops than a typical VHH and poor local confidence scores, as measured by pLDDT. In [Figure S4(C)](#F8), we show that providing both a VHH sequence prior and a VHH template during design leads to high confidence folds, with plausible docked VHH structures.

### A.4 Epitope Selection and Target Truncation

Computationally predicted structures from the AlphaFold Protein Structure Database (AFDB) were obtained for each target \[[31](#ref-31)\]. Target proteins were first truncated to their extracellular domains as identified by TMbed, a protein language model predictor of transmembrane domains \[[38](#ref-38)\]. Next, surface exposed residues were identified by their solvent-accessible surface areas (SASA) in the predicted structures. In each mBER design trajectory a random hotspot residue was chosen among these surface exposed residues, leading to at least 10 hotspot residues sampled per target. To reduce computational cost the target protein was then truncated using a dynamic programming approach to omit residues beyond 25 angstroms from the hotspot while minimizing chain breaks in the resulting structure. This truncated structure centered on the hotspot was then provided to mBER as the design target.

### A.5 _In Silico_ Comparison to RFAntibody Designs

We compare mBER to the open source antibody design method RFAntibody. In an attempt to run a fair comparison, we provide exactly the same inputs to mBER and RFAntibody, using the default parameters in the RFAntibody source code. Specifically, we provide a truncated target structure and a VHH scaffold. We generate one diffusion trajectory per input config and sample 10 ProteinMPNN sequences from the resulting complex structure. With mBER, we similarly run one trajectory and sample 10 mutagenesis sequences for each input config.

All resulting binders are evaluated under the AF2 pipeline used in mBER, where structural templates for both the binder and target (but not their interactions) are provided to AlphaFold-Multimer to refold with 3 recycles. We collect and report ipTMs gathered from these evaluation folds in [Figure S3](#F7). We find that mBER consistently produces binders with higher ipTM scores under our _in silico_ evaluations. A limitation of RFAntibody is that many generations are often required to produce a single high-quality design \[[13](#ref-13)\]. In practice, we find that it is _not_ necessary to generate many mBER binders before finding a single _in silico_ hit, so long as the inputs are reasonable.

### A.6 Protein Sourcing

All proteins were either produced in-house or sourced from Acro Biosystems. For in-house production, protein sequences were obtained from Uniprot \[[29](#ref-29)\] and truncated to extracellular domains as described in Supplementary Information A.4. Sequences for resulting extracellular domains were codon optimized for mammalian expression and ordered as gene blocks with a capture tag (eg:6xHis) on the C-terminus for ease of capture. Commercially sourced proteins included Human PDL1, Cat. PD1-H5229; Human FcRn, Cat. FCN-H52W; Human TfRC, Cat. CD1-H5243 (ACROBiosystems).

Proteins were produced in-house using the Expi293 HEK-based expression system according to manufacturer instructions. Cells were pelleted by centrifugation and proteins were purified from supernatants using a magnetic Protein A bead based system. Purified molecules were quantified using a Bicinchoninic Acid (BCA) assay and construct sizes were confirmed by SDS-page gel. Proteins that successfully expressed were desalted into PBS using IMCS SizeX Tips on a Hamilton liquid handler and an equimolar amount of each protein was aliquoted, flash-frozen with liquid nitrogen, and stored at -80°C until further use.

### A.7 Library Cloning

Libraries were cloned into VHH frameworks using standard Gibson Assembly protocols. Library inserts and the vector were combined at optimized ratios with assembly master mix and incubated under standard conditions. The assembled fragments were electroporated into bacterial cells and transformed colonies were analyzed for library coverage. Once adequate coverage was confirmed, libraries were prepared and stored at -80°C until further use.

### A.8 Phage Production

Bacterial cells for phage production were grown in supplemented media at 37°C with shaking until reaching optimal density. Cells were infected with helper phage and incubated for 1 hour. The infected cells were then resuspended in media containing antibiotics and incubated overnight with gentle shaking. Phage were PEG precipitated and purified. Once purified, phage were titered in bacterial cells, and stored at 4°C until use.

### A.9 Phage Display for Binding Evaluation

Proteins were coated onto appropriate capture plates. Plates were washed and incubated with a blocking solution for 1.5 hours at room temperature. Phage libraries at appropriate titers were added and incubated for 2 hours. After washing to remove unbound phage, bound phage were eluted enzymatically and used to infect bacterial cells. Infected cells were selected overnight in antibiotic-containing media with shaking. Samples were prepared for next-generation sequencing using appropriate PCR primers to amplify binder sequences, then uniquely indexed and sequenced.

### A.10 Calling Hits from Phage Data

We call hits on a per-sequence basis using order statistics over the signal measured to that sequence in every well of our assay. In order to ensure that signal across different wells is comparable, in addition to the phage library, we add a spike in control (SIC) sequence at a known and fixed concentration to every well. The SIC provides a reference NGS counts signal to which we can normalize our counts for every other sequence in the library. Specifically, for a given sequence _i_ and well _j_, we compute a normalized signal _ñ__i,j_ from the raw counts _n__i,j_ and the SIC counts _n_SIC,_j_ as ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-6.gif) For a target _k_, we then consider the set _K_ of indices corresponding to wells where that target is immobilized and compute a hit-calling ratio _r__i,k_ as ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-7.gif) where ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-4.gif) corresponds to the (_q_ + 1)-th largest element _ñ__i,j_, taken over the index _j_. We call sequence _i_ a hit to target _k_ if _r__i,k_ > 1.

To establish a false positive rate for this hit-calling method, we consider the case of a sequence s which does not bind specifically to any target. In such a case, we expect that _ñ__s,j_ ∼ i.i.d over wells _j_. In other words, the signal we expect from such a sequence should be drawn from the same distribution in every well. We can apply order statistics to remain distribution free and estimate the probability that _r__s,k_ > 1 for a given target _k_.

_r__s,k_ > 1 is equivalent to the statement that all wells in the set _K_ have higher signal to the sequence s than the (_q_ + 1)-th highest signal well ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-5.gif) (this can only occur if _q_ > |_K_|). Supposing that there are _N__wells_ total wells, there are ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-6.gif) unique sets of ranks for the _K_ wells and ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-7.gif) unique sets of ranks where all have higher signal than the (_q_ + 1)-th well. Under the i.i.d assumption, all possible rankings are equally likely, and thus the probability of calling a hit to the target _k_ is ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-8.gif) We interpret this probability as the false positive rate for our hit calling metric, or the rate at which we would call a sequence a hit to a given target under the conditions that it lacks specific binding in every well.

For hit calling in _Library 1_, we have _N__wells_ = 296 with |_K_| = 4 replicates per target and choose _q_ = 12, such that any sequence can be called a hit to at most 3 unique targets and our theoretical false positive rate is ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-8.gif) For hit calling in _Library 2_, we have _N__wells_ = 512 with |_K_| = 4 replicates per target and choose _q_ = 20, such that any sequence can be called a hit to at most 5 unique targets and our theoretical false positive rate is ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/inline-graphic-9.gif). In both library experiments, we include a substantial number of empty wells in addition to wells containing target proteins, to enhance statistical power and rule out plastic-binding hits.

### A.11 Hypothesis Testing for On-Design Hit Rate Significance

For each of the 145 experimentally tested targets, we assess whether designs created specifically for a target achieve a higher hit rate than designs intended for other targets. Let

_D__k_ ≡ {designs against target _k_}, _D__k__′_ ≡ {designs against all targets except _k_}, _H__k_ ≡ {hits against target _k_}.

The set of _on-design hits_ is given by _D__k_ ∩ _H__k_, while the set of _off-design hits_ is _D__k__′_ ∩ _H__k_.

To formally test whether on-design hit rates are elevated relative to off-design hit rates, we construct a 2 × 2 contingency table for each target _k_: ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-9.gif) Where ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-10.gif) The null hypothesis _H_0 posits that the probability of a design hitting target _k_ is the same regardless of whether it was generated for _k_ or for other targets: ![Embedded Image](https://www.biorxiv.org/sites/default/files/highwire/biorxiv/early/2025/09/28/2025.09.26.678877/embed/graphic-11.gif) We apply Fisher’s exact test to each contingency table. This test, which is exact even with small sample sizes and varying numbers of designs per target, evaluates whether the observed enrichment of hits in the on-design row (relative to the off-design row) could plausibly arise by chance under _H_0. The resulting p-value quantifies the strength of evidence against _H_0: small values indicate that the observed difference in hit rates is unlikely under the null, supporting the conclusion that on-design hits are enriched.

Supplementary Figures and Tables
--------------------------------

Table S1:

VHH Framework Sequences Based on IGHV3-23. Hallmark residues are underlined. ‘\*’ characters indicate positions that are masked and decoded in the process of generation. ‘-’ characters indicate gap positions. We use ‘<CDR3>’ to denote the variable-length CDR3 region. Outside of the variable and hallmark residues, the VHH frameworks differ from IGHV3-23 by the mutations L5V and S74A.

[![Figure S1:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F5.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F5.large.jpg?width=800&height=600&carousel=1 "Normalized NGS counts data is shown for sequences called as hits in Library 1 and Library 2. Each row corresponds to a single sequences. Columns correspond to targets, where each target has 4 replicate columns grouped together. Rows and columns are sorted in descending order of number of hits called for visual clarity. (A) 602 on-design hits from Library 1 (B) 1,605 on-design hits from Library 2 (C) 1,000 sampled off-design hits from Library 1 (D) 1,000 off-design hits from Library 2.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F5.large.jpg?download=true "Download Figure S1:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F5.large.jpg)

Figure S1:

Normalized NGS counts data is shown for sequences called as hits in _Library 1_ and _Library 2_. Each row corresponds to a single sequences. Columns correspond to targets, where each target has 4 replicate columns grouped together. Rows and columns are sorted in descending order of number of hits called for visual clarity. **(A)** 602 on-design hits from _Library 1_ **(B)** 1,605 on-design hits from _Library 2_ **(C)** 1,000 sampled off-design hits from _Library 1_ **(D)** 1,000 off-design hits from _Library 2_.

[![Figure S2:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F6.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F6.large.jpg?width=800&height=600&carousel=1 "(A) Distribution of on- and off-design hit rates binned by pLDDT cutoffs of width 0.025. We filter out bins containing less than 0.1% of each library. Off-design hit rates are normalized by the number of unique targets tested in each library experiment. (B,C) ROC curves display the discriminatory power of ipTM and pLDDT in each library for filtering to on- and off-design hits.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F6.large.jpg?download=true "Download Figure S2:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F6.large.jpg)

Figure S2:

**(A)** Distribution of on- and off-design hit rates binned by pLDDT cutoffs of width 0.025. We filter out bins containing less than 0.1% of each library. Off-design hit rates are normalized by the number of unique targets tested in each library experiment. **(B**,**C)** ROC curves display the discriminatory power of ipTM and pLDDT in each library for filtering to on- and off-design hits.

[![Figure S3:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F7.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F7.large.jpg?width=800&height=600&carousel=1 "Benchmarking mBER against RFAntibody (A) A histogram of ipTM values for VHH binders generated by RFAntibody and mBER. (B) Proportion of binders generated by RFAntibody and mBER passing a cutoff ipTM score of 0.7. (C) ipTM values for the best generation from RFAntibody and mBER for matching design configurations. Design configurations are colored by the design target.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F7.large.jpg?download=true "Download Figure S3:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F7.large.jpg)

Figure S3: Benchmarking mBER against RFAntibody

**(A)** A histogram of ipTM values for VHH binders generated by RFAntibody and mBER. **(B)** Proportion of binders generated by RFAntibody and mBER passing a cutoff ipTM score of 0.7. **(C)** ipTM values for the best generation from RFAntibody and mBER for matching design configurations. Design configurations are colored by the design target.

[![Figure S4:](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F8.medium.gif)](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F8.large.jpg?width=800&height=600&carousel=1 "Example binder-target complexes for a successful hotspot on PDL1 when (A) a VHH structural template is provided along with the target template to AF2, but with no sequence prior. (B) An informative sequence prior is provided to AF2, but the VHH structural template is ablated (target template is still provided). (C) Both the sequence prior and VHH structural template are provided to AF2.")

*   [Download figure](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F8.large.jpg?download=true "Download Figure S4:")
*   [Open in new tab](https://www.biorxiv.org/content/biorxiv/early/2025/09/28/2025.09.26.678877/F8.large.jpg)

Figure S4:

Example binder-target complexes for a successful hotspot on PDL1 when **(A)** a VHH structural template is provided along with the target template to AF2, but with no sequence prior. **(B)** An informative sequence prior is provided to AF2, but the VHH structural template is ablated (target template is still provided). **(C)** Both the sequence prior and VHH structural template are provided to AF2.

Acknowledgements
----------------

We would like to thank the entire team at Manifold Bio for their research and operational contributions which have enabled and supported this work. Specifically, we thank Marshall Case and Alex Reis for many helpful discussions around the development of mBER and Sarah Post for assisting with the experiments reported in this paper. We thank Jeffrey Chang, Laksh Aithani, Kalyan Palepu, Rohil Badkundri, and Avery Parr for early reviews of the manuscript and Guocong Song for early reviews of the open-source codebase. We would also like to thank Sergey Ovchinnikov, Martin Pacesa, and the Bruno Correia lab for their contributions to open-source protein design tools, specifically ColabDesign and BindCraft. We are grateful for the support of AWS in providing computational resources for this work.

References
----------

1.  \[1\].[↵](#xref-ref-1-1 "View reference [1] in text")
    
    Paul J Carter. Introduction to current and future protein therapeutics: a protein engineering perspective. Experimental cell research, 317(9):1261–1269, 2011.
    
2.  \[2\].[↵](#xref-ref-2-1 "View reference [2] in text")
    
    Conrad EZ Chan, Angeline PC Lim, Paul A MacAry, and Brendon J Hanson. The role of phage display in therapeutic antibody discovery. International immunology, 26(12):649–657, 2014.
    
3.  \[3\].[↵](#xref-ref-3-1 "View reference [3] in text")
    
    Andreas H Laustsen, Victor Greiff, Aneesh Karatt-Vellatt, Serge Muyldermans, and Timothy P Jenkins. Animal immunization, in vitro display technologies, and machine learning for antibody discovery. Trends in Biotechnology, 39(12):1263–1273, 2021.
    
4.  \[4\].[↵](#xref-ref-4-1 "View reference [4] in text")
    
    Mark L Chiu and Gary L Gilliland. Engineering antibody therapeutics. Current opinion in structural biology, 38:163–173, 2016.
    
5.  \[5\].[↵](#xref-ref-5-1 "View reference [5] in text")
    
    Joseph L Watson, David Juergens, Nathaniel R Bennett, Brian L Trippe, Jason Yim, Helen E Eisenach, Woody Ahern, Andrew J Borst, Robert J Ragotte, Lukas F Milles, et al. De novo design of protein structure and function with rfdiffusion. Nature, 620(7976):1089–1100, 2023.
    
6.  \[6\].[↵](#xref-ref-6-1 "View reference [6] in text")
    
    Martin Pacesa, Lennart Nickel, Christian Schellhaas, Joseph Schmidt, Ekaterina Pyatova, Lucas Kissling, Patrick Barendse, Jagrity Choudhury, Srajan Kapoor, Ana Alcaraz-Serna, et al. Bindcraft: one-shot design of functional protein binders. bioRxiv, pages 2024–09, 2024.
    
7.  \[7\].[↵](#xref-ref-7-1 "View reference [7] in text")
    
    Paul J Carter and Arvind Rajpal. Designing antibodies as therapeutics. Cell, 185(15):2789–2805, 2022.
    
8.  \[8\].[↵](#xref-ref-8-1 "View reference [8] in text")
    
    Silvia Crescioli, Hélène Kaplon, Lin Wang, Jyothsna Visweswaraiah, Vaishali Kapoor, and Janice M Reichert. Antibodies to watch in 2025. In MAbs, volume 17, page 2443538. Taylor & Francis, 2025.
    
9.  \[9\].[↵](#xref-ref-9-1 "View reference [9] in text")
    
    Serge Muyldermans. Nanobodies: natural single-domain antibodies. Annual review of biochemistry, 82(1):775– 797, 2013.
    
10.  \[10\].[↵](#xref-ref-10-1 "View reference [10] in text")
     
     Janusz Wesolowski, Vanina Alzogaray, Jan Reyelt, Mandy Unger, Karla Juarez, Mariela Urrutia, Ana Cauerhff, Welbeck Danquah, Björn Rissiek, Felix Scheuplein, et al. Single domain antibodies: promising experimental and therapeutic tools in infection and immunity. Medical microbiology and immunology, 198(3):157–174, 2009.
     
11.  \[11\].[↵](#xref-ref-11-1 "View reference [11] in text")
     
     Nabla Bio and Surojit Biswas. De novo design of epitope-specific antibodies against soluble and multipass membrane proteins with high specificity, developability, and function. bioRxiv, pages 2025–01, 2025.
     
12.  \[12\].[↵](#xref-ref-12-1 "View reference [12] in text")
     
     Jacques Boitreaud, Jack Dent, Danny Geisz, Matthew McPartlon, Joshua Meier, Zhuoran Qiao, Alex Rogozhnikov, Nathan Rollins, Paul Wollenhaupt, et al. Zero-shot antibody design in a 24-well plate. bioRxiv, 2025.
     
13.  \[13\].[↵](#xref-ref-13-1 "View reference [13] in text")
     
     Nathaniel R Bennett, Joseph L Watson, Robert J Ragotte, Andrew J Borst, DéJenaé L See, Connor Weidle, Riti Biswas, Yutong Yu, Ellen L Shrock, Russell Ault, et al. Atomically accurate de novo design of antibodies with rfdiffusion. bioRxiv, pages 2024–03, 2025.
     
14.  \[14\].[↵](#xref-ref-14-1 "View reference [14] in text")
     
     Luis Santiago Mille-Fragoso, John N Wang, Claudia L Driscoll, Haoyu Dai, Talal M Widatalla, Xiaowe Zhang, Brian L Hie, and Xiaojing J Gao. Efficient generation of epitope-targeted de novo antibodies with germinal. bioRxiv, 2025.
     
15.  \[15\].[↵](#xref-ref-15-1 "View reference [15] in text")
     
     Ivan Anishchenko, Samuel J Pellock, Tamuka M Chidyausiku, Theresa A Ramelot, Sergey Ovchinnikov, Jingzhou Hao, Khushboo Bafna, Christoffer Norn, Alex Kang, Asim K Bera, et al. De novo protein design by deep network hallucination. Nature, 600(7889):547–552, 2021.
     
16.  \[16\].[↵](#xref-ref-16-1 "View reference [16] in text")
     
     Casper A Goverde, Benedict Wolf, Hamed Khakzad, Stéphane Rosset, and Bruno E Correia. De novo protein design by inversion of the alphafold structure prediction network. Protein Science, 32(6):e4653, 2023.
     
17.  \[17\].[↵](#xref-ref-17-1 "View reference [17] in text")
     
     Christopher Frank, Ali Khoshouei, Lara Fuβ, Dominik Schiwietz, Dominik Putz, Lara Weber, Zhixuan Zhao, Motoyuki Hattori, Shihao Feng, Yosta de Stigter, et al. Scalable protein design using optimization in a relaxed sequence space. Science, 386(6720):439–445, 2024.
     
18.  \[18\].[↵](#xref-ref-18-1 "View reference [18] in text")
     
     Michael A Jendrusch, Alessio LJ Yang, Elisabetta Cacace, Jacob Bobonis, Carlos GP Voogdt, Sarah Kaspar, Kristian Schweimer, Cecilia Perez-Borrajero, Karine Lapouge, Jacob Scheurich, et al. Alphadesign: A de novo protein design framework based on alphafold. Molecular Systems Biology, pages 1–24, 2025.
     
19.  \[19\].[↵](#xref-ref-19-1 "View reference [19] in text")
     
     Khondamir R Rustamov and Artyom Y Baev. Fold-conditioned de novo binder design via alphafold2-multimer hallucination. bioRxiv, pages 2025–07, 2025.
     
20.  \[20\].[↵](#xref-ref-20-1 "View reference [20] in text")
     
     Richard Evans, Michael O’Neill, Alexander Pritzel, Natasha Antropova, Andrew Senior, Tim Green, Augustin Žídek, Russ Bates, Sam Blackwell, Jason Yim, et al. Protein complex prediction with alphafold-multimer. biorxiv, pages 2021–10, 2021.
     
21.  \[21\].[↵](#xref-ref-21-1 "View reference [21] in text")
     
     Nathaniel R Bennett, Brian Coventry, Inna Goreshnik, Buwei Huang, Aza Allen, Dionne Vafeados, Ying Po Peng, Justas Dauparas, Minkyung Baek, Lance Stewart, et al. Improving de novo protein binder design with deep learning. Nature Communications, 14(1):2625, 2023.
     
22.  \[22\].[↵](#xref-ref-22-1 "View reference [22] in text")
     
     Nabla Bio and Surojit Biswas. De novo design of hundreds of functional gpcr-targeting antibodies enabled by scaling test-time compute. bioRxiv, pages 2025–05, 2025.
     
23.  \[23\].[↵](#xref-ref-23-1 "View reference [23] in text")
     
     Andrew RM Bradbury and James D Marks. Antibodies from phage antibody libraries. Journal of immunological methods, 290(1-2):29–49, 2004.
     
24.  \[24\].[↵](#xref-ref-24-1 "View reference [24] in text")
     
     Andreas Plückthun. Designed ankyrin repeat proteins (darpins): binding proteins for research, diagnostics, and therapy. Annual review of pharmacology and toxicology, 55(1):489–511, 2015.
     
25.  \[25\].[↵](#xref-ref-25-1 "View reference [25] in text")
     
     Akiko Koide, Charles W Bailey, Xiaolin Huang, and Shohei Koide. The fibronectin type iii domain as a scaffold for novel binding proteins. Journal of molecular biology, 284(4):1141–1151, 1998.
     
26.  \[26\].[↵](#xref-ref-26-1 "View reference [26] in text")
     
     Josh Abramson, Jonas Adler, Jack Dunger, Richard Evans, Tim Green, Alexander Pritzel, Olaf Ronneberger, Lindsay Willmore, Andrew J Ballard, Joshua Bambrick, et al. Accurate structure prediction of biomolecular interactions with alphafold 3. Nature, 630(8016):493–500, 2024.
     
27.  \[27\].[↵](#xref-ref-27-1 "View reference [27] in text")
     
     Saro Passaro, Gabriele Corso, Jeremy Wohlwend, Mateo Reveiz, Stephan Thaler, Vignesh Ram Somnath, Noah Getz, Tally Portnoi, Julien Roy, Hannes Stark, et al. Boltz-2: Towards accurate and efficient binding affinity prediction. BioRxiv, pages 2025–06, 2025.
     
28.  \[28\].[↵](#xref-ref-28-1 "View reference [28] in text")
     
     Yehlin Cho, Martin Pacesa, Zhidian Zhang, Bruno E Correia, and Sergey Ovchinnikov. Boltzdesign1: Inverting all-atom structure prediction model for generalized biomolecular binder design. bioRxiv, pages 2025–04, 2025.
     
29.  \[29\].[↵](#xref-ref-29-1 "View reference [29] in text")
     
     Shadab Ahmad, Leonardo Jose da Costa Gonzales, Emily H Bowler-Barnett, Daniel L Rice, Minjoon Kim, Supun Wijerathne, Aurélien Luciani, Swaathi Kandasaamy, Jie Luo, Xavier Watkins, et al. The uniprot website api: facilitating programmatic access to protein knowledge. Nucleic Acids Research, page gkaf394, 2025.
     
30.  \[30\].[↵](#xref-ref-30-1 "View reference [30] in text")
     
     Helen M Berman, John Westbrook, Zukang Feng, Gary Gilliland, Talapady N Bhat, Helge Weissig, Ilya N Shindyalov, and Philip E Bourne. The protein data bank. Nucleic acids research, 28(1):235–242, 2000.
     
31.  \[31\].[↵](#xref-ref-31-1 "View reference [31] in text")
     
     Mihaly Varadi, Damian Bertoni, Paulyna Magana, Urmila Paramval, Ivanna Pidruchna, Malarvizhi Radhakrishnan, Maxim Tsenkov, Sreenath Nair, Milot Mirdita, Jingi Yeo, et al. Alphafold protein structure database in 2024: providing structure coverage for over 214 million protein sequences. Nucleic acids research, 52(D1):D368–D375, 2024.
     
32.  \[32\].[↵](#xref-ref-32-1 "View reference [32] in text")
     
     Monica L Fernández-Quintero, Enrico Guarnera, Djordje Musil, Lukas Pekar, Carolin Sellmann, Filipe Freire, Raquel L Sousa, Sandra P Santos, Micael C Freitas, Tiago M Bandeiras, et al. On the humanization of vhhs: prospective case studies, experimental and computational characterization of structural determinants for functionality. Protein Science, 33(11):e5176, 2024.
     
33.  \[33\].[↵](#xref-ref-33-1 "View reference [33] in text")
     
     Brennan Abanades, Wing Ki Wong, Fergus Boyles, Guy Georges, Alexander Bujotzek, and Charlotte M Deane. Immunebuilder: Deep-learning models for predicting the structures of immune proteins. Communications Biology, 6(1):575, 2023.
     
34.  \[34\].[↵](#xref-ref-34-1 "View reference [34] in text")
     
     Yifan Li, Yuxiang Lang, Chenrui Xu, Yi Zhou, Ziwei Pang, and Per Jr Greisen. Benchmarking inverse folding models for antibody cdr sequence design. PLoS One, 20(6):e0324566, 2025.
     
35.  \[35\].[↵](#xref-ref-35-1 "View reference [35] in text")
     
     Diego del Alamo, Rahel Frick, Daphne Truan, and Joel Karpiak. Adapting proteinmpnn for antibody design without retraining. bioRxiv, pages 2025–05, 2025.
     
36.  \[36\].[↵](#xref-ref-36-1 "View reference [36] in text")
     
     Zeming Lin, Halil Akin, Roshan Rao, Brian Hie, Zhongkai Zhu, Wenting Lu, Nikita Smetanin, Allan dos Santos Costa, Maryam Fazel-Zarandi, Tom Sercu, Sal Candido, et al. Language models of protein sequences at the scale of evolution enable accurate structure prediction. bioRxiv, 2022.
     
37.  \[37\].[↵](#xref-ref-37-1 "View reference [37] in text")
     
     Tobias H Olsen, Iain H Moal, and Charlotte M Deane. Addressing the antibody germline bias and its effect on language models for improved antibody design. Bioinformatics, 40(11):btae618, 2024.
     
38.  \[38\].[↵](#xref-ref-38-1 "View reference [38] in text")
     
     Michael Bernhofer and Burkhard Rost. Tmbed: transmembrane proteins predicted through language model embeddings. BMC bioinformatics, 23(1):326, 2022.
