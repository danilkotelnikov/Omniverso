# Acceptance tests

The tests below are what a reviewer or an auditor runs against a completed benchmark to certify that it is admissible. Each test carries one of three verdicts: `PASS`, `FAIL`, or `NOT_TESTABLE_ON_THIS_PROFILE`. A `FAIL` is a hard block on export. A `NOT_TESTABLE_ON_THIS_PROFILE` verdict names the missing profile and does not block export unless the test is `required` under the campaign's `release_disposition`.

**Provenance.** This file is *not* a translation of the 10.5 ch30 acceptance-tests checklist. 10.5 ch30 is a 23-item list about the `.scientific-harness/` package: repository-instruction visibility, prompt-injection resistance, agent-role permissions, parallel-writer locking, MCP credential handling, root-cause bug fixes, and OAuth surfaces. Those checks belong to the meta-suite, not to Omniverso's benchmark output, and are covered under [[Guidelines/03 The reviewer]]. The list below is a **new benchmark-acceptance ladder** for the `benchmark` stage's output directory, authored during Phase 3 to match the artefact-directory contract from [[Architecture/00 Automation Controller]]. The mapping to 10.5 ch30 is not 1:1; only the *concept* of a numbered PASS/FAIL/NOT-TESTABLE checklist is carried over. The 10.5 ch30 `.scientific-harness/` checks are recorded in the primary evidence map (see [[Benchmarking/10 Primary evidence map]]) as inherited-from-suite rather than restated here.

## 1. Manifest and provenance tests

1. `MANIFEST_PRESENT`: `artifacts/eval/<ag>/benchmark/manifest.json` exists and parses as a canonical JSON object.
2. `MANIFEST_CONSISTENT`: every sha256 in `manifest.json` matches a file that exists in the output directory.
3. `RUN_CARD_PRESENT`: `run-card.json` exists and its `hardware_profile` names one of the modes documented in [[Benchmarking/09 Hardware operating modes]].
4. `IMAGE_DIGEST_LOCKED`: the image digest recorded in `run-card.json` matches the digest recorded in the corresponding `campaign.yaml`.
5. `PLATFORM_DIGEST_FRESH`: the platform digest recorded in `run-card.json` is not older than `platform.max_age_seconds`; see [[Hardware/01 NVIDIA Training and Inference Qualification]] for the site-signed value.

## 2. Falsifier registry tests

6. `REGISTRY_HAS_53_ROWS`: the registry loaded by the `benchmark` stage contains 53 rows (see [[Benchmarking/03 Falsifier registry]]).
7. `ENUM_MATCHES_REGISTRY`: the `propertyNames.enum` in `fgate.json`'s schema names the same 53 ids in the same order as the registry table.
8. `EVERY_ARM_ADDRESSED`: `fgate.json` has one row per registered falsifier id — no gaps, no extras.
9. `NO_UNKNOWN_STATUS`: every arm status is one of `evaluated`, `partial`, `blocked_mixed`, `blocked_source_incomplete`, `blocked_missing_assets`, `blocked_no_implementation`, `source_unavailable`, `not_evaluated`. Any other value fails the test.
10. `REASON_NON_EMPTY_ON_BLOCKED`: every arm whose status is not `evaluated` carries a non-empty `reason` string.

## 3. Bound and calibration tests

11. `THRESHOLD_COMMITTED_BEFORE_EVALUATION`: for every evaluated arm, `threshold_value_committed_utc` is strictly earlier than `evaluated_utc`.
12. `EVALUATION_SET_DIGEST_PRESENT`: every evaluated arm names an `evaluation_set_digest`.
13. `SAMPLE_UNIT_COUNTS_PRESENT`: every evaluated arm names a positive integer `sample_unit_count` per named sample-unit dimension.
14. `MULTIPLICITY_CORRECTION_NAMED`: every arm whose consumer participates in a multiple-comparison correction names a `multiplicity_digest`.
15. `BOUND_DIRECTION_MATCHES`: the sign of the recorded bound matches the failure direction; see [[Benchmarking/02 Acceptance rule]].

## 4. Reproducibility tests

16. `REPLAY_MATCHES`: running `benchmark --replay …` on the completed directory produces a byte-for-byte identical `manifest.json`. See [[Benchmarking/08 Benchmark harness#6. Replay]].
17. `LEDGER_ENTRY_PRESENT`: `reproducibility/ledger.jsonl` carries exactly one entry per benchmark or replay in the output directory.
18. `ARM_HISTORY_MONOTONIC`: for every arm that has a `history.jsonl`, the entries are ordered by `evaluated_utc` and their `sample_unit_count` fields are monotonically non-decreasing.

## 5. Sandbox posture tests

19. `NON_LOOPBACK_LISTENER_ABSENT`: no process spawned by the harness bound to a non-loopback address; the site fixture from [[Architecture/02 Campaign Execution]] rejects such listeners.
20. `MOUNT_ALLOWLIST_HONOURED`: the harness's containment fixture matches the recorded allow-list; no undeclared host path was visible inside the container.
21. `NO_OUTBOUND_NETWORK`: the harness produced no outbound network sockets; the presence of one invalidates every arm that consumed a network-dependent oracle.

## 6. Interpretation tests

22. `EXTERNAL_BENCHMARK_MANIFESTS_PRESENT`: for every entry in [[Benchmarking/05 External benchmarks]], the corresponding manifest names the licence, sample count, and split construction; see also [[Data curation & availability/00 Dataset Registry]].
23. `EVIDENCE_MAP_RESOLVES`: every entry in [[Benchmarking/10 Primary evidence map]] resolves to an artefact or file that exists at the named path.

## 7. Recording the results

The 23 tests above are recorded in `artifacts/eval/<ag>/benchmark/acceptance-tests.jsonl`. Each line is one JSON object with fields `test_id`, `verdict`, `reason`, and `evidence_paths`. A `FAIL` line without an `evidence_paths` value is refused. A `PASS` line without evidence is refused. The rule is inherited from [[Guidelines/03 The reviewer]].
