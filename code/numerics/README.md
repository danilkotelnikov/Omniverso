# Numerical checks of four propositions

This directory holds the written proofs of four propositions about components of the later system, and the scripts that check them numerically. None of these components exists in the cycle 1 code. The scripts do not touch the model in `code/training`. They test mathematical statements on small synthetic problems, and they say nothing about the quality of any model.

## Files

| File | What it is |
|---|---|
| `prop_statements.md` | The four statements as first written, before any proof. The proofs record where a statement was wrong and how it was corrected. No script reads this file; the proofs and `verify-p4.py` name it, and it is here, next to them. |
| `proof-p1.md` to `proof-p4.md` | The proof of each proposition, with the verdict and the corrected statement. |
| `verify-p1.py` to `verify-p4.py` | Numerical verification of each proposition. A failed check raises an error. |
| `verify-p2.json`, `verify-p3.json`, `verify-p4.json` | Saved output of earlier runs of the three scripts that write one. `tooling/verify_numerics/check_numerics.py` reads them. They were not regenerated in this assembly. Running a script overwrites its file. |
| `operating-scale.json` | Input of `verify-p3.py`: the interface size (20 and 10 residues) and valences, marked as illustrative. |
| `regression-*.py` (five files) | One short script per counterexample that must stay valid. Each exits 0 when the counterexample still fires. |

## What each script checks

| Script | Proposition | Check |
|---|---|---|
| `verify-p1.py` | P1: non-collapse and predictive sufficiency of the interface predictor | The corrected lower bound on the smallest eigenvalue of the batch covariance holds on random batches and is attained by a diagonal adversary. The bound as first stated fails when the product of dimension and variance tolerance exceeds 1. A sweep over realistic dimensions and batch sizes. The excess-risk bound on a discrete chain, with its mutual-information term. Writes `verify-p1-sweep.csv` (uses pandas) |
| `verify-p2.py` | P2: correctness and finite-particle bias of twisted sequential Monte Carlo | A one-dimensional Gaussian problem with closed-form normaliser and moments. Runs the algorithm with threshold-triggered multinomial resampling, sweeps the particle count over replicates, and compares the empirical bias with the bound. Writes `verify-p2.json` |
| `verify-p3.py` | P3: entropic unbalanced contact objective | Uniqueness of the minimiser from different starts, the regularisation gap `0 <= OT_eps - OT_0 <= eps H`, the rounding bound, and a size scan over interface sizes. Reads `operating-scale.json`. Writes `verify-p3.json` |
| `verify-p4.py` | P4: prospective validity of the designable call (conformal risk control) | False-designable rate under exchangeability, the degradation under covariate shift with density ratio at most M, and exact control with the weighted procedure, over calibration sizes 100 to 2000. Writes `verify-p4.json` |
| `regression-p2t3-sol.py` | P2 | Counterexample to the first constant of the bias theorem: a lower bound of 0.1321 on the bias against an a-priori bound of 0.0423, plus a small Monte Carlo run (128 replicates) |
| `regression-p2res-systematic.py` | P2 | Systematic resampling has positively correlated offspring counts (covariance +1/4 for four particles), so it is not negatively associated |
| `regression-p3b-countmeasure.py` | P3 | With a count-measure entropy the regularisation gap turns negative; only the relative form restores the sign |
| `regression-comp-selection.py` | Composition | The risk of the best-scoring of N candidates tends to 1 - e^-1, not to 1/N |
| `regression-alg01-alg03.py` | P2 | The log of an unbiased estimator is biased low; the normaliser increment must carry the previous weights when resampling is skipped (exact enumeration, bias 0.125) |

All random draws use fixed seeds (`numpy.random.default_rng` with a stated seed), so a rerun on the same NumPy version repeats the numbers.

## Run

Run the following commands from the repository root. Each script finds its inputs next to itself and writes its outputs next to itself.

```bash
py -3 code/numerics/regression-comp-selection.py         # seconds
py -3 code/numerics/verify-p1.py                         # minutes
py -3 code/tools/run_tests.py --suite numerics           # five regression scripts and the fast gate; rewrites RUN-LOG.txt
```

The repository gates read this directory:

```bash
py -3 tooling/verify_numerics/check_numerics.py --quick  # 15 invariants, about 1 s
py -3 tooling/verify_numerics/check_numerics.py          # 50 invariants, also reads the saved verify-p*.json
py -3 tooling/verify_numerics/verify_math.py --fast      # regressions and the quick gate
py -3 tooling/verify_numerics/verify_math.py             # adds the four long scripts (about 12 minutes)
```

Dependencies: Python 3.11, NumPy, SciPy (`verify-p3.py`) and pandas (`verify-p1.py`). On a Windows console with a legacy code page, set `PYTHONUTF8=1` so that the section sign in the messages prints correctly.

## Run time

The four `verify-p*.py` scripts take about 12 minutes together on a workstation (stated in `tooling/verify_numerics/verify_math.py`; not re-measured). Each regression script takes about one second. The four long Monte Carlo scripts have no quick option and were not run in this assembly.

## Status

| Item | Status |
|---|---|
| Five regression scripts | Run on 2026-10-12: all exit 0 (source-reported; historical log omitted). |
| `check_numerics.py --quick` | Run on 2026-10-12: exit 0, 15 invariants (source-reported; historical log omitted). |
| `check_numerics.py` with the saved JSON | Run on 2026-10-12: exit 0, 50 invariants (source-reported; historical log omitted). |
| `verify-p1.py` to `verify-p4.py` | Not run in this assembly. The saved `verify-p*.json` come from earlier runs. |
| Proofs | Written, not machine-checked. `proof-p2.md` still carries two passages on the effective-sample-size surrogate (about lines 537 to 545 and 587 to 593) that its own later text withdraws (line 321). Its first constant for the bias bound is refuted by `regression-p2t3-sol.py`. |
