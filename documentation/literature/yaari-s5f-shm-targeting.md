# Models of somatic hypermutation targeting and substitution (S5F)

> Source: Front Immunol 2013;4:358 (PMCID PMC3828525). Full text verified via the Frontiers open-access HTML. PMC and Europe PMC were unreachable from this environment (403 / captcha); all quotes below are from the Frontiers full text.

## The core factorisation: SHM = TARGETING × SUBSTITUTION

The paper's organising move is to split somatic hypermutation into **two independent components**:

> "two independent components: (1) a targeting model that defines where mutations occur … and (2) a nucleotide substitution model that defines the resulting mutation."

- **Targeting / mutability model** — *where* mutations land. A scalar **mutability** per sequence context, defining relative mutation rates at different positions.
- **Substitution model** — *what* the mutated base becomes. For each context, "the probability that the central base in the 5-mer motif (M) mutates to base B", i.e. a distribution over the **three** alternative nucleotides.

These are estimated and reported **separately**; the paper does **not** write a single closed-form product equation such as `targeting = mutability × substitution`. (Downstream tooling composes them, but that composition is not an equation stated in this paper — do not cite it as one.)

## Context = the 5-mer motif

The context is **"the mutated position and surrounding bases (two base-pairs upstream and two base-pairs downstream of the mutated position)"** — a 5-mer, giving **4^5 = 1024 possible 5-mer motifs**.

**S5F = "Synonymous, 5-mer, Functional."** (Note: the S in S5F is *Synonymous*, **not** *Substitution*.) Companion variants named in the paper: **S1F** and **S3F** (1-mer and 3-mer context, same synonymous/functional construction).

## Synonymous mutations as a control for selection

> "To avoid the confounding influences of selection, we have developed a new methodology for constructing models from synonymous mutations only, thus avoiding the need to limit analysis to non-productive Ig sequences."

> "To avoid the confounding influence of selection, only mutations that were synonymous (i.e., that do not produce an amino acid exchange in the germline context) were included in the analysis."

The model uses **silent/synonymous** mutations to estimate the intrinsic SHM process because **replacement (non-synonymous) mutations are confounded by antigen-driven selection**. This permits estimation from **functional (productive)** sequences without restricting the data to the smaller pool of non-productive rearrangements. The resulting model is a **selection-free background model of the mutation process** and supplies the null against which selection is measured; selected repertoires require a separate model.

## Data

- **42,122,509 raw reads** → **1,145,182 "high-fidelity" Ig sequences** from **7 human** blood and lymph node samples (human **heavy chain**), Illumina MiSeq and Roche 454.
- **806,860 synonymous mutations** used for model estimation.
- Between-individual reproducibility: "there was a high correlation (on average Pearson R = 0.63) between different individuals"; aggregate model comparisons reach "Pearson correlation ∼0.9".

## Sparse-context inference

Germline repertoire diversity is insufficient to observe every 5-mer:

- **"It was not possible to estimate mutabilities for 468 of the 1024 possible 5-mer motifs"** (i.e. ~556 directly estimable).
- **"these issues prevent estimation of the substitution profiles for 717 of the 1024 5-mers."**
- Missing values were imputed; the **"inner 3-mer"** method won: "the substitution profile for each missing 5-mer was inferred by averaging over profiles for all 5-mers with the same 3-mer core," and "produced the highest Pearson correlation (0.4, see Table 2)."
- Mutability estimation used, "for each of the 1024 possible 5-mers motifs (M) in each Ig sequence, the background frequency (B_M)"; **"The resulting vector was renormalized so that the mean mutability was one."** Mutability is therefore a **relative** quantity with mean 1 across the 1024 motifs.

## Classical hotspot / coldspot motifs (as stated in this paper)

> "Hot-spots include WRCY/RGYW and WA/TW (where W = {A, T}, Y = {C, T} R = {G, A})"

> "A single cold-spot motif has also been recognized: SYC/GRS (where S = {C, G})"

