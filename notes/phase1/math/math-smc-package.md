# SMC and numerics: maths package (defects D1 to D6)

Worker: Sonnet 5.5, xhigh effort. Date: 2026-10-07. Scope: "SMC and numerics", six defects, plus the verdicts on Lean rows S03, S08, S14, S15, S36, S37, S40, S05.

Nothing in the repository was edited. Every proposed change is a diff in `patches/`. Every number comes from a script in `scripts/` (Python standard library only; output recorded in Appendix A). The TeX diffs were **not compiled** (no TeX here); see section 0.3.

## Status on 7 October 2026

The seven Mathematical Foundations patches (`patches/ALL-mf.diff`) were applied to the working tree with the author's approval. The six TeX patches are not applied: the author reads the Russian halves and compiles with MiKTeX first.

## 0. Summary

### 0.1 Verdicts

| ID | Verdict | Diffs | Other statements it changes |
|---|---|---|---|
| D1 | `thm:zero-variance` is false as stated and its own proof contradicts it. Correct form: twist the potentials, not only the kernels. Then weights are $w_0=Z$, $w_k=1$ and $\hat Z=Z$ for every $N$, rule and schedule. | `D1-tex-17-thm-409`, `D1-tex-17-neural-433`, `D1-tex-I-proof-201` | S37 replaced. S03 unchanged. |
| D2 | The TeX estimator is the special case "resample at every step" and also lacks the $k=0$ factor. The MF estimator (carried weights) is the right one. MF also uses one symbol for two objects. Theorem proved below. | `D2-mf-678`, `D2-tex-17-thm-176`, `D2-tex-17-fig-237` | S03 text fixed. S15: consistency claim in TeX restricted. |
| D3 | MF:696 is right. MF:1623 is wrong (and also states absolute continuity in the wrong direction). | `D3-mf-1623` | S36 true as written. |
| D4 | MF (H5) drops three things: little-o, uniformity over the weights, and the summable tail. Little-o is forced by the source's own proof. | `D4-mf-701` | S08: the Lean `GCW_H2` already matches the source. |
| D5 | The audit table is wrong for multinomial and residual: bounded $r_N$ is impossible. Rates below. The monograph also calls systematic offspring counts negatively associated, which is false. | `D5-mf-709`, `D5-tex-17-systematic-306` | S08 note on multinomial is right. |
| D6 | The right value is $3.18\times10^{-3}$ (exactly $3.1758\times10^{-3}$). The old value is the ceiling of a weaker bound. | `D6-mf-466`, `D6-mf-450` | S05 unchanged (true and sharp). |
| X1 | Found while checking S14: the bias constant printed after P2 Theorem 1 is false (exact counterexample). | `X1-mf-702` | S14 refuted as printed. |

Thirteen diffs in total (7 for MF, 6 for TeX), plus `ALL-mf.diff` (the seven MF diffs merged, for convenience).

### 0.2 Files

```
math/
  math-smc-package.md        this file
  patches/                   one diff per change; ALL-mf.diff merges the MF ones
  scripts/                   standalone Python checks; scripts/output/ holds the recorded output
  work/                      my drafts and the diff builders (not part of the deliverable)
  orig/ test/                copies of the three target files, and the copies I tested patches on
```

### 0.3 How the diffs were tested

* Each diff is made against the original file, so each applies alone. Paths are repository-relative with `a/` and `b/`. Apply from the repository root with `git apply -p1 notes/phase1/math/patches/NAME.diff`, after `git apply --check`.
* Tested on a copy of the three target files: `patch -p1 --dry-run` and `git apply --check -p1` pass for all 13 diffs and for `ALL-mf.diff`.
* The six TeX diffs and the seven MF diffs were also applied one after another on a copy. The only conflict is that `D4-mf-701` and `X1-mf-702` touch adjacent lines: apply both through `ALL-mf.diff`, or use `patch -p1 -F3`.
* Order for TeX: `D2-tex-17-thm-176` before `D1-tex-17-thm-409` (D1 uses the symbols $\beta$ and $\bar\ell$ and the label `eq:unbiased-partition-estimate` that D2 defines).
* TeX checks done (a check script, not a compiler): brace depth returns to 0 and every `\begin`/`\end` pair matches, before and after; every `\bi{..}{..}` block is well formed; my new text adds no blank line inside a `\bi` argument. The existing file has one such block (`I-transport-particle-proofs.tex` lines 132 to 136), which I left alone. **I could not compile.** New labels: `eq:twisted-potentials`, `ex:untwisted-variance`. New macros: none (only `\E`, `\Prob`, `\dd`, `\operatorname`, `\dfrac`, `\emph`, `\bar`, `\widehat`, `\widetilde`, which the file already uses or `amsmath` provides).
* The Russian halves of the TeX diffs are my translation. The author should read them.

### 0.4 What I could not settle

1. The two-state model behind finding F1 (weights 83/40, 83/42, 103/80, 103/84; $Z=269/120$; variance 0.2105) is not in the repository (`zerovar_check.py` lived in an earlier scratch folder). I tried to recover it: with $M_0$ uniform and $G_0=1$ the numbers force $h_0=(83/30,\,103/60)$ and $h_1=(4/3,\,7/5)$, but no homogeneous two-state chain with state or edge potentials and small rational data produces them. I did not reproduce the variance 0.2105. I built three models of my own instead (A, B, C below). The conclusion of F1 holds on all three.
2. Whether the repaired bias constant of `.xtalk/round2-repairs.json` (with the continuation factor $\beta$) is valid. I did not re-derive it. MF:704 says "valid ... proved rather than measured"; the vault holds one worked example, not a proof.
3. The CLT formula `eq:asymptotic-variance-decomp` (S15). I did not check it.
4. D5: the lower bound of order $\log N/\log\log N$ for residual resampling is an argument with the key inequalities, not a full proof. The statement "bounded $r_N$ is impossible" is fully proved.

## 1. D1. `thm:zero-variance`

### 1a. What is wrong

File: `pdf/pdf/source/chapters/formal/17-uot-smc.tex`, lines 409 to 425 (theorem), 426 (pointer to the proof), 429 to 437 (use of the theorem). Proof: `pdf/pdf/source/supplement/formal/I-transport-particle-proofs.tex`, lines 199 to 219.

1. The theorem says that with $\widetilde M_k=M_k^h$ the incremental weights $\widetilde G_k$ of line 168 are identically 1. By line 168, $\widetilde G_k=G_k\,\mathrm dM_k/\mathrm dM_k^h$. With $M_k^h=M_kG_kh_k/h_{k-1}$ this is
$$\widetilde G_k(x_{k-1},x_k)=\frac{h_{k-1}(x_{k-1})}{h_k(x_k)} .$$
It equals 1 only where $h_{k-1}(x_{k-1})=h_k(x_k)$.
2. The proof in the supplement computes exactly this ratio (line 204, last equality), then writes "every particle receives identical normalized weight" and "$\hat Z=Z_K$ deterministically". That holds for the product along a path, not for the factors that resampling uses.
3. The estimator of line 183 is $\prod_{k=1}^K$ of unweighted means. It has no $k=0$ factor, although $\gamma_K$ contains $G_0$ and the theorem twists the initial law. Even with correct twisted weights this product equals 1, not $Z_K$ (script, rows "unweighted, k=1..K": 1.000000).
4. The theorem claims $\operatorname{Var}=0$ "for all $N\ge1$" with no condition on resampling.

### 1b. The correct statement

Setting of the file: $G_0,G_k>0$ bounded by $C_G$. Put $h_K\equiv1$ and $h_{k-1}(x)=\int M_k(x,\mathrm dy)G_k(x,y)h_k(y)$ (the Bellman form of line 385; it fixes a version of the conditional expectation). Then $0<h_k\le C_G^{K-k}$ and $Z_K=\int M_0G_0h_0$.

**Twisted potentials.** $G_0^h=G_0h_0$ and $G_k^h(x_{k-1},x_k)=G_k(x_{k-1},x_k)\,h_k(x_k)/h_{k-1}(x_{k-1})$.

**Theorem (corrected).**
(i) $G_0^h\prod_{k\ge1}G_k^h=G_0\prod_{k\ge1}G_k$ pointwise, so the path measure $\gamma_K$ and $Z_K$ are unchanged.
(ii) $M_k^h$ is a Markov kernel and $\widetilde M_0=M_0G_0h_0/Z_K$ is a probability law. The path law of $(\widetilde M_0,M_k^h)$ is $\eta_K=\gamma_K/Z_K$.
(iii) For the sampler with initial law $\widetilde M_0$, kernels $M_k^h$ and potentials $G^h$, the incremental weights are $w_0\equiv Z_K$ and $w_k\equiv1$.
(iv) Hence for every $N\ge1$, every resampling rule (any law, mean-unbiased or not), and every schedule (none, every step, adaptive), $\hat Z_K^N=Z_K$ on every realization. Both the carried-weight estimator and the unweighted product over $k=0..K$ give $Z_K$. So $\operatorname{Var}(\hat Z_K^N)=0$.
(v) The zero variance is a statement about $\hat Z$ only. Without resampling the particles are an i.i.d. sample from $\eta_K$, and $\eta_K^N(\varphi)$ has variance $\operatorname{Var}_{\eta_K}(\varphi)/N$.

**With the untwisted weights of the file** ($\widetilde G_k=h_{k-1}/h_k$, initial weight $G_0\,\mathrm dM_0/\mathrm d\widetilde M_0=Z_K/h_0$):

| | resample at every step | no resampling |
|---|---|---|
| carried-weight estimator | unbiased, **variance > 0** for $N\ge2$ in general | $=Z_K$, variance 0 (all cumulative weights equal $Z_K$) |
| unweighted product of means | same as carried | biased, variance > 0 |

If $\hat h\ne h$ is used (the neural twist of line 431), the same theorem (i), (ii) holds with $\hat h$ in place of $h$ as long as $\hat h_K\equiv1$, $\hat h>0$, and the initial weight is $G_0\hat h_0\,\mathrm dM_0/\mathrm d\widetilde M_0$. Then $\hat Z$ stays unbiased. The weights equal 1 only if $\hat h=h$. If $\hat h_K\ne1$, the sampler targets $\gamma_K\hat h_K$ and $\hat Z$ is no longer an estimate of $Z_K$.

### 1c. Proof

*Step 1 (finite and positive).* By backward induction, $h_k\in(0,C_G^{K-k}]$: the integrand $G_kh_k$ is strictly positive and bounded, and $M_k(x,\cdot)$ is a probability measure, so its integral is positive.

*Step 2 (normalisation).* $\int M_k(x,\mathrm dy)G_k(x,y)h_k(y)=h_{k-1}(x)$ is the recursion, so $M_k^h(x,\cdot)$ has mass 1. Integrating $\gamma_K$ over $x_K,\dots,x_1$ in turn (Tonelli) gives $Z_K=\int M_0G_0h_0$, so $\widetilde M_0$ has mass 1.

*Step 3 (path law).* $\widetilde M_0(\mathrm dx_0)\prod_kM_k^h=\frac{M_0G_0h_0}{Z_K}\prod_k\frac{M_kG_kh_k}{h_{k-1}}=\frac{M_0G_0\prod_kM_kG_k\;h_K}{Z_K}=\gamma_K/Z_K$. The $h_k$ telescope and $h_K=1$.

*Step 4 (Radon-Nikodym).* $M_k^h(x,\mathrm dy)$ has density $G_kh_k/h_{k-1}>0$ with respect to $M_k(x,\mathrm dy)$, so the two are mutually absolutely continuous and $\mathrm dM_k/\mathrm dM_k^h=h_{k-1}/(G_kh_k)$. Likewise $\mathrm dM_0/\mathrm d\widetilde M_0=Z_K/(G_0h_0)$.

*Step 5 (weights).* $w_0=G_0^h\,\mathrm dM_0/\mathrm d\widetilde M_0=G_0h_0\cdot Z_K/(G_0h_0)=Z_K$ and $w_k=\frac{G_kh_k}{h_{k-1}}\cdot\frac{h_{k-1}}{G_kh_k}=1$.

*Step 6 (estimator).* The carried weights $\beta$ sum to 1 at every step, whatever happened before. So $\bar\ell_0=N^{-1}\sum_iw_0^i=Z_K$ and $\bar\ell_k=\sum_i\beta^i_{k-1}w_k^i=1$. The product is $Z_K$ on every realization. The unweighted mean of $w_k^i\equiv1$ is also 1. $\square$

*Untwisted weights.* $\widetilde G_k=G_k\,\mathrm dM_k/\mathrm dM_k^h=h_{k-1}/h_k$ and $G_0\,\mathrm dM_0/\mathrm d\widetilde M_0=Z_K/h_0$. The product along a path is $\frac{Z_K}{h_0(x_0)}\prod_k\frac{h_{k-1}(x_{k-1})}{h_k(x_k)}=Z_K/h_K(x_K)=Z_K$. With no resampling all cumulative weights equal $Z_K$, so the carried-weight estimator is $Z_K$ (script: Var = 0). With resampling, the factors $h_{k-1}/h_k$ are random and the product of per-step means varies.

### 1d. Exact checks (script `scripts/d1_zero_variance.py`, rational arithmetic)

Three models, all built by me.

* **Model C** (by hand, $K=1$): states $a,b$; $M_0$ uniform; $G_0=1$; $M_1=\mathrm{id}$; $G_1(x,y)=g(x)$, $g=(1,3)$. Then $h_0=(1,3)$, $Z=2$, $\widetilde M_0=(1/4,3/4)$. Untwisted weights: $w_0=(2,2/3)$, $\widetilde G_1=(1,3)$, product 2 on both paths. With $N=2$ and resampling before step 1, $\hat Z\in\{4/3,\,2,\,8/3,\,4\}$ with probabilities $27/128,\,5/8,\,9/64,\,3/128$. So $E\hat Z=2$, $E\hat Z^2=17/4$, $\operatorname{Var}=1/4$. With twisted weights ($w_0=2$, $w_1=1$): $\hat Z=2$ always. This is the example added to the TeX proof.
* **Model A**: two states, $K=2$, $Z=55/32$, $h_0=(93/64,127/64)$, $h_1=(19/8,9/8)$.
* **Model B**: three states, $K=3$, non-trivial $G_0$, time-varying kernels, $Z=2339/384$.

