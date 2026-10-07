#!/usr/bin/env python3
"""D4 and D5: condition (H2) of Gerber-Chopin-Whiteley (2019, Theorem 1) and the rate r_N of each resampling scheme.
Stdlib only. Runs in about 5 seconds.

  (1) exact offspring laws: unbiasedness, second moments, maximum deviation, systematic non-association;
  (2) multinomial at uniform weights: P(max |Delta| > r) grows with N for every fixed r;
  (3) residual, worst case over the weights;
  (4) multinomial, worst case over the weights: Theta(sqrt(N log N));
  (5) why the rate must be little-o(N / log N).
"""
# ---------------------------------------------------------------------------
# Exact finite-state SMC engine (stdlib only, rational arithmetic).
#
# A model is a dict with
#   S      : number of states (states are 0..S-1)
#   K      : number of transitions (steps k = 1..K)
#   p0     : list, initial law of the base chain
#   G0     : list, initial potential
#   P[k]   : S x S base kernel for step k (k = 1..K), P[k][x][y]
#   G[k]   : S x S edge potential for step k, G[k][x][y]
#   q0     : list, initial proposal (must dominate p0*G0)
#   R[k]   : S x S proposal kernel for step k (must dominate P[k]*G[k])
# Incremental weights are  w_0(x)   = G0[x] p0[x] / q0[x]
#                          w_k(x,y) = G[k][x][y] P[k][x][y] / R[k][x][y].
# The algorithm is the one in Mathematical Foundations section 9:
#   carried normalised weights beta, optional resampling before each step k>=1,
#   increment  l_k = sum_i beta_i w_k^i,   estimator  Z_hat = prod_{k=0..K} l_k.
# The engine tracks, for every possible outcome, three estimators:
#   zc  : carried-weight product (the estimator of Mathematical Foundations 9)
#   zu0 : product over k = 0..K of unweighted per-step means (1/N) sum_i w_k^i
#   zu1 : product over k = 1..K of unweighted per-step means (the monograph's
#         formula, which has no k = 0 factor)
# and the final cloud, so that gamma_hat(phi) = zc * sum_i Wbar_i phi(x_i) can be read.
# ---------------------------------------------------------------------------
from fractions import Fraction as F
from itertools import product
import math


def comps(n, k):
    """All compositions of n into k non-negative parts."""
    if k == 1:
        yield (n,)
        return
    for i in range(n + 1):
        for rest in comps(n - i, k - 1):
            yield (i,) + rest


# ---- exact offspring-count laws (a resampler maps normalised weights to a law
# ---- over count vectors (N_1..N_N) with sum N) --------------------------------
def multinomial_law(w, N):
    out = {}
    for c in comps(N, len(w)):
        p = F(math.factorial(N))
        for ci, wi in zip(c, w):
            p *= F(wi) ** ci / math.factorial(ci)
        if p:
            out[c] = p
    return out


def systematic_law(w, N):
    """One uniform U in [0,1/N); points U + i/N; exact piecewise-constant law."""
    cum = [F(0)]
    for wi in w:
        cum.append(cum[-1] + wi)
    step = F(1, N)
    bps = {F(0), step}
    for i in range(N):
        for b in range(len(w) + 1):
            v = cum[b] - i * step
            if 0 < v < step:
                bps.add(v)
    bps = sorted(bps)
    out = {}
    for a, b in zip(bps[:-1], bps[1:]):
        mid = (a + b) / 2
        counts = [0] * len(w)
        for i in range(N):
            u = mid + i * step
            for j in range(len(w)):
                if cum[j] <= u < cum[j + 1]:
                    counts[j] += 1
                    break
        c = tuple(counts)
        out[c] = out.get(c, F(0)) + (b - a) / step
    return out


def stratified_law(w, N):
    """Independent U_i uniform on [i/N,(i+1)/N); exact law of the counts."""
    cum = [F(0)]
    for wi in w:
        cum.append(cum[-1] + wi)
    dist = {tuple([0] * len(w)): F(1)}
    for i in range(N):
        lo, hi = F(i, N), F(i + 1, N)
        probs = []
        for j in range(len(w)):
            ov = max(F(0), min(hi, cum[j + 1]) - max(lo, cum[j]))
            probs.append(ov * N)
        new = {}
        for c, p in dist.items():
            for j, pj in enumerate(probs):
                if pj:
                    cc = list(c)
                    cc[j] += 1
                    cc = tuple(cc)
                    new[cc] = new.get(cc, F(0)) + p * pj
        dist = new
    return dist


