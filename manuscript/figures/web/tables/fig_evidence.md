# Tables that left fig_evidence (grammar G, 2026-10-16)

Cell text is copied from `web/figs/fig_evidence.html` (design E page), `alt/src/fig_evidence.py` and `alt/notes/fig_evidence.md`. Nothing is reworded. To be set as native Word tables; the figure caption cites them.

## Table 1. Claim status of the six validation levels (replaces the ladder panel of the E page)

Reading order is the order of the E page, most demanding level first. "Base model" is the old indigo solid outline, "Full system" the old white dashed outline, and "not in this work" the old grey solid outline with that wording. Group names are the old corner labels.

| Outcome class | Level | Evidence at this level | Status | Base-model coverage |
|---|---|---|---|---|
| experimental release | Experimental | predeclared laboratory protocols | not in this work | |
| computational nomination | External | independent complexes, panels, assay units | Full system | |
| computational nomination | System | replayed campaign, complete artefacts | Base model | in part: resume, run record |
| computational nomination | Interface | cross-module fixtures | Base model | in part: shard reader |
| computational nomination | Component | cluster-disjoint examples, named gates | Full system | |
| computational nomination | Algebra | derivations and numerical fixtures | Base model | shapes, masks, units, parameter counts |

Caption sentence for the status words (from `captions/fig_evidence.md`, panel d): solid outlines mark checks of the base model, dashed outlines additional evaluation categories specified for the full system. Section 213 (Validation levels) gives the same six levels in prose.

## Table 2. What a comparison must name, and the claim boundary (original panels c and f; from `alt/notes/fig_evidence.md`, Table 1)

| Item | Published number (c); computational proxies (f) | This work (c); assay-family claims (f) |
|---|---|---|
| **c, a published number comes with its protocol** | | |
| Target set | targets and selection rule | none |
| Cut-off date | test and training cut-offs | T* = 2025-01-01 |
| Designs per target | generated and scored | none |
| Judge model | model, version, cut-off | none |
| Success definition | metric, threshold, unit | none |
| Panels are not matched. No claim of equal accuracy or superiority. A difference in any item is stated beside the number. | | |
| **f, proxies rank or quarantine; no assay claims (claim boundary)** | rank or quarantine inside endpoint scope | none made in this work |
| | pose score | binding |
| | contact calibration | affinity |
| | humanness score | specificity |
| | predicted MHC-II rank | immunogenicity |
| | generic polyreactivity prediction | aggregation |
| | | developability |
| Computational results only. No wet-lab step. | | |

In f the two lists have five and six items and were not paired in the original; the rows only align them.

## Table 3. Eight fields of a fixed-horizon record (original panel e, symbol boxes; from `alt/notes/fig_evidence.md`)

Title of the original panel: "The record is fixed before any outcome".

| Symbol | Text |
|---|---|
| $\mathcal{P}_k$ | population, sampling rule |
| $\mathcal{U}_k$ | independent unit |
| $n_k$ | committed count |
| $T_k$ | statistic |
| $I_k$ | interval method |
| $\alpha_k$ | error level |
| $\tau_k$ | threshold, direction |
| $\mathcal{M}_{\mathrm{mult},k}$ | multiplicity rule |

## Table 4. The four leakage axes with their names and thresholds (the whole key of panel a)

The figure now carries only the ids A1 to A4 on the links; the key (id, name, threshold) moves here. Section 204 already carries the same values with their clustering rules (`tab_204_axes`), so the caption can cite that table instead of "thresholds in the key".

| Axis | Object | Threshold |
|---|---|---|
| A1 | antigen sequence | identity ≥ 40%, coverage ≥ 80% |
| A2 | antigen structure | TM-score ≥ 0.50, coverage ≥ 80% |
| A3 | epitope residues | Jaccard ≥ 0.30 on 4.5 Å contacts |
| A4 | CDR-H3 | identity ≥ 80%, coverage ≥ 80% |

## Table 5. Date rules of the rows of panel b (the second line of each row label, exact text of the E page)

The figure shows the name, a short form of the rule, the mark and the date. The full rule says what the date is: a dot is one date, a bar a deposit window, an arrow an open start. The same rules are in `tab_213_panels` (section 213).

| Row | Date rule | Dates |
|---|---|---|
| Proposed PDB split (was "This work") | cut-off by PDB deposition date (section 204: "a record deposited on or after T* belongs to the temporal holdout"; the left segment "Eligible before exclusions" means only that the date rule does not remove the record: benchmark keys, whole components and failed checks still do; protocol of the full system) | T* = 2025-01-01 |
| Fromm et al. | training cut-off, all methods (figure: "training cut-off") | 2021-09-30 |
| FoldBench | target deposit window (figure: "deposit window") | 2023-01-13 to 2024-11-01 |
| Origin-1 | training entries released before (figure: "released before") | 2024-01-01 |
| SNAC-DB | public benchmark deposits up to (figure: "deposits up to") | 2025-03-31 |

