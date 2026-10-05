# Agent orchestration

The multi-agent structure that drives Omniverso development is recorded here.
It merges the 10.5 revision §31 with the council structure that actually built
v11: a chair, delegated specialists, GPT-5.6 cross-review, and machine-readable
adjudication. That pattern is therefore authoritative for later agentic
development.

## 1. Roles

**Claude Opus is the lead scientific chair.** GPT-5.6 Sol runs in a
separate Codex session as the independent cross-reviewer [1]. A bridge
may mediate messages only after a read-only, `dry_run: true` bridge
profile passes MCP policy and security recovery [1]; the archived live
mapping is retained as a historical record and never resolved as an
execution route.

**Claude project subagents provide bounded exploration, domain review,
implementation support and continuity.** They do not replace the
independent Codex primary [1]. Project roles live in `.claude/agents/`.
Read-only roles deny `Write` and `Edit`. Writing roles use isolation
via `--worktree` sessions; no two writers own overlapping files or
shared mutable data [1].

**Agent teams are experimental, costlier and disabled by default** [1].
Enable them only in a local or session setting when Claude teammates
must communicate directly; agent teams do not automatically isolate
writers in worktrees.

## 2. Council protocol (v11 practice)

The council structure used to build v11 is a specialisation of the
generic council protocol [2]. Every session that continues Omniverso
follows the same shape:

### 2.1 The chair

The chair proposes, integrates and adjudicates. It does not certify
its own synthesis [2]. Concretely, the chair session:

- writes the task contract for the whole build and saves it as an
  immutable artefact whose version_id every specialist reads;
- classifies risk per §3;
- dispatches specialist delegates by `host.delegate([...])` with the
  same task-contract marker in each `task` string;
- collects results with `host.collect`;
- adjudicates disagreements per §4.

### 2.2 The specialists

Every specialist is one delegated frame. Every delegated frame is
sandboxed by construction (isolated context, isolated kernel, no
shared variables with the chair). Specialists relevant to Omniverso:

- `SCI_LITERATURE_ANALYST`, corpus retrieval and novelty scoping.
- `SCI_AI_ENGINEERING_REVIEWER`, read-only audit of ML claims,
  benchmarks, agent-evaluation designs.
- `SCI_FIGURE_REVIEWER`, figure-bundle verification against declared
  data and claims.
- `SCI_MANUSCRIPT_EDITOR`, humane-writing editorial pass (never on
  self-authored copy).
- `SCI_REPRODUCIBILITY_AUDITOR`, clean-environment replay of
  computational claims.
- `SCI_CHANGE_REVIEWER`, cross-review of one specialist's output by
  a peer specialist.

The pattern is fixed: **the profile that produced an artefact is never
the one that reviews it** [2]. Route review to a different specialist
by name even when the chair is confident the work is fine.

### 2.3 Subagentic Processing for Chapters (HoH)

The production of chapters in Part IV and V employs a heavily parallelized Harness-of-Harness (HoH) workflow:
- **Parallel Subagent Assignment**: Each chapter is assigned to a single subagent or a pair of subagents running concurrently.
- **Cross-Validation**: Subagents cross-validate each other's output using the independent `hoh-qa` evaluator, enforcing strict HoH bounds (no self-approval).
- **Publication-grade Schematics**: Subagents are instructed to configure and use publication-grade side-packages (e.g., `tcolorbox`, `tikz`) for architectural schematics and code snippets rather than relying purely on mathematical concepts.
- **Prose Guidelines**: Prose must be humanized carefully. It must not be overtuned or provided in an exhausted volume. The main prose must be understandable first, with careful mathematical explanations integrated naturally.

### 2.4 Codex / GPT-5.6 Sol

The Codex session runs the cross-reconciliation harness at
`tooling/reconcile/codex_review.py`. Its output is a machine-readable
audit record. The reconciler acts strictly as an independent reader of
the artefact: it emits a `reconciliation_done` event on the notification
bus with `review_finding` events for each disagreement it recorded, and
the authoring role remains with the specialist that produced the source.

## 3. Risk classification

Use the lowest class the real consequence justifies, not the length of
the request [2]:

| Class | Meaning | Process |
|---|---|---|
| R0 | deterministic transformation, mechanical edit, routine reformat | single implementer + one reviewer pass; no debate |
| R1 | standard analysis or local engineering | implementer + independent review |
| R2 | novel/reusable scientific or architectural decision | sealed independent first-pass analyses, bounded debate, adjudication |
| R3 | clinical, regulatory, safety, sensitive-data, high-value-IP, or irreversible decision | R2 plus mandatory human approval and a named domain-expert reviewer |

The task contract at OMNI-V11-001 defaults to R1 with explicit R2 and
R0 overrides for named tasks [3]. Phase 3 sections without predecessor
are R2. Design-system lock is R2. Reproducibility grading is R2.
Mechanical format conversion is R0.

## 4. Adjudication

Adjudication happens after at most two evidence-bearing debate rounds
per disputed point [2]. Round 1: collect all first-pass results.
Identify the most consequential disagreement. Round 2: delegate one
narrow follow-up (a calculation, a source check, a small executable
probe) to discriminate between positions — do not re-run the whole
task.

The chair, not a delegate — records per disputed claim one of:

- `supported`
- `rejected`
- `unresolved`
- `deferred_to_experiment`

The adjudication record names the decisive evidence and what would
reverse the ruling. A plausible minority report is preserved [2].

## 5. Task continuity

