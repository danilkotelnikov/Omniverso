# Figure contract

The figure contract converts one manuscript-figure specification into one reproducible instruction for an image-generation agent. Each figure is a prompt file under `figures/prompts/fig-NN-slug.md`, and the 16 manuscript figures are indexed by `figures/prompts/FIGURE-PROMPTS.json`.

## 1. Prompt file contract

Each prompt file contains, at minimum:

```
figures/prompts/fig-NN-slug.md
```

Inside the file:

- the figure's claim in one sentence;
- the target manuscript section and consumers;
- the copy-paste prose block that briefs the image-generation agent;
- the verbatim label inventory the rendered figure must display;
- the numeric values that appear on axes, ticks, and annotations;
- the panel set and canvas geometry (widths and depths in millimetres);
- the palette hexes for every stroke, fill and text mark;
- the negative constraints, i.e. what the figure must not contain.

A prompt file that omits any of these fields is not admitted. The manifest at `figures/prompts/FIGURE-PROMPTS.json` records per-file assertions (labels, source-only strings, numeric values, panel-set match, manifest agreement). The SHA-256 baseline used by `make verify-digests` lives separately in `figures/prompts/DIGESTS.json`, with one entry per prompt file plus one entry for `FIGURE-PROMPTS.json` itself.

## 2. Cross-referencing figures from documentation

Documentation sections cite a figure by wikilink to its prompt file:

```
[[figures/prompts/fig-05-flow-training|Figure 5E–F]]
```

The wikilink resolves without a build step, and the display alias supplies the manuscript-form figure label. A section may cite a specific panel by naming it in the display alias; the panel identifiers are enumerated inside the prompt file's panel-set field.

## 3. Panel-level provenance

Each prompt file records, per figure:

- the target manuscript section and every section that cites the figure;
- the copy-paste prose block used to brief the image-generation agent;
- the label inventory, numeric values, geometry, palette hexes and negative constraints;
- the checksum baseline is a per-file SHA-256 held in `figures/prompts/DIGESTS.json`, recomputed on every run by `tooling/links/check_digests.py` and mirrored into the digest report at `.omniverso/gate-reports/digests.json`.

Rendered outputs (SVG, PDF, PNG) are downstream artefacts produced from the prompt by the image-generation agent; they are not tracked as gate inputs in this release.

## 4. Gates

The figure contract is checked by two gates in the release sweep:

- `make verify-links` resolves every wikilink to a prompt file under `figures/prompts/`.
- `make verify-digests` recomputes the SHA-256 of every prompt file against the baseline recorded in `.omniverso/gate-reports/digests.json`.

## 5. Related pages

- [[Formatting/00 Markdown schema|00 Markdown schema]]: how figures are referenced in `.md` files.
- [[Formatting/01 Style guide|01 Style guide]]: typography, palette, and page geometry.
- [[Formatting/04 Plate register|04 Plate register]]: the 16 manuscript figures indexed by claim.
- [[File system/00 Repository layout|File system §Repository layout]]: the `figures/` directory location.
