# Markdown schema

Every authored file in the v11 vault is plain Obsidian markdown. This page fixes the exact schema; the writing-guard, the render pipeline, and every downstream renderer read the same rules.

## 1. File-level rules

- **No YAML front matter, no tags, no metadata headers.** A file begins with its H1 and nothing else.
- **File naming.** `NN Title.md`, with a two-digit prefix that fixes the file's position in its section. `README.md` is the section overview and has no prefix.
- **Encoding.** UTF-8; hard line breaks between paragraphs; no trailing whitespace.
- **Locale.** English text; British spellings are the default (see the writing-guard glossary).

## 2. Headings

- **H1.** `# Title` in sentence case, no leading number, one per file.
- **H2.** `## N. Title` with a section number: `## 1. Roster`.
- **H3.** `### N.N Title`: `### 1.1 Pretraining and structural ground truth`.
- **H4 and deeper.** Reserved for exceptional nesting; a section that needs H4 usually wants a new numbered H3 instead.

Do not repeat the H1 as an H2. Every H1 is unique inside the vault.

## 3. Wikilinks

Obsidian wikilinks are the canonical cross-reference form:

- `[[<directory>/NN Title]]` — link to a file.
- `[[<directory>/NN Title#Section]]` — link to a heading inside a file.
- `[[<directory>/NN Title|display text]]` — link with a rendered label.

A cross-section link uses the section directory name; a same-section link may omit it. External URLs use standard markdown links `[label](https://…)`. Escaped wikilinks (`\[\[…\]\]`) are forbidden.

## 4. Figure references

A figure reference is a wikilink to the figure's prompt file:

```
[[figures/prompts/fig-NN-slug|Figure NN — display label]]
```

The prompt file is the authoritative description of the figure: it carries the figure's claim, verbatim label inventory, numeric values, panel geometry, palette hexes and negative constraints. Rendered exports (SVG, PDF, PNG) are downstream artefacts produced by the image-generation agent; they are referenced from the prompt file rather than embedded directly. The 16 manuscript figures live under `documentation/figures/prompts/` and are indexed by `figures/prompts/FIGURE-PROMPTS.json`.

## 5. Math

- **Inline math.** `$ … $`, no whitespace inside the delimiters.
- **Display math.** `$$ … $$` on its own line.
- **Macros.** Standard LaTeX. Custom macros are declared in the section that first uses them.

## 6. Code fences

- **Language tag.** Every fenced block declares its language: `bash`, `yaml`, `mermaid`, `text`. A bare fence is rejected.
- **Mermaid.** Fenced with `mermaid` and used only for topology (nodes and edges), never for statistical charts.

## 7. Tables

Pipe tables with an alignment row are the canonical form. Every column has an alignment marker (`:---`, `---:`, `:---:`). Single-column data renders as a bullet list; the pipe-table form requires two or more columns.

## 8. Citations

Vancouver style. Citations are numbered in order of appearance, `[1]`, and the section closes with a `## References` list. Every reference either has a Crossref-resolved DOI or an arXiv id verified against the arXiv API, with the resolved title recorded in the section's `CITATIONS.json`. A DOI that has not been resolved is a fabricated citation.

## 9. Registry and manifest references

Registry, manifest, and schema file names are written in backticks: `` `data.lock` ``, `` `run-card.json` ``, `` `data/manifests/_schema.yaml` ``. Manifest paths use forward slashes.

## 10. Callouts

Obsidian's `> [!note]` callout blocks are allowed but reserved for authoring notes that survive commit. The reader-facing spec never depends on a callout for load-bearing content; move that content into the body.

## 11. Line and paragraph rules

- One idea per sentence.
- One topic per paragraph.
- One `1. 2. 3.` numbered list per group. Do not insert a heading between list items — the renderer will not re-join the list.
- Em dashes ` — ` are used sparingly. The prose guard flags a density above six per 1,000 words.

## 12. Prose gate

Before commit, every `.md` file is checked with:

```bash
python3 /home/user2/.writing-guard/bin/prose_guard.py --brief FILE
```

Every ERROR finding is fixed. Warnings are advisory; a fired abstraction rule usually means a sentence has named a category instead of a thing.

## 13. Related pages

- [[Formatting/01 Style guide|01 Style guide]]. visual and typographic rules for rendered figures.
- [[Formatting/02 Figure toolchain|02 Figure toolchain]]. the plate contract and QA rules.
- [[Formatting/03 Tool documentation index|03 Tool documentation index]]. the 47 locally fetched implementation snapshots.
- [[Formatting/04 Plate register|04 Plate register]]. the 16 manuscript plates.
