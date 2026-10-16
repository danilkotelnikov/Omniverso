# figS_sel_g, grammar plate (2026-10-16, type ladder of the evening update)

Files: `web/figs/figS_sel_g.html`, `web/plots/figS_sel_g.py` (+ `.svg`), output `web/out/figS_sel_g.{html,pdf,png}`, demoted content in `web/tables/figS_sel.md`. Build: `py -3 -B manuscript/figures/web/plots/figS_sel_g.py` from the repo root, then `node build.mjs figS_sel_g 178 design_tokens_E.json` from `figures/web`. Size 178 x 121.5 mm, 4 panels (2 x 2), no raster, no structure.

## Message (one sentence, 17 words, for the caption lead)

Worked examples of selection and transport: a utility curve, diminishing gain, a plan with its marginals, and an epitope overlap.

## What each panel shows, and from what data

Every panel is a worked example with provisional numbers: utilities, coverages and residue counts are specified in the plot script; the plan of c is written by hand (diag(0.4, 0.3)), not solver output. Numbers and checks are re-asserted from the alt scripts in the plot script.

- **a, utility against the weight on world 2** (old figS_risk_1 panel c; `alt/src/figS_risk_1.py`). pi = (0.5, 0.5), U = (0.9, 0.3), eta = 2. Grey solid line = mean utility nu.U; blue curve = mean + KL/eta (penalised objective), both against nu_2 from 0.5 to 1. Three marks, named in the plot with leaders: filled vermilion circle = entropic value 0.515 (on the blue curve at nu* = (0.231, 0.769)), open vermilion diamond = mean at nu* 0.439 (on the grey line), green square = KL ball 0.468 (nu = (0.28, 0.72)). The old dashed line is solid grey now (dashed means full system).
- **b, marginal gain against coverage** (old figS_risk_2 panel d; `alt/src/figS_risk_2.py`). gain_j(S) = log(1 + p_j(B) / (1 + S)), p(B) = (0.2, 0.7): target 1 blue, target 2 vermilion (solid now; old target 2 was dashed). Open marks at S = 0 (B alone, 0.713 summed over both targets), filled marks at S = p_j(A) = 0.8 and 0.1 (B after A, 0.598). The mark key sits in the empty upper right of the plot, with grey glyphs because the marks stand for both targets.
- **c, the 2 x 2 plan with its marginals on the edges** (old figS_uot_1 panel b; Peyre and Cuturi Fig 2.5 device). Cells: plan value (bold) and cost C (0 on the diagonal, 2 off it); cell tint = plan value (Okabe-Ito blue at alpha 0.6 v / 0.4). Left edge: row marginals (R1, R2), top edge: column marginals (E1, E2). White outline bar = reference mu = (0.5, 0.5) (bar length 28 mm per unit mass), blue fill = plan marginal (0.4, 0.3); the unfilled part of an outline is the unmatched mass (0.1 and 0.2 per side).
- **d, epitope overlap, bars only** (old figS_uot_2 panel f; surface art dropped). Top bar: requested epitope, 10 residues = 4 epitope only (sky) + 6 overlap (green). Bottom bar: contacted antigen residues, 8 = 6 overlap + 2 contact only (orange). The overlap segments are aligned in x; 6.5 mm per residue; counts inside the segments. The Okabe-Ito colours of the alt are kept. No structure is drawn (the c1 asset, PDB 1MEL, would show 24 epitope residues, not the 10 of this toy; a pictogram would contradict the counts).

## Redaction of 2026-10-16

The author ordered that every line saying a figure is 'not an Omniverso result' (toy, illustration, hypothetical, chosen numbers, no Omniverso output) is deleted from the figures. Sources (PDB entries, tools) stay credited. Numbers that stay are provisional. The caption states what the picture shows. The statuses proposed, not implemented, implemented and designed stay. On this page the footnote is now "Provisional values; the plan is hand-written." (the earlier "Worked examples with chosen numbers; the plan is hand-written. No Omniverso output is shown." is gone). The status band "Full system / designed" stays (selection and transport belong to the full system). The caption states what the picture shows: four worked examples of selection and transport, with the plan of c written by hand and not solver output.