def residual_law(w, N):
    base = [math.floor(N * wi) for wi in w]
    R = N - sum(base)
    if R == 0:
        return {tuple(base): F(1)}
    rw = [(N * wi - b) / R for wi, b in zip(w, base)]
    out = {}
    for c, p in multinomial_law(rw, R).items():
        cc = tuple(b + ci for b, ci in zip(base, c))
        out[cc] = out.get(cc, F(0)) + p
    return out


def collapse_law(w, N):
    """All N offspring go to one ancestor drawn from w. Mean-unbiased, not consistent."""
    out = {}
    for i, wi in enumerate(w):
        if wi:
            c = [0] * len(w)
            c[i] = N
            out[tuple(c)] = out.get(tuple(c), F(0)) + wi
    return out


def argmax_law(w, N):
    """NEGATIVE CONTROL: all offspring to the heaviest particle. Not mean-unbiased."""
    i = max(range(len(w)), key=lambda j: (w[j], -j))
    c = [0] * len(w)
    c[i] = N
    return {tuple(c): F(1)}


RESAMPLERS = {
    "multinomial": multinomial_law,
    "systematic": systematic_law,
    "stratified": stratified_law,
    "residual": residual_law,
    "collapse": collapse_law,
}


# ---- schedules: function (k, ess, N, cloud) -> bool (resample before step k) ----
def sched_always(k, ess, N):
    return True


def sched_never(k, ess, N):
    return False


def sched_pattern(bits):
    return lambda k, ess, N: bool(bits[k - 1])


def sched_ess(tau):
    return lambda k, ess, N: ess < tau * N


# ---- the engine -------------------------------------------------------------
def run(model, N, sched, resampler=multinomial_law):
    """Exact joint law of (zc, zu0, zu1, final cloud). Returns dict state->prob."""
    S, K = model["S"], model["K"]
    p0, G0, q0 = model["p0"], model["G0"], model["q0"]
    # step 0
    dist = {}
    for xs in product(range(S), repeat=N):
        pr = F(1)
        for x in xs:
            pr *= q0[x]
        if pr == 0:
            continue
        om = [G0[x] * p0[x] / q0[x] for x in xs]
        lbar = sum(om) / N
        if lbar == 0:
            raise ValueError("all initial weights vanish; not used in these checks")
        cloud = tuple(sorted((x, (o / N) / lbar, o) for x, o in zip(xs, om)))
        key = (cloud, lbar, lbar, F(1))
        dist[key] = dist.get(key, F(0)) + pr
    for k in range(1, K + 1):
        P, G, R = model["P"][k], model["G"][k], model["R"][k]
        new = {}
        for (cloud, zc, zu0, zu1), pi in dist.items():
            W = [c[1] for c in cloud]
            ess = 1 / sum(wi * wi for wi in W)
            if sched(k, ess, N):
                law = resampler(W, N)
                branches = []
                for c, pc in law.items():
                    parents = []
                    for (x, _, cum), ci in zip(cloud, c):
                        parents += [(x, F(1, N), cum)] * ci
                    branches.append((pc, parents))
            else:
                branches = [(F(1), [(x, wi, cum) for (x, wi, cum) in cloud])]
            for pc, parents in branches:
                outs = []
                for (x, beta, cum) in parents:
                    outs.append([(y, R[x][y]) for y in range(S) if R[x][y] != 0])
                for combo in product(*outs):
                    pr = pi * pc
                    om = []
                    for (x, beta, cum), (y, ry) in zip(parents, combo):
                        pr *= ry
                        om.append(G[x][y] * P[x][y] / ry)
                    lbar = sum(b * o for (x, b, c), o in zip(parents, om))
                    mean = sum(om) / N
                    if lbar == 0:
                        raise ValueError("all weights vanish; not used in these checks")
                    cl = tuple(sorted((y, b * o / lbar, c * o)
                                      for (x, b, c), (y, ry), o in zip(parents, combo, om)))
                    key = (cl, zc * lbar, zu0 * mean, zu1 * mean)
                    new[key] = new.get(key, F(0)) + pr
        dist = new
    return dist


def moments(dist, f):
    """Mean and variance of f(state) under dist."""
    m1 = sum(p * f(s) for s, p in dist.items())
    m2 = sum(p * f(s) ** 2 for s, p in dist.items())
    return m1, m2 - m1 * m1


def zc_of(s):
    return s[1]


def zu0_of(s):
    return s[2]


def zu1_of(s):
    return s[3]


def sis_of(N):
    return lambda s: sum(c[2] for c in s[0]) / N


def gamma_hat(phi):
    return lambda s: s[1] * sum(c[1] * phi(c[0]) for c in s[0])


