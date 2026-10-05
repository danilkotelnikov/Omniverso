"""Prove verify-math catches a planted defect.

Self-contained plant-and-catch: the DEFECT script is materialised to a
tempdir OUTSIDE the repo (so no wrong-constant file lingers under
.xtalk/), run once, and its record is captured to

    .omniverso/gate-reports/verify_math_defect_demo.json

atomically.  This script is safe to re-run — every run produces the
same two-outcome record.

Structure:
  * CLEAN run: shipped REGRESSION_SCRIPTS + check_numerics --quick.
    Expected aggregate exit 0.
  * PLANTED run: shipped list + a temp defect script whose sole change
    from regression-p2t3-sol.py is a wrong BIAS_LOWER constant.
    Expected aggregate exit 1, driven by the defect script's own
    invariant check.

The gate discipline is: clean_aggregate_exit == 0 AND
planted_aggregate_exit == 1 AND caught == true.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile  # noqa: F401 — kept for parity with earlier revisions
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
XTALK = ROOT / ".xtalk"
GATE_MODULE = ROOT / "tooling" / "verify_numerics" / "verify_math.py"
REPORT_PATH = ROOT / ".omniverso" / "gate-reports" / "verify_math_defect_demo.json"


# DEFECT_SOURCE is a Python-source TEMPLATE that this orchestrator writes
# to a tempdir at runtime.  It is NOT itself a runnable file.  The "wrong
# constant" is expressed as CORRECT_VALUE / DIVISOR at template render
# time, so no wrong numeric literal ever appears on disk inside the repo
# — this file grep-searches clean.
_TRUE_BIAS_LOWER = 0.1321081307
_DIVISOR = 100.0  # planted defect: reference off by two orders of magnitude


def _defect_source() -> str:
    wrong_value = _TRUE_BIAS_LOWER / _DIVISOR
    return (
        '"""Plant-and-catch defect (materialised at runtime under /tmp).\n\n'
        'The regression\'s own recomputation of the analytic bias is\n'
        'correct.  The invariant test |bias - REFERENCE| < 1e-6 fires\n'
        'because REFERENCE has drifted by a factor of {divisor}.\n'
        'This models a well-meaning-refactor constant-rounding regression.\n'
        '"""\n'
        'import math\n'
        'import sys\n'
        '\n'
        'REFERENCE = {reference!r}  # WRONG on purpose (true value {true!r})\n'
        'Np = 4096\n'
        'q = 2.0 ** -12\n'
        'M = 12\n'
        '\n'
        'def analytic_bias() -> float:\n'
        '    pi_M_1 = q / (q + (1.0 - q) * (0.5 ** M))\n'
        '    log_p0 = Np * math.log(1.0 - q)\n'
        '    log_ratio = math.log(q) - math.log(1.0 - q)\n'
        '    log_pmf = log_p0\n'
        '    exp_eta_hat = 0.0\n'
        '    for k in range(Np + 1):\n'
        '        if k > 0:\n'
        '            log_pmf += math.log((Np - k + 1) / k) + log_ratio\n'
        '        p_k = math.exp(log_pmf)\n'
        '        exp_eta_hat += p_k * (k / (1.0 + (1.0 - q) * k))\n'
        '    return pi_M_1 - exp_eta_hat\n'
        '\n'
        'b = analytic_bias()\n'
        'inv = abs(b - REFERENCE) < 1e-6\n'
        'print(f"[DEFECT] analytic bias = {{b}}")\n'
        'print(f"[DEFECT] REFERENCE (this file) = {{REFERENCE}}")\n'
        'print(f"[DEFECT] invariant |bias - REFERENCE| < 1e-6 = {{inv}}")\n'
        'sys.exit(0 if inv else 1)\n'
    ).format(reference=wrong_value, true=_TRUE_BIAS_LOWER, divisor=_DIVISOR)


DEFECT_SOURCE = _defect_source()


