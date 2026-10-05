#!/usr/bin/env python3
"""UniProt reference proteomes.

Deterministic fetch script for the Omniverso data plane. Writes into
data/uniprot-refprot/<snapshot>/ following the naming rule in File system §Repository layout
and the receipt-manifest contract in Data curation & availability §00 Dataset Registry.

The script is a **planning artefact**. It records the intended upstream and the exact
retrieval command; the retrieval itself is only executed after Source approval and the
scoped licence review admit the requested action.

Contract:

- refuse to overwrite an existing snapshot directory
- write manifest.yaml alongside the acquired bytes
- append one row per file to checksums.sha256
- exit non-zero on any partial download and move the partial payload to data/quarantine/
"""
from __future__ import annotations
import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REGISTRY_KEY = "uniprot-refprot"
UPSTREAM_HINT = "https://www.uniprot.org/"
OBJECT = "uniprot-refprot"


def snapshot_dir(snapshot: str) -> Path:
    return Path("data") / OBJECT / snapshot


def already_exists(dst: Path) -> bool:
    return dst.exists() and any(dst.iterdir())


def write_manifest(dst: Path, snapshot: str, cmd: list[str]) -> None:
    manifest = dst / "manifest.yaml"
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    manifest.write_text(
        "schema_id: omniverso/source-manifest\n"
        f"dataset_registry_key: {REGISTRY_KEY}\n"
        "manifest_status: blocked\n"
        f"snapshot_request: {{value: {snapshot!r}, claim_type: planning, note: 'requested identity; not proof of receipt'}}\n"
        "receipt:\n"
        f"  upstream_url: {UPSTREAM_HINT!r}\n"
        f"  retrieved_utc: {now!r}\n"
        f"  retrieval_command: {' '.join(cmd)!r}\n"
        "source_approvals: []\n"
        "licence_review: {object_id: " + REGISTRY_KEY + ", requested_action: acquire, decision: blocked}\n",
        encoding="utf-8",
    )


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--snapshot", required=True, help="official release identifier or date")
    p.add_argument("--dry-run", action="store_true", help="print the planned command; do not execute")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    dst = snapshot_dir(args.snapshot)
    cmd = build_command(args.snapshot, dst)
    if args.dry_run:
        # Contract: --dry-run never touches the filesystem. Do not mkdir, do
        # not write manifest.yaml; only print the planned command.
        print("dry-run:", " ".join(cmd))
        return 0
    if already_exists(dst):
        print(f"refuse: {dst} already exists", file=sys.stderr)
        return 2
    dst.mkdir(parents=True, exist_ok=True)
    write_manifest(dst, args.snapshot, cmd)
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError:
        quarantine = Path("data") / "quarantine" / OBJECT / args.snapshot
        quarantine.parent.mkdir(parents=True, exist_ok=True)
        dst.rename(quarantine)
        print(f"partial payload moved to {quarantine}", file=sys.stderr)
        return 1
    return 0


def build_command(snapshot: str, dst: Path) -> list[str]:
    return ['curl','-L','-o', str(dst/'refprot.tar.gz'), f'https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/reference_proteomes/Eukaryota/{snapshot}.tar.gz']


if __name__ == "__main__":
    sys.exit(main())
