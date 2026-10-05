# Repository layout

The Omniverso repository is a git-tracked Obsidian vault plus a small tooling tree. Every commit touches one section and is a scientific decision; the commit graph is the decision log, and `.omniverso/decisions.jsonl` is its machine-readable index. See [[Formatting/00 Markdown schema|Formatting §Markdown schema]] and `CONTRIBUTING.md` for the schema and workflow rules.

## 1. Repository root

The repository root sits under the `Omniverso/` directory of the host filesystem. Its top level is intentionally small.

```
Omniverso/
├── CONTRIBUTING.md                 — commit and decision-log contract
├── CONTINUATION.md                 — session hand-off notes
├── HOST-ACTIONS.md                 — host commands required for open gates
├── Makefile                        — release-gate entry points
├── documentation/        — the release Obsidian vault
├── .omniverso/                     — build metadata (inventory, deltas, decisions)
├── tooling/                        — non-vault build and audit code
├── data/                           — external inputs staged for tooling
├── handoff/                        — cross-tool JSON hand-off files
├── writing-guard-*.csv             — writing-guard calibration records
└── .writing-guard.json             — repo-scoped writing-guard configuration
```

The v12 vault is the writing surface; every authored artefact goes under it. Predecessor vaults (v10.1, v10.5, v11 and v12-sol) were the read-only source corpora during construction; provenance references to them elsewhere in the documentation are historical records of origin.

## 2. v12 Obsidian vault

The v12 vault names each of the 15 target sections as a directory. Every directory contains a `README.md` overview and numbered files following the [[Formatting/00 Markdown schema|markdown schema]]. Two non-section subtrees (`figures/` and `literature/`) carry the manuscript's per-figure prompts and the citation source objects.

```
documentation/
├── Engine/                            — mathematical and generative substrate
├── Technical stack/                   — stack, physics, developability, MCP
├── Hardware/                          — compute topology, memory, distribution
├── Architecture/                      — platform architecture, orchestration
├── Data curation & availability/      — dataset registry and evidence ledger
├── Data pre- and postprocessing/      — schema, shards, decoder pipeline
├── File system/                       — this section
├── Biological analysis/               — bio rationale and analysis
├── Formatting/                        — markdown schema, styles, figure register
├── TUI/                               — terminal-UI wireframes and state machine
├── SaaS/                              — service surface and container contract
├── Benchmarking/                      — validation ladder and reproducibility
├── Error management/                  — recovery, quarantine, discrepancy records
├── Guidelines/                        — operator and contributor guidelines
├── Workflow/                          — development plan and gate graph
├── figures/                           — per-figure prompts and manifest
│   └── prompts/
│       ├── fig-01-campaign.md … fig-16-platform.md
│       └── FIGURE-PROMPTS.json        — machine-readable manifest of the 16 figures
├── literature/                        — full-text source objects and MANIFEST.json
└── README.md                          — vault overview and gate hooks
```

Sections are directories, not `.md` files, because they hold multiple numbered pages. A section may cross-link to another with an Obsidian wikilink; every cross-link resolves inside the vault without a build step.

## 3. Tooling tree

The `tooling/` directory holds the non-vault code that supports the build. Each subdirectory owns one concern and never reaches across.

```
tooling/
├── log_decision.py                — decision-log CLI (writes to .omniverso/decisions.jsonl)
├── extract/
│   ├── extract_105.py             — pypdfium2-based 10.5 chapter extractor
│   └── inventory_105.py           — inventory of the extracted chapters
├── notify/
│   ├── bus.py                     — local event bus
│   ├── events.py                  — event schema
│   ├── notify.py                  — notifier entry point
│   ├── notify.sh                  — POSIX wrapper for host cron
│   ├── selftest.py                — self-test harness
│   └── adapters/                  — Telegram and file adapters
├── reconcile/
│   └── codex_review.py            — Codex / GPT-5.6 cross-review harness
├── container/                     — Apptainer .def, OCI Containerfile, validator
├── data/                          — dataset fetchers (see Dataset registry §9)
├── figures/                       — figure build helpers (see Formatting §Toolchain)
├── hardware/                      — hardware probes and inventories
└── citations/                     — Vancouver citation resolver and CITATIONS.json validator
```

