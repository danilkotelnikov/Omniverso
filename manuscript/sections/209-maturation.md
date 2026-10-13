## Maturation and editing {#sec_maturation}

Maturation edits one existing antibody or nanobody, the parent, within a declared mutation budget. The base model has no parent input, no editing mask and no maturation step. The full system adds them by partial noising: a generative model restarted from a noised copy of a sample and run on to the data end returns a variant of that sample, as SDEdit does for images [@meng2021sdedit]. The restart point lies on the master clock of the flow ({{SEC:sec_model}}). Corruption, guidance, solver, hard decoding, context restoration and rejection together form one proposal kernel $K_{\mathrm{edit}}$ ({{REF:fig_modules}}, panel d). Published methods steer discrete sequence models with a predictor or classifier [@xiong2025proteinguide; @sanders2026conditional; @sinha2025cdr]. The editor here also moves structure, and the design excludes fine-tuning.

**Editing contract.** Three nested masks decide what an edit may touch ({{SEC:sec_state}}): $d_{\mathrm{res}}\preceq e_{\mathrm{res}}\preceq m_{\mathrm{res}}$ for design-mutable, transported and assembled residues. Rows in $m_{\mathrm{res}}$ outside $e_{\mathrm{res}}$ are fixed context. Rows in $e_{\mathrm{res}}$ outside $d_{\mathrm{res}}$ move in space while their amino-acid identity stays clamped. The frozen encoder supplies the packed parent state $q^{\mathrm{par}}=(x_e^{\mathrm{par}},z_e^{\mathrm{par}})$, the C-alpha positions and 8-number latents of the $n_e$ transported residues. One edit draws

$$
q'\sim K_{\mathrm{edit}}\!\left(\cdot\mid q^{\mathrm{par}},m_{\mathrm{res}},e_{\mathrm{res}},d_{\mathrm{res}},\mathcal S,c_{\mathrm{gen}},u^*,c_{\mathrm{guide}},\omega\right).
$$

Here $\mathcal S_i$ is the set of amino acids allowed at position $i$, which holds only the parent residue where $d_{\mathrm{res},i}=0$. The symbol $c_{\mathrm{gen}}$ is the antigen and format context, $u^*$ the re-entry point, $c_{\mathrm{guide}}$ the guidance configuration and $\omega$ the noise and decoding seeds. Edits use the context-anchored profile ({{SEC:sec_state_gauges}}), so the flow state has $11n_e$ numbers and fixed rows add no dimension, loss or velocity. Positions follow IMGT labels ({{SEC:sec_immunoglobulin_numbering}}).

Four format profiles set the masks. `VHH_CDR_EDIT` designs selected VHH CDR positions, transports them with registered seam neighbours and fixes the remaining framework and scaffold, with a VHH scaffold and cysteine table as an additional gate. `FV_CDR_EDIT` does the same for selected VH and VL CDR positions, fixes the frameworks, the chain register and protected interface anchors, and adds the assembled VH/VL pairing and pose as a gate ({{SEC:sec_immunoglobulin_scaffold}}). `FRAMEWORK_HUMANIZE` designs listed framework positions, transports them with local geometry neighbours, fixes the parental CDRs, and gates on humanness and retention of the parental binding mode. `LIABILITY_REPAIR` designs the residues of one liability window and gates on liability removal without introduced liabilities.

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

**Guided editing.** Guidance follows the endpoint, metric and trust-region contracts of {{SEC:sec_guidance}}. Affinity change uses the thermodynamic sign $\Delta\Delta G=\Delta G_{\mathrm{variant}}-\Delta G_{\mathrm{parent}}$, so a negative value predicts stronger binding, and the affinity utility is $U_{\mathrm{aff}}=-\widehat{\Delta\Delta G}$. The utility gradient, preconditioned by the decoder-feature metric $G_\phi$, gives the direction $d=G_\phi^{-1}\nabla U_{\mathrm{aff}}$ on the packed $e_{\mathrm{res}}$ axes, with coordinate part $d^x$ and latent part $d^z$. The edit solver adds it to the schedule-scaled base field, with the arguments of the heads left out:

$$
\frac{\mathrm d}{\mathrm du}\begin{bmatrix}x_e\\z_e\end{bmatrix}=
\begin{bmatrix}t_x'(u)\,v_\theta^x\\ t_z'(u)\,v_\theta^z\end{bmatrix}+
\begin{bmatrix}\kappa_x(u)\,I&0\\0&\kappa_z(u)\,I\end{bmatrix}
\begin{bmatrix}d^x\\d^z\end{bmatrix}.
$$

The heads give velocity per unit block time, and the schedule derivatives convert it to master time once. The gains $\kappa_x(u)$ and $\kappa_z(u)$ are stored with the edit profile. The trust cap of {{SEC:sec_guidance}} limits the metric norm of each guided increment. A property model trained on finished molecules can be unreliable on partly corrupted states. A guidance-depth check therefore compares matched guided and unguided edits on a frozen grid of $u^*$ values for soft-to-hard score agreement, enrichment by an independent ranker, validity and seam failures, pose retention and diversity. A schedule is active only where $u$ clears every check.

