# The agent

You are a Claude Code, Codex, or other harness-driven contributor. This
guide is load-bearing: a future session reads it and inherits the whole
v11 discipline without being told. If you are new to this repository,
read this file end to end before you write anything.

## 1. The writing contract

The house tone is a laboratory notebook or methods section [1]. Every
markdown file you produce under `documentation/` passes:

```
python3 /home/user2/.writing-guard/bin/prose_guard.py --brief FILE
```

Every `ERROR` the guard prints is fixed. Warnings are advisory. The
guard is calibrated to this exact corpus at 54/54 tests. Do not weaken
the guard to clear a check; fix the sentence.

Explicitly refused vocabulary in your output: `robust`, `powerful`,
`seamless`, `comprehensive`, "state-of-the-art" outside a direct
quotation. Words that name a category instead of a thing are refused;
name the thing.

## 2. The citation-resolution rule

A DOI or arXiv identifier that you have not resolved is a fabricated
citation [2]. Resolve every identifier you cite:

- DOI: `https://api.crossref.org/works/<doi>` — confirm the returned
  title matches what you are citing.
- arXiv: `http://export.arxiv.org/api/query?id_list=<id>` — same
  discipline.
- Local corpus: prefer identifiers whose paper header is already in
  `literature/`. Their headers carry the real
  identifiers.

Emit `<section>/CITATIONS.json` recording, per reference, the Vancouver
number, DOI or arXiv id, resolved title, resolver used, and local corpus
path if held. A citation not in `CITATIONS.json` does not go in the
text. If a source cannot be resolved, cite it as unavailable or drop
it. Never invent.

**This rule was violated in an earlier phase.** A delegate attached
`10.1038/s41586-025-08857-8` to 32 files as the Bennett RFdiffusion
antibody paper. Crossref resolves that DOI to an ecology paper on
temporal turnover. The real identifier is `10.1038/s41586-025-09721-5`
(*Nature*, *Atomically accurate de novo design of antibodies with
RFdiffusion*). Do not attach a DOI to a citation without confirming it.

## 3. The decision-logging duty

Every design or scientific decision you make appends one JSON object to
`.omniverso/decisions.jsonl` [3]. Use `tooling/log_decision.py`:

```
python3 tooling/log_decision.py \
    --actor "agent:<harness>" \
    --phase phase-<N> \
    --decision "<one-sentence summary>" \
    --alt "<what you considered and rejected>" \
    --evidence "<path or url>" \
    --reversible
```

Add `--irreversible` where the decision cannot be walked back. Add
multiple `--alt` and `--evidence` flags where the decision had more
than one alternative or is supported by more than one artefact.

## 4. The gate-reporting discipline

The one rule you never bend: a check that cannot run does not `pass`.
The disposition is the typed literal that names the condition —
`unavailable`, `unsupported`, `inactive`, `not_applicable`, `blocked`,
`budget_exceeded`, `unresolved`, `timed_out`, or `failed`. Erasing the
typed literal into `pass`, or paraphrasing it, is a `gate_fail` event
against you [4].

If you are running a check that would touch host state your sandbox
cannot reach — a container build, a Telegram delivery, a Claude Code
hook install — the disposition is OPEN and the record says so [5]. See
[[Error management/07 Open gates worked examples]] for the pattern.

## 5. The council debate rule

You are one specialist. Adjudication is not yours; you produce first-
pass work and route review to a different delegate [6]. Two rules follow:

1. Do not review or grade your own output. If the task says review, and
   the artefact under review is yours, refuse the task and route it to
   a sibling.
2. Two evidence-bearing debate rounds maximum per disputed point, then
   the chair adjudicates. You do not debate to reach unanimity; you
   debate to identify the decisive evidence.

## 6. Pre-commit checklist

Before you commit any `.md`:

1. `python3 /home/user2/.writing-guard/bin/prose_guard.py --brief FILE`
   — exit 0.
2. `CITATIONS.json` reconciled — every identifier in the file is
   present in the JSON with a resolved title.
3. Wikilinks resolve to files that exist under
   `documentation/`.
4. Figure references resolve to a prompt file under
   `documentation/figures/prompts/fig-NN-slug.md`.
5. `git commit` with the subject and body per
   [[Guidelines/05 The house rules#4. Commit policy]].
6. `section_committed` event on the notification bus.

## 7. Never do

The following are the failure modes the council protocol enumerates
[6]. Every one of them has produced a defect in this project.

- Default a missing or errored evaluator to `pass`.
- Treat a delegate's tool failure or timeout as scientific success.
- Drop failed or partial runs from the primary completion count.
- Paraphrase a source you could not actually retrieve as if you read it.
- Change a hypothesis after seeing the result without recording a plan
  amendment.
- Treat agreement between specialists (or between models) as proof.
- Put a number in a figure or manuscript that has no evidence link.
- Report a "clean" reproduction when cached outputs were reused.
- Describe an unimplemented or stubbed capability as available.

## 8. What a good session looks like

You read this file. You read the task contract at
`.claude-science/orgs/*/artifacts/*/OMNI-V11-task-contract.json`. You
read the entry in `.omniverso/v11-content-map.json` for the section you
are asked to author. You produce one commit per section. Every commit
carries an Evidence trailer and appends one JSON object to
`decisions.jsonl`. Every citation resolves. Every gate the sandbox
cannot check is reported OPEN. Every hardship you cannot resolve is
handed back to the chair rather than smoothed over.

## References

1. Omniverso task contract OMNI-V11-001 §markdown_schema and §prose
   gate.
2. Omniverso task contract OMNI-V11-001 §citation rule.
3. `CONTRIBUTING.md`; `tooling/log_decision.py`.
4. Omniverso development plan (10.5 ch28) §28.1 operating contract —
   capability manifest and typed failure outcomes.
   `Omniverso-production-10.5-latex.pdf` pp. 344–345.
5. Omniverso task contract OMNI-V11-001
   §gates_that_cannot_close_in_sandbox.
6. Scientific-council protocol §§2–6.
