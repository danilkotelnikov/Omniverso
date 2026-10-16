# fig_evidence_g, grammar G (2026-10-16; reworked for the type ladder and word limits of the same evening)

Files: `web/figs/fig_evidence_g.html`, `web/plots/fig_evidence_g.py` (+ `.svg`), `web/tables/fig_evidence.md`, output `web/out/fig_evidence_g.{html,pdf,png}`. Build: `py -3 -B manuscript/figures/web/plots/fig_evidence_g.py`, then from `figures/web` `node build.mjs fig_evidence_g 178 design_tokens_E.json`. 178 x 126.5 mm (E page 178 x 143.8), three panels. No ChimeraX group: the figure has no structure, so there is no `struct/render_fig_evidence.py`.

## Message

The evaluation design splits records by component and by date, dates every comparison against one cut-off T*, and decides a gate by an exact upper bound, not by a point estimate.

## What each panel shows, and from what

| Panel | Picture | Data |
|---|---|---|
| a | Titled "Proposed component split". The toy component graph: ten records in three components, each link written with its axis id A1 to A4, an arrow from each component to its bin, the same records drawn in the bin (Training 4, Calibration 3, Test 3). | Computed toy. Records, links and axis ids are those of `alt/src/fig_evidence.py` (assert: ten records). The counts per bin follow from the drawn components; the figure states no record count. |
| b | A date matrix on one axis, 2021-01-01 to 2027-01-01. Row 1, "Proposed PDB split", is one bar cut at T* = 2025-01-01 (grey "Eligible before exclusions", violet "Temporal holdout"). Rows 2 to 5 are the four published panels, each with its name and a short date rule (training cut-off, deposit window, released before, deposits up to); dot = one date, bar = deposit window, arrow = open start. One named vertical rule and a violet band right of it. | Dates parsed as ISO dates from the alt script and checked as there: Fromm et al. 2021-09-30; FoldBench 2023-01-13 to 2024-11-01; Origin-1 2024-01-01 (compared with `ledger/landscape.json`, entry "training structures before"); SNAC-DB up to 2025-03-31; rows sorted by first date; the FoldBench window ends before T*, the SNAC-DB date is after. Section 204 states T* and "by PDB deposition date". |
| c | The exact upper bound against the number of failures k = 0 to 30 of n = 200 (solid vermillion, "95% exact upper bound 0.131" at k = 18), the point estimate k/n (dotted blue), the ceiling 0.10 (dashed, named inside the plot). Labelled "Hypothetical example; no observed failures" and "example gate fails". | Computed, as in panel a of `figS_ladder` (same lines): one-sided Clopper-Pearson endpoint Beta^-1(0.95; k+1, 200-k). Asserts: 18/200 = 0.09, upper endpoint 0.1305 (0.131), ceiling above the estimate and below the endpoint, largest clearing count 12. |

Panel c replaces panel d (number line and verdict box) of the E page and panel a of `figS_ladder`. The plate `figS_ladder` can lose its panel a; its panel b (sequential trace) is not in this figure.

## Claim boundary (the one footnote line, 7 words)

"Toy records. No Omniverso output is shown." Panel a is titled "Proposed component split" and panel c "Hypothetical example; no observed failures", so neither the filled bins nor the 18 failures read as an executed split or a result; the caption must say that the dates are as the sources report them and that the example is not a result.

## The time-split bar (no published precedent)

R4 (rule 15) found no paper that draws the held-out split itself; the nearest forms are a funnel as a stacked bar with counts (Germinal Fig 1D, Chai-2 Fig 1b to c) and named reference lines (Absci, JAM Fig 2). Designed simply: one bar on the same date axis and under the same vertical rule as the published panels, so that this work and the four sources read as rows of one matrix (R1 rule 8, R4 rule 15). Row label "Proposed PDB split", left segment grey "Eligible before exclusions", right segment violet "Temporal holdout"; the rule is named "T* = 2025-01-01". Both ends are pointed, because the manuscript states no first or last date (same convention as the open start of SNAC-DB). The manuscript states no record counts for the split, so the bar carries dates only. The violet is the violet of the Test bin in panel a (the test partition is deposited on or after T*, section 204). The left segment says only that a record deposited before T* is not removed by the date rule. It does not say that every earlier record enters training or calibration: section 204 also removes benchmark keys, whole components and records that fail the other checks, and "This is the protocol of the full system" (the base-model support code applies the temporal rule and two local checks).

