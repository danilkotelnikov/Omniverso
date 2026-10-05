# Terminal user interface

The Omniverso terminal user interface is a keyboard-driven front end that guides one operator through a single campaign, from the moment an antigen is registered to the moment a portfolio and its evidence bundle are exported. Nothing in the interface generates evidence: every panel it shows is a projection of an artefact that a subcommand of `omniverso` has already written, and every action it offers is a call into that same subcommand set. The interface exists to keep the operator inside the run-card contract without asking them to remember it.

The design assumes the machine surface described in [[Hardware/00 Compute Topology and Job Distribution]]: two clusters, an unprivileged Apptainer image, and a headless campaign whose live monitor listens only on `127.0.0.1:8717`. The interface is therefore a *client* of that monitor, not a replacement for it. Operators who prefer to run the underlying `sample`, `judge`, `select`, `benchmark`, and `report` stages by hand are served by exactly the same subcommand map; the interface adds discovery, review, and progress state on top.

Three properties are non-negotiable and are re-stated in every screen below.

1. The interface is offline. It reads and writes files under the artefact-directory contract from [[Architecture/00 Automation Controller]] and calls the monitor over the loopback port from [[Architecture/02 Campaign Execution#2. The report artefact and the live surfaces]]. It does not open outbound sockets.
2. Portfolio size is committed before candidate scores are inspected. The interface never displays a candidate score while it is prompting the operator to change `--output-count`; the two views are separated by an explicit modal transition described in [[TUI/03 State machine]].
3. Every terminal action is undoable in the sense that no artefact on disk is mutated in place. The interface never opens a file for writing without going through the subcommand that owns that artefact class; new state lands in a sibling directory and is promoted by a manifest exchange, exactly as described in [[Hardware/00 Compute Topology and Job Distribution#3. Artefact-directory contract]].

The wireframes below follow the earlier `v11-tui-wireframe` layout skeleton. That skeleton fixes the twelve-column terminal grid, the four-row main pane, and the dockable overlay; those constraints are what make the screens comparable across sessions and reproducible from screenshots.

## 1. Scope of this document

Seven end-to-end screens are specified: home, campaign definition, target and epitope registration, generation, channel evaluation, portfolio selection, and export. A state machine connects them, five keychord families drive them, and one degraded-terminal profile bounds the accessibility floor. A multi-user or multi-session dashboard is out of scope; that surface belongs to [[SaaS/00 Overview]] and is governed by a different scientific contract.

Screen list, in the order an operator meets them:

1. Home. Session picker plus health strip.
2. Campaign definition. Antigen, epitope mask, and profile selection.
3. Target and epitope registration. Sequence receipt and mask preview.
4. Generation. Live `sample` monitor with backpressure and cancel.
5. Channel evaluation. `judge` results with a per-channel margin view.
6. Portfolio selection. Committed-size dialogue and `select` outcome.
7. Export. `report` manifest hash, evidence bundle, and off-cluster handoff.

Each screen is designed against the ASCII wireframes in [[TUI/02 Screen wireframes]], driven by the state machine in [[TUI/03 State machine]], and constrained by the accessibility rules in [[TUI/06 Accessibility floor]].

## 2. Library selection

Four widely used terminal-UI toolkits were considered: **Textual** (Python, MIT), **Rich** (Python, MIT), **prompt-toolkit** (Python, BSD-3), and **blessed** (Python, MIT). PyPI was reachable during the evaluation; the resolved versions and one-line summaries were:

| Library | Version resolved | Summary |
|---|---|---|
| textual | 8.2.8 | Modern text user-interface framework [1] |
| rich | 15.0.0 | Terminal rendering, tables, progress bars, syntax highlighting [2] |
| prompt-toolkit | 3.0.53 | Interactive command-line library [3] |
| blessed | 1.48.0 | Wrapper around `curses` for terminal apps [4] |
| urwid | 4.0.13 | Full-featured console UI library [5] |

Textual 8.2.7 is the version currently pinned in the platform stack lock (it drives the optional console under `report`, per [[Architecture/02 Campaign Execution#2. The report artefact and the live surfaces]]); PyPI resolved 8.2.8 in this evaluation window, one patch version ahead. Adopting Textual for the guided front end keeps the runtime family identical between the console the operator uses to steer a campaign and the report viewer that reads the finished bundle; adopting the resolved 8.2.8 requires the same qualification path as the report viewer, stated at the end of this section. Rich is a transitive dependency of Textual and is used directly for the health-strip renderer. prompt-toolkit is not adopted; its interaction model is command-line completion rather than a full layered application, which is the wrong fit for a screen-driven workflow. blessed and urwid are reference-tier: no interface part depends on them, but their concept of a *terminal capability set* is used in the accessibility floor for degraded terminals.

The Rust `ratatui` framework is named as a reference-tier alternative [6]. Its project website was not fetched during this evaluation and its version is therefore not recorded here. Adopting `ratatui` would require rewriting the front end in Rust and moving the interface off the platform's locked Python-3.13 image; no offsetting scientific gain justifies that migration, so the framework is not adopted.

Version numbers are recorded here to make the corresponding entry in the stack-lock table replayable. Any change to the pinned Textual minor requires the same qualification path as the report viewer (see [[Technical stack/00 Stack Lock]] §Kernel compilation).

## 3. Reading order

- Command surface driven by the interface: [[TUI/01 Command surface]].
- Screen-by-screen wireframes: [[TUI/02 Screen wireframes]].
- State machine and transitions: [[TUI/03 State machine]].
- Keybindings and inputs: [[TUI/04 Keybindings]].
- Progress and error states: [[TUI/05 Progress and errors]].
- Accessibility floor: [[TUI/06 Accessibility floor]].

## References

1. textual (Python package), version 8.2.8, summary "Modern Text User Interface framework"; PyPI JSON API response, retrieved 2026-08-26. https://pypi.org/project/textual/8.2.8/
2. rich (Python package), version 15.0.0, summary "Render rich text, tables, progress bars, syntax highlighting, markdown and more to the terminal"; PyPI JSON API response, retrieved 2026-08-26. https://pypi.org/project/rich/15.0.0/
3. prompt-toolkit (Python package), version 3.0.53, summary "Library for building powerful interactive command lines in Python"; PyPI JSON API response, retrieved 2026-08-26. https://pypi.org/project/prompt-toolkit/3.0.53/
4. blessed (Python package), version 1.48.0, summary "Easy, practical library for making terminal apps, by providing an elegant, well-documented interface for Terminals."; PyPI JSON API response, retrieved 2026-08-26. https://pypi.org/project/blessed/1.48.0/
5. urwid (Python package), version 4.0.13, summary "A full-featured console (xterm et al.) user interface library"; PyPI JSON API response, retrieved 2026-08-26. https://pypi.org/project/urwid/4.0.13/
6. ratatui (Rust framework). Project website, unretrieved during this session — cited by URL only, no version claim. https://ratatui.rs/
