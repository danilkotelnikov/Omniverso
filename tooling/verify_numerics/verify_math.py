#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Full numerical verification gate for the four proved propositions.

This is the ``make verify-math`` entry point.  It runs

  * code/numerics/verify-p1.py            (P1: JEPA non-collapse + sufficiency)
  * code/numerics/verify-p2.py            (P2: twisted-SMC correctness + bias)
  * code/numerics/verify-p3.py            (P3: entropic unbalanced OT contact)
  * code/numerics/verify-p4.py            (P4: conformal prospective validity)
  * code/numerics/regression-p2t3-sol.py  (Sol Ultra's M=12/N_p=4096 P2T3
                                           counterexample)
  * code/numerics/regression-p2res-systematic.py (systematic resampler NA
                                           failure, N=4, w=(1,1,1,5)/8)
  * code/numerics/regression-p3b-countmeasure.py (P3(b) sign break under
                                           count-measure entropy)
  * code/numerics/regression-comp-selection.py (adaptive-selection
                                           composition failure: 1/N_p vs 1-e^-1)
  * code/numerics/regression-alg01-alg03.py (log of an unbiased estimator;
                                           normaliser increment when
                                           resampling is skipped)
  * tooling/verify_numerics/check_numerics.py --quick  (fast invariants
                                          on P1 and the derived Power and
                                          Leakage predicates)

Each script's process exit code is authoritative.  A non-zero exit from
ANY script fails the gate.  ``verify_math.py`` exits 0 only when every
child returned 0.

The full verify-p*.py scripts each take a few minutes on this workstation
because they average across hundreds of Monte-Carlo replicates; total
elapsed time on the reference machine is about 12 minutes.  The
regression scripts and check_numerics.py --quick are seconds.

Usage:
  python3 tooling/verify_numerics/verify_math.py             # human-readable
  python3 tooling/verify_numerics/verify_math.py --json OUT  # write JSON record
  python3 tooling/verify_numerics/verify_math.py --fast      # skip full verify-p*.py

The --fast mode is for CI plumbing checks (regressions + check_numerics
only) and does NOT satisfy the release gate.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NUMERICS = ROOT / "code" / "numerics"

# Full scripts (each takes minutes)
FULL_SCRIPTS = [
    ("verify-p1", NUMERICS / "verify-p1.py"),
    ("verify-p2", NUMERICS / "verify-p2.py"),
    ("verify-p3", NUMERICS / "verify-p3.py"),
    ("verify-p4", NUMERICS / "verify-p4.py"),
]

# Round-2 regression scripts (each takes seconds)
REGRESSION_SCRIPTS = [
    ("regression-p2t3-sol",         NUMERICS / "regression-p2t3-sol.py"),
    ("regression-p2res-systematic", NUMERICS / "regression-p2res-systematic.py"),
    ("regression-p3b-countmeasure", NUMERICS / "regression-p3b-countmeasure.py"),
    ("regression-comp-selection",   NUMERICS / "regression-comp-selection.py"),
    # Astra review 2026-09-04: log(Z_hat) is not unbiased for log(Z) (ALG-01), and
    # the normaliser increment must carry the previous weights when the adaptive
    # schedule skips resampling (ALG-03). Exact enumeration — the ALG-03 bias is
    # 0.125 on the reference construction, small enough to hide in Monte-Carlo
    # noise, which is how it survived the original verification.
    ("regression-alg01-alg03",      NUMERICS / "regression-alg01-alg03.py"),
]

# Fast invariant check (seconds)
QUICK_CHECK = ("check_numerics-quick",
               ROOT / "tooling" / "verify_numerics" / "check_numerics.py",
               ["--quick"])


def _run(name: str, argv: list[str], timeout: int) -> dict:
    started = time.monotonic()
    try:
        proc = subprocess.run(argv, capture_output=True, text=True,
                              cwd=ROOT, timeout=timeout)
        exit_code = proc.returncode
        stdout, stderr = proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as e:
        exit_code = 124
        stdout = e.stdout.decode("utf-8", "replace") if isinstance(
            e.stdout, (bytes, bytearray)) else (e.stdout or "")
        stderr = ((e.stderr.decode("utf-8", "replace") if isinstance(
            e.stderr, (bytes, bytearray)) else (e.stderr or ""))
            + f"\n[timeout after {timeout}s]")
    elapsed = round(time.monotonic() - started, 3)

    tail = "\n".join((stdout or "").splitlines()[-6:])
    return {
        "name": name,
        "argv": argv,
        "exit_code": exit_code,
        "elapsed_s": elapsed,
        "stdout_tail": tail,
        "stderr_tail": "\n".join((stderr or "").splitlines()[-5:]),
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="verify-math")
    p.add_argument("--json", type=Path,
                   help="write JSON record to this path")
    p.add_argument("--fast", action="store_true",
                   help="skip the full verify-p*.py scripts (CI plumbing only)")
    p.add_argument("--timeout-full", type=int, default=900,
                   help="per-script timeout for full scripts (seconds)")
    p.add_argument("--timeout-regression", type=int, default=180,
                   help="per-script timeout for regression scripts (seconds)")
    args = p.parse_args(argv)

    py = sys.executable

    records = []
    if not args.fast:
        for name, path in FULL_SCRIPTS:
            print(f"[verify-math] running {name} ({path.name})...")
            records.append(_run(name, [py, str(path)], args.timeout_full))
    else:
        print("[verify-math] --fast: skipping FULL_SCRIPTS")

    for name, path in REGRESSION_SCRIPTS:
        print(f"[verify-math] running {name}...")
        records.append(_run(name, [py, str(path)], args.timeout_regression))

    qname, qpath, qargs = QUICK_CHECK
    print(f"[verify-math] running {qname}...")
    records.append(_run(qname, [py, str(qpath), *qargs], args.timeout_regression))

    all_ok = all(r["exit_code"] == 0 for r in records)
    record = {
        "ok": all_ok,
        "fast_mode": args.fast,
        "scripts": records,
    }

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(record, indent=2, ensure_ascii=False,
                                        sort_keys=True) + "\n",
                             encoding="utf-8")

    print()
    print(f"[verify-math] {'PASS' if all_ok else 'FAIL'}")
    print(f"              {len(records)} scripts")
    print("              " + "-" * 60)
    for r in records:
        st = "PASS" if r["exit_code"] == 0 else f"FAIL rc={r['exit_code']}"
        print(f"              {r['name']:32s} {r['elapsed_s']:>7.2f}s  {st}")
        if r["exit_code"] != 0:
            print(f"                stdout tail:")
            for line in r["stdout_tail"].splitlines():
                print(f"                  {line}")
            if r["stderr_tail"]:
                print(f"                stderr tail:")
                for line in r["stderr_tail"].splitlines():
                    print(f"                  {line}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