## Table 6. Wording that left the figure and goes to the caption (exact E-page or alt text)

| Where | Text |
|---|---|
| a, sentence under the graph | Component goes wholly to one bin. |
| b, axis label | Calendar year |
| c, y axis | failure rate (proportion of domains) |
| c, x axis | failing domains k of n = 200 |
| c, curve names | one-sided 95% exact upper bound; point estimate k/n |
| c, example | Worked example; 18 failures in 200 domains; point estimate 0.09; one-sided 95% exact upper bound 0.131 (the figure now says "Hypothetical example; no observed failures", "example gate fails", "95% exact upper bound 0.131") |
| c, verdict box | Upper bound above ceiling: gate fails. Beta quantile 0.95, parameters 19 and 182 |
| c, the divide at 12 and 13 failures | ceiling cleared by 12 or fewer failures (caption of figS_ladder); ceiling missed |

# Added for fig_evidence_h (brief H, palette G, 2026-10-16)

Tables 1 to 6 above still apply. Tables 4 and 5 stay the home of the thresholds of A1 to A4 and of the full date rules; the H figure shows the axis names, the ids and a short date rule. Tables 7 and 8 are the record of the eight real PDB entries of panel a (written by `plots/fig_evidence_h_verify.py`, data in `plots/fig_evidence_h_verify.json`). Table 9 lists what the H figure shows differently or no longer says.

## Table 7. The eight real entries of panel a (identifier, chains, deposit date checked)

Source of every row: RCSB data API (`data.rcsb.org/rest/v1/core/entry` and `polymer_entity`), retrieved 2026-10-16; the deposit date is equal to `_pdbx_database_status.recvd_initial_deposition_date` of the mmCIF file from `files.rcsb.org` (asserted in the script). Chain letters are the author chains that the link computation used (the first copy of the antibody and of the antigen in the asymmetric unit that touch each other).

| Entry | Antibody chain (description, organism) | Antigen chain (description, organism) | Method, resolution | Deposited |
|---|---|---|---|---|
| 1MEL | A (VH single-domain antibody, Camelus dromedarius; the entry title names the lysozyme complex) | L (lysozyme, Gallus gallus) | X-ray, 2.5 A | 1996-06-06 |
| 1OP9 | A (HL6 camel VHH fragment, Camelus dromedarius) | B (lysozyme C, Homo sapiens) | X-ray, 1.86 A | 2003-03-05 |
| 1XFP | A (heavy chain antibody, Camelus dromedarius) | L (lysozyme C, Gallus gallus) | X-ray, 1.5 A | 2004-09-15 |
| 3G9A | B (Minimizer, Camelus dromedarius) | A (green fluorescent protein, Aequorea victoria) | X-ray, 1.614 A | 2009-02-13 |
| 3K1K | C (Enhancer, Camelus dromedarius) | A (green fluorescent protein, Aequorea victoria) | X-ray, 2.15 A | 2009-09-28 |
| 6YZ5 | F (Nanobody H11-D4, Lama glama) | E (spike glycoprotein, SARS-CoV-2) | X-ray, 1.8 A | 2020-05-06 |
| 7JVB | C (Nanobody Nb20, Lama glama) | A (spike protein S1, SARS-CoV-2) | X-ray, 3.287 A | 2020-08-20 |
| 9LH2 | B (MNb-11, Vicugna pacos) | A (spike protein S1, SARS-CoV-2) | X-ray, 2.3 A | 2025-01-11 |

Only 9LH2 is deposited on or after T* = 2025-01-01. The title of 1MEL in the RCSB record is "Crystal structure of a camel single-domain VH antibody fragment in complex with lysozyme"; the figure calls the entry by its identifier only.

## Table 8. Link record of panel a (plain tools, not the pipeline)

All seven pairs inside a group and all 21 pairs across groups were computed. Method: A1 local alignment (BLOSUM62, gap -10 / -0.5), identity over alignment columns and coverage of both sequences; A2 Kabsch superposition of the C-alpha atoms of the A1 alignment, TM-score normalised by the longer antigen (a lower bound of the optimum, no TM-align); A3 Jaccard of the antigen residues within 4.5 A of the antibody (occupancy above 0.50, the symmetry image with most contacts), mapped through the A1 alignment; A4 sequence between the YxC and W-G-x-G motifs, local identity and coverage. Thresholds as in Table 4. The drawn chip lists the axes that hold. Pairs across groups hold on no axis (largest values: A1 identity 0.35, coverage 0.22, TM-score 0.07, Jaccard 0.11; A4 coverage below 0.8 in all).