# ---- exact targets --------------------------------------------------------------
def exact_Z(model, phi=None):
    S, K = model["S"], model["K"]
    a = [model["p0"][x] * model["G0"][x] for x in range(S)]
    for k in range(1, K + 1):
        a = [sum(a[x] * model["P"][k][x][y] * model["G"][k][x][y] for x in range(S))
             for y in range(S)]
    if phi is None:
        return sum(a)
    return sum(a[y] * phi(y) for y in range(S))


def backward_h(model):
    S, K = model["S"], model["K"]
    h = [None] * (K + 1)
    h[K] = [F(1)] * S
    for k in range(K, 0, -1):
        h[k - 1] = [sum(model["P"][k][x][y] * model["G"][k][x][y] * h[k][y] for y in range(S))
                    for x in range(S)]
    return h


def fl(x, nd=6):
    return f"{float(x):.{nd}f}"

# ===========================================================================
# D4 and D5: the deviation condition (H2) of Gerber-Chopin-Whiteley (GCW) and the rate r_N of each
# resampling scheme.  Delta_n = N_n - N z_n (offspring count minus its mean).
#   (H2): there is r_N = o(N / log N) with
#         (i)  sup_z sum_n E[Delta_n^2] <= r_N * N         (second moment, uniform in z)
#         (ii) sum_N sup_z P(max_n |Delta_n| > r_N) < infinity   (summable tail, uniform in z)
# ===========================================================================
import math
import time
import random

t_start = time.time()


def delta_stats(law, z, N):
    """Exact mean, sum of second moments, max |Delta| over the support."""
    mean = [sum(p * c[i] for c, p in law.items()) for i in range(len(z))]
    for i in range(len(z)):
        assert mean[i] == N * z[i], "offspring counts are not mean-unbiased"
    s2 = sum(p * sum((c[i] - N * z[i]) ** 2 for i in range(len(z))) for c, p in law.items())
    mx = max(max(abs(c[i] - N * z[i]) for i in range(len(z))) for c in law)
    return s2, mx


print("=" * 78)
print("(1) Exact offspring laws on random weight vectors (N <= 6): unbiasedness, sum E[Delta^2], max |Delta|")
rng = random.Random(7)
worst = {k: [F(0), F(0)] for k in ("multinomial", "residual", "stratified", "systematic")}
laws = {"multinomial": multinomial_law, "residual": residual_law,
        "stratified": stratified_law, "systematic": systematic_law}
for trial in range(60):
    N = rng.randint(2, 6)
    n = N                                   # N weighted particles, N offspring
    a = [rng.randint(0, 5) for _ in range(n)]
    if sum(a) == 0:
        continue
    z = [F(x, sum(a)) for x in a]
    for name, lw in laws.items():
        s2, mx = delta_stats(lw(z, N), z, N)
        worst[name][0] = max(worst[name][0], s2 / N)
        worst[name][1] = max(worst[name][1], mx)
print(f"  {'scheme':<12}{'max over trials of (sum E D^2)/N':>36}{'max |Delta| seen':>20}   bound")
bounds = {"multinomial": "sum E D^2 = N(1 - sum z^2) <= N", "residual": "sum E D^2 <= R <= N",
          "stratified": "|D| < 2; sum E D^2 <= N (one stratum adds <= 1)", "systematic": "|D| < 1; sum E D^2 <= N/4"}
for name in laws:
    print(f"  {name:<12}{float(worst[name][0]):>36.4f}{float(worst[name][1]):>20.4f}   {bounds[name]}")
assert worst["stratified"][1] < 2 and worst["systematic"][1] < 1
assert all(w[0] <= 1 for w in worst.values()) and worst["systematic"][0] <= F(1, 4)
print("  Second moment: r_N = 1 suffices for all four schemes. This is the source of 'r_N = O(1)'.")
print("  Max deviation: bounded for stratified (< 2) and systematic (< 1) only.")

print()
print("  Systematic resampling is not negatively associated (GCW section 3.3): N = 4, z = (1,1,1,5)/8")
law = systematic_law([F(1, 8), F(1, 8), F(1, 8), F(5, 8)], 4)
pj = sum(p for c, p in law.items() if c[0] == 1 and c[2] == 1)
p1 = sum(p for c, p in law.items() if c[0] == 1)
p3 = sum(p for c, p in law.items() if c[2] == 1)
print(f"  P(N_1=1, N_3=1) = {pj},  P(N_1=1) P(N_3=1) = {p1 * p3}   (positive correlation)")
assert pj == F(1, 2) and p1 * p3 == F(1, 4)

# ---------------------------------------------------------------------------------------------
print()
print("=" * 78)
print("(2) Balls in bins: the maximum offspring count at uniform weights grows with N")


