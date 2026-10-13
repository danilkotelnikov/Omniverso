## Antigen conditioning and Interface-JEPA {#sec_conditioning}

The full system adds an antigen channel and a predictive critic, Interface-JEPA, to the base model. The base model takes no antigen, hotspot or format token as input. Where a value comes from a published configuration it serves as a reference value for a model trained from scratch, and no released weight or code is loaded. Panel a of {{REF:fig_modules}} shows the conditioning path and panel b shows Interface-JEPA.

**Conditioning contract.** The antigen channel tells the generator where an antibody may touch the antigen and which chemistry the touching residues offer. Let $A$ be the antigen structure, $E$ the requested epitope (a set of antigen residues), $F$ the fixed antibody context and $X$ the generated antibody state. Let $C_{\mathrm{pred}}$ be a predicted soft contact plan, with weights in $[0,1]$ between movable antibody residues and epitope residues (loop residues with a fixed framework, the whole variable domain with a free one). Let $\chi_E(A)$ be the chemical features of the epitope residues. The model generates through the plan, in the context-anchored coordinate profile of {{SEC:sec_state}}. Only the movable antibody residues are transported, and the rest of the antibody and the antigen are conditioning data:

$$
p_\theta(X\mid A,E,F)=\int p_\theta\!\big(X\mid C_{\mathrm{pred}},\,C_{\mathrm{pred}}\odot\chi_E(A),\,F\big)\,p_\theta(C_{\mathrm{pred}}\mid A,E,F)\,\mathrm{d}C_{\mathrm{pred}}.
$$

The symbol $\odot$ stands for a plan-gated message, $g_i=\sum_{j\in E}C_{\mathrm{pred},ij}\,\chi_j(A)$ for antibody position $i$. A contact that the plan proposes passes the charge, polarity and hydrogen-bonding geometry of the epitope residue to the decoder. A global antigen embedding without this gate is excluded, because the identity of the target could then bypass the plan.

Four antigen schemas are specified: protein epitope, peptide epitope, glycoprotein epitope (usable after gate F-GLY passes) and small molecule (which needs an atom-and-bond schema and a ligand-bearing validation set). An epitope record carries one provenance type: experimental contact, experimental mapping, computational pose, predicted patch or user-declared patch. The types stay separate in training and evaluation. A report finds that baseline CDR generators return nearly identical CDRs whatever the target [@ahmed2026agforce], so gate F-CB compares generation under the true antigen with generation under a decoy, with the antigen removed and with a renumbered copy. A separate complex predictor scores each output against the true antigen.

**Residue encoder and cross-attention.** Each epitope residue becomes one token $c_j$ that a rigid motion of the antigen leaves unchanged. The token omits deposited residue numbers, which shift under harmless renumbering and can encode target identity. It is built from amino-acid identity, chain and signed within-chain offset. For each of the atom slots N, C, O and C-beta it adds a presence mask, a radial-basis encoding of the distance to C-alpha (in units of the coordinate scale $\ell_0$) and the unit direction to C-alpha in the local residue frame. A masked sum over the slots and a linear map give $c_j$. The local frame uses N, C-alpha and C, with fallbacks at peptide termini and for glycine, and flags for the fallbacks are embedded in the token.

Antibody residues read the tokens by cross-attention in an epitope-centred frame whose origin is the mean C-alpha position of $E$. Let $\bar x_i$ and $r_j$ be the scaled coordinates of antibody residue $i$ and epitope residue $j$, $q_i$ a query, $k_j$ a key, $d_h$ the head width and $\epsilon_C$ a small constant. The weight is

$$
\alpha_{ij}=\operatorname{softmax}_{j\in E}\!\Big(\tfrac{q_i^\top k_j}{\sqrt{d_h}}+b_{\mathrm{geo}}(\lVert\bar x_i-r_j\rVert_2)+\log(C_{\mathrm{pred},ij}+\epsilon_C)\Big).
$$

The first term compares content, the second is a bias that depends on distance, and the third lets the plan raise or lower a pair. Pair distances are unchanged by a joint rotation and translation, and gate F-CB checks this together with invariance to renumbering. The geometric bias is ablated by master-clock interval ({{SEC:sec_model}}), because it may carry little signal near noise.

**Contact-plan objective.** A solver may refine the learned output $C_{\mathrm{pred}}$, starting from $\Gamma^{(0)}$ and returning an accepted plan $\Gamma^{\star}$. The plan $\Gamma^{\star}$ minimises an unbalanced transport objective. Let $\mu_R$ and $\mu_E$ be normalised exposure weights on movable antibody positions and epitope residues, and let $C=C^{\mathrm{geom}}+\beta_{\mathrm{chem}}C^{\mathrm{chem}}$ be the dimensionless ground cost, with a geometric and a chemical term. Then

