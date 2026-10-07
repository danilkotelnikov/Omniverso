#!/usr/bin/env python3
"""D1 and S37: zero-variance twisting, exact check on two finite models. Stdlib only (fractions, itertools, math).

Shows, in exact rational arithmetic:
  1. With the monograph's incremental weights G~_k = G_k dM_k/dM^h_k the weights equal h_{k-1}(x)/h_k(y), not 1.
  2. Along every path the product w_0 * prod_k G~_k equals Z (telescoping), so the weights of the no-resampling
     sampler are all equal to Z: the mean cumulative weight has zero variance.
  3. With resampling at every step the same weights give Var(Z_hat) > 0 for N >= 2.
  4. With the twisted potentials G_0 h_0 and G_k h_k / h_{k-1} the weights are w_0 = Z and w_k = 1; Z_hat = Z
     for every N, every resampling rule and every schedule (zero variance of Z_hat, not of eta_hat).
  5. The monograph's product over k = 1..K omits the k = 0 factor and is biased even for twisted weights.
Model A: two states, K = 2 steps.  Model B: three states, K = 3 steps, non-trivial initial potential.
Model C: two states, K = 1, the example that can be checked by hand (used in the monograph proof).
The model behind the numbers 83/40, 83/42, 103/80, 103/84 of finding F1 is not in the repository.
Runs in about 2 seconds.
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
# D1: zero-variance twisting, exact check on two finite models
#   Model A: two states, K = 2.     Model B: three states, K = 3, non-trivial G0.
# ===========================================================================

def build(S, K, p0, G0, P, G):
    return dict(S=S, K=K, p0=p0, G0=G0, P=P, G=G)


def with_proposals(base, q0, R):
    m = dict(base)
    m["q0"], m["R"] = q0, R
    return m


def twist_objects(base):
    """h, Z, twisted kernels Mh, initial proposal q0h, and the twisted potentials."""
    S, K = base["S"], base["K"]
    h = backward_h(base)
    Z = sum(base["p0"][x] * base["G0"][x] * h[0][x] for x in range(S))
    assert Z == exact_Z(base)
    q0h = [base["p0"][x] * base["G0"][x] * h[0][x] / Z for x in range(S)]
    Mh = {k: [[base["P"][k][x][y] * base["G"][k][x][y] * h[k][y] / h[k - 1][x]
               for y in range(S)] for x in range(S)] for k in range(1, K + 1)}
    for k in range(1, K + 1):                      # Mh is a stochastic kernel
        for x in range(S):
            assert sum(Mh[k][x]) == 1
    assert sum(q0h) == 1
    G0t = [base["G0"][x] * h[0][x] for x in range(S)]
    Gt = {k: [[base["G"][k][x][y] * h[k][y] / h[k - 1][x] for y in range(S)]
              for x in range(S)] for k in range(1, K + 1)}
    return h, Z, q0h, Mh, G0t, Gt


def fmt(x):
    return f"{x}  (={fl(x, 6)})" if getattr(x, "denominator", 1) != 1 else f"{x}"


def report_model(name, base, Ns, test_paths=True):
    S, K = base["S"], base["K"]
    h, Z, q0h, Mh, G0t, Gt = twist_objects(base)
    print("=" * 78)
    print(f"{name}: S={S} states, K={K} steps")
    print("  Z =", fmt(Z))
    for k in range(K + 1):
        print(f"  h_{k} =", [str(v) for v in h[k]])

    # --- the incremental weights of the monograph (definition at eq. incremental-weight-formal)
    print("  Untwisted incremental weights  G~_k = G_k dM_k/dM^h_k = h_{k-1}(x)/h_k(y):")
    allones = True
    for k in range(1, K + 1):
        ws = set()
        for x in range(S):
            for y in range(S):
                if Mh[k][x][y] != 0:
                    w = base["G"][k][x][y] * base["P"][k][x][y] / Mh[k][x][y]
                    assert w == h[k - 1][x] / h[k][y]
                    ws.add(w)
        print(f"    k={k}: distinct values {sorted(str(w) for w in ws)}")
        if ws != {F(1)}:
            allones = False
    print("  all untwisted incremental weights equal 1? ->", allones)

    # --- path product telescopes to Z
    if test_paths:
        n = 0
        for xs in product(range(S), repeat=K + 1):
            pr = q0h[xs[0]]
            for k in range(1, K + 1):
                pr *= Mh[k][xs[k - 1]][xs[k]]
            if pr == 0:
                continue
            w = base["G0"][xs[0]] * base["p0"][xs[0]] / q0h[xs[0]]
            for k in range(1, K + 1):
                w *= base["G"][k][xs[k - 1]][xs[k]] * base["P"][k][xs[k - 1]][xs[k]] / Mh[k][xs[k - 1]][xs[k]]
            assert w == Z
            n += 1
        print(f"  path weight w_0 * prod_k G~_k equals Z on all {n} paths with positive probability")

    # --- the twisted weights are constant: w_0 = Z, w_k = 1
    for x in range(S):
        assert G0t[x] * base["p0"][x] / q0h[x] == Z
    for k in range(1, K + 1):
        for x in range(S):
            for y in range(S):
                if Mh[k][x][y] != 0:
                    assert Gt[k][x][y] * base["P"][k][x][y] / Mh[k][x][y] == 1
    print("  twisted weights: w_0 = Z and w_k = 1 for every (x,y) with M^h_k(x,y) > 0: verified")

    untw = with_proposals(base, q0h, Mh)
    twis = with_proposals(dict(base, G0=G0t, G=Gt), q0h, Mh)
    boot = with_proposals(base, base["p0"], base["P"])

    scheds = [("resample every step", sched_always), ("no resampling", sched_never)]
    for N in Ns:
        print("-" * 78)
        print(f"  N = {N} particles, multinomial resampling. Target Z = {Z} = {fl(Z)}")
        hdr = f"    {'weights':<20}{'schedule':<22}{'estimator':<26}{'E':>12}{'Var':>14}"
        print(hdr)
        for wname, mod in [("twisted (corrected)", twis), ("TeX untwisted", untw), ("bootstrap (ref.)", boot)]:
            for sname, sch in scheds:
                dist = run(mod, N, sch)
                rows = [("carried-weight (MF)", zc_of),
                        ("unweighted, k=0..K", zu0_of),
                        ("unweighted, k=1..K (TeX)", zu1_of)]
                if sname == "no resampling":
                    rows.append(("mean cumulative weight", sis_of(N)))
                for ename, f in rows:
                    m, v = moments(dist, f)
                    print(f"    {wname:<20}{sname:<22}{ename:<26}{fl(m, 6):>12}{fl(v, 6):>14}"
                          + ("   [exact E = Z]" if m == Z else "")
                          + ("   [Var = 0]" if v == 0 else ""))
                if wname.startswith("twisted"):
                    for ename, f in [("carried-weight (MF)", zc_of)]:
                        m, v = moments(dist, f)
                        assert m == Z and v == 0, (wname, sname, m, v)
        # zero variance concerns Z_hat only: the normalised estimate of eta(phi) still has variance
        phi = lambda x: F(x)
        eta1 = exact_Z(base, phi) / Z
        eta2 = exact_Z(base, lambda x: F(x * x)) / Z
        dist = run(twis, N, sched_never)
        m, v = moments(dist, lambda s: sum(c[1] * phi(c[0]) for c in s[0]))
        assert m == eta1 and v == (eta2 - eta1 * eta1) / N
        print(f"    twisted, no resampling: the particles are an iid sample of eta_K, so for phi(x)=x the estimate of eta_K(phi)")
        print(f"    has E = {eta1} (exact) and Var = Var_eta(phi)/N = {v} = {fl(v)}  (not zero).")
    return Z


# ---------------- Model A --------------------------------------------------------
A_P = [[F(3, 4), F(1, 4)], [F(1, 4), F(3, 4)]]
g1 = [F(1, 2), F(2)]
g2 = [F(3), F(1, 2)]
A = build(2, 2, [F(1, 2), F(1, 2)], [F(1), F(1)],
          {1: A_P, 2: A_P},
          {1: [[g1[y] for y in range(2)] for x in range(2)],
           2: [[g2[y] for y in range(2)] for x in range(2)]})

# ---------------- Model B --------------------------------------------------------
B_P = {1: [[F(1, 2), F(1, 4), F(1, 4)], [F(1, 3), F(1, 3), F(1, 3)], [F(1, 6), F(1, 3), F(1, 2)]],
       2: [[F(1, 4), F(1, 2), F(1, 4)], [F(1, 2), F(1, 4), F(1, 4)], [F(1, 3), F(1, 3), F(1, 3)]],
       3: [[F(1, 2), F(1, 2), F(0)], [F(0), F(1, 2), F(1, 2)], [F(1, 2), F(0), F(1, 2)]]}
B_G = {k: [[F(2 + ((x + 2 * y + k) % 3), 2) for y in range(3)] for x in range(3)] for k in (1, 2, 3)}
B = build(3, 3, [F(1, 2), F(1, 3), F(1, 6)], [F(1), F(3), F(2)], B_P, B_G)

# ---------------- Model C: the K = 1 example of the monograph proof (checkable by hand) -----------------
I2 = [[F(1), F(0)], [F(0), F(1)]]
C = build(2, 1, [F(1, 2), F(1, 2)], [F(1), F(1)], {1: I2}, {1: [[F(1), F(1)], [F(3), F(3)]]})


def model_c():
    print("=" * 78)
    print("Model C (hand example): a,b; K=1; M_0 uniform; G_0 = 1; M_1 = identity; G_1(x,y) = g(x), g(a)=1, g(b)=3")
    h, Z, q0h, Mh, G0t, Gt = twist_objects(C)
    print("  h_0 =", [str(v) for v in h[0]], " Z =", Z, " q0 =", [str(v) for v in q0h])
    untw = with_proposals(C, q0h, Mh)
    twis = with_proposals(dict(C, G0=G0t, G=Gt), q0h, Mh)
    w0 = [C["G0"][x] * C["p0"][x] / q0h[x] for x in range(2)]
    g1 = [C["G"][1][x][x] * C["P"][1][x][x] / Mh[1][x][x] for x in range(2)]
    print("  untwisted weights: w_0 =", [str(v) for v in w0], " G~_1 =", [str(v) for v in g1],
          " products:", [str(a * b) for a, b in zip(w0, g1)])
    d = run(untw, 2, sched_always)
    law = {}
    for s, p in d.items():
        law[s[1]] = law.get(s[1], F(0)) + p
    print("  N=2, resample before step 1, untwisted weights: law of Z_hat =", {str(k): str(v) for k, v in sorted(law.items())})
    m, v = moments(d, zc_of)
    m2 = sum(p * s[1] ** 2 for s, p in d.items())
    print(f"  E = {m}, E[Z_hat^2] = {m2}, Var = {v}")
    assert (m, m2, v) == (F(2), F(17, 4), F(1, 4))
    d = run(untw, 2, sched_never)
    assert moments(d, zc_of) == (F(2), F(0))
    d = run(twis, 2, sched_always)
    assert moments(d, zc_of) == (F(2), F(0))
    print("  no resampling: Var = 0.  Twisted weights (w_0 = 2, w_1 = 1): Z_hat = 2 in every case, Var = 0.")


if __name__ == "__main__":
    model_c()
    report_model("Model A (two states)", A, Ns=[1, 2, 3])
    report_model("Model B (three steps, three states)", B, Ns=[2])
    print("=" * 78)
    print("D1 summary of the exact results above:")
    print("  * With the monograph's untwisted weights G~_k = h_{k-1}/h_k the weights are NOT 1.")
    print("  * Their product along every path is Z, so the mean cumulative weight (no resampling)")
    print("    has zero variance; the carried-weight estimator with no resampling equals it.")
    print("  * With resampling at every step the same weights give Var > 0 (rows 'TeX untwisted').")
    print("  * With the twisted weights (w_0 = Z, w_k = 1) every estimator is Z, for every N and schedule.")
