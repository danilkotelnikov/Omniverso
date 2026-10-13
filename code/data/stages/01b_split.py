#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split stage: apply the temporal cutoff T* and the local leakage checks.

Purpose: partition the kept records of `manifest.json` into training and test
sets and certify every test record against every training record.

Rule (registry section 5, restated in `config/split.yaml`):
    deposition date <  T*   training
    deposition date >= T*   candidate test record (temporal holdout)
with T* = 2025-01-01. A candidate is dropped from the test set if any training
record leaks against it under the local checks of `lib/split.py` (antibody-chain
identity, C-alpha fold similarity). The verdict names the first leaking pair.
The registered axes A1 to A4 are not computed here; the output lists which
axis has a local check (`axis_coverage`). A record without a deposition date
is in neither set and is counted as `undated_excluded`.

Inputs: `config/split.yaml` (or `--config`), `--root`, and the files under it
named by the config: `manifest.json` and `cache/<PDBID>.cif` from `01_data.py`.
Outputs: `splits.json` and `status/split.json` under `--root`.

Exit codes:
    0  splits.json written and every candidate test record was kept
    1  splits.json written and at least one candidate was dropped
    2  configuration, manifest or usage error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

_DATA_ROOT = Path(__file__).resolve().parent.parent
if str(_DATA_ROOT) not in sys.path:
    sys.path.insert(0, str(_DATA_ROOT))

from lib import config, status  # noqa: E402
from lib import split as split_lib  # noqa: E402

DEFAULT_CONFIG = _DATA_ROOT / "config" / "split.yaml"
AXES = ("A1", "A2", "A3", "A4")
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}$")


def check_config(cfg: dict[str, Any]) -> None:
    """Raise ValueError if the split configuration is incomplete or malformed."""
    try:
        cutoff = cfg["temporal"]["cutoff"]
        checks = cfg["local_checks"]
        thresholds = (
            checks["antibody_identity"]["threshold"],
            checks["fold_proxy"]["threshold"],
        )
        axes = cfg["axes"]
        missing = [
            k
            for k in ("manifest_in", "cache_dir", "splits_out", "status_dir")
            if k not in cfg["paths"]
        ]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"config: missing or malformed entry {exc}") from exc
    if missing:
        raise ValueError("config: missing paths." + ", paths.".join(missing))
    if not isinstance(cutoff, str) or not _ISO_DATE.match(cutoff):
        raise ValueError(
            f"config: temporal.cutoff must be an ISO date string, got {cutoff!r}"
        )
    if not all(isinstance(t, float) and 0.0 < t <= 1.0 for t in thresholds):
        raise ValueError(
            f"config: local check thresholds must be floats in (0, 1], got {thresholds!r}"
        )
    if tuple(axes) != AXES:
        raise ValueError(f"config: axes must be exactly {AXES}, got {tuple(axes)}")
    for name, spec in axes.items():
        if spec.get("local_check") not in (
            None,
            "none",
            "fold_proxy",
            "antibody_identity",
        ):
            raise ValueError(
                f"config: axis {name} has unknown local_check {spec.get('local_check')!r}"
            )


def run(cfg_path: Path, root: Path) -> int:
    """Split the kept records at T*, certify every test record, write `splits.json`.

    Returns 0 if no candidate was dropped and 1 otherwise. Raises FileNotFoundError
    if the manifest is missing and ValueError for a malformed configuration.
    """
    cfg = config.load(cfg_path)
    check_config(cfg)
    paths = config.resolve_paths(cfg, root)
    if not paths["manifest_in"].is_file():
        raise FileNotFoundError(f"manifest not found: {paths['manifest_in']}")
    manifest = json.loads(paths["manifest_in"].read_text(encoding="utf-8"))

    cutoff = cfg["temporal"]["cutoff"]
    id_thr = cfg["local_checks"]["antibody_identity"]["threshold"]
    hom_thr = cfg["local_checks"]["fold_proxy"]["threshold"]

    candidates = [
        r
        for r in manifest["records"]
        if r.get("kept", True) and not r.get("qc_rejected")
    ]
    dated = [r for r in candidates if r.get("deposit_date")]
    train = [r for r in dated if r["deposit_date"] < cutoff]
    test = [r for r in dated if r["deposit_date"] >= cutoff]

    status.write(paths["status_dir"], "split", "running", 0, len(test))
    fingerprints: dict[str, list[float]] = {}
    verdicts: list[dict[str, Any]] = []
    kept_test: list[str] = []
    dropped_by = {"identity": 0, "homology": 0}
    for n, rec in enumerate(test, 1):
        v = split_lib.certify_test_record(
            train,
            rec,
            cutoff=cutoff,
            id_threshold=id_thr,
            hom_threshold=hom_thr,
            cache_dir=paths["cache_dir"],
            fingerprints=fingerprints,
        )
        verdicts.append(v)
        if v["kept"]:
            kept_test.append(rec["pdb_id"])
        else:  # identity takes precedence when both checks fire
            dropped_by[
                "identity" if v["trigger"]["identity_leaks"] else "homology"
            ] += 1
        status.write(paths["status_dir"], "split", "running", n, len(test))

    out = {
        "schema_version": "splits/2",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config": cfg,
        "axis_coverage": {
            a: spec.get("local_check") or "none" for a, spec in cfg["axes"].items()
        },
        "manifest_sha256": manifest.get("bundle_manifest_sha256"),
        "counts": {
            "train_records": len(train),
            "test_records": len(test),
            "test_kept": len(kept_test),
            "test_dropped": len(test) - len(kept_test),
            "dropped_by": dropped_by,
            "undated_excluded": len(candidates) - len(dated),
        },
        "train": [r["pdb_id"] for r in train],
        "test_kept": kept_test,
        "verdicts": verdicts,
    }
    dest = paths["splits_out"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    tmp.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, dest)
    status.write(
        paths["status_dir"],
        "split",
        "done",
        len(test),
        len(test),
        extra={"counts": out["counts"]},
    )
    print(json.dumps({"splits_out": str(dest), "counts": out["counts"]}, indent=2))
    return 0 if out["counts"]["test_dropped"] == 0 else 1


def _cli(argv: list[str] | None = None) -> int:
    """Parse the command line and run the split; configuration errors give exit code 2."""
    p = argparse.ArgumentParser(prog="01b_split", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", default=str(DEFAULT_CONFIG), help="path to split.yaml")
    p.add_argument(
        "--root",
        required=True,
        help="working directory holding manifest.json and cache/ (same as for 01_data.py)",
    )
    args = p.parse_args(argv)
    try:
        return run(Path(args.config), Path(args.root))
    except (FileNotFoundError, ValueError) as exc:
        sys.stderr.write(f"{exc}\n")
        return 2


if __name__ == "__main__":
    sys.exit(_cli())
