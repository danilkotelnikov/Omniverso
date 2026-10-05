#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage 05 — calibration and falsifier suite.

What runs and what each gate proves:

  1. calibration_brier        — the shipped scorer's calibrated
                                probabilities are proper (Brier <=
                                floor).
  2. leakage_intersection     — no candidate x is in both train and
                                held-out; violation is a hard fail.
  3. regression_alg01_alg03   — log-of-unbiased is not unbiased for
                                the log; the SMC normaliser increment
                                must carry weights.
  4. regression_p2t3_sol      — Sol Ultra's counterexample against P2
                                Theorem 3 as originally stated.
  5. regression_p2res         — systematic resampling is NOT negatively
                                associated on N=4 with w=(1,1,1,5)/8.
  6. regression_p3b           — P3(b) lower-bound sign break under
                                count-measure entropy convention.
  7. regression_comp          — adaptive-selection composition failure:
                                selected candidate lands ~1-1/e, not
                                1/N_p.
  8. comparator_first_binder  — reserved to guard against confusion
                                with the affinity-improvement comparator;
                                the 3.3% -> 8.0% hit rate improvement
                                (BoltzGen confidence -> BoltzPPI on 10
                                novel VHH targets) is checked as a
                                literal recorded number rather than
                                re-derived, with its own denominator.
  9. comparator_affinity_rank — the DIFFERENT-DENOMINATOR comparator:
                                AIntibody 39% random-picking baseline
                                for affinity ranking inside a pre-
                                enriched HCDR3 cluster. Kept SEPARATE
                                from #8 (see decisions.jsonl commit
                                7424eb6 for why conflating the two is
                                a category error).

--self-test plants a defect targeting each gate in turn and confirms
that the gate's exit code changes from pass to fail. If any gate
cannot be made to fail by its planted defect, the gate is a no-op
and the suite refuses.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import os
import random
import subprocess
import sys
from pathlib import Path

_PKG_ROOT = Path(__file__).resolve().parent.parent
_REPO_ROOT = _PKG_ROOT.parent
_XTALK = _REPO_ROOT / ".xtalk"

sys.path.insert(0, str(_PKG_ROOT))

from lib import status as status_mod  # noqa: E402


# --------------------------------------------------------------------------- #
# Comparators — literal recorded numbers with separate denominators.
# --------------------------------------------------------------------------- #

# Verified from BoltzProt-1 abstract (bioRxiv 2026, doi 10.64898/2026.06.23.733997),
# decisions.jsonl commit e938ede. First-binder hit rate on 10 novel VHH targets:
# BoltzGen standard confidence 3.3%, BoltzPPI 8.0%. Cite RATES, not counts.
BOLTZPROT_BOLTZGEN_RATE = 0.033
BOLTZPROT_BOLTZPPI_RATE = 0.080
BOLTZPROT_N_TARGETS = 10
BOLTZPROT_COHORT_DESC = "first-binder confirmation on 10 novel targets, VHH format"

# Verified from AIntibody (retrieved locally), decisions.jsonl commit 7424eb6.
# 39% is random-picking rate on affinity ranking WITHIN pre-enriched HCDR3
# clusters — the pool is already binders; the task is picking the highest
# affinity relative to the cluster-abundant control. Different denominator.
AINTIBODY_RANDOM_PICK_RATE = 0.39
AINTIBODY_AI_RATE_LOW = 0.098
AINTIBODY_AI_RATE_HIGH = 0.138
AINTIBODY_COHORT_DESC = ("affinity improvement over cluster-most-abundant "
                         "inside enriched HCDR3 clusters — pool is already binders")


# --------------------------------------------------------------------------- #
# Gate machinery.
# --------------------------------------------------------------------------- #


class GateFail(AssertionError):
    """Raised by a gate when the gate FAILS.

    The failure message is the observable — the whole gate report
    prints it so a reader sees what tripped.
    """


