# Formatting

The Formatting section owns the rules that let every reader, every renderer, and every downstream stage read the same bytes the same way. It covers the markdown schema, the style guide, the figure toolchain, the figure register, and the index of locally fetched implementation documentation.

## Files

- [[Formatting/00 Markdown schema|00 Markdown schema]]. The exact H1, H2, H3, wikilink, embed, math, and table rules. This is the schema the writing-guard reads and every authored `.md` file conforms to.
- [[Formatting/01 Style guide|01 Style guide]]. Typography, colour policy (monochrome by default), figure page geometry, and the acceptance rules for a publishable plate.
- [[Formatting/02 Figure toolchain|02 Figure toolchain]]. The prompt-file contract, the cross-reference rules, and the two release-gate checks that cover the figure set.
- [[Formatting/03 Tool documentation index|03 Tool documentation index]]. The 47 locally fetched implementation snapshots the citation register resolves to.
- [[Formatting/04 Plate register|04 Plate register]]. The 16 manuscript figures indexed by claim, the 18-row documentation-diagrams disposition table, and the eight prototype templates that establish the visual grammar. The authoritative per-figure specifications live in [[figures/prompts/fig-01-campaign|figures/prompts/fig-NN-slug.md]] and are indexed by `figures/prompts/FIGURE-PROMPTS.json`.

## Scope

The 16-figure plan is carried forward from earlier vaults under the Phase-1 binding ruling (see the task contract). The 10.5 monochrome figure register is retained as a derived print profile — one figure per major chapter for the plain LaTeX book — and does not replace the 16 documented figures. The authoritative per-figure specifications now live under `documentation/figures/prompts/fig-NN-slug.md`, one prompt per figure; the image-generation agent owns rendering.

## Position in the pipeline

Every authored `.md` file passes `python3 /home/user2/.writing-guard/bin/prose_guard.py --brief` before commit. Zero remaining ERROR findings is the acceptance rule. Every per-figure prompt file under `figures/prompts/fig-NN-slug.md` is content-addressed by the digest gate (`make verify-digests`) against the baseline in `.omniverso/gate-reports/digests.json`. Every source citation lives in the section's `CITATIONS.json` and resolves through [[Data curation & availability/03 Claim approval|Claim approval]] and [[Data curation & availability/04 Original source objects|04 Original source objects]].