def p_max_load_le(nbins, balls, m):
    """P(every bin has load <= m) for `balls` balls thrown uniformly into `nbins` bins (float).
    Poissonisation: = P(sum of nbins iid truncated Poisson(lam) = balls) / P(Poisson(nbins*lam) = balls)."""
    lam = balls / nbins
    pj = [math.exp(-lam) * lam ** j / math.factorial(j) for j in range(m + 1)]
    poly = [1.0] + [0.0] * balls
    for _ in range(nbins):
        new = [0.0] * (balls + 1)
        for i in range(balls + 1):
            s = 0.0
            for j in range(min(m, i) + 1):
                s += pj[j] * poly[i - j]
            new[i] = s
        poly = new
    logden = -nbins * lam + balls * math.log(nbins * lam) - math.lgamma(balls + 1)
    return poly[balls] / math.exp(logden)


# exact cross-check with the exact multinomial law for N = 6, uniform weights
N0 = 6
law = multinomial_law([F(1, N0)] * N0, N0)
for r in (1, 2, 3):
    ex = sum(p for c, p in law.items() if max(abs(ci - 1) for ci in c) > r)
    fl_ = 1.0 - p_max_load_le(N0, N0, r + 1)
    assert abs(float(ex) - fl_) < 1e-12, (r, ex, fl_)
print("  DP agrees with the exact multinomial law at N = 6 (r = 1, 2, 3).")
print("  P( max_n |Delta_n| > r ) for multinomial resampling at uniform weights z = 1/N:")
Ns = [10, 30, 100, 300, 1000]
print(f"  {'r':>3}" + "".join(f"{('N=' + str(n)):>12}" for n in Ns))
for r in (1, 2, 3, 4, 5):
    row = [1.0 - p_max_load_le(n, n, r + 1) for n in Ns]
    print(f"  {r:>3}" + "".join(f"{v:>12.4f}" for v in row))
print("  For each fixed r the probability increases with N (and tends to 1: the number of bins with load >= r+2")
print("  has mean N P(Bin(N,1/N) >= r+2) -> infinity, and the occupancy counts are negatively associated).")
print("  Hence no bounded r_N can make the tail sum finite: r_N = O(1) is impossible for multinomial.")

