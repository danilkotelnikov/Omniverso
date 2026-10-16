# REVIEW-H2 — adversarial review of fig_evidence_h, figS_prob_h, figS_guid_h

Reviewer did not build these figures. Every drawn string was read from `figs/<key>_h.html` and
`plots/<key>_h.py`; every number was recomputed; the eight PDB entries were re-read live from
`data.rcsb.org`. No file was modified. Date of review: 2026-10-16.

Verdicts: **fig_evidence_h — FIX (7)**, **figS_prob_h — FIX (5)**, **figS_guid_h — FIX (7)**.
No figure needs REWORK: the pictures are right, the words around them are not yet safe.

---

## 0. Re-computation and external checks (part b of the task)

### 0.1 fig_evidence_h — the eight entries, live from RCSB (read-only)

`data.rcsb.org/rest/v1/core/entry` and `.../polymer_entity`, retrieved 2026-10-16. All eight
deposit dates, methods, chains, entity descriptions and organisms match
`plots/fig_evidence_h_verify.json` and the HTML `REC` array exactly. **No discrepancy.**

| id | deposit (RCSB) | drawn | method | ab/ag chains claimed | present |
|---|---|---|---|---|---|
| 1MEL | 1996-06-06 | 1996-06-06 | X-ray 2.5 Å | A / L | yes |
| 1OP9 | 2003-03-05 | 2003-03-05 | X-ray 1.86 Å | A / B | yes |
| 1XFP | 2004-09-15 | 2004-09-15 | X-ray 1.5 Å | A / L | yes |
| 3G9A | 2009-02-13 | 2009-02-13 | X-ray 1.614 Å | B / A | yes |
| 3K1K | 2009-09-28 | 2009-09-28 | X-ray 2.15 Å | C / A | yes |
| 6YZ5 | 2020-05-06 | 2020-05-06 | X-ray 1.8 Å | F / E | yes |
| 7JVB | 2020-08-20 | 2020-08-20 | X-ray 3.287 Å | C / A | yes |
| 9LH2 | 2025-01-11 | 2025-01-11 | X-ray 2.3 Å | B / A | yes |

Exactly one entry (9LH2) is on or after `T* = 2025-01-01`. ✔

Link types A1–A4: the thresholds used in `fig_evidence_h_verify.py` lines 168–177
(A1 id ≥ 0.40 and cov ≥ 0.80; A2 TM ≥ 0.50 **and** cov ≥ 0.80; A3 Jaccard ≥ 0.30;
A4 id ≥ 0.80 and cov ≥ 0.80) are those of `sections/204-data.md` table `tab_204_axes`
(lines 66–71). Every drawn chip follows from the stored values; I re-checked all seven
within-group pairs and all 21 cross-group pairs in `fig_evidence_h_verify.json` — no chip is
wrong, and no cross-group pair holds on any axis. ✔
The one methodological gap is disclosed only in the note, not on the plate: A4 is extracted by a
YxC…WGxG regex, not by IMGT 105–117 (`204` line 71); A2 is a TM lower bound on the A1 sequence
alignment, not Foldseek. See item E6.

`T* = 2025-01-01`: matches `204` line 101 and `213` line 25. ✔

Clopper–Pearson, `n = 200`, one-sided 95 %:
`Beta^-1(0.95; k+1, n-k)` gives **k = 12 → 0.095401**, **k = 13 → 0.101357**,
**k = 18 → 0.1305390** (prints 0.131), observed `18/200 = 0.09`. The largest k clearing the
0.10 ceiling is **12**, so "pass 12 or fewer / fail 13 or more" is correct; the observed rate
itself first reaches 0.10 at k = 20, so the bound is the stricter rule. `Beta^-1(0.95; 19, 182)
= 0.1305390` reproduces `213` line 59 exactly. ✔ All of panel c's numbers are right.

Published-source dates against `ledger/landscape.json` and `213` table `tab_213_panels`:
Fromm 2021-09-30 ✔, FoldBench 2023-01-13 → 2024-11-01 ✔, Origin-1 2024-01-01 ✔
(`landscape.json` `Origin-1.cutoff_dates["training structures before"] = "2024-01-01"`),
SNAC-DB 2025-03-31 ✔. See item E5 for what `landscape.json` holds that the plate omits.