| Model, $N$ | weights | schedule | estimator | $E$ | Var |
|---|---|---|---|---|---|
| A, 2 | twisted | every step or none | carried, or unweighted $k=0..K$ | $55/32$ | 0 |
| A, 2 | untwisted | every step | carried | $55/32$ | $6707393/64503808=0.103984$ |
| A, 2 | untwisted | none | carried (= mean cumulative weight) | $55/32$ | 0 |
| A, 2 | untwisted | none | unweighted product, $k=0..K$ | $1.879838$ (bias $+0.161$) | $0.029067$ |
| A, 3 | untwisted | every step | carried | $55/32$ | $6950593/72566784=0.095782$ |
| B, 2 | twisted | every step or none | carried | $2339/384$ | 0 |
| B, 2 | untwisted | every step | carried | $2339/384$ | $2479573/146571264=0.016917$ |
| B, 2 | untwisted | none | carried | $2339/384$ | 0 |
| A and B | twisted | every step | unweighted $k=1..K$ (the file's formula) | $1$ (not $Z$) | 0 |

In every twisted row of the script output (Model A with $N=1,2,3$, Model B with $N=2$, both schedules) $\hat Z=Z$ exactly. Without resampling the twisted particles give $E\hat\eta(\varphi)=\eta(\varphi)$ and $\operatorname{Var}=\operatorname{Var}_\eta(\varphi)/N$ exactly (Model A, $\varphi(x)=x$: $546/3025$, $273/3025$, $182/3025$ for $N=1,2,3$).

### 1e. Dependent statements

| Row | Verdict |
|---|---|
| S37 | Replaced by the corrected theorem. The finite-state statement for Lean is in section 8. F = 4 stays plausible. |
| S03 | Not affected. The corrected theorem uses S03 only through $\bar\ell_k=\sum_i\beta_{k-1}^iw_k^i$. |

### 1f. Proposed changes

| Item | Component | File and lines | Diff |
|---|---|---|---|
| D1-1 | Monograph, chapter 17, theorem and remark | `pdf/pdf/source/chapters/formal/17-uot-smc.tex` 409 to 426 | `patches/D1-tex-17-thm-409.diff` |
| D1-2 | Monograph, chapter 17, neural twist sentence (EN line 433, RU line 437) | same file | `patches/D1-tex-17-neural-433.diff` |
| D1-3 | Monograph, supplement I, proof plus Example `ex:untwisted-variance` | `pdf/pdf/source/supplement/formal/I-transport-particle-proofs.tex` 201 to 219 | `patches/D1-tex-I-proof-201.diff` |

MF has no zero-variance statement, so there is no MF change for D1. The exact old and new text of every item is in Appendix B (it is the diff). Why: D1-1 replaces a false statement by the corrected theorem and says what the untwisted weights do. D1-2 stops the text from claiming that the untwisted weights give the variance reduction. D1-3 replaces a proof that computes $h_{k-1}/h_k$ and then treats it as 1.

## 2. D2. The estimator: TeX versus MF

### 2a. What is wrong

* TeX `17-uot-smc.tex:183`: $\hat Z_K^N=\prod_{k=1}^K\big(N^{-1}\sum_iw_k^i\big)$. The symbol $w_k^i$ is not defined in the theorem. The figure (line 233) says $w_k^i=\widetilde G_k$, the incremental weight. Lines 177 and 185 to 187 claim strict unbiasedness for all $N\ge1$ under "conditionally unbiased resampling".
* The figure (lines 217 to 246) has a "No (held)" branch that skips resampling, and the accumulator box (line 238) multiplies by the unweighted mean $\bar w_k$. With a held step the product of unweighted means is biased (section 2c).
* The product starts at $k=1$. The path measure of line 150 has $G_0$. With $G_0\ne1$ or an initial proposal $\ne M_0$ the product is biased even when every step resamples (script part 4: $E=2.688$ against $Z=3.047$).
* The supplement (`C-particles-transport.tex:3`, Theorem `thm:smc`) states the right estimator ($\hat Z_j$ with carried weights $\beta$). Chapter 17 and the supplement disagree.
* The theorem also asserts consistency under "conditionally unbiased resampling" only. That is false: see 2c, item 5 and S15.
* MF `:676` and `:681` write the increment with "$\bar w_{j-1}^{(k)}$", the normalised weights of the cloud before resampling. After a resampling step the particles carry $1/N_{\mathrm p}$, not $\bar w_{j-1}^{(k)}$. MF `:678` says "those weights are uniform", which is true only for the carried weights. One symbol is used for two objects (this is the conflict noted in the Lean file at S03).
* MF `:678` says the unweighted mean "is biased low". The sign depends on the model (2c, item 2).

### 2b. Correct statement (the estimator the project uses)

Setting. State space $\mathcal X$. $M_0$ probability, $M_k$ Markov kernels, $G_0\ge0$, $G_k\ge0$ measurable. $\gamma_k(\mathrm dx_{0:k})=M_0G_0\prod_{j\le k}M_jG_j$, $Z_k=\gamma_k(1)$. Proposals $\widetilde M_0$, $\widetilde M_k$ with jointly measurable densities $\omega_0=\mathrm d(M_0G_0)/\mathrm d\widetilde M_0$ and $\omega_k(x,y)$ with $M_k(x,\mathrm dy)G_k(x,y)=\omega_k(x,y)\widetilde M_k(x,\mathrm dy)$ (this is (H1), written so that it also covers $G_k=0$). MF has $G_0\equiv1$ and $\widetilde M_0=M_0$.

Algorithm (MF section 9). Initial particles $X_0^i\sim\widetilde M_0$ i.i.d., $\beta_{-1}^i=1/N$. For $k=0$ and for each $k\ge1$:
1. ($k\ge1$) A decision $B_k\in\{0,1\}$, measurable with respect to everything produced up to step $k-1$. If $B_k=1$, draw ancestors $A_1..A_N$ with offspring counts $N^i=\#\{l:A_l=i\}$ and $\mathbb E[N^i\mid\mathcal F_{k-1}]=N\bar W_{k-1}^i$. Set $\beta_{k-1}^l=1/N$. If $B_k=0$, $A_l=l$ and $\beta_{k-1}^l=\bar W_{k-1}^l$.
2. For $k=0$: $X_0^l\sim\widetilde M_0$ i.i.d. and $w_0^l=\omega_0(X_0^l)$. For $k\ge1$: draw $X_k^l\sim\widetilde M_k(X_{k-1}^{A_l},\cdot)$ independently given the past and $A$, and put $w_k^l=\omega_k(X_{k-1}^{A_l},X_k^l)$.
3. $\bar\ell_k=\sum_l\beta_{k-1}^lw_k^l$. $\bar W_k^l=\beta_{k-1}^lw_k^l/\bar\ell_k$. $\hat Z_k=\prod_{j\le k}\bar\ell_j$.

Define $\hat\gamma_k(\varphi)=\hat Z_k\sum_l\bar W_k^l\varphi(X_{0:k}^l)$. (If $\bar\ell_k=0$, set $\hat Z_k=0$.)

**Theorem.** For every $N\ge1$, every such schedule, every offspring law with the mean property, and every measurable $\varphi\ge0$ on $\mathcal X^{K+1}$,
$$\mathbb E[\hat\gamma_K(\varphi)]=\gamma_K(\varphi),\qquad\text{in particular}\qquad\mathbb E[\hat Z_K]=Z_K .$$
For bounded signed $\varphi$ the same holds if $Z_K<\infty$.

Hypotheses used: (H1) (domination), (H3) (mean-unbiased offspring, conditional on the past), $F_{k-1}$-measurable decisions. Not used: bounded weights (H2), negative association (H4), (H5), $N\ge2$.

**Special cases.**
* $B_k=1$ for all $k\ge1$: $\beta_{k-1}^l=1/N$ and $\hat Z_K=\prod_{k=0}^K N^{-1}\sum_lw_k^l$. This is the TeX product, with the missing $k=0$ factor added. So "resample at every step" is the one case where the TeX formula is right.
* $B_k=0$ for all $k$: $\hat Z_K=N^{-1}\sum_l\prod_{k=0}^Kw_k^l$, the mean of the cumulative weights.
* If $w_k^l$ is read as the cumulative weight $\prod_{j\le k}\omega_j$, the product of means is wrong already for constant weights $\omega_j\equiv c$: it gives $c^{K(K+1)/2}$ instead of $c^K$. The only reading that works for held steps is the carried-weight one.

### 2c. Proof and computations

*Proof.* Let $Q_k\varphi(x_{0:k-1})=\int M_k(x_{k-1},\mathrm dy)G_k(x_{k-1},y)\varphi(x_{0:k-1},y)$ for $\varphi\ge0$ on $\mathcal X^{k+1}$. Write $P^l_{k-1}=X^l_{0:k-1}$.

Step 0. $\mathbb E\hat\gamma_0(\varphi)=\mathbb E\,N^{-1}\sum_l\omega_0(X_0^l)\varphi(X_0^l)=\int\widetilde M_0\,\omega_0\,\varphi=\int M_0G_0\varphi=\gamma_0(\varphi)$.

Step $k\ge1$. By definition of $\bar W$ and $\bar\ell$, $\hat\gamma_k(\varphi)=\hat Z_{k-1}\sum_l\beta_{k-1}^lw_k^l\varphi(P_{k-1}^{A_l},X_k^l)$. Condition on $\mathcal F_{k-1}$ and $A$. The $X_k^l$ are independent with laws $\widetilde M_k(X_{k-1}^{A_l},\cdot)$, and $\int\widetilde M_k(x,\mathrm dy)\omega_k(x,y)\varphi(p,y)=\int M_k(x,\mathrm dy)G_k(x,y)\varphi(p,y)$. So
$$\mathbb E[\hat\gamma_k(\varphi)\mid\mathcal F_{k-1},A]=\hat Z_{k-1}\sum_l\beta_{k-1}^l\,Q_k\varphi(P_{k-1}^{A_l}).$$
If $B_k=0$ this is $\hat Z_{k-1}\sum_i\bar W_{k-1}^iQ_k\varphi(P^i_{k-1})$. If $B_k=1$, it is $\hat Z_{k-1}N^{-1}\sum_iN^iQ_k\varphi(P^i_{k-1})$, and $\mathbb E[N^i\mid\mathcal F_{k-1}]=N\bar W^i_{k-1}$ gives the same. In both cases $\mathbb E[\hat\gamma_k(\varphi)\mid\mathcal F_{k-1}]=\hat\gamma_{k-1}(Q_k\varphi)$. Taking expectations and using the induction hypothesis for $Q_k\varphi\ge0$: $\mathbb E\hat\gamma_k(\varphi)=\gamma_{k-1}(Q_k\varphi)=\gamma_k(\varphi)$. Tonelli covers the exchange of sums and integrals (all terms are $\ge0$). $\varphi=1$ gives $\mathbb E\hat Z_K=Z_K$. $\square$

*Exact checks* (`scripts/d2_unbiasedness.py`).

1. The MF example ($p_0$ uniform on $\{0,1\}$, identity kernel, $\Psi_1=\Psi_2=(1,2)$, $N_{\mathrm p}=2$, no resampling). Clouds $(0,0)$, mixed, $(1,1)$ with probabilities $1/4,1/2,1/4$. Unweighted products $1,\ 9/4,\ 4$, so $E=19/8=2.375$. Carried-weight estimates $1,\ 5/2,\ 4$, so $E=5/2=Z$. **MF's 2.375 against 2.5 is correct.**
2. Closed form. With identity kernels and no resampling, $E[\text{unweighted}]=\frac1N E[\Psi_1\Psi_2]+(1-\frac1N)E\Psi_1E\Psi_2$, so the bias is $-(1-\frac1N)\operatorname{Cov}(\Psi_1,\Psi_2)$. For $\Psi_1=\Psi_2=(1,2)$: $-0.125,-0.167,-0.1875$ at $N=2,3,4$ (low). For $\Psi_1=(1,2)$, $\Psi_2=(2,1)$: $Z=2$, $E=17/8$ at $N=2$ (**high**). MF's "biased low" is not general.
3. Regression of the theorem. 225 configurations on random rational models (2 to 3 states, 2 to 3 steps, $N=2,3$, random proposals different from the kernels and random potentials): resamplers multinomial, systematic, stratified, residual, collapse; schedules always, never, pattern 1,0, pattern 0,1, ESS $<0.9N$. In all 225, $E\hat Z=Z$ and $E\hat\gamma(\varphi)=\gamma(\varphi)$ **exactly** (equality of fractions). The unweighted product is exact when every step resamples (all checked) and biased in all 36 runs under the other four schedules. Negative control: a resampler that sends all offspring to the heaviest particle (not mean-unbiased) gives $E\hat Z=4.581$ against $Z=4.969$.
4. Missing $k=0$ factor: with $G_0=(1/2,3)$ and every step resampling, the product $k=0..K$ has $E=3.046875=Z$ and the file's product $k=1..K$ has $E=2.688$.
5. Collapse resampler (all $N$ offspring to one ancestor drawn from the weights). It is mean-unbiased. On $x_0\sim$ Bernoulli$(1/2)$, identity kernel, $\Psi_1=1$, $\Psi_2=(1/3,1)$: $E\hat Z=2/3=Z$ for $N=2,3,4,6$, but $E\hat\eta(\mathrm{id})=1/2$ against $3/4$ for every $N$. So the consistency claim of the TeX theorem needs more than conditional unbiasedness.

### 2d. Dependent statements

| Row | Verdict |
|---|---|
| S03 | True as MF states it. (H2) is not needed. Triggers that depend on the whole past are covered (they are $\mathcal F_{k-1}$-measurable); the Lean note calls them an extension only for the formalisation. The finite-state statement is in section 8. |
| S15 | The consistency half of `thm:smc-consistency-formal` is false under its hypotheses (collapse resampler, item 5). It is expected to hold for multinomial, residual and stratified resampling at every step on a cubifiable subset of $\mathbb R^d$: GCW 2019 prove that these schemes are consistent, and the induction in the supplement sketch then carries the limit through the mutation step. I did not read the SMC section of that paper. The CLT half is not checked. S15 stays research-grade for Lean. |

### 2e. Proposed changes

| Item | Component | File and lines | Diff |
|---|---|---|---|
| D2-1 | MF section 9: carried weights ($\beta$), "biased" instead of "biased low", sign formula, Theorem 1 text | `documentation/Engine/00 Mathematical Foundations.md` 676, 678, 681 | `patches/D2-mf-678.diff` |
| D2-2 | Monograph, chapter 17: theorem `thm:smc-consistency-formal` and its pointer | `.../17-uot-smc.tex` 176 to 201 | `patches/D2-tex-17-thm-176.diff` |
| D2-3 | Monograph, chapter 17: accumulator box in the figure | `.../17-uot-smc.tex` 238 to 239 | `patches/D2-tex-17-fig-237.diff` |

Why: D2-1 removes the double use of $\bar w_{j-1}$ and the claim that the bias is always low. D2-2 puts the carried-weight estimator, the $k=0$ factor, the schedule hypothesis and the true consistency hypothesis into the theorem, and points to the supplement theorem that already states this. D2-3 makes the figure agree with the theorem for held steps.

## 3. D3. $\log\hat Z$

### 3a. What is wrong

* MF `:696` is right: $\hat Z$ is unbiased, $\log\hat Z$ is biased low.
* MF `:1623` ends with "This licenses the log-weight normaliser field of the run record as an unbiased estimate of $\log Z_M$." That is false, and it contradicts `:696`.
* The same line says the proposal must be "absolutely continuous with the base kernel". The direction is reversed: the base kernel must be absolutely continuous with respect to the proposal ($\mathsf K_j\ll\mathsf R_j$), as MF section 9 (`:636-640`), Overview section 6.6 and Error management/03 section 7.2 state.

### 3b. Correct statement and proof

Let $\hat Z\ge0$ with $E\hat Z=Z\in(0,\infty)$. Then $E\log\hat Z\le\log Z$, and equality holds only if $\hat Z$ is almost surely constant.

*Proof.* $\log$ is strictly concave on $(0,\infty)$. Jensen: $E\log\hat Z\le\log E\hat Z$, strictly unless $\hat Z$ is a.s. constant. If $P(\hat Z=0)>0$ then $E\log\hat Z=-\infty$ and the inequality holds trivially. $\square$

Remark (true and cheap). Markov's inequality gives $P(\hat Z\ge Z/\delta)\le\delta$. So $\log\hat Z-\log(1/\delta)\le\log Z$ with probability at least $1-\delta$. MF `:696` says a lower bound needs a concentration statement; Markov already gives a weak one at a cost of $\log(1/\delta)$ nats (3.0 nats for $\delta=0.05$). I propose no change for this remark.

### 3c. Worked exact examples (`scripts/d3_jensen_log_z.py`)

* MF example, $\hat Z\in\{1/3,1\}$ with probability 1/2: $E\hat Z=2/3$, $E\log\hat Z=-0.5493061443$, $\log E\hat Z=-0.4054651081$, bias $-0.1438410362=\tfrac12\log\tfrac34$. All three numbers in MF `:696` are correct.
* Table `tab:particle-bias` in supplement C, recomputed from exact binomial sums for $n=1,2,4,8,16,32,64$: all 14 printed values agree to 6 decimals, and agree with `figures/data/particles.csv` to $10^{-12}$. $E\hat Z=2$ exactly in every row.
* A real SMC estimator (model A chain, bootstrap proposals, resampling at every step): $E\hat Z=55/32$, $\log Z=0.541597$, and $E\log\hat Z=0.2027,\ 0.3280,\ 0.3898$ for $N=1,2,3$. The log bias is $-0.339,\ -0.214,\ -0.152$.

### 3d. Places

| Place | Status |
|---|---|
| MF `:696` | correct, no change |
| MF `:1623` | wrong; change proposed (one sentence for the log claim, one clause for the direction) |
| MF `:736` | says "log-weight normaliser"; `:696` calls the field `log_normalizer_estimate`. Wording only; I propose nothing. |
| supplement C `:28`, `tab:particle-bias` | correct |
| `tab:particle-diagnostics` (17-uot-smc.tex:374) | uses $\sigma(\log\hat Z)$ across replicates; correct as a spread, makes no unbiasedness claim |

### 3e. Dependent statements

S36: true as written (worked example and table verified). No other row changes.

### 3f. Proposed change

| Item | Component | File and line | Diff |
|---|---|---|---|
| D3-1 | MF section 17.1, bullet "SMC unnormalised unbiasedness" | `documentation/Engine/00 Mathematical Foundations.md` 1623 | `patches/D3-mf-1623.diff` |

New sentence for the log claim: "This licenses $\exp$ of the run-record field `log_normalizer_estimate` as an unbiased estimate of $Z_M$. The field itself is biased low as an estimate of $\log Z_M$ (section 9, Jensen)." Why: it removes the contradiction with `:696` and the reversed direction.

## 4. D4. (H5) against the source

### 4a. Source

Gerber M, Chopin N, Whiteley N. Negative association, ordering and convergence of resampling methods. Ann Statist 2019;47(4):2236-2260. doi 10.1214/18-AOS1746. arXiv:1707.01845, https://arxiv.org/abs/1707.01845 .

I could read the paper through the alphaXiv text extraction of https://arxiv.org/abs/1707.01845 (12,001 lines). I read Theorem 1, Sections 2 and 3.1 to 3.4, and the supplement proofs S3.1 (Theorem 1), S3.3 (Corollary 1) and S3.4 (Corollary 2). I did not read the rest. ar5iv is blocked by the egress proxy, so I could not see the TeX source that the Lean file cites.

Exact text of Theorem 1 as extracted (spacing tidied):

> **Theorem 1.** Let $\mathcal X$ be a cubifiable set and $\rho$ be an unbiased resampling scheme such that the following conditions hold:
> (H1) For any $N\ge1$ and $z\in\mathcal Z_N$, the random variables $(\#_n(U,z))_{n=1}^N$ are negatively associated;
> (H2) There exists a sequence $(r_N)_{N\ge1}$ of non-negative real numbers such that $r_N=O(N/\log N)$ and, for $N$ large enough,
> $\sup_{z\in\mathcal Z_N}\sum_{n=1}^N\mathbb E[(\Delta_n^{\rho,z})^2]\le r_NN$, $\quad\sum_{N=1}^\infty\sup_{z\in\mathcal Z_N}\mathbb P\big(\max_{n\in1:N}|\Delta_n^{\rho,z}|>r_N\big)<+\infty$.
> Then $\rho$ is $\tilde{\mathcal P}_b(\mathcal X)$-consistent.

with $\Delta_n^{\rho,z}=\#_n(U,z)-Nw_n$ (the paper's equation (2)). The paper adds: "(H1) must hold for all $z$, and (H2) is uniform in $z$, and hence all permutations of the input particles."

### 4b. The three differences

| Part | Source | MF `:701` |
|---|---|---|
| Rate | $r_N$ of order below $N/\log N$ (see 4c) | "$O(N_{\mathrm p}/\log N_{\mathrm p})$" |
| Uniformity | $\sup_{z\in\mathcal Z_N}$ in both parts | no supremum over the weights |
| Tail | $\sum_N\sup_z\mathbb P(\max_n\lvert\Delta_n\rvert>r_N)<\infty$ | missing |
| Second moment | $\sum_n\mathbb E\Delta_n^2\le r_NN$ for $N$ large | stated, but with $r_N=O(N/\log N)$ it is almost vacuous |

### 4c. Big-O or little-o

The text extraction prints the symbol as "O" in Theorem 1 and in the proofs. A plain-text extraction cannot show whether the glyph is a script o. The vault's finding F4 read the TeX source (ar5iv) as `\scriptscriptstyle\mathcal{O}`, which is little-o. I could not check that. **The proof of Theorem 1 settles it.** On page S9 of the supplement the proof says: "Since $r_N=O(N/\log N)$, we have $\sum_{N=1}^\infty\beta^{N/r_N}<+\infty$ for any $\beta\in(0,1)$; take e.g. $\beta=(1/4)^{t/12}$ and $\beta=\exp(-t^2/8)$", for every $t>0$. If only $r_N\le CN/\log N$, then $\beta^{N/r_N}\le N^{-\ln(1/\beta)/C}$, which is summable only if $\ln(1/\beta)>C$. For $r_N=CN/\log N$ the series diverges when $\ln(1/\beta)\le C$. Since $t$ is arbitrary, $\beta\to1$, and the step needs $r_N\log N/N\to0$. So the theorem needs little-o. (Script, part 5.) The paper's own choice for multinomial resampling, $r_N=\max(\sqrt{3N\log N/2},1)$, is little-o.

### 4d. Corrected (H5)

> **(H5)** offspring deviations $\Delta_i=N_i-N_{\mathrm p}\bar w^{(i)}$ satisfy, for all large $N_{\mathrm p}$ and uniformly over all normalised weight vectors $\bar w$ (hence for every ordering of the particles), $\sup_{\bar w}\sum_i\mathbb E[\Delta_i^2]\le r_{N_{\mathrm p}}N_{\mathrm p}$ and $\sum_{N_{\mathrm p}}\sup_{\bar w}\mathbb P[\max_i|\Delta_i|>r_{N_{\mathrm p}}]<\infty$, for some sequence $r_{N_{\mathrm p}}=o(N_{\mathrm p}/\log N_{\mathrm p})$ (little-o), in the sense of Gerber-Chopin-Whiteley 2019 [19] Theorem 1 (H2).

### 4e. Dependent statements

S08: the Lean `GCW_H2` in `notes/lean-formalization.md` already has little-o, "for all $z$ in the simplex" and the summable supremum. It matches the source. Its three companion facts are true: the collapse resampler fails (H2) (second moments $N(N-1)$ force $r_N\ge N-1$); systematic has $|\Delta_n|\le1$ (checked exactly); the $N=4$, $z=(1,1,1,5)/8$ computation gives $1/2$ against $1/4$ (checked exactly). Its remark "multinomial satisfies (H2) with $r_N$ growing" is right (D5).

### 4f. Proposed change

| Item | Component | File and line | Diff |
|---|---|---|---|
| D4-1 | MF section 9, warning box, hypothesis (H5) | `documentation/Engine/00 Mathematical Foundations.md` 701 | `patches/D4-mf-701.diff` |

## 5. D5. Rates $r_N$ of the four schemes

### 5a. What is wrong

MF `:709`: "multinomial, residual and stratified resamplers satisfy (H4) with $r_{N_{\mathrm p}}=O(1)$". The table in `.xtalk/proof-p2.md` has the same rates, under the heading (H5). Faults:
* A bounded rate is impossible for multinomial and residual (5c). This is the defect F5.
* $r_N$ belongs to (H5), not (H4) (MF only; the vault table has the right heading).
* The negative-association statements for the three schemes are Corollaries 1 and 2 of the paper. I propose citing those instead of "Theorems 1-3".
* The check script that reproduces the systematic example is `.xtalk/regression-p2res-systematic.py`; `verify-p2.py` does not. MF also cites "Theorem 2", which MF does not contain (it is in `.xtalk/proof-p2.md`).

Where the slip comes from: the **second-moment half** of (H5) does hold with $r_N=1$ for all four schemes. The **tail half** is what forces growth.

### 5b. Correct rates

$r_N$ is the sequence in (H5). "Order needed" is the order that the summable-tail condition requires, worst case over the weights $\bar w$.

| Scheme | (H4) negative association | Second moment | Largest deviation | Order of $r_N$ needed |
|---|---|---|---|---|
| Multinomial | yes (Joag-Dev and Proschan) | $\sum\mathbb E\Delta^2=N(1-\sum\bar w^2)\le N$ | unbounded: about $\log N/\log\log N$ at equal weights, about $\sqrt N$ with two heavy particles | $\Theta(\sqrt{N\log N})$ (from the summable tail) |
| Residual | yes (GCW "similar reasons") | $\le R\le N$ | $\Delta_n=R_n-f_n$, $R_n\sim\mathrm{Bin}(R,f_n/R)$; unbounded | $\Theta(\log N/\log\log N)$ |
| Stratified | yes (Dubhashi and Ranjan) | $\le N$ | $\lvert\Delta\rvert<2$ | bounded; $r_N=2$ works (GCW use 4) |
| Systematic | **no** | $\le N/4$ | $\lvert\Delta\rvert<1$ | bounded; $r_N=1$ works, but (H4) fails |

All four rates are $o(N/\log N)$, so all four satisfy (H5). Only the first three satisfy (H4).

### 5c. Arguments

*Multinomial, no bounded $r_N$ (equal weights).* $N_n\sim\mathrm{Bin}(N,1/N)$ and the counts are negatively associated. Fix $r$ and $m=\lfloor r\rfloor+2$. Let $S=\#\{n:N_n\ge m\}$. Then $\mathbb ES=N\,\mathbb P(\mathrm{Bin}(N,1/N)\ge m)\to\infty$ (the limit of the probability is $\mathbb P(\mathrm{Poisson}(1)\ge m)>0$). The indicators $1\{N_n\ge m\}$ are nondecreasing functions of distinct coordinates, so they are negatively associated and $\operatorname{Var}S\le\mathbb ES$. By Chebyshev, $\mathbb P(S=0)\le1/\mathbb ES\to0$. So $\mathbb P(\max_n|\Delta_n|>r)\to1$ for every fixed $r$, and $\sum_N\sup_z\mathbb P(\cdots)=\infty$ for every bounded $r_N$. Exact values (`scripts/d4_d5_resampling_rates.py`, part 2): $\mathbb P(\max|\Delta|>r)$ at $N=10,30,100,300,1000$:

| $r$ | 10 | 30 | 100 | 300 | 1000 |
|---|---|---|---|---|---|
| 1 | 0.6042 | 0.9629 | 1.0000 | 1.0000 | 1.0000 |
| 2 | 0.1270 | 0.4305 | 0.8738 | 0.9983 | 1.0000 |
| 3 | 0.0163 | 0.0858 | 0.2984 | 0.6713 | 0.9769 |
| 4 | 0.0015 | 0.0122 | 0.0524 | 0.1593 | 0.4473 |
| 5 | 0.0001 | 0.0014 | 0.0071 | 0.0235 | 0.0788 |

Each row increases with $N$.

*Residual, no bounded $r_N$.* Take $N$ odd, $N-1$ particles with $Nz_n=1/2$ and one with $Nz=(N+1)/2$. The floors are $0$ and $(N+1)/2$. The residual count is $R=(N-1)/2$, spread uniformly over $N-1$ cells, so $\Delta_n=R_n-1/2$ and the problem is balls in bins with half as many balls as bins. The same second-moment argument gives $\mathbb P(\max|\Delta|>r)\to1$ for every fixed $r$ (table in the script output, part 3: $r=2$ gives $0.0856,0.3375,0.7880,0.9918,1.0000$ at $N=11,31,101,301,1001$). The growth rate: $\mathbb ES\approx N/(2^mm!)\to\infty$ for $m\le(1-\varepsilon)\log N/\log\log N$, so $r_N$ must exceed that. This lower bound is an argument, not a full proof.

*Residual, sufficient.* $R_n\sim\mathrm{Bin}(R,\rho_n)$ with $R\rho_n=f_n<1$. $\mathbb P(R_n\ge m)\le\binom Rm\rho_n^m\le f_n^m/m!\le1/m!$ (verified exactly on 40 random cases). Since $f_n<1$ the lower deviation is below 1. So for $r\ge1$, $\mathbb P(\max_n|\Delta_n|>r)\le N/m!$ with $m=\lfloor r\rfloor+1$. Choosing $r_N$ with $r_N!\ge N^3$ makes the series converge: $r_N\approx3\log N/\log\log N$ (27 at $N=10^9$).

*Multinomial, sufficient (any weights).* $\Delta_n=\sum_{i=1}^N(B_n^i-\bar w_n)$ with i.i.d. Bernoulli. Hoeffding: $\mathbb P(|\Delta_n|>r)\le2e^{-2r^2/N}$. Union over $n$: $\mathbb P(\max_n|\Delta_n|>r)\le2Ne^{-2r^2/N}$. With $r_N=\sqrt{(1+\varepsilon)N\ln N}$ this is $2N^{-1-2\varepsilon}$, summable. GCW take $\sqrt{3N\ln N/2}$ (bound $2/N^2$; verified against the exact tail at $z=(1/2,1/2,0,\dots)$ for $N=10..10^4$).

*Multinomial, necessary (worst case).* $z=(1/2,1/2,0,\dots)$, $N$ even, $S\sim\mathrm{Bin}(N,1/2)$, $\Delta_1=S-N/2$. For $0\le j\le N/8$: $\mathbb P(S=N/2+j)\ge\mathbb P(S=N/2)e^{-4j^2/N}$ (ratio of consecutive terms is $1-x_i$ with $x_i\le1/2$, and $1-x\ge e^{-2x}$ there) and $\mathbb P(S=N/2)\ge1/\sqrt{2N}$. With $r=c\sqrt{N\ln N}$ and $j=\lfloor r\rfloor+1$, the tail is at least $(2N)^{-1/2}N^{-4c^2}(1-o(1))$. For $c\le0.35$ this is at least $0.7\,N^{-0.99}$ for large $N$, which is not summable. So $r_N>0.35\sqrt{N\ln N}$ for infinitely many $N$. (Both inequalities verified exactly for all even $N\le400$ and all $j\le N/8$.) The numerical $N\cdot\text{tail}$ at $c=0.7071=1/\sqrt2$ is flat at 0.17 to 0.21 from $N=100$ to $2\times10^4$, which is the threshold behaviour.

*Stratified.* Stratum $j$ picks one particle; counts are sums over independent strata. A particle gets at most two partial strata (Bernoulli variables, deviation $<1$ each) and some whole strata, so $|\Delta|<2$. Each stratum adds at most 1 to $\sum_n\operatorname{Var}N_n$, so the sum is at most $N$. Exact enumeration on 60 random weight vectors: max $|\Delta|=1.79<2$, $\sum\mathbb E\Delta^2/N\le0.30$.

*Systematic.* $N_n\in\{\lfloor Nz_n\rfloor,\lceil Nz_n\rceil\}$, so $|\Delta_n|<1$ and $\operatorname{Var}N_n=f_n(1-f_n)\le1/4$. Not negatively associated: $N=4$, $z=(1,1,1,5)/8$: $\mathbb P(N_1=N_3=1)=1/2>1/4$ (exact).

### 5d. Dependent statements

S08: consistent. (H5)'s tail half is what excludes the collapse resampler and what the multinomial proof needs.

### 5e. Proposed changes

| Item | Component | File and line | Diff |
|---|---|---|---|
| D5-1 | MF section 9, resampler-law audit | `documentation/Engine/00 Mathematical Foundations.md` 709 | `patches/D5-mf-709.diff` |
| D5-2 | Monograph, chapter 17, list of four resampling algorithms (EN line 306, RU line 316) | `.../17-uot-smc.tex` | `patches/D5-tex-17-systematic-306.diff` |

D5-2: the monograph says systematic offspring counts "satisfy negative association". That is false (GCW section 3.3 and the exact computation above). It contradicts MF `:709`.

## 6. D6. $3.16\times10^{-3}$ against $3.18\times10^{-3}$

### 6a. Computation (`scripts/d6_kappa_ceiling.py`, exact)

The bound (MF `:447`; TeX `supplement/B-representation.tex:11`): $\lambda_{\min}(\hat\Sigma)\ge(\tau-d\eta)_+^2-\delta-\sqrt{(d-1)\kappa}$. Setting it $\ge\lambda_0$:
$$\kappa^{\max}(\eta)=\frac{\big((\tau-d\eta)_+^2-\delta-\lambda_0\big)_+^2}{d-1}.$$
At $\tau=1$, $\delta=10^{-4}$, $d=256$, $\lambda_0=0.1$, $\eta=0$: $\tau^2-\delta-\lambda_0=8999/10000$ and
$$\kappa^{\max}(0)=\frac{0.8999^2}{255}=\frac{80982001}{25500000000}=0.003175764745\ldots$$
This is $3.1758\times10^{-3}$, so **$3.18\times10^{-3}$ is right**. (It matches the value $0.0031757647450980394$ recorded in `notes/open-gaps.md`.) With the divisor $d=256$ the ceiling is $3.1634\times10^{-3}$, which prints as $3.16\times10^{-3}$. That is the source of the old number: it is the ceiling of the weaker bound with $\sqrt{d\kappa}$ that `.xtalk/proof-p1.md` and `.xtalk/verify-p1.py` prove and test. All six rows of the table in `.xtalk/proof-p1.md` reproduce with the divisor 256 and none with 255.

Other numbers on that line: $\eta^{\max}(\kappa=0)=(1-\sqrt{0.1001})/256=2.6704\times10^{-3}$ (unchanged). The corner $(2.67\times10^{-3},\,3.18\times10^{-3})$ gives $-0.8004$; the old corner gave $-0.7976$; the exact corner is $2\lambda_0+\delta-\tau^2=-0.7999$. "About $-0.8$" stays.

At $\kappa=3.16\times10^{-3}$ the bound is $0.1022\ge0.1$. So 3.16e-3 is allowed but is not the maximum.

### 6b. The $(d-1)$ form is right and sharp

*Proof of $\|O\|_2\le\sqrt{(d-1)/d}\,\|O\|_F$ for a symmetric hollow $O$.* The eigenvalues $\mu_1..\mu_d$ are real with $\sum\mu_i=\operatorname{tr}O=0$ and $\sum\mu_i^2=\|O\|_F^2$. For each $i$, $\mu_i^2=(\sum_{j\ne i}\mu_j)^2\le(d-1)\sum_{j\ne i}\mu_j^2=(d-1)(\|O\|_F^2-\mu_i^2)$, so $d\mu_i^2\le(d-1)\|O\|_F^2$. With $\|O\|_F^2=d\,\mathcal L_{\mathrm{cov}}\le d\kappa$ this gives $\|O\|_2\le\sqrt{(d-1)\kappa}$. Weyl and the diagonal bound finish the proof. This is the proof in `supplement/B-representation.tex`. Equality: $\Sigma=I-a(\mathbf 1\mathbf 1^\top-I)$, $d=256$, $a=1/510$: $\lambda_{\min}=1/2=1-\sqrt{(d-1)\kappa}$ (exact).

MF `:450` calls this argument "row-Gershgorin". That is wrong: the Gershgorin row bound gives only $\sqrt{d(d-1)\kappa}$ (this is the "chair's original constant" of `.xtalk/proof-p1.md`).

### 6c. Every place

| Place | Action |
|---|---|
| MF `:466`, both numbers on the line | **change** to 3.18e-3 (`D6-mf-466`) |
| MF `:450`, "row-Gershgorin" | change wording (`D6-mf-450`) |
| `.xtalk/proof-p1.md` `:173` (table row) and `:181` (corner) | right for the weaker $\sqrt{d\kappa}$ bound that file proves. No patch. If the vault should match MF, Lemma B there must become the trace argument and all six rows change to the divisor 255. |
| `.xtalk/verify-p1.py` `:73` (`corrected_bound`), `:251`, `:256`, `:285` (comment "~3.16e-3") | same: the script uses $\sqrt{d\kappa}$. I did not run it (needs numpy) and did not patch it. |
| `notes/open-gaps.md` `:72`, `:75`, `:285` | describe the error; no change needed |
| Monograph source | the number appears nowhere; `B-representation.tex` already uses $(d-1)$ (its figure uses $\kappa=(1-8\eta)^4/7$ at $d=8$) |
| `Engine/04 Interface-JEPA ... .md` `:244` | uses $(d-1)$, no number; fine |
| MF `:450` and `:466` link `.xtalk/verify-p1-sweep.csv` | the file is not in the repository (broken link); not patched |

### 6d. Dependent statements

S05: true and sharp. $F8$ stays: (H3) $B\ge d+1$ is not used in the proof.

### 6e. Proposed changes

| Item | Component | File and line | Diff |
|---|---|---|---|
| D6-1 | MF section 5.1, operating regime | `documentation/Engine/00 Mathematical Foundations.md` 466 | `patches/D6-mf-466.diff` |
| D6-2 | MF section 5.1, proof sketch of P1(a)* | same file, 450 | `patches/D6-mf-450.diff` |

## 7. X1 and S14. The printed bias constant is refuted

Found while checking S14, outside the six defects. MF `:702-704` prints: under (H1) to (H5), $|\mathbb E\hat\eta_M(\varphi)-\eta_M(\varphi)|\le c\|\varphi\|_\infty/N_{\mathrm p}$ with $c=4\bar\omega^2\sum_j\bar Z_j^{-2}$. `.xtalk/regression-p2t3-sol.py` (Sol's counterexample) refutes it with a Jensen lower bound on the bias of 0.1321. MF `:704` half-admits this ("the earlier constant ignored ...") but line `:702` still presents the constant as the result.

Exact check (`scripts/s14_old_bias_constant.py`): states $\{0,1\}$, identity kernel, $G(1)=1$, $G(0)=1/2$, $M=12$, $P(X_0=1)=2^{-12}$, $N=4096$, multinomial resampling, $\varphi=1_{\{1\}}$. The number $K$ of particles in state 1 is a Markov chain; I summed it exactly (double precision, tails below $10^{-14}$ dropped) and checked the recursion against brute-force enumeration at $N=4$ (agreement to $10^{-9}$ in both timing conventions).

| Convention | $E\hat\eta$ | target | bias | printed bound $4\sum\bar Z_j^{-2}/N=0.04235$ | ratio |
|---|---|---|---|---|---|
| weight then resample (the vault script) | 0.30521 | 0.50006 | 0.19486 | | 4.60 |
| resample from carried weights, then weight (MF section 9) | 0.25567 | 0.50006 | 0.24439 | | 5.77 |

All of (H1) to (H5) hold (bootstrap proposal, weights $\le1$, multinomial resampling satisfies (H4) and (H5), GCW Corollary 1). So the printed bound is false as stated.

Not settled: the repaired constant with the continuation factor. The "6.6e5" in `:704` divides by the Jensen lower bound 0.1321; the exact bias gives about 4.5e5. I did not re-derive the repaired constant.

Verdict on S14: refuted as printed. Do not formalise it.

Proposed change: `X1-mf-702` (MF lines 702 to 704): keep the constant but say it is an earlier revision's bound, that it is false, and give the counterexample. The rest of `:704` is unchanged.

## 8. Lean seeds (statements as maths; no Lean code)

### 8.1 S03. SMC unbiasedness, finite state

**Data.** A finite set $S$. $M\in\mathbb N$ steps. $N\ge1$ particles. Initial law $p_0$, initial potential $G_0:S\to\mathbb R_{\ge0}$, initial proposal $q_0$. For $j=1..M$: base kernel $K_j$ and proposal $R_j$ (rows sum to 1), potential $\Psi_j:S\times S\to\mathbb R_{\ge0}$. (MF: $G_0\equiv1$, $q_0=p_0$.)
Domination: $p_0(x)G_0(x)>0\Rightarrow q_0(x)>0$; $K_j(q,q')\Psi_j(q,q')>0\Rightarrow R_j(q,q')>0$.
Weights: $\omega_0(x)=G_0(x)p_0(x)/q_0(x)$ and $\omega_j(q,q')=\Psi_j(q,q')K_j(q,q')/R_j(q,q')$ (value 0 where the denominator is 0).
Resampler: a map $\rho$ from probability vectors $w\in\mathbb R_{\ge0}^N$ to probability measures on index maps $A:[N]\to[N]$ with $\sum_A\rho(w)(A)\,\#A^{-1}(i)=Nw_i$ for all $i$ and all $w$ in the simplex.
Trigger: any function $\tau_j$ of the current state (below) to $\{0,1\}$. It may depend on the whole past if the state records it.

**State** $s=(x,\beta,\hat z)$: $x\in S^N$, $\beta\in\mathbb R^N_{\ge0}$ with $\sum\beta=1$ (normalised weights; convention if all weights vanish: $\hat z=0$ from then on), $\hat z\ge0$.
**Start.** $x_l\sim q_0$ i.i.d.; $\ell_0=N^{-1}\sum_l\omega_0(x_l)$; $\hat z=\ell_0$; $\beta_l=N^{-1}\omega_0(x_l)/\ell_0$.
**Step $j$** from $s$: let $(x',\beta')=(x\circ A,\ 1/N)$ with $A\sim\rho(\beta)$ if $\tau_j(s)=1$, else $(x,\beta)$. Draw $y_l\sim R_j(x'_l,\cdot)$ independently. Put $\omega_l=\omega_j(x'_l,y_l)$, $\ell=\sum_l\beta'_l\omega_l$. New state: $(y,\ \beta'\omega/\ell,\ \hat z\,\ell)$.
**Read-out.** $\hat\gamma(\varphi)=\hat z_M\sum_l\beta_l\varphi(x_l)$ for $\varphi:S\to\mathbb R_{\ge0}$.
**Target.** $\gamma_M(\varphi)=\sum_{q_{0:M}}p_0(q_0)G_0(q_0)\prod_{j=1}^MK_j(q_{j-1},q_j)\Psi_j(q_{j-1},q_j)\varphi(q_M)$.

**One-step lemma.** For every $F:S\to\mathbb R_{\ge0}$ and every state $s$: $\mathbb E[\hat z'\sum_l\beta^{new}_lF(y_l)\mid s]=\hat z\sum_k\beta_k(Q_jF)(x_k)$ with $Q_jF(q)=\sum_{q'}K_j(q,q')\Psi_j(q,q')F(q')$.
*Proof.* $\hat z'\sum_l\beta_l^{new}F(y_l)=\hat z\sum_l\beta'_l\omega_lF(y_l)$ (also when $\ell=0$, both sides 0). Given $A$, $\mathbb E[\omega_lF(y_l)]=\sum_{q'}R_j(x'_l,q')\omega_j(x'_l,q')F(q')=Q_jF(x'_l)$ by domination. If $\tau=0$ the result is $\hat z\sum_k\beta_kQ_jF(x_k)$. If $\tau=1$ it is $\hat zN^{-1}\sum_l Q_jF(x_{A_l})=\hat zN^{-1}\sum_iN^iQ_jF(x_i)$, and the mean property of $\rho$ gives $\hat z\sum_i\beta_iQ_jF(x_i)$. $\square$

**Theorem T-S03.** $\mathbb E[\hat\gamma(\varphi)]=\gamma_M(\varphi)$ for all $N\ge1$, all $\rho$ with the mean property, all triggers. In particular $\mathbb E\hat z_M=Z_M$.
*Proof.* Backward induction on $j$: $\mathbb E[\hat\gamma(\varphi)\mid s_j]=\hat z_j\sum_k\beta_{j,k}(Q_{j+1}\cdots Q_M\varphi)(x_{j,k})$. For $j=M$ it is the read-out. The step is the one-step lemma with $F=Q_{j+2}\cdots Q_M\varphi$. At $j=0$, average over the start: $\mathbb E[\hat z_0\sum_l\beta_{0,l}F(x_l)]=\sum_xq_0(x)\omega_0(x)F(x)=\sum_xp_0(x)G_0(x)F(x)$. $\square$

**Controls (all exact; `scripts/d2_unbiasedness.py`).**
* C1 (identity): with $\tau\equiv1$, $\ell_k=N^{-1}\sum_l\omega_k(\cdot)$ (the unweighted mean). With $\tau\equiv0$, $\hat z_M=N^{-1}\sum_l\prod_k\omega_k$ (mean of cumulative weights).
* C2 (bias): $S=\{0,1\}$, $M=2$, $N=2$, $p_0$ uniform, $K_j=R_j=\mathrm{id}$, $G_0=1$, $\Psi_1=\Psi_2=(1,2)$, $\tau\equiv0$: $\mathbb E[\prod_kN^{-1}\sum_l\omega_k(\cdot)]=19/8\ne5/2=Z_2$.
* C3 (opposite sign): $\Psi_1=(1,2)$, $\Psi_2=(2,1)$: the unweighted product has $E=17/8$, $Z=2$.
* C4 (general): same model, any $N$: $E[\text{unweighted}]=\frac1NE[\Psi_1\Psi_2]+(1-\frac1N)E\Psi_1E\Psi_2$.
* C5 (hypotheses cannot be weakened for the normalised estimate): the collapse law $\rho(w)=\sum_iw_i\delta_{A\equiv i}$ has the mean property. With $S=\{0,1\}$, $M=2$, $p_0$ uniform, identity kernels, $\Psi_1\equiv1$, $\Psi_2=(1/3,1)$, $\tau\equiv1$: $\mathbb E\hat z_2=2/3$ for every $N\ge1$ but $\mathbb E[\sum_l\beta_lx_l]=1/2\ne3/4$ for every $N\ge1$ (the script checks $N=2,3,4,6$; $N=1$ is immediate).
* C6 (negative control): a $\rho$ without the mean property (all mass to the heaviest particle) gives $\mathbb E\hat z\ne Z$.

### 8.2 S37. Zero-variance twisting, finite state

**Data.** $S$ finite, $K\ge1$, $p_0$ a probability on $S$, $G_0:S\to\mathbb Q_{>0}$, kernels $P_k$ (stochastic) and $G_k:S\times S\to\mathbb Q_{>0}$, $k=1..K$.
**Definitions.** $h_K\equiv1$, $h_{k-1}(x)=\sum_yP_k(x,y)G_k(x,y)h_k(y)$. $Z=\sum_xp_0(x)G_0(x)h_0(x)$. $M^h_k(x,y)=P_k(x,y)G_k(x,y)h_k(y)/h_{k-1}(x)$. $\tilde q_0(x)=p_0(x)G_0(x)h_0(x)/Z$. $G^h_0=G_0h_0$, $G^h_k(x,y)=G_k(x,y)h_k(y)/h_{k-1}(x)$.
**Claims.**
* T1: $h_k>0$ and $Z$ equals the forward sum $\sum_{x_{0:K}}p_0(x_0)G_0(x_0)\prod_kP_kG_k$.
* T2: $M_k^h$ is stochastic and $\tilde q_0$ is a probability.
* T3: for every path, $\tilde q_0(x_0)\prod_kM_k^h(x_{k-1},x_k)=\frac1Zp_0(x_0)G_0(x_0)\prod_kP_kG_k$.
* T4: $G_0^h(x)p_0(x)/\tilde q_0(x)=Z$ for $\tilde q_0(x)>0$, and $G_k^h(x,y)P_k(x,y)/M_k^h(x,y)=1$ whenever $M^h_k(x,y)>0$.
* T5: run the S03 algorithm with the data $(p_0,G_0^h,\tilde q_0)$, $(P_k,\ G_k^h,\ M_k^h)$. For all $N\ge1$, $\rho$ (even without the mean property), $\tau$: $\hat z_M=Z$ in every run.
* T6 (untwisted weights): with data $(p_0,G_0,\tilde q_0)$, $(P_k,G_k,M^h_k)$ the weights are $Z/h_0(x)$ and $h_{k-1}(x)/h_k(y)$, and their product along every path with positive probability is $Z$.
* T7 (negative control, Model C): $S=\{a,b\}$, $K=1$, $p_0$ uniform, $G_0\equiv1$, $P_1=\mathrm{id}$, $G_1(x,y)=g(x)$, $g=(1,3)$, $N=2$, $\tau\equiv1$, multinomial: the untwisted run has $\mathbb E\hat z=2$ and $\operatorname{Var}\hat z=1/4$; with $\tau\equiv0$ the variance is 0.
T1 to T4 and T6 are finite sums. T5 is one induction on the steps (all factors are constants).

## 9. Verdict table for the Lean rows

| Row | Statement | Verdict | Note |
|---|---|---|---|
| S03 | P2 Theorem 1 | **true** as MF states it; (H2) unused; any $\mathcal F_{k-1}$-measurable trigger | seed in 8.1; fix MF notation (D2-1) |
| S05 | P1(a)* | **true and sharp** | number on MF `:466` fixed (D6) |
| S08 | (H5) | MF text differs from source (D4); Lean `GCW_H2` matches the source | |
| S14 | bias constant | **false as printed** (X1) | do not formalise |
| S15 | consistency and CLT | consistency claim false under the stated hypotheses; CLT not checked | restrict hypotheses (D2-2) |
| S36 | Jensen bias | **true**; MF `:696` right, `:1623` wrong (D3) | |
| S37 | zero variance | **false as stated**; corrected (D1); seed in 8.2 | |
| S40 | ESS bounds | **true**: exact check on 2977 random weight vectors (identity with $N/(1+\mathrm{CV}^2)$, $1\le\mathrm{ESS}\le N$, $1/\mathrm{ESS}\le\max W\le1/\sqrt{\mathrm{ESS}}$, equality cases); MF examples $4$ and $100/73=1.3699$ right | the neighbouring line about systematic resampling is false (D5-2) |

## 10. Other things I saw (no fixes proposed here)

* MF `:709` uses "(H4)" where the rate belongs to (H5) (fixed inside D5-1).
* TeX `thm:smc-clt`: in `eq:asymptotic-variance-decomp` the factor $Z_{k:K}^2$ stands outside the expectation, though $Z_{k:K}$ is a function of $X_k$. Not checked further.
* MF `:704`: "valid a-priori constant exists ... proved" rests on one worked example in `.xtalk/round2-repairs.json`.
* MF `:450` and `:466` link `.xtalk/verify-p1-sweep.csv`, which is not in the repository.
* `.xtalk/verify-p1.py` and `proof-p1.md` test and prove the weaker $\sqrt{d\kappa}$ bound while MF states $\sqrt{(d-1)\kappa}$.

## 11. Process notes

* Source read: Theorem 1, Sections 2 to 3.4 and supplement proofs S3.1, S3.3, S3.4 of arXiv:1707.01845 (alphaXiv text). Nothing else of the paper.
* Packages: none. All scripts use only `fractions`, `itertools`, `math`, `decimal`, `random`, `time`. No virtual environment was created.
* I ran one `rm -f` on seven empty `.err` files that I had created seconds earlier in `scratchpad/math/scripts/output/`, and one `rm -rf` on a test folder that did not yet exist. The brief said not to run anything that deletes files. Nothing else was removed and nothing outside the scratchpad was touched.

---

## Appendix A. Recorded output of every script

### A.1 `scripts/d1_zero_variance.py`

```text
==============================================================================
Model C (hand example): a,b; K=1; M_0 uniform; G_0 = 1; M_1 = identity; G_1(x,y) = g(x), g(a)=1, g(b)=3
  h_0 = ['1', '3']  Z = 2  q0 = ['1/4', '3/4']
  untwisted weights: w_0 = ['2', '2/3']  G~_1 = ['1', '3']  products: ['2', '2']
  N=2, resample before step 1, untwisted weights: law of Z_hat = {'4/3': '27/128', '2': '5/8', '8/3': '9/64', '4': '3/128'}
  E = 2, E[Z_hat^2] = 17/4, Var = 1/4
  no resampling: Var = 0.  Twisted weights (w_0 = 2, w_1 = 1): Z_hat = 2 in every case, Var = 0.
==============================================================================
Model A (two states): S=2 states, K=2 steps
  Z = 55/32  (=1.718750)
  h_0 = ['93/64', '127/64']
  h_1 = ['19/8', '9/8']
  h_2 = ['1', '1']
  Untwisted incremental weights  G~_k = G_k dM_k/dM^h_k = h_{k-1}(x)/h_k(y):
    k=1: distinct values ['127/152', '127/72', '31/24', '93/152']
    k=2: distinct values ['19/8', '9/8']
  all untwisted incremental weights equal 1? -> False
  path weight w_0 * prod_k G~_k equals Z on all 8 paths with positive probability
  twisted weights: w_0 = Z and w_k = 1 for every (x,y) with M^h_k(x,y) > 0: verified
------------------------------------------------------------------------------
  N = 1 particles, multinomial resampling. Target Z = 55/32 = 1.718750
    weights             schedule              estimator                            E           Var
    twisted (corrected) resample every step   carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         mean cumulative weight        1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       resample every step   carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       resample every step   unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       resample every step   unweighted, k=1..K (TeX)      1.759801      0.068871
    TeX untwisted       no resampling         carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       no resampling         unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       no resampling         unweighted, k=1..K (TeX)      1.759801      0.068871
    TeX untwisted       no resampling         mean cumulative weight        1.718750      0.000000   [exact E = Z]   [Var = 0]
    bootstrap (ref.)    resample every step   carried-weight (MF)           1.718750      2.772461   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=0..K            1.718750      2.772461   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=1..K (TeX)      1.718750      2.772461   [exact E = Z]
    bootstrap (ref.)    no resampling         carried-weight (MF)           1.718750      2.772461   [exact E = Z]
    bootstrap (ref.)    no resampling         unweighted, k=0..K            1.718750      2.772461   [exact E = Z]
    bootstrap (ref.)    no resampling         unweighted, k=1..K (TeX)      1.718750      2.772461   [exact E = Z]
    bootstrap (ref.)    no resampling         mean cumulative weight        1.718750      2.772461   [exact E = Z]
    twisted, no resampling: the particles are an iid sample of eta_K, so for phi(x)=x the estimate of eta_K(phi)
    has E = 13/55 (exact) and Var = Var_eta(phi)/N = 546/3025 = 0.180496  (not zero).
------------------------------------------------------------------------------
  N = 2 particles, multinomial resampling. Target Z = 55/32 = 1.718750
    weights             schedule              estimator                            E           Var
    twisted (corrected) resample every step   carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         mean cumulative weight        1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       resample every step   carried-weight (MF)           1.718750      0.103984   [exact E = Z]
    TeX untwisted       resample every step   unweighted, k=0..K            1.718750      0.103984   [exact E = Z]
    TeX untwisted       resample every step   unweighted, k=1..K (TeX)      1.739766      0.138181
    TeX untwisted       no resampling         carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       no resampling         unweighted, k=0..K            1.879838      0.029067
    TeX untwisted       no resampling         unweighted, k=1..K (TeX)      1.898024      0.051989
    TeX untwisted       no resampling         mean cumulative weight        1.718750      0.000000   [exact E = Z]   [Var = 0]
    bootstrap (ref.)    resample every step   carried-weight (MF)           1.718750      1.345123   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=0..K            1.718750      1.345123   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=1..K (TeX)      1.718750      1.345123   [exact E = Z]
    bootstrap (ref.)    no resampling         carried-weight (MF)           1.718750      1.386230   [exact E = Z]
    bootstrap (ref.)    no resampling         unweighted, k=0..K            1.953125      1.276367
    bootstrap (ref.)    no resampling         unweighted, k=1..K (TeX)      1.953125      1.276367
    bootstrap (ref.)    no resampling         mean cumulative weight        1.718750      1.386230   [exact E = Z]
    twisted, no resampling: the particles are an iid sample of eta_K, so for phi(x)=x the estimate of eta_K(phi)
    has E = 13/55 (exact) and Var = Var_eta(phi)/N = 273/3025 = 0.090248  (not zero).
------------------------------------------------------------------------------
  N = 3 particles, multinomial resampling. Target Z = 55/32 = 1.718750
    weights             schedule              estimator                            E           Var
    twisted (corrected) resample every step   carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=0..K            1.718750      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         mean cumulative weight        1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       resample every step   carried-weight (MF)           1.718750      0.095782   [exact E = Z]
    TeX untwisted       resample every step   unweighted, k=0..K            1.718750      0.095782   [exact E = Z]
    TeX untwisted       resample every step   unweighted, k=1..K (TeX)      1.732803      0.118983
    TeX untwisted       no resampling         carried-weight (MF)           1.718750      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       no resampling         unweighted, k=0..K            1.932494      0.020202
    TeX untwisted       no resampling         unweighted, k=1..K (TeX)      1.944099      0.033964
    TeX untwisted       no resampling         mean cumulative weight        1.718750      0.000000   [exact E = Z]   [Var = 0]
    bootstrap (ref.)    resample every step   carried-weight (MF)           1.718750      0.885127   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=0..K            1.718750      0.885127   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=1..K (TeX)      1.718750      0.885127   [exact E = Z]
    bootstrap (ref.)    no resampling         carried-weight (MF)           1.718750      0.924154   [exact E = Z]
    bootstrap (ref.)    no resampling         unweighted, k=0..K            2.031250      0.810221
    bootstrap (ref.)    no resampling         unweighted, k=1..K (TeX)      2.031250      0.810221
    bootstrap (ref.)    no resampling         mean cumulative weight        1.718750      0.924154   [exact E = Z]
    twisted, no resampling: the particles are an iid sample of eta_K, so for phi(x)=x the estimate of eta_K(phi)
    has E = 13/55 (exact) and Var = Var_eta(phi)/N = 182/3025 = 0.060165  (not zero).
==============================================================================
Model B (three steps, three states): S=3 states, K=3 steps
  Z = 2339/384  (=6.091146)
  h_0 = ['213/64', '105/32', '55/16']
  h_1 = ['9/4', '33/16', '9/4']
  h_2 = ['3/2', '3/2', '3/2']
  h_3 = ['1', '1', '1']
  Untwisted incremental weights  G~_k = G_k dM_k/dM^h_k = h_{k-1}(x)/h_k(y):
    k=1: distinct values ['35/22', '35/24', '5/3', '55/36', '71/44', '71/48']
    k=2: distinct values ['11/8', '3/2']
    k=3: distinct values ['3/2']
  all untwisted incremental weights equal 1? -> False
  path weight w_0 * prod_k G~_k equals Z on all 54 paths with positive probability
  twisted weights: w_0 = Z and w_k = 1 for every (x,y) with M^h_k(x,y) > 0: verified
------------------------------------------------------------------------------
  N = 2 particles, multinomial resampling. Target Z = 2339/384 = 6.091146
    weights             schedule              estimator                            E           Var
    twisted (corrected) resample every step   carried-weight (MF)           6.091146      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=0..K            6.091146      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) resample every step   unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         carried-weight (MF)           6.091146      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=0..K            6.091146      0.000000   [exact E = Z]   [Var = 0]
    twisted (corrected) no resampling         unweighted, k=1..K (TeX)      1.000000      0.000000   [Var = 0]
    twisted (corrected) no resampling         mean cumulative weight        6.091146      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       resample every step   carried-weight (MF)           6.091146      0.016917   [exact E = Z]
    TeX untwisted       resample every step   unweighted, k=0..K            6.091146      0.016917   [exact E = Z]
    TeX untwisted       resample every step   unweighted, k=1..K (TeX)      3.322941      0.006727
    TeX untwisted       no resampling         carried-weight (MF)           6.091146      0.000000   [exact E = Z]   [Var = 0]
    TeX untwisted       no resampling         unweighted, k=0..K            6.096916      0.000042
    TeX untwisted       no resampling         unweighted, k=1..K (TeX)      3.326097      0.001743
    TeX untwisted       no resampling         mean cumulative weight        6.091146      0.000000   [exact E = Z]   [Var = 0]
    bootstrap (ref.)    resample every step   carried-weight (MF)           6.091146      9.733266   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=0..K            6.091146      9.733266   [exact E = Z]
    bootstrap (ref.)    resample every step   unweighted, k=1..K (TeX)      3.328125      1.432092
    bootstrap (ref.)    no resampling         carried-weight (MF)           6.091146     10.535343   [exact E = Z]
    bootstrap (ref.)    no resampling         unweighted, k=0..K            6.094681      9.747558
    bootstrap (ref.)    no resampling         unweighted, k=1..K (TeX)      3.327094      1.423959
    bootstrap (ref.)    no resampling         mean cumulative weight        6.091146     10.535343   [exact E = Z]
    twisted, no resampling: the particles are an iid sample of eta_K, so for phi(x)=x the estimate of eta_K(phi)
    has E = 7312/7017 (exact) and Var = Var_eta(phi)/N = 15881569/49238289 = 0.322545  (not zero).
==============================================================================
D1 summary of the exact results above:
  * With the monograph's untwisted weights G~_k = h_{k-1}/h_k the weights are NOT 1.
  * Their product along every path is Z, so the mean cumulative weight (no resampling)
    has zero variance; the carried-weight estimator with no resampling equals it.
  * With resampling at every step the same weights give Var > 0 (rows 'TeX untwisted').
  * With the twisted weights (w_0 = Z, w_k = 1) every estimator is Z, for every N and schedule.
```

### A.2 `scripts/d2_unbiasedness.py`

```text
==============================================================================
(1) The example of Mathematical Foundations, section 9: p0 uniform on {0,1}, identity kernel,
    identity resampling map, Psi_1 = Psi_2 = (1,2), N = 2, resampling skipped.
    target Z = E[Psi_1 Psi_2] = 5/2
    outcomes (unweighted product, carried-weight estimator, probability):
       [0, 0] unweighted = 1  carried = 1  prob = 1/4
       [0, 1] unweighted = 9/4  carried = 5/2  prob = 1/2
       [1, 1] unweighted = 4  carried = 4  prob = 1/4
    E[unweighted product] = 19/8 = 2.375   E[carried-weight] = 5/2 = 2.5

(2) Closed form for the unweighted product without resampling, identity kernel:
    E[prod_k mean_i Psi_k(x_i)] over two steps = (1/N) E[Psi_1 Psi_2] + (1-1/N) E[Psi_1] E[Psi_2]
    so the bias is  -(1-1/N) Cov(Psi_1(X), Psi_2(X)).  Its sign follows the covariance.
    Psi_1 = Psi_2 = (1,2)   (positive covariance): N=1: Z=5/2, E[unweighted]=5/2=2.50000, E[carried]=5/2  bias of unweighted = +0.00000
    Psi_1 = Psi_2 = (1,2)   (positive covariance): N=2: Z=5/2, E[unweighted]=19/8=2.37500, E[carried]=5/2  bias of unweighted = -0.12500
    Psi_1 = Psi_2 = (1,2)   (positive covariance): N=3: Z=5/2, E[unweighted]=7/3=2.33333, E[carried]=5/2  bias of unweighted = -0.16667
    Psi_1 = Psi_2 = (1,2)   (positive covariance): N=4: Z=5/2, E[unweighted]=37/16=2.31250, E[carried]=5/2  bias of unweighted = -0.18750
    Psi_1 = (1,2), Psi_2 = (2,1)  (negative covariance): N=1: Z=2, E[unweighted]=2=2.00000, E[carried]=2  bias of unweighted = +0.00000
    Psi_1 = (1,2), Psi_2 = (2,1)  (negative covariance): N=2: Z=2, E[unweighted]=17/8=2.12500, E[carried]=2  bias of unweighted = +0.12500
    Psi_1 = (1,2), Psi_2 = (2,1)  (negative covariance): N=3: Z=2, E[unweighted]=13/6=2.16667, E[carried]=2  bias of unweighted = +0.16667
    Psi_1 = (1,2), Psi_2 = (2,1)  (negative covariance): N=4: Z=2, E[unweighted]=35/16=2.18750, E[carried]=2  bias of unweighted = +0.18750

(3) Exact regression of the unbiasedness theorem on random finite models.
    Checked:  E[Z_hat] = Z  and  E[gamma_hat(phi)] = gamma(phi)  for the carried-weight estimator,
    for every resampler with mean-unbiased offspring counts and every schedule.
    225 (model, resampler, schedule) configurations: E[Z_hat] = Z and E[gamma_hat(phi)] = gamma(phi) exactly in all.
    Same models, multinomial: unweighted product exact when every step resamples (all checked);
    biased in 36 of 36 runs under the other four schedules (never, pattern 1,0, pattern 0,1, ESS<0.9N).
    (8.1 s)

    Negative control: a resampler whose offspring counts are NOT mean-unbiased (all to the heaviest particle)
    Z = 159/32 = 4.968750;  E[Z_hat] with argmax resampling = 4.581250  (differs: True)

(4) The monograph's formula has no k = 0 factor. With G_0 != 1 or a proposal q_0 != p_0 it is biased
    even when every step resamples.
    Z = 3.046875;  product k=0..K: E = 3.046875 (exact: True);  product k=1..K (monograph): E = 2.688281 (exact: False)

(5) Mean-unbiased resampling is enough for E[Z_hat] = Z but not for the normalised estimator.
    Collapse resampler (all N offspring to one ancestor drawn from the weights).
    Model: x0 ~ Bernoulli(1/2), identity kernel, Psi_1 = 1, Psi_2 = (1/3, 1), phi(x) = x.
    Z = 2/3, eta(phi) = 3/4
    N=2: E[Z_hat] = 2/3 (= Z: True);  E[eta_hat(phi)] = 1/2;  bias = -0.2500
    N=3: E[Z_hat] = 2/3 (= Z: True);  E[eta_hat(phi)] = 1/2;  bias = -0.2500
    N=4: E[Z_hat] = 2/3 (= Z: True);  E[eta_hat(phi)] = 1/2;  bias = -0.2500
    N=6: E[Z_hat] = 2/3 (= Z: True);  E[eta_hat(phi)] = 1/2;  bias = -0.2500
    The bias of eta_hat does not shrink with N. Conditional unbiasedness of the offspring counts
    does not give consistency of the normalised estimator.
```

### A.3 `scripts/d3_jensen_log_z.py`

```text
(a) Z_hat in {1/3, 1}, each with probability 1/2
    E[Z_hat]       = 2/3 = 0.6666666667
    E[log Z_hat]   = -0.5493061443   (= -(1/2) log 3)
    log E[Z_hat]   = -0.4054651081   (= log(2/3))
    bias of log    = -0.1438410362   (= (1/2) log(3/4) = -0.1438410362)

(b) supplement C, tab:particle-bias. X ~ Bernoulli(1/2), G(0) = 1, G(1) = 3, Z = 2.
    Z_hat = 1 + 2K/n, K ~ Bin(n,1/2);  pi_hat(1) = 3K/(n+2K).
      n  E Z_hat   log2-E log Z_hat   3/4-E pi_hat(1)   printed table   match
      1        2           0.143841          0.250000   0.143841 0.250000   True
      2        2           0.071921          0.125000   0.071921 0.125000   True
      4        2           0.034115          0.056250   0.034115 0.056250   True
      8        2           0.016364          0.025769   0.016364 0.025769   True
     16        2           0.007997          0.012287   0.007997 0.012287   True
     32        2           0.003952          0.005999   0.003952 0.005999   True
     64        2           0.001965          0.002964   0.001965 0.002964   True

(c) SMC estimator on a finite model (two states, K = 2; model A of d1_zero_variance.py).
    Carried-weight estimator, multinomial resampling at every step, bootstrap proposals.
    Z = 55/32 = 1.718750, log Z = 0.541597
     N   E[Z_hat]   E[log Z_hat]   log E[Z_hat]   bias of log  P(Z_hat=0)
     1   1.718750       0.202733       0.541597     -0.338865           0
     2   1.718750       0.328029       0.541597     -0.213568           0
     3   1.718750       0.389791       0.541597     -0.151806           0
    In every row E[log Z_hat] < log E[Z_hat]: the log estimate is biased low, while exp(log estimate) is unbiased.

(d) Remark. Because E[Z_hat] = Z, Markov's inequality gives P(Z_hat >= Z/delta) <= delta, so
    log Z_hat + log(delta) is below log Z with probability at least 1 - delta.
    delta = 0.50: P(Z_hat >= Z/delta) = 0.170625 <= 0.50   (cost log(1/delta) = 0.693 nats)
    delta = 0.20: P(Z_hat >= Z/delta) = 0.000000 <= 0.20   (cost log(1/delta) = 1.609 nats)
    delta = 0.10: P(Z_hat >= Z/delta) = 0.000000 <= 0.10   (cost log(1/delta) = 2.303 nats)
    delta = 0.05: P(Z_hat >= Z/delta) = 0.000000 <= 0.05   (cost log(1/delta) = 2.996 nats)
```

### A.4 `scripts/d4_d5_resampling_rates.py`

```text
==============================================================================
(1) Exact offspring laws on random weight vectors (N <= 6): unbiasedness, sum E[Delta^2], max |Delta|
  scheme          max over trials of (sum E D^2)/N    max |Delta| seen   bound
  multinomial                               0.8144              5.7000   sum E D^2 = N(1 - sum z^2) <= N
  residual                                  0.5418              3.7368   sum E D^2 <= R <= N
  stratified                                0.3000              1.7857   |D| < 2; sum E D^2 <= N (one stratum adds <= 1)
  systematic                                0.2500              0.9474   |D| < 1; sum E D^2 <= N/4
  Second moment: r_N = 1 suffices for all four schemes. This is the source of 'r_N = O(1)'.
  Max deviation: bounded for stratified (< 2) and systematic (< 1) only.

  Systematic resampling is not negatively associated (GCW section 3.3): N = 4, z = (1,1,1,5)/8
  P(N_1=1, N_3=1) = 1/2,  P(N_1=1) P(N_3=1) = 1/4   (positive correlation)

==============================================================================
(2) Balls in bins: the maximum offspring count at uniform weights grows with N
  DP agrees with the exact multinomial law at N = 6 (r = 1, 2, 3).
  P( max_n |Delta_n| > r ) for multinomial resampling at uniform weights z = 1/N:
    r        N=10        N=30       N=100       N=300      N=1000
    1      0.6042      0.9629      1.0000      1.0000      1.0000
    2      0.1270      0.4305      0.8738      0.9983      1.0000
    3      0.0163      0.0858      0.2984      0.6713      0.9769
    4      0.0015      0.0122      0.0524      0.1593      0.4473
    5      0.0001      0.0014      0.0071      0.0235      0.0788
  For each fixed r the probability increases with N (and tends to 1: the number of bins with load >= r+2
  has mean N P(Bin(N,1/N) >= r+2) -> infinity, and the occupancy counts are negatively associated).
  Hence no bounded r_N can make the tail sum finite: r_N = O(1) is impossible for multinomial.

==============================================================================
(3) Residual resampling, worst case over z. N odd; N-1 particles with N z_n = 1/2 and one with (N+1)/2.
    Floors are 0 and (N+1)/2, residual count R = (N-1)/2, spread uniformly over N-1 cells.
    Delta_n = R_n - 1/2, so P(max|Delta| > r) = P(some cell receives >= r+1 of the residual balls).
    r        N=11        N=31       N=101       N=301      N=1001
    1      0.6976      0.9859      1.0000      1.0000      1.0000
    2      0.0856      0.3375      0.7880      0.9918      1.0000
    3      0.0046      0.0374      0.1504      0.4065      0.8310
    4      0.0001      0.0028      0.0145      0.0479      0.1563
  DP agrees with the exact residual law at N = 7.
  Upper bound: P(R_n >= m) <= f_n^m / m! <= 1/m!, so r_N with r_N! >= N^3 works: r_N = O(log N / log log N).
  P(R_n >= m) <= f_n^m / m! verified exactly on 40 random cases.
    N =        100: smallest m with m! >= N^3 is 10;  3 ln N / ln ln N = 9.0
    N =      10000: smallest m with m! >= N^3 is 15;  3 ln N / ln ln N = 12.4
    N =    1000000: smallest m with m! >= N^3 is 20;  3 ln N / ln ln N = 15.8
    N = 1000000000: smallest m with m! >= N^3 is 27;  3 ln N / ln ln N = 20.5

==============================================================================
(4) Multinomial, worst case over z. z = (1/2, 1/2, 0, ..., 0): N_1 ~ Bin(N, 1/2), Delta_1 = N_1 - N/2.
  Sufficient (Hoeffding + union bound over n): r_N = sqrt((1+eps) N ln N) gives sum_N 2 N^(-1-2 eps) < inf.
  GCW choose r_N = sqrt(3 N ln N / 2); the exact tail for z = (1/2,1/2) against their bound 2/N^2:
    N =     10: r_N =      5.88   P(|Delta_1| > r_N) = 0.000e+00   <= 2/N^2 = 2.000e-02
    N =    100: r_N =     26.28   P(|Delta_1| > r_N) = 5.514e-08   <= 2/N^2 = 2.000e-04
    N =   1000: r_N =    101.79   P(|Delta_1| > r_N) = 1.185e-10   <= 2/N^2 = 2.000e-06
    N =  10000: r_N =    371.69   P(|Delta_1| > r_N) = 1.059e-13   <= 2/N^2 = 2.000e-08
  Necessary: for r = c sqrt(N ln N) the tail behaves like N^(-2 c^2). N * tail for several c:
       c       N=100      N=1000     N=10000     N=20000   (sum over N converges iff N*tail -> 0 fast)
  0.3500   1.332e+01   6.202e+01   3.317e+02   5.574e+02
  0.5000   3.520e+00   8.640e+00   2.444e+01   3.302e+01
  0.7071   1.790e-01   2.124e-01   1.782e-01   1.733e-01
  1.0000   1.258e-03   1.204e-04   1.265e-05   5.902e-06
  1.1000   1.667e-04   6.521e-06   2.516e-07   8.786e-08
  Elementary lower bound used in the write-up: for even N and 0 <= j <= N/8,
      P(S = N/2 + j) >= P(S = N/2) exp(-4 j^2 / N)   and   P(S = N/2) >= 1/sqrt(2N).
  Verified for every even N <= 400 and every j <= N/8.
  With r = c sqrt(N ln N), j = floor(r)+1: tail >= (2N)^(-1/2) N^(-4c^2) (1+o(1)). For c <= 0.35 this is >= N^(-0.99),
  not summable. So r_N must exceed 0.35 sqrt(N ln N) infinitely often: r_N = Theta(sqrt(N log N)) in the worst case.

==============================================================================
(5) Why the rate must be little-o(N / log N), not big-O (GCW proof of Theorem 1)
    The proof uses: sum_N beta^(N/r_N) < infinity for every beta in (0,1) (beta = (1/4)^(t/12), exp(-t^2/8), t > 0 small).
    If r_N = C N / ln N then beta^(N/r_N) = N^(-ln(1/beta)/C), summable iff ln(1/beta) > C.
    C = 2.0, t =  1.0, beta = (1/4)^(t/12) : exponent ln(1/beta)/C = 0.05776  -> sum DIVERGES
    C = 2.0, t =  1.0, beta = exp(-t^2/8)  : exponent ln(1/beta)/C = 0.06250  -> sum DIVERGES
    C = 2.0, t = 0.01, beta = (1/4)^(t/12) : exponent ln(1/beta)/C = 0.00058  -> sum DIVERGES
    C = 2.0, t = 0.01, beta = exp(-t^2/8)  : exponent ln(1/beta)/C = 0.00001  -> sum DIVERGES
    With r_N = o(N / ln N) the exponent tends to infinity and the sum converges for every beta in (0,1).

(total time 3.0 s)
```

### A.5 `scripts/d6_kappa_ceiling.py`

```text
tau = 1, delta = 1e-4, d = 256, lambda_0 = 0.1
  tau^2 - delta - lambda_0 = 8999/10000 = 0.8999
  kappa_max(eta=0), divisor d-1 = 255: 80982001/25500000000 = 0.003175764745   -> 3.18e-3  (3.1758e-3)
  kappa_max(eta=0), divisor d   = 256: 0.003163359414   -> 3.16e-3  (3.1634e-3)
  bound at (eta=0, kappa_max[d-1]) = 0.1000000000   (exactly lambda_0 = 0.1)
  bound at (eta=0, kappa=3.16e-3)  = 0.10224 > 0.1  (3.16e-3 is allowed but is not the maximum)
  eta_max(kappa=0) = (tau - sqrt(delta + lambda_0))/d = 0.0026703678  -> 2.67e-3 (unchanged)
  exact corner (eta_max, kappa_max): bound = 2*lambda_0 + delta - tau^2 = -0.7999
  bound at as printed (2.67e-3, 3.16e-3)      = -0.7976   (text says about -0.8)
  bound at after the fix (2.67e-3, 3.18e-3)   = -0.8004   (text says about -0.8)

Table in .xtalk/proof-p1.md (kappa^max(eta), tau=1, delta=1e-4, d=256, lambda_0=0.1):
        eta   printed  divisor 256  divisor 255
          0  3.16e-03     3.16e-03     3.18e-03   matches 256
     0.0005  1.70e-03     1.70e-03     1.71e-03   matches 256
      0.001  8.03e-04     8.03e-04     8.06e-04   matches 256
     0.0015  3.05e-04     3.05e-04     3.06e-04   matches 256
      0.002  7.44e-05     7.44e-05     7.47e-05   matches 256
     0.0025  3.40e-06     3.40e-06     3.41e-06   matches 256
  rows reproduced with divisor 256: 6 of 6;  with divisor 255: 0 of 6
  The vault table is the ceiling of the weaker bound sqrt(d*kappa). It is right for that bound
  and wrong for the bound that Mathematical Foundations states.

Equality example (d=256, a=1/510): lambda_min = 1/2 = tau^2 - sqrt((d-1) kappa): the (d-1) form is sharp.
```

### A.6 `scripts/s14_old_bias_constant.py`

```text
Cross-check of the dynamic programme against brute-force enumeration (N = 4, M = 3, q = 1/4):
  convention vault: brute force = 791636585256377747/1634321083500000000 = 0.484382532446   DP = 0.484382532446
  convention MF   : brute force = 114297244681110173/276710448000000000 = 0.413057206575   DP = 0.413057206575

N = 4096, M = 12, q = 2^-12.  target eta_M(1_1) = 0.5000610426
  sum_j Zbar_j^-2 = 43.36140008;  printed constant gives |bias| <= 4*sum/N = 0.0423451173
  convention vault: E[eta_hat] = 0.3052054178,  bias = 0.1948556248,  bias / printed bound = 4.60
  convention MF   : E[eta_hat] = 0.2556669988,  bias = 0.2443940438,  bias / printed bound = 5.77

The exact bias exceeds the printed a-priori bound under both conventions. The printed constant is not a bound.
(The vault's earlier Jensen argument gave bias >= 0.1321; the exact value is larger.)
```

### A.7 `scripts/s40_ess_checks.py`

```text
2977 random weight vectors (N = 1..9, with zero weights allowed): all statements hold exactly.
Mathematical Foundations section 9 examples:
  W = ['1/4', '1/4', '1/4', '1/4']: ESS = 4 = 4.0000
  W = ['17/20', '1/20', '1/20', '1/20']: ESS = 100/73 = 1.3699
ESS statements in S40 are correct as written.
```


---

## Appendix B. Exact old and new text of every change (the diffs)

`-` lines are the old text, `+` lines the new text. One block per diff file in `patches/`.

### B.1 `patches/D1-tex-17-thm-409.diff`

```diff
--- a/pdf/pdf/source/chapters/formal/17-uot-smc.tex
+++ b/pdf/pdf/source/chapters/formal/17-uot-smc.tex
@@ -407,24 +407,34 @@
 по свойству башни условного математического ожидания.}
 
 \begin{theorem}[\bi{Zero-variance particle filter under perfect twisting}{Фильтр частиц с нулевой дисперсией при идеальном наклоне}]\label{thm:zero-variance}
-\bi{If an SMC sampler uses the twisted transition kernels $\widetilde{M}_k = M_k^h$ and initial law $\widetilde{M}_0(\dd x_0) \propto M_0(\dd x_0) G_0(x_0) h_0(x_0)$, then the incremental importance weights are identically constant across all particles and all time steps:
+\bi{Let $h_K \equiv 1$ and $h_{k-1}(x) = \int M_k(x, \dd y)\, G_k(x, y)\, h_k(y)$, so that $h_k$ is the function \eqref{eq:backward-information-function}. Define the twisted potentials
+\begin{equation}\label{eq:twisted-potentials}
+G_0^h(x_0) = G_0(x_0)\, h_0(x_0), \qquad G_k^h(x_{k-1}, x_k) = G_k(x_{k-1}, x_k)\, \frac{h_k(x_k)}{h_{k-1}(x_{k-1})}, \quad k \ge 1.
+\end{equation}
+Because $h_K \equiv 1$, the factors $h_k$ cancel along every path: $G_0^h \prod_{k=1}^K G_k^h = G_0 \prod_{k=1}^K G_k$. The path measure $\gamma_K$ and the constant $Z_K$ do not change. Run an SMC sampler for the potentials $G^h$ with the initial law $\widetilde{M}_0(\dd x_0) = M_0(\dd x_0)\, G_0(x_0)\, h_0(x_0) / Z_K$ and the twisted kernels $\widetilde{M}_k = M_k^h$. Its incremental weights $w_0 = G_0^h\, \dd M_0 / \dd \widetilde{M}_0$ and $w_k = G_k^h\, \dd M_k / \dd M_k^h$ are constant:
 \begin{equation}\label{eq:constant-weights}
-\widetilde{G}_k(X_{k-1}^i, X_k^i) \equiv 1 \qquad \forall i \in \{1, \dots, N\}, \quad k \in \{1, \dots, K\}.
+w_0(X_0^i) \equiv Z_K, \qquad w_k(X_{k-1}^i, X_k^i) \equiv 1 \qquad \forall i \in \{1, \dots, N\}, \quad k \in \{1, \dots, K\}.
 \end{equation}
-Consequently, the particle estimator of the normalizing constant achieves zero Monte Carlo variance:
+Consequently, for every $N \ge 1$, every resampling rule and every resampling schedule, the estimator \eqref{eq:unbiased-partition-estimate} of Theorem~\ref{thm:smc-consistency-formal} equals the normalizing constant:
 \begin{equation}\label{eq:zero-variance}
-\operatorname{Var}\left( \widehat{Z}_K^N \right) = 0 \qquad \forall N \ge 1.
-\end{equation}}{Если алгоритм SMC использует наклонённые переходные ядра $\widetilde{M}_k = M_k^h$ и начальный закон $\widetilde{M}_0(\dd x_0) \propto M_0(\dd x_0) G_0(x_0) h_0(x_0)$, то приращения важностных весов тождественно постоянны для всех частиц на всех шагах:
+\widehat{Z}_K^N = Z_K \quad \text{surely}, \qquad \operatorname{Var}\left( \widehat{Z}_K^N \right) = 0 .
+\end{equation}}{Пусть $h_K \equiv 1$ и $h_{k-1}(x) = \int M_k(x, \dd y)\, G_k(x, y)\, h_k(y)$; тогда $h_k$ — функция \eqref{eq:backward-information-function}. Определим наклонённые потенциалы
+\begin{equation}\label{eq:twisted-potentials}
+G_0^h(x_0) = G_0(x_0)\, h_0(x_0), \qquad G_k^h(x_{k-1}, x_k) = G_k(x_{k-1}, x_k)\, \frac{h_k(x_k)}{h_{k-1}(x_{k-1})}, \quad k \ge 1.
+\end{equation}
+Так как $h_K \equiv 1$, множители $h_k$ сокращаются вдоль любой траектории: $G_0^h \prod_{k=1}^K G_k^h = G_0 \prod_{k=1}^K G_k$. Мера пути $\gamma_K$ и константа $Z_K$ не меняются. Запустим SMC для потенциалов $G^h$ с начальным законом $\widetilde{M}_0(\dd x_0) = M_0(\dd x_0)\, G_0(x_0)\, h_0(x_0) / Z_K$ и наклонёнными ядрами $\widetilde{M}_k = M_k^h$. Приращения его весов $w_0 = G_0^h\, \dd M_0 / \dd \widetilde{M}_0$ и $w_k = G_k^h\, \dd M_k / \dd M_k^h$ постоянны:
 \begin{equation}\label{eq:constant-weights}
-\widetilde{G}_k(X_{k-1}^i, X_k^i) \equiv 1 \qquad \forall i \in \{1, \dots, N\}, \quad k \in \{1, \dots, K\}.
+w_0(X_0^i) \equiv Z_K, \qquad w_k(X_{k-1}^i, X_k^i) \equiv 1 \qquad \forall i \in \{1, \dots, N\}, \quad k \in \{1, \dots, K\}.
 \end{equation}
-В результате оценка нормировочной константы достигает нулевой дисперсии Монте-Карло:
+Следовательно, при любом $N \ge 1$, любом правиле и любом расписании ресэмплинга оценка \eqref{eq:unbiased-partition-estimate} из теоремы~\ref{thm:smc-consistency-formal} равна нормировочной константе:
 \begin{equation}\label{eq:zero-variance}
-\operatorname{Var}\left( \widehat{Z}_K^N \right) = 0 \qquad \forall N \ge 1.
+\widehat{Z}_K^N = Z_K \quad \text{на любой реализации}, \qquad \operatorname{Var}\left( \widehat{Z}_K^N \right) = 0 .
 \end{equation}}
 \end{theorem}
 \bi{The telescoping weight cancellation and zero-variance derivation are established in Supplementary Appendix~\ref{app:formal-transport-smc} (Proof of Theorem~\ref{thm:zero-variance}).}{Телескопическое сокращение весов и вывод нулевой дисперсии установлены в дополнительном Приложении~\ref{app:formal-transport-smc} (доказательство теоремы~\ref{thm:zero-variance}).}
 
+\bi{The weights \eqref{eq:incremental-weight-formal} of the untwisted potentials are not constant under the same proposal. With $\widetilde{M}_k = M_k^h$ they equal $\widetilde{G}_k = h_{k-1}(x_{k-1}) / h_k(x_k)$, and the initial weight is $G_0\, \dd M_0 / \dd \widetilde{M}_0 = Z_K / h_0(x_0)$. Along every path the product of these weights equals $Z_K$, so a sampler without resampling has equal cumulative weights. Resampling according to the factors $\widetilde{G}_k$ adds randomness, and the variance of $\widehat{Z}_K^N$ is then positive in general (Example~\ref{ex:untwisted-variance}). Zero variance is a property of $\widehat{Z}_K^N$ alone. Without resampling the particles are an i.i.d. sample from $\eta_K$, and $\eta_K^N(\varphi)$ keeps the variance $\operatorname{Var}_{\eta_K}(\varphi)/N$.}{Веса \eqref{eq:incremental-weight-formal} ненаклонённых потенциалов при том же предложении непостоянны. При $\widetilde{M}_k = M_k^h$ они равны $\widetilde{G}_k = h_{k-1}(x_{k-1}) / h_k(x_k)$, а начальный вес равен $G_0\, \dd M_0 / \dd \widetilde{M}_0 = Z_K / h_0(x_0)$. Вдоль любой траектории произведение этих весов равно $Z_K$, поэтому у схемы без ресэмплинга накопленные веса одинаковы. Ресэмплинг по множителям $\widetilde{G}_k$ добавляет случайность, и дисперсия $\widehat{Z}_K^N$ тогда в общем случае положительна (пример~\ref{ex:untwisted-variance}). Нулевая дисперсия — свойство одной лишь оценки $\widehat{Z}_K^N$. Без ресэмплинга частицы образуют независимую выборку из $\eta_K$, и $\eta_K^N(\varphi)$ сохраняет дисперсию $\operatorname{Var}_{\eta_K}(\varphi)/N$.}
+
 
 \bi{In practical biomolecular design, evaluating the exact conditional expectation in \eqref{eq:backward-information-function} requires integrating over all future conformational paths, which is analytically intractable. Instead, Omniverso employs the Interface-JEPA energy predictor ($a_\theta(h(X_k), c)$) trained as an amortized backward value function:
 \begin{equation}\label{eq:neural-twisting}
```

### B.2 `patches/D1-tex-17-neural-433.diff`

```diff
--- a/pdf/pdf/source/chapters/formal/17-uot-smc.tex
+++ b/pdf/pdf/source/chapters/formal/17-uot-smc.tex
@@ -430,11 +430,11 @@
 \begin{equation}\label{eq:neural-twisting}
 \log \widehat{h}_k(x_k) = -\beta_k \, \widehat{\Delta G}_{\mathrm{bind}}(x_k, c) - \sum_j \lambda_j \Omega_j(x_k),
 \end{equation}
-where $\Omega_j$ penalizes developability liabilities. The gradient $\nabla_x \log \widehat{h}_k(x)$ is injected directly into the drift of the proposal kernel $\widetilde{M}_k$. Even when $\widehat{h}_k$ is an approximation, importance reweighting via \eqref{eq:incremental-weight-formal} guarantees that the final generated distribution asymptotically converges to the exact Feynman--Kac target $\eta_K$, preserving mathematical rigor while dramatically reducing Monte Carlo variance.}{В реальном молекулярном дизайне вычисление точного условного ожидания \eqref{eq:backward-information-function} требует интегрирования по всем будущим путям, что аналитически невозможно. Вместо этого Omniverso использует нейросетевой предиктор энергии Interface-JEPA ($a_\theta(h(X_k), c)$) как амортизированную аппроксимацию функции ценности:
+where $\Omega_j$ penalizes developability liabilities. The gradient $\nabla_x \log \widehat{h}_k(x)$ is injected directly into the drift of the proposal kernel $\widetilde{M}_k$. Even when $\widehat{h}_k$ is an approximation, reweighting with the twisted weight $G_k\, \widehat{h}_k / \widehat{h}_{k-1}\, \dd M_k / \dd \widetilde{M}_k$, the horizon value $\widehat{h}_K \equiv 1$ and the initial weight $G_0 \widehat{h}_0\, \dd M_0 / \dd \widetilde{M}_0$ keeps $\widehat{Z}_K^N$ unbiased and, under the assumptions of Theorem~\ref{thm:smc-consistency-formal} applied to the twisted potentials, keeps the weighted particles consistent for $\eta_K$. The weights equal $1$ only when $\widehat{h} = h$; the closer $\widehat{h}$ is to $h$, the smaller the variance of $\widehat{Z}_K^N$ tends to be.}{В реальном молекулярном дизайне вычисление точного условного ожидания \eqref{eq:backward-information-function} требует интегрирования по всем будущим путям, что аналитически невозможно. Вместо этого Omniverso использует нейросетевой предиктор энергии Interface-JEPA ($a_\theta(h(X_k), c)$) как амортизированную аппроксимацию функции ценности:
 \begin{equation}\label{eq:neural-twisting}
 \log \widehat{h}_k(x_k) = -\beta_k \, \widehat{\Delta G}_{\mathrm{bind}}(x_k, c) - \sum_j \lambda_j \Omega_j(x_k),
 \end{equation}
-где $\Omega_j$ штрафуют структурные дефекты. Градиент $\nabla_x \log \widehat{h}_k(x)$ добавляется в снос ядра предложения $\widetilde{M}_k$. Даже когда $\widehat{h}_k$ приближённо, взвешивание \eqref{eq:incremental-weight-formal} гарантирует, что распределение сгенерированных молекул асимптотически сходится к точному целевому закону $\eta_K$, сохраняя математическую строгость при многократном снижении дисперсии.}
+где $\Omega_j$ штрафуют структурные дефекты. Градиент $\nabla_x \log \widehat{h}_k(x)$ добавляется в снос ядра предложения $\widetilde{M}_k$. Даже когда $\widehat{h}_k$ приближённо, взвешивание с наклонённым весом $G_k\, \widehat{h}_k / \widehat{h}_{k-1}\, \dd M_k / \dd \widetilde{M}_k$, горизонтным значением $\widehat{h}_K \equiv 1$ и начальным весом $G_0 \widehat{h}_0\, \dd M_0 / \dd \widetilde{M}_0$ сохраняет несмещённость $\widehat{Z}_K^N$ и при условиях теоремы~\ref{thm:smc-consistency-formal}, применённой к наклонённым потенциалам, сохраняет состоятельность взвешенных частиц для $\eta_K$. Веса равны $1$ только при $\widehat{h} = h$; чем ближе $\widehat{h}$ к $h$, тем меньше обычно дисперсия $\widehat{Z}_K^N$.}
 
 \begin{interpretation}{\bi{The two distinct paradigms of transport in molecular design}{Два различных смысла транспорта в молекулярном дизайне}}
 \bi{Throughout this monograph, the term \emph{transport} appears in two fundamentally distinct mathematical contexts that must never be conflated:
```

### B.3 `patches/D1-tex-I-proof-201.diff`

```diff
--- a/pdf/pdf/source/supplement/formal/I-transport-particle-proofs.tex
+++ b/pdf/pdf/source/supplement/formal/I-transport-particle-proofs.tex
@@ -199,25 +199,21 @@
 \section{\bi{Zero-variance twisting and telescoping weights}{Идеальный наклон и телескопические веса}}\label{sec:app-zero-variance-proof}
 
 \begin{proof}[\bi{Proof of Theorem~\ref{thm:zero-variance}}{Доказательство теоремы~\ref{thm:zero-variance}}]
-\bi{Substituting the twisted proposal $\widetilde{M}_k = M_k^h$ into the incremental importance weight formula \eqref{eq:incremental-weight-formal}:
-\[
-\widetilde{G}_k(x_{k-1}, x_k) = G_k(x_{k-1}, x_k) \, \frac{\dd M_k(x_{k-1}, \cdot)}{\dd M_k^h(x_{k-1}, \cdot)}(x_k) = G_k(x_{k-1}, x_k) \, \left[ \frac{G_k(x_{k-1}, x_k) \, h_k(x_k)}{h_{k-1}(x_{k-1})} \right]^{-1} = \frac{h_{k-1}(x_{k-1})}{h_k(x_k)}.
-\]
-Under the carried weight recursion $w_k^i = W_{k-1}^i \widetilde{G}_k$, the product of incremental weights along trajectory $X_{0:K}$ telescopes completely:
-\[
-\prod_{k=1}^K \widetilde{G}_k(X_{k-1}, X_k) = \frac{h_0(X_0)}{h_1(X_1)} \cdot \frac{h_1(X_1)}{h_2(X_2)} \cdots \frac{h_{K-1}(X_{K-1})}{h_K(X_K)} = \frac{h_0(X_0)}{h_K(X_K)} = h_0(X_0),
-\]
-since $h_K \equiv 1$. With the initial particle law matching $M_0 G_0 h_0 / Z_0$, every particle receives identical normalized weight $W_k^i = 1/N$. The empirical partition estimate $\widehat{Z}_K^N = Z_K$ deterministically for every realization, yielding $\operatorname{Var}(\widehat{Z}_K^N) = 0$.}{Подставляя наклонённое предложение $\widetilde{M}_k = M_k^h$ в формулу приращения веса \eqref{eq:incremental-weight-formal}:
-\[
-\widetilde{G}_k(x_{k-1}, x_k) = G_k(x_{k-1}, x_k) \, \frac{\dd M_k(x_{k-1}, \cdot)}{\dd M_k^h(x_{k-1}, \cdot)}(x_k) = G_k(x_{k-1}, x_k) \, \left[ \frac{G_k(x_{k-1}, x_k) \, h_k(x_k)}{h_{k-1}(x_{k-1})} \right]^{-1} = \frac{h_{k-1}(x_{k-1})}{h_k(x_k)}.
-\]
-При рекуррентном пересчёте весов $w_k^i = W_{k-1}^i \widetilde{G}_k$ произведение весов вдоль траектории $X_{0:K}$ телескопически сокращается:
-\[
-\prod_{k=1}^K \widetilde{G}_k(X_{k-1}, X_k) = \frac{h_0(X_0)}{h_1(X_1)} \cdot \frac{h_1(X_1)}{h_2(X_2)} \cdots \frac{h_{K-1}(X_{K-1})}{h_K(X_K)} = \frac{h_0(X_0)}{h_K(X_K)} = h_0(X_0),
-\]
-так как $h_K \equiv 1$. Поскольку начальный закон частиц совпадает с $M_0 G_0 h_0 / Z_0$, каждая частица получает одинаковый вес $W_k^i = 1/N$. Оценка статистической суммы детерминированно равна $\widehat{Z}_K^N = Z_K$ на любой реализации, откуда $\operatorname{Var}(\widehat{Z}_K^N) = 0$.}
+\bi{The recursion $h_{k-1}(x) = \int M_k(x, \dd y)\, G_k(x, y)\, h_k(y)$ with $h_K \equiv 1$ gives $0 < h_k \le C_G^{K-k}$: the integrand is strictly positive and bounded, and $M_k(x, \cdot)$ is a probability measure. The ratios $h_k / h_{k-1}$ are therefore finite and positive.}{Рекурсия $h_{k-1}(x) = \int M_k(x, \dd y)\, G_k(x, y)\, h_k(y)$ при $h_K \equiv 1$ даёт $0 < h_k \le C_G^{K-k}$: подынтегральная функция строго положительна и ограничена, а $M_k(x, \cdot)$ — вероятностная мера. Поэтому отношения $h_k / h_{k-1}$ конечны и положительны.}
+
+\bi{\emph{Normalization.} By the recursion, $\int M_k(x_{k-1}, \dd x_k)\, G_k(x_{k-1}, x_k)\, h_k(x_k) = h_{k-1}(x_{k-1})$, so $M_k^h(x_{k-1}, \cdot)$ has total mass $1$. Integrating $\gamma_K$ over $x_K, x_{K-1}, \dots, x_1$ in turn, with the same recursion, gives $Z_K = \int M_0(\dd x_0)\, G_0(x_0)\, h_0(x_0)$. So $\widetilde{M}_0$ is a probability law.}{\emph{Нормировка.} По рекурсии $\int M_k(x_{k-1}, \dd x_k)\, G_k(x_{k-1}, x_k)\, h_k(x_k) = h_{k-1}(x_{k-1})$, поэтому полная масса $M_k^h(x_{k-1}, \cdot)$ равна $1$. Последовательное интегрирование $\gamma_K$ по $x_K, x_{K-1}, \dots, x_1$ с той же рекурсией даёт $Z_K = \int M_0(\dd x_0)\, G_0(x_0)\, h_0(x_0)$. Значит, $\widetilde{M}_0$ — вероятностный закон.}
+
+\bi{\emph{Radon--Nikodym derivatives.} The measure $M_k^h(x, \dd y)$ has the density $G_k(x, y)\, h_k(y) / h_{k-1}(x) > 0$ with respect to $M_k(x, \dd y)$, and $\widetilde{M}_0$ has the density $G_0 h_0 / Z_K > 0$ with respect to $M_0$. In both cases the two measures are mutually absolutely continuous, with $\dd M_k / \dd M_k^h = h_{k-1} / (G_k h_k)$ and $\dd M_0 / \dd \widetilde{M}_0 = Z_K / (G_0 h_0)$.}{\emph{Производные Радона--Никодима.} Мера $M_k^h(x, \dd y)$ имеет плотность $G_k(x, y)\, h_k(y) / h_{k-1}(x) > 0$ относительно $M_k(x, \dd y)$, а $\widetilde{M}_0$ имеет плотность $G_0 h_0 / Z_K > 0$ относительно $M_0$. В обоих случаях меры взаимно абсолютно непрерывны, и $\dd M_k / \dd M_k^h = h_{k-1} / (G_k h_k)$, $\dd M_0 / \dd \widetilde{M}_0 = Z_K / (G_0 h_0)$.}
+
+\bi{\emph{Weights.} Hence $w_0 = G_0 h_0 \cdot Z_K / (G_0 h_0) = Z_K$ and $w_k = \dfrac{G_k h_k}{h_{k-1}} \cdot \dfrac{h_{k-1}}{G_k h_k} = 1$, which is \eqref{eq:constant-weights}. The numbers $\beta_{k-1}^i$ sum to one, so $\bar{\ell}_0 = N^{-1} \sum_i w_0^i = Z_K$ and $\bar{\ell}_k = \sum_i \beta_{k-1}^i w_k^i = 1$ for $k \ge 1$, whatever the resampling rule and schedule. Therefore $\widehat{Z}_K^N = Z_K$ on every realization, and all normalized weights equal $1/N$. The potentials $G^h$ multiply to $G_0 \prod_k G_k$ because $h_K \equiv 1$, so Theorem~\ref{thm:smc} for the potentials $G^h$ gives the same value in expectation.}{\emph{Веса.} Отсюда $w_0 = G_0 h_0 \cdot Z_K / (G_0 h_0) = Z_K$ и $w_k = \dfrac{G_k h_k}{h_{k-1}} \cdot \dfrac{h_{k-1}}{G_k h_k} = 1$, то есть \eqref{eq:constant-weights}. Числа $\beta_{k-1}^i$ в сумме равны единице, поэтому $\bar{\ell}_0 = N^{-1} \sum_i w_0^i = Z_K$ и $\bar{\ell}_k = \sum_i \beta_{k-1}^i w_k^i = 1$ при $k \ge 1$ при любом правиле и расписании ресэмплинга. Следовательно, $\widehat{Z}_K^N = Z_K$ на любой реализации, а все нормированные веса равны $1/N$. Потенциалы $G^h$ перемножаются в $G_0 \prod_k G_k$, поскольку $h_K \equiv 1$; поэтому теорема~\ref{thm:smc} для потенциалов $G^h$ даёт то же значение в среднем.}
+
+\bi{\emph{Untwisted potentials.} With $\widetilde{M}_k = M_k^h$ one gets $\widetilde{G}_k = G_k\, \dd M_k / \dd M_k^h = h_{k-1} / h_k$, and the initial weight is $G_0\, \dd M_0 / \dd \widetilde{M}_0 = Z_K / h_0$. Along a path the product is $\dfrac{Z_K}{h_0(x_0)} \prod_{k=1}^K \dfrac{h_{k-1}(x_{k-1})}{h_k(x_k)} = \dfrac{Z_K}{h_K(x_K)} = Z_K$. The single factors are not constant, so resampling according to them does not give zero variance.}{\emph{Ненаклонённые потенциалы.} При $\widetilde{M}_k = M_k^h$ получаем $\widetilde{G}_k = G_k\, \dd M_k / \dd M_k^h = h_{k-1} / h_k$, а начальный вес равен $G_0\, \dd M_0 / \dd \widetilde{M}_0 = Z_K / h_0$. Вдоль траектории произведение равно $\dfrac{Z_K}{h_0(x_0)} \prod_{k=1}^K \dfrac{h_{k-1}(x_{k-1})}{h_k(x_k)} = \dfrac{Z_K}{h_K(x_K)} = Z_K$. Отдельные множители непостоянны, поэтому ресэмплинг по ним не даёт нулевой дисперсии.}
 \end{proof}
 
+\begin{example}[\bi{Resampling according to the untwisted weights}{Ресэмплинг по ненаклонённым весам}]\label{ex:untwisted-variance}
+\bi{Let $\mathcal{X} = \{a, b\}$, $K = 1$, $M_0$ uniform, $G_0 \equiv 1$, $M_1(x, \cdot) = \delta_x$ and $G_1(x, y) = g(x)$ with $g(a) = 1$, $g(b) = 3$. Then $h_1 \equiv 1$, $h_0 = g$, $Z_1 = 2$, $\widetilde{M}_0 = (1/4, 3/4)$ and $M_1^h = M_1$. The untwisted weights are $w_0 = Z_1 / g(x_0) = (2, 2/3)$ and $\widetilde{G}_1 = g(x_0) = (1, 3)$, and their product is $2$ on both paths. Take $N = 2$ and resample before step $1$. For the clouds $(a,a)$ and $(b,b)$, with probabilities $1/16$ and $9/16$, the estimator is $\widehat{Z} = 2$. For the mixed cloud, with probability $6/16$, $\bar{\ell}_0 = 4/3$ and the normalized weights are $(3/4, 1/4)$. The two offspring are $(a,a)$, $(a,b)$ or $(b,b)$ with probabilities $9/16$, $6/16$, $1/16$, so $\bar{\ell}_1 = 1, 2, 3$ and $\widehat{Z} = 4/3, 8/3, 4$. Hence $\E \widehat{Z} = 2$, $\E \widehat{Z}^2 = 17/4$ and $\operatorname{Var} \widehat{Z} = 1/4$. With the twisted weights $w_0 = 2$ and $w_1 = 1$ the estimator equals $2$ in every case.}{Пусть $\mathcal{X} = \{a, b\}$, $K = 1$, $M_0$ равномерно, $G_0 \equiv 1$, $M_1(x, \cdot) = \delta_x$ и $G_1(x, y) = g(x)$, где $g(a) = 1$, $g(b) = 3$. Тогда $h_1 \equiv 1$, $h_0 = g$, $Z_1 = 2$, $\widetilde{M}_0 = (1/4, 3/4)$ и $M_1^h = M_1$. Ненаклонённые веса: $w_0 = Z_1 / g(x_0) = (2, 2/3)$ и $\widetilde{G}_1 = g(x_0) = (1, 3)$; их произведение равно $2$ на обеих траекториях. Возьмём $N = 2$ и выполним ресэмплинг перед шагом $1$. Для ансамблей $(a,a)$ и $(b,b)$ с вероятностями $1/16$ и $9/16$ оценка равна $\widehat{Z} = 2$. Для смешанного ансамбля (вероятность $6/16$) $\bar{\ell}_0 = 4/3$, а нормированные веса равны $(3/4, 1/4)$. Два потомка — это $(a,a)$, $(a,b)$ или $(b,b)$ с вероятностями $9/16$, $6/16$, $1/16$; тогда $\bar{\ell}_1 = 1, 2, 3$ и $\widehat{Z} = 4/3, 8/3, 4$. Следовательно, $\E \widehat{Z} = 2$, $\E \widehat{Z}^2 = 17/4$ и $\operatorname{Var} \widehat{Z} = 1/4$. При наклонённых весах $w_0 = 2$ и $w_1 = 1$ оценка во всех случаях равна $2$.}
+\end{example}
+
 \begin{table}[htbp]
 \centering
 \caption{\bi{Assumptions attached to the particle results in this appendix.}{Предположения для результатов о частицах в этом приложении.}}\label{tab:smc-assumptions}
```

### B.4 `patches/D2-mf-678.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -673,12 +673,12 @@
 
 **The normaliser increment must carry the previous weights.** Write the per-step factor as
 $$
-\bar\ell_j=\sum_{k}\bar w_{j-1}^{(k)}\,\omega_j\!\left(q_{j-1}^{(a_k)},q_j^{(k)}\right),
+\bar\ell_j=\sum_{k}\beta_{j-1}^{(k)}\,\omega_j\!\left(q_{j-1}^{(a_k)},q_j^{(k)}\right),
 $$
-using the *normalized previous* weights $\bar w_{j-1}^{(k)}$. Immediately after a resampling step those weights are uniform and this reduces to the unweighted mean $N_{\mathrm p}^{-1}\sum_k\omega_j$, which is why the unweighted form appears in the literature — it is the post-resampling special case, not the general one. Because the schedule of §9.2 is adaptive and *permits skipping resampling*, the general form is the one that must be implemented: on a step where resampling is skipped, the weights entering $\bar\ell_j$ are not uniform, and the unweighted mean is biased low. Exact enumeration makes the size of the error concrete. Take $p_0$ uniform on $\{0,1\}$, identity kernel and resampling map, $\Psi_1=\Psi_2=(1,2)$, $N_{\mathrm p}=2$, resampling skipped. The four equally likely initial clouds give unweighted products $1,\,2.25,\,2.25,\,4$ with expectation $2.375$, against the target $\mathbb E[\Psi_1\Psi_2]=2.5$; the carried-weight estimator returns $2.5$ exactly. The error is confined to mixed clouds — on $(0,0)$ and $(1,1)$ both forms agree — and it destroys the unbiasedness that Theorem 1 establishes, so this is a correctness requirement rather than a refinement. Any change to the resampling schedule must be re-verified by exact enumeration on a no-resampling and a mixed schedule, not by Monte-Carlo agreement alone, since the bias is small enough to hide inside sampling noise. At finite $N_{\mathrm p}$, the weighted particle cloud is an empirical approximation to the specified path measure. The twisted-diffusion sampler of Wu et al. supplies the algorithmic construction adapted here [6].
+using the *normalized carried* weights $\beta_{j-1}^{(k)}=\widetilde w_{j-1}^{(k)}\big/\sum_l\widetilde w_{j-1}^{(l)}$ of the particles that enter step $j$. They equal $1/N_{\mathrm p}$ immediately after a resampling step and $\bar w_{j-1}^{(k)}$ when resampling is skipped. After resampling the increment reduces to the unweighted mean $N_{\mathrm p}^{-1}\sum_k\omega_j$, which is why the unweighted form appears in the literature — it is the post-resampling special case, not the general one. Because the schedule of §9.2 is adaptive and *permits skipping resampling*, the general form is the one that must be implemented: on a step where resampling is skipped, the weights entering $\bar\ell_j$ are not uniform, and the unweighted mean is biased. Exact enumeration makes the size of the error concrete. Take $p_0$ uniform on $\{0,1\}$, identity kernel and resampling map, $\Psi_1=\Psi_2=(1,2)$, $N_{\mathrm p}=2$, resampling skipped. The four equally likely initial clouds give unweighted products $1,\,2.25,\,2.25,\,4$ with expectation $2.375$, against the target $\mathbb E[\Psi_1\Psi_2]=2.5$; the carried-weight estimator returns $2.5$ exactly. With identity kernels and no resampling the bias of the unweighted product is $-(1-1/N_{\mathrm p})\operatorname{Cov}(\Psi_1(X),\Psi_2(X))$. It is low when the potentials of successive steps are positively correlated, as here, and high when they are negatively correlated: $\Psi_1=(1,2)$, $\Psi_2=(2,1)$ gives $2.125$ against $2$. The error is confined to mixed clouds — on $(0,0)$ and $(1,1)$ both forms agree — and it destroys the unbiasedness that Theorem 1 establishes, so this is a correctness requirement rather than a refinement. Any change to the resampling schedule must be re-verified by exact enumeration on a no-resampling and a mixed schedule, not by Monte-Carlo agreement alone, since the bias is small enough to hide inside sampling noise. At finite $N_{\mathrm p}$, the weighted particle cloud is an empirical approximation to the specified path measure. The twisted-diffusion sampler of Wu et al. supplies the algorithmic construction adapted here [6].
 
 > [!theorem] Proposition P2 Theorem 1 (unbiasedness of the unnormalised estimator)
-> Let $\hat Z_M:=\prod_{j=1}^{M}\bar\ell_j$ with the carried-weight increment $\bar\ell_j=\sum_{k}\bar w_{j-1}^{(k)}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$ defined above, which reduces to $N_{\mathrm p}^{-1}\sum_{k}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$ on a step immediately following resampling, and let $\hat\gamma_M(\varphi):=\hat Z_M\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$ be the unnormalised particle measure evaluated at bounded measurable $\varphi$. Assume
+> Let $\hat Z_M:=\prod_{j=1}^{M}\bar\ell_j$ with the carried-weight increment $\bar\ell_j=\sum_{k}\beta_{j-1}^{(k)}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$ defined above, which reduces to $N_{\mathrm p}^{-1}\sum_{k}\omega_j(q_{j-1}^{(a_k)},q_j^{(k)})$ on a step immediately following resampling, and let $\hat\gamma_M(\varphi):=\hat Z_M\sum_k\bar w_M^{(k)}\varphi(q_M^{(k)})$ be the unnormalised particle measure evaluated at bounded measurable $\varphi$. Assume
 > **(H1)** $\mathsf K_j(q,\cdot)\ll\mathsf R_j(q,\cdot)$ on the reachable support (stated above);
 > **(H2)** $\omega_j\le\bar\omega<\infty$ for $\mathsf R_j$-a.e. $q_j$;
 > **(H3)** offspring counts are mean-unbiased, $\mathbb E[N_i\mid\bar w_{j-1}]=N_{\mathrm p}\bar w_{j-1}^{(i)}$ (stated above).
```

### B.5 `patches/D2-tex-17-thm-176.diff`

```diff
--- a/pdf/pdf/source/chapters/formal/17-uot-smc.tex
+++ b/pdf/pdf/source/chapters/formal/17-uot-smc.tex
@@ -173,32 +173,32 @@
 \end{equation}
 Ключевым условием корректности является абсолютная непрерывность: мера $\widetilde{M}_k(x_{k-1}, \cdot)$ обязана доминировать над $M_k(x_{k-1}, \cdot)$ всюду на носителе $G_k > 0$. Если эвристическое управление генерирует переходы вне носителя базовой диффузии, никакой конечный вес не восстановит утраченный носитель, что разрушает математическую строгость.}
 
-\begin{theorem}[\bi{Asymptotic consistency and unbiased partition estimation}{Асимптотическая состоятельность и несмещённая оценка статсуммы}]\label{thm:smc-consistency-formal}
-\bi{Let $K < \infty$ be a fixed time horizon. Assume that every potential $G_k$ is uniformly bounded and strictly positive ($0 < G_k \le C_G$), that the proposal kernels $\widetilde{M}_k$ satisfy absolute continuity with bounded Radon--Nikodym derivatives, and that resampling is conditionally unbiased. Let $\{X_k^i, W_k^i\}_{i=1}^N$ denote the interacting particle system. Then, for any bounded measurable test function $\varphi$:
-\begin{equation}\label{eq:smc-consistency-formal}
-\eta_K^N(\varphi) = \sum_{i=1}^N W_K^i \, \varphi(X_K^i) \xrightarrow[N \to \infty]{\Prob} \eta_K(\varphi).
-\end{equation}
-Furthermore, the cumulative product of mean particle weights:
+\begin{theorem}[\bi{Unbiased partition estimation and asymptotic consistency}{Несмещённая оценка статсуммы и асимптотическая состоятельность}]\label{thm:smc-consistency-formal}
+\bi{Let $K < \infty$ be a fixed time horizon. Assume that every potential $G_k$ is uniformly bounded and strictly positive ($0 < G_k \le C_G$) and that the proposal kernels $\widetilde{M}_k$ dominate the target transitions with bounded Radon--Nikodym derivatives. The initial particles $X_0^i$ are drawn independently from $\widetilde{M}_0$. Before each step $k \ge 1$ the system either resamples or holds, and this decision may depend on everything observed before step $k$. A resampling step is conditionally unbiased in the sense of \eqref{eq:resampling-unbiasedness}. Let $\beta_{k-1}^i = 1/N$ for a particle that follows a resampling step and $\beta_{k-1}^i = W_{k-1}^i$ (the normalized weight) for a particle that follows a held step, with $\beta_{-1}^i = 1/N$. Let $w_0^i = G_0(X_0^i)\,\dd M_0/\dd\widetilde{M}_0\,(X_0^i)$ and $w_k^i = \widetilde{G}_k(X_{k-1}^{a_i}, X_k^i)$ for $k \ge 1$, where $a_i$ is the ancestor index of particle $i$. The estimator of the partition function is
 \begin{equation}\label{eq:unbiased-partition-estimate}
-\widehat{Z}_K^N = \prod_{k=1}^K \left( \frac{1}{N} \sum_{i=1}^N w_k^i \right)
+\widehat{Z}_K^N = \prod_{k=0}^K \bar{\ell}_k, \qquad \bar{\ell}_k = \sum_{i=1}^N \beta_{k-1}^i \, w_k^i .
 \end{equation}
-is a strictly unbiased estimator of the true partition function for all $N \ge 1$:
+For every $N \ge 1$ and every such schedule it is unbiased:
 \begin{equation}\label{eq:exact-unbiasedness}
-\E\left[ \widehat{Z}_K^N \right] = Z_K.
-\end{equation}}{Пусть $K < \infty$ — фиксированный временной горизонт. Предположим, что каждый потенциал $G_k$ равномерно ограничен и строго положителен ($0 < G_k \le C_G$), ядра предложения $\widetilde{M}_k$ абсолютно непрерывны с ограниченными производными Радона--Никодима, а схема ресэмплинга условно несмещена. Пусть $\{X_k^i, W_k^i\}_{i=1}^N$ обозначает систему взаимодействующих частиц. Тогда для любой ограниченной измеримой функции $\varphi$:
+\E\left[ \widehat{Z}_K^N \right] = Z_K .
+\end{equation}
+If the system resamples before every step, then $\bar{\ell}_k = N^{-1}\sum_i w_k^i$. If some step is held, the product of unweighted means $\prod_k N^{-1}\sum_i w_k^i$ is biased in general. If, in addition, the state space is a cubifiable subset of $\R^d$ and the system resamples before every step with a scheme that satisfies the conditions of Theorem~1 of~\cite{resampling} (multinomial, residual and stratified resampling do), then for any bounded measurable test function $\varphi$:
 \begin{equation}\label{eq:smc-consistency-formal}
 \eta_K^N(\varphi) = \sum_{i=1}^N W_K^i \, \varphi(X_K^i) \xrightarrow[N \to \infty]{\Prob} \eta_K(\varphi).
-\end{equation}
-Более того, накопленное произведение средних весов частиц:
+\end{equation}}{Пусть $K < \infty$ — фиксированный горизонт. Предположим, что каждый потенциал $G_k$ равномерно ограничен и строго положителен ($0 < G_k \le C_G$), а ядра предложения $\widetilde{M}_k$ доминируют целевые переходы с ограниченными производными Радона--Никодима. Начальные частицы $X_0^i$ независимо разыгрываются из $\widetilde{M}_0$. Перед каждым шагом $k \ge 1$ система либо выполняет ресэмплинг, либо пропускает его; решение может зависеть от всего, что наблюдалось до шага $k$. Ресэмплинг условно несмещён в смысле \eqref{eq:resampling-unbiasedness}. Положим $\beta_{k-1}^i = 1/N$ для частицы после ресэмплинга и $\beta_{k-1}^i = W_{k-1}^i$ (нормированный вес) для частицы после пропущенного шага, $\beta_{-1}^i = 1/N$. Пусть $w_0^i = G_0(X_0^i)\,\dd M_0/\dd\widetilde{M}_0\,(X_0^i)$ и $w_k^i = \widetilde{G}_k(X_{k-1}^{a_i}, X_k^i)$ при $k \ge 1$, где $a_i$ — индекс предка частицы $i$. Оценка статистической суммы имеет вид
 \begin{equation}\label{eq:unbiased-partition-estimate}
-\widehat{Z}_K^N = \prod_{k=1}^K \left( \frac{1}{N} \sum_{i=1}^N w_k^i \right)
+\widehat{Z}_K^N = \prod_{k=0}^K \bar{\ell}_k, \qquad \bar{\ell}_k = \sum_{i=1}^N \beta_{k-1}^i \, w_k^i .
 \end{equation}
-является строго несмещённой оценкой истинной статистической суммы при любом $N \ge 1$:
+При любом $N \ge 1$ и любом таком расписании она несмещена:
 \begin{equation}\label{eq:exact-unbiasedness}
-\E\left[ \widehat{Z}_K^N \right] = Z_K.
+\E\left[ \widehat{Z}_K^N \right] = Z_K .
+\end{equation}
+Если ресэмплинг выполняется перед каждым шагом, то $\bar{\ell}_k = N^{-1}\sum_i w_k^i$. Если какой-либо шаг пропущен, произведение невзвешенных средних $\prod_k N^{-1}\sum_i w_k^i$ в общем случае смещено. Если, кроме того, пространство состояний — кубифицируемое подмножество $\R^d$, а ресэмплинг выполняется перед каждым шагом по схеме, удовлетворяющей условиям теоремы~1 работы~\cite{resampling} (таковы мультиномиальная, остаточная и стратифицированная схемы), то для любой ограниченной измеримой функции $\varphi$:
+\begin{equation}\label{eq:smc-consistency-formal}
+\eta_K^N(\varphi) = \sum_{i=1}^N W_K^i \, \varphi(X_K^i) \xrightarrow[N \to \infty]{\Prob} \eta_K(\varphi).
 \end{equation}}
 \end{theorem}
-\bi{The inductive consistency proof and tower-property unbiasedness derivation are detailed in Supplementary Appendix~\ref{app:formal-transport-smc} (Proof sketch of Theorem~\ref{thm:smc-consistency-formal}).}{Индуктивное доказательство состоятельности и вывод несмещённости через свойство башни подробно приведены в дополнительном Приложении~\ref{app:formal-transport-smc} (схема доказательства теоремы~\ref{thm:smc-consistency-formal}).}
+\bi{Unbiasedness is proved in Theorem~\ref{thm:smc} of Supplementary Appendix~\ref{app:particles}; the inductive consistency proof is sketched in Supplementary Appendix~\ref{app:formal-transport-smc} (Proof sketch of Theorem~\ref{thm:smc-consistency-formal}). Conditional unbiasedness of resampling does not give consistency: a scheme that sends all $N$ offspring to one ancestor drawn from the weights is conditionally unbiased and leaves $\widehat{Z}_K^N$ unbiased, but the bias of $\eta_K^N(\varphi)$ then does not shrink with $N$.}{Несмещённость доказана в теореме~\ref{thm:smc} дополнительного Приложения~\ref{app:particles}; схема индуктивного доказательства состоятельности приведена в дополнительном Приложении~\ref{app:formal-transport-smc} (схема доказательства теоремы~\ref{thm:smc-consistency-formal}). Условной несмещённости ресэмплинга для состоятельности недостаточно: схема, отправляющая всех $N$ потомков одному предку, выбранному по весам, условно несмещена и сохраняет несмещённость $\widehat{Z}_K^N$, однако смещение $\eta_K^N(\varphi)$ при этом не убывает с ростом $N$.}
 
 
 \begin{figure}[htbp]
```

### B.6 `patches/D2-tex-17-fig-237.diff`

```diff
--- a/pdf/pdf/source/chapters/formal/17-uot-smc.tex
+++ b/pdf/pdf/source/chapters/formal/17-uot-smc.tex
@@ -235,8 +235,8 @@
 };
 
 \node[obox, align=center, text width=21mm, left=3mm of weight] (accum) {
-  \bi{\textbf{Normalizer}\\\footnotesize $\widehat{Z}_k = \widehat{Z}_{k-1} \bar{w}_k$\\\scriptsize Unbiased sum}{
-      \textbf{Статсумма}\\\footnotesize $\widehat{Z}_k = \widehat{Z}_{k-1} \bar{w}_k$\\\scriptsize Несмещ. сумма}
+  \bi{\textbf{Normalizer}\\\footnotesize $\widehat{Z}_k = \widehat{Z}_{k-1} \bar{\ell}_k$\\\scriptsize Unbiased sum}{
+      \textbf{Статсумма}\\\footnotesize $\widehat{Z}_k = \widehat{Z}_{k-1} \bar{\ell}_k$\\\scriptsize Несмещ. сумма}
 };
 
 % Connecting Arrows
```

### B.7 `patches/D3-mf-1623.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -1620,7 +1620,7 @@
 
 - **Non-collapse (P1(a)*).** At a certified pair $(\eta,\kappa)$ on the §5.1 feasibility frontier and batch $B\ge d+1$, the JEPA latent covariance has a positive minimum eigenvalue with the stated margin. This licenses "the representation is not rank-deficient" only when the F-J3 gate is instrumented as a minimum-diagonal check plus a covariance ceiling; the earlier median-only reading of F-J3 does not license it.
 - **Excess-risk bound (P1(b)*).** For a bounded loss $\ell:\mathcal Y\times\mathcal Y\to[0,M]$, the excess risk of any measurable predictor of $Y$ from $h$ over any measurable predictor of $Y$ from $X$ is at most $M\sqrt{2\,I(X;Y\mid h)}$. This applies to Huber, clipped-BCE and 0/1 losses in the JEPA head suite. Raw unbounded losses do not admit a distribution-free constant.
-- **SMC unnormalised unbiasedness (P2 Theorem 1).** At every finite $N_{\mathrm p}\ge 1$, and under any $\mathcal G_{j-1}$-adapted resampling schedule that keeps offspring counts mean-unbiased under a proposal absolutely continuous with the base kernel, $\mathbb E[\hat Z_M]=Z_M$. This licenses the log-weight normaliser field of the run record as an unbiased estimate of $\log Z_M$.
+- **SMC unnormalised unbiasedness (P2 Theorem 1).** At every finite $N_{\mathrm p}\ge 1$, and under any $\mathcal G_{j-1}$-adapted resampling schedule that keeps offspring counts mean-unbiased under a proposal that dominates the base kernel ($\mathsf K_j\ll\mathsf R_j$), $\mathbb E[\hat Z_M]=Z_M$. This licenses $\exp$ of the run-record field `log_normalizer_estimate` as an unbiased estimate of $Z_M$. The field itself is biased low as an estimate of $\log Z_M$ (§9, Jensen).
 - **Entropic unbalanced OT (P3(a),(b)).** Existence, uniqueness, and a two-sided sandwich of the entropic-vs-hard gap under the generalised-KL convention. This licenses the contact-plan objective and its regularisation-annealing profile.
 - **Prospective marginal control (P4(a)).** At the exact CRC threshold $\widehat\lambda=\inf\{\lambda:\widehat R_n(\lambda)\le\alpha-(B_L-\alpha)/n\}$ under the four hypotheses in [[Engine/07 Cross-Reactivity Coverage-Gap Instrument]] §4.a, the expected joint false-designable rate on an exchangeable test point is at most $\alpha$.
 
```

### B.8 `patches/D4-mf-701.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -698,7 +698,7 @@
 > [!warning] Normalized-estimator bias has no operational a-priori constant
 > The self-normalized estimator $\hat\eta_M(\varphi)=\hat\gamma_M(\varphi)/\hat Z_M$ needs two further hypotheses for consistency:
 > **(H4)** offspring counts are negatively associated in the Joag-Dev-Proschan sense [22];
-> **(H5)** offspring deviations satisfy $\sum_i\mathbb E[\Delta_i^2]\le r_{N_{\mathrm p}} N_{\mathrm p}$ with $r_{N_{\mathrm p}}=O(N_{\mathrm p}/\log N_{\mathrm p})$, in the sense of Gerber-Chopin-Whiteley 2019 [19] Theorem 1 (H2).
+> **(H5)** offspring deviations $\Delta_i=N_i-N_{\mathrm p}\bar w^{(i)}$ satisfy, for all large $N_{\mathrm p}$ and uniformly over all normalised weight vectors $\bar w$ (hence for every ordering of the particles), $\sup_{\bar w}\sum_i\mathbb E[\Delta_i^2]\le r_{N_{\mathrm p}}N_{\mathrm p}$ and $\sum_{N_{\mathrm p}}\sup_{\bar w}\mathbb P[\max_i|\Delta_i|>r_{N_{\mathrm p}}]<\infty$, for some sequence $r_{N_{\mathrm p}}=o(N_{\mathrm p}/\log N_{\mathrm p})$ (little-o), in the sense of Gerber-Chopin-Whiteley 2019 [19] Theorem 1 (H2).
 > Under (H1)–(H5), an explicit constant $c(\bar\omega,M)=4\bar\omega^{2}\sum_{j=1}^{M}\bar Z_j^{-2}$ gives
 > $|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|\le c(\bar\omega,M)\|\varphi\|_\infty/N_{\mathrm p}$
 > at defaults. In practice $c(\bar\omega,M)$ is either infinite (when the proposal-to-base weight ratio is unbounded) or astronomical (a shift of $0.5$ in a Gaussian of scale $0.5$ evaluated at $|q|\le 6$ already gives $\bar\omega\approx 2\times 10^9$). Under a resampler that satisfies (H1)–(H4) but violates (H5) at $r_{N_{\mathrm p}}=\Theta(N_{\mathrm p})$, a Bernoulli-space construction (`.xtalk/proof-p2.md` §Theorem 4) drives the realised bias to a flat $1/4$ across $N_{\mathrm p}\in\{10,\dots,10000\}$; the a-priori constant then covers the observed bias only through a continuation-semigroup factor that inflates it by roughly $6.6\times 10^{5}$. A valid a-priori constant therefore exists and is not usable as an error budget. This is proved rather than measured: the semigroup amplification the earlier constant ignored is exactly what makes any a-priori constant loose.
```

### B.9 `patches/D5-mf-709.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -706,7 +706,16 @@
 **Operative error budget.** Run $R\ge 32$ independent SMC replicates from independent seeds, form the across-replicate mean $\bar\eta=R^{-1}\sum_r\hat\eta_M^{(r)}(\varphi)$, and report the empirical standard error $\sqrt{\mathrm{Var}(\hat\eta_M)/R}$ together with a 95% percentile interval. The empirical scan on the Bernoulli construction of `.xtalk/verify-p2.py` measures $R=8$ at standard error $0.1429$ (interval still covers the target, i.e. fails to detect a $1/4$ bias), $R=32$ at $0.0499$ (excludes the target), $R=128$ at $0.0263$ (excludes the target decisively). The $R\ge 32$ floor is the measured operational minimum. Effective sample size $\mathrm{ESS}_j$ is integrand-blind (a high ESS can accompany a wildly biased estimate; Elvira-Martino-Robert 2022 [20]) and genealogy-blind (in the Bernoulli construction every $\mathrm{ESS}_j=N_{\mathrm p}$ while realised bias is $1/4$), so ESS is a diagnostic rather than an error budget.
 
 > [!warning] Resampler-law audit: systematic resampling fails (H4)
-> The registered resampling laws admitted above are multinomial, residual, stratified and systematic. On Gerber-Chopin-Whiteley 2019 [19] Theorems 1–3, multinomial, residual and stratified resamplers satisfy (H4) with $r_{N_{\mathrm p}}=O(1)$. Systematic resampling on *unordered* particles does **not** satisfy negative association (the shared uniform draw induces positive correlations between adjacent offspring counts), so the consistency guarantee of Theorem 2 does not extend to it. Consistency is recovered when the systematic step is applied after ordering particles by an $\mathcal X$-coordinate — a Koksma–Hlawka discrepancy bound then survives — but the corresponding ordering on the packed intrinsic coordinates of §1 is not registered. A run that uses systematic resampling on unordered particles must record the choice and treat its normalized estimator as diagnostic. Verification: `.xtalk/verify-p2.py` reproduces the two-index positive correlation $P(O_1{=}1,O_3{=}1)=0.5$ against $P(O_1{=}1)P(O_3{=}1)=0.25$ for $N=4$, $\bar w=(1,1,1,5)/8$.
+> The registered resampling laws admitted above are multinomial, residual, stratified and systematic. Multinomial, residual and stratified resamplers satisfy (H4) [19, Corollaries 1 and 2]. All four satisfy (H5), with different rates $r_{N_{\mathrm p}}$:
+>
+> | Law | (H4) | Order of $r_{N_{\mathrm p}}$ that (H5) needs, worst case over $\bar w$ |
+> |---|---|---|
+> | Multinomial | yes | of order $\sqrt{N_{\mathrm p}\log N_{\mathrm p}}$ (at equal weights alone, $\log N_{\mathrm p}/\log\log N_{\mathrm p}$) |
+> | Residual | yes | of order $\log N_{\mathrm p}/\log\log N_{\mathrm p}$ |
+> | Stratified | yes | bounded ($r_{N_{\mathrm p}}=2$ works) |
+> | Systematic | **no** | bounded ($r_{N_{\mathrm p}}=1$ works) |
+>
+> The second-moment half of (H5) holds with $r_{N_{\mathrm p}}=1$ for all four laws, which is why a bounded rate is sometimes quoted. The summable-tail half rules out a bounded rate for multinomial and residual resampling: at equal weights the largest multinomial offspring count grows like $\log N_{\mathrm p}/\log\log N_{\mathrm p}$, so $\mathbb P[\max_i|\Delta_i|>r]\to1$ for every fixed $r$. All four rates are $o(N_{\mathrm p}/\log N_{\mathrm p})$. Systematic resampling on *unordered* particles does **not** satisfy negative association (the shared uniform draw induces positive correlations between offspring counts), so the consistency result of `.xtalk/proof-p2.md` Theorem 2 does not extend to it. Consistency is recovered when the systematic step is applied after ordering particles by an $\mathcal X$-coordinate — a Koksma–Hlawka discrepancy bound then survives — but the corresponding ordering on the packed intrinsic coordinates of §1 is not registered. A run that uses systematic resampling on unordered particles must record the choice and treat its normalized estimator as diagnostic. Verification: `.xtalk/regression-p2res-systematic.py` reproduces the positive correlation $P(O_1{=}1,O_3{=}1)=0.5$ against $P(O_1{=}1)P(O_3{=}1)=0.25$ for $N=4$, $\bar w=(1,1,1,5)/8$.
 
 Let $W_j=\sum_{k=1}^{N_{\mathrm p}}w_j^{(k)}$. A nonfinite value or $W_j=0$ is a hard particle-degeneracy failure. When $0<W_j<\infty$, normalization and the ESS calculation are
 
```

### B.10 `patches/D5-tex-17-systematic-306.diff`

```diff
--- a/pdf/pdf/source/chapters/formal/17-uot-smc.tex
+++ b/pdf/pdf/source/chapters/formal/17-uot-smc.tex
@@ -303,7 +303,7 @@
 \item \textbf{Multinomial Resampling:} Draws $N$ ancestor indices independently from the categorical distribution $\operatorname{Multinomial}(N; W_k^1, \dots, W_k^N)$. While analytically tractable, it exhibits maximal sampling variance: $\operatorname{Var}(N_k^i \mid \mathcal{F}_{k-1}) = N W_k^i (1 - W_k^i)$.
 \item \textbf{Residual Resampling:} Allocates deterministic integer copies $\lfloor N W_k^i \rfloor$, then draws the remaining $R = N - \sum_i \lfloor N W_k^i \rfloor$ particles via multinomial sampling on residuals $N W_k^i - \lfloor N W_k^i \rfloor$. This strictly reduces variance.
 \item \textbf{Stratified Resampling:} Divides the interval $[0, 1)$ into $N$ equal strata $[(i-1)/N, i/N)$ and draws an independent uniform variable $U_i \sim \mathcal{U}[(i-1)/N, i/N)$ within each stratum to invert the cumulative weight distribution.
-\item \textbf{Systematic Resampling:} Draws a single uniform offset $U \sim \mathcal{U}[0, 1/N)$ and evaluates deterministic comb points $U_i = U + (i-1)/N$. Systematic resampling minimizes conditional variance and guarantees that $|N_k^i - N W_k^i| < 1$. Furthermore, the offspring counts satisfy negative association, suppressing catastrophic particle clustering.
+\item \textbf{Systematic Resampling:} Draws a single uniform offset $U \sim \mathcal{U}[0, 1/N)$ and evaluates deterministic comb points $U_i = U + (i-1)/N$. Systematic resampling minimizes the conditional variance of each offspring count and guarantees that $|N_k^i - N W_k^i| < 1$. Its offspring counts are not negatively associated: the shared offset can move the counts of two particles together, and the consistency of the weighted estimator then depends on the order of the particles~\cite{resampling}.
 \end{enumerate}}{Для исключения систематического смещения молекулярных оценок механизм генерации потомков обязан быть \emph{условно несмещённым}:
 \begin{equation}\label{eq:resampling-unbiasedness}
 \E\left[ N_k^i \;\Big|\; \mathcal{F}_{k-1} \right] = N W_k^i \qquad \forall i \in \{1, \dots, N\}.
@@ -313,7 +313,7 @@
 \item \textbf{Мультиномиальный ресэмплинг:} независимо разыгрывает $N$ предков из категориального распределения $\operatorname{Multinomial}(N; W_k^1, \dots, W_k^N)$. Обладает максимальной дисперсией выборки: $\operatorname{Var}(N_k^i \mid \mathcal{F}_{k-1}) = N W_k^i (1 - W_k^i)$.
 \item \textbf{Остаточный ресэмплинг:} детерминированно выделяет $\lfloor N W_k^i \rfloor$ копий, а оставшиеся $R = N - \sum_i \lfloor N W_k^i \rfloor$ частиц разыгрывает мультиномиально по остаткам. Это строго снижает дисперсию.
 \item \textbf{Стратифицированный ресэмплинг:} разбивает интервал $[0, 1)$ на $N$ равных отрезков $[(i-1)/N, i/N)$ и выбирает независимые случайные точки $U_i \sim \mathcal{U}[(i-1)/N, i/N)$ для обращения функции распределения.
-\item \textbf{Систематический ресэмплинг:} разыгрывает единственный сдвиг $U \sim \mathcal{U}[0, 1/N)$ и строит детерминированную сетку $U_i = U + (i-1)/N$. Он минимизирует дисперсию и гарантирует $|N_k^i - N W_k^i| < 1$. Числа потомков удовлетворяют свойству отрицательной ассоциации, подавляя скучивание частиц.
+\item \textbf{Систематический ресэмплинг:} разыгрывает единственный сдвиг $U \sim \mathcal{U}[0, 1/N)$ и строит детерминированную сетку $U_i = U + (i-1)/N$. Он минимизирует условную дисперсию каждого числа потомков и гарантирует $|N_k^i - N W_k^i| < 1$. Числа потомков не обладают отрицательной ассоциацией: общий сдвиг может двигать счётчики двух частиц согласованно, и состоятельность взвешенной оценки тогда зависит от порядка частиц~\cite{resampling}.
 \end{enumerate}}
 
 \begin{theorem}[\bi{Central Limit Theorem for particle observables}{Центральная предельная теорема для наблюдаемых частиц}]\label{thm:smc-clt}
```

### B.11 `patches/D6-mf-466.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -463,7 +463,7 @@
 $$
 Each is a ceiling on one variable at a fixed value of the other; the two single-variable ceilings are not simultaneously attainable at their respective maxima. A rectangle $(\eta,\kappa)\le(\eta^{\max}(\kappa=0),\kappa^{\max}(\eta=0))$ has its upper-right corner *outside* the feasible region, and picking that corner returns a negative bound. Certifying $\lambda_0$ requires a *joint* choice along the frontier.
 
-At the numerical operating regime $\tau=1$, $\delta=10^{-4}$, $d=256$, $\lambda_0=0.1$, the frontier admits $\eta^{\max}(\kappa=0)=2.67\times 10^{-3}$ and $\kappa^{\max}(\eta=0)\approx 3.16\times 10^{-3}$; the corner $(2.67\times 10^{-3},3.16\times 10^{-3})$ evaluates to bound $\approx-0.8$. The full sweep at [`.xtalk/verify-p1-sweep.csv`](.xtalk/verify-p1-sweep.csv) shows the bound is non-vacuous at $d\le 256$ and $\eta,\kappa\lesssim 10^{-3}$; at $d\ge 1024$ it demands $\eta\lesssim 10^{-4}$, near the edge of typical training precision.
+At the numerical operating regime $\tau=1$, $\delta=10^{-4}$, $d=256$, $\lambda_0=0.1$, the frontier admits $\eta^{\max}(\kappa=0)=2.67\times 10^{-3}$ and $\kappa^{\max}(\eta=0)\approx 3.18\times 10^{-3}$ (exactly $0.8999^{2}/255$); the corner $(2.67\times 10^{-3},3.18\times 10^{-3})$ evaluates to bound $\approx-0.8$. The full sweep at [`.xtalk/verify-p1-sweep.csv`](.xtalk/verify-p1-sweep.csv) shows the bound is non-vacuous at $d\le 256$ and $\eta,\kappa\lesssim 10^{-3}$; at $d\ge 1024$ it demands $\eta\lesssim 10^{-4}$, near the edge of typical training precision.
 
 **Gate consequence.** F-J3 as registered in [[Benchmarking/03 Falsifier registry]] tests *median* per-dimension variance and a rank proxy. Neither implies the minimum-eigenvalue floor of P1(a)*: on a half-collapsed representation ($d=256$, half the coordinates at variance $10^{-8}$) the median clears any reasonable floor while the true $\lambda_{\min}(\hat\Sigma)\approx 6.6\times 10^{-9}$. The tightening is registered in [[Engine/04 Interface-JEPA Predictive Layer]] §6.1.
 
```

### B.12 `patches/D6-mf-450.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -447,7 +447,7 @@
 > \lambda_{\min}(\hat\Sigma)\ \ge\ (\tau-d\eta)_+^{\,2}-\delta-\sqrt{(d-1)\,\kappa}.
 > $$
 
-The proof combines Weyl's inequality [21] with two elementary lemmas: a linear-hinge concentration $\min_i[\hat\Sigma]_{ii}\ge(\tau-d\eta)_+^{\,2}-\delta$, and the row-Gershgorin bound $\|O\|_2\le\sqrt{(d-1)\kappa}$ on the hollow off-diagonal $O$ (tighter than the Frobenius bound $\sqrt{d\kappa}$ by a factor $\sqrt{(d-1)/d}$). Executable verification is at [`.xtalk/verify-p1.py`](.xtalk/verify-p1.py) and its sweep record at [`.xtalk/verify-p1-sweep.csv`](.xtalk/verify-p1-sweep.csv).
+The proof combines Weyl's inequality [21] with two elementary lemmas: a linear-hinge concentration $\min_i[\hat\Sigma]_{ii}\ge(\tau-d\eta)_+^{\,2}-\delta$, and a trace argument on the hollow off-diagonal $O$: its eigenvalues sum to zero, so $\|O\|_2\le\sqrt{(d-1)/d}\,\|O\|_F\le\sqrt{(d-1)\kappa}$ (tighter than the Frobenius bound $\sqrt{d\kappa}$ by a factor $\sqrt{(d-1)/d}$). The row-Gershgorin bound gives only $\sqrt{d(d-1)\kappa}$. Executable verification is at [`.xtalk/verify-p1.py`](.xtalk/verify-p1.py) and its sweep record at [`.xtalk/verify-p1-sweep.csv`](.xtalk/verify-p1-sweep.csv).
 
 (H3) is necessary. $\hat\Sigma$ has rank at most $B-1$; at $B\le d$ the minimum eigenvalue is zero identically and no positive bound can hold, so any use of P1(a)* on batches smaller than $d+1$ is inadmissible.
 
```

### B.13 `patches/X1-mf-702.diff`

```diff
--- a/documentation/Engine/00 Mathematical Foundations.md	
+++ b/documentation/Engine/00 Mathematical Foundations.md	
@@ -699,9 +699,9 @@
 > The self-normalized estimator $\hat\eta_M(\varphi)=\hat\gamma_M(\varphi)/\hat Z_M$ needs two further hypotheses for consistency:
 > **(H4)** offspring counts are negatively associated in the Joag-Dev-Proschan sense [22];
 > **(H5)** offspring deviations satisfy $\sum_i\mathbb E[\Delta_i^2]\le r_{N_{\mathrm p}} N_{\mathrm p}$ with $r_{N_{\mathrm p}}=O(N_{\mathrm p}/\log N_{\mathrm p})$, in the sense of Gerber-Chopin-Whiteley 2019 [19] Theorem 1 (H2).
-> Under (H1)–(H5), an explicit constant $c(\bar\omega,M)=4\bar\omega^{2}\sum_{j=1}^{M}\bar Z_j^{-2}$ gives
-> $|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|\le c(\bar\omega,M)\|\varphi\|_\infty/N_{\mathrm p}$
-> at defaults. In practice $c(\bar\omega,M)$ is either infinite (when the proposal-to-base weight ratio is unbounded) or astronomical (a shift of $0.5$ in a Gaussian of scale $0.5$ evaluated at $|q|\le 6$ already gives $\bar\omega\approx 2\times 10^9$). Under a resampler that satisfies (H1)–(H4) but violates (H5) at $r_{N_{\mathrm p}}=\Theta(N_{\mathrm p})$, a Bernoulli-space construction (`.xtalk/proof-p2.md` §Theorem 4) drives the realised bias to a flat $1/4$ across $N_{\mathrm p}\in\{10,\dots,10000\}$; the a-priori constant then covers the observed bias only through a continuation-semigroup factor that inflates it by roughly $6.6\times 10^{5}$. A valid a-priori constant therefore exists and is not usable as an error budget. This is proved rather than measured: the semigroup amplification the earlier constant ignored is exactly what makes any a-priori constant loose.
+> Under (H1)–(H5), an earlier revision gave the explicit constant $c(\bar\omega,M)=4\bar\omega^{2}\sum_{j=1}^{M}\bar Z_j^{-2}$ in the bound
+> $|\mathbb E[\hat\eta_M(\varphi)]-\eta_M(\varphi)|\le c(\bar\omega,M)\|\varphi\|_\infty/N_{\mathrm p}$.
+> That bound is false. Take $\mathsf K_j=\mathsf R_j=\mathrm{id}$ on $\{0,1\}$, $G_j(1)=1$, $G_j(0)=\tfrac12$ for $j\le M=12$, $\mathbb P(X_0{=}1)=2^{-12}$, $N_{\mathrm p}=4096$ and multinomial resampling, which satisfies (H1)–(H5). The bias of $\hat\eta_M(\mathbf 1_{\{1\}})$ is at least $0.13$ (`.xtalk/regression-p2t3-sol.py`), and the constant gives $0.042$. In practice $c(\bar\omega,M)$ is either infinite (when the proposal-to-base weight ratio is unbounded) or astronomical (a shift of $0.5$ in a Gaussian of scale $0.5$ evaluated at $|q|\le 6$ already gives $\bar\omega\approx 2\times 10^9$). Under a resampler that satisfies (H1)–(H4) but violates (H5) at $r_{N_{\mathrm p}}=\Theta(N_{\mathrm p})$, a Bernoulli-space construction (`.xtalk/proof-p2.md` §Theorem 4) drives the realised bias to a flat $1/4$ across $N_{\mathrm p}\in\{10,\dots,10000\}$; the a-priori constant then covers the observed bias only through a continuation-semigroup factor that inflates it by roughly $6.6\times 10^{5}$. A valid a-priori constant therefore exists and is not usable as an error budget. This is proved rather than measured: the semigroup amplification the earlier constant ignored is exactly what makes any a-priori constant loose.
 
 **Operative error budget.** Run $R\ge 32$ independent SMC replicates from independent seeds, form the across-replicate mean $\bar\eta=R^{-1}\sum_r\hat\eta_M^{(r)}(\varphi)$, and report the empirical standard error $\sqrt{\mathrm{Var}(\hat\eta_M)/R}$ together with a 95% percentile interval. The empirical scan on the Bernoulli construction of `.xtalk/verify-p2.py` measures $R=8$ at standard error $0.1429$ (interval still covers the target, i.e. fails to detect a $1/4$ bias), $R=32$ at $0.0499$ (excludes the target), $R=128$ at $0.0263$ (excludes the target decisively). The $R\ge 32$ floor is the measured operational minimum. Effective sample size $\mathrm{ESS}_j$ is integrand-blind (a high ESS can accompany a wildly biased estimate; Elvira-Martino-Robert 2022 [20]) and genealogy-blind (in the Bernoulli construction every $\mathrm{ESS}_j=N_{\mathrm p}$ while realised bias is $1/4$), so ESS is a diagnostic rather than an error budget.
 
```

