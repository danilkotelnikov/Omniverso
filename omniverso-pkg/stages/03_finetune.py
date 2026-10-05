#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage 03 — fine-tune the base checkpoint.

This is deliberately a thin wrapper around 02_train.py's entry point:
finetune IS a training loop with a lower LR, a different config file,
and a hard requirement that the base checkpoint exists. Keeping the
core loop in one place means the resume machinery, atomic writer, and
memory arithmetic have a single implementation to maintain.

The design point that matters: 03 reads the BASE model's weights (from
`config/finetune.yaml: init.from`) but the fine-tune has its own step
counter, its own loss log, and its own checkpoint directory. That is
the same-model / different-training-signal split the two-model loop
(stage 04) expects.
"""

from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

# Import the train stage as a module so both --dry-run and the full loop
# come along for free.
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "_train_stage", str(_HERE / "02_train.py")
)
assert _spec is not None and _spec.loader is not None
_train = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_train)


def main(argv: list[str] | None = None) -> int:
    argv = list(argv if argv is not None else sys.argv[1:])
    # Inject the finetune config and stage-name unless the caller
    # already set them explicitly.
    if not any(a.startswith("--config") for a in argv):
        argv = ["--config", str(_HERE.parent / "config" / "finetune.yaml")] + argv
    if not any(a.startswith("--stage-name") for a in argv):
        argv = argv + ["--stage-name", "finetune"]
    return _train.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