Every entry point is one Python file with a `main()` function invoked from `notify.sh` or from a cron drop-in. None of them depend on Obsidian; the vault is treated as plain files on disk.

## 4. `.omniverso/` — build metadata

The `.omniverso/` directory holds machine-readable build metadata. It is version-controlled and its files are append-only in normal operation.

```
.omniverso/
├── 10.5-chapters/                — extracted 10.5 markdown chapters (pre-validation)
├── extracted-10.5/               — 39 validated chapter .md files (120170 words)
├── ADJUDICATION-001-removals.json — the binding chair rulings from Phase 1
├── decisions.jsonl               — one JSON object per decision (append-only)
├── delta-10.1-to-10.5.json       — machine-readable delta between the two corpora
├── DELTA.md                      — human-readable delta narrative
├── events.jsonl                  — the notify bus event journal
├── inventory-10.1.json           — inventory of the 10.1 vault
├── inventory-10.5.json           — inventory of the 10.5 chapters
├── phase2-visual/                — visual-system phase 2 records
├── reconciliation/               — Codex / GPT-5.6 cross-review outputs
├── state/                        — small state files touched by tooling
└── v11-content-map.json          — 10.1 and 10.5 source-block map onto the 15 v11 targets
```

`decisions.jsonl` is the primary decision log. Each line is one JSON object emitted by `tooling/log_decision.py`; the schema mirrors the CLI arguments: `actor`, `phase`, `decision`, `alt`, `evidence`, and one of `reversible` or `irreversible`. A reader can reconstruct the entire authoring history by walking the file forwards.

## 5. File formats

Every object has one declared format. The build refuses formats not in this table.

| Extension | Purpose | Producer |
|---|---|---|
| `.md` | Obsidian markdown, plain text | Author, extractor, generator |
| `.yaml` | Layout skeleton, figure source, run-card contract | Design-system tooling |
| `.json` | Machine-readable metadata; digests, inventories, deltas | Extraction, inventory, delta tooling |
| `.jsonl` | Append-only event journal or decision log | `log_decision.py`, `notify` bus |
| `.pdf` | Reference corpus objects and figure exports | Author, external source |
| `.svg` | Rendered figures | Figure toolchain |
| `.png` | Raster figure exports and thumbnails | Figure toolchain |
| `.xml` | Structured full-text (PMC JATS) | External source |
| `.html` | Snapshotted implementation documentation | External source |
| `.a3m` | Multiple sequence alignments | MSA service |
| `.mmcif` / `.cif` | Structural data | External source, curation |
| `.pdb` | Structural data (legacy) | External source, curation |
| `.h5` / `.zarr` | Feature stores and tensor caches | Shard packer |
| `.sha256` | Digest sidecar for a stored object | Curation |

## 6. Naming conventions

- **Section files.** `NN Title.md` with a two-digit prefix that fixes the file's position in the section.
- **Datasets and manifests.** `data/<object>/<snapshot>/<file>`; the snapshot is a date, release, or commit; the file is the acquired byte with a `.sha256` sidecar.
- **Figures.** `figures/prompts/fig-NN-slug.md`; each prompt file carries the figure's claim, label inventory, numeric values, panel geometry, palette hexes and negative constraints for the image-generation agent. The 16 prompts are indexed by `figures/prompts/FIGURE-PROMPTS.json`.
- **Extraction outputs.** `.omniverso/extracted-10.5/NN-chapter-slug.md`.
- **Run cards.** `run-card.json`, always sibling to the invocation's output directory.

## 7. Ignore rules

`.gitignore` names the small set of build artefacts that must not be committed. Every intermediate build product lives outside the vault under `/tmp/` or under a stage-specific scratch directory named in [[Data curation & availability/00 Dataset Registry#7.2 Peak — M.2 scratch leg|Dataset registry §7.2]]. Committing a stale scratch file breaks the D0 conservation check on the next run.

## 8. Related pages

- [[File system/01 Data plane and provenance|01 Data plane and provenance]] — Cluster A and B roles and the transfer contract.
- [[Data curation & availability/00 Dataset Registry|Dataset registry]] — storage reservations and reserve policy.
- [[Formatting/00 Markdown schema|Formatting §Markdown schema]] — the exact wikilink and header rules for `.md` files.
- [[Workflow/00 Overview|Workflow §Development plan]] — the phase-to-gate crosswalk that owns each build stage.