# ---------------------------------------------------------------------------------------------
print()
print("=" * 78)
print("(3) Residual resampling, worst case over z. N odd; N-1 particles with N z_n = 1/2 and one with (N+1)/2.")
print("    Floors are 0 and (N+1)/2, residual count R = (N-1)/2, spread uniformly over N-1 cells.")
print("    Delta_n = R_n - 1/2, so P(max|Delta| > r) = P(some cell receives >= r+1 of the residual balls).")
Ns = [11, 31, 101, 301, 1001]
print(f"  {'r':>3}" + "".join(f"{('N=' + str(n)):>12}" for n in Ns))
for r in (1, 2, 3, 4):
    row = [1.0 - p_max_load_le(n - 1, (n - 1) // 2, r) for n in Ns]
    print(f"  {r:>3}" + "".join(f"{v:>12.4f}" for v in row))
# cross-check with exact residual law at N = 7
N0 = 7
z = [F(1, 2 * N0)] * (N0 - 1) + [F(N0 + 1, 2 * N0)]
law = residual_law(z, N0)
for r in (1, 2):
    ex = sum(p for c, p in law.items() if max(abs(c[i] - N0 * z[i]) for i in range(N0)) > r)
    fl_ = 1.0 - p_max_load_le(N0 - 1, (N0 - 1) // 2, r)
    assert abs(float(ex) - fl_) < 1e-12, (r, ex, fl_)
print("  DP agrees with the exact residual law at N = 7.")
print("  Upper bound: P(R_n >= m) <= f_n^m / m! <= 1/m!, so r_N with r_N! >= N^3 works: r_N = O(log N / log log N).")
# verify the factorial bound on exact residual laws
for trial in range(40):
    N = rng.randint(2, 6)
    n = N
    a = [rng.randint(0, 5) for _ in range(n)]
    if sum(a) == 0:
        continue
    z = [F(x, sum(a)) for x in a]
    lw = residual_law(z, N)
    for i in range(n):
        f = N * z[i] - math.floor(N * z[i])
        for m in range(1, N + 1):
            pm = sum(p for c, p in lw.items() if c[i] - math.floor(N * z[i]) >= m)
            assert pm <= f ** m / math.factorial(m), (z, N, i, m)
print("  P(R_n >= m) <= f_n^m / m! verified exactly on 40 random cases.")
for N in (10 ** 2, 10 ** 4, 10 ** 6, 10 ** 9):
    m = 1
    while math.factorial(m) < N ** 3:
        m += 1
    print(f"    N = {N:>10}: smallest m with m! >= N^3 is {m};  3 ln N / ln ln N = {3 * math.log(N) / math.log(math.log(N)):.1f}")

# ---------------------------------------------------------------------------------------------
print()
print("=" * 78)
print("(4) Multinomial, worst case over z. z = (1/2, 1/2, 0, ..., 0): N_1 ~ Bin(N, 1/2), Delta_1 = N_1 - N/2.")


def tail_two_sided(N, r):
    """Exact P(|Bin(N,1/2) - N/2| > r) for even N, as a Fraction."""
    j0 = math.floor(N / 2 + r) + 1
    c = math.comb(N, j0)
    tot = 0
    for j in range(j0, N + 1):
        tot += c
        c = c * (N - j) // (j + 1)
    return F(2 * tot, 2 ** N)


print("  Sufficient (Hoeffding + union bound over n): r_N = sqrt((1+eps) N ln N) gives sum_N 2 N^(-1-2 eps) < inf.")
print("  GCW choose r_N = sqrt(3 N ln N / 2); the exact tail for z = (1/2,1/2) against their bound 2/N^2:")
for N in (10, 100, 1000, 10000):
    r = math.sqrt(1.5 * N * math.log(N))
    t = tail_two_sided(N, r)
    assert t <= F(2, N * N)
    print(f"    N = {N:>6}: r_N = {r:9.2f}   P(|Delta_1| > r_N) = {float(t):.3e}   <= 2/N^2 = {2 / N ** 2:.3e}")
print("  Necessary: for r = c sqrt(N ln N) the tail behaves like N^(-2 c^2). N * tail for several c:")
Ns = [100, 1000, 10000, 20000]
print(f"  {'c':>6}" + "".join(f"{('N=' + str(n)):>12}" for n in Ns) + "   (sum over N converges iff N*tail -> 0 fast)")
for c in (0.35, 0.5, 0.7071, 1.0, 1.1):
    row = []
    for N in Ns:
        r = c * math.sqrt(N * math.log(N))
        row.append(float(tail_two_sided(N, r)) * N)
    print(f"  {c:>6.4f}" + "".join(f"{v:>12.3e}" for v in row))
print("  Elementary lower bound used in the write-up: for even N and 0 <= j <= N/8,")
print("      P(S = N/2 + j) >= P(S = N/2) exp(-4 j^2 / N)   and   P(S = N/2) >= 1/sqrt(2N).")
bad = 0
for N in range(2, 402, 2):
    p_mid = F(math.comb(N, N // 2), 2 ** N)
    assert p_mid * p_mid * 2 * N >= 1                       # P(S=N/2) >= 1/sqrt(2N)
    for j in range(0, N // 8 + 1):
        pj_ = F(math.comb(N, N // 2 + j), 2 ** N)
        if float(pj_) < float(p_mid) * math.exp(-4 * j * j / N) - 1e-300:
            bad += 1
assert bad == 0
print("  Verified for every even N <= 400 and every j <= N/8.")
print("  With r = c sqrt(N ln N), j = floor(r)+1: tail >= (2N)^(-1/2) N^(-4c^2) (1+o(1)). For c <= 0.35 this is >= N^(-0.99),")
print("  not summable. So r_N must exceed 0.35 sqrt(N ln N) infinitely often: r_N = Theta(sqrt(N log N)) in the worst case.")

# ---------------------------------------------------------------------------------------------
print()
print("=" * 78)
print("(5) Why the rate must be little-o(N / log N), not big-O (GCW proof of Theorem 1)")
print("    The proof uses: sum_N beta^(N/r_N) < infinity for every beta in (0,1) (beta = (1/4)^(t/12), exp(-t^2/8), t > 0 small).")
print("    If r_N = C N / ln N then beta^(N/r_N) = N^(-ln(1/beta)/C), summable iff ln(1/beta) > C.")
for C in (2.0,):
    for t in (1.0, 0.01):
        for lab, beta in (("(1/4)^(t/12)", 0.25 ** (t / 12)), ("exp(-t^2/8)", math.exp(-t * t / 8))):
            ex = math.log(1 / beta) / C
            print(f"    C = {C:>3}, t = {t:>4}, beta = {lab:<13}: exponent ln(1/beta)/C = {ex:.5f}  -> sum {'converges' if ex > 1 else 'DIVERGES'}")
print("    With r_N = o(N / ln N) the exponent tends to infinity and the sum converges for every beta in (0,1).")
print(f"\n(total time {time.time() - t_start:.1f} s)")
