"""Regressions for ALG-01 and ALG-03, from the Astra review of 2026-09-04.

ALG-01: log of an unbiased estimator is NOT unbiased for the log.
ALG-03: the SMC normaliser increment must carry the previous weights; the
        unweighted mean is only valid immediately after resampling, and is
        biased low on a mixed cloud when resampling is skipped.

Both are exact-enumeration checks. Monte-Carlo agreement cannot substitute:
the ALG-03 bias (0.125 on the reference construction) is small enough to hide
inside sampling noise, which is how it survived the original verification.
"""

import itertools, math, sys

FAILURES = []


def check(name, got, want, tol=1e-12):
    ok = abs(got - want) <= tol
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: got {got!r}, want {want!r}")
    if not ok:
        FAILURES.append(name)


# --- ALG-01 -----------------------------------------------------------------
vals = (1.0 / 3.0, 1.0)
EZ = sum(vals) / len(vals)
Elog = sum(math.log(v) for v in vals) / len(vals)
check("ALG-01 E[Z_hat]", EZ, 2.0 / 3.0)
check("ALG-01 E[log Z_hat]", Elog, -0.5493061443340549, 1e-12)
check("ALG-01 log E[Z_hat]", math.log(EZ), -0.4054651081081645, 1e-12)
check(
    "ALG-01 log-bias (must be strictly negative)",
    Elog - math.log(EZ),
    -0.14384103622589037,
    1e-12,
)
if Elog >= math.log(EZ):
    FAILURES.append("ALG-01 Jensen direction")

# --- ALG-03 -----------------------------------------------------------------
# p0 uniform on {0,1}; identity kernel and resampling map; Psi_1 = Psi_2 = (1,2);
# N_p = 2; resampling SKIPPED.
PSI = {0: 1.0, 1: 2.0}
unweighted, carried = [], []
for cloud in itertools.product((0, 1), repeat=2):
    w = [PSI[s] for s in cloud]
    n = len(w)
    mean_w = sum(w) / n
    total = sum(w)
    wbar = [x / total for x in w]  # normalised previous weights
    unweighted.append(mean_w * mean_w)  # WRONG when resampling is skipped
    carried.append(mean_w * sum(b * x for b, x in zip(wbar, w)))
E_unweighted = sum(unweighted) / len(unweighted)
E_carried = sum(carried) / len(carried)
target = sum(PSI[s] * PSI[s] for s in (0, 1)) / 2  # E[Psi_1 * Psi_2], identity kernel

check(
    "ALG-03 per-cloud unweighted products",
    tuple(unweighted) == (1.0, 2.25, 2.25, 4.0),
    True,
)
check("ALG-03 E[unweighted product]", E_unweighted, 2.375)
check("ALG-03 E[carried-weight product]", E_carried, 2.5)
check("ALG-03 target normaliser", target, 2.5)
check("ALG-03 carried-weight estimator is exact", E_carried, target)
check("ALG-03 unweighted bias magnitude", target - E_unweighted, 0.125)
if E_unweighted >= target:
    FAILURES.append("ALG-03 bias direction (must be biased LOW)")

print()
if FAILURES:
    print(f"FAIL: {len(FAILURES)} check(s) failed: {FAILURES}")
    sys.exit(1)
print("PASS: ALG-01 and ALG-03 regressions hold (12 checks).")