$$
\Gamma^{\star}=\arg\min_{\Gamma\ge0}\ \langle\Gamma,C\rangle+\rho_{\mathrm{OT}}\operatorname{KL}(\Gamma\mathbf 1\mid\mu_R)+\rho_{\mathrm{OT}}\operatorname{KL}(\Gamma^{\top}\mathbf 1\mid\mu_E)+\varepsilon_{\mathrm{OT}}\operatorname{KL}(\Gamma\mid\mu_R\otimes\mu_E).
$$

The first term charges transport cost. The two middle terms charge mass created or destroyed at the margins, so part of a declared patch may stay unmatched. The last term smooths the plan and makes the minimiser unique. KL is the generalised divergence for positive vectors of unequal mass. The solver works in the log domain [@chizat2018scaling; @peyre2018computational]. For this unbalanced family, Sinkhorn divergences remove the entropic bias when two measures are compared [@sejourne2019sinkhorn].

For $\varepsilon_{\mathrm{OT}}>0$, $\rho_{\mathrm{OT}}>0$, finite $C$ and strictly positive marginals, the minimiser exists and is unique. The smoothing changes the optimal value by at most $\varepsilon_{\mathrm{OT}}\operatorname{KL}(\Gamma^{\star}_{0}\mid\mu_R\otimes\mu_E)$, where $\Gamma^{\star}_{0}$ minimises the objective at $\varepsilon_{\mathrm{OT}}=0$ (Theorem 4.2 and Proposition 4.5 of Supplementary Section S1).

**Fidelity controls.** Two training controls address a shortcut in which the generator copies framework context and ignores the antigen. Framework dropout zeroes the input features of a framework residue with probability $p_{\mathrm{drop}}$, except at positions that the format profile protects. For a VHH, the protected set may include the FR2 positions that formerly met the light chain. Framework masks use the retained ANARCII numbering map described in {{SEC:sec_immunoglobulin_numbering}}. The probability is chosen by a sweep that includes 0.3.

Same-antigen patch contrast adds a retrieval loss. It asks the model to tell the requested patch from non-overlapping patches of matched area and accessibility on the same antigen:

$$
\mathcal L_{\mathrm{patch}}=-\log\frac{\exp(r^\top e_+/\tau)}{\sum_{k=1}^{K}\exp(r^\top e_k/\tau)}.
$$

Here $r$ summarises the continuous decoder logits, $e_k$ embeds patch $k$ among $K$ patches that include the requested patch $e_+$, and $\tau$ is a temperature. Gate F-CYC reports retrieval accuracy by antigen-fold cluster, patch area, accessibility, CDR-H3 length and format, and the loss is active once the gate accepts.

**The six design inputs.** Six design inputs act through generation, steering and selection: the antigen, its topology, its physicochemistry, its surroundings, the shape of the paratope and the regime of the self-proteome panel. The first four enter the generator as one antigen description. The antigen is given as atom37 coordinates, amino-acid identity and a hotspot indicator, as in the published recipe [@didi2026scaling]. Topology enters through pair features and the frame features of the residue token, and physicochemistry through amino-acid identity, atom37 features and the plan-gated chemistry. The surroundings are the antigen residues inside the crop, and hotspot tokens mark the epitope. The crop holds at most 500 residues in total and at least 50 antigen residues, with candidates within 15 Å of the antibody taken in contiguous stretches [@didi2026scaling]. For each example, hotspots are drawn uniformly from 3 to 12 interface residues (heavy-atom contact within 4.5 Å), or all of them with probability 0.2.

The paratope shape is set by the fixed framework clamped as context, or by a free framework, together with a CDR length prior. The prior comes from the empirical nanobody distribution in SAbDab by IMGT numbering, from the 5th to the 95th percentile with add-one smoothing [@dunbar2014sabdab]. The self-proteome regime is the declared panel. It acts through selection and through negative potentials in steering, and the generator has no tensor for it. Global translation noise with a spread of 0.2 nm is added to the antibody coordinates in training [@didi2026scaling]. This equals the spread of the shared translation in the base-model noise (0.2 nm, 2 Å). A format token selects the format profile. VHH de novo is the first admitted format, and the paired Fv format follows once its gates pass.

**Epitope registration.** Registration measures whether a decoded pose occupies the requested patch. The contacted antigen residues $\mathcal C$ are those with a heavy atom within $d_c=4.5$ Å of a heavy atom of the full antibody variable domain $R_V$, framework included. Precision, coverage and their harmonic mean are

$$
P_E=\frac{|\mathcal C\cap E|}{|\mathcal C|},\qquad
R_E=\frac{|\mathcal C\cap E|}{|E|},\qquad
\operatorname{EpiF1}=\frac{2P_ER_E}{P_E+R_E},
$$

