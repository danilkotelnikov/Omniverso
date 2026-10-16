# Tables, equation blocks and caption lists for the demoted panels

One file per old figure key. Each item gives the source panel, the place in the manuscript, the exact markdown and a check line for every string and number (file and line). No section file was edited. Table keys are proposals. Verdicts follow `ledger/figure-research/R3.md` section 6.3 and `R5.md` answer 2.

## Items

| File | Panel | Form | Place | New key | Already in the text |
|---|---|---|---|---|---|
| `fig_training.md` | buckets | table | none needed | none | all three rows and every column are in `tab_206_batch` (206 lines 30 to 34) |
| `fig_training.md` | one update | numbered list | 206 after "Non-finite gradients." (line 42) | none | every rule in prose (206 lines 26, 40, 42) |
| `figS_math_1.md` | a | sentence and equation | 202 after the masks paragraph (line 23) | none | sums named, not written (202 line 23) |
| `figS_math_1.md` | b | table | s01 Notation, after `tab_s01_notation` | `tab_s01_shapes` | no |
| `figS_math_2.md` | a | equation block | s01 S1.7, after line 509 | none | no |
| `figS_math_2.md` | b | equation block | s01 S1.7, after the block of a | none | no |
| `figS_math_3.md` | b | equation block | 205 after line 33 | none | all numbers in 205 lines 27 and 33 |
| `figS_math_3.md` | c | caption sentence | none needed in text | none | 205 line 47 has it, with a pointer to drop |
| `figS_math_3.md` | d | 2 x 2 table | 202 after line 81 | `tab_202_dimension` | counts in 202 line 81, formulas in lines 77 to 79 |
| `figS_density.md` | b | equation block | s01 S1.3 after line 169 | none | theorem 3.5 proves it in general (s01 lines 162 to 167) |
| `figS_density.md` | c | caption sentence | caption of the new plate | none | 205 lines 115 and 117 |
| `figS_density.md` | d | caption text | caption of the new plate | none | the estimator is in 205 line 117; the numbers 8, -6, 1 are in no section |
| `figS_ladder.md` | b | 3 x 4 table | s03 after line 45 | `tab_s03_capital` | path in s03 line 45, $E_0=1$ in line 43 |
| `figS_risk_1.md` | a | table | 212 after line 27 | `tab_212_families` | the three formulas in 212 lines 16, 21, 27 |
| `figS_risk_1.md` | b | caption sentence | caption of the new plate | none | 212 line 19; s01 line 378 |
| `figS_risk_2.md` | e | list | caption of the new plate, or 212 after line 49 | none | constraints in 212 line 41, outcomes in line 49; status names are not in 212 |
| `figS_risk_2.md` | f | list and one line | caption of the new plate, or 210 after line 62 | none | $\ell_f$, $\ell_r$ in 210 line 58; the worked numbers are in no section |
| `figS_uot_1.md` | a | numbered list and equation | 207 after line 33 | none | $C_{\mathrm{pred}}$, $\Gamma^{(0)}$, $\Gamma^{\star}$ in 207 line 25; factorisation differs (see flags) |
| `figS_uot_1.md` | c | one-row table | s01 S1.4 after line 217 | `tab_s01_uot_terms` | objective in s01 line 215; the numbers are in no section |
| `figS_uot_2.md` | d | equation block and caption lines | s01 S1.4 after line 217 | none | the formula is in no section (207 line 31 names the idea) |
| `figS_uot_2.md` | e | caption sentence | caption of the new plate or after the block of d | none | no |

`fig_modules_2` is handled by another agent. `figS_math_2` has the panels a, b and c only, so there is no panel d. `figS_ladder` panel a moves to `fig_evidence` and is not covered.

Where R3 says "caption" for a panel that is no longer drawn (risk_2 e and f, uot_2 d, density c and d), a caption list refers to nothing on the plate. Each file gives a body place as well.

## Rule for symbols

The figure's symbols are kept. Four substitutions follow the manuscript's fixed notation, and each is named in its check lines.

- Transpose: $^{\top}$ for the figure's $\mathsf{T}$ in `figS_math_2` a.
- Target velocity: $b_u$ for the figure's $v_{\mathrm{target}}$ in `figS_math_3` b (205 line 31).
- UOT objective in the table caption: the notation of s01 line 215 in `figS_uot_1` c.
- `figS_density` b keeps the figure's $b$ for the velocity and says in one clause that Theorem 3.5 calls it $v$.

## Flags for the author

1. The factorisation in `figS_uot_1` a (integral over $\Gamma$) is not the equation in 207 lines 7 to 9 (integral over $C_{\mathrm{pred}}$ with a chemistry gate). One of them has to give way.
2. `figS_density` b: the letter $b$ is the velocity in the figure and the SDE drift in Theorem 3.5.
3. `fig_training`: the figure says "EMA after step 1000". The precise rule is 206 line 26 and the caption: initialised at successful update 1,001. The list uses the precise form. The figure labels the buckets "Up to 400" and "Up to 500", the table gives 301 to 400 and 401 to 500.
4. `figS_math_1` b: $C$ is a contact table in the figure and the cost matrix in `tab_s01_notation`.
5. `figS_uot_1` c: the rounded terms add to 0.16925. The figure's total 0.16926 is the sum of the unrounded terms (checked: 0.1692596). The caption of the table says so.
6. `figS_math_3` d: the 2 x 2 table has one empty cell, the unanchored count for 20 transported residues, because the figure gives none and the unanchored profile needs $e=m$.

## References that the demotion makes stale

- 206 line 3: panels a to c of {{REF:fig_training}} (the figure now has two panels).
- 202 lines 3, 25, 81: {{REF:fig_state}}a to c (panel c moves).
- 205: pointers to panels a to d of {{REF:fig_flow}}, including line 47 "(panel c of {{REF:fig_flow}})".
- s01 lines 211 and 503: {{REF:figS_math}}, {{REF:figS_uot}}, {{REF:figS_guidance}}.
- s03 line 43: "Supplementary Figure S6c and d".