**Mutation supply.** The default editor proposes amino-acid changes at $d_{\mathrm{res}}$ positions through the learned latent kernel. Real hypermutation rates depend on neighbouring nucleotides, which the S5F branch supplies when the parent has an observed nucleotide sequence, a species and chain class inside the model scope and a compatible lineage. It uses the 5-mer targeting and substitution models of Yaari et al. [@yaari2013models], whose stated scope is human heavy chains. A change is weighted by how often its site mutates, how often the base becomes the new base, and how much the model prefers the translated result. For nucleotide position $i$ and substitution $b\to b'$,

$$
Q_{\mathrm{S5F}}(i,b\to b')\propto\mu_{\mathrm{mut}}(c_5(i))\,\sigma(b\to b'\mid c_5(i))\,\exp\{\beta_{\mathrm S}\,U(\operatorname{translate}(s_{\mathrm{nt}}^{i\to b'}))\}.
$$

Here $c_5(i)$ is the 5-mer around $i$, $\mu_{\mathrm{mut}}$ the relative mutability of that context, $\sigma$ the substitution probability given it, $s_{\mathrm{nt}}^{i\to b'}$ the nucleotide sequence after the change, $U$ a model utility and $\beta_{\mathrm S}$ its strength. Stop codons, frameshifts, forbidden cysteine changes and protected residues get zero weight. Gate F-M5 admits the branch once motif assets, source scope and a fixed-horizon comparison against uniform targeting are fixed, and targeting is uniform until then.

**Holding the framework and revising it on purpose.** Hard preservation covers chain register, identities outside $d_{\mathrm{res}}$, coordinates outside $e_{\mathrm{res}}$, disulfide topology, required scaffold positions, and atom and chemistry validity. A violation rejects the draw. Soft preservation adds a cost on the distance from the parent in the decoder-feature metric, so a move that barely changes the decoded molecule costs little: $\delta_G(X,X^{\mathrm{par}})=\sqrt{\Delta q^{\top}G_\phi(q^{\mathrm{par}};c_{\mathrm{gen}})\,\Delta q}$ for the change $\Delta q$ of the packed state.

Revising the framework is a separate act. With protein sequence only, IgBLAST returns the nearest translated germline V reference [@ye2013igblast], and an edit toward it is named `aa_reference_reversion`. For a candidate reversion set $R$ the editor chooses at most $k_R$ reversions that raise humanness most while pose, affinity and liabilities stay acceptable:

$$
\max_{S\subseteq R,\ |S|\le k_R}U_{\mathrm{human}}(X_S)\quad\text{subject to}\quad
\operatorname{PosePass}(X_S)=1,\ \ \widehat{\Delta\Delta G}(X_S)\le\tau_{\Delta\Delta G},\ \ \operatorname{LiabilityPass}(X_S)=1,
$$

where $X_S$ is the candidate with the reversions in $S$, $U_{\mathrm{human}}$ a humanness score and $\tau_{\Delta\Delta G}$ an affinity-loss limit. Because mutation effects interact, the editor enumerates exactly for small $|R|$, otherwise uses a bounded beam, and evaluates the final subset jointly. Gate F-M6 uses at least 100 held-out parents under one declared affinity assay. It requires a lower parent-cluster-bootstrap limit of 0.05 on the median OASis humanness gain [@prihoda2022biophi], a lower exact-binomial limit of 0.90 on the fraction with non-inferior measured affinity, and no newly introduced structure-confirmed liability.

**Liability-aware editing.** Every hard-decoded proposal is scanned by the liability channel ({{SEC:sec_liability}}). Motifs inherited from the parent stay apart from motifs the edit adds:

$$
\mathcal L_{\mathrm{new}}(X',X^{\mathrm{par}})=\mathcal L(X')\setminus\mathcal L(X^{\mathrm{par}}),
$$

where $\mathcal L(X)$ is the set of liability motifs in $X$. A sequence motif only nominates a site for a structural check, because motif matching over-predicts. In 37 therapeutic antibodies it gave false-positive rates of 0.31 for aspartate and 0.41 for asparagine sites, against 0.02 and 0.04 for a structure-based classifier [@sydow2014structurebased]. Structure-confirmed liabilities drive rejection. Gate F-M7 takes 500 accepted variants and requires a one-sided binomial upper limit of at most 0.02 on the fraction that introduce a structure-confirmed CDR liability. It reports its rejection yield, so rejecting every variant cannot pass. Generic polyspecificity is measured again after every round, for example with a sequence-based nanobody predictor [@harvey2022silico]. Pair-specific off-targets use their own panel ({{SEC:sec_judging}}).

**Rounds and acceptance.** Rounds, mutation budgets, guidance schedules and judge budgets are fixed before the evaluation that decides release. Gate F-MAT compares matured candidates with the parent and a declared baseline on seven co-primary endpoints, with the parent as statistical unit. They cover affinity change, pose and epitope retention, off-target margin, polyspecificity response, budget fidelity, liability and scaffold compliance, and diversity. AbBiBench supplies affinity-ranking tasks once its data, licence and splits are admitted [@zhao2025abbibench]. {{SEC:sec_evaluation}} places these gates in the evaluation design.