and each is zero when its denominator is zero.
The scope is the full domain because framework residues often contact antigen in single-domain antibodies. In 345 non-redundant single-domain complexes, IMGT position 66 lies in 50.4 percent of interaction-defined paratopes, and positions 52, 55 and 42 in 31.6, 27.2 and 24.1 percent [@gordon2023comparison]. A loop-only footprint can therefore hide a miss. Take an epitope of ten residues that loop contacts cover completely, with framework contacts on ten further antigen residues outside it. The loop-only footprint scores $P_E=R_E=\operatorname{EpiF1}=1$, and the full-domain footprint scores $P_E=0.5$ and $\operatorname{EpiF1}=2/3$. The loop-only value is a diagnostic and is not the admission criterion.

Training labels ($Y_{ij}=1$ when antibody residue $i$ and antigen residue $j$ lie within $d_c$), the contact target of Interface-JEPA and gate F-EPI share one residue scope, one atom mask and one cutoff. The metrics describe a structure proposal and become native-pose metrics when $E$ and the reference geometry come from an experimental complex. Gate F-EPI reports each provenance stratum separately.

**Glycan-aware accessibility.** A glycan can hide an epitope. A declared set $\mathcal H$ of glycosylation scenarios fixes the protein conformer, occupied sites, glycoforms, glycan library and a seed. The accessibility $\sigma_j^{(h)}$ of epitope residue $j$ in scenario $h$ is the fraction of grafted glycan conformers through which a probe still reaches the residue. Grafting follows GlycoSHIELD [@tsai2024rapid]. The envelope over scenarios is $\underline\sigma_j=\min_{h\in\mathcal H}\sigma_j^{(h)}$ and $\overline\sigma_j=\max_{h\in\mathcal H}\sigma_j^{(h)}$.

The antigen token carries a central value, the interval width and a support mask, and the gate reads the lower envelope over required residues. Scenarios on both sides of a floor leave the accessibility unresolved. Until gate F-GLY accepts, the feature is descriptive. The scenarios cover antigen glycosylation only, so a binder with an N-glycan sequon is unresolved for glycan effects ({{SEC:sec_liability}}).

### Interface-JEPA {#sec_jepa_heads}

Interface-JEPA (joint-embedding predictive architecture) is a predictive representation layer for antibody-antigen interfaces. It reconstructs masked interface targets in latent space and exposes four typed heads. It acts as critic and conditioner and generates no molecules. Following I-JEPA [@assran2023selfsupervised], an online context encoder and a predictor see the visible context. A target encoder, an exponential moving average of the online encoder, sees the masked native target and passes no gradient. A structure-aware joint-embedding predictive architecture has been combined with diffusion to reconstruct antibody CDR loops [@rabinowitz2026kukulu].

**Targets.** The contact target holds, for antibody residue $i$ and antigen residue $j$, the contact indicator $y_{ij}$, the clipped minimum distance over $\ell_0$, a distance-bin vector, orientation features and the exposure of each residue. Here $\ell_0$ is the length scale of the full system, which differs from the base-model factor of 0.1 nm per ångström. The set $V_B$ holds the antibody residues of the labelled complex, taken over the full variable domain $R_V$ and not the loops alone, and $V_A$ holds its antigen residues. The target has shape $|V_B|\times|V_A|\times(4+B_d+B_o)$ for $B_d$ distance bins and $B_o$ orientation channels. A complex of 120 antibody and 180 antigen residues gives 21,600 pairs. The complex target adds both residue tensors and the relative pose after antigen-frame anchoring.

**Objective.** The target parameters $\bar\theta$ follow the online parameters $\theta$ by $\bar\theta_{k+1}=\mu_k\bar\theta_k+(1-\mu_k)\theta_k$, where $k$ counts successful optimiser updates. A step skipped for a non-finite gradient advances neither $k$ nor $\bar\theta$, and all ranks share that decision. The target starts as a copy of the online network, projector included. The momentum $\mu_k$ rises linearly from 0.996 to 1.0 over the training steps, the schedule reported for I-JEPA [@assran2023selfsupervised]. For masked units $r\in\mathcal M$ with predictions $\hat h_r$ and target latents $h_r$, the main loss is

$$
\mathcal L_{\mathrm{pred}}=\frac1{|\mathcal M|}\sum_{r\in\mathcal M}\big\lVert\operatorname{norm}(\hat h_r)-\operatorname{stopgrad}(\operatorname{norm}(h_r))\big\rVert_2^2,
$$