### 0.2 figS_prob_h

- `P(1.5 ≤ q ≤ 2.5)` for `N(2, 0.25²)` = **0.9544997** → drawn "area = 0.95". Rounds correctly,
  but see item P1.
- Quantile dots `q_i = 2 + 0.25·Φ⁻¹((i+0.5)/40)`: **38 of 40** inside [1.5, 2.5] = 0.9500 exactly. ✔
- ODE `dq/du = −q` with pushforward `p_u(q) = p_0(q e^u) e^u`: correct change of variables;
  the drawn paths `q_0 e^{−u}` are the exact solution. ✔
- Bridge `N(I(u), γ(u)²)`, `I(u) = 2u`, `γ(u) = 1.6u(1−u)`: `I(0.5) = 1.0`, `γ(0) = γ(1) = 0`,
  `γ(0.5) = 0.4`. ✔ Consistent with `208` lines 5–11 (γ zero at both ends, positive between).
  These particular toy values appear nowhere in `sections/` — they are figure-only and
  therefore cannot contradict the text, but nothing in the manuscript anchors them either.

### 0.3 figS_guid_h

- `w = 0.8 g₁ + 0.2 g₂ = (0.8, 0.4)`; `g₁ᵀw = g₂ᵀw = ‖w‖² = 0.8`. Reproduces `208` line 64
  verbatim. ✔
- `G = Jₕᵀ W Jₕ + τI` with `Jₕ = diag(2,1)`, `W = I`, `τ = 0.1` → `diag(4.1, 1.1)`. Form matches
  `208` line 45. `‖Δq‖₂ = 0.2236068` (prints 0.224), `‖Δq‖_G² = 0.085`,
  `‖Δq‖_G = 0.2915476` (prints 0.292); ellipse half-axes 0.14399 and 0.27798. ✔
- ESS: equal weights → Σw² = 0.25, ESS = 4.00; (0.85, 0.05, 0.05, 0.05) → Σw² = 0.73,
  ESS = 1.369863 → 1.37. ✔ Definition matches `208` line 82.
- Support direction `K_j(q,·) ≪ R_j(q,·)`: matches `208` line 78 and `s01` line 271
  ("they must dominate: p₀ ≪ R₀ and K_j(q,·) ≪ R_j(q,·)"). Direction is **correct**; the
  brief's phrasing was the reverse and the builder was right to keep the manuscript's. ✔

**Every number on all three plates is arithmetically right.** All findings below are about
words, labels, panel letters and claim framing.

---

## 1. fig_evidence_h — FIX (7)

### E1 (most dangerous). Panel letters no longer match `213`; three cited panels do not exist
`sections/213-evaluation-design.md` line 3: *"{{REF:fig_evidence}} shows it in six panels. Panel
a draws the leakage axes, b the temporal holdout against published cut-offs, **c the items that a
comparison must name, d the six validation levels, e the fixed-horizon record and f the claim
boundary**."* The plate has three panels, and its **c** is the failure-rate gate.
Live callouts that now point at nothing or at the wrong picture:
`213` line 3 (c, d, e, f), line 48 (`{{REF:fig_evidence}}e`), line 107 (`…d`), line 111 (`…f`).
A reviewer who follows "the fixed-horizon record (fig_evidence e)" lands on a Clopper–Pearson
curve. The retired content is in `tables/fig_evidence.md` Tables 1–3, but `213` does not say so.
**Fix:** rewrite `213` line 3 for three panels, and re-point lines 48, 107, 111 to
`{{REF:tab_...}}` / Supplementary S3 rather than to figure panels.

### E2 (most dangerous). "Held out / test side" contradicts the disjointness predicate of `204`
Drawn strings: bin title **"Held out"**, sub-line **"test side; one entry is after T*"**
(`figs/fig_evidence_h.html` line 64); look-for line **"linked entries share a bin; older partners
follow a 2025 entry."** (line 108).
`204` line 95: *"Every record of $T$ was deposited on or after the cut-off $T^\ast$."* 6YZ5 (2020)
and 7JVB (2020) are drawn on the "test side". `213` line 46 names the three bins
*"training, calibration or test"*, so "Held out" is not a manuscript bin name either.
What `204` line 101 actually licenses is weaker and is exactly what the picture shows:
*"a record in the holdout removes its whole A1 to A4 component from training."*
**Fix:** drop "test side". Set the bin to "Removed from training (temporal holdout)" with the
sub-line "whole component leaves training". That is true, is the manuscript's own sentence, and
costs no words. The 204/213 contradiction itself still has to be settled in the text (the note's
open point 1 is right to say so), but the figure must stop asserting the unsettled side.

