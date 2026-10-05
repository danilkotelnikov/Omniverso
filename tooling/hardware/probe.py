#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resource self-identification probe for Omniverso.

Given a host, produce one JSON record that names its CPU, RAM, GPU
(count, name, VRAM), disk, container runtime, and network reachability;
then classify it into one of five predetermined scenario profiles and
emit the admission rule that led there. The record is the input any
later stage reads before it schedules real work: a stage that expects a
GPU refuses on a CPU-only host, and a stage that expects Cluster-B
isolation refuses on a workstation.

Design rules
────────────
* Standard library only. The probe runs on the host writing-guard
  interpreter (Python 3.10) and inside the Apptainer image (Python 3.11
  or 3.12); pinning to stdlib avoids a build dependency.
* One shell out per fact, no interactive prompts, no --sudo. The
  probe records what a normal user account can see.
* Every value carries an explicit `source` string (``/proc/cpuinfo``,
  ``nvidia-smi --query-gpu=...``, ``os.statvfs``, and so on). A field
  that cannot be measured is emitted as ``null`` with a short reason
  code — never invented, never inferred from another field.
* Classification is a pure function of the collected record. The
  probe emits the profile, the admission rule that fired, and the
  matched predicates; a reviewer can reproduce the decision from the
  record without re-running the probe.
* Exit code 0 always, once the record has been written. Downstream
  admission is not the probe's job — that lives in the automation
  controller ([[Architecture]] §5).

Usage
─────
    python3 tooling/hardware/probe.py                     # write to stdout
    python3 tooling/hardware/probe.py --out record.json
    python3 tooling/hardware/probe.py --pretty            # human-readable
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROBE_VERSION = "1.0.0"
SCHEMA_ID = "omniverso/hardware-probe"


# ── shell helpers ────────────────────────────────────────────────────


def _run(cmd: list[str], timeout: float = 5.0) -> tuple[int, str, str]:
    """Run a command, return (exit_code, stdout, stderr).

    Never raises. A binary that is not on PATH is reported through the
    ``FileNotFoundError`` branch as exit code 127 with the missing name
    as ``stderr``. The one-liner shape makes the probe robust to a
    partial container runtime install where the binary exists but its
    subcommands refuse.
    """
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return 127, "", f"binary-missing: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout-{timeout:g}s"
    except Exception as exc:  # pragma: no cover — defensive
        return 1, "", f"{type(exc).__name__}: {exc}"


def _read_text(path: str, limit: int = 65536) -> str | None:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read(limit)
    except OSError:
        return None


# ── CPU ──────────────────────────────────────────────────────────────


def probe_cpu() -> dict[str, Any]:
    """CPU count, model, architecture.

    Uses ``os.cpu_count()`` for the logical count (matches what the
    Python runtime and most schedulers see) and ``/proc/cpuinfo`` for
    the model name. On non-Linux hosts the model falls back to
    ``platform.processor()`` and the source is recorded honestly.
    """
    logical = os.cpu_count()
    model = None
    source = None

    text = _read_text("/proc/cpuinfo")
    if text:
        for line in text.splitlines():
            if line.startswith("model name"):
                _, _, value = line.partition(":")
                model = value.strip() or None
                source = "/proc/cpuinfo"
                break

    if model is None:
        p = platform.processor().strip()
        if p:
            model = p
            source = "platform.processor"

    # Physical core count via lscpu, best-effort.
    physical = None
    physical_source = None
    rc, out, _ = _run(["lscpu", "-J"])
    if rc == 0 and out:
        try:
            payload = json.loads(out)
            entries = {
                e.get("field", "").strip(":").lower(): e.get("data", "")
                for e in payload.get("lscpu", [])
            }
            # lscpu reports cores-per-socket and sockets
            cps = int(entries.get("core(s) per socket", "0") or 0)
            sockets = int(entries.get("socket(s)", "0") or 0)
            if cps and sockets:
                physical = cps * sockets
                physical_source = "lscpu -J"
        except (ValueError, KeyError):
            pass

    return {
        "logical_count":  logical,
        "logical_source": "os.cpu_count" if logical else None,
        "physical_count": physical,
        "physical_source": physical_source,
        "model":          model,
        "model_source":   source,
        "arch":           platform.machine() or None,
        "arch_source":    "platform.machine",
    }


