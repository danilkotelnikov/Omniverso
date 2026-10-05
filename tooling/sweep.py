#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run every Omniverso release gate and record the sweep.

This is what ``make sweep`` calls. Each gate is invoked as a subprocess so
that a crash in one does not mask the rest; each gate's exit code, wall
time, and short summary are captured. The final record is written to
``.omniverso/RELEASE-SWEEP.json`` and mirrored to stdout as a table.

Exit code: 0 if every closable gate returned 0 and no gate previously
recorded as PASS in the release-verification record regressed to a
non-zero exit; 1 otherwise. Open gates (container-build, telegram
delivery, Claude Code hook install, GPU replay) are marked OPEN and
never fail the sweep.
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REPORTS = REPO / ".omniverso" / "gate-reports"
SWEEP_PATH = REPO / ".omniverso" / "RELEASE-SWEEP.json"
RELEASE_VERIFICATION = REPO / ".omniverso" / "RELEASE-VERIFICATION.json"

PY = sys.executable
HOST_PY = sys.executable
PROSE = str(REPO / "tooling" / "prose" / "prose_guard.py")

# Every authored markdown file under the 15 v11 sections.
SECTIONS = (
    "Architecture", "Benchmarking", "Biological analysis",
    "Data curation & availability", "Data pre- and postprocessing",
    "Engine", "Error management", "File system", "Formatting",
    "Guidelines", "Hardware", "SaaS", "TUI", "Technical stack", "Workflow",
)


def _prose_files() -> list[str]:
    root = REPO / "documentation"
    files: list[Path] = []
    for s in SECTIONS:
        files.extend(sorted((root / s).rglob("*.md")))
    return [str(p) for p in files]


def _run(name: str, argv: list[str], report_path: Path) -> dict:
    """Invoke one gate. Returns a record for the sweep."""
    started = time.monotonic()
    try:
        proc = subprocess.run(argv, capture_output=True, text=True,
                              cwd=REPO, timeout=600)
        exit_code = proc.returncode
        stdout, stderr = proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as e:
        exit_code = 124
        stdout = e.stdout or ""
        stderr = (e.stderr or "") + "\n[timeout after 600s]"
    except FileNotFoundError as e:
        exit_code = 127
        stdout = ""
        stderr = f"executable not found: {e}"
    elapsed = round(time.monotonic() - started, 3)

    # Write stdout to the per-gate report path when the gate is a JSON
    # producer; keep the tail otherwise.
    if stdout:
        try:
            report_path.write_text(stdout, encoding="utf-8")
        except OSError as e:
            stderr = f"{stderr}\n[report-write-failed: {e}]"

    tail = "\n".join(stdout.splitlines()[-5:])
    return {
        "name": name,
        "argv": argv,
        "exit_code": exit_code,
        "elapsed_s": elapsed,
        "report_path": str(report_path.relative_to(REPO)) if stdout else None,
        "stdout_tail": tail,
        "stderr_tail": "\n".join((stderr or "").splitlines()[-5:]),
    }