## Panel titles (now on the page; earlier names in brackets)

- a: Penalty and ball both limit the shift (old figS_risk_1 c)
- b: Marginal gain falls with coverage (old figS_risk_2 d; earlier build "falls as coverage grows")
- c: Candidate plan and its marginals (old figS_uot_1 b)
- d: Placement uses a literal contact set (old figS_uot_2 f; earlier "Placement metrics use a literal contact set"); letters here are a to d (old c, d, b, f)

## Words

Current `qa_fig.py` count: 132 words (2026-10-16). Old E pages: 152 (risk_1), 147 (risk_2), 179 (uot_1), 155 (uot_2), of which the four panels used here were a share. Earlier record: 117 PDF tokens, 63 with a letter; the breakdown below was made on that build and was not recomputed after the panel titles were drawn. By the grammar's count (plain words and symbol tokens, numbers not counted, footnote apart): a 11 (nu_2 world, utility, mean, mean + KL/eta, entropic, at nu*, KL ball), b 12 (coverage S, gain, target x 2, open: B alone, filled: B after A), c 8 (E1, E2, R1, R2, reference mu, plan marginal; plus the four cell labels "C = 0 / 2"), d 7 (epitope, contacted, overlap, epitope only, contact only), band 3 = 41 to 45. Without the two axis plots (a, b) it is 18 to 22. Longest label: 4 words. Footnote 14 words. Reading "40 in a plate besides the plots" as excluding the two plots, the plate is inside the limit; if the plots count it is over by about 4 and I would drop "(world 2)" and the "C =" prefixes first.

## Content moved out of the figure (exact text, and where it should go)

Caption (sentences, from the old plates):
- a: "Mean utility and penalised objective against the weight nu_2 on world 2. A KL ball of radius about 0.100 admits nu = (0.28, 0.72) with mean 0.468." And the two-world sentence (old panel b, a caption sentence): "Two worlds with reference weights pi = (0.5, 0.5) and utilities (0.9, 0.3). At eta = 2 the adversarial weights nu* favour the poorer world, and U_ent = 0.515 is the mean 0.439 plus a KL penalty of 0.076." Dropped labels: "weight on world 2, nu_2" (now "nu_2 (world 2)"), "mean utility" (now "mean"), "mean at nu* 0.439" (now "at nu* 0.439"), "delta approx. 0.100".
- b: "The gain from adding candidate B falls as the coverage S on a target grows. Open marks: B added to an empty set; filled marks: B added after A." Dropped labels: "existing target coverage S" (now "coverage S"), "gain of B" (now "gain"), "open marks", "filled marks", "Target 1 / Target 2" (now lower case).
- c: "A two-by-two candidate plan Gamma = diag(0.4, 0.3) with reference masses mu_R = mu_E = (0.5, 0.5) and cost C (0 on the diagonal, 2 off it). Rows = (0.4, 0.3), columns = (0.4, 0.3); matched mass 0.7, unmatched 0.3 per side; each marginal KL = 0.05749." Dropped lines: "outline: reference mu = (0.5, 0.5); fill: plan marginal" (now two key rows), "rows = (0.4, 0.3)", "columns = (0.4, 0.3)", "each marginal KL = 0.05749", "matched mass 0.7", "unmatched 0.3 per side".
- d: "Six of ten epitope residues are contacted, with eight antigen residues contacted. Precision 6/8 = 0.75, coverage 6/10 = 0.60, EpiF1 = 2 x 6/(12 + 4 + 2) = 0.667." Dropped: "requested epitope: 10 residues" (now "epitope: 10"), "contacted antigen residues: 8" (now "contacted: 8"), "6 overlap / 4 epitope only / 2 contact only" (now "overlap / epitope only / contact only", counts in the bars), the precision-coverage line and the EpiF1 equation (equation block or caption).

Table (`tables/figS_sel.md`): the candidate table A, B, C against the two targets ("p_j for targets 1, 2: A (0.8, 0.1) B (0.2, 0.7) C (0.5, 0.5)"), the pair scores ("Pair scores, N = 2: {A,B} 1.281, {A,C} 1.303, {B,C} 1.319"), the two-world table and the plan numbers.