# ── memory ───────────────────────────────────────────────────────────


def probe_memory() -> dict[str, Any]:
    """Physical RAM in bytes."""
    text = _read_text("/proc/meminfo")
    if not text:
        return {"total_bytes": None, "source": None, "reason": "no-/proc/meminfo"}
    total_kb = None
    for line in text.splitlines():
        if line.startswith("MemTotal:"):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                total_kb = int(parts[1])
                break
    if total_kb is None:
        return {"total_bytes": None, "source": "/proc/meminfo", "reason": "no-MemTotal-line"}
    return {
        "total_bytes": total_kb * 1024,
        "total_gib":   round(total_kb / (1024 * 1024), 2),
        "source":      "/proc/meminfo",
    }


# ── GPU ──────────────────────────────────────────────────────────────


def probe_gpu() -> dict[str, Any]:
    """GPU presence, count, name, VRAM.

    Truth comes from ``nvidia-smi``. Absence of the binary is a
    first-class result, not an error: many admitted profiles run on
    CPU-only hosts.
    """
    smi = shutil.which("nvidia-smi")
    if smi is None:
        return {
            "present":  False,
            "count":    0,
            "devices":  [],
            "driver":   None,
            "source":   "shutil.which",
            "reason":   "nvidia-smi-not-on-path",
        }

    rc, out, err = _run([
        smi, "--query-gpu=index,name,memory.total,uuid,driver_version",
        "--format=csv,noheader,nounits",
    ], timeout=10.0)

    if rc != 0:
        return {
            "present":  False,
            "count":    0,
            "devices":  [],
            "driver":   None,
            "source":   "nvidia-smi",
            "reason":   f"nvidia-smi-exit-{rc}",
            "stderr":   err.strip()[:400] or None,
        }

    devices: list[dict[str, Any]] = []
    driver: str | None = None
    for line in out.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 5:
            continue
        idx, name, mem, uuid, drv = parts[:5]
        driver = driver or drv
        try:
            vram_bytes = int(mem) * 1024 * 1024
        except ValueError:
            vram_bytes = None
        devices.append({
            "index": int(idx) if idx.isdigit() else None,
            "name":  name,
            "vram_bytes": vram_bytes,
            "vram_gib":   round(vram_bytes / (1024**3), 2) if vram_bytes else None,
            "uuid":  uuid,
        })

    return {
        "present":  bool(devices),
        "count":    len(devices),
        "devices":  devices,
        "driver":   driver,
        "source":   "nvidia-smi --query-gpu=...",
    }


# ── disk ─────────────────────────────────────────────────────────────


def probe_disk(paths: list[str]) -> list[dict[str, Any]]:
    """Free/total bytes for each requested path.

    Uses ``os.statvfs`` — the one Linux call that reports the
    filesystem the path lives on rather than the containing device.
    """
    records: list[dict[str, Any]] = []
    for p in paths:
        try:
            st = os.statvfs(p)
            total = st.f_frsize * st.f_blocks
            free = st.f_frsize * st.f_bavail
            records.append({
                "path":          p,
                "total_bytes":   total,
                "free_bytes":    free,
                "total_gib":     round(total / (1024**3), 2),
                "free_gib":      round(free / (1024**3), 2),
                "source":        "os.statvfs",
            })
        except (OSError, FileNotFoundError) as exc:
            records.append({
                "path":   p,
                "error":  f"{type(exc).__name__}: {exc}",
                "source": "os.statvfs",
            })
    return records


# ── container runtime ───────────────────────────────────────────────