Task continuity lives in `.scientific-harness/shared/ledgers/progress.md`
and canonical shared records [1]. A replacement controller, a new
Claude Code or Codex session that inherits an in-progress task —
verifies Git, the bridge state, and external state before repeating
any action.

The council protocol adds one persistence layer over that: the
decision log at `.omniverso/decisions.jsonl` [4]. Every design
decision the chair adjudicates appends one JSON object to this file
before the corresponding commit lands. A later session walking the
commit graph and the decision log can reconstruct the whole build
without asking a human what happened.

## 5.1 Harness control (AHE-adapted)

The decision layer above is the local adaptation of the *decision
observability* pillar of Agentic Harness Engineering (arXiv:2604.25850)
[5]. Verbatim from AHE: component observability gives every editable
component "a file-level representation so the action space is explicit
and revertible"; experience observability distills raw trajectories into
"a layered, drill-down evidence corpus"; decision observability pairs
"every edit with a self-declared prediction, later verified against the
next round's task-level outcomes" [5].

What we transfer, what we do not:

- **Transferred, verbatim.** Decision observability. Every design or
  code change registers, before it lands, what it changes, the metric
  it should move, the direction, the magnitude, the falsifier, and the
  predicted fixes and at-risk regressions. The ledger is
  `harness-ledger.jsonl` at the repository root and is written by
  `tooling/harness/ledger.py register`. A malformed registration is
  refused at exit 2, not warned about — the paper's ablation localises
  gains to *tools, middleware, and long-term memory rather than the
  system prompt*, so the rule is enforced by the tool rather than by
  prose in a brief [5].
- **Transferred, structural.** File-level revertibility. When a
  prediction fails on two consecutive scoring rounds
  (`tooling/harness/ledger.py score --status failed` twice),
  `tooling/harness/control.py revert-plan` emits the exact
  `git revert <sha> --no-edit` command. The tool never executes the
  revert and never emits a deletion verb; a start-up guard refuses to
  run if `rm`, `shutil.rmtree`, `os.unlink`, `os.remove`, `os.rmdir`,
  `Path.unlink`, or `.unlink(` appears in `control.py` or `ledger.py`
  outside comments and string literals. That is the mechanical
  analogue of the paper's Evolve-Agent workspace controllability.
- **Not transferred.** The outcome signal. AHE scores edits against
  pass@1 on Terminal-Bench 2, a benchmark it can rerun cheaply every
  round [5]. Omniverso's outcome — whether a designed antibody binds —
  is a wet-lab measurement that this project does not yet possess for
  most changes it will ever propose. Every ledger entry therefore
  carries two extra fields the AHE manifest does not:
  - `proxy` — what will actually be measured to score this entry
    (a gate exit code, a numerical falsifier verdict, a parseable-file
    check, a measured peak-RSS).
  - `proxy_distance` — one sentence stating how far the proxy sits
    from the underlying claim.
  A `signal_available` enum labels each registration `direct`,
  `proxy`, or `unmeasurable_here`. An `unmeasurable_here` prediction
  can be scored `blocked` but never `held`; the ledger refuses that
  operation at exit 3. The wet-lab outcome is registered when a
  prediction is made and can only be closed by the measuring host,
  never by an argument on this one.

Entry points:

- `make harness-report` — machine-readable status of every open entry.
- `make harness-revert-plan` — the `git revert` commands the loop
  would order for entries whose predictions failed twice in a row.
- `make harness-score` — human-facing wrapper around the ledger review.
- `python3 tooling/harness/ledger.py register --help` — full field
  documentation.

The prediction ledger and the decision log (`decisions.jsonl`) are
complementary: the decision log records *what was decided and why*,
in free text; the ledger records *what a decision was predicted to
move, in numbers, before it landed* and whether the prediction held.
A design change that lives only in the decision log is a rationale.
A design change that lives in both is a falsifiable contract.

## 6. Human gates

Human approvals are required at the risk-class boundaries in §3 and at
the named gate-specific R3 deltas in
[[Workflow/02 Phases G0-G7#3.5 R3 approvals]]. The council protocol
adds one general rule: **the default action at any human gate is *no
action*, not automatic approval** [2].

## 7. Failure integrity

Never do these [2]. Every one has produced a defect somewhere in the
project.

- Default a missing or errored evaluator to `pass`.
- Treat a delegate's tool failure or timeout as scientific success.
- Drop failed or partial runs from the primary completion count.
- Paraphrase a source you could not actually retrieve as if you read
  it.
- Change a hypothesis after seeing the result without recording a
  plan amendment.
- Treat agreement between specialists (or between models) as proof.
- Put a number in a figure or manuscript that has no evidence link.
- Report a "clean" reproduction when cached outputs were reused.
- Describe an unimplemented or stubbed capability as available.

## References

1. Agent orchestration (10.5 ch31).
   `Omniverso-production-10.5-latex.pdf` p. 362.
2. Scientific-council protocol §§1–7.
   [Local skill snapshot](../../../home/user2/.claude-science/skills/scientific-council-protocol/).
3. Omniverso task contract OMNI-V11-001 §risk_class_overrides.
4. `CONTRIBUTING.md`; `tooling/log_decision.py`.
5. Lin, Liu, Pan et al., "Agentic Harness Engineering:
   Observability-Driven Automatic Evolution of Coding-Agent Harnesses"
   (arXiv:2604.25850, 2026-04-28); §3 pillars, Appendix B.2 evolve
   agent prompt and change-manifest JSON shape.
   See `tooling/harness/ledger.py`, `tooling/harness/control.py`, and
   `harness-ledger.jsonl` for the local adaptation.