## Rework of the evening (binding limits of the author)

1. Type: panel letters 9 pt (a local `<style>` on the page, the kit still sets 8 pt); names, T*, bin titles, bar texts and the two example lines 7.5 pt bold; labels 7 pt; dates, ticks, years and the footnote 6.55 pt (matplotlib 6.55 and 7.05 so that the PDF does not round under the floor); maths 8.4 pt. PDF sizes: 6.55, 7.0, 7.04, 7.5, 8.4, 9.0 pt, nothing smaller. Where the larger type did not fit, content was removed (below), not shrunk.
2. Words (PyMuPDF tokens in the PDF): 104 in all. Of these 18 are tick numbers, 3 panel letters, 10 link ids (A1 to A4), 6 date tokens, 8 value or symbol tokens (0.10, 0.131, 0.09, 200, k, n, two "="), and 59 words ("95%" counted as a word). Longest label 6 tokens ("failures k of n = 200"), footnote 7 words. Removed from the figure: the sentence under the graph, the key of names and thresholds, the second line of every row label (date rules), "Calendar year", "(proportion of domains)", "one-sided 95% exact", the divide at 12 and 13 failures with its two region labels, the verdict line "Upper bound above ceiling" and the Beta parameters, "18 failures in 200 domains", the direction arrow text of the x axis, "published dates" in the footnote (to keep 60 words after the review additions below). All of it is in `tables/fig_evidence.md` (Tables 4 to 6) or in the caption text below.
3. Colours: no new hex. The page uses `#111111` (ink) only; the plot layer reads the families grey (fill `#EEEEEE`, edge `#6B6B6B`) and violet (fill `#D8C4F2`, edge `#7B4FC4`) and the rule `#8A8A8A`, line `#222222`, guide `#777777` from `design_tokens_E.json`, the Okabe-Ito blue, vermillion and black, and white. The holdout band is the violet fill at 45 % opacity (an alpha on the E fill, not a new colour); the row separators are the rule colour at 50 %.
4. Apricot is gone from this figure. The holdout and the Test bin are violet (alias "complex" in the tokens, used only in the supplementary plates `figS_uot`), so apricot stays the epitope of the structure figures. Hue families now: grey, violet, plus the two data colours.

## Review fixes (independent overclaim read, Astra)

1. The row "This work" and the bins could read as an executed four-axis split. Now: panel title "Proposed component split"; row "Proposed PDB split"; left segment "Eligible before exclusions" (it no longer says "Training, calibration"). Section 204 separates the protocol of the full system from the narrower checks of the base-model support code; the caption must keep that.
2. Each published row carries a short date rule next to its name, taken from the E page and the alt script: Fromm et al. "training cut-off" (alt: training cut-off, all methods), FoldBench "deposit window" (target deposit window), Origin-1 "released before" (training entries released before), SNAC-DB "deposits up to" (public benchmark deposits up to). The suggested "deposited through" was not used, because the alt script and section 204 say "up to" (31 March 2025). The full rules are in Table 5 and in the caption text below.
3. Panel c: "Hypothetical example; no observed failures", "example gate fails", "95% exact upper bound 0.131". The level is one-sided 95%: alpha = 0.05 and the quantile 0.95 in the alt script (Beta quantile 0.95, parameters 19 and 182); "one-sided" moved to the caption.

## Caption text (words that left the figure; for the caption owner)

Suggested lead: **The evaluation design controls leakage, dates its comparisons and fixes the record of a gate before any outcome.**
**a,** Proposed split (the full-system protocol; the base-model code applies the temporal rule and two local checks). Records linked on any of four axes (A1 antigen sequence, A2 antigen structure, A3 epitope residues, A4 CDR-H3; thresholds in Table 4) form one component; a component goes wholly to training, calibration or test (schematic, ten toy records). **b,** The proposed temporal cut at T* = 2025-01-01 by PDB deposition date (records on or after it form the temporal holdout; earlier records stay eligible before the other exclusions), and the dates of four published panels, as the sources report them: Fromm et al., training cut-off, all methods; FoldBench, target deposit window; Origin-1, training entries released before; SNAC-DB, public benchmark deposits up to (dot, one date; bar, deposit window; arrow, open start; Table 5). **c,** Hypothetical example, not a result; no failures were observed: 18 failures in 200 domains would give a point estimate of 0.09 and a one-sided 95% exact upper bound of 0.131 (Beta quantile 0.95, parameters 19 and 182), above the ceiling of 0.10, so the gate in the example fails; the ceiling is cleared only by 12 or fewer failures. Failure rate is the proportion of domains. The validation levels are in Table 1, the items of a comparison and the claim boundary in Table 2, the record fields in Table 3. CDR-H3, third heavy-chain complementarity-determining region; TM-score, template-modelling score.

