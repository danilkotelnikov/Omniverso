# Guidelines

This section gives one guide per audience. Each guide answers the same
three questions in the vocabulary the audience actually uses: what am I
looking at, what do I do, and what do I not touch. The audiences are
distinct enough that a single document would fail all of them; the shared
material lives in a preamble at the top of each guide.

The five guides are:

- [[Guidelines/01 The operator]], for running a campaign end to end.
- [[Guidelines/02 The scientist]], for reading Omniverso output.
- [[Guidelines/03 The reviewer]], for auditing a claim.
- [[Guidelines/04 The developer]], for extending the platform.
- [[Guidelines/05 The house rules]], the repository-wide contracts
  common to every audience: writing guard, decision log, citation
  resolution, commit policy, prose gate.
- [[Guidelines/06 The agent]], for Claude Code, Codex, or any other
  harness-driven contributor. Load-bearing for later sessions.

## 1. Shared preamble

Two things every audience must agree on before opening any guide.

1. **The platform produces computational nominations.** A prediction,
   docking pose, model score, or simulated trajectory is computational
   evidence. It does not establish binding, affinity, specificity,
   stability, expression, manufacturability, immunogenicity, or clinical
   safety [1]. Those claims require the corresponding physical or
   clinical measurements.
2. **A capability advertises a check as passing only after the check has run and cleared; a capability whose check has not run carries one of the platform's typed non-`active` states, and a downstream consumer must read that literal rather than treat the absence of an `active` state as `pass`.** Every capability the
   platform advertises has a typed disposition — `active`, `inactive`,
   `unavailable`, `unsupported`, `not_applicable`, `blocked`,
   `budget_exceeded`, `unresolved`, `timed_out`, or `failed`. A downstream
   consumer routes on the typed literal, not on the absence of a
   disposition [2]. This is the rule that separates careful engineering
   from optimistic reporting.

## 2. Governance overview

The platform is governed by a scientific council with one chair and
specialist delegates [3, 4]. The chair proposes, integrates and
adjudicates; specialists produce first-pass work and review each other's
output; a specialist never reviews its own output [3]. Human gates —
scope approval, sensitive-data confirmation, protocol approval, plan
amendments, sensitive operations, release of a novelty or causal claim —
are required at named risk-class boundaries [3].

## References

1. Development plan (10.5 ch28) opening paragraph.
   `Omniverso-production-10.5-latex.pdf` p. 344.
2. Development plan (10.5 ch28) §28.1 operating contract, capability
   manifest and typed failure outcomes.
   `Omniverso-production-10.5-latex.pdf` pp. 344–345.
3. Scientific-council protocol §2 delegation mechanics on this platform.
   [Local skill snapshot](../../../home/user2/.claude-science/skills/scientific-council-protocol/).
4. Governance and durable memory (10.5 ch32).
   `Omniverso-production-10.5-latex.pdf` p. 363.
