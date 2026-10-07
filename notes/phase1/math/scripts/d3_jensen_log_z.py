#!/usr/bin/env python3
"""D3 and S36: Jensen bias of log Z_hat. Stdlib only. Runs in a few seconds.

Claim checked: if E[Z_hat] = Z then E[log Z_hat] <= log Z, with equality only if Z_hat is
almost surely constant. So exp(log_normalizer_estimate) is unbiased for Z and the log field
itself is biased low.

Parts
  (a) the worked example of Mathematical Foundations section 9 (Z_hat in {1/3, 1}, equally likely);
  (b) the exact finite-particle table in the monograph (supplement C, tab:particle-bias),
      recomputed from the binomial sums, and compared with the printed digits and the CSV;
  (c) a genuine SMC estimator on a finite model (exact enumeration, N = 1, 2, 3 particles);
  (d) Markov's inequality gives a lower bound that holds with probability 1 - delta (a remark).
"""
import math
from fractions import Fraction as F
from itertools import product


# ---- (a) ---------------------------------------------------------------------------
print("(a) Z_hat in {1/3, 1}, each with probability 1/2")
EZ = (F(1, 3) + 1) / 2
Elog = (math.log(1 / 3) + math.log(1)) / 2
logE = math.log(float(EZ))
print(f"    E[Z_hat]       = {EZ} = {float(EZ):.10f}")
print(f"    E[log Z_hat]   = {Elog:.10f}   (= -(1/2) log 3)")
print(f"    log E[Z_hat]   = {logE:.10f}   (= log(2/3))")
print(f"    bias of log    = {Elog - logE:.10f}   (= (1/2) log(3/4) = {0.5 * math.log(0.75):.10f})")
assert abs((Elog - logE) - 0.5 * math.log(0.75)) < 1e-15
assert abs(Elog - (-0.5493061443)) < 1e-10 and abs(logE - (-0.4054651081)) < 1e-10
assert abs((Elog - logE) - (-0.1438410362)) < 1e-10

# ---- (b) ---------------------------------------------------------------------------
print()
print("(b) supplement C, tab:particle-bias. X ~ Bernoulli(1/2), G(0) = 1, G(1) = 3, Z = 2.")
print("    Z_hat = 1 + 2K/n, K ~ Bin(n,1/2);  pi_hat(1) = 3K/(n+2K).")
printed = {1: (0.143841, 0.250000), 2: (0.071921, 0.125000), 4: (0.034115, 0.056250),
           8: (0.016364, 0.025769), 16: (0.007997, 0.012287), 32: (0.003952, 0.005999),
           64: (0.001965, 0.002964)}
csv_rows = {1: (0.1438410362258904, 0.25), 2: (0.0719205181129452, 0.125),
            4: (0.034114759812629125, 0.05625000000000002), 8: (0.01636354624819203, 0.02576941287878798),
            16: (0.007997028223941993, 0.012287024264570734), 32: (0.003952236944950394, 0.005999154165442944),
            64: (0.0019645972254581645, 0.0029643297389464474)}
print(f"    {'n':>3} {'E Z_hat':>8} {'log2-E log Z_hat':>18} {'3/4-E pi_hat(1)':>17}   printed table   match")
for n in (1, 2, 4, 8, 16, 32, 64):
    EZh = F(0)
    Elg = 0.0
    Epi = F(0)
    for K in range(n + 1):
        pk = F(math.comb(n, K), 2 ** n)
        EZh += pk * (1 + F(2 * K, n))
        Elg += float(pk) * math.log(1 + 2 * K / n)
        Epi += pk * F(3 * K, n + 2 * K)
    lb = math.log(2) - Elg
    rb = float(F(3, 4) - Epi)
    ok = (round(lb, 6) == printed[n][0] and round(rb, 6) == printed[n][1]
          and abs(lb - csv_rows[n][0]) < 1e-12 and abs(rb - csv_rows[n][1]) < 1e-12)
    assert EZh == 2 and ok, n
    print(f"    {n:>3} {str(EZh):>8} {lb:>18.6f} {rb:>17.6f}   {printed[n][0]:.6f} {printed[n][1]:.6f}   {ok}")

