# Screen wireframes

Each wireframe below is an ASCII rendering of the same twelve-column grid fixed by the earlier `v11-tui-wireframe` layout skeleton. The chrome bar occupies the first row of the grid; the main pane occupies rows two through four; the review overlay is a dockable panel that opens on the right half of the main pane. Every screen preserves that arrangement so that keybindings from [[TUI/04 Keybindings]] remain positional.

Column widths in the diagrams are illustrative — the interface reflows on terminal width using the constraints described in [[TUI/06 Accessibility floor]]. What is fixed is the reading order marked at the bottom of each screen: chrome bar, main pane, overlay, status bar, prompt, footer chrome. That order is the audit trail for screen-reader traversal and for the `dump` action documented in [[TUI/05 Progress and errors#2.4 Terminal state]].

## 1. Home

Session picker plus health strip. The five glyphs on the right side of the chrome bar carry the four environment invariants from [[TUI/01 Command surface#4. Environment invariants the interface checks]] plus the monitor reachability check.

```text
┌─ omniverso ─── campaign: (none) ─── image:✓  platform:✓  weights:✓  msa:—  monitor:✓ ─┐
│                                                                                       │
│  Session directories under /projects/omniverso/campaigns:                             │
│                                                                                       │
│  › 2026-08-24  spike-glycan-adjacent   INFEASIBLE_PORTFOLIO   report/  benchmark/     │
│    2026-08-19  ha-head-broad           EXPORTED               report/  portfolio/     │
│    2026-08-14  spike-rbd-cross         RUNNING (judge, 44%)   proposals/              │
│    2026-08-11  hiv-env-cd4bs           DEFINED                proposals/(empty)       │
│    new campaign …                                                                     │
│                                                                                       │
│ [enter] open   [n] new   [d] inspect   [x] export command   [?] help   [q] quit       │
└─ home ────────────────────────────────────────────────────────────────────────────── ─┘
```

The health strip is deterministic. `✓` means the invariant is satisfied; `—` means the invariant is not applicable because no campaign is loaded yet; a red inverse glyph blocks the corresponding transition and names the failing artefact when hovered with `d`. The strip is re-evaluated once per second and never derived from the last known state.

## 2. Campaign definition

Antigen, epitope mask, and profile selection. This screen renders `campaign.yaml` as a form, validates it against the Pydantic schema documented in [[Architecture/02 Campaign Execution#3. Campaign configuration]], and rejects any change that would introduce an unknown key or violate a `frozen=True` field once the campaign has left the `DEFINED` state.

```text
┌─ omniverso ─── campaign: spike-rbd-v3 ─── DEFINED ─── image:✓ platform:✓ weights:✓ ─ ─┐
│                                                                                       │
│  antigen               config/antigens/spike-rbd.fasta            [browse]            │
│  epitope-mask          config/epitope-masks/rbd-cd4bs.json        [browse] [none]     │
│  panel-size            64                                         [required]          │
│  campaign-mode         export                                     ⌐ export             │
│                                                                    ⌐ exploratory       │
│  export-profile-id     release-2026-08.v3                                             │
│  export-profile-digest sha256:…                                   [read from file]    │
│  judge-profile-id      judge-fixedS64-a100.v2                                         │
│  seeds                 [17, 41, 89, 137, ...]  (length = profile S = 8)               │
│  reference-measure-id  ref-2026-06.a                                                  │
│  artefact-budget-gb    400                                                            │
│                                                                                       │
│ ✎ pane                                                    ─── ─ overlay: schema ──    │
│                                                            │ MaturationSchedule       │
│                                                            │  rounds                  │
│                                                            │  edit_budget_by_round    │
│                                                            │  budget_mode_by_round    │
│                                                            │  …                       │
│                                                            │ EvidenceContract         │
│                                                            │  consumer_id, P, U, n,   │
│                                                            │  T, I, alpha, tau, …     │
│                                                            └─ ─                       │
│                                                                                       │
│ [ctrl-s] save   [ctrl-r] revert   [F1] schema  [F2] validate  [enter] accept          │
└─ definition ─────────────────────────────────────────────────────────────────────── ─┘
```

Every field carries its provenance in a footnote when the operator focuses it. `panel-size` names §13 of [[Engine/00 Mathematical Foundations]]; `export-profile-digest` names §2 of [[Architecture/02 Campaign Execution]]; `seeds` names the fixed-S contract from [[Engine/04 Interface-JEPA Predictive Layer]]. The footnote is a static string, never an interpretive gloss.

## 3. Target and epitope registration

Sequence receipt and mask preview. The screen resolves the antigen FASTA and the epitope JSON, shows a one-line sequence header with the SHA-256 of the sequence body, and renders a compact per-residue map of the mask.

```text
┌─ omniverso ─── campaign: spike-rbd-v3 ─── REGISTRATION ─── image:✓ platform:✓ ─ ─────┐
│                                                                                       │
│  antigen                                                                              │
│    id      spike-rbd                                                                  │
│    length  222 residues                                                               │
│    sha256  9f2a4c…6b71a (first 12 characters of the sequence-body digest)             │
│                                                                                       │
│  epitope-mask                                                                         │
│    id      rbd-cd4bs                                                                  │
│    positions                                                                          │
│      1        50        100       150       200                                       │
│      ┌────────┼─────────┼─────────┼─────────┼─────────┐                                │
│      ······###·······###·····#######······###····#···                                 │
│      └────────────────────────────────────────────────┘                                │
│      27 selected residues, 195 masked                                                 │
│                                                                                       │
│  MSA                                                                                  │
│    path     artifacts/msa/spike-rbd/                                                  │
│    depth    2 148 sequences                                                           │
│    stamped  2026-08-19T12:04:11Z                                                      │
│    fresh    yes (age < profile.max_msa_age)                                           │
│                                                                                       │
│ [F2] recompute MSA (dry-run)   [F3] regenerate mask   [enter] accept, next            │
└─ registration ─────────────────────────────────────────────────────────────────── ─ ─┘
```

The screen refuses to accept a mask position that lies outside the sequence length; the check is a mechanical integer comparison and its failure is a hard error, not a warning. The check exists because a mask position that leaves the sequence unnoticed is precisely the class of configuration slip that survives every downstream stage and only shows up in the portfolio's coverage report.

## 4. Generation

Live `sample` monitor. The main pane shows the phase table, backpressure, and current throughput; the overlay is a scrolling telemetry chart. The interface polls the endpoints listed in [[TUI/01 Command surface#3. Read-only monitor endpoints]] and never estimates a value that the monitor has not returned.

```text
┌─ omniverso ─── campaign: spike-rbd-v3 ─── SAMPLE ─── monitor:127.0.0.1:8717 ─ ─ ─ ─ ─┐
│                                                                                       │
│  progress          rank-zero summary                                                  │
│  ────────────────────────────────────────────                                          │
│  overall            44%   (28 min elapsed, ~35 min remaining under current rate)      │
│  phase              backward                                                          │
│  step p50 /  p95    82 ms / 121 ms                                                    │
│  H2D wait ratio     0.03                                                              │
│  cold start         complete (12.4 s, warm since t+12.4 s)                            │
│                                                                                       │
│  memory                                                                                │
│  CUDA reserved      31.4 / 40.0 GiB                                                   │
│  CUDA peak          38.2 GiB   ← 1.8 GiB from device limit                            │
│  pinned host        4.1 GiB                                                           │
│                                                                                       │
│  communication                                                                        │
│  last collective    all-gather, 512 MiB, 6.2 ms, rank skew 0.4 ms                     │
│  timeout budget     93 s remaining before the site fixture would cancel               │
│                                                                                       │
│  device                                                                               │
│  utilisation        0.93   power 261 W   temperature 63 °C   throttle: none           │
│  Xid / ECC          0 / 0                                                             │
│                                                                                       │
│                                                          ─── ─ overlay: telemetry ── │
│                                                          │  step p95 (ms)             │
│                                                          │        ▁▂▄▄▅▄▅▆▅▅▅▅▄▄▅▅   │
│                                                          │  CUDA peak (GiB)           │
│                                                          │        ▁▂▃▄▄▄▄▄▅▅▅▅▅▅▅▅   │
│                                                          │  H2D wait                  │
│                                                          │        ▁▁▁▁▂▂▁▁▁▁▁▁▁▁▁▁   │
│                                                          └─ ─                         │
│                                                                                       │
│ [space] pause overlay   [b] backpressure detail   [c] cancel, checkpoint on exit      │
└─ generation ──────────────────────────────────────────────────────────────────── ─ ──┘
```

The `overall` percentage is the completion ratio the monitor reports. Where the monitor does not know a completion ratio (for example, when the stage is a stochastic-SMC pushforward with variable duration), the field is rendered `—`, never guessed. The rate estimate has the same rule: if the monitor has not accumulated enough samples for a stable estimate, the interface prints `est. remaining: unknown`.

## 5. Channel evaluation

`judge` results. The main pane shows the per-channel margin distribution as a monospace strip chart; the overlay lists the top-decile and bottom-decile candidates. The rule that no candidate score is displayed while a portfolio-size prompt is open (see [[TUI/03 State machine]]) is enforced by the screen router, not by this widget.

```text
┌─ omniverso ─── campaign: spike-rbd-v3 ─── JUDGE ─── decisions frozen ─ ─ ─ ─ ─ ─ ─ ─ ─┐
│                                                                                       │
│  channels                                                                             │
│  ────────────────────────                                                              │
│  binding-margin           ▁▂▃▄▅▅▄▄▃▃▂▂▁                                                │
│  decoy-antigen margin     ▁▁▂▂▃▄▅▆▇▇▅▂▁                                                │
│  polyspecificity risk     ▁▂▃▄▅▅▄▃▂▂▁                                                  │
│  self-proteome distance   ▁▂▃▄▅▅▄▃▂▂▁                                                  │
│  developability suite     ▁▂▄▅▆▆▄▃▂▂▁                                                  │
│                                                                                       │
│  n scored                 4 096 candidates (of 4 096 proposed)                        │
│  fixed-S profile          judge-fixedS64-a100.v2 (S = 64, seeds locked)               │
│  wall time                18 min 44 s                                                 │
│                                                                                       │
│                                                          ─── ─ overlay: cohorts ─── ─│
│                                                          │  cohort               n    │
│                                                          │  IMGT-VH3           1 812  │
│                                                          │  IMGT-VH1             888  │
│                                                          │  IMGT-VH4             612  │
│                                                          │  VHH                  784  │
│                                                          └─ ─                         │
│                                                                                       │
│ [F5] refresh   [enter] proceed to portfolio (locks output-count)                      │
└─ judge ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
```

The channels named in the header correspond one-to-one to the falsifier registry entries in [[Benchmarking/03 Falsifier registry]] under the `binding surrogate`, `self-proteome background`, `polyspecificity`, and `developability` sections. Adding a channel to the interface without adding a corresponding falsifier is refused at import time.

## 6. Portfolio selection

Committed-size dialogue and `select` outcome. The dialogue is a modal — nothing else on the screen can be interacted with while it is open. The modal blocks every input event that is not `enter` or `esc`, which is the mechanical enforcement of the pre-commit rule described in [[TUI/01 Command surface#2. What the interface never does]].

```text
┌─ omniverso ─── campaign: spike-rbd-v3 ─── SELECT ─── output-count required ─ ─ ─ ─ ─ ┐
│                                                                                       │
│   ╔════════════════════════ portfolio size ══════════════════════════════════════╗   │
│   ║                                                                              ║   │
│   ║  Enter the committed portfolio size. The number is fixed before any          ║   │
│   ║  candidate score is inspected (engine/00 Mathematical Foundations §13).      ║   │
│   ║                                                                              ║   │
│   ║  --output-count  [ 64 ]                                                      ║   │
│   ║                                                                              ║   │
│   ║  export-profile-id   release-2026-08.v3                                      ║   │
│   ║  the profile permits committed sizes in the range [16, 128]                  ║   │
│   ║                                                                              ║   │
│   ║  [enter] commit and dispatch      [esc] abort, leave campaign in JUDGE       ║   │
│   ╚══════════════════════════════════════════════════════════════════════════════╝   │
│                                                                                       │
│                                                                                       │
│ [modal open — other actions disabled]                                                 │
└─ select ─── ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─┘
```

After the modal closes, the screen switches to the outcome view. Two outcomes are possible: `SELECTED` names the exact-size portfolio and its digest; `INFEASIBLE_PORTFOLIO` names the violated format and risk constraints and offers no retry action, per the rule in [[TUI/01 Command surface#2. What the interface never does]].

## 7. Export

`report` manifest hash, evidence bundle, and off-cluster handoff.

```text
┌─ omniverso ─── campaign: spike-rbd-v3 ─── REPORT ─── EXPORTED at 2026-08-26T14:07Z ──┐
│                                                                                       │
│  report                                                                               │
│    path            artifacts/reports/spike-rbd-v3/report.html                         │
│    canonical json  artifacts/reports/spike-rbd-v3/report.json                         │
│    manifest        artifacts/reports/spike-rbd-v3/manifest.json                       │
│    sha256          f2c9b8…4e21c                                                       │
│                                                                                       │
│  evidence bundle                                                                      │
│    proposals/          sha256 4a7b…                                                   │
│    judged/             sha256 8c11…                                                   │
│    portfolio/          sha256 ef34…                                                   │
│    benchmark/          sha256 91a2…                                                   │
│    platform/           sha256 6b7f…                                                   │
│                                                                                       │
│  next actions                                                                         │
│    [F6] open report in local browser (loopback)                                       │
│    [F7] copy report.json to clipboard                                                 │
│    [F8] pack evidence bundle as tar (does not delete originals)                       │
│    [F9] SSH forward instructions for a two-hop tunnel                                 │
│                                                                                       │
│ [q] quit                                                                              │
└─ report ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─┘
```

The manifest hash and per-directory hashes are read directly from the artefact files; the interface never recomputes them. When a hash on disk does not match the recorded value in the manifest, the screen renders the affected artefact in red and refuses to offer the tarball action until the manifest and the file agree, exactly as required in [[Hardware/00 Compute Topology and Job Distribution#3. Artefact-directory contract]].