## Panel titles dropped (for the caption)

- a: Four axes join records into components
- b: Published panels sit on different dates
- c (old d of the E page): A claim needs its matching level (now Table 1)
- d (E page, now c): The record is fixed before any outcome (the eight symbol boxes are Table 3). A title that fits the plot: "A gate compares an exact upper bound with a ceiling" (alt notes).

## Content that moved out of the figure (exact text in `tables/fig_evidence.md`)

| Content | Where |
|---|---|
| Six validation levels with evidence text, base-model coverage, groups and legend | Table 1 |
| Items a comparison must name; claim boundary (computational proxies against assay-family claims) | Table 2 (from `alt/notes/fig_evidence.md`) |
| Eight fields of a fixed-horizon record | Table 3 (same source) |
| Names and thresholds of A1 to A4 | Table 4, or the existing `tab_204_axes` |
| Date rule of each row of panel b | Table 5 (also `tab_213_panels`) |
| Axis words, curve names, example wording, verdict box, the 12-or-fewer statement | Table 6 and the caption text above |

Panel letters against section 213 (not edited here): text c (items of a comparison) becomes Table 2, text d (six levels) becomes Table 1, text e (fixed-horizon record) becomes panel c and Table 3, text f (claim boundary) becomes Table 2. Text a and b stay. The caption of `captions/fig_evidence.md` must be rewritten as above.

## Grammar decisions

- Rule 9 matrix: panel b has the same drawing in every row (name column, date above the mark, mark on the row line, one axis), the cut-off named as a rule inside the plot. Panel c names the ceiling inside the plot, prints 0.131 and 0.09 at the marks, and carries the direction in the axis title ("lower is better").
- Rule 10: the four dash styles of the alt graph are gone; each link carries its axis id as text. Panel c uses three line styles (solid, dotted, dashed), each named at its mark or inside the plot.
- Marker rule: no computer or flask marker. The figure has no laboratory data; the dates are published computational benchmark dates and the bound is a calculation.
- Colour is never alone: bins, bar segments and curves carry text.

## QA

`py -3 -B manuscript/figures/web/qa_fig.py fig_evidence_g` (the type mark in the file still reads 5.6 pt; I checked the 6.5 pt floor on the PDF directly):

```
figure            ink %  cells %  band %  blank %  type pt  render mm  words  size mm
fig_evidence_g     13.2     12.9     2.4      4.3      6.5          -    104  178.1 x 126.7
                     ok       ok      ok       ok       ok        n/a
```

PDF: one page, no images, fonts Arial-BoldMT, Arial-ItalicMT, ArialMT only, smallest text 6.55 pt, no overlapping words (PyMuPDF word boxes). `overflowingCards` empty, `errors` empty. Seven build rounds (two after the review); the first failed the blank mark (9.9 %: the empty upper left of the plot and the gap under panel b), fixed by moving the plot up and putting the two example lines in the upper left of the plot. Looked at the PNG three times.

## Kit requests, open points

- Kit: `.letter b` is 8 pt in `kit.css`; the page overrides it to 9 pt locally. `f.state` has no fill colour, so the bins are drawn in the plot layer (grey and violet cards with the kit radius). The qa_fig type mark should become 6.5.
- The plot layer and the page share constants by copy (`X0`, `X1`, `PX`, `PT`, `PH`, `YMAX` and so on); the page recomputes the date positions from ISO dates.
- Open: the reading of the left segment of the time-split bar; the removal of the key and the date rules from the figure makes panels a and b depend on Tables 4 and 5 and the caption; "gate fails" is the shortened verdict ("Upper bound above ceiling: gate fails." is in Table 6); the independent overclaim read and the fresh-eyes pass of grammar rule 25 are not done here.
- The PDF page is 178.14 x 126.7 mm (Chrome page rounding).
