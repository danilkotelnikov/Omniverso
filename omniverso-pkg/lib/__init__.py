"""Omniverso package internal library.

Nothing here is stage-specific; each stage imports what it needs.
Kept intentionally stdlib-only so `stages/02_train.py --dry-run`,
`stages/05_test.py`, and `run.sh` can be exercised on any host without
torch, numpy, or a GPU driver present. Torch, if selected, is imported
lazily inside the training loop.
"""
