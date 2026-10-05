#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Acceptance tests for omniverso-pkg/stages/01_data.py.

These tests do NOT require network access — they use the cache and
manifest that were built by the packaging session's real 20-entry
fetch. They exercise the four properties the stage promises:

    T1  --source local re-verifies the manifest and every cached .cif.
    T2  --source web with everything cached re-runs with fetched=0.
    T3  Deleting a cached .cif and rerunning --source local FAILS
        (proves the gate is real).
    T4  Corrupting a cached .cif and rerunning --source local FAILS
        (proves the sha check is real).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
STAGE     = REPO_ROOT / "omniverso-pkg" / "stages" / "01_data.py"
MANIFEST  = REPO_ROOT / "data" / "pkg-data" / "manifest.json"
CACHE_DIR = REPO_ROOT / "data" / "pkg-data" / "cache"


def _run(args: list[str]) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.setdefault("PYTHONWARNINGS", "ignore")
    return subprocess.run(
        [sys.executable, str(STAGE), *args, "--repo-root", str(REPO_ROOT)],
        capture_output=True, text=True, env=env, timeout=180,
    )


def _skip_if_no_cache():
    if not MANIFEST.exists() or not CACHE_DIR.exists():
        pytest.skip("run `01_data.py --source web` once before this test")


def test_local_mode_verifies_full_bundle():
    _skip_if_no_cache()
    r = _run(["--source", "local"])
    assert r.returncode == 0, f"stdout={r.stdout}\nstderr={r.stderr}"
    out = json.loads(r.stdout)
    assert out["mode"] == "local"
    assert out["failed"] == 0
    assert out["verified"] >= 1


def test_web_mode_reruns_all_cached_when_up_to_date():
    _skip_if_no_cache()
    r = _run(["--source", "web"])
    assert r.returncode == 0, f"stdout={r.stdout}\nstderr={r.stderr}"
    out = json.loads(r.stdout)
    assert out["counts"]["fetched"] == 0, (
        f"expected fetched=0 on rerun with warm cache, got {out['counts']}"
    )
    assert out["counts"]["cached"] == out["counts"]["records_total"]


def test_local_mode_rejects_missing_cache_file():
    """Rename the victim aside on the SAME filesystem, prove the gate, put it back.

    tmp_path lives on a different mount than the data directory in this
    workspace layout, and os.rename refuses cross-device moves. We use a
    sibling `.stash` directory next to the cache instead — same
    filesystem, always renamable — and rely on try/finally to put the
    file back regardless of the assertion outcome.
    """
    _skip_if_no_cache()
    manifest = json.loads(MANIFEST.read_text())
    victim_pdb = manifest["records"][0]["pdb_id"]
    victim = CACHE_DIR / f"{victim_pdb}.cif"
    stash_dir = CACHE_DIR.parent / ".stash"
    stash_dir.mkdir(exist_ok=True)
    stash = stash_dir / f"{victim_pdb}.cif.orig"
    os.rename(victim, stash)
    try:
        r = _run(["--source", "local"])
        assert r.returncode == 3, (
            f"expected exit 3 when a cached .cif is missing, got {r.returncode}\n"
            f"stdout={r.stdout}\nstderr={r.stderr}"
        )
    finally:
        os.rename(stash, victim)


def test_local_mode_rejects_corrupted_cache_file():
    """Flip one byte, prove the sha check catches it, restore the byte."""
    _skip_if_no_cache()
    manifest = json.loads(MANIFEST.read_text())
    victim_pdb = manifest["records"][0]["pdb_id"]
    victim = CACHE_DIR / f"{victim_pdb}.cif"
    original_bytes = victim.read_bytes()
    try:
        raw = bytearray(original_bytes)
        raw[len(raw) // 2] ^= 0xFF
        victim.write_bytes(bytes(raw))
        r = _run(["--source", "local"])
        assert r.returncode == 3, (
            f"expected exit 3 when a cached .cif is corrupted, got {r.returncode}\n"
            f"stdout={r.stdout}\nstderr={r.stderr}"
        )
    finally:
        victim.write_bytes(original_bytes)