Old panels left out of this plate (handled elsewhere): figS_risk_1 a (three ambiguity families, formula boxes) and b (caption sentence above), figS_risk_2 e (exact-size selection, three boxes) and f (signed losses, five boxes and the worked example "3 forbidden and 2 required: l_f = 0.3 + 0.2 = 0.5, l_r = 0.3"), figS_uot_1 a (seven-box flow and factorisation) and c (objective waterfall), figS_uot_2 d (two lanes and the debiased formula) and e (mass correction).

## Choices that deviate from the sources (for the author)

- All dashed lines are gone (dashed means full-system status). Line style is solid only; leaders in panel a are thin solid grey; no key is needed for line style.
- Status band added (one, bottom left). Panel cards (state cards, transparent fill) around the four panels; without them the empty-cell mark fails (about 34 % against 25 %); remove them if the author prefers an open layout.
- Colour is local to each panel (blue = the computed quantity, vermilion = the marked case), not one meaning across the plate; the toys are separate worked examples (see below). Hue families: blue (with sky), vermilion (with orange), green, plus grey and ink.
- Labels shortened as listed above; no number, symbol or value was changed.

## One toy per plate that returns

Not met in the strict sense. The four panels are different worked examples with fixed numbers (two worlds; three candidates and two targets; a 2 x 2 plan; ten and eight residues), so one toy cannot run through them without changing numbers. What is shared: the same card size and grid, the same type ladder, blue for the computed quantity, and the habit of naming marks inside the plot. A common toy would be a content change for the author to decide.

## QA

Current output of `py -3 -B manuscript/figures/web/qa_fig.py figS_sel_g.G` (2026-10-16): ink 14.0 %, empty cells 7.9 %, longest empty band 3.5 %, blank rectangle 3.2 %, smallest type 6.5 pt, render n/a (no raster), words 132, size 178.1 x 121.8 mm; all marks ok. Earlier record (ink 13.4 %, 117 tokens), details not repeated after the last edits: smallest type 6.55 pt in the PDF (text set at 6.6 pt because Chrome writes 6.5 pt as 6.49). PDF fonts: ArialMT, Arial-BoldMT, Arial-ItalicMT only. Colours: Okabe-Ito and design-E hex values only (the plot layer sets tick and spine colours to the design-E ink and line; tints by alpha). The build report lists 4.95 pt and 5.25 pt text sizes: those are the plot-layer SVG units (the SVG is scaled), the PDF has none below 6.55 pt. Several build-and-look rounds on the 600 dpi PNG; no overlap found.

## Kit requests and local helpers

- Local helper `mx()` in the page (a copy of the kit's `M()` with nu, mu, eta added; the kit's table lacks them). Request: add nu, mu, eta, omega, delta, rho, pi, Psi, Gamma to `M()`.
- CSS overrides in the page for `.letter b` (9 pt) and `.band b` / `.band span` (7.5 and 7 pt): the kit still has the old sizes.
- `state()` has no transparent option; the page sets `background: transparent` on the card so the plot layer below stays visible.
- qa_fig.py measures 6.5 pt text as 6.49 pt; a 6.6 pt setting passes. Suggest a tolerance of 0.05 pt.

## Open points

- The caption states that the numbers of the four panels are provisional and that each panel is a separate worked example (two worlds; three candidates and two targets; a 2 x 2 plan; ten and eight residues). It also gives the sentences listed under "Content moved out of the figure". The 1MEL epitope has 24 contact residues; panel d has 10 requested and 8 contacted residues and is not a picture of 1MEL.
- Section and callout alignment of the panel letters a to d (old panels c, d, b, f of three plates) is not checked in REVIEW-H1 or REVIEW-H2; the caption owner re-points the callouts when the plate enters.
- The Greek nu in italic Arial looks like a v; the source symbol is kept (nu_2, nu*). The author may prefer "weight on world 2" in words.
- Panel a names the marks with leaders; panel b uses grey key glyphs for open and filled marks because they stand for both targets.
- In c the unmatched mass is the empty part of the outline bar; if the author wants it seen as a colour, a pale tint of the vermilion family could fill it (one more key row).