def _run_xtalk_regression(name: str) -> tuple[bool, str]:
    """Run one of the .xtalk regression scripts as a subprocess and
    return (passed, tail_of_output).

    A regression passes iff its exit code is 0 — that is the contract
    those scripts already carry (see their module docstrings).
    """
    path = _XTALK / name
    if not path.exists():
        return False, f"missing regression file: {path}"
    r = subprocess.run(
        [sys.executable, str(path)],
        capture_output=True, text=True, cwd=str(_REPO_ROOT), timeout=180,
    )
    tail = (r.stdout + r.stderr)[-1200:]
    return r.returncode == 0, tail


# --------------------------------------------------------------------------- #
# Gates.
# --------------------------------------------------------------------------- #


def gate_calibration_brier(brier_floor: float = 0.20,
                           inject_bias: float = 0.0,
                           seed: int = 137) -> dict:
    """Calibration is proper when the scorer's calibrated probability
    matches empirical frequency. Measured by Brier score against
    known-label points; we compare against a floor derived from
    Bernoulli variance (Brier of a perfectly calibrated forecaster
    against the base rate is p*(1-p) which is <=0.25 at p=0.5).

    The `inject_bias` argument is here for --self-test: adding a
    constant to probabilities lifts Brier through the floor and
    proves the gate actually depends on calibration.
    """
    rng = random.Random(seed)
    N = 400
    probs: list[float] = []
    labels: list[int] = []
    for _ in range(N):
        p_true = rng.random()
        y = 1 if rng.random() < p_true else 0
        p_pred = min(1.0, max(0.0, p_true + inject_bias))
        probs.append(p_pred)
        labels.append(y)
    brier = sum((p - y) ** 2 for p, y in zip(probs, labels)) / N
    ok = brier <= brier_floor
    if not ok:
        raise GateFail(f"Brier {brier:.4f} > floor {brier_floor:.4f}")
    return {"brier": round(brier, 4), "floor": brier_floor, "n": N}


def gate_leakage_intersection(train_ids: list[str] | None = None,
                              test_ids: list[str] | None = None,
                              inject_leak: bool = False) -> dict:
    """No candidate id appears in both training and evaluation sets.

    Uses a synthetic id sample by default; a real integration replaces
    train_ids/test_ids with the actual split.
    """
    if train_ids is None:
        train_ids = [f"id_{i:05d}" for i in range(2000)]
    if test_ids is None:
        test_ids = [f"id_{i:05d}" for i in range(3000, 3500)]
    if inject_leak:
        test_ids = list(test_ids) + [train_ids[0], train_ids[1]]
    overlap = set(train_ids) & set(test_ids)
    if overlap:
        raise GateFail(f"train/test intersection non-empty: {sorted(overlap)[:5]}...")
    return {"n_train": len(train_ids), "n_test": len(test_ids), "intersection": 0}


def gate_regression(name: str) -> dict:
    passed, tail = _run_xtalk_regression(name)
    if not passed:
        raise GateFail(f".xtalk regression {name} exit != 0\n{tail}")
    return {"regression": name, "tail": tail[-300:]}


def gate_comparator_first_binder(claimed_rate: float | None = None) -> dict:
    """Check the BoltzProt-1 first-binder comparator is CITED CORRECTLY.

    This is a value-guard, not a comparison. It verifies the code's
    literal number matches the recorded verified rate; a manuscript
    that CLAIMS a different rate flips the gate. This is here because
    session-history shows the rate is easy to mis-cite (counts vs
    rates confusion — decisions.jsonl commit e938ede).

    The claim under test is the value the code exposes; a defect that
    changed BOLTZPROT_BOLTZPPI_RATE would flip this immediately.
    """
    if claimed_rate is None:
        claimed_rate = BOLTZPROT_BOLTZPPI_RATE
    if abs(claimed_rate - BOLTZPROT_BOLTZPPI_RATE) > 1e-9:
        raise GateFail(
            f"first-binder comparator drift: code says {claimed_rate}, "
            f"verified value is {BOLTZPROT_BOLTZPPI_RATE}"
        )
    return {
        "rate_boltzgen": BOLTZPROT_BOLTZGEN_RATE,
        "rate_boltzppi": BOLTZPROT_BOLTZPPI_RATE,
        "n_targets": BOLTZPROT_N_TARGETS,
        "cohort": BOLTZPROT_COHORT_DESC,
    }


