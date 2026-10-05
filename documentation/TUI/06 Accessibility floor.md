# Accessibility floor

The interface is designed against three floors: terminal capability, colour vision, and screen-reader traversal. The floors are floors, not preferences; a build that fails one of them is not accepted.

## 1. Terminal capability floor

The interface renders on every terminal that satisfies the following capability set. The set is a subset of the widely deployed VT-100 plus xterm-256color capability profile and is verified at start by parsing the `TERM` environment variable and querying `terminfo`.

| Capability | Requirement |
|---|---|
| Width | at least 80 columns; the interface reflows below the twelve-column skeleton at 80 columns and below the eight-column skeleton at 60 columns |
| Height | at least 24 rows; below 24 rows the interface refuses to start and prints the exact command it would have run |
| Colour depth | at least eight indexed colours; 24-bit colour is used when reported by `terminfo` `RGB` capability |
| UTF-8 | required; the interface refuses to start under a non-UTF-8 locale |
| Cursor addressing | required; `cup`, `civis`, `cnorm`, `sgr0` must be present |
| Alternate screen | preferred; when absent, the interface uses in-place rendering and prints a trailing newline before exit so the terminal history is preserved |

Where the terminal reports fewer than 256 colours, the interface uses the eight-colour palette from the *low-colour* profile fixed by the earlier `DENSITY_RESOLUTIONS` design record. The profile is monochrome-safe: every state that carries colour also carries a distinguishing glyph.

## 2. Colour vision floor

No screen carries information in colour alone. Every red glyph in [[TUI/02 Screen wireframes]] carries a companion inverse-video mark; every green glyph carries a `✓` mark. The convention is verifiable by monochrome screenshot review: an operator who cannot distinguish red from green can still read every state.

The palette is drawn from the *terminal* profile fixed by the earlier `DENSITY_RESOLUTIONS` design record. When the terminal reports the `RGB` capability, the interface renders eight semantic hues sampled from that palette; when it does not, the interface falls back to the eight ANSI indexed colours with a fixed mapping.

## 3. Screen-reader traversal

The reading order fixed by [[TUI/02 Screen wireframes]] is the traversal order a screen reader follows. The interface writes an ARIA-analogue role for every widget by emitting a role-tagged line to `stderr` when the environment variable `OMNIVERSO_TUI_ROLE_TRACE=1` is set; the role trace is what a screen-reader adapter reads.

Every modal opens with a focus jump to its first field and closes with a focus jump back to the widget that opened it. The rule is enforced by the modal component, not by individual screens. Modal traps that do not restore focus are refused at import time by a mechanical check that walks the widget tree.

## 4. Screen-reader audit trail

The `dump` action from [[TUI/05 Progress and errors#4. Dump action]] is the screen-reader audit trail. It writes a JSON file naming the current screen, the current state, and the last twenty telemetry samples. A screen-reader user who cannot easily scan a monospace overlay reads the dump instead. The action is intentionally a keychord, not a menu entry, because a menu entry is easier to miss than a two-key combination.

## 5. Character-width discipline

Every screen assumes a monospace grid measured in *grapheme clusters*, not in bytes. The interface refuses to render a candidate identifier that contains a codepoint whose East Asian Width is `Ambiguous` unless the terminal has been declared *wide-ambiguous* by the site. The rule prevents alignment drift in the tables of [[TUI/02 Screen wireframes#5. Channel evaluation]] and is a mechanical check, not an opinion; the width table is the one defined by Unicode Standard Annex 11 [1].

## 6. Motion floor

Every animation in the interface has a duration under 500 ms and a frame count under twelve. When the environment variable `NO_MOTION=1` is set, the interface disables the spinner and the telemetry chart's smoothed line and shows a static analogue instead. The variable is honoured on every screen; it is not overridable per session.

## 7. Where this floor is measured

The floor is measured against the *terminal* profile of the design system and the layout skeleton `v11-tui-wireframe`. A screen that renders correctly under `TERM=xterm-mono` at 80×24 with `NO_MOTION=1` and with monochrome screenshots is admissible; a screen that does not is not.

## References

1. Unicode Consortium. Unicode Standard Annex #11: East Asian Width. Standard URL cited without fetch; no retrieval date claimed. https://www.unicode.org/reports/tr11/
