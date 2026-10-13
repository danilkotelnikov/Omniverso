# Data package

This package fetches antibody-antigen entries from the RCSB PDB, cleans them, removes duplicates and splits them by deposition date. It has two stages and a small library. Nothing in it trains a model. Everything runs from this directory with Python 3.11, Biopython and the standard library. Nothing outside this directory is needed.

It does not write the training shards. The training code reads NPZ shards (`../training/SPECIFICATION.md`, section 9). This package writes a record manifest and mmCIF files. No converter from one to the other exists yet.

## Inputs and outputs

| Stage | Reads | Writes (under `--root`) |
|---|---|---|
| `stages/01_data.py --source web` | `config/data.yaml`; the two RCSB endpoints named in it | `cache/<PDBID>.cif`, `.partial/<PDBID>.done`, `manifest.json`, `status/data.json` |
| `stages/01_data.py --source local` | `manifest.json`, `cache/*.cif` | nothing (checks only) |
| `stages/01b_split.py` | `config/split.yaml`, `manifest.json`, `cache/*.cif` | `splits.json`, `status/split.json` |

The manifest has one record per fetched entry: identifiers, dates, resolution, the SHA-256 of the file, chain lengths and labels, the antibody and antigen chains, optional CDR ranges and the duplicate verdict. `splits.json` lists the training records, the kept test records and one verdict per test record.

## Layout

| Path | Purpose |
|---|---|
| `stages/01_data.py` | Fetches metadata and mmCIF files, labels chains, applies the resolution ceiling, removes duplicates, writes `manifest.json`. The `local` mode verifies a bundle without the network. |
| `stages/01b_split.py` | Applies the temporal cutoff T\* and the local leakage checks, writes `splits.json`. |
| `lib/config.py` | Reader for the YAML subset the configuration files use (standard library only). Applies the storage guard. |
| `lib/pdb_fetch.py` | The two RCSB requests, with retries and atomic file writes. |
| `lib/clean.py` | Chain sequences, length-based chain labels, optional IMGT CDR ranges (ANARCI), duplicate rule. |
| `lib/split.py` | Temporal rule, antibody-chain identity, C-alpha distance-histogram similarity. |
| `lib/status.py` | Atomic `status/<stage>.json` files. |
| `config/data.yaml` | Endpoints, resolution ceiling, duplicate threshold, an empty live-fetch roster (offline example). |
| `config/split.yaml` | T\*, the four registered leakage axes, and the thresholds of the two local checks. |
| `tests/` | Offline tests with synthetic structures. |

## Commands

All relative paths of the configuration are placed under `--root`. On the node, `--root` must lie under the storage root `/mnt/fox2/omniverso`. The node storage guard remains unchanged.

```bash
cd code/data
py -3 stages/01_data.py --source local --root /mnt/fox2/omniverso/data   # verify, no network
py -3 stages/01b_split.py              --root /mnt/fox2/omniverso/data
```

Add `--limit N` to the web mode to process only the first N entries. A rerun of the web mode makes no request for a record whose marker and cached file are intact. Exit codes are listed at the top of each stage file.

Storage rule: if the environment variable `OMNIVERSO_ALLOWED_ROOT` is set, both stages refuse (exit code 2) any path outside it. `../training/scripts/env_fox2.sh` sets it on the node. If it is unset, no check is made, so source that script first.

## Tests

```bash
cd code/data
py -3 -B -m pytest -q                              # 51 tests; needs pytest (PyYAML is optional)
py -3 code/tools/run_tests.py --suite data         # from the repository root; rewrites TEST-LOG.txt
```

No test contacts the network and none downloads anything. The web mode runs against `tests/synthetic.py`, which serves synthetic entries in place of the two RCSB endpoints. The tests cover:

- the manifest and its digest, the resume markers, the resolution ceiling and the failure exit codes;
- the verification of a damaged bundle, the retry rules of the HTTP helper and the storage guard;
- the temporal rule at T\*, a planted near-duplicate and an unrelated record;
- the agreement of `config/split.yaml` with the registry.

The optional registry-consistency test skips with a stated reason because the internal dataset registry is not distributed. All operative split values remain in `config/split.yaml` and the tables below.

## Split rule

`config/split.yaml` retains the source project's registered split settings. They are listed below so this package does not require the internal registry document.

| Item | Value |
|---|---|
| T\* | 2025-01-01 by PDB initial deposition date. A record deposited on or after T\* is in the holdout (test set); an earlier record is a training record. |
| A1 antigen sequence | MMseqs2, identity at least 0.40, coverage at least 0.80 |
| A2 antigen structure | Foldseek, TM-score at least 0.50, coverage at least 0.80 |
| A3 epitope residue set | Jaccard at least 0.30 over the 4.5 A contacting residues |
| A4 CDR-H3 | MMseqs2 over IMGT 105 to 117, identity at least 0.80, coverage at least 0.80 |

The package does not run MMseqs2 or Foldseek, so none of the four axes is evaluated exactly. It runs two local checks, and the split output states which axis each one stands in for.

| Local check | What it computes | Threshold | Stands in for |
|---|---|---|---|
| `antibody_identity` | Positional identity of the concatenated antibody chains | 0.90 | none (a duplicate guard; the registry does not use whole-antibody identity) |
| `fold_proxy` | Cosine similarity of C-alpha distance histograms, 1 A bins from 0 to 40 A | 0.98 | A2 |

The two thresholds are planning values of this package. They were not re-measured. On synthetic coils the fold proxy gives 0.96 for two unrelated compact chains, close to the threshold, so it separates a copy from a different fold but not two unrelated compact folds.

The registry removes a leaking component from the training side. This package drops the leaking test record instead, and `splits.json` names the first training record that leaks.

## Status

| Part | Status |
|---|---|
| `01_data.py`, web mode | Implemented. Tested offline against synthetic RCSB responses (source-reported; historical logs omitted). No real entry has been fetched. |
| `01_data.py`, local mode | Implemented and tested, including a changed file, a missing file and an edited manifest. |
| `01b_split.py` | Implemented and tested on synthetic structures. No real data was split. |
| IMGT numbering in `lib/clean.py` | Implemented, never run. ANARCI is not installed here, so no CDR range is written. |
| Axes A1, A3, A4 and the exact A2 | Not implemented. They need MMseqs2, Foldseek and a contact annotation on the node. |
| NPZ shard writer for the training code | Not implemented. |
| Node run | Not done. |

## Limits

- This distribution replaces the live fetch roster with `web.entries: []`. It supplies no target list. Synthetic offline fixtures remain in `tests/synthetic.py`; run the tests to exercise the pipeline without network calls.
- Chain labels depend on length alone. A 240-residue antigen is labelled `likely_antibody`.
- The thresholds 0.90 and 0.98 have no calibration on real structures.
- The duplicate rule compares sequences position by position without alignment.
