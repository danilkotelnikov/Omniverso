#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Data stage: fetch, clean and de-duplicate antibody-antigen PDB entries.

Purpose: build the record manifest (`manifest.json`) and the mmCIF cache that
`01b_split.py` reads.

Modes:

    --source web    for every id in `web.entries` of the config: fetch the
                    entry metadata and the mmCIF file from RCSB, extract the
                    chain sequences, apply the resolution ceiling, remove
                    duplicates, and write `manifest.json`.
    --source local  no network. Check the manifest digest and the SHA-256 of
                    every cached `.cif` named in the manifest.

Inputs: `config/data.yaml` (or `--config`) and `--root`, the directory that all
relative `paths` of the config are placed under. On the node `--root` must lie
under the storage root `/mnt/fox2/omniverso`.

Outputs under `--root`: `cache/<PDBID>.cif`, `.partial/<PDBID>.done` markers,
`manifest.json`, `status/data.json`.

Resumability: after a record is fetched and parsed, a marker holding its record
is renamed into place. A rerun that finds a marker and a `.cif` file with the
recorded SHA-256 reuses the record without any network call. A kill between
the fetch and the marker leaves a complete `.cif` (the write is atomic); the
rerun fetches the metadata again and accepts the file.

Exit codes:
    0  success
    1  one or more entries failed to fetch or parse after retries
    2  configuration or usage error
    3  local mode: the manifest or a cached file failed verification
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

_DATA_ROOT = Path(__file__).resolve().parent.parent
if str(_DATA_ROOT) not in sys.path:
    sys.path.insert(0, str(_DATA_ROOT))

from lib import clean, config, pdb_fetch, status  # noqa: E402

DEFAULT_CONFIG = _DATA_ROOT / "config" / "data.yaml"
STATUS_EVERY = 25  # write the status file every this many records

_REQUIRED = {
    "paths": ("cache_dir", "manifest", "state_dir", "status_dir"),
    "network": (
        "files_base",
        "entry_api",
        "user_agent",
        "timeout_s",
        "max_retries",
        "backoff_s",
    ),
    "qc": ("resolution_max_A",),
    "dedup": ("identity_threshold",),
    "web": ("entries",),
}


def check_config(cfg: dict[str, Any]) -> None:
    """Raise ValueError naming every missing section or key."""
    missing = [
        f"{sec}.{key}"
        for sec, keys in _REQUIRED.items()
        for key in keys
        if not isinstance(cfg.get(sec), dict) or key not in cfg[sec]
    ]
    if missing:
        raise ValueError("config: missing " + ", ".join(missing))
    if not isinstance(cfg["web"]["entries"], list):
        raise ValueError("config: web.entries must be a list of PDB ids")


# ── resume markers ──────────────────────────────────────────────────
def _marker_path(state_dir: Path, pdb_id: str) -> Path:
    """Path of the resume marker of one entry."""
    return state_dir / f"{pdb_id.upper()}.done"


def _write_marker(marker: Path, record: dict[str, Any]) -> None:
    """Write the record to the marker file atomically (temporary file, then rename)."""
    marker.parent.mkdir(parents=True, exist_ok=True)
    tmp = marker.with_suffix(marker.suffix + ".tmp")
    tmp.write_text(json.dumps(record, sort_keys=True), encoding="utf-8")
    os.replace(tmp, marker)


def _read_marker(marker: Path) -> dict[str, Any] | None:
    """Return the record stored in a marker, or None if it is absent or unreadable."""
    try:
        return json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ── manifest digest ─────────────────────────────────────────────────
_VOLATILE_MANIFEST_FIELDS = frozenset(
    {
        "bundle_manifest_sha256",  # the digest itself
        "generated_at",  # wall-clock timestamp
        "wall_seconds",  # run time
    }
)


