# Estimating means of bounded random variables by betting

Waudby-Smith and Ramdas develop nonparametric confidence intervals and time-uniform confidence sequences for bounded means, both with replacement and without replacement. This note records the assumptions, constructions, and citation boundaries used by Omniverso. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

## Statistical setting

Let $\mathcal F_t=\sigma(X_1,\ldots,X_t)$. The with-replacement theory assumes

$$
X_t\in[0,1],\qquad
\mathbb E_P[X_t\mid\mathcal F_{t-1}]=\mu
\quad\text{for every }t,
$$

for one unknown constant $\mu\in[0,1]$. The displayed conditional-mean relation is the required stochastic condition; independent and identically distributed observations are one special case. The null class $\mathcal P^\mu$ includes discrete and continuous laws and has no common dominating measure. The model is nonparametric and estimates the variance from the observed sequence. A bounded loss or hit indicator enters this framework when its conditional mean remains the same at every time. Section 2 states this model and defines test supermartingales and predictable sequences on PDF p. 5. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

A $(1-\alpha)$ confidence sequence $(C_t)$ satisfies

$$
\sup_{P\in\mathcal P^\mu}
P\!\left(\exists t\ge1:\mu\notin C_t\right)\le\alpha.
$$

Section 2.1, equation (4), gives this time-uniform definition on PDF p. 6. The same page states its equivalence to coverage at arbitrary stopping times and attributes that equivalence to Howard et al. [39, Lemma 3].

## Confidence sets from sequential tests

Theorem 1 in Section 2.2 assigns a composite null $H_0^m:\,P\in\mathcal P^m$ to every candidate mean $m\in[0,1]$. For each $m$, construct a nonnegative process $M_t^m$ such that $M_t^\mu$ is bounded above by a test supermartingale under every $P\in\mathcal P^\mu$. Reject $m$ when $M_t^m\ge1/\alpha$ and invert the tests:

$$
C_t=\{m\in[0,1]:M_t^m<1/\alpha\}.
$$

Ville's maximal inequality then gives the confidence-sequence guarantee. The theorem and its proof appear on PDF p. 7. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

## Principal constructions

### Predictable plug-in empirical Bernstein sequence

Theorem 2 defines the closed-form PrPl-EB confidence sequence. For a predictable $\widehat\mu_{i-1}\in[0,1]$, set

$$
v_i=4(X_i-\widehat\mu_{i-1})^2,
\qquad
\psi_E(\lambda)=\frac{-\log(1-\lambda)-\lambda}{4}.
$$

For any predictable $\lambda_i\in(0,1)$,

$$
C_t^{\mathrm{PrPl\text{-}EB}}
=
\frac{\sum_{i=1}^{t}\lambda_iX_i}{\sum_{i=1}^{t}\lambda_i}
\;\pm\;
\frac{\log(2/\alpha)+\sum_{i=1}^{t}v_i\psi_E(\lambda_i)}
{\sum_{i=1}^{t}\lambda_i}
$$

is a $(1-\alpha)$ confidence sequence, as is $\bigcap_{i\le t}C_i^{\mathrm{PrPl\text{-}EB}}$. Equation (15) supplies the recommended regularized mean, variance, and betting sequence. Remark 1 specializes the running intersection to a fixed-$n$ empirical Bernstein interval. The construction is in Section 3.2, equations (13)–(16), PDF pp. 10–11; the proof is in Appendix A.2, PDF p. 32. The reported comparison with a conjugate-mixture empirical-Bernstein sequence is an implementation experiment: the authors observed similar intervals and more than a 500-fold computation-time difference in their setup. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

### Hedged capital sequence

Theorem 3 starts from real-valued predictable sequences $(\widetilde\lambda_t^+)$ and $(\widetilde\lambda_t^-)$ that are independent of the candidate value $m$, then truncates the corresponding bets with $c\in[0,1)$. The hedged sublevel set

$$
\mathcal B_t^\pm=\{m\in[0,1]:K_t^\pm(m)<1/\alpha\}
$$

and its running intersection are $(1-\alpha)$ confidence sequences. Each $\mathcal B_t^\pm$ is an interval because $K_t^\pm$ is quasiconvex in $m$; Lemma 2 proves this property in Appendix A.5, and the interval structure permits grid search or root finding. Remark 2 gives a tighter sequence based on $M_t^\pm$. The proved interval statement applies to the $K_t^\pm$ construction. Remark 3 gives the fixed-$n$ hedged interval. See Section 4.4, PDF pp. 16–17, and Appendix A.5, PDF pp. 33–35. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

### Sampling without replacement

Theorem 4 treats a fixed population $x_1,\ldots,x_N\in[0,1]$ observed in a uniformly random without-replacement order. Its time-varying conditional mean accounts for the values already observed. The hedged without-replacement set and its running intersection form a $(1-\alpha)$ confidence sequence for the finite-population mean, and each set is an interval. Remark 4 gives the fixed-$n$ interval for $n\le N$. See Section 5.2, Theorem 4 and Remark 4, PDF pp. 20–21; the proof is in Appendix A.9, PDF p. 38. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

## Betting strategies and structural results

Validity follows from predictability; the betting rule determines width and computational cost. Section 3.3 develops predictable plug-in design principles. Appendix B studies GRAPA (Section B.2), aGRAPA (B.3), LBOW (B.4), ONS-$m$ (Algorithm 1, B.5), diversified Kelly betting (B.6), ConBo (Algorithm 2 and Corollary 1, B.7), and the sequentially rebalanced portfolio (B.8), on PDF pp. 38–45.

Section 4.2 connects capital processes with likelihood ratios. Proposition 3, PDF p. 14, gives the paper's universal product representation for test martingales and supermartingales. The stronger statement that every composite test martingale is a mixture of likelihood ratios is attributed there to Ramdas et al. [64, Proposition 4].

Proposition 6 proves a pointwise capital-factor upper envelope for the Hoeffding exponential factor. Confidence-interval dominance additionally requires the capital factor to remain nonnegative; the paper verifies this for $\lambda\in[-0.45,0.45]$ and derives the sufficient sample-size condition $n\ge40\log(2/\alpha)$. See Appendix E.1, PDF pp. 55–57. [[literature/full-text/betting-confidence-sequences_2010.09686.pdf|Complete original]]

## Scope and qualification

The with-replacement results concern one $[0,1]$-bounded process with a constant conditional mean. Applications with unbounded observations require a separate concentration model, such as the sub-Gaussian constructions summarized in [[literature/ramdas-ruf-larsson-koolen-admissible-anytime-valid_2009.03167]]. Simultaneous inference over several means requires an explicit multiplicity procedure, such as the e-value framework summarized in [[literature/wang-ramdas-fdr-e-values_2009.02824]]. Covariate shift and transport to another target population require their own assumptions and evidence.

The Appendix B strategies carry procedure-specific log-wealth, computational, empirical, or asymptotic analyses. A general minimax theorem for confidence-sequence width would require a separate result. Valid implementation chooses each $\lambda_t$ as an $\mathcal F_{t-1}$-measurable quantity before observing $X_t$.

For a time-uniform, variance-adaptive confidence sequence under the constant conditional-mean model, cite Theorem 2 and equations (13)–(15). Cite Theorem 3 when interval-valued hedged capital sets are required, and Theorem 4 for finite-population sampling without replacement. Fixed-sample uses are stated in Remarks 1, 3, and 4.
