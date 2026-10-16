# figS_ladder: panel b (capital path)

Source: `figures/alt/src/figS_ladder.py`, `figures/web/figs/figS_ladder.html`, `figures/web/notes/figS_ladder.md`, `figures/out/figS_ladder.png`, caption `figures/captions/figS_ladder.md`. Panel a (the Clopper-Pearson endpoint against failures) moves to `fig_evidence` and is not covered here.

## b. Capital path of four points: a table of $e_t$ and $E_t$

Place: `s03-evidence-gates.md`, after the paragraph that ends "...The registered gates read fixed-horizon statistics only. F-AV and F-J7 test the sequential code on simulated streams and are diagnostics." (line 45). That paragraph already says "Factors 1.2, 0.8 and 1.1 give the capital path 1.2, 0.96 and 1.056" and names the contract (line 43) and the e-BH step. The table adds $E_0=1$ and puts the factors and the capital side by side. New table key `tab_s03_capital`.

Markdown:

```markdown
| Step $t$ | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Factor $e_t$ | none | 1.2 | 0.8 | 1.1 |
| Capital $E_t$ | 1 | 1.2 | 0.96 | 1.056 |

::: {custom-style="Table Caption"}
{{TAB:tab_s03_capital}} Capital path of the worked example, calculated as $E_3=1.2\times0.8\times1.1=1.056$. The factors are chosen from $\mathcal F_{t-1}$ and satisfy $\mathrm{E}_P[e_t\mid\mathcal F_{t-1}]\le1$. The product is an arithmetic trace, and the validity comes from this condition.
:::
```

The two boxes of the panel ("Terminal e-values", "one per declared null", then "e-BH", "under theorem conditions") are one sentence in the same paragraph (line 45: "A family of valid terminal e-values may enter the e-BH procedure under that procedure's conditions"). A list is not needed.

Check lines:

- Capital path $1,\,1.2,\,0.96,\,1.056$: `alt/src/figS_ladder.py:98-100` (`factors = [1.2, 0.8, 1.1]`, `cumprod([1.0] + factors)`, asserted $E_3=1.056$ and $E_2=0.96$); labels at 112-114; html (plot layer `web/plots/figS_ladder.py`).
- $e_1=1.2$, $e_2=0.8$, $e_3=1.1$ under $t=1,2,3$; $t=0$ has no $e$: `figS_ladder.py:108` (`"$t=0$"` has no factor line).
- $E_0=1$: the path starts at 1 (`figS_ladder.py:99`, reference line at 103); the same fact is in s03 line 43 ("with $E_0=1$").
- $E_3=1.2\times0.8\times1.1=1.056$: `figS_ladder.py:118`; html:53-54.
- Contract $\mathrm{E}_P[e_t\mid\mathcal F_{t-1}]\le1$ and "$\mathcal F_{t-1}$ chooses stake": `figS_ladder.py:94-96,116-117`; html:42,51-52.
- "Arithmetic trace; validity comes from the contract": `figS_ladder.py:120`; html:55. Matches s03 line 45 ("The arithmetic is a trace, and the validity comes from the conditional-expectation condition").

Flag: s03 line 43 refers to "Supplementary Figure S6c and d". When panel a moves and panel b becomes the table, that pointer changes.
