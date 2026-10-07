#!/usr/bin/env python3
"""D2, S03 and S15: the carried-weight estimator is unbiased; unweighted per-step products are not. Stdlib only.

Exact enumeration of the SMC algorithm of Mathematical Foundations section 9 on finite models:
  (1) the 2.375 versus 2.5 example, recomputed;
  (2) the closed form of the bias without resampling and a case with the opposite sign;
  (3) E[Z_hat] = Z and E[gamma_hat(phi)] = gamma(phi) on random models, for multinomial, systematic,
      stratified, residual and collapse resamplers and five schedules, all in exact rational arithmetic;
  (4) the monograph's missing k = 0 factor;
  (5) the collapse resampler: unbiased Z_hat, inconsistent normalised estimate.
Runs in about 10 seconds.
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
# D2: unbiasedness of the carried-weight estimator; bias of unweighted products
# ===========================================================================
import random
import time


def ident(S):
    return [[F(int(x == y)) for y in range(S)] for x in range(S)]


def example_model(psi1, psi2, p0=(F(1, 2), F(1, 2))):
    S, K = 2, 2
    I = ident(S)
    G = {1: [[psi1[y] for y in range(S)] for x in range(S)],
         2: [[psi2[y] for y in range(S)] for x in range(S)]}
    return dict(S=S, K=K, p0=list(p0), G0=[F(1)] * S, P={1: I, 2: I}, G=G,
                q0=list(p0), R={1: I, 2: I})


print("=" * 78)
print("(1) The example of Mathematical Foundations, section 9: p0 uniform on {0,1}, identity kernel,")
print("    identity resampling map, Psi_1 = Psi_2 = (1,2), N = 2, resampling skipped.")
m = example_model([F(1), F(2)], [F(1), F(2)])
Z = exact_Z(m)
dist = run(m, 2, sched_never)
print("    target Z = E[Psi_1 Psi_2] =", Z)
print("    outcomes (unweighted product, carried-weight estimator, probability):")
for s, p in sorted(dist.items(), key=lambda t: (t[0][2], t[0][1])):
    print("      ", [c[0] for c in s[0]], "unweighted =", s[2], " carried =", s[1], " prob =", p)
Eu, Vu = moments(dist, zu0_of)
Ec, Vc = moments(dist, zc_of)
print(f"    E[unweighted product] = {Eu} = {float(Eu)}   E[carried-weight] = {Ec} = {float(Ec)}")
assert Eu == F(19, 8) and Ec == F(5, 2) == Z

print()
print("(2) Closed form for the unweighted product without resampling, identity kernel:")
print("    E[prod_k mean_i Psi_k(x_i)] over two steps = (1/N) E[Psi_1 Psi_2] + (1-1/N) E[Psi_1] E[Psi_2]")
print("    so the bias is  -(1-1/N) Cov(Psi_1(X), Psi_2(X)).  Its sign follows the covariance.")
for (name, p1, p2) in [("Psi_1 = Psi_2 = (1,2)   (positive covariance)", [F(1), F(2)], [F(1), F(2)]),
                       ("Psi_1 = (1,2), Psi_2 = (2,1)  (negative covariance)", [F(1), F(2)], [F(2), F(1)])]:
    mm = example_model(p1, p2)
    Zm = exact_Z(mm)
    for N in (1, 2, 3, 4):
        d = run(mm, N, sched_never)
        Eu, _ = moments(d, zu0_of)
        Ec, _ = moments(d, zc_of)
        e1 = sum(mm["p0"][x] * p1[x] for x in range(2))
        e2 = sum(mm["p0"][x] * p2[x] for x in range(2))
        e12 = sum(mm["p0"][x] * p1[x] * p2[x] for x in range(2))
        pred = F(1, N) * e12 + (1 - F(1, N)) * e1 * e2
        assert Eu == pred and Ec == Zm
        print(f"    {name}: N={N}: Z={Zm}, E[unweighted]={Eu}={float(Eu):.5f}, "
              f"E[carried]={Ec}  bias of unweighted = {float(Eu - Zm):+.5f}")

print()
print("(3) Exact regression of the unbiasedness theorem on random finite models.")
print("    Checked:  E[Z_hat] = Z  and  E[gamma_hat(phi)] = gamma(phi)  for the carried-weight estimator,")
print("    for every resampler with mean-unbiased offspring counts and every schedule.")
rng = random.Random(20261007)


def rand_prob(n, den=6):
    while True:
        a = [rng.randint(1, 4) for _ in range(n)]
        s = sum(a)
        return [F(x, s) for x in a]


def rand_model(S, K):
    pots = [F(1, 2), F(1), F(3, 2), F(2), F(3)]
    p0 = rand_prob(S)
    G0 = [rng.choice(pots) for _ in range(S)]
    P = {k: [rand_prob(S) for _ in range(S)] for k in range(1, K + 1)}
    G = {k: [[rng.choice(pots) for _ in range(S)] for _ in range(S)] for k in range(1, K + 1)}
    q0 = rand_prob(S)
    R = {k: [rand_prob(S) for _ in range(S)] for k in range(1, K + 1)}
    return dict(S=S, K=K, p0=p0, G0=G0, P=P, G=G, q0=q0, R=R)


schedules = {
    "always": sched_always,
    "never": sched_never,
    "pattern 1,0": sched_pattern([1, 0, 0]),
    "pattern 0,1": sched_pattern([0, 1, 1]),
    "ESS<0.9N": sched_ess(F(9, 10)),
}
phi = lambda x: F(x * x + 1)
t0 = time.time()
n_checks = 0
n_tex_biased = 0
n_tex_total = 0
configs = [(2, 2, 3), (3, 2, 2), (2, 3, 2)]       # (states, steps, particles)
for (S, K, N) in configs:
    for trial in range(3):
        mod = rand_model(S, K)
        Zm = exact_Z(mod)
        gphi = exact_Z(mod, lambda y: phi(y))
        for rname, rs in RESAMPLERS.items():
            for sname, sch in schedules.items():
                d = run(mod, N, sch, rs)
                Ez, _ = moments(d, zc_of)
                Eg, _ = moments(d, gamma_hat(phi))
                assert Ez == Zm and Eg == gphi, (S, K, N, rname, sname)
                n_checks += 1
                if rname == "multinomial":
                    Eu, _ = moments(d, zu0_of)
                    n_tex_total += 1
                    if sname == "always":
                        assert Eu == Zm            # unweighted product is exact when every step resamples
                    elif Eu != Zm:
                        n_tex_biased += 1
print(f"    {n_checks} (model, resampler, schedule) configurations: E[Z_hat] = Z and E[gamma_hat(phi)] = gamma(phi) exactly in all.")
print(f"    Same models, multinomial: unweighted product exact when every step resamples (all checked);")
print(f"    biased in {n_tex_biased} of {n_tex_total - n_tex_total // len(schedules)} runs under the other four schedules (never, pattern 1,0, pattern 0,1, ESS<0.9N).")
print(f"    ({time.time() - t0:.1f} s)")

print()
print("    Negative control: a resampler whose offspring counts are NOT mean-unbiased (all to the heaviest particle)")
mod = rand_model(2, 2)
Zm = exact_Z(mod)
d = run(mod, 2, sched_always, argmax_law)
Ez, _ = moments(d, zc_of)
print(f"    Z = {Zm} = {float(Zm):.6f};  E[Z_hat] with argmax resampling = {float(Ez):.6f}  (differs: {Ez != Zm})")
assert Ez != Zm

print()
print("(4) The monograph's formula has no k = 0 factor. With G_0 != 1 or a proposal q_0 != p_0 it is biased")
print("    even when every step resamples.")
mod = rand_model(2, 2)
mod["G0"] = [F(1, 2), F(3)]
Zm = exact_Z(mod)
d = run(mod, 2, sched_always)
E0, _ = moments(d, zu0_of)
E1, _ = moments(d, zu1_of)
print(f"    Z = {float(Zm):.6f};  product k=0..K: E = {float(E0):.6f} (exact: {E0 == Zm});"
      f"  product k=1..K (monograph): E = {float(E1):.6f} (exact: {E1 == Zm})")
assert E0 == Zm and E1 != Zm

print()
print("(5) Mean-unbiased resampling is enough for E[Z_hat] = Z but not for the normalised estimator.")
print("    Collapse resampler (all N offspring to one ancestor drawn from the weights).")
print("    Model: x0 ~ Bernoulli(1/2), identity kernel, Psi_1 = 1, Psi_2 = (1/3, 1), phi(x) = x.")
I2 = ident(2)
mm = dict(S=2, K=2, p0=[F(1, 2), F(1, 2)], G0=[F(1), F(1)], P={1: I2, 2: I2},
          G={1: [[F(1), F(1)]] * 2, 2: [[F(1, 3), F(1)]] * 2}, q0=[F(1, 2), F(1, 2)], R={1: I2, 2: I2})
Zm = exact_Z(mm)
eta = exact_Z(mm, lambda y: F(y)) / Zm
print(f"    Z = {Zm}, eta(phi) = {eta}")
for N in (2, 3, 4, 6):
    d = run(mm, N, sched_always, collapse_law)
    Ez, _ = moments(d, zc_of)
    Eeta, _ = moments(d, lambda s: sum(c[1] * c[0] for c in s[0]))
    print(f"    N={N}: E[Z_hat] = {Ez} (= Z: {Ez == Zm});  E[eta_hat(phi)] = {Eeta};  bias = {float(Eeta - eta):+.4f}")
    assert Ez == Zm and Eeta == F(1, 2)
print("    The bias of eta_hat does not shrink with N. Conditional unbiasedness of the offspring counts")
print("    does not give consistency of the normalised estimator.")