def probe_container_runtime() -> dict[str, Any]:
    """Best-effort inspection of Apptainer/Singularity, Docker, Podman.

    Records what exists and whether the daemon socket is reachable
    without attempting an actual container run — that would be a
    workflow, not a probe.
    """
    results: dict[str, Any] = {}
    for name in ("apptainer", "singularity", "docker", "podman"):
        path = shutil.which(name)
        if path is None:
            results[name] = {"present": False, "source": "shutil.which"}
            continue
        rc, out, err = _run([path, "--version"])
        version = None
        if rc == 0 and out:
            version = out.strip().splitlines()[0]
        entry: dict[str, Any] = {
            "present":  True,
            "path":     path,
            "version":  version,
            "source":   f"{name} --version",
        }
        if name == "docker":
            rc, out, _ = _run([path, "info", "--format", "{{.ServerVersion}}"])
            entry["daemon_reachable"] = (rc == 0 and out.strip() != "")
            entry["daemon_source"]    = "docker info"
        if name == "apptainer":
            # Only records whether the config file is readable; not a
            # claim that the profile is admitted.
            entry["config_readable"] = os.access("/etc/apptainer/apptainer.conf", os.R_OK)
            entry["config_source"]   = "os.access"
        results[name] = entry
    return results


# ── network reachability ────────────────────────────────────────────


def probe_network(hosts: list[str], port: int = 443, timeout: float = 3.0) -> list[dict[str, Any]]:
    """TCP-reachability check.

    A single TCP-SYN success is sufficient evidence that the host is
    routable; the probe does not open TLS or perform an application
    handshake, so this is a low-cost check that any allowlist decision
    can trust.
    """
    records: list[dict[str, Any]] = []
    for host in hosts:
        t0 = time.monotonic()
        try:
            with socket.create_connection((host, port), timeout=timeout):
                latency_ms = int((time.monotonic() - t0) * 1000)
                records.append({
                    "host":       host,
                    "port":       port,
                    "reachable":  True,
                    "latency_ms": latency_ms,
                    "source":     "socket.create_connection",
                })
        except (socket.gaierror, socket.timeout, OSError) as exc:
            records.append({
                "host":      host,
                "port":      port,
                "reachable": False,
                "error":     f"{type(exc).__name__}: {exc}",
                "source":    "socket.create_connection",
            })
    return records


# ── admission rule ──────────────────────────────────────────────────


# Five predetermined profiles. The order below is the evaluation order:
# the first profile whose predicates hold wins. A host that matches no
# profile is emitted with profile = "unclassified" and a fully typed
# reason — the caller decides whether to refuse or to record the
# unclassified state.
SCENARIO_PROFILES = (
    "cpu_only",
    "workstation",
    "single_gpu",
    "multi_gpu",
    "cluster",
)


def classify(record: dict[str, Any]) -> dict[str, Any]:
    """Return {'profile', 'predicates', 'admission_rule'} from a record.

    Each predicate maps to one measured field in `record`. The rule
    text names the exact predicate that fired; a reviewer can rebuild
    the decision without re-running the probe.
    """
    cpu = record.get("cpu") or {}
    mem = record.get("memory") or {}
    gpu = record.get("gpu") or {}
    net = record.get("network") or []

    n_gpu = int(gpu.get("count") or 0)
    ram_gib = float(mem.get("total_gib") or 0.0)
    logical_cores = int(cpu.get("logical_count") or 0)

    # Slurm / PBS / LSF binaries present ⇒ cluster head-node.
    scheduler_seen = record.get("scheduler", {}).get("present", False)

    predicates = {
        "gpu_count":         n_gpu,
        "ram_gib":           ram_gib,
        "logical_cores":     logical_cores,
        "scheduler_present": scheduler_seen,
    }

    if scheduler_seen and n_gpu >= 1:
        profile = "cluster"
        rule = (
            "batch-scheduler binary on PATH and at least one GPU present "
            "-> cluster; use the scheduler's queue for GPU work"
        )
    elif n_gpu >= 2:
        profile = "multi_gpu"
        rule = "two or more GPUs present -> multi_gpu"
    elif n_gpu == 1:
        profile = "single_gpu"
        rule = "exactly one GPU present -> single_gpu"
    elif n_gpu == 0 and ram_gib >= 64.0 and logical_cores >= 16:
        profile = "workstation"
        rule = (
            "no GPU but the host has at least 64 GiB RAM and 16 logical "
            "cores -> workstation (CPU-heavy curation, MSA, packing, "
            "container build)"
        )
    elif n_gpu == 0:
        profile = "cpu_only"
        rule = (
            "no GPU present -> cpu_only (small CPU stages only; "
            "GPU-bearing stages refuse with profile_unavailable)"
        )
    else:  # pragma: no cover — defensive
        profile = "unclassified"
        rule = "no scenario matched — see predicates"

    return {"profile": profile, "predicates": predicates, "admission_rule": rule}


