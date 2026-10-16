# fig_training: buckets and one update

Source: `figures/alt/src/fig_training.py`, `figures/web/figs/fig_training.html`, `figures/web/notes/fig_training.md`, `figures/out/fig_training.png`, caption `figures/captions/fig_training.md`. Both panels (buckets, one distributed update). The stage chain of the old panel a is already gone from the alt and web versions.

## 1. Table of buckets: already in section 206, nothing to write

Section 206 holds the table `tab_206_batch` (lines 30 to 34). Every row of the figure is in it, with the same numbers and one more column.

| Figure row (alt script line 21, config `buckets`) | Row of `tab_206_batch` (206 line) |
|---|---|
| Up to 300 residues: 8 x 3 x 2 = 48 | up to 300, padded 300, microbatch 8, steps 3, ranks 2, 48 (line 32) |
| Up to 400 residues: 6 x 4 x 2 = 48 | 301 to 400, padded 400, microbatch 6, steps 4, ranks 2, 48 (line 33) |
| Up to 500 residues: 4 x 6 x 2 = 48 | 401 to 500, padded 500, microbatch 4, steps 6, ranks 2, 48 (line 34) |

The sentence "Both ranks use one bucket per update" (alt script line 52) is in 206 line 28 ("Every update uses 48 complexes from one bucket ... All ranks obtain the same bucket"). The product 2 m a = 48 is in 206 line 28.

One wording difference. The figure labels the second and third rows "Up to 400" and "Up to 500". The table gives the disjoint ranges 301 to 400 and 401 to 500. The table is the precise one.

## 2. The update, skip and moving-average rules as a numbered list

Place: `206-cycle1-training.md`, after the paragraph "Non-finite gradients." (line 42) and before "Mixed precision." The prose in lines 26, 40 and 42 already says every rule. The list puts them in the order of the figure. If the author keeps only the list, lines 40 and 42 can be shortened.

Markdown:

```markdown
**One update.** Here $k$ is the number of accumulation steps of the drawn bucket, 3, 4 or 6 ({{REF:tab_206_batch}}).

1. Draw one bucket. Each rank takes its own slice of the 48 indices.
2. Run microsteps 1 to $k-1$ without gradient exchange. Divide each microstep loss by 48.
3. Run the last microstep and sum the gradients over the two ranks in FP32.
4. Clip the global norm to 1. Every rank checks that its gradient is finite, and the ranks share one flag.
5. If every gradient is finite, take the AdamW step and advance the step count. The moving average is initialised at successful update 1,001 and updated with decay 0.999 afterwards.
6. If any gradient is not finite, skip the update on every rank, clear the gradients and restore the random state. Three skips in a row stop the run.
```

Check lines:

- "Draw bucket; each rank takes a slice": `alt/src/fig_training.py:59`; `web/figs/fig_training.html:37`. Slice of the 48 indices: 206 line 28.
- "Microsteps 1 to k-1: loss / 48, no_sync": `fig_training.py:60`; html:38. "without gradient exchange": 206 line 40 ("run without synchronisation").
- "Last microstep: FP32 gradient sum": `fig_training.py:61`; html:39. "over the two ranks": caption line 1 ("sums gradients over the two ranks in FP32").
- "Clip global norm to 1; finite check on every rank": `fig_training.py:62`; html:40. "the ranks share one flag": 206 line 42; caption line 1.
- "All finite: AdamW step; increment step; EMA after step 1000": `fig_training.py:70`; html:47. Update 1,001 and decay 0.999: caption line 1; 206 line 26; config keys `ema_start` 1000, `ema_decay` 0.999.
- "Any not finite: skip update, clear gradients, restore RNG": `fig_training.py:71`; html:48. "on every rank": caption line 1; 206 line 42.
- "k = 3, 4 or 6; three skips in a row stop the run": `fig_training.py:77`; html:53; 206 line 42.

Flags:

- The figure says "EMA after step 1000". The precise rule is 206 line 26 and the caption: the copy is taken at successful update 1,001. The list uses the precise form.
- Section 206 line 3 says "panel b the length buckets and panel c one distributed update". After the change the figure holds no stage panel, so the panel letters in that sentence change.