### E3. The independent unit is wrong: "test cases" against the manuscript's "domains"
Drawn: **"failures $k$ out of $n$ = 200"**, **"failure: a test case that misses the criterion;
$n$ = 200 test cases"** (`html` lines 134, 143).
`213` line 56: *"A gate commits **200 independent domains**"*; `213` line 48 makes the independent
unit a named field of the evidence record. The figure's own `tables/fig_evidence.md` Table 6
records the retired y-axis as *"failure rate (proportion of **domains**)"*.
A gate whose unit silently changes from domains to "test cases" is precisely the kind of
denominator drift that `213` line 89 (H5 refuting condition) treats as a failure.
**Fix:** "200 independent domains"; "failure: a domain that misses the criterion".

### E4. "$k$ = 18 fails" reads as a result, and "95% upper bound" lacks "one-sided"
Drawn: **"$k$ = 18 fails"**, **"95% upper bound 0.131"** (`html` lines 140–141).
"18 fails" parses as "18 failures" on a panel whose x-axis is already "failures k"; what is meant
is "the check fails at k = 18". Astra's earlier round removed "worst rate the data allow" for the
same reason; the residual risk is that *fails* is read as a statement about the true rate.
The sub-line "18 failures is a chosen number, not a result" covers provenance but not this.
**Fix:** "$k$ = 18 → check fails" and "one-sided 95% upper bound 0.131".