# ── scheduler ───────────────────────────────────────────────────────


def probe_scheduler() -> dict[str, Any]:
    """Detect a batch scheduler (Slurm, PBS, LSF).

    Presence of the binary on PATH is sufficient — the probe does not
    submit anything and does not require an account.
    """
    for cmd, kind in (("sinfo", "slurm"), ("qstat", "pbs-or-lsf"), ("bhosts", "lsf")):
        if shutil.which(cmd):
            return {"present": True, "kind": kind, "binary": cmd, "source": "shutil.which"}
    return {"present": False, "kind": None, "source": "shutil.which"}


# ── kernel & OS ─────────────────────────────────────────────────────


def probe_kernel() -> dict[str, Any]:
    uname = platform.uname()
    return {
        "system":   uname.system,
        "release":  uname.release,
        "version":  uname.version,
        "machine":  uname.machine,
        "python":   platform.python_version(),
        "source":   "platform.uname",
    }


# ── main ────────────────────────────────────────────────────────────


def build_record(disk_paths: list[str], net_hosts: list[str]) -> dict[str, Any]:
    """Assemble the whole record."""
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.monotonic()
    rec: dict[str, Any] = {
        "schema_id":     SCHEMA_ID,
        "probe_version": PROBE_VERSION,
        "started_utc":   started,
        "hostname":      socket.gethostname(),
        "kernel":        probe_kernel(),
        "cpu":           probe_cpu(),
        "memory":        probe_memory(),
        "gpu":           probe_gpu(),
        "disk":          probe_disk(disk_paths),
        "container_runtime": probe_container_runtime(),
        "network":       probe_network(net_hosts),
        "scheduler":     probe_scheduler(),
    }
    rec["classification"] = classify(rec)
    rec["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
    # A checksum of the canonically serialised record lets a downstream
    # stage reference the exact probe result by digest.
    canonical = json.dumps(rec, sort_keys=True, separators=(",", ":"))
    rec["record_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return rec


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Resource self-identification probe for Omniverso.",
    )
    p.add_argument("--out", type=Path, default=None,
                   help="write the JSON record to this path (default: stdout)")
    p.add_argument("--pretty", action="store_true",
                   help="pretty-print with 2-space indent")
    p.add_argument("--disk-path", action="append", default=[],
                   metavar="PATH",
                   help="filesystem path to inspect (repeatable; default: /)")
    p.add_argument("--net-host", action="append", default=[],
                   metavar="HOST",
                   help="host to test on port 443 (repeatable; "
                        "default: api.crossref.org, api.openalex.org)")
    args = p.parse_args(argv)

    disk_paths = args.disk_path or ["/"]
    # Two anchor hosts on the platform allowlist: Crossref (DOI resolver)
    # and OpenAlex (bibliographic API). Both admit HTTPS on 443.
    net_hosts = args.net_host or ["api.crossref.org", "api.openalex.org"]

    record = build_record(disk_paths, net_hosts)
    payload = json.dumps(
        record,
        indent=2 if args.pretty else None,
        sort_keys=True,
        ensure_ascii=False,
    )
    if args.out is not None:
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        sys.stdout.write(payload + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