def _bundle_manifest_sha256(manifest: dict[str, Any]) -> str:
    """SHA-256 of the content-bearing manifest fields.

    The digest field, the timestamp, the run time and the fetched/cached split
    of `counts` are left out: they differ between runs over identical content.
    """
    stripped = {k: v for k, v in manifest.items() if k not in _VOLATILE_MANIFEST_FIELDS}
    counts = dict(stripped.get("counts", {}))
    for k in ("fetched", "cached"):
        counts.pop(k, None)
    stripped["counts"] = counts
    payload = json.dumps(stripped, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    return hashlib.sha256(payload).hexdigest()


# ── web mode ────────────────────────────────────────────────────────
def _qc_reason(record: dict[str, Any], cfg: dict[str, Any]) -> str | None:
    """Reason string if the resolution exceeds the ceiling, else None."""
    res, ceiling = record["resolution"], cfg["qc"]["resolution_max_A"]
    return (
        f"resolution {res} > {ceiling}" if res is not None and res > ceiling else None
    )


def _fetch_one(
    pdb_id: str, cfg: dict[str, Any], paths: dict[str, Path]
) -> tuple[dict[str, Any] | None, str]:
    """Return (record, status) with status in {'fetched', 'cached', 'failed'}."""
    pid = pdb_id.upper()
    net = cfg["network"]
    marker = _marker_path(paths["state_dir"], pid)
    dest = paths["cache_dir"] / f"{pid}.cif"

    prev = _read_marker(marker)
    if (
        prev is not None
        and dest.is_file()
        and pdb_fetch.sha256_file(dest) == prev.get("cif_sha256")
    ):
        prev["qc_rejected"] = _qc_reason(prev, cfg)
        return prev, "cached"

    settings = dict(
        user_agent=net["user_agent"],
        timeout_s=net["timeout_s"],
        max_retries=net["max_retries"],
        backoff_s=net["backoff_s"],
    )
    try:
        meta = pdb_fetch.fetch_entry_metadata(
            pid, entry_api=net["entry_api"], **settings
        )
        fetched = pdb_fetch.fetch_mmcif(
            pid,
            dest_path=dest,
            files_base=net["files_base"],
            **settings,
            cached_sha256=prev.get("cif_sha256") if prev else None,
        )
    except pdb_fetch.FetchError as exc:
        sys.stderr.write(f"[data] fetch failed for {pid}: {exc}\n")
        return None, "failed"

    try:
        record = clean.canonical_record(dest, meta, fetched["sha256"])
    except ValueError as exc:
        sys.stderr.write(f"[data] parse failed for {pid}: {exc}\n")
        return None, "failed"
    record["qc_rejected"] = _qc_reason(record, cfg)
    _write_marker(marker, record)
    return record, "cached" if fetched["from_cache"] else "fetched"


def _deduplicate(
    records: list[dict[str, Any]], threshold: float
) -> list[dict[str, Any]]:
    """Set `kept` and `dedup_reason` on every record; return the kept ones.

    The first record with a given antibody axis wins. A QC-rejected record is
    dropped without entering the comparison set.
    """
    kept: list[dict[str, Any]] = []
    kept_axes: list[str] = []
    for rec in records:
        if rec.get("qc_rejected"):
            rec["kept"], rec["dedup_reason"] = (
                False,
                f"qc_rejected: {rec['qc_rejected']}",
            )
            continue
        dup, best_id, idx = clean.is_duplicate(
            rec["identity_axis"], kept_axes, threshold
        )
        if dup:
            rec["kept"] = False
            rec["dedup_reason"] = (
                f"identity {best_id:.3f} >= {threshold:.3f} to {kept[idx]['pdb_id']}"
            )
        else:
            rec["kept"], rec["dedup_reason"] = True, None
            kept.append(rec)
            kept_axes.append(rec["identity_axis"])
    return kept


def run_web(cfg: dict[str, Any], paths: dict[str, Path], limit: int | None) -> int:
    """Fetch, parse, filter and de-duplicate the configured entries; write the manifest.

    Returns 0 if every entry produced a record, 1 if any entry failed (the manifest
    and a `failed` status are still written).
    """
    entries = [str(e) for e in cfg["web"]["entries"]]
    if limit is not None:
        entries = entries[:limit]
    for key in ("cache_dir", "state_dir"):
        paths[key].mkdir(parents=True, exist_ok=True)

    records: list[dict[str, Any]] = []
    counts = {"fetched": 0, "cached": 0, "failed": 0}
    t0 = time.time()
    status.write(
        paths["status_dir"], "data", "running", 0, len(entries), extra={"source": "web"}
    )
    for n, pid in enumerate(entries, 1):
        rec, outcome = _fetch_one(pid, cfg, paths)
        counts[outcome] += 1
        if rec is not None:
            records.append(rec)
        if n % STATUS_EVERY == 0:
            status.write(
                paths["status_dir"],
                "data",
                "running",
                n,
                len(entries),
                extra={"source": "web", "counts": counts},
            )

    kept = _deduplicate(records, float(cfg["dedup"]["identity_threshold"]))
    manifest: dict[str, Any] = {
        "schema_version": "manifest/1",
        "source_mode": "web",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config_digest": hashlib.sha256(
            json.dumps(cfg, sort_keys=True).encode("utf-8")
        ).hexdigest(),
        "counts": {
            **counts,
            "records_total": len(records),
            "records_kept": len(kept),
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
    tmp.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    os.replace(tmp, manifest_path)

    failed = counts["failed"]
    status.write(
        paths["status_dir"],
        "data",
        "done" if not failed else "failed",
        len(entries),
        len(entries),
        error=f"{failed} entries failed" if failed else None,
        extra={
            "source": "web",
            "counts": manifest["counts"],
            "manifest_sha256": manifest["bundle_manifest_sha256"],
        },
    )
    print(
        json.dumps(
            {
                "mode": "web",
                "manifest": str(manifest_path),
                "counts": manifest["counts"],
                "manifest_sha256": manifest["bundle_manifest_sha256"],
            },
            indent=2,
        )
    )
    return 0 if not failed else 1


# ── local mode ──────────────────────────────────────────────────────
def run_local(cfg: dict[str, Any], paths: dict[str, Path]) -> int:
    """Verify the manifest digest and the SHA-256 of every cached file; no network.

    Returns 0 if everything verifies, 3 otherwise. Nothing is written.
    """
    manifest_path = paths["manifest"]
    if not manifest_path.is_file():
        sys.stderr.write(f"[data] local mode: manifest not found at {manifest_path}\n")
        return 3
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    expected = manifest.get("bundle_manifest_sha256")
    recomputed = _bundle_manifest_sha256(manifest)
    if expected != recomputed:
        sys.stderr.write(
            f"[data] local mode: manifest sha256 mismatch ({expected!r} != {recomputed!r})\n"
        )
        return 3

    failed = verified = 0
    for rec in manifest.get("records", []):
        path = paths["cache_dir"] / f"{rec['pdb_id']}.cif"
        if not path.is_file():
            sys.stderr.write(f"[data] local mode: {path} missing\n")
            failed += 1
        elif pdb_fetch.sha256_file(path) != rec.get("cif_sha256"):
            sys.stderr.write(f"[data] local mode: {path} sha mismatch\n")
            failed += 1
        else:
            verified += 1
    print(
        json.dumps(
            {
                "mode": "local",
                "verified": verified,
                "failed": failed,
                "manifest_sha256": expected,
            },
            indent=2,
        )
    )
    return 0 if not failed else 3


# ── command line ────────────────────────────────────────────────────
def _cli(argv: list[str] | None = None) -> int:
    """Parse the command line, load the configuration and run the chosen mode."""
    p = argparse.ArgumentParser(prog="01_data", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", default=str(DEFAULT_CONFIG), help="path to data.yaml")
    p.add_argument("--source", choices=("web", "local"), required=True)
    p.add_argument(
        "--root",
        required=True,
        help="working directory; relative config paths are placed under it "
        "(on the node: under /mnt/fox2/omniverso)",
    )
    p.add_argument(
        "--limit",
        type=int,
        default=None,
        help="web mode: process only the first N entries",
    )
    args = p.parse_args(argv)

    try:
        cfg = config.load(args.config)
        check_config(cfg)
        paths = config.resolve_paths(cfg, args.root)
    except (FileNotFoundError, ValueError) as exc:
        sys.stderr.write(f"{exc}\n")
        return 2
    return (
        run_web(cfg, paths, args.limit)
        if args.source == "web"
        else run_local(cfg, paths)
    )


if __name__ == "__main__":
    sys.exit(_cli())