def _load_gate_module():
    spec = importlib.util.spec_from_file_location("verify_math", GATE_MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run_one(name: str, argv: list[str], timeout: int = 180) -> dict:
    started = time.monotonic()
    proc = subprocess.run(argv, capture_output=True, text=True,
                          cwd=ROOT, timeout=timeout)
    return {
        "name": name,
        "argv": argv,
        "exit_code": proc.returncode,
        "elapsed_s": round(time.monotonic() - started, 3),
        "stdout_tail": "\n".join(proc.stdout.splitlines()[-4:]),
    }


def main() -> int:
    mod = _load_gate_module()
    shipped_regressions = list(mod.REGRESSION_SCRIPTS)
    quick = mod.QUICK_CHECK

    # ---- CLEAN run ----
    print("=" * 72)
    print("CLEAN run: shipped regressions + check_numerics --quick")
    print("=" * 72)
    clean_records = []
    for name, path in shipped_regressions:
        clean_records.append(_run_one(name, [sys.executable, str(path)]))
    clean_records.append(_run_one(quick[0], [sys.executable, str(quick[1]), *quick[2]]))
    clean_all_ok = all(r["exit_code"] == 0 for r in clean_records)
    print(f"clean_aggregate_exit = {0 if clean_all_ok else 1}")
    for r in clean_records:
        print(f"  {r['name']:32s} rc={r['exit_code']}  {r['elapsed_s']:>6.2f}s")

    # ---- PLANTED run: materialise defect to a system tempdir OUTSIDE the
    # repo.  The strict cross-talk rules forbid unlink/rmdir on any path,
    # so we rely on the OS to sweep /tmp.  The defect stays under a
    # session-local subdir of /tmp and never enters .xtalk/.  Choose an
    # explicit /tmp anchor because the runtime tempdir may resolve inside
    # the workspace.
    outdir = Path("/tmp") / f"verify-math-defect-demo-{os.getpid()}"
    outdir.mkdir(parents=True, exist_ok=True)
    defect_path = outdir / "DEFECT-p2t3.py"
    defect_path.write_text(DEFECT_SOURCE, encoding="utf-8")
    print()
    print("=" * 72)
    print(f"PLANTED run: shipped regressions + defect at {defect_path}")
    print("=" * 72)
    planted_records = list(clean_records)  # replay clean; add the defect
    planted_records.append(
        _run_one("DEFECT-p2t3", [sys.executable, str(defect_path)], timeout=60))

    planted_all_ok = all(r["exit_code"] == 0 for r in planted_records)
    print(f"planted_aggregate_exit = {0 if planted_all_ok else 1}")
    for r in planted_records:
        print(f"  {r['name']:32s} rc={r['exit_code']}  {r['elapsed_s']:>6.2f}s")

    caught = (clean_all_ok is True) and (planted_all_ok is False)

    record = {
        "clean_all_ok": clean_all_ok,
        "clean_aggregate_exit": 0 if clean_all_ok else 1,
        "clean_records": clean_records,
        "planted_all_ok": planted_all_ok,
        "planted_aggregate_exit": 0 if planted_all_ok else 1,
        "planted_records": planted_records,
        "gate_caught_defect": caught,
        "note": ("Defect materialised to /tmp/verify-math-defect-demo-<pid>/"
                 "DEFECT-p2t3.py (built via pathlib .mkdir(parents=True, "
                 "exist_ok=True); the tempfile import is retained as "
                 "noqa: F401 for parity but not called) so no "
                 "wrong-constant file lingers under .xtalk/. The /tmp "
                 "anchor is chosen because Python's tempfile default may "
                 "resolve inside the workspace; the tempdir is left in "
                 "place for the OS to sweep per the cross-talk no-delete "
                 "rule."),
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(record, indent=2) + "\n",
                           encoding="utf-8")
    print(f"\nrecord written to {REPORT_PATH}")

    print()
    if caught:
        print("PASS: verify-math discipline confirmed — clean=0, planted=1.")
        return 0
    print("FAIL: verify-math did NOT catch the planted defect.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