### E5. Panel b understates how far the published sources reach past T*
Drawn row: **"Origin-1 / training released before"**, one left-pointing limit at 2024-01-01.
`ledger/landscape.json` records for Origin-1 a validation window 2024-01-01 → 2024-09-30 and a
**test window 2024-09-01 → 2025-07-10**, which crosses T*. The plot layer asserts
*"exactly one of the four dates is on or after T*"* (`plots/fig_evidence_h.py` line 75), which is
true of the four dates drawn and false of the four sources. The panel title is "Cut at a date
(data)", so the gestalt — one pink source, three blue — is a claim about the sources.
**Fix:** either draw Origin-1's test window as a second mark, or put one line in the caption:
"only the training date of each source is shown; Origin-1 also reports a test window reaching
2025-07-10." Row labels in `tables/fig_evidence.md` Table 5 ("deposit window", "released before",
"deposits up to") no longer quote the figure ("test entries deposited", "training released
before", "benchmark deposited up to"); re-sync the table.

### E6. The chips look like pipeline labels; the plate never says the groups are subsets
Drawn: **"Tied if any one is similar:"**, chips **"A1, A2"**, **"A1, A2, A3"**, **"A1 to A4"**,
mint strips **"lysozyme" / "GFP" / "spike RBD"**, footnote **"simple link checks"**.
Two separate hostile readings:
(a) the chips are pairwise proxy computations (regex CDR-H3, TM lower bound on a sequence
alignment), not MMseqs2/Foldseek cluster labels (`204` lines 68–71, 80–88). "simple link checks"
in the footnote is the only hedge and it is 10 cm away from the chips.
(b) each mint box reads as a **component**. The real spike-RBD component holds hundreds of
entries — the notes say so, and `204` line 93 names exactly this as a cost of the design
("one very large component would reduce the material available for holding out"). A three-entry
RBD box argues the opposite.
**Fix:** key lead-in "Tied here by simple checks (Methods use MMseqs2/Foldseek)"; add to the
caption "the groups shown are subsets of their components; the real spike RBD component is much
larger." Neither change touches the picture.

### E7. "Eligible before exclusions" over-covers the corpus
Drawn: **"Eligible before exclusions"** on the indigo bar of row 0, title row
**"Proposed split by deposit date"**.
`204` line 26: *"The temporal cut-off $T^\ast$ applies to PDB entries by deposition date, and
**AlphaFold models and TED assignments carry no PDB deposition date**."* The bar implies the
training corpus is date-controlled end to end. The hedge "before exclusions" covers benchmark
keys and failed checks (per `tables/fig_evidence.md` Table 5) but not the sources to which the
date rule does not apply at all.
**Fix:** row label "Proposed split of PDB entries by deposit date" (two words), and keep the
caption sentence about the other exclusions.

*Not a defect:* footnote, "(illustration; deposit dates)", "(data)", "(hypothetical)",
"Hypothetical assignment" strip, "Thresholds: see Methods", "ceiling 0.10", "observed rate 0.09",
"pass 12 or fewer / fail 13 or more" — all correct and correctly hedged.

---

## 2. figS_prob_h — FIX (5)

### P1 (most dangerous). "one dot = one sample" is false, and it is what makes "38 of 40" work
Drawn: key **"one dot = one sample"** (`plots/figS_prob_h.py` line 255 + `html` line 63),
beside **"area = 0.95"** and **"38 of 40 dots"** (`html` lines 42–43).
The dots are deterministic quantile points `q_i = 2 + 0.25·Φ⁻¹((i+0.5)/40)` (`py` line 82). They
are not samples, and the builder chose them precisely so that the count is exact (note, decision
1). Calling them samples while printing an exact count presents a noiseless construction as an
empirical demonstration — a reviewer who checks whether 40 random draws reliably give 38 will
find they do not.
**Fix:** "one dot = 2.5 % of the chance". Three words, and the exact count becomes a theorem
instead of a coincidence.

### P2. "area = 0.95" next to "38 of 40 dots" asserts an identity that is not one
The shaded area is **0.9545**; `38/40 = 0.9500`. Printed side by side at the same precision they
read as the same number.
**Fix:** "area = 0.954" (or "0.9545"), and keep "38 of 40 dots" below it. The point of the panel
survives; the false equality does not.

### P3. "noise width γ = 0.4" states a constant for a function
Drawn (`html` line 76): **"noise width γ = 0.4"**. `208` line 11 defines `γ(u)` as *"the noise
width, zero at both ends and positive between them"*; the plate's own bell exists only because
γ varies. Written without its argument, next to a bridge whose whole point is that the width
closes at both ends, the label contradicts the picture it annotates.
**Fix:** "noise width γ(0.5) = 0.4".

### P4. "paths meet at ends" is a property of this toy, not of the manuscript's interpolant
Drawn: **"Look for: paths meet at ends, spread between."** (`html` line 70).
`208` line 5: `q̄_u = I(u, q̄₀, q̄₁) + γ(u)ζ` with `q̄₀` drawn from the base law — `202` line 71
gives it a standard Gaussian. The eight drawn paths all start at 0 and end at 2 because the toy
fixes one `(q₀, q₁)` pair and varies only ζ. As drawn, the panel says every trajectory of the
sampler is pinned to one start state, which is false.
**Fix:** caption line "one pair of end states is fixed and only the noise ζ varies; in the model
the base state is itself random." No change to the picture.

### P5. Callouts: `s01` line 123 promises a panel this plate no longer has
`s01` line 123: *"{{REF:figS_density}} gives worked examples of **the noise bridge, the score**
and density tracking."* The score example (`s_{0.5}(0.8) = 1.25`) was demoted to
`tables/figS_prob.md` (note, decision 4) and `s07` still lists `figS_density`. No
`{{REF:figS_prob}}` exists anywhere in `sections/`.
**Fix:** when the plate enters, re-point `s01` line 123 and the `s07` list, and drop "the score"
from that sentence or restore the score mark.

*Not a defect:* titles with "(illustration)", the footnote "Computed toy; 1MEL render is a
pointer. No Omniverso output.", "q: one coordinate of one residue", "each dot slides toward 0:
dq/du = −q", "darker = more crowded", "haze: more likely path", the three amino-acid bars.

---

## 3. figS_guid_h — FIX (7)

### G1 (most dangerous). "base model K" collides with the manuscript's defined term
Drawn in panel c: title **"Guide must cover the base model"**; rule **"Every move the base model
$K$ can make must be open to the guide $R$."**; key **"base model $K$"**
(`figs/figS_guid_h.html` lines 58, 120, 133).
In this manuscript **"base model"** is the trained-from-scratch Cycle-1 autoencoder + denoiser
(`204` line 3; `213` line 3). `208` line 3 states flatly: *"**The base model includes neither
guidance nor a generation sampler.**"* The plate therefore draws a transition kernel for a thing
the manuscript says has no sampler, under the manuscript's own reserved name. `208` line 72 and
`s01` line 271 call it the **base kernel** `K_j` and the **proposal** `R_j`. The builder renamed
it deliberately (note, "one name per object") — the intent was good, the word chosen was taken.
**Fix:** "base kernel K" and "proposal (guide) R" throughout panel c — title "Guide must cover
the base kernel". Same word count, and the collision disappears.

### G2 (most dangerous). Panel letters contradict `208` in two places, including a live citation
`208` line 3: *"Supplementary Figure S3 shows **the guided step (panel a)**, **a two-objective
example (panel b)**, the support condition (panel c) and the effective sample size (panel d)."*
`208` line 64 cites *"(Supplementary Figure S3**b**)"* for the minimum-norm example.
The plate has: a = two-objective example, b = the metric ellipse, c = support, d = ESS. So the
min-norm example is cited as **b** and drawn as **a**, and the "guided step" panel named by the
manuscript does not exist on the plate at all (the metric panel absorbed from `figS_geom` took
its slot). `s01` line 503 ("figS_math and figS_guidance illustrate the metric and the common
direction") is satisfied; `208` is not.
**Fix:** rewrite `208` line 3 to list the four panels as drawn and change line 64's citation to
S3a. The note's open point 6 flags half of this; line 3 is the half that is missing.

### G3. Panel a never states `G = I`, while panel b beside it states `G = diag(4.1, 1.1)`
Drawn (`html` lines 90–98): "$g_1=(1,0)$", "$g_2=(0,2)$", "$w$: shortest mix of $g_1$ and $g_2$",
"$w=0.8\,g_1+0.2\,g_2=(0.8,\,0.4)$", "latent plane: two design coordinates".
`208` line 61 defines `w = Σλ*_i a_i` with `a_i = G_φ^{-1} g_i`, and line 64 says explicitly
*"**$G=I$**, $g_1=(1,0)$ and $g_2=(0,2)$ give the weights $(0.8,0.2)$"*. Without `G = I` on the
plate, "w is a mix of the gradients" is simply wrong, and the panel next door makes a feature of
`G ≠ I`. The two panels read as contradicting each other.
**Fix:** add "$G=I$ here" to the equation line of a (three characters). This is the cheapest and
highest-value fix on the plate.

### G4. "Two losses, one step" shows an unconstrained full step succeeding
Drawn: title **"Two losses, one step"**; **"$-w$: direction to move"**; look-for line
**"the step $-w$ moves inside the rings of both losses."**
`208` line 61–66 guarantees descent **to first order** only (*"so $-w$ lowers every scaled loss to
first order"*), and a finite step is accepted only under an Armijo condition with backtracking
and the trust cap `h‖w‖_G ≤ Δ_G`. The plate draws one full unit step, with no step size and no
cap, landing inside both rings — true for the chosen quadratics (the script asserts it), not true
in general and not what the Methods claim.
**Fix:** look-for line "for these chosen losses the full step −w lands inside both rings; the
Methods size the step by backtracking." Or simply add "(to first order; step size set by
backtracking)" under "−w: direction to move".

### G5. "filled discs: particles that count" overstates what ESS reads
Drawn (`html` line 149): **"filled discs: particles that count"**.
`208` line 95–96: *"ESS is a diagnostic that reads the weights only, and **it equals $N_p$ right
after resampling even when every particle descends from one ancestor**, so the stored ancestor
indices are inspected too."* "Particles that count" asserts information content that ESS does not
measure; the note itself calls ESS "a diagnostic, not an error budget" and flags the row (open
point 5).
**Fix:** "filled discs: ESS read as a count (weights only)" — or drop the line and keep the discs.

### G6. "≪" is drawn without a gloss, and panel b's two "lengths" are not comparable
(a) Drawn (`html` line 121): **"$K_j(q,\cdot)\ll R_j(q,\cdot)$, so $\omega_j=\Psi_j\,
\mathrm{d}K_j/\mathrm{d}R_j$ exists."** The kit has no ≪ glyph and renders two tight "<"
(note, kit request 1). Most readers will read "much less than", not "absolutely continuous with
respect to". The sentence above it carries the meaning, but the formula is the thing a reviewer
will quote.
(b) Drawn (`html` lines 112–115): **"equal Euclidean length 0.224"** and **"equal regularised
metric length 0.292"**. These carry different units — the metric length is in weighted decoder-
feature units (`208` line 42: `D_h = 131 n_m` features) — so a reader comparing 0.224 with 0.292
concludes the metric step is "longer". The panel title "Equal cost is not equal length" works
against this, but the key does not.
**Fix:** (a) caption "≪ means absolutely continuous with respect to". (b) caption "the two
lengths are measured in different units and are not comparable."

### G7. Terminology drift: "design state", "allowed step", N = 4 particles
- **"$\Delta q$: step in the design state"** (`html` line 115). `202` line 71 names it the
  **packed dimensionless state** `q̄`. "design state" appears nowhere in `sections/`.
- **"$\Delta q_1$: smaller allowed step"** / **"larger allowed step"** (`html` line 108).
  "Allowed" implies a trust radius; `208` lines 50–56 define `Δ_G`, which the plate never names.
  The builder knows this (note, open point 7). Acceptable only if the caption says the budget is
  the metric length of the drawn step.
- Panel d draws **4** particles; `208` line 80 registers `N_p ∈ {8, 16, 32}`. Harmless under
  "illustration", but a reviewer will notice the number is not a configured one.
**Fix:** "step in the packed state"; caption sentence for "allowed"; caption "four particles
shown for legibility; the design registers N_p ∈ {8, 16, 32}."

*Not a defect:* the K ≪ R direction (correct against `208` line 78 and `s01` line 271 — the
brief's phrasing was the reverse and the builder was right to override it), "illustration, chosen
numbers", "illustration, proposed rule", the admitted/rejected chips, the hatched mass, the
footnote, and every number in all four panels.

---

## 4. Summary table

| # | Figure | Drawn string | Against | Severity |
|---|---|---|---|---|
| E1 | evidence | panels a/b/c only | `213` lines 3, 48, 107, 111 (six panels, c/d/e/f cited) | high |
| E2 | evidence | "Held out … test side; one entry is after T*" | `204` line 95, `213` line 46 | high |
| E3 | evidence | "n = 200 test cases" | `213` line 56; `tables/fig_evidence.md` Table 6 | medium |
| E4 | evidence | "k = 18 fails"; "95% upper bound" | reads as a result; not marked one-sided | medium |
| E5 | evidence | Origin-1 limit only | `landscape.json` test window to 2025-07-10 | medium |
| E6 | evidence | "A1, A2" chips; mint group boxes | `204` lines 68–71, 93 (clusters; big components) | medium |
| E7 | evidence | "Eligible before exclusions" | `204` line 26 (AlphaFold has no deposit date) | low |
| P1 | prob | "one dot = one sample" | `py` line 82 (quantile points) | high |
| P2 | prob | "area = 0.95" beside "38 of 40 dots" | 0.9545 vs 0.9500 | medium |
| P3 | prob | "noise width γ = 0.4" | `208` line 11 (γ is a function of u) | medium |
| P4 | prob | "paths meet at ends" | `208` line 5, `202` line 71 (random base state) | medium |
| P5 | prob | — | `s01` line 123, `s07` plate list (score demoted) | low |
| G1 | guid | "base model K" | `204` line 3, `208` lines 3, 72 | high |
| G2 | guid | panel letters a/b | `208` lines 3 and 64 (S3b citation) | high |
| G3 | guid | "w = 0.8 g1 + 0.2 g2" with no G | `208` lines 61, 64 | high |
| G4 | guid | "the step −w moves inside the rings of both losses" | `208` lines 61–66 (first order; Armijo) | medium |
| G5 | guid | "filled discs: particles that count" | `208` lines 95–96 | medium |
| G6 | guid | "≪" ungloss'd; 0.224 vs 0.292 | reader-facing ambiguity | low |
| G7 | guid | "design state"; "allowed step"; N = 4 | `202` line 71; `208` lines 50–56, 80 | low |

Nothing on any of the three plates is presented as Omniverso output; all three footnotes say so
explicitly and correctly. No number is wrong. The exposure is in nine words — *test side*,
*test cases*, *one sample*, *base model* — and in the panel letters.