| Pair | A1 identity / coverage | A2 TM-score (lower bound) | A3 Jaccard | A4 identity / coverage | Axes that hold (chip) |
|---|---|---|---|---|---|
| 1MEL - 1OP9 | 0.61 / 0.98 | 0.94 | 0.02 | 0.46 / 0.42 | A1, A2 |
| 1MEL - 1XFP | 1.00 / 0.98 | 0.96 | 0.57 | 1.00 / 1.00 | A1 to A4 |
| 1OP9 - 1XFP | 0.61 / 0.98 | 0.94 | 0.02 | 0.46 / 0.42 | A1, A2 |
| 3G9A - 3K1K | 1.00 / 0.99 | 0.98 | 0.05 | 0.33 / 0.12 | A1, A2 |
| 6YZ5 - 7JVB | 1.00 / 0.99 | 0.95 | 0.54 | 0.44 / 0.45 | A1, A2, A3 |
| 6YZ5 - 9LH2 | 0.99 / 0.99 | 0.95 | 0.00 | 1.00 / 0.14 | A1, A2 |
| 7JVB - 9LH2 | 0.99 / 0.99 | 0.96 | 0.00 | 0.67 / 0.14 | A1, A2 |

A chip lists the axes that hold, written out ("A1, A2, A3"); "A1 to A4" is used only when all four hold. The figure shows seven of the seven same-group pairs (no pair is left out).

Second source (RCSB sequence search, search.rcsb.org, restricted to the eight entries, run in `second_source` of the script): the antigen sequence of each entry at 40 percent identity returns exactly the entries of its own group (A1 reproduced inside groups, no hit across groups). The CDR-H3 AADSTIYASYYECGHGLSTGGYGYDS occurs verbatim in the RCSB entity sequences of 1MEL and 1XFP and, searched at 80 percent identity, returns exactly these two entries. A2 and A3 have no second source.

## Table 9. What the H figure changed against the G figure (for the caption owner)

| Item | G figure | H figure |
|---|---|---|
| Panel a records | ten toy dots, three components, links labelled A1 to A4 | eight real PDB entries (id and deposit date) in three groups named by the antigen; each link shows the axes that hold; four named key chips |
| Panel a bins | Training, Calibration, Test (one violet) | Training, Calibration and "Held out" (the side that holds the group with the 2025 entry), white dashed (designed) with a strip "Hypothetical assignment" |
| Test bin name | Test | Held out, sub-line "test side; one entry is after T*": section 204 requires every test record to be deposited on or after T*, so the older members of the crossing group cannot be called test records without a rule that sets them aside (open point 1 in the notes) |
| Panel titles | a "Proposed component split", b none, c none | numbered steps: 1 Group linked entries (illustration), 2 Cut at a date (data), 3 Decide by the upper bound (hypothetical) |
| Panel b | first row "Proposed PDB split": grey left, violet right; dots for single dates, an arrow for SNAC-DB | first row "Proposed split by deposit date": indigo "Eligible before exclusions", maroon "Held out"; arrows (limits, start not stated) for Fromm et al., Origin-1 and SNAC-DB, a bar for the FoldBench window; axis title "date" |
| Panel c | three line styles, old verdict text | exact 95% upper bound (ink) with dots at each k, observed rate (dark amber, dotted), shaded pass zone for k up to 12, fail zone from 13, worked case k = 18 (observed 0.09, bound 0.131), ceiling 0.10; sub-line "Hypothetical example: 18 failures is a chosen number, not a result."; key "failure: a test case that misses the criterion; n = 200 test cases" |
| Bound values | 18/200 = 0.09, 0.1305 | the same; bound at k = 12 is 0.0954 (clears), at k = 13 is 0.1014 (does not) |
| Words removed from the figure | "Toy records", "Proposed component split", "example gate fails" | removed; "illustration", "Hypothetical example; no observed failures" and the footnote replace them |
| Wording removed after the review read | "worst rate the data allow" | replaced by "the upper bound, not the observed rate, decides pass or fail"; for the caption: the upper bound is the one-sided 95% exact (Clopper-Pearson) upper confidence limit of the failure probability; it is not a rate that the data forbid to be exceeded |

Dates the H figure does not draw (landscape.json, Origin-1): validation window 2024-01-01 to 2024-09-30 and test window 2024-09-01 to 2025-07-10. The figure shows only the training cut-off, as section 213 does (table `tab_213_panels`).
