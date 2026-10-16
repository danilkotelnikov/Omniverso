# figS_sel_i (replaces figS_sel_g; palette G, grammar H, concept picture instead of mathematics)

Files: `web/figs/figS_sel_i.html`; output `web/out/figS_sel_i.G.{html,pdf,png}`; demoted content `web/tables/figS_sel_i.md`. Build: `node build.mjs figS_sel_i 178 design_tokens_G.json` from `figures/web`. Size 178 x 155 mm. No plot script: the page draws everything (kit block grammar for row a, plain SVG glyphs for cards, bars, antigen and circles, in one SVG layer below the text). No raster in the PDF, no structure render. `figS_sel_g` is untouched.

## Message (one sentence)

The full system (designed, not implemented) scores every candidate in several plausible worlds with a cautious combined score, then picks a fixed number N of designs together so that top scores crowding one epitope do not leave another uncovered, and each design is judged by whether it touches the requested epitope.

## Ten-second test (60 % size PNG)

A stranger would say: "A pool of scored designs is scored in several worlds, then N are picked together, so rank flips and designs crowded on one patch do not decide the set." That is the message.

## What each part shows, and from what

All numbers in b, c, d are provisional values; nothing is a measurement or Omniverso output. Source of the content: Methods, "Decisions under ambiguity and portfolio selection" (`sections/212-selection-and-decisions.md`); placement from "Judging and specificity" (`sections/210-judging-and-specificity.md`, epitope registration with P_E, R_E and EpiF1).

