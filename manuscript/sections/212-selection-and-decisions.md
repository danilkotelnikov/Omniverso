## Decisions under ambiguity and portfolio selection {#sec_selection}

The selection layer reads scored candidates and returns a set of exactly $N$ designs, or no set when none is feasible or the search budget ends. It first combines the scores of several plausible models into one cautious utility, then chooses the set. {{REF:fig_modules}} is a schematic of the six modules of the full system. Panels a and b show antigen conditioning and Interface-JEPA ({{SEC:sec_conditioning}}), panel c guidance and sequential Monte Carlo ({{SEC:sec_guidance}}), panel d maturation ({{SEC:sec_maturation}}) and panel e judging with the specificity panel ({{SEC:sec_judging}}). Panel f shows this layer: worlds give a utility, gated candidates enter an integer programme, and the solver returns a set or a refusal.

{{IMG:fig_modules}}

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

The entropic form fixes $\lambda_{\mathrm{DRO}}=1/\eta$. The ball chooses $\lambda_{\mathrm{DRO}}$ and adds the radius term, so $\eta$ and $\delta$ describe different families. Both forms reweight only the listed worlds, so a plausible world missing from the list stays out. The Wasserstein set moves probability mass between nearby world descriptions. For a nominal law $\widehat P$ on a declared world space, a ground cost $c_W$ and a radius $\rho_W$, $U_{\mathrm W}=\inf\{\mathbb E_Q[U]:W_{c_W}(Q,\widehat P)\le\rho_W\}$. The ground cost decides which shifts count as near. The duality that makes the set tractable needs $U$ to be lower semicontinuous, with integrability and growth conditions, and a finite reformulation needs more structure [@kuhn2019wasserstein]. Guidance ({{SEC:sec_guidance}}) uses the entropic utility, and the Wasserstein value is evaluated offline. Every campaign stores the world membership, the utility transforms, the reference weights and a leave-one-world-out sensitivity.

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

$R_{\mathrm{self}}$ is a set-level self-risk. The collision sum counts each unordered pair once. The family $\mathcal F_{\mathrm{format}}$ holds the chain-pairing, valency, linker and assembly rules of the chosen format ({{SEC:sec_immunoglobulin}}). Every member also passes the per-candidate gates $\ell_f(X)\le\alpha_f$ and $\ell_r(X)\le\alpha_r$ on the forbidden-hit and required-miss masses ({{SEC:sec_judging}}). The reference configuration uses one alarm threshold, because the coverage guarantee of conformal risk control holds for a scalar nested family of thresholds and a grid over two thresholds carries none [@angelopoulos2022conformal]. A candidate with a missing evaluation is never counted as cleared. The reference configuration sets $N=5$, $c_{\max}=2$ and $R_{\mathrm{self}}\equiv0$, and counts a collision when two designs lie in one CDR-H3 cluster at 80 percent identity. For $N=5$ this allows at most two designs per cluster.

**Integer programme.** Each candidate $i$ gets a binary variable $z_i$, with $z_i=1$ when it is chosen. The reference configuration has one target, so $F_{\mathrm{cov}}$ is an increasing function of $\sum_iz_ip(X_i)$. The programme maximises that sum subject to $\sum_iz_i=N$, at most two chosen designs per CDR-H3 cluster, and $z_i=0$ for any candidate that fails a gate. HiGHS [@huangfu2018parallelizing] solves it through the `milp` routine of SciPy [@virtanen2020scipy], with a time limit of 60 s, a relative gap of $10^{-4}$ and a pool limit of 1,000 candidates. With several targets, the concave logarithm enters through tangent lines: each target gets an auxiliary variable bounded above by tangents of $\log(1+s)$ at fixed points. Tangents lie above the curve, so the solver bound stays an upper bound on the exact objective, and the incumbent is re-scored exactly. Greedy forward selection reaches at least $1-(1-1/N)^N$ of the optimum under a size constraint alone, which is 0.672 at $N=5$ and tends to 0.632 as $N$ grows [@nemhauser1978analysis]. No such factor is claimed once self-risk, collision and format constraints apply, and the solver supplies a proved bound instead.

**Outcomes.** The solver returns one of four outcomes, and each is a statement about proof. It returns an incumbent set whose upper bound is proved equal to it, or an incumbent set with a proved upper bound and the relative gap. It returns no set when a solver certificate or presolve proves that no feasible set of size $N$ exists, or when the budget ends with neither an incumbent nor a proof. A heuristic that finds no feasible set therefore cannot report infeasibility. The report of a returned set lists the committed $N$, the realised coverage, every constraint value and, for each member, the removal contribution $\Delta_X^{\mathrm{remove}}=F_{\mathrm{cov}}(\mathcal B)-F_{\mathrm{cov}}(\mathcal B\setminus\{X\})$, with members in canonical identifier order. An empty acceptable threshold grid upstream blocks panel export before selection ({{SEC:sec_judging}}).

**Scope of the guarantees.** The entropic identity, the dual of the KL ball and the submodularity of $F_{\mathrm{cov}}$ are proved (Supplementary Section S1). No guarantee covers a greedy rule under the added constraints. The Wasserstein duality holds for a given utility only after its conditions are checked. The marginal control of false-designable calls is a rate over candidates, and the share of failing designs among the $N$ chosen ones can differ from it by an arbitrary factor. These guarantees do not compose into an end-to-end rate.
