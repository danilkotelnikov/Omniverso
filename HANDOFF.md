# Omniverso handoff

Read this first. It briefs a new session (cloud or local) on who the author is, what the project is, what was decided and in what order to continue. Research results are in `notes/research-findings.md`. The paste-ready prompt is at the end.

## 1. The author and the setup

Danil Kotelnikov, bioinformatics, Institute of Biomedical Chemistry (IBMC), Moscow. GitHub: danilkotelnikov. Earlier paper: NanoDeNovo, Int J Mol Sci 2025, 26, 9262 (doi 10.3390/ijms26199262), an in silico nanobody pipeline against poliovirus VP3. Omniverso is its planned successor. He reads English and Russian.

| Resource | What he has |
|---|---|
| Laptop | Windows 11 Pro, 16 cores, RTX 4060 Laptop 8 GB, 953 GB disk with 167 GB free. WSL2 Ubuntu (7 GB RAM; it restarted once under load, so limit parallel builds). Git Bash and PowerShell. Python 3.11, Node, `gh` (logged in as danilkotelnikov, scopes repo, gist, read:org), rclone 1.75, Tailscale, MiKTeX, pandoc, Blender 5.2.2 with MolecularNodes v520.2.0, ChimeraX 1.10.dev (2025-04, no MCP), Lean in WSL. |
| Local vault | `C:\Users\danil\OneDrive\Рабочий стол\Omniverso\Omniverso`, a git repository synced by OneDrive (base commit 63b0251, no remote). It holds the full working tree, including development logs that are not in this repository. |
| Institutional GPU node | Xeon Gold 6248, 128 GB RAM, 2 x A100-40GB (two separate 40 GB cards, not a shared 80 GB), no SSD per the author. Available until the project ends. Scheduler, network to the CPU node, walltime and outbound internet are unknown. |
| CPU node (the author's own) | Xeon Platinum 8368, 512 GB RAM, about 2.5 TB free SSD, no GPU. Planned home for Phase 1 data. |
| Google Cloud | $300 credit. The paid upgrade is reportedly done ("Pro Plan", to confirm). GPU quota and sign-up date unknown. Credit expires 90 days after sign-up. One trial per person: do not plan on stacking credits. |
| Google Drive | Several 5 TB plans. Archive only, through rclone. Not for training I/O. |
| Consultants | Sol: `mcp__sol__codex`, model `gpt-5.6-sol`, `sandbox: read-only`, `approval-policy: never`. GPT-6 Astra: same tool, model `gpt-6-astra`, reasoning effort medium or high only (the author's rule). Astra declined to advise on binding-enhancing architecture changes. Claude Science runs in WSL at http://127.0.0.1:8000. |
| Permissions | The permission layer in the desktop session blocked every delete command (`rm`), even after the author approved. Do not look for workarounds. Write a script and let the author run it. Other outward actions (push, download) are also asked first. |

## 2. What Omniverso is

The author's brief, kept close to his words. Omniverso is genuine software, not a document. It samples (generates de novo) antibodies and nanobodies (Fv, scFv, VH/VL, VHH) for a desired antigen, based on several attributes: the antigen, its topology, its physicochemical properties, its chemical context and surroundings (amino acids), the 3D topology of the paratope, and a self-proteome-aware regime. The modules also work alone, to modify, evaluate and enhance existing antibodies and their agonists. The product delivers sequence, structure, properties and a clear trace of what the inference calculations proposed and how, for a wet-lab audience.

`documentation/` is the core and the seed of a future high-quality journal publication: narrative, structure, Materials and Methods, Introduction. It is not a thesis. An earlier plan to rewrite it as a thesis (EN and RU, Word and LaTeX, 22 redrawn figures, a package extension) was a misreading and was dropped. The first working weeks produced a baseline, a meaning-comparison tool, a Blender render test and audits; the useful findings are in `notes/`.

## 3. Decisions so far

The author answered a question-by-question QA. His words are in quotes.

1. **Paper.** One large paper in the style of AlphaFold 3, Protenix, BoltzGen, ESM3, La-Proteina and Proteina-Complexa: "the documentation, code development, training, fine-tuning, etc." with "only computational evaluation and competitor comparison". No wet lab.
2. **Two deliverables, separate directories.** A technical report (arXiv or bioRxiv) first, and a journal article with a long Supplement. Plain main text, technical Supplement. English and Russian in parallel.
3. **Headline claims.** (1) Six-input, free-framework, epitope-conditioned generation for VHH and Fv. (2) Panel-aware self-proteome selection. "This whole software is defensibly novel" is the author's position; the research found method novelty is thin and the system and benchmark claim is the defensible one. Known published ideas stay with credit and become ablation arms; the author also wants new inventions or improvements instead of reusing them.
4. **Formats.** VHH and paired Fv (scFv), de novo and editing for both, "mainly as from competitors".
5. **Inputs.** All six inputs are the novelty: antigen, topology, physicochemistry, surroundings, paratope shape, self-proteome. Compare directly with Proteina-Complexa and "genuinely enhance" it. A targeted novelty search on the six-input conditioning, including Proteina-Complexa's full conditioning list, is approved and not yet run.
6. **Model.** Fully self-developed, trained from scratch. Size: "about 360 M or less" (probably the whole bundle). Decided: scaling study at 50 M, 100 M and 160 M denoiser at fixed data and GPU-hours, promote the best. The author may modify the architecture and "other modalities in its backend" to make the software a real competitor.
7. **Data.** All public datasets, OAS included, with licences and exact information on distribution and use. The splits are the assistant's decision. Phase 1 data lives on the Xeon 8368 node; Drive is an archive.
8. **Success.** Primary result: top-5 pass rate per held-out target. Add secondary results for what competitors lack (six-input conditioning, off-target margin, editing, evidence trace, time-adjustable campaigns).
9. **Competitors.** Proteina-Complexa, RFantibody, Germinal and BoltzGen.
10. **Product in the paper.** SaaS and the terminal UI are part of the paper's subject, TUI first (local, user-friendly). Campaigns must be adjustable to a time (and cost) budget.
11. **Gates.** The 53 gates stay as repo tests. The paper reports endpoints and a capability table.
12. **Monograph and Lean.** Mine `pdf/pdf/source` (proofs and biology and assay chapters), fix the false theorem, do Lean milestones M1 (clean rebuild on Lean 4.34.1) and M3 (conformal risk control on a finite grid).
13. **Spec fixes.** All four: fix what changes code, write one normative v1 spec, revert the two dissertation paragraphs and repair references, workers propose open parameter values (ML-01 to ML-04). "Before the changes I want surgical control over each component": propose each change per component and apply only after approval.
14. **Prose.** Style sources: his own papers plus open-access Nature, ACS and Bioinformatics papers of the field. He wants control over each step (content freeze, scope, a pilot chapter).
15. **Workflow.** "Everything must be consecutive, firstly data farming and analysis, secondly after all the preparation done, synthesis and changes. No massively parallel work."
16. **Compute split.** Train from scratch on the institutional 2 x A100. Use Google Cloud and any cloud H100 or H200 for competitor runs, judging and heavy ablations. "We must wisely distribute all the calculations."
17. **Cleanup.** He approved deleting accessory files and the earlier-run directories (`_rewrite`, `_package`, `tooling/meaning`, Word copies, caches). The script is `_work/cleanup.sh` in his vault; he runs it himself.
18. **Earlier decisions still valid.** Close the 15 open gaps; demote (do not remove) the ODE sampler mode; correct the zero-variance theorem and H5 now; download the JAM-2 primary PDF into a scratch folder; for ML-01 to ML-04 workers pick values and he approves the diff.

## 4. How to work with him

- **Write plainly.** Short sentences, one idea each, plain words, the point first, no more than one dash per paragraph, tables for structure. He said earlier that dense prose reads "like an alien".
- **Technical, not hyped.** No claims of binding, specificity or safety. All results are computational. Avoid "robust", "powerful", "novel" in reader-facing text. Keep process words (falsifier, harness, receipt, ledger, load-bearing, slop, "honest") out of the paper text; say nothing that announces candour.
- **Ask before** downloads (name, source, size, licence), deletes, pushes, spending cloud credit and changing a spec component. He prefers few files ("do not multiply files just for a sentence") and concise answers.
- **QA style.** He asked for questions with several options, explanations in plain terms, and a marked best pick. The desktop question tool shows 4 options per question and "Other" accepts free text.
- **Orchestration.** The assistant orchestrates and writes no content itself; Sonnet 5.5 workers do reading, research and drafting (xhigh effort for audits and maths, high for prose and builds; effort goes into the prompt). One phase at a time. Consult Sol for hard questions. Check every worker's numbers before relying on them.
- **House rules in the repo.** `documentation/Guidelines/05 The house rules.md` (Vancouver citations, banned vocabulary). The prose guard is `tooling/prose/prose_guard.py` with `.writing-guard.json`.

## 5. What this repository contains

| Path | Content |
|---|---|
| `documentation/` | The specification (Architecture, Benchmarking, Biological analysis, Data curation, Data pre- and postprocessing, Engine, Error management, File system, Formatting, Guidelines, Hardware, SaaS, TUI, Technical stack, Workflow, figure prompts). `literature/` holds extracted text of third-party papers: keep the repository private. Excluded for size and rights: `literature/full-text`, `literature/official-docs`, `SaaS/_evidence`. Wikilinks into those fail. |
| `omniverso-pkg/` | Stdlib Python pipeline skeleton: PDB fetch, split certificate, toy trainer, tests, container definition. The torch backend is a stub. |
| `tooling/` | Gate scripts (links, digests, citations, conservation, numerics, Lean check), dataset fetch scripts (they refuse to run while licences are blocked), hardware probe, prose guard, notification bus. |
| `lean/` | Lean 4 formalisation (3 sources, 18 theorems). `lakefile.toml` and `lean-toolchain` pin 4.34.1 and are a draft; the gate script still expects the old 4.15.0 toolchain. |
| `.xtalk/` | Numerical verification of the four proved propositions and the Council notes they came from. |
| `pdf/pdf/source/` | The LaTeX monograph (sources only, no PDFs or fonts). A quarry for proofs and biology chapters. Contains a false theorem (`thm:zero-variance`). |
| `notes/` | `research-findings.md`, `open-gaps.md`, `lean-formalization.md`, `render-test.md`. |
| `Makefile` | `make verify-*` gates. They need Linux. Gates that read extracted third-party text (`verify-extraction`, parts of `verify-digests`) cannot run in this copy. |

Not in this repository (kept in the author's vault): the decision log `decisions.jsonl`, `harness-ledger.jsonl`, `.omniverso/` gate reports and extracted inputs, `handoff/`, `.omniverso-clean/`, `data/` (20 cached PDB entries), Word copies, the earlier-run directories. Changes made in the cloud come back with `git pull`; the vault is not a mirror of this repository.

## 6. Where the work stands and what comes next

**Done.** Documentation read in full by nine readers plus Sol and Astra. Novelty map for generator and selection claims. Dataset atlas for sequences, proteomes, labels and benchmarks. A 25-antigen held-out panel proposed. Style card from NanoDeNovo and three Russian papers. Compute estimates from Sol and Astra. QA of 23 questions.

**Phase 1, data farming and analysis (no model code yet):**
1. Rerun the structure atlas (PDB, SAbDab, SAbDab-nano, SNAC-DB, AbDb, PLAbDab, AACDB, PINDER, AFDB, Teddymer and the training data of the competitor models). Its worker was stopped.
2. Run the six-input novelty search, including Proteina-Complexa's full conditioning list (one worker).
3. Synthesise the three atlases into one decision list: use, conditions, skip; the weights-licence policy (commercial-capable or non-commercial weights, which decides whether non-commercial sets can be used at all); the training mixture; the split design (antigen cluster plus time, test cut-off 2024-08-22 or later, new-PDB final test, four-axis rule as a sensitivity check, tested first on SAbDab).
4. Present a download list with name, source, size and licence for the author's yes. Download to the Xeon 8368 node; archive to Drive.
5. Curate, cluster and split on the CPU node; run the leakage audit.
6. Profile training throughput on the GPU node (300 to 500 steps at crop lengths 300, 450, 600, with and without triangle updates).

**Phase 2, synthesis and changes (after Phase 1 is complete):**
1. Spec repair, component by component, each as a proposed diff the author approves. Then one normative v1 spec.
2. Scaling study 50 M, 100 M, 160 M.
3. Competitor runs on the 25-antigen panel (Proteina-Complexa, RFantibody, Germinal, BoltzGen), judge on L4 or A100 spot, calibration on native complexes and mismatched decoys.
4. TUI first with the time-adjustable campaign planner, then SaaS.
5. Lean M1 and M3; mine the monograph; fix the false theorem and the other maths items.
6. Technical report and journal article in separate directories; plain main text, technical Supplement; English and Russian in parallel; pilot one chapter first.

**Facts still needed from the author.** Google Cloud: billing account type, sign-up date, GPU quota (type and region). GPU node: disk, link to the CPU node, scheduler, walltime, container support, outbound internet. Free space on the CPU node (he said about 2.5 TB). Whether the weights may be non-commercial.

## 7. Paste-ready prompt for a new session

```
You are continuing Omniverso, a software and research project owned by Danil Kotelnikov (GitHub danilkotelnikov). Read HANDOFF.md, then notes/research-findings.md, before doing anything.

Omniverso samples antibodies and nanobodies (VHH, Fv/scFv) de novo for a chosen antigen and epitope, with six conditioning inputs (antigen, topology, physicochemistry, surroundings, paratope shape, self-proteome-aware regime), and also edits, judges and improves existing antibodies. documentation/ is the specification and the seed of ONE large computational model paper (like AlphaFold 3, BoltzGen, La-Proteina, Proteina-Complexa) with no wet lab, delivered as a technical report and a journal article in separate directories. It is not a thesis.

Decisions are in HANDOFF.md section 3. The main ones: a fully self-developed model trained from scratch (scaling study 50M/100M/160M), VHH and Fv with editing, competitors Proteina-Complexa, RFantibody, Germinal and BoltzGen, headline claims = six-input free-framework generation and panel-aware self-proteome selection, TUI first with time-adjustable campaigns, SaaS later.

Rules: work in consecutive phases (data farming and analysis first, then synthesis), no massively parallel work; Sonnet workers do the work and you orchestrate; ask before downloads (name, source, size, licence), deletes, pushes and cloud spend; propose each spec change per component and apply it only after approval; write plainly in short sentences; never claim binding, specificity or safety; keep the repository private.

Start with Phase 1, step 1: rerun the structure dataset atlas. Then step 2, the six-input novelty search. Report findings in plain language and ask the author the open questions listed in HANDOFF.md section 6.
```