def sweep(strict: bool = False) -> dict:
    REPORTS.mkdir(parents=True, exist_ok=True)

    # Closable gates.
    gates = [
        _run("verify-links",
             [PY, str(REPO / "tooling/links/check_links.py"),
              "--vault", str(REPO / "documentation"), "--json"],
             REPORTS / "links.json"),
        _run("verify-digests",
             [PY, str(REPO / "tooling/links/check_digests.py"),
              "--vault", str(REPO / "documentation"), "--json"],
             REPORTS / "digests.json"),
        _run("verify-citations",
             [PY, str(REPO / "tooling/citations/verify.py"),
              "--all", "--out", str(REPORTS / "citations.json")],
             REPORTS / "citations_stdout.txt"),
        _run("verify-prose",
             [HOST_PY, PROSE, "--min-severity", "error", "--json",
              "--repo-root", str(REPO), *_prose_files()],
             REPORTS / "prose.json"),
        _run("verify-extraction",
             [PY, str(REPO / "tooling/extract/inventory_105.py"), "--verify"],
             REPORTS / "extraction.json"),
        _run("verify-conservation",
             [PY, str(REPO / "tooling/conservation/check_conservation.py"),
              "--json", "--out", str(REPORTS / "conservation.json")],
             REPORTS / "conservation_stdout.txt"),
        _run("verify-numerics",
             [PY, str(REPO / "tooling/verify_numerics/check_numerics.py"),
              "--json", str(REPORTS / "numerics.json")],
             REPORTS / "numerics_stdout.txt"),
    ]
    # Diagnostic + open gates.
    diagnostics = [
        _run("probe-hardware",
             [PY, str(REPO / "tooling/hardware/probe.py"), "--pretty",
              "--out", str(REPORTS / "hardware.json")],
             REPORTS / "hardware_stdout.txt"),
        _run("notify-selftest-bus",
             [PY, str(REPO / "tooling/notify/selftest.py"), "--bus-only"],
             REPORTS / "notify_bus.json"),
        _run("notify-selftest-dry-run",
             [PY, str(REPO / "tooling/notify/selftest.py"), "--dry-run"],
             REPORTS / "notify_dryrun.txt"),
        _run("container-validate-specs",
             [PY, str(REPO / "tooling/container/validate_specs.py"), "--json"],
             REPORTS / "container_static.json"),
    ]

    # Load the release-verification baseline so we can flag regressions.
    baseline_status: dict[str, str] = {}
    try:
        rv = json.loads(RELEASE_VERIFICATION.read_text(encoding="utf-8"))
        for gname, gval in (rv.get("gates") or {}).items():
            if isinstance(gval, dict) and "status" in gval:
                baseline_status[gname] = gval["status"]
    except (OSError, ValueError):
        baseline_status = {}

    # Compare current exit codes with the release baseline. Only the
    # closable gates carry a regression comparison; diagnostic and open
    # gates are informational.
    regressions: list[str] = []
    closable_names = {g["name"] for g in gates}
    for g in gates:
        # verify-links   ↔ links; verify-digests ↔ digests; etc.
        base_key = g["name"].replace("verify-", "")
        base = baseline_status.get(base_key, "")
        was_pass = "PASS" in (base or "").upper() or "OK" in (base or "").upper()
        if was_pass and g["exit_code"] != 0:
            regressions.append(g["name"])

    all_closable_pass = all(g["exit_code"] == 0 for g in gates)

    open_gates = [
        {
            "gate": "container-build",
            "reason": ("docker.sock permission denied and "
                       "/etc/apptainer/apptainer.conf absent inside the "
                       "sandbox; both need host root."),
            "closure_command": "sudo bash tooling/container/build_on_host.sh",
            "closure_expected": "one .sif image and one docker image tag.",
        },
        {
            "gate": "telegram-delivery",
            "reason": ("api.telegram.org is on the platform's built-in "
                       "exfiltration denylist and is unreachable under any "
                       "network grant."),
            "closure_command": ("export TELEGRAM_BOT_TOKEN=... "
                                "TELEGRAM_CHAT_ID=... && "
                                "python3 tooling/notify/selftest.py --live"),
            "closure_expected": "one message delivered to the configured chat.",
        },
        {
            "gate": "claude-code-hook-wiring",
            "reason": ("~/.claude is not mounted inside the sandbox; the "
                       "installer must run on the host."),
            "closure_command": ("python3 /home/user2/.writing-guard/bin/"
                                "install.py --only claude"),
            "closure_expected": ("~/.claude/settings.json references every "
                                 "writing-guard hook and prose_guard reports "
                                 "'engine=wordlist'."),
        },
        {
            "gate": "R3-replay",
            "reason": ("no GPU is attached to this workstation; a "
                       "clean-environment replay of GPU-bound stages needs "
                       "a NVIDIA host."),
            "closure_command": ("apptainer exec --nv omniverso-docs.sif "
                                "python3 tooling/hardware/probe.py --pretty "
                                "and rerun each GPU-bound stage."),
            "closure_expected": ("probe classifies the host as 'gpu-train' "
                                 "or 'gpu-infer' and every stage's "
                                 "run-card.json digest matches the release "
                                 "baseline."),
        },
    ]

    record = {
        "record_id": "OMNI-V12-RELEASE-SWEEP-001",
        "ts": datetime.datetime.now(datetime.timezone.utc)
                       .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "actor": "tooling/sweep.py",
        "closable_gates": gates,
        "diagnostics": diagnostics,
        "closable_all_pass": all_closable_pass,
        "regressed_vs_release_verification": regressions,
        "open_gates": open_gates,
        "sandbox_note": (
            "Every OPEN gate is open because it cannot be verified inside "
            "this sandbox, not because it was skipped. See HOST-ACTIONS.md."),
        "baseline_from": str(RELEASE_VERIFICATION.relative_to(REPO)),
    }
    return record


def _print_table(record: dict, out=sys.stdout) -> None:
    print(f"Omniverso release sweep @ {record['ts']}", file=out)
    print("-" * 72, file=out)
    print(f"{'gate':<28}{'exit':>6}{'elapsed_s':>12}  status", file=out)
    for g in record["closable_gates"]:
        st = "PASS" if g["exit_code"] == 0 else f"FAIL rc={g['exit_code']}"
        print(f"  {g['name']:<26}{g['exit_code']:>6}{g['elapsed_s']:>12}  {st}",
              file=out)
    for g in record["diagnostics"]:
        st = "PASS" if g["exit_code"] == 0 else f"FAIL rc={g['exit_code']}"
        print(f"  {g['name']:<26}{g['exit_code']:>6}{g['elapsed_s']:>12}  {st}",
              file=out)
    print("-" * 72, file=out)
    if record["regressed_vs_release_verification"]:
        print("REGRESSED vs release-verification:", file=out)
        for name in record["regressed_vs_release_verification"]:
            print(f"  {name}", file=out)
    else:
        print("no regressions vs release-verification", file=out)
    print(f"open gates (unchanged): {len(record['open_gates'])}", file=out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sweep")
    p.add_argument("--out", type=Path, default=SWEEP_PATH,
                   help="path to write the sweep record")
    p.add_argument("--json", action="store_true",
                   help="emit JSON to stdout instead of a table")
    args = p.parse_args(argv)

    record = sweep()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=2, ensure_ascii=False,
                                   sort_keys=True) + "\n",
                        encoding="utf-8")

    if args.json:
        json.dump(record, sys.stdout, indent=2, ensure_ascii=False,
                  sort_keys=True)
        sys.stdout.write("\n")
    else:
        _print_table(record)

    if record["regressed_vs_release_verification"]:
        return 1
    return 0 if record["closable_all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
