#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Numerical falsifiability gate for the four proved propositions.

The four proofs in `code/numerics/proof-p{1,2,3,4}.md` compile every
quantitative claim in the mathematical documentation. The proofs also ship
their executable verification (`code/numerics/verify-p*.py`); running each of those
scripts end-to-end takes minutes because they average over hundreds of
Monte-Carlo replicates. This gate is the fast invariant check: it runs
short deterministic re-derivations for every load-bearing inequality, plus
a validity check against the on-disk `verify-p*.json` records that the full
scripts produced. Any bound that breaks under changed parameters fails a
gate rather than sitting stale in prose.

Exit codes:
  0  every checked invariant holds
  1  a numerical invariant failed; report names the offender
  2  cannot proceed (a fixture is missing or numpy is not installed)

Usage:
  python3 tooling/verify_numerics/check_numerics.py                       # human
  python3 tooling/verify_numerics/check_numerics.py --json OUT.json       # JSON
  python3 tooling/verify_numerics/check_numerics.py --quick               # no fixture checks
"""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NUMERICS = ROOT / "code" / "numerics"

try:
    import numpy as np
except ImportError as exc:
    print(f"check_numerics: numpy is required ({exc})", file=sys.stderr)
    sys.exit(2)


# ---------------------------------------------------------------------------
# P1(a)* — corrected non-collapse bound
# ---------------------------------------------------------------------------

def p1a_bound(tau: float, eta: float, kappa: float, d: int, delta: float) -> float:
    """The bound (tau - d*eta)_+^2 - delta - sqrt((d-1)*kappa)."""
    return max(0.0, tau - d * eta) ** 2 - delta - math.sqrt((d - 1) * kappa)


def check_p1a() -> dict:
    findings = []

    # (a) diagonal-adversary tightness at kappa=0
    tau, eta, d, delta = 1.0, 1e-3, 256, 1e-4
    diag = np.full(d, tau ** 2)
    diag[0] = max(0.0, tau - d * eta) ** 2
    lam_min = float(np.linalg.eigvalsh(np.diag(diag)).min())
    bound = p1a_bound(tau, eta, 0.0, d, delta)
    findings.append({
        "check": "P1(a)*.diag-tightness",
        "lam_min": lam_min,
        "bound": bound,
        "ok": bound - 1e-8 <= lam_min,
    })

    # (b) Sol's counterexample: bound must be <=0, chair's old form >0
    tau, d, eta, delta, kappa = 3.0, 2, 2.99, 1e-4, 0.0
    lam_true = 0.0
    b_new = p1a_bound(tau, eta, kappa, d, delta)
    b_old = (tau - math.sqrt(d * eta)) ** 2 - delta - math.sqrt(d * (d - 1) * kappa)
    findings.append({
        "check": "P1(a)*.sol-counterexample",
        "true_lam_min": lam_true,
        "corrected_bound": b_new,
        "chair_old_form": b_old,
        "ok": (b_new <= lam_true + 1e-9) and (b_old > 0),
    })

    # (c) informational sweep at Omniverso-realistic (d,B,eta,kappa)
    for eta, kappa in [(1e-4, 1e-5), (1e-3, 1e-5), (1e-4, 1e-3)]:
        b = p1a_bound(1.0, eta, kappa, 256, 1e-4)
        findings.append({
            "check": f"P1(a)*.sweep(eta={eta},kappa={kappa},d=256)",
            "bound": b,
            "positive": b > 0,
            "ok": True,
        })

    return {"prop": "P1(a)*", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# P1(b)* — bounded-loss excess-risk bound
# ---------------------------------------------------------------------------

def _kl_bern(a: float, b: float) -> float:
    """KL(Bern(a) || Bern(b)) in nats. Handles boundary cases."""
    def term(x, y):
        if x == 0.0:
            return 0.0
        if y == 0.0:
            return float('inf')
        return x * math.log(x / y)
    return term(a, b) + term(1 - a, 1 - b)


def check_p1b() -> dict:
    findings = []

    def excess_and_cmi(p: float, q: float) -> tuple[float, float]:
        # X ~ Unif({0,1}); h = X w.p. 1-p else 1-X; Y = X w.p. 1-q else 1-X
        P_hX = np.array([[1 - p, p], [p, 1 - p]])       # rows h, cols X
        P_X = np.array([0.5, 0.5])
        P_h = P_hX.T @ P_X
        P_XgH = (P_hX * P_X).T / P_h[:, None]           # rows h, cols x
        P_Y1_gX = np.array([q, 1 - q])                  # P(Y=1|X)
        P_Y1_gH = P_XgH @ P_Y1_gX                       # rows h
        # I(X;Y|h)
        I = 0.0
        for hi in range(2):
            for xi in range(2):
                pyx = P_Y1_gX[xi]
                pyh = P_Y1_gH[hi]
                if 0 < pyx < 1 and 0 < pyh < 1:
                    I += P_h[hi] * P_XgH[hi, xi] * _kl_bern(pyx, pyh)
        # 0-1 excess risk
        R_f = min(q, 1 - q)
        g_pred = (P_Y1_gH > 0.5).astype(int)
        R_g = 0.0
        for hi in range(2):
            p1 = P_Y1_gH[hi]
            R_g += P_h[hi] * (1 - p1 if g_pred[hi] == 1 else p1)
        return R_g - R_f, I

    for p, q in [(0.1, 0.1), (0.15, 0.2), (0.05, 0.3), (0.2, 0.4)]:
        excess, I = excess_and_cmi(p, q)
        bound = math.sqrt(2 * I)  # M=1 for 0-1 loss
        findings.append({
            "check": f"P1(b)*.discrete(p={p},q={q})",
            "excess": excess,
            "I_nats": I,
            "bound_M1": bound,
            "ok": excess <= bound + 1e-9,
        })

    return {"prop": "P1(b)*", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# P2 — unbiasedness of the unnormalised estimator; sharpness of (H5)
# ---------------------------------------------------------------------------

def check_p2() -> dict:
    findings = []
    p = NUMERICS / "verify-p2.json"
    if not p.is_file():
        return {"prop": "P2", "ok": False, "findings": [
            {"check": "P2.fixture-present", "ok": False, "note": str(p)}
        ]}
    d = json.loads(p.read_text(encoding="utf-8"))

    # Multinomial rows: E[Z_hat] near 2/3 (Theorem 1)
    for row in d.get("D_counterexample", {}).get("multinomial", []):
        Np = row["N_p"]
        findings.append({
            "check": f"P2.T1.multinomial(Np={Np})",
            "E_Z_hat": row["E_Z_hat"],
            "abs_bias_Z": abs(row["bias_Z"]),
            "ok": abs(row["bias_Z"]) < 0.01,
        })

    # Collapse rows: bias_Z still ~0 (Theorem 1) but bias_eta ~ 1/4 flat (Theorem 4)
    for row in d.get("D_counterexample", {}).get("collapse", []):
        Np = row["N_p"]
        findings.append({
            "check": f"P2.T1.collapse-Z-still-unbiased(Np={Np})",
            "E_Z_hat": row["E_Z_hat"],
            "ok": abs(row["bias_Z"]) < 0.01,
        })
        findings.append({
            "check": f"P2.T4.collapse-eta-bias~1/4(Np={Np})",
            "abs_bias_eta": row["abs_bias_eta"],
            "ok": 0.22 < row["abs_bias_eta"] < 0.28,
        })

    return {"prop": "P2", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# P3(a),(b),(c)
# ---------------------------------------------------------------------------

def check_p3() -> dict:
    findings = []
    p = NUMERICS / "verify-p3.json"
    if not p.is_file():
        return {"prop": "P3", "ok": False, "findings": [
            {"check": "P3.fixture-present", "ok": False, "note": str(p)}
        ]}
    d = json.loads(p.read_text(encoding="utf-8"))

    max_diff = d["p3a_uniqueness_max_abs_plan_diff_across_random_inits"]
    findings.append({
        "check": "P3(a).sinkhorn-uniqueness",
        "max_plan_diff": max_diff,
        "ok": max_diff < 1e-10,
    })

    for row in d["p3b_gap_sweep"]:
        gap = row["gap"]
        bound = row["bound_eps_H0"]
        findings.append({
            "check": f"P3(b).gap-sandwich(eps={row['eps']})",
            "gap": gap,
            "eps_H0": bound,
            "ok": (-1e-9 <= gap <= bound + 1e-6),
        })

    findings.append({
        "check": "P3(c).universal-L1-refuted",
        "diverges": bool(d["p3c_universal_bound_diverges"]),
        "ok": bool(d["p3c_universal_bound_diverges"]),
    })

    return {"prop": "P3", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# P4 — conformal risk control
# ---------------------------------------------------------------------------

def check_p4() -> dict:
    findings = []
    p = NUMERICS / "verify-p4.json"
    if not p.is_file():
        return {"prop": "P4", "ok": False, "findings": [
            {"check": "P4.fixture-present", "ok": False, "note": str(p)}
        ]}
    d = json.loads(p.read_text(encoding="utf-8"))

    ex = d["exchangeable"]
    alpha = ex.get("alpha", 0.10)
    findings.append({
        "check": "P4(a).exact-realised<=alpha+MC",
        "realised": ex["exact_mean_realised_risk"],
        "alpha": alpha,
        "ok": ex["exact_mean_realised_risk"] <= alpha + 0.01,
    })

    B_L = 1.0
    for row in d["covariate_shift"]:
        W = row.get("w_inf", row.get("W_inf", row.get("W", float("inf"))))
        realised = row.get("naive_mean_realised_risk",
                           row.get("naive_realised_mean"))
        bound = min(W * alpha, B_L)
        findings.append({
            "check": f"P4(b).joint-shift(W={W:.3g})",
            "W": W,
            "naive_realised": realised,
            "bound": bound,
            "ok": realised <= bound + 0.02,
        })

    return {"prop": "P4", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# Power table (Benchmarking/03)
# ---------------------------------------------------------------------------

def _binom_cdf(n: int, k: int, p: float) -> float:
    """P(X <= k) for X ~ Binom(n, p), computed in log space to avoid overflow.

    Uses recurrence P(X=i+1)/P(X=i) = (n-i)/(i+1) * p/(1-p) starting from
    P(X=0) = (1-p)^n, kept in log-space then exponentiated per term.
    """
    if p <= 0.0:
        return 1.0 if k >= 0 else 0.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    log1mp = math.log(1 - p)
    log_ratio = math.log(p) - log1mp
    log_pmf = n * log1mp  # log P(X=0)
    cdf = math.exp(log_pmf)
    for i in range(k):
        log_pmf += math.log((n - i) / (i + 1)) + log_ratio
        cdf += math.exp(log_pmf)
    return cdf


def check_power_table() -> dict:
    findings = []
    p0, alpha, target_power = 0.80, 0.05, 0.80

    def mde(n: int) -> tuple[int, float]:
        k = -1
        for kk in range(n + 1):
            if _binom_cdf(n, kk, p0) <= alpha:
                k = kk
            else:
                break
        if k < 0:
            return -1, p0
        lo, hi = 0.0, p0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _binom_cdf(n, k, mid) >= target_power:
                lo = mid
            else:
                hi = mid
        return k, lo

    expected = {200: 0.7258, 300: 0.740, 1000: 0.765, 2400: 0.775}
    for n, target in expected.items():
        k, p1 = mde(n)
        findings.append({
            "check": f"Power.MDE(n={n})",
            "k_critical": k,
            "mde_p1": round(p1, 4),
            "documented": target,
            "ok": abs(p1 - target) < 0.01,
        })

    return {"prop": "Power", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# Leakage predicate (Data curation §5.4)
# ---------------------------------------------------------------------------

def check_leakage_predicate() -> dict:
    findings = []
    A1, A2, A3, A4 = 0.40, 0.50, 0.30, 0.80

    def predicate(pairs):
        C1 = all(pair.get("test_date_after_cutoff", True) for pair in pairs)
        C2 = (all(pair.get("seq_identity", 0) < A1 for pair in pairs)
              and all(pair.get("cdrh3_identity", 0) < A4 for pair in pairs))
        C3 = all(pair.get("tm_score", 0) < A2 for pair in pairs)
        C4 = all(pair.get("epitope_jaccard", 0) < A3 for pair in pairs)
        return {"C1": C1, "C2": C2, "C3": C3, "C4": C4,
                "passes": C1 and C2 and C3 and C4}

    clean = [{"seq_identity": 0.15, "cdrh3_identity": 0.30, "tm_score": 0.20,
              "epitope_jaccard": 0.05, "test_date_after_cutoff": True}
             for _ in range(20)]
    v_clean = predicate(clean)
    findings.append({"check": "Leakage.clean-split-passes",
                     "verdict": v_clean, "ok": v_clean["passes"]})

    planted = list(clean)
    planted[0] = {"seq_identity": 0.91, "cdrh3_identity": 0.30,
                  "tm_score": 0.88, "epitope_jaccard": 0.05,
                  "test_date_after_cutoff": True}
    v_planted = predicate(planted)
    findings.append({
        "check": "Leakage.planted-near-dup-fails",
        "verdict": v_planted,
        "ok": (not v_planted["passes"])
              and (not v_planted["C2"])
              and (not v_planted["C3"]),
    })

    return {"prop": "Leakage", "ok": all(f["ok"] for f in findings),
            "findings": findings}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--json", type=Path, help="write JSON record to this path")
    p.add_argument("--quick", action="store_true",
                   help="skip fixture-dependent checks")
    args = p.parse_args(argv)

    checks = [check_p1a(), check_p1b(),
              check_power_table(), check_leakage_predicate()]
    if not args.quick:
        checks.extend([check_p2(), check_p3(), check_p4()])

    overall_ok = all(c["ok"] for c in checks)
    record = {"ok": overall_ok, "checks": checks}

    def _default(o):
        """Coerce numpy scalars and unusual containers to JSON-safe types."""
        try:
            import numpy as _np
            if isinstance(o, _np.generic):
                return o.item()
        except ImportError:
            pass
        if isinstance(o, (set, tuple)):
            return list(o)
        raise TypeError(f"not JSON-serialisable: {type(o).__name__}")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(record, indent=2, ensure_ascii=False,
                                        sort_keys=True, default=_default) + "\n",
                             encoding="utf-8")

    print(f"[verify-numerics] {'PASS' if overall_ok else 'FAIL'}")
    print(f"                  {len(checks)} propositions, "
          f"{sum(len(c['findings']) for c in checks)} invariants checked")
    for c in checks:
        st = "PASS" if c["ok"] else "FAIL"
        n_bad = sum(1 for f in c["findings"] if not f["ok"])
        print(f"    {c['prop']:8s}  {st}   ({n_bad}/{len(c['findings'])} failed)")
        if not c["ok"]:
            for f in c["findings"]:
                if not f["ok"]:
                    print(f"        FAILED: {f['check']}")
                    for k, v in f.items():
                        if k not in ("check", "ok"):
                            print(f"          {k} = {v}")

    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
