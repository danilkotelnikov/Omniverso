# Code

This directory holds the code of Omniverso as it exists today: the cycle-1 training code, a data package, the numerical checks of four propositions, the tools that index and pack these research components. Each part runs from its own directory and has its own README and status.

The model is an unconditional substrate: an autoencoder, then a flow denoiser, both trained from scratch. No released weights are loaded. No model has been trained, and no node timing and no quality result exist.

## Layout

| Directory | What it is | Language, dependencies |
|---|---|---|
| `training/` | Cycle-1 training code: autoencoder and denoiser, data reader, precision policy, update loop, checkpoints, run cards, CPU tests, node scripts, container definition. Reference for every value: `training/SPECIFICATION.md`. | Python 3.11, PyTorch 2.11 |
| `data/` | Fetch of antibody-antigen entries from the RCSB PDB, cleaning, duplicate removal, temporal and leakage split (T\* = 2025-01-01). Offline tests. | Python 3.11, Biopython; pytest for the tests |
| `numerics/` | Four written proofs and the scripts that check them numerically, plus five regression scripts for counterexamples. | Python 3.11, NumPy, SciPy, pandas |
| `tools/` | `make_manifest.py` (SHA-256 index), `make_package.py` (code package ZIP), `run_tests.py` (test runner and logs), `run_local_smoke.py` (reduced local runs), `test_tools.py`. | Python 3.11 |

Outside `code/`: `tooling/verify_numerics/` holds the two numerical gate scripts. Node administration and Lean sources are not included in this snapshot.

## Run the tests

Run from the repository root.

| Part | Command | Result recorded in |
|---|---|---|
| `training/` | `py -3 code/tools/run_tests.py` (twelve test scripts plus one shared helper, CPU) | `training/TEST-LOG.txt` (the command overwrites it; add `--log <path>` to keep it) |
| `data/` | `py -3 -B -m pytest -q code/data` or `py -3 code/tools/run_tests.py --suite data` | `data/TEST-LOG.txt` |
| `numerics/` | `py -3 code/tools/run_tests.py --suite numerics` (five regression scripts and the fast gate, seconds) | `numerics/RUN-LOG.txt` |
| `tools/` | `py -3 -B -m pytest -q code/tools/test_tools.py` or `py -3 code/tools/run_tests.py --suite tools` | `tools/TEST-LOG.txt` |

The four long scripts `numerics/verify-p1.py` to `verify-p4.py` take about 12 minutes together and are run by `py -3 tooling/verify_numerics/verify_math.py`. The reduced local GPU and two-rank runs of the training code are made by `py -3 code/tools/run_local_smoke.py` (up to one hour) and recorded in `training/LOCAL-RUNS.txt`.

## Build the code package

```bash
py -3 code/tools/make_manifest.py --out <dir> code manuscript/figures/src   # index only
py -3 code/tools/make_package.py <dir>                                       # ZIP with the index
```

The ZIP `Omniverso code package.zip` holds `code/`, `manuscript/figures/src/` and `manuscript/build/`, and the two index files `MANIFEST.sha256` and `MANIFEST.json` at its top level. It leaves out `__pycache__`, `.pytest_cache`, `*.pyc`, every `out/` and `runs/` directory, every `*.docx` file and any file under a storage root. Entries are sorted and carry a fixed time, so the same files give the same index.

## Storage rule

All training files live under the storage root on the node, `/mnt/fox2/omniverso`. The node storage guard is retained as implemented.

- `training/train.py` refuses any storage root outside `/mnt/fox2` and outside the local smoke root (`scratch/smoke-local`, next to the repository directory). `training/scripts/env_fox2.sh` exports every cache and temporary path under the root and sets `OMNIVERSO_ALLOWED_ROOT`. Source it before any run on the node.
- `data/` stages refuse (exit code 2) any path outside `OMNIVERSO_ALLOWED_ROOT` when that variable is set. Pass `--root` below the storage root.
- `tools/run_tests.py` puts the storage root and every cache under the smoke root, so no test writes to the home directory.
- Nothing in this directory downloads weights or datasets. The data stage contacts the RCSB only when it is started in web mode, and no test does.

## Status

| Part | Implemented and tested locally | Not measured on the node | Not done |
|---|---|---|---|
| `training/` | Yes. Twelve CPU test scripts plus the shared helper exit 0 (2026-10-12). One reduced GPU run and one reduced two-rank CPU run finish 20 updates in both stages. Counts: 255,873,676 (autoencoder) and 153,102,091 (denoiser) parameters. | Update time, memory and communication at reference size on two A100 cards. | The container is not built. No trained model. No evaluation of model quality. |
| `data/` | Yes. 51 offline tests pass (2026-10-12). | Throughput and run time on the node. | No real entry fetched. No A1, A3, A4 or exact A2 split. No shard writer for the training code. |
| `numerics/` | Five regression scripts and the fast gate exit 0 (2026-10-12). | not applicable | The four long scripts were not re-run; their saved output comes from earlier runs. |
| `tools/` | Yes. Six tests pass; a test package was built, extracted and tested. | not applicable | The final ZIP is built later, when the figure sources are final. |

"Implemented and tested locally" means the code exists and its tests pass on the development machine (Windows, Python 3.11.9, PyTorch 2.11.0+cu128). It does not mean the code has run on the node, on real data, or at the reference size.

## Snapshot scope

This private working snapshot omits node administration, historical test logs and raw datasets/checkpoints. The data configuration has an empty live-fetch roster; packaged tests provide synthetic offline fixtures. Scientific implementations and numerical settings are unchanged. Historical status above is reported from the source documentation, not fresh benchmark evidence. Test commands create new logs; use `--log <path>` to keep those outside the snapshot. The code ZIP alone is not the complete manuscript rebuild bundle: reference.docx, bibliography, assets and figure outputs are distributed separately.
