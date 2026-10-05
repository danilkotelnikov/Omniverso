# The house rules

These rules apply to every audience. If a guide has an exception, the
exception is explicit; anything not marked as an exception falls under
these rules.

## 1. Writing guard

Every markdown file produced under `documentation/` passes
the prose guard before it is committed:

```
python3 /home/user2/.writing-guard/bin/prose_guard.py --brief FILE
```

The guard is calibrated on this exact corpus at 54/54 tests passing.
Every `ERROR` is fixed. Warnings are advisory but a fired abstraction
rule usually names the concrete failure to correct.

The house tone is a laboratory notebook or methods section: precise
terminology, one idea per sentence, no editorialising vocabulary.
Explicitly refused vocabulary: `robust`, `powerful`, `seamless`,
`comprehensive`, "state-of-the-art" outside a direct source quotation.
Crucially, prose must be humanized properly and carefully, without being overtuned or exhausting the reader with sheer volume. The dissertation must be understandable in the first place, ensuring math is carefully explained rather than heavily relied upon to the detriment of clarity. Architectural schematics and code snippets must be publication-grade.

## 2. Citation rule

Vancouver style. Numbered in the order of appearance in the file.
Reference list at the end of the file under `## References`.

A DOI or arXiv identifier that has not been resolved against
`https://api.crossref.org/works/<doi>` or
`http://export.arxiv.org/api/query?id_list=<id>` is a fabricated
citation [1]. Every citation is entered into the section's
`CITATIONS.json` with the Vancouver number, identifier, resolved title,
resolver, and local corpus path.

If a source cannot be resolved, it is cited as unavailable or dropped.
It is never paraphrased as if read.

The `literature/` directory holds 163 papers
with 44 full texts. Their headers carry the real identifiers and are the
primary base for anything the platform cites.

## 3. Decision log

Every design or scientific decision appends one JSON object to
`.omniverso/decisions.jsonl` [2]. Use `tooling/log_decision.py`; never
hand-edit the log. The log is grep-able and diff-able, and it survives
across sessions.

Schema:

```
{
  "ts":                       ISO-8601 UTC with 'Z' suffix,
  "actor":                    who or what made the decision,
  "phase":                    "phase-0" ... "phase-8" or "meta",
  "decision":                 one-sentence summary,
  "alternatives_considered":  list of strings, may be empty,
  "evidence":                 list of strings (paths, urls, anchors),
  "reversible":               bool
}
```

## 4. Commit policy

One section per commit. The subject line is `<section>: <what changed>`
in the imperative mood, 72 characters maximum [2]. The body covers
what moved, why now, and what was ruled out. Every commit ends with an
`Evidence:` trailer naming the artefacts a reviewer must inspect.
Additional trailers when applicable: `Reconciled-by`, `Adjudicated-by`,
`Risk-class`, `Gate`, `Amends`.

## 5. Prose gate order

The gate order at commit time is:

1. `prose_guard.py --brief` on every changed `.md` file. All errors are
   fixed.
2. `CITATIONS.json` reconciled against the file's identifiers. All
   references present, all identifiers resolved.
3. `git commit` with the subject, body, and Evidence trailer per §4.
4. `section_committed` event on the notification bus. See
   [[Error management/06 Notification bus wiring#2. Event types]].

A commit that fails at any step is refused. Do not clear the failure by
weakening the check; fix the source.

## 6. Sandbox and host rules

The sandbox writes only to the granted host paths named in the task
contract. The sandbox never runs `rm` on a host path; use
`delete_host_files` for that, and only with a stated reason. A denied
`request_network_access` or `request_host_access` is final; do not
re-request the same target.

## 7. Volume conservation

Merges from 10.1 into 10.5 (and the reverse) take the union of content
unless an adjudication record explicitly rules otherwise [3]. Any
content present in 10.1 or 10.5 but absent from v11 requires an explicit
adjudication record [4].

## References

1. Omniverso task contract OMNI-V11-001 §citation rule.
2. `CONTRIBUTING.md`.
3. the removal adjudication record.
4. Omniverso task contract OMNI-V11-001 §stopping_rules.
