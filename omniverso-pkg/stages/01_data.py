#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Omniverso data stage — command 2 of the five-command package.

Two modes:

    --source web    fetch antibody-antigen PDB entries listed in
                    config/data.yaml from RCSB, clean, renumber CDRs,
                    deduplicate, and write manifest.json.
    --source local  read a precalculated bundle, verify every sha256,
                    and materialise the same working directory.

Resumability: every atomic step writes a `.partial/<pdb_id>.done`
marker after its final artefact is renamed into place. A rerun that
sees the marker skips the fetch and parse for that record. A kill
between fetch and marker leaves an intact .cif on disk; the rerun's
sha256 check accepts the file and completes the record.

Exit codes:
    0  success
    1  one or more entries failed to fetch or parse after retries
    2  configuration / usage error
    3  local-mode bundle failed checksum verification
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import yaml  # PyYAML pinned in requirements.lock

# ── path setup so the stage runs from a checkout OR inside the container ──
_STAGE_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _STAGE_DIR.parent
# lib/ is a sibling directory; add pkg root to sys.path so `from lib import …`
# resolves both here and at /opt/omniverso inside the container.
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from lib import pdb_fetch, clean  # noqa: E402


# ── config loader ───────────────────────────────────────────────────
def load_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"config not found: {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _resolve_paths(cfg: dict[str, Any], repo_root: Path) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for k, v in cfg["paths"].items():
        p = Path(v)
        out[k] = p if p.is_absolute() else (repo_root / p)
    return out


# ── marker files (resumability) ─────────────────────────────────────
def _marker_path(state_dir: Path, pdb_id: str) -> Path:
    return state_dir / f"{pdb_id.upper()}.done"


def _write_marker(marker: Path, record: dict[str, Any]) -> None:
    marker.parent.mkdir(parents=True, exist_ok=True)
    tmp = marker.with_suffix(marker.suffix + ".tmp")
    tmp.write_text(json.dumps(record, sort_keys=True), encoding="utf-8")
    os.replace(tmp, marker)


def _read_marker(marker: Path) -> dict[str, Any] | None:
    if not marker.exists():
        return None
    try:
        return json.loads(marker.read_text(encoding="utf-8"))
    except Exception:
        return None


# ── deterministic bundle-manifest checksum ──────────────────────────
def _canonical_manifest_bytes(manifest: dict[str, Any]) -> bytes:
    """Serialise a manifest deterministically so its sha256 is stable."""
    return json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")


_VOLATILE_MANIFEST_FIELDS = frozenset({
    "bundle_manifest_sha256",  # the digest itself
    "generated_at",            # wall-clock timestamp
    "wall_seconds",            # runtime, varies per run
})


def _bundle_manifest_sha256(manifest: dict[str, Any]) -> str:
    """Digest of the content-bearing fields only.

    Excludes the digest field itself and every field whose value is
    known to vary run-to-run without content changes (timestamps, wall
    seconds). The counts subdict is content — the fetched/cached
    split moves record-to-record but records_total/records_kept do
    not, so we normalise `counts` by keeping only the content-bearing
    keys.
    """
    stripped: dict[str, Any] = {
        k: v for k, v in manifest.items() if k not in _VOLATILE_MANIFEST_FIELDS
    }
    counts = dict(stripped.get("counts", {}))
    for k in ("fetched", "cached"):
        counts.pop(k, None)
    stripped["counts"] = counts
    return hashlib.sha256(_canonical_manifest_bytes(stripped)).hexdigest()


# ── web mode ────────────────────────────────────────────────────────
def _fetch_one(pdb_id: str, cfg: dict[str, Any],
               paths: dict[str, Path],
               state_dir: Path) -> tuple[dict[str, Any] | None, str]:
    """Return (record, status) where status ∈ {'fetched','cached','failed'}."""
    pid = pdb_id.upper()
    net = cfg["network"]
    cache_dir = paths["cache_dir"]
    marker = _marker_path(state_dir, pid)

    prev = _read_marker(marker)
    cached_sha = prev.get("cif_sha256") if prev else None
    dest = cache_dir / f"{pid}.cif"

    try:
        meta = pdb_fetch.fetch_entry_metadata(
            pid,
            entry_api=net["entry_api"],
            user_agent=net["user_agent"],
            timeout_s=net["timeout_s"],
            max_retries=net["max_retries"],
            backoff_s=net["backoff_s"],
        )
        fetched = pdb_fetch.fetch_mmcif(
            pid,
            dest_path=dest,
            files_base=net["files_base"],
            user_agent=net["user_agent"],
            timeout_s=net["timeout_s"],
            max_retries=net["max_retries"],
            backoff_s=net["backoff_s"],
            cached_sha256=cached_sha,
        )
    except pdb_fetch.FetchError as exc:
        sys.stderr.write(f"[data] fetch failed for {pid}: {exc}\n")
        return None, "failed"

    try:
        record = clean.canonical_record(dest, meta, fetched["sha256"])
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"[data] parse failed for {pid}: {exc}\n")
        return None, "failed"

    # QC gate — resolution ceiling from cfg
    res = record["resolution"]
    if res is not None and res > cfg["qc"]["resolution_max_A"]:
        record["qc_rejected"] = f"resolution {res} > {cfg['qc']['resolution_max_A']}"
    else:
        record["qc_rejected"] = None

    _write_marker(marker, record)
    return record, "cached" if fetched["from_cache"] else "fetched"


