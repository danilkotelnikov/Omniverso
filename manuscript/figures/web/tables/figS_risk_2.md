# figS_risk_2: panels e and f

Source: `figures/alt/src/figS_risk_2.py`, `figures/web/figs/figS_risk_2.html`, `figures/web/notes/figS_risk_2.md`, `figures/out/figS_risk.png`, caption `figures/captions/figS_risk.md`. Panel d (marginal gain against coverage) stays a picture. R3 asks for lists in the caption. A caption can carry them only while the panel letters e and f stay on the plate. If the two panels are removed, the same lists go into the text at the places named below.

## e. Exact size, feasibility, solver status: a list

Place: caption of the new plate figS_risk_2, or `212-selection-and-decisions.md` after the paragraph "Outcomes." (line 49). The text of line 39 to 49 gives the constraints and the four outcomes in words. The status names are written there only as descriptions. The names themselves are not in section 212.

Markdown:

```markdown
**e,** The selection maximises $F_{\mathrm{cov}}(\mathcal B)=\sum_j w_j\log\big(1+\sum_{X\in\mathcal B}p_j(X)\big)$ in three parts, in this order:

1. Exact size $|\mathcal B|=N$, set before scoring.
2. Hard feasibility: self-risk, collision, format and assembly.
3. Solver status: `OPTIMAL`, `FEASIBLE_WITH_GAP`, `INFEASIBLE_PORTFOLIO` or `UNKNOWN`.
```

Check lines:

- $F_{\mathrm{cov}}(\mathcal B)=\sum_jw_j\log(1+\sum_{X\in\mathcal B}p_j(X))$: `alt/src/figS_risk_2.py:87-88`; `web/figs/figS_risk_2.html:32`. Same formula in 212 lines 33 to 35, with $n_T$ as the upper limit of the sum.
- "Exact size $|\mathcal B|=N$, set before scoring": `figS_risk_2.py:91`; html:34.
- "Hard feasibility" and "self-risk · collision · format · assembly": `figS_risk_2.py:92`; html:35. Same four constraints in 212 line 41.
- "Solver status", "OPTIMAL · FEASIBLE_WITH_GAP", "INFEASIBLE_PORTFOLIO · UNKNOWN": `figS_risk_2.py:93`; html:36. The same four names are in `documentation/Engine/11 Parameter Lock v1.md:234` and `documentation/Engine/07 Cross-Reactivity Coverage-Gap Instrument.md:643-649`, in the order of the four outcomes of 212 line 49.
- The arrows run from size to feasibility to status: `figS_risk_2.py:94-95`. That is the reason for "in this order".

## f. Signed losses and the worked example: a list and one line

Place: caption of the new plate figS_risk_2, or `210-judging-and-specificity.md` after the paragraph "Losses." (the paragraph that ends at line 62, "The weights are non-negative and sum to one within each sign ..."). Section 210 defines $\ell_f$ and $\ell_r$ (line 58) and the panel $\Pi$ (line 51). It has no worked example with numbers.

Markdown:

```markdown
**f,** Signed losses of one candidate $X$:

- Candidate $X$: construct fixed.
- Signed panel $\Pi$: required and forbidden members.
- Pair oracle: assay-mapped. It reads $X$ and $\Pi$ and feeds the signed losses.
- Signed losses: $\ell_r$ and $\ell_f$.
- Generic PSR: separate field.

Worked example with 3 forbidden and 2 required members: $\ell_f=0.3+0.2=0.5$ and $\ell_r=0.3$.
```

Check lines:

- "Candidate $X$", "construct fixed": `figS_risk_2.py:105`; html:46.
- "Signed panel $\Pi$", "required · forbidden": `figS_risk_2.py:103`; html:44.
- "Pair oracle", "assay-mapped": `figS_risk_2.py:106`; html:47. Arrows from the candidate and from the panel into the oracle, and from the oracle to the losses: `figS_risk_2.py:108-110`.
- "Signed losses", $\ell_r\cdot\ell_f$: `figS_risk_2.py:107`; html:48.
- "Generic PSR", "separate field": `figS_risk_2.py:104`; html:45. Section 210 line 53 defines the readout $o_{\mathrm{PSR}}(X)$ as a candidate-level readout kept apart from the pair readout.
- "Worked example, 3 forbidden and 2 required: $\ell_f=0.3+0.2=0.5$, $\ell_r=0.3$": `figS_risk_2.py:112-114`; html:53-55. Computed at `figS_risk_2.py:33-35` (weights 0.5, 0.3, 0.2 with indicators 0, 1, 1 for forbidden members; 0.7, 0.3 with indicators 0, 1 for required members). The figure prints only the sums, and so does the line above.
