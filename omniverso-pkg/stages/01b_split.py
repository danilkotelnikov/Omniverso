#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Omniverso split stage — 01b, sits between data (01) and train (02).

Reads data/pkg-data/manifest.json, partitions on the temporal cutoff,
then runs the three-condition certificate over every test record
against every train record and writes data/pkg-data/splits.json.

The audit trail is deterministic: each test record's verdict names
which condition caught it (identity, homology, temporal, or none).

Exit codes:
    0  splits.json written; every kept test record cleared every condition
    1  splits.json written; one or more test records were dropped
    2  configuration or manifest error
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import yaml

_STAGE_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _STAGE_DIR.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from lib import split as split_lib  # noqa: E402


def _resolve(cfg: dict[str, Any], repo_root: Path) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for k, v in cfg["paths"].items():
        p = Path(v)
        out[k] = p if p.is_absolute() else (repo_root / p)
    return out


def run(cfg_path: Path, repo_root: Path) -> int:
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    paths = _resolve(cfg, repo_root)

    manifest = json.loads(paths["manifest_in"].read_text(encoding="utf-8"))
    cutoff = cfg["temporal"]["cutoff"]
    id_thr = float(cfg["identity"]["threshold"])
    hom_thr = float(cfg["homology"]["threshold"])

    kept_records = [r for r in manifest["records"] if r.get("kept", True)
                    and not r.get("qc_rejected")]

    train = [r for r in kept_records if (r.get("deposit_date") or "9999-99-99") <  cutoff]
    test  = [r for r in kept_records if (r.get("deposit_date") or "0000-00-00") >= cutoff]

    verdicts: list[dict[str, Any]] = []
    kept_test: list[str] = []
    dropped_by: dict[str, int] = {"identity": 0, "homology": 0, "temporal": 0}

    for tr in test:
        v = split_lib.certify_test_record(
            train, tr,
            cutoff=cutoff,
            id_threshold=id_thr,
            hom_threshold=hom_thr,
            cache_dir=paths["cache_dir"],
        )
        verdicts.append(v)
        if v["kept"]:
            kept_test.append(tr["pdb_id"])
        else:
            trg = v["trigger"] or {}
            if trg.get("identity_leaks"):
                dropped_by["identity"] += 1
            elif trg.get("homology_leaks"):
                dropped_by["homology"] += 1
            elif not trg.get("temporal_ok", True):
                dropped_by["temporal"] += 1

    out = {
        "schema_version":     "splits/1",
        "generated_at":       time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config":             cfg,
        "manifest_sha256":    manifest.get("bundle_manifest_sha256"),
        "counts": {
            "train_records": len(train),
            "test_records":  len(test),
            "test_kept":     len(kept_test),
            "test_dropped":  len(test) - len(kept_test),
            "dropped_by":    dropped_by,
        },
        "train":              [r["pdb_id"] for r in train],
        "test_kept":          kept_test,
        "verdicts":           verdicts,
    }

    dest = paths["splits_out"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    tmp.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, dest)

    print(json.dumps({
        "splits_out": str(dest),
        "counts":     out["counts"],
    }, indent=2))
    return 0 if out["counts"]["test_dropped"] == 0 else 1


def _cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="01b_split")
    p.add_argument("--config", default="omniverso-pkg/config/split.yaml")
    p.add_argument("--repo-root", default=".")
    args = p.parse_args(argv)
    try:
        return run(Path(args.config), Path(args.repo_root).resolve())
    except FileNotFoundError as e:
        sys.stderr.write(f"{e}\n")
        return 2


if __name__ == "__main__":
    sys.exit(_cli())