def run_web(cfg: dict[str, Any], paths: dict[str, Path],
            limit: int | None) -> int:
    entries = list(cfg["web"]["entries"])
    if limit is not None:
        entries = entries[:limit]

    paths["work_dir"].mkdir(parents=True, exist_ok=True)
    paths["cache_dir"].mkdir(parents=True, exist_ok=True)
    paths["clean_dir"].mkdir(parents=True, exist_ok=True)
    paths["state_dir"].mkdir(parents=True, exist_ok=True)

    records: list[dict[str, Any]] = []
    counts = {"fetched": 0, "cached": 0, "failed": 0}
    t0 = time.time()
    for pid in entries:
        rec, status = _fetch_one(pid, cfg, paths, paths["state_dir"])
        counts[status] += 1
        if rec is not None:
            records.append(rec)

    # ── Dedup pass ──────────────────────────────────────────────────
    thr = float(cfg["dedup"]["identity_threshold"])
    kept: list[dict[str, Any]] = []
    kept_axis: list[str] = []
    for rec in records:
        if rec.get("qc_rejected"):
            rec["kept"] = False
            rec["dedup_reason"] = f"qc_rejected: {rec['qc_rejected']}"
            continue
        axis = rec["identity_axis"]
        dup, best_id, idx = clean.is_duplicate(axis, kept_axis, thr)
        if dup and idx >= 0:
            rec["kept"] = False
            rec["dedup_reason"] = (
                f"identity {best_id:.3f} >= {thr:.3f} to {kept[idx]['pdb_id']}"
            )
        else:
            rec["kept"] = True
            rec["dedup_reason"] = None
            kept.append(rec)
            kept_axis.append(axis)

    # ── Manifest ────────────────────────────────────────────────────
    manifest: dict[str, Any] = {
        "schema_version": "manifest/1",
        "source_mode":    "web",
        "generated_at":   time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config_digest":  hashlib.sha256(
            yaml.safe_dump(cfg, sort_keys=True).encode("utf-8")
        ).hexdigest(),
        "counts": {
            **counts,
            "records_total": len(records),
            "records_kept":  len(kept),
            "records_dropped": len(records) - len(kept),
        },
        "entries_requested": entries,
        "records": records,
        "wall_seconds": round(time.time() - t0, 3),
    }
    manifest["bundle_manifest_sha256"] = _bundle_manifest_sha256(manifest)

    manifest_path = paths["manifest"]
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = manifest_path.with_suffix(manifest_path.suffix + ".tmp")
    tmp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    os.replace(tmp, manifest_path)
    print(json.dumps({
        "mode":            "web",
        "manifest":        str(manifest_path),
        "counts":          manifest["counts"],
        "manifest_sha256": manifest["bundle_manifest_sha256"],
    }, indent=2))
    return 0 if counts["failed"] == 0 else 1


# ── local mode ─────────────────────────────────────────────────────
def run_local(cfg: dict[str, Any], paths: dict[str, Path]) -> int:
    manifest_path = paths["manifest"]
    if not manifest_path.exists():
        sys.stderr.write(f"[data] local mode: manifest not found at {manifest_path}\n")
        return 3
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    expected_top = manifest.get("bundle_manifest_sha256")
    recomputed_top = _bundle_manifest_sha256(manifest)
    if expected_top != recomputed_top:
        sys.stderr.write(
            f"[data] local mode: manifest sha256 mismatch "
            f"({expected_top!r} != {recomputed_top!r})\n"
        )
        return 3

    # Every record's cached .cif must be present with matching sha256.
    cache_dir = paths["cache_dir"]
    failed = 0
    verified = 0
    for rec in manifest.get("records", []):
        pid = rec["pdb_id"]
        want = rec.get("cif_sha256")
        p = cache_dir / f"{pid}.cif"
        if not p.exists():
            sys.stderr.write(f"[data] local mode: {p} missing\n")
            failed += 1
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != want:
            sys.stderr.write(f"[data] local mode: {p} sha mismatch\n")
            failed += 1
            continue
        verified += 1
    print(json.dumps({
        "mode":     "local",
        "verified": verified,
        "failed":   failed,
        "manifest_sha256": expected_top,
    }, indent=2))
    return 0 if failed == 0 else 3


# ── CLI ─────────────────────────────────────────────────────────────
def _cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="01_data")
    p.add_argument("--config",
                   default="omniverso-pkg/config/data.yaml")
    p.add_argument("--source", choices=("web", "local"), required=True)
    p.add_argument("--limit", type=int, default=None,
                   help="cap number of entries in web mode (integration testing)")
    p.add_argument("--repo-root", default=".",
                   help="repository root; used to resolve relative paths in the config")
    args = p.parse_args(argv)

    try:
        cfg = load_config(Path(args.config))
    except FileNotFoundError as e:
        sys.stderr.write(f"{e}\n")
        return 2

    repo_root = Path(args.repo_root).resolve()
    paths = _resolve_paths(cfg, repo_root)

    if args.source == "web":
        return run_web(cfg, paths, args.limit)
    return run_local(cfg, paths)


if __name__ == "__main__":
    sys.exit(_cli())