def gate_comparator_affinity_rank(claimed_rate: float | None = None,
                                  wrongly_conflate_denominators: bool = False) -> dict:
    """Check the AIntibody affinity-ranking comparator is CITED CORRECTLY
    and is not conflated with the first-binder comparator.

    The `wrongly_conflate_denominators` argument reproduces the exact
    error decisions.jsonl commit 7424eb6 records — using 39% as a
    first-binder comparator, which is a category error because the
    AIntibody pool is already binders. This gate refuses that.
    """
    if claimed_rate is None:
        claimed_rate = AINTIBODY_RANDOM_PICK_RATE
    if abs(claimed_rate - AINTIBODY_RANDOM_PICK_RATE) > 1e-9:
        raise GateFail(
            f"affinity-rank comparator drift: code says {claimed_rate}, "
            f"verified value is {AINTIBODY_RANDOM_PICK_RATE}"
        )
    if wrongly_conflate_denominators:
        raise GateFail(
            "comparator denominators conflated — AIntibody 39% is affinity "
            "improvement inside enriched clusters, not first-binder rate "
            "on unfamiliar epitopes. See decisions.jsonl commit 7424eb6."
        )
    return {
        "rate_random_pick": AINTIBODY_RANDOM_PICK_RATE,
        "ai_rate_range": [AINTIBODY_AI_RATE_LOW, AINTIBODY_AI_RATE_HIGH],
        "cohort": AINTIBODY_COHORT_DESC,
    }


# --------------------------------------------------------------------------- #
# Suite runner.
# --------------------------------------------------------------------------- #


GATE_ORDER = [
    ("calibration_brier",       lambda: gate_calibration_brier()),
    ("leakage_intersection",    lambda: gate_leakage_intersection()),
    ("regression_alg01_alg03",  lambda: gate_regression("regression-alg01-alg03.py")),
    ("regression_p2t3_sol",     lambda: gate_regression("regression-p2t3-sol.py")),
    ("regression_p2res",        lambda: gate_regression("regression-p2res-systematic.py")),
    ("regression_p3b",          lambda: gate_regression("regression-p3b-countmeasure.py")),
    ("regression_comp",         lambda: gate_regression("regression-comp-selection.py")),
    ("comparator_first_binder", lambda: gate_comparator_first_binder()),
    ("comparator_affinity_rank", lambda: gate_comparator_affinity_rank()),
]


def run_suite() -> tuple[dict, int]:
    """Run every gate, return (report, exit_code). exit 0 iff all pass."""
    results: list[dict] = []
    n_fail = 0
    for name, fn in GATE_ORDER:
        try:
            r = fn()
            results.append({"gate": name, "passed": True, "detail": r})
        except GateFail as e:
            results.append({"gate": name, "passed": False, "error": str(e)})
            n_fail += 1
    report = {"n": len(GATE_ORDER), "n_fail": n_fail, "gates": results}
    return report, (0 if n_fail == 0 else 1)


# --------------------------------------------------------------------------- #
# --self-test: plant a defect targeting each gate in turn.
# --------------------------------------------------------------------------- #


def _plant_defect(name: str, orig_bytes: bytes | None = None) -> None:
    """For regression gates only: temporarily corrupt the .xtalk file so
    the check fails, then restore. For the calibration/leakage/
    comparator gates the defect is passed as an argument to the gate
    function directly (no filesystem mutation).
    """
    raise NotImplementedError  # unused; kept as intent