where $\operatorname{norm}(x)=x/\max(\lVert x\rVert_2,\epsilon_n)$ with $\epsilon_n=10^{-6}$. Anchor terms keep the information that the heads need: a clipped binary cross-entropy on contacts, a Huber loss on distances and a residue term, with weights $\lambda_c$, $\lambda_d$ and $\lambda_r$. The clip uses $\epsilon_b=10^{-6}$, because the excess-risk bound below needs a bounded loss. The full objective is $\mathcal L_{\mathrm{JEPA}}=\mathcal L_{\mathrm{pred}}+\mathcal L_{\mathrm{anchor}}+\lambda_v\mathcal L_{\mathrm{var}}+\lambda_{\mathrm{cov}}\mathcal L_{\mathrm{cov}}$, with the last two terms defined below.

**Heads.** The four heads are contact, complex, comparative maturation and generic polyspecificity. The contact head predicts the contact indicator, distance bins and orientation, and is calibrated pairwise by antigen cluster and label provenance. The complex head scores a proposed complex and is judged by ranking within an antigen and by cognate discrimination. The comparative maturation head orders two variants from one assay context by $\Pr(a\succ b)=\sigma(r_\eta(a)-r_\eta(b))$, with logistic $\sigma$ and scalar score $r_\eta$ [@bradley1952rank]. The generic polyspecificity head predicts the assay response to a polyspecificity reagent, and an isotonic regression fitted after freezing calibrates it. Binding probability and affinity belong to separate assay heads and are not outputs of this layer. Each head has its own target schema, calibration cohort and gate.

Data are split into $P_{\mathrm{hist}}$ for training and selection, $P_{\mathrm{cal}}$ for calibration, and $P_{\mathrm{gen}}$, an untouched cohort for a frozen generator. The calibration population is divided into a map-fitting subset and a risk-calibration subset ({{SEC:sec_judging_thresholds}}). A head is admitted when its gates hold. Gates F-J1a, F-J1b and F-J1c compare one cognate antigen with ten nested decoys on at least 200 independent designs, and all three must hold.

**Anti-collapse terms.** A latent predictor can collapse to a constant. Two terms act on a batch of $B$ raw projection outputs $z\in\mathbb R^{d}$ in FP32, before normalisation, because the trace of normalised vectors is at most $B/(B-1)$ and cannot reach the covariance margin. The variance term $\mathcal L_{\mathrm{var}}$ is a hinge that pushes the standard deviation of each dimension, computed with a small constant $\delta$ under the square root, to at least $\tau$. The covariance term $\mathcal L_{\mathrm{cov}}$ penalises the squared off-diagonal entries of the batch covariance. Both follow VICReg [@bardes2021vicreg], whose target standard deviation is 1.

Two properties are stated for these terms. First (Theorem 6.1 of Supplementary Section S1), if $\mathcal L_{\mathrm{var}}\le\eta$, $\mathcal L_{\mathrm{cov}}\le\kappa$ and $B\ge d+1$, the smallest eigenvalue of the batch covariance $\hat\Sigma$ satisfies $\lambda_{\min}(\hat\Sigma)\ge(\tau-d\eta)_+^{2}-\delta-\sqrt{(d-1)\kappa}$, where $(x)_+=\max(x,0)$. The floor constrains the minimum per-dimension variance, so gate F-J3 reads the minimum and not the median. Second (Theorem 6.3), for a loss bounded by $M$, the optimal risk of a predictor of a label $Y$ that sees only the representation $h$ of an input $X$ exceeds the optimal risk given $X$ by at most $M\sqrt{2\,I(X;Y\mid h)}$, with $I$ the conditional mutual information. A small prediction loss does not bound this information (Example 6.4), so the anchor terms provide the empirical handle on it.

The design values are in {{REF:tab_207_params}}. The weights follow the VICReg defaults of 25, 25 and 1 once the prediction weight is set to 1. The vector counts equal $1+(d-1)^2/0.80982$ at $\tau=1$, $\delta=10^{-4}$ and margin 0.1. At $d=32$ the gate requires $(1-32\eta)_+^{2}-10^{-4}-\sqrt{31\kappa}\ge0.1$. The two ceilings in {{REF:tab_207_params}} are one-at-a-time limits, each with the other penalty at zero. A pair of values is checked against the joint requirement. Gate F-J3 evaluates the bounds on a fixed random projection of the head input to 32 dimensions, on at least 200 untouched complexes, with one vector per interface residue, equal weight per complex and a cluster bootstrap over complexes and antigen families.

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
{{TAB:tab_207_params}} Design values of Interface-JEPA: widths in numbers of channels, loss weights and variance floor dimensionless, vector counts in numbers of independent unit-variance Gaussian vectors, ceilings dimensionless. The anchor weights are chosen on $P_{\mathrm{hist}}$.
:::
