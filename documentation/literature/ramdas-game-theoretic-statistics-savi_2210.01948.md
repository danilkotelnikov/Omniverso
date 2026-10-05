# Game-Theoretic Statistics and Safe Anytime-Valid Inference (SAVI)

**Note on identity:** arXiv 2210.01948 and DOI 10.1214/23-STS894 are the **same paper**. Both were retrieved; the published Statistical Science version (38(4):576–601, 2023) is the copy of record and is the one quoted here. This is not a second, independent source.

## SAVI framework

Verbatim abstract:

> "Safe anytime-valid inference (SAVI) provides measures of statistical evidence and certainty—**e-processes for testing and confidence sequences for estimation**—that remain valid **at all stopping times**, accommodating continuous monitoring and analysis of accumulating data and **optional stopping or continuation for any reason**. These measures crucially rely on test martingales, which are nonnegative martingales starting at one. Since a test martingale is the wealth process of a player in a betting game, SAVI centrally employs game-theoretic intuition, language and mathematics."

This Statistical Science survey provides the vocabulary and taxonomy for anytime-valid inference. Its primary contribution here is the SAVI framing, the testing-by-betting principle, Ville's inequality, and the boundary between optional continuation and retrospective strategy selection. Individual theorems summarized by the survey should retain their primary-source citations.

## The central principle (§2.2)

> "In order to test a null hypothesis **P** against an alternative **Q**, we set up a game such that (a) if the null is true, meaning P ∈ **P**, then no betting strategy can reliably make money (any gambler's wealth is a **nonnegative supermartingale**), and (b) if the null is false, meaning P ∈ **Q**, it is possible to bet smartly to make money in that game."

The wealth interpretation is spelled out: at each time $t$ one may buy, for one monetary unit, a ticket paying $S_t(X_t)$ units; the constraint $\mathbb{E}[S_t] \le 1$ under the null "simply expresses that under the null, one does not expect to get back more than one invests in this game." Skeptic's wealth after $t$ steps is $\prod_{i \le t} S_i(X_i)$, nonnegative by construction and a supermartingale under $P$. Maximizing the growth exponent corresponds to maximizing expected log-wealth, with roots in Kelly (1956) and Breiman (1961).

## Ville's inequality — the threshold rule (§2.5)

> "Ville also showed that if $M$ is a test martingale for $P$, then for any $\alpha \ge 1$, [$\mathbb{P}(\sup_t M_t \ge \alpha) \le 1/\alpha$]. Ville called this the theorem of gamblers' ruin … More recently, the theorem has become known as **Ville's inequality**."

and its composite extension: "Ville's inequality extends to statements about composite **P**: if $E$ is an e-process for **P**, then for every $\alpha \in (0,1)$, [$\mathbb{P}(\sup_t E_t \ge 1/\alpha) \le \alpha$]."

This is the inequality that converts a supermartingale into a stopping rule with a false-alarm guarantee over an **unbounded horizon**. The paper is explicit about tightness: it holds with equality for continuous-path martingales, and in discrete time "the main source of looseness is from 'overshoot'" — a discrete-path martingale is typically strictly larger than $1/\alpha$ at the first crossing time — but "In practice (which is always in discrete time), Ville's inequality is 'quite tight' and overshoot is often considered a second order effect."

Also recorded in §2.5: Ville's theorem itself, generalized to composite $\mathbf{P}$ by Ruf et al. (2022), "cannot be accomplished by a test martingale, **requiring e-processes instead**."

## Composition rules (§2.9, §2.10)

- **§2.9 Averaging e-values** — valid unconditionally.
- **§2.10 Multiplying e-values** — valid under the conditional condition on the null.

These sections support composition in a multi-stage evidence pipeline: a later stage's e-value can be merged with an earlier one under the stated averaging or conditional-multiplication rule.

## Section map for citation

| Section | Content |
|---|---|
| §2.1–2.4 | e-values, test (super)martingales, composite test (super)martingales, e-processes |
| §2.5 | Ville's theorem, Ville's inequality, overshoot |
| §2.6–2.8 | sequential tests and families, anytime-valid p-values, confidence sequences |
| §2.9–2.10 | averaging and multiplying e-values |
| §3.1–3.3 | simple/composite null and alternative; GRO/GROW/REGROW criteria |
| §5.3 | variance-adaptive estimation of bounded means (Case A) — points to [[literature/waudby-smith-ramdas-betting-bounded-means_2010.09686]] |
| §5.5 | testing exchangeability and log-concavity; conformal test martingales |
| §5.7 | sequential change detection |
| §5.8 | time-uniform CLT and **asymptotic** confidence sequences |
| §6.2 | false discovery rate — points to [[literature/wang-ramdas-fdr-e-values_2009.02824]] |
| §6.3 | false coverage rate |
| §6.4 | the inevitability of e-hacking |

## Scope and qualifications

**§6.4, "The Inevitability of e-Hacking", verbatim:**

> "Because of the interpretation in terms of betting, **peeking is legitimate when we test by e-values, but other abuses are neither legitimized nor prevented**. When statisticians commit these abuses using e-values, they have merely replaced 'p-hacking' with 'e-hacking'. A statistician is e-hacking, for example, whenever they implement **many betting strategies with given data and report only the one that yields the greatest wealth**."

and the governing rule:

> "The fundamental principle of testing by betting is that **a bet on an outcome must be made before the outcome is observed**. Optional continuation is allowed in the case of successive bets because this condition is still met for each individual bet. But claiming you would have bet in a certain way after you know the outcome is still humbug."

Anytime validity applies to the stopping time of a predictably chosen betting strategy. Selecting the largest wealth after running $k$ strategies on the same observed outcomes falls outside that guarantee. The paper proposes separation of roles and pre-registration of the betting strategy, identified with Shafer's (2021) "implied alternative", as safeguards against this form of e-hacking.

The confidence sequences discussed in §5.8 arise from a time-uniform CLT and are **asymptotic**. Finite-sample status should therefore be taken from the relevant construction rather than inferred from the survey. The survey attributes its results to primary sources: §5.3 points to arXiv:2010.09686, §6.2 to arXiv:2009.02824, §3.3 to *Safe Testing*, and the admissibility discussion to arXiv:2009.03167. §8.2 records open questions. The multiplicity treatment is concentrated in §§6.2–6.3; covariate shift and exchangeability failure require separate sources.

## Recommended citations

Use the abstract and §§2.1–2.8 for the SAVI vocabulary: e-processes, test martingales, confidence sequences, optional stopping, and optional continuation. **§2.5** gives Ville's inequality as an unbounded-horizon threshold rule and records the discrete-time overshoot qualification. **§§2.9–2.10** give the averaging and conditional-multiplication rules for e-values. **§6.4** defines the retrospective strategy-selection failure mode that must accompany any engineering claim of anytime validity.
