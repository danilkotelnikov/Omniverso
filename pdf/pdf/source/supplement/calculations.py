"""Reproduce the dissertation's finite mathematical examples."""
from pathlib import Path
import csv
import json
import math
import numpy as np
from scipy.stats import beta, binom, hypergeom

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "figures" / "data"
DATA.mkdir(exist_ok=True)


def table(name, header, rows):
    with (DATA / name).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def particle_example(n):
    terms = [(k, math.comb(n, k) / 2**n) for k in range(n + 1)]
    normaliser = sum(p * (1 + 2*k/n) for k, p in terms)
    log_mean = sum(p * math.log(1 + 2*k/n) for k, p in terms)
    ratio_mean = sum(p * 3*k/(n + 2*k) for k, p in terms)
    return n, normaliser, math.log(2) - log_mean, .75 - ratio_mean


def finite_population_interval(k, total=2000, sampled=40, alpha=.05):
    feasible_upper = [m for m in range(total + 1)
                      if hypergeom.cdf(k, total, m, sampled) >= alpha]
    feasible_lower = [m for m in range(total + 1)
                      if hypergeom.sf(k - 1, total, m, sampled) >= alpha]
    return min(feasible_lower), max(feasible_upper)


def contact_example():
    r = np.linspace(0, 1, 4)
    e = np.linspace(0, 1, 6)
    cost = (r[:, None] - e[None, :])**2
    a, b = np.full(4, .25), np.full(6, 1/6)
    epsilon, rho = .05, 1.
    kernel = np.outer(a, b) * np.exp(-cost/epsilon)
    u, v = np.ones(4), np.ones(6)
    exponent = rho / (rho + epsilon)
    for step in range(10000):
        old = np.r_[u, v].copy()
        u = (a / (kernel @ v))**exponent
        v = (b / (kernel.T @ u))**exponent
        residual = np.max(np.abs(np.log(np.r_[u, v]) - np.log(old)))
        if residual < 1e-12:
            break
    plan = u[:, None] * kernel * v[None, :]
    assert np.all(plan > 0) and residual < 1e-12
    stationarity = (cost + epsilon * np.log(plan / np.outer(a, b))
                    + rho * np.log(plan.sum(axis=1) / a)[:, None]
                    + rho * np.log(plan.sum(axis=0) / b)[None, :])
    kkt_residual = float(np.max(np.abs(stationarity)))
    assert kkt_residual < 1e-11
    table("contact.csv", ["r", "e", "mass"],
          [(i, j, plan[i, j]) for i in range(4) for j in range(6)])
    return {"mass": float(plan.sum()), "iterations": step+1,
            "residual": float(residual), "kkt_residual": kkt_residual}


def gaussian_score_example():
    covariance_base = np.array([[1.2, .2, 0, 0], [.2, .8, 0, 0],
                                [0, 0, .7, .1], [0, 0, .1, 1.4]])
    factor = np.array([[1., 0, 0, 0], [.3, .9, 0, 0],
                       [.4, -.2, .8, 0], [-.1, .3, .2, 1.1]])
    covariance_end = factor @ factor.T
    mean_end = np.array([.4, -.6, .2, 1.])
    time = np.array([.23, .23, .71, .71])
    noise, signal = np.diag(1 - time), np.diag(time)
    covariance = (noise @ covariance_base @ noise
                  + signal @ covariance_end @ signal)
    points = np.array([[0, 0, 0, 0], [.2, -1., 1.2, .5],
                       [-1., .7, -.2, 2.]])
    errors = []
    for point in points:
        solved = np.linalg.solve(covariance, point - time * mean_end)
        velocity = mean_end + (covariance_end @ signal
                               - covariance_base @ noise) @ solved
        reconstructed = np.linalg.solve(covariance_base,
                                         time * velocity - point) / (1 - time)
        errors.append(float(np.max(np.abs(reconstructed + solved))))
    assert max(errors) < 1e-12
    return {"dimension": 4, "maximum_absolute_error": max(errors)}


def main():
    particles = [particle_example(n) for n in [1, 2, 4, 8, 16, 32, 64]]
    assert all(abs(row[1] - 2) < 1e-12 for row in particles)
    assert all(row[2] > 0 and row[3] > 0 for row in particles)
    table("particles.csv", ["n", "z", "logbias", "ratiobias"], particles)
    table("exploration.csv", ["n", "e125", "e25", "e50"],
          [(n, (1-.125/16)**n, (1-.25/16)**n, (1-.5/16)**n)
           for n in range(0, 321, 8)])
    table("memory.csv", ["parameters", "ddp", "shard2", "shard4"],
          [(p, 16*p/1000, 8*p/1000, 4*p/1000)
           for p in range(0, 2001, 100)])
    intervals = {str(k): finite_population_interval(k) for k in [0, 1, 4, 7, 10]}
    assert intervals["0"][1] == 142 and intervals["7"][0] == 172
    p_upper = float(beta.ppf(.95, 19, 182))
    cutoff = max(k for k in range(201) if binom.cdf(k, 200, .8) <= .05)
    alternatives = np.linspace(0, .8, 80001)
    detectable = max(p for p in alternatives if binom.cdf(cutoff, 200, p) >= .8)
    report = {"particle": particles, "hypergeometric": intervals,
              "binomial_upper_18_of_200": p_upper,
              "one_stratum_miss": (63/64)**160,
              "empty_strata_expectation_upper": 16*(63/64)**160,
              "binomial_power": {"n": 200, "null_p": .8, "cutoff": cutoff,
                                 "power": .8, "alternative_max": float(detectable)},
              "contact": contact_example(), "gaussian_score": gaussian_score_example()}
    (DATA / "calculations.json").write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