> "WRCH/DGYW (where H = {A, C, T} and D = {A, G, T}) is a better predictor of mutability at C:G bases"

Mechanistic attribution **as given in this paper**: AID is the initiator — "AID initiates SHM by converting cytosines (Cs) to uracils (Us), thus creating U:G mismatches in the Ig V(D)J sequence"; "If not repaired before cell replication, these mismatches produce C → T (thymine) transition mutations"; "The AID-induced mismatches can alternatively be recognized by UNG or MSH2/MSH6 to initiate base excision or mismatch repair pathways, respectively," and "These pathways operate in an error-prone manner to introduce the full spectrum of mutations at the initial lesion, as well as spreading mutations to the surrounding bases."

**Source scope for mechanistic attribution.** This paper attributes the **C/G-centred WRCY/RGYW (WRCH/DGYW)** motifs to the **AID** arm and places **A/T mutation** downstream of the **UNG / MSH2-MSH6 error-prone repair** arm. **Polymerase eta is not named in this text** (searched: "eta" → none). The wider-literature attribution "WA/TW ← Pol-eta" therefore requires a different source.

## Strand-symmetry findings

- Targeting: **"Consistent with previous studies, the S5F model displayed significant strand-bias at A/T hot-spots, but not C/G hot-spots."** Figure 6 caption: "Somatic hypermutation targeting at C/G, but not A/T, hot-spots is strand symmetric."
- Substitution: **"In contrast to previous studies, there was no significant correlation between substitution values of 5-mers and their reverse complements (Pearson correlation of 0.005, Spearman correlation of 0.087), suggesting that at least one component of the substitution mechanism is not strand-symmetric."**

So: **targeting is strand-symmetric at C/G but strand-biased at A/T; substitution is not strand-symmetric at all.** A model that assumes reverse-complement symmetry (as several earlier models did) is therefore mis-specified for the substitution component.

## Dynamic range of per-position mutability

- **"There is a 62.7-fold difference between the most mutable (GGGCA, mutability = 9.56) and least mutable (TGCGA, mutability = 0.15) WRC/GYW hot-spot motif."** — i.e. **within a single classical hotspot class**, 5-mer context alone spans ~63×. Consensus hotspot labels massively under-resolve the real rate landscape.
- **"the average mutability of motifs that correspond to the WRC/GYW SHM hot-spot was 3.2-fold higher than neutral motifs, and 9.6-fold higher than the mutability of motifs corresponding to the cold-spot SYC/GRS."**
- Predictive accuracy against held-out positions: "The Pearson correlation between the expected mutability and observed mutation frequency calculated over IMGT-numbered positions in 12,000 sequences derived from a variety of germline segments was **0.67** and **0.47** for the **S5F** and **tri-nucleotide** models, respectively." The abstract summarises this as: the profiles "explain almost half of the variance in observed mutation patterns."

## Limitations (stated in the paper)

- **"The S5F mutability and substitution models presented here were developed using human heavy chain data, and thus may not be valid for light chains or mouse sequences."**
- **"even with 5-mers, the values for some motifs had to be inferred because of the limited diversity in germline repertoires."** (468 mutabilities, 717 substitution profiles imputed.)
- "A potential source of error in the approach taken here is the existence of novel polymorphisms among the seven individuals studied" — unannotated germline polymorphism is misread as mutation.
- Even the best model explains only ~half the variance (R = 0.67): **5-mer context is a strong but far from complete descriptor** of SHM targeting.

## Availability

"The model and method source code are made available at http://clip.med.yale.edu/SHM."

## Supported use

S5F is a **selection-free background model** of SHM: a 1024-entry **mutability** vector (mean-normalised to 1) plus a 1024 × 3 **substitution** matrix, both estimated from **806,860 synonymous mutations** in **1,145,182** human heavy-chain sequences from **7** subjects. It provides an *expected* mutation pattern independent of antigen selection for repertoire-realism or naturalness analyses. Its documented scope is human heavy chains; approximately 30% of motifs are imputed, the model explains about half of the variance, and the substitution component lacks strand symmetry.
