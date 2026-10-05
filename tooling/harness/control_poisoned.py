"""Inert stub — scratch file used by the guard-both-ways test in
`tooling/harness/control.py` (see `_guard_no_deletion`). The test writes a
poisoned copy of `control.py` here, points the guard at this path, sees
`SystemExit(6)`, then overwrites this file with the docstring below. The
file is kept in place because the project rule forbids rm/unlink even for
scratch files; overwriting in place is the supported way to reset it.

This file is not imported by anything. It is safe to overwrite again
during any future guard-both-ways verification.
"""
