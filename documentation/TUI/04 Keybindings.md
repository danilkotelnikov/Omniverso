# Keybindings

The interface uses one keybinding table across every screen. Bindings are positional in the sense that a key means the same action wherever it appears; a screen that does not offer an action leaves the key without a handler rather than reassigning it.

## 1. Global bindings

| Key | Action | Available when |
|---|---|---|
| `?` | open the contextual help overlay | always |
| `q` | quit the interface (does not cancel a running stage) | not while a modal is open |
| `esc` | close the current overlay or modal | overlay or modal is open |
| `ctrl-c` | close the interface, leaving the stage running (SIGINT to the interface only, not to the stage) | always |
| `ctrl-l` | redraw the screen | always |
| `ctrl-r` | revert unsaved changes in a form | form has unsaved changes |
| `ctrl-s` | save the current form (only allowed in `DEFINED`, blocked otherwise) | current state is `DEFINED` |
| `enter` | primary action for the current screen | screen offers a primary action |
| `space` | pause the overlay refresh loop (does not pause the stage) | overlay is a live view |
| `ctrl-alt-d` | write a `dump` JSON of the current screen and state to `./interface-dumps/<utc>.json` (see [[TUI/05 Progress and errors#4. Dump action]]) | always |

## 2. Screen-specific bindings

| Key | Screen | Action |
|---|---|---|
| `n` | Home | new campaign |
| `d` | Home | inspect the highlighted campaign directory |
| `x` | any screen with a dispatch action | export the current command instead of dispatching |
| `F1` | Campaign definition | open the Pydantic schema overlay |
| `F2` | Campaign definition, Registration | validate the current form or recompute MSA (dry-run) |
| `F3` | Registration | regenerate the epitope mask preview |
| `F5` | Judge | refresh the channel margins from the last manifest |
| `F6` | Report | open `report.html` in a local browser bound to loopback |
| `F7` | Report | copy the canonical JSON to the terminal clipboard |
| `F8` | Report | pack the evidence bundle as tar |
| `F9` | Report | show the SSH forward instructions from [[Architecture/02 Campaign Execution#2. The report artefact and the live surfaces]] |
| `b` | Generation | open the backpressure detail overlay |
| `c` | Generation | cancel the running stage with a checkpoint |

## 3. Reserved keys

Two keys are reserved and are refused for any new binding:

- `?` because it is the discoverability key. Overloading it removes the entry point to the help overlay.
- `enter` because it is the primary-action key. Overloading it hides a screen's primary action behind a modifier.

## 4. Chorded keys are not used

The interface does not use chorded keys (for example `ctrl-x ctrl-c`). Every action is one key or one key plus one modifier. The rule is intentional: a chord that a screen does not intercept is discarded silently by the terminal, and a discarded chord looks the same as a bug in the interface.

## 5. Modifier normalisation

The interface reads `alt` as `esc` followed by the base key, which is the way most terminals encode `alt`. Actions that would otherwise conflict with `esc` (close overlay) rebind to `ctrl` when a modifier is required. The normalisation is a fixed table in `keys.py` and is not configurable per session; the constraint keeps a screenshot of the keybinding table a reliable reference across every operator's terminal.
