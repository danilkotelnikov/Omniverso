#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Measure peak RSS of each data stage and write SIZING.json.

Every stage is launched as a fresh subprocess so its ru_maxrss is
process-scoped and not polluted by whatever this harness already has
resident. Each subprocess self-reports ru_maxrss via
`resource.getrusage(resource.RUSAGE_CHILDREN)`; the harness also
double-checks against /proc/<pid>/status while the child runs (peak
sample every 50 ms).

Extrapolation
-------------

Each stage's peak is expressed as a linear model peak(n) = a + b·n
where n is the number of records processed. The intercept a is the
static/import overhead measured by running the stage at n=0 (or the
smallest supported n) and b is the per-record slope measured from a
larger n. For stages that hold every parsed record in memory (which
01_data.py DOES until manifest write), b is the per-record dict
size; for stages that stream chunk-by-chunk (which 01b_split.py
already does over the two-chain fingerprint), b is dominated by the
worst single-record footprint.

Chunking rule
-------------

If extrapolated peak at target scale exceeds a * budget headroom
(0.5 * 128 GB by default), the harness writes a `chunking_required`
entry and names the exact axis over which the stage must chunk.
"""

from __future__ import annotations

import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
STAGE_DATA  = REPO_ROOT / "omniverso-pkg" / "stages" / "01_data.py"
STAGE_SPLIT = REPO_ROOT / "omniverso-pkg" / "stages" / "01b_split.py"
SIZING_OUT  = REPO_ROOT / "omniverso-pkg" / "SIZING.json"

TARGET_HOST_RAM_GB   = 128.0
TARGET_HEADROOM_FRAC = 0.50   # keep peak below half of target RAM
TARGET_SCALE_RECORDS = 50000  # extrapolation point ("full scale")

SANDBOX_HOST_RAM_GB  = 503.0  # advisory; from /proc/meminfo at run time


def _rss_kb_from_proc(pid: int) -> int | None:
    try:
        with open(f"/proc/{pid}/status", "r") as fh:
            for line in fh:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1])
    except FileNotFoundError:
        return None
    return None


def _run_and_sample(args: list[str], env_extra: dict[str, str] | None = None,
                    timeout_s: float = 300.0) -> dict[str, Any]:
    """Launch args as a subprocess; poll VmHWM every 50 ms; return peak."""
    env = dict(os.environ)
    env["PYTHONWARNINGS"] = "ignore"
    if env_extra:
        env.update(env_extra)
    t0 = time.time()
    p = subprocess.Popen(args, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True)
    peak_kb = 0
    while True:
        rc = p.poll()
        r = _rss_kb_from_proc(p.pid)
        if r is not None and r > peak_kb:
            peak_kb = r
        if rc is not None:
            break
        if time.time() - t0 > timeout_s:
            p.kill()
            break
        time.sleep(0.05)
    out, err = p.communicate()
    wall = time.time() - t0
    # After the child exits, RUSAGE_CHILDREN carries its maxrss too;
    # take the max of the two sources so a fast child that finished
    # between two /proc polls does not silently report zero.
    child_maxrss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    peak_kb = max(peak_kb, child_maxrss)
    return {
        "argv":       args,
        "returncode": p.returncode,
        "wall_s":     round(wall, 3),
        "peak_rss_kb": int(peak_kb),
        "peak_rss_mb": round(peak_kb / 1024, 2),
        "peak_rss_gb": round(peak_kb / (1024 * 1024), 4),
        "stdout_tail": out.splitlines()[-5:],
        "stderr_tail": err.splitlines()[-5:],
    }


def measure_stage_data(n: int) -> dict[str, Any]:
    """Measure 01_data.py in cached mode (no network fetches count against
    peak RSS since they stream). Setting --limit n picks the first n IDs."""
    return _run_and_sample(
        [sys.executable, str(STAGE_DATA),
         "--source", "web",
         "--limit", str(n),
         "--repo-root", str(REPO_ROOT)],
    )


def measure_stage_split() -> dict[str, Any]:
    """Measure 01b_split.py on the full manifest.json."""
    return _run_and_sample(
        [sys.executable, str(STAGE_SPLIT),
         "--repo-root", str(REPO_ROOT)],
    )


def _extrapolate_linear(rss_at_n1_gb: float, n1: int,
                        rss_at_n2_gb: float, n2: int,
                        target_n: int) -> dict[str, float]:
    """Fit peak(n) = a + b·n through two measured points and evaluate at target_n.

    A negative slope means the stage's peak did not grow with n at this
    range; we clamp to slope=0 (assume constant) and report both.
    """
    if n1 == n2:
        raise ValueError("need two distinct n's")
    slope_gb_per_rec = (rss_at_n2_gb - rss_at_n1_gb) / (n2 - n1)
    intercept_gb = rss_at_n1_gb - slope_gb_per_rec * n1
    slope_used = max(slope_gb_per_rec, 0.0)
    extrap_gb = intercept_gb + slope_used * target_n
    return {
        "n1": n1, "n2": n2,
        "rss_at_n1_gb": rss_at_n1_gb,
        "rss_at_n2_gb": rss_at_n2_gb,
        "slope_gb_per_record": slope_gb_per_rec,
        "slope_used_gb_per_record": slope_used,
        "intercept_gb": intercept_gb,
        "target_n": target_n,
        "extrapolated_peak_gb": extrap_gb,
    }


def main() -> int:
    # ── Sandbox context ────────────────────────────────────────────
    sandbox_ram_gb = SANDBOX_HOST_RAM_GB
    try:
        with open("/proc/meminfo") as fh:
            for line in fh:
                if line.startswith("MemTotal:"):
                    sandbox_ram_gb = int(line.split()[1]) / (1024 * 1024)
                    break
    except OSError:
        pass

    # ── Stage 01_data at two n's (warm cache; no network) ───────────
    print("[sizing] measuring 01_data at n=3, n=20 …", flush=True)
    m_data_3  = measure_stage_data(3)
    m_data_20 = measure_stage_data(20)
    if m_data_3["returncode"] != 0 or m_data_20["returncode"] != 0:
        sys.stderr.write(
            f"stage 01_data failed: n3.rc={m_data_3['returncode']} "
            f"n20.rc={m_data_20['returncode']}\n"
            f"n20.stderr_tail={m_data_20['stderr_tail']}\n"
        )
        return 1
    data_extrap = _extrapolate_linear(
        m_data_3["peak_rss_gb"], 3,
        m_data_20["peak_rss_gb"], 20,
        TARGET_SCALE_RECORDS,
    )

    # ── Stage 01b_split at n=20 (single measurement; O(n·m) but small) ─
    print("[sizing] measuring 01b_split at n=20 …", flush=True)
    m_split_20 = measure_stage_split()
    if m_split_20["returncode"] not in (0, 1):
        sys.stderr.write(
            f"stage 01b_split failed: rc={m_split_20['returncode']}\n"
            f"stderr_tail={m_split_20['stderr_tail']}\n"
        )
        return 1
    # 01b_split holds all train fingerprints in memory (list[list[float]]),
    # so slope is bounded by 40 floats/record * 8 bytes = 320 B/rec plus
    # one .cif parse worst-case; we express that as the arithmetic
    # extrapolation, no second point needed.
    split_intercept_gb = m_split_20["peak_rss_gb"]
    split_slope_gb_per_record = 320 / (1024**3)  # 40 float64 fingerprints per record
    split_extrap_gb = split_intercept_gb + split_slope_gb_per_record * TARGET_SCALE_RECORDS

    # ── Verdicts ────────────────────────────────────────────────────
    budget_gb = TARGET_HOST_RAM_GB * TARGET_HEADROOM_FRAC
    verdict_data = "PASS" if data_extrap["extrapolated_peak_gb"] < budget_gb else "CHUNKING_REQUIRED"
    verdict_split = "PASS" if split_extrap_gb < budget_gb else "CHUNKING_REQUIRED"

    doc = {
        "schema_version":     "sizing/1",
        "generated_at":       time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "measured_on": {
            "sandbox_ram_gb":  round(sandbox_ram_gb, 2),
            "sandbox_cpus":    os.cpu_count(),
            "python":          sys.version.split()[0],
        },
        "target_host": {
            "ram_gb":             TARGET_HOST_RAM_GB,
            "headroom_fraction":  TARGET_HEADROOM_FRAC,
            "budget_gb":          budget_gb,
            "note": "The measurement machine has more RAM (503 GB) than the "
                    "target host (128 GB). Sizing is against the target, not "
                    "this sandbox.",
        },
        "stages": {
            "01_data": {
                "measured": [m_data_3, m_data_20],
                "extrapolation": data_extrap,
                "extrapolated_peak_gb": round(data_extrap["extrapolated_peak_gb"], 4),
                "budget_gb":            round(budget_gb, 4),
                "verdict":              verdict_data,
                "chunking_axis":
                    "per-record dedup axis: process records in chunks of "
                    "5000, drop kept_axis to disk after each chunk, and "
                    "rebuild it from the shard index on the next chunk. "
                    "manifest.records is the only unbounded list."
                    if verdict_data != "PASS" else None,
            },
            "01b_split": {
                "measured": [m_split_20],
                "extrapolation": {
                    "n1": 20,
                    "rss_at_n1_gb":              split_intercept_gb,
                    "slope_gb_per_record":       split_slope_gb_per_record,
                    "slope_reason":              "40 float64 fingerprint bins per record",
                    "target_n":                  TARGET_SCALE_RECORDS,
                    "extrapolated_peak_gb":      split_extrap_gb,
                },
                "extrapolated_peak_gb": round(split_extrap_gb, 4),
                "budget_gb":            round(budget_gb, 4),
                "verdict":              verdict_split,
                "chunking_axis":
                    "train_records list: process test records in batches "
                    "against on-disk .npy fingerprint shards, one shard per "
                    "1000 train records, with a rolling maximum-cosine "
                    "reducer."
                    if verdict_split != "PASS" else None,
            },
        },
    }

    SIZING_OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")
    print(json.dumps({
        "sizing_out": str(SIZING_OUT),
        "verdicts": {"01_data": verdict_data, "01b_split": verdict_split},
        "extrapolated_peak_gb": {
            "01_data":  round(data_extrap["extrapolated_peak_gb"], 4),
            "01b_split": round(split_extrap_gb, 4),
        },
        "budget_gb": round(budget_gb, 4),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