- **a, From many designs to N** (stage strip "Selection (designed)": green hue with dashed outline; the two blocks are dashed too, and the key under step 1 says "dashed: designed, not implemented"). Pool = 28 small cards, each with two ticks (pale = world 1, saturated = world 2; tick heights are decorative, pseudo-random, no data). Key: pool candidate (pale pink) against chosen design (rose). Step 1 "Score in several worlds" (stack of three offset blocks = several; sub-line "a world: one plausible model", manuscript: a world is one surrogate checkpoint, assay mapping, panel perturbation or antigen-family scenario); pill above: "KL ball: limit on how far the world weights may drift from equal" (the hard KL ball caps how far the weights shift from the reference). Arrow label: "cautious score per design" (entropic pessimistic utility). Step 2 "Pick N together" (sub-line "best set, not the top N"); pill above: "At most 2 designs per CDR-H3 cluster" (reference configuration, N = 5, c_max = 2, 80 percent identity); pill below: "Solver report: best set proved, gap left, or no set exists" (the four solver outcomes, two of which are "no set"). Portfolio of N: five highlighted cards, "N is fixed first" (manuscript: the layer fixes N before any candidate score is read). Five cards are drawn because the reference configuration has N = 5; the figure does not print the number.
- **b, Ranks flip between worlds** (badge 1; sub-line "the worse world counts more"). Three designs, two worlds, bars = utility, ordinal labels = rank in a pool of 10, then three rows: plain average (grey), cautious score (ovals), and the rule in words ("cautious score leans toward the worse world; between the average and the worst"). Cream band, heavy oval and label "cautious pick" mark design 2. The rows are computed in the page from one rule (entropic score, eta = 2, reference weights 0.5 and 0.5) and asserted at load, so the build report shows an error if they drift: design 1 (0.9, 0.3) gives 0.515 (the manuscript's own check, plain mean 0.6), design 2 (0.6, 0.5) gives 0.5475 (shown 0.548), design 3 (0.4, 0.6) gives 0.490; averages 0.60, 0.55, 0.50. The page also asserts that each cautious score lies strictly between the worst world and the average, that the average picks design 1 and the cautious score design 2. Designs 2 and 3 are chosen for the picture (not in the manuscript); ranks assume a pool of 10, see `tables/figS_sel_i.md` T6.
- **c, Top scores can crowd one patch** (badge 2; sub-line "second design on one patch adds less"). Antigen glyph (mint) with two epitope patches (apricot), a pictogram. Top row: designs 1, 2, 3 (the three highest scores) all aim at patch 1, patch 2 is not covered. Bottom row: the chosen set is designs 1, 2, 4: two still go to patch 1 (allowed), design 4 goes to patch 2, so swapping 3 for 4 covers both. Stacked gain "of design 2 on patch 1": alone 0.71 (0.713), after design 1 0.60 (0.598), the outlined stub is labelled "lost to overlap". The page asserts both gains from the manuscript formula: two targets of weight 1, p(A) = (0.8, 0.1), p(B) = (0.2, 0.7); B alone 0.713, B added to {A} 1.281 - 0.683 = 0.598.
- **d, Did it touch the epitope?** (chip "check", sub-line "after a design exists": a separate check, not a selection step). Two overlapping circles: requested epitope 10 = 4 + 6, contacted 8 = 6 + 2, counts in white chips. Colour logic, one key and nothing reused: apricot = epitope residues (the same apricot as the patches in c), rose = contacted residues, overlap = apricot with rose stripes (both). The circles are not drawn to scale. No structure (the c1 render of 1MEL shows 24 epitope residues, not 10). The earlier strip with a peach band is gone.

Footnote (one line): "Provisional values in b to d. Source: Methods, selection." The status (designed, not implemented) is carried by the dashed outlines and their key in a.

## Changes in this round (coordinator's reading by a blind reader)

b: subtitle, rule in words, label "cautious score" in a left column against the whole row of ovals (with an "average" row above it), one scoring rule asserted. The look-for line became "design 1 is first, then tenth; the cautious score picks design 2" (the average row shows 0.60 for design 1). c: new title, cards numbered 1 to 4 (numerals only, to save words; the design numbers are tied by the gain heading and the look-for line), bars tied to designs, stub labelled. d: Venn instead of strips, peach band removed, step chip. a: KL ball and solver-report wording, key for dashed outlines and the two pinks. The peach tint colour and the pattern fill were dropped; the lens hatch is drawn as vector stripes (a first version with an SVG pattern and clip path was rasterised by Chrome in the PDF and failed the render mark).

## Deviations from the brief (for the lead)

- Panel b title is "Ranks flip between worlds" (4 words) because "First place in one world, tenth in another" has 8 words and the ladder allows 6; first and tenth are the ordinal labels over the bars. The sentence "cautious score between the average and the worst" is now in the page as the rule text under the ovals.
- Panel c second bar is "after design 1" under the heading "Gain of design 2 on patch 1". In the manuscript check B is added to {A}, where A covers target 1 and B mostly target 2, so the figure does not claim "same patch" in the bar label; the heading ties both bars to patch 1 as the coordinator asked.
- Panel c uses a simple antigen glyph with two patch glyphs, not the c1__ag render (one contact patch of 24 residues; a second patch would be invented).
- Block status: stage hue `green` with a dashed outline (grammar: "the same hue with a dashed outline"); rule and output pills are cream `grey`. World hues: `palelilac` (world 1) and `purple` (world 2); pool candidates `palepink`, chosen designs `rose`; antigen `mint`; epitope patches and epitope residues `apricot`; contacted residues `rose` (the coordinator's choice; in this figure rose is both "chosen design" in a and c and "contacted residue" in d, kept apart by panel and key).
- The pool ticks in a have no key of their own (the key is in b: pale = world 1, saturated = world 2).
- Step badges 1 and 2 on the two blocks of a and on the corners of b and c; d carries the "check" chip instead (the manuscript does not say where placement is read in the pipeline, so no arrow is drawn).
- Banned lines (toy, illustration, chosen numbers, hypothetical, not an Omniverso result) are absent; checked in the PDF text. "Provisional values" appears once, in the footnote.

## Words

Alphabetic words in the PDF: 202 (271 tokens with numbers, ordinals and panel letters); the footnote is 8, the three "Look for:" prefixes 6. Budget set by the coordinator: up to 200, so two words over; the cheapest cuts are "Source: Methods, selection." (4 words, to the caption) and the key rows "pool candidate" / "chosen design" (4 words, if the two pinks are merged). Titles at most 6 words (4, 6, 5; row a title 5). Sub-lines at most 8 words (longest: "second design on one patch adds less", 7); the KL-ball and solver-report lines are the coordinator's wording and run to 11 and 9 words in a pill. Reading lines at most 14 words (12, 11, 11 plus the prefix).

## Content moved to tables (`tables/figS_sel_i.md`)

Utility curve numbers (pi = (0.5, 0.5), U = (0.9, 0.3), eta = 2; entropic 0.515, mean at nu* 0.439, KL ball 0.468 at nu = (0.28, 0.72)); the curve behind old panel a; candidate table A, B, C, pair scores and the gain-against-coverage curve; the 2 x 2 plan with marginals, costs and KL values; placement counts with P_E = 0.75, R_E = 0.60, EpiF1 = 0.667; the values drawn in panel b (T6, updated: averages, 3-decimal cautious scores, weights nu*); the panel c aiming table (T7); all formulas as in the manuscript.

## QA (py -3 -B manuscript/figures/web/qa_fig.py figS_sel_i.G, repo root)

ink 39.5 %, empty cells 3.3 %, longest empty band 1.8 %, blank rectangle 3.0 %, smallest type 6.5 pt (6.55 pt set), render n/a (no raster); all marks ok. PDF fonts: ArialMT and Arial-BoldMT only; no embedded images. Build report: no overflowing cards, no errors (the asserts in the page run at load; a failing assert would appear under "errors"); text sizes 6.55, 7, 7.5, 9 pt (the 12 pt entry is the page's own script element, which the report counts as text). Build-and-look rounds: five on the first version (centred labels, arrow label hitting the stacked block, clipped badge; frame replaced by a band; count chips; patch names in the antigen; antigen enlarged), three on this round (new layout of b with a left label column; the check chip moved off the sub-line of d; hatch rewritten as vector stripes after the render mark failed).

## Open points

- Designs 2 and 3 in b, and the ranks of all three, are invented for the picture and tagged provisional. Design 4 and the chosen set in c are pictogram choices, no data.
- Panel d circles are not area-proportional; the caption should say so, and "schematic antigen" for c.
- Two words over the 200 budget (see Words).
- "KL ball" and "CDR-H3 cluster" are kept as manuscript terms.