# ---- (c) ---------------------------------------------------------------------------
print()
print("(c) SMC estimator on a finite model (two states, K = 2; model A of d1_zero_variance.py).")
print("    Carried-weight estimator, multinomial resampling at every step, bootstrap proposals.")


def comps(n, k):
    if k == 1:
        yield (n,)
        return
    for i in range(n + 1):
        for rest in comps(n - i, k - 1):
            yield (i,) + rest


P = [[F(3, 4), F(1, 4)], [F(1, 4), F(3, 4)]]
g = {1: [F(1, 2), F(2)], 2: [F(3), F(1, 2)]}
p0 = [F(1, 2), F(1, 2)]
Z = sum(p0[x0] * P[x0][x1] * g[1][x1] * P[x1][x2] * g[2][x2]
        for x0 in range(2) for x1 in range(2) for x2 in range(2))
print(f"    Z = {Z} = {float(Z):.6f}, log Z = {math.log(float(Z)):.6f}")


def law_of_Zhat(N):
    """Exact law of Z_hat = prod_k (1/N) sum_i g_k(x_k^i), resampling at every step (bootstrap)."""
    dist = {}
    # step 0: N iid draws from p0, no weight (G0 = 1)
    cur = {}
    for xs in product(range(2), repeat=N):
        pr = F(1)
        for x in xs:
            pr *= p0[x]
        cur[(tuple(sorted(xs)), F(1))] = cur.get((tuple(sorted(xs)), F(1)), F(0)) + pr
    for k in (1, 2):
        new = {}
        for (xs, z), pi in cur.items():
            # propagate each particle with P, weight g_k(y); then resample ancestors by weights next step
            for ys in product(range(2), repeat=N):
                pr = pi
                for x, y in zip(xs, ys):
                    pr *= P[x][y]
                mean = sum(g[k][y] for y in ys) / N
                w = [g[k][y] / sum(g[k][yy] for yy in ys) for y in ys]
                # resample N offspring multinomially from w
                for c in comps(N, N):
                    pc = F(math.factorial(N))
                    for ci, wi in zip(c, w):
                        pc *= wi ** ci / math.factorial(ci)
                    if pc == 0:
                        continue
                    zs = []
                    for y, ci in zip(ys, c):
                        zs += [y] * ci
                    key = (tuple(sorted(zs)), z * mean)
                    new[key] = new.get(key, F(0)) + pr * pc
        cur = new
    out = {}
    for (xs, z), p in cur.items():
        out[z] = out.get(z, F(0)) + p
    return out


# Note: here the weights g_k are applied to the state reached at step k, then the cloud is resampled,
# which is the same estimator as the engine of d1/d2 with identity-free bootstrap proposals.
print(f"    {'N':>2} {'E[Z_hat]':>10} {'E[log Z_hat]':>14} {'log E[Z_hat]':>14} {'bias of log':>13} {'P(Z_hat=0)':>11}")
for N in (1, 2, 3):
    law = law_of_Zhat(N)
    EZh = sum(z * p for z, p in law.items())
    Elg = sum(float(p) * math.log(float(z)) for z, p in law.items())
    assert EZh == Z and sum(law.values()) == 1
    assert Elg < math.log(float(Z))
    print(f"    {N:>2} {float(EZh):>10.6f} {Elg:>14.6f} {math.log(float(Z)):>14.6f} {Elg - math.log(float(Z)):>13.6f} {'0':>11}")
print("    In every row E[log Z_hat] < log E[Z_hat]: the log estimate is biased low, while exp(log estimate) is unbiased.")

# ---- (d) ---------------------------------------------------------------------------
print()
print("(d) Remark. Because E[Z_hat] = Z, Markov's inequality gives P(Z_hat >= Z/delta) <= delta, so")
print("    log Z_hat + log(delta) is below log Z with probability at least 1 - delta.")
law = law_of_Zhat(2)
for delta in (F(1, 2), F(1, 5), F(1, 10), F(1, 20)):
    thr = Z / delta
    pr = sum(p for z, p in law.items() if z >= thr)
    assert pr <= delta
    print(f"    delta = {float(delta):.2f}: P(Z_hat >= Z/delta) = {float(pr):.6f} <= {float(delta):.2f}   "
          f"(cost log(1/delta) = {math.log(1 / float(delta)):.3f} nats)")