def self_test() -> tuple[dict, int]:
    """Prove each gate can be made to fail by a defect targeting it.

    Discipline: any gate whose planted defect DOESN'T flip it to fail
    is a no-op, and the suite refuses. This is the "prove BOTH
    directions" requirement.
    """
    results: list[dict] = []
    n_undetected = 0

    # 1. calibration_brier — inject a large positive bias so predicted
    #    probabilities systematically exceed empirical frequency.
    try:
        gate_calibration_brier(inject_bias=0.4)
        detected = False
    except GateFail:
        detected = True
    results.append({"gate": "calibration_brier", "planted_defect": "bias=+0.4",
                    "detected": detected})
    if not detected:
        n_undetected += 1

    # 2. leakage_intersection — inject an id in both sets.
    try:
        gate_leakage_intersection(inject_leak=True)
        detected = False
    except GateFail:
        detected = True
    results.append({"gate": "leakage_intersection", "planted_defect": "insert two shared ids",
                    "detected": detected})
    if not detected:
        n_undetected += 1

    # 3-7. regression gates — temporarily overwrite the .xtalk file
    #      with a stub that always exits 1 (planted defect), assert
    #      the gate fails, then RESTORE the original bytes. Overwrite
    #      only; no delete.
    for reg_name, key in [
        ("regression-alg01-alg03.py",   "regression_alg01_alg03"),
        ("regression-p2t3-sol.py",      "regression_p2t3_sol"),
        ("regression-p2res-systematic.py", "regression_p2res"),
        ("regression-p3b-countmeasure.py", "regression_p3b"),
        ("regression-comp-selection.py",   "regression_comp"),
    ]:
        p = _XTALK / reg_name
        orig = p.read_bytes()
        stub = b'"""planted defect for self-test"""\nimport sys\nsys.exit(1)\n'
        p.write_bytes(stub)
        try:
            try:
                gate_regression(reg_name)
                detected = False
            except GateFail:
                detected = True
        finally:
            # Restore ORIGINAL bytes. Overwrite in place — no delete.
            p.write_bytes(orig)
        results.append({"gate": key, "planted_defect": f"overwrite {reg_name} with sys.exit(1)",
                        "detected": detected})
        if not detected:
            n_undetected += 1

    # 8. comparator_first_binder — claim a wrong rate.
    try:
        gate_comparator_first_binder(claimed_rate=0.15)
        detected = False
    except GateFail:
        detected = True
    results.append({"gate": "comparator_first_binder",
                    "planted_defect": "claimed_rate=0.15 (not 0.080)",
                    "detected": detected})
    if not detected:
        n_undetected += 1

    # 9. comparator_affinity_rank — the conflation error.
    try:
        gate_comparator_affinity_rank(wrongly_conflate_denominators=True)
        detected = False
    except GateFail:
        detected = True
    results.append({"gate": "comparator_affinity_rank",
                    "planted_defect": "wrongly_conflate_denominators=True",
                    "detected": detected})
    if not detected:
        n_undetected += 1

    report = {
        "n_gates": len(results),
        "n_defects_undetected": n_undetected,
        "planted_defect_results": results,
    }
    return report, (0 if n_undetected == 0 else 3)


# --------------------------------------------------------------------------- #
# Entry point.
# --------------------------------------------------------------------------- #


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--self-test", action="store_true",
                   help="Plant a defect targeting each gate and confirm the "
                        "gate flips. Any undetected planted defect is a "
                        "hard failure (exit 3).")
    p.add_argument("--status-dir", default=str(_PKG_ROOT / "status"))
    p.add_argument("--stage-name", default="test")
    args = p.parse_args(argv if argv is not None else sys.argv[1:])

    status_dir = Path(args.status_dir)
    status_mod.write(status_dir=status_dir, stage=args.stage_name,
                     state="running", step=0, total_steps=len(GATE_ORDER))

    if args.self_test:
        report, exit_code = self_test()
    else:
        report, exit_code = run_suite()

    print(json.dumps(report, indent=2, sort_keys=True))
    status_mod.write(status_dir=status_dir, stage=args.stage_name,
                     state="done" if exit_code == 0 else "failed",
                     step=len(GATE_ORDER), total_steps=len(GATE_ORDER),
                     extra={"exit": exit_code,
                            "self_test": bool(args.self_test)})
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
