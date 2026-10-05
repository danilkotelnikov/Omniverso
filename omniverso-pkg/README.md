# omniverso-pkg

One directory you copy to the Xeon Gold host and drive with five commands.
Every stage is resumable and writes machine-readable status to
`status/<stage>.json`. A rerun with `state=done` skips; a rerun with
anything else picks up at the last checkpoint. Pass `--fresh` to force
a restart from scratch.

## The five commands

```
./run.sh setup       # build the container on the target host
./run.sh data        # fetch and clean the PDB corpus
./run.sh train       # base-model training with atomic checkpoints
./run.sh finetune    # fine-tune from the train checkpoint
./run.sh test        # nine-gate calibration and falsifier suite
```

Also: `./run.sh --list`, `./run.sh --status <verb>`, `./run.sh --help`.

## What each command needs

| Verb | Reads | Writes | Requires |
|------|-------|--------|----------|
| setup | `container/omniverso.def`, `container/requirements.lock` | Container image, `container/BUILD-RECORD.json`, `status/setup.json` | Root on the host (apptainer `--fakeroot` or `sudo`; docker daemon access). NOT possible in this packaging sandbox — the sandbox refuses; see `harness-ledger.jsonl:pkg-container-001`. |
| data | `config/data.yaml` | `data/pkg-data/clean/*.cif`, `data/pkg-data/manifest.json`, `status/data.json` | Network to `files.rcsb.org` and `data.rcsb.org` (both on the sandbox allowlist). Resumable at PDB-id granularity. |
| train | `config/train.yaml` | `checkpoints/train/latest.json`, `logs/train_loss.jsonl`, `status/train.json` | GPU on the target. `--dry-run` computes memory arithmetic and refuses configs that overflow 2×A100-40GB minus a 2 GiB safety margin. |
| finetune | `config/finetune.yaml`, `checkpoints/train/latest.json` | `checkpoints/finetune/latest.json`, `logs/finetune_loss.jsonl`, `status/finetune.json` | Same as `train`. Refuses (exit 2) if the base checkpoint is absent. |
| test | `.xtalk/regression-*.py`, values in `stages/05_test.py` | `status/test.json` | Nothing. Runs stdlib-only on any host. `--self-test` plants a defect per gate and confirms every gate flips. |

## Two backends

`config/*.yaml: backend.name` picks between:

- `toy` — a stdlib CPU regression that exercises the atomic checkpoint,
  the killable signal handler, and the resume path without needing torch.
  Used in this sandbox to prove `train` and `finetune` resume cleanly
  after `SIGKILL`.
- `torch` — the real training loop. Imports torch lazily; refuses (exit 2)
  if the wheel is absent. The full DDP loop and grad-accumulation
  schedule land on the Xeon.

## Ran here, blocked-on-Xeon

- **Ran here.** `train --dry-run` (both accept and refuse paths); `train`
  and `finetune` on the toy backend, with SIGKILL-then-resume verified;
  `04_cycle.py` including the anti-collapse ablation on synthetic data;
  `05_test.py` in both production and `--self-test` modes.
- **Blocked on Xeon.** The container build (no daemon in the sandbox —
  measured, `harness-ledger.jsonl:pkg-container-001`); every GPU memory,
  throughput, or DDP number (registered as `unmeasurable_here` in the
  ledger, mechanically un-closable as `held` from this host).

## Harness

Every design change ships with a self-declared prediction in
`../harness-ledger.jsonl`. Every claim about A100 memory or GPU
throughput uses `signal_available: unmeasurable_here`, which the CLI
mechanically refuses to score as `held` from this host. Run
`python3 ../tooling/harness/control.py review` for the current verdict
across all entries; it must exit 0.

## What is novel and what is not

The generator-plus-independently-weighted-scorer topology is the
published state of the art (BoltzProt-1, bioRxiv 2026,
doi:10.64898/2026.06.23.733997) and is NOT novel here. What IS novel
is the multi-cycle scorer retraining loop with a first-class,
config-selectable anti-collapse switch, and the calibration-and-
decision-rule separation that makes each contribution measurable.
See `../decisions.jsonl` (commits `7424eb6`, `e938ede`) for the
verified comparators and their denominators.
