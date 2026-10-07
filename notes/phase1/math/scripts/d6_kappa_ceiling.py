#!/usr/bin/env python3
"""D6: the feasibility frontier of P1(a)*  lambda_min >= (tau - d*eta)_+^2 - delta - sqrt((d-1)*kappa).
Stdlib only. Exact rational arithmetic where possible, Decimal for square roots.

Question: Mathematical Foundations line 466 prints kappa_max(eta=0) as about 3.16e-3.
The ceiling for a margin lambda_0 is
    kappa_max(eta) = ((tau - d*eta)_+^2 - delta - lambda_0)_+^2 / (d - 1).
The monograph (supplement B-representation.tex, thm:noncollapse) uses (d-1) and shows the bound is
attained (example ex:noncollapse-equality). The vault's .xtalk/verify-p1.py and proof-p1.md use the
weaker bound with sqrt(d*kappa), whose ceiling divides by d.
"""
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40
tau, delta, lam0, d = F(1), F(1, 10 ** 4), F(1, 10), 256


def dec(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


def ceil_kappa(eta, divisor):
    a = max(F(0), tau - d * eta)
    slack = a * a - delta - lam0
    return F(0) if slack <= 0 else slack * slack / divisor


def bound(eta, kappa, root_factor):
    """(tau - d eta)_+^2 - delta - sqrt(root_factor * kappa), as Decimal."""
    a = max(F(0), tau - d * eta)
    return dec(a * a - delta) - (dec(root_factor * kappa)).sqrt()


X0 = tau * tau - delta - lam0
print("tau = 1, delta = 1e-4, d = 256, lambda_0 = 0.1")
print(f"  tau^2 - delta - lambda_0 = {X0} = {float(X0)}")
k255 = ceil_kappa(F(0), d - 1)
k256 = ceil_kappa(F(0), d)
print(f"  kappa_max(eta=0), divisor d-1 = 255: {k255} = {dec(k255):.12f}   -> 3.18e-3  (3.1758e-3)")
print(f"  kappa_max(eta=0), divisor d   = 256: {dec(k256):.12f}   -> 3.16e-3  (3.1634e-3)")
assert round(float(k255), 5) == 0.00318 and round(float(k256), 5) == 0.00316
assert abs(float(k255) - 0.0031757647450980394) < 1e-15   # the value recorded in notes/open-gaps.md

# the bound at kappa_max is exactly lambda_0 for the (d-1) form
assert (d - 1) * k255 == X0 * X0                      # so sqrt((d-1) kappa_max) = X0 exactly
print(f"  bound at (eta=0, kappa_max[d-1]) = {bound(F(0), k255, d - 1):.10f}   (exactly lambda_0 = 0.1)")
b316 = bound(F(0), F(316, 10 ** 5), d - 1)
print(f"  bound at (eta=0, kappa=3.16e-3)  = {b316:.5f} > 0.1  (3.16e-3 is allowed but is not the maximum)")

eta_max = (Decimal(1) - (dec(delta) + dec(lam0)).sqrt()) / d
print(f"  eta_max(kappa=0) = (tau - sqrt(delta + lambda_0))/d = {eta_max:.10f}  -> 2.67e-3 (unchanged)")
assert round(float(eta_max), 5) == 0.00267
print(f"  exact corner (eta_max, kappa_max): bound = 2*lambda_0 + delta - tau^2 = {float(2 * lam0 + delta - tau * tau):.4f}")
for lab, k in [("as printed (2.67e-3, 3.16e-3)", F(316, 10 ** 5)), ("after the fix (2.67e-3, 3.18e-3)", F(318, 10 ** 5))]:
    print(f"  bound at {lab:<34} = {bound(F(267, 10 ** 5), k, d - 1):.4f}   (text says about -0.8)")

print()
print("Table in .xtalk/proof-p1.md (kappa^max(eta), tau=1, delta=1e-4, d=256, lambda_0=0.1):")
print(f"  {'eta':>9} {'printed':>9} {'divisor 256':>12} {'divisor 255':>12}")
rows = [(F(0), 3.16e-3), (F(5, 10000), 1.70e-3), (F(1, 1000), 8.03e-4), (F(15, 10000), 3.05e-4),
        (F(2, 1000), 7.44e-5), (F(25, 10000), 3.40e-6)]
m256 = m255 = 0
for e, pr in rows:
    f = lambda v: f"{v:.2e}"
    k6, k5 = float(ceil_kappa(e, d)), float(ceil_kappa(e, d - 1))
    c6, c5 = f(k6) == f(pr), f(k5) == f(pr)
    m256 += c6
    m255 += c5
    print(f"  {float(e):>9.4g} {f(pr):>9} {f(k6):>12} {f(k5):>12}   {'matches 256' if c6 else ''}{' matches 255' if c5 else ''}")
print(f"  rows reproduced with divisor 256: {m256} of {len(rows)};  with divisor 255: {m255} of {len(rows)}")
assert m256 == len(rows) and m255 < len(rows)
print("  The vault table is the ceiling of the weaker bound sqrt(d*kappa). It is right for that bound")
print("  and wrong for the bound that Mathematical Foundations states.")

# tightness of the (d-1) form (supplement B, ex:noncollapse-equality): Sigma = s^2 I - a (11^T - I)
s2, a = F(1), F(1, 510)                               # tau = s = 1, delta = eta = 0
kappa = (d - 1) * a * a                               # L_cov = (d-1) a^2
lam_min = s2 - (d - 1) * a                            # eigenvalue along the all-ones vector
assert (d - 1) * kappa == ((d - 1) * a) ** 2          # sqrt((d-1) kappa) = (d-1) a = 1/2
assert lam_min == s2 - (d - 1) * a == F(1, 2)
print()
print(f"Equality example (d=256, a=1/510): lambda_min = {lam_min} = tau^2 - sqrt((d-1) kappa): the (d-1) form is sharp.")
