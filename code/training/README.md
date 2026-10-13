# Cycle 1 training code

This code trains an autoencoder from scratch, then trains a flow denoiser from
scratch on its frozen encoder. The data are synthetic in the smoke test. There is
no model-quality evaluation, no generation and no comparison in this cycle.

`SPECIFICATION.md` in this directory states every definition and value the code
implements: architecture, losses, precision, budget rule, storage contract,
checkpoint rule, seed rule and the decided items. No released weights are loaded.
No code or weights of any competitor model are used. Nothing outside this directory
is needed to read or run the code.

## Files

- `SPECIFICATION.md`: the definitions and values, and the differences from the parameter lock.
- `train.py`: entry point. Storage guard, data, the two stages, the update loop,
  checkpoints, logs and the run card.
- `models.py`: autoencoder, denoiser, flow path and loss.
- `data.py`: synthetic complexes, shard reader, length-bucket sampler.
- `precision.py`: autocast policy, FP32 islands, TF32 switches.
- `configs/`: `reference_2gpu.json` (lock values), `smoke_local.json` (reduced,
  local), `smoke_node.json` (reference size, two GPUs).
- `tests/`: CPU tests with plain asserts. Each prints PASS or FAIL.
- `scripts/env_fox2.sh`: exports every cache and temporary path under the storage root.
- `scripts/launch_pair.py`: two local ranks with an env:// rendezvous. Used on
  Windows because `torch.distributed.run` fails on the local wheel (no libuv).
- `container/omniverso_train.def`: Apptainer definition. Build it only on a
  networked build host, after the build is approved. Not built in cycle 1.

## Local checks (Windows, PowerShell)

Before each Python run, set the storage root and the caches. Nothing may be written
to the home directory. The local storage root is the directory `scratch/smoke-local`
next to the repository directory. Use `<repository-parent>/scratch/smoke-local`. `train.py` computes this path from its own location; the storage guard is unchanged.

```powershell
function Set-SmokeEnv {
    # Run from code/training:
    $root = [IO.Path]::GetFullPath((Join-Path (Get-Location) '..\..\..\scratch\smoke-local'))
    New-Item -ItemType Directory -Force -Path "$root\cache", "$root\tmp" | Out-Null
    $env:OMNIVERSO_ALLOWED_ROOT = $root
    $names = 'TORCHINDUCTOR_CACHE_DIR','TRITON_CACHE_DIR','CUDA_CACHE_PATH','TORCH_HOME','XDG_CACHE_HOME','HF_HOME','PIP_CACHE_DIR','APPTAINER_CACHEDIR','SINGULARITY_CACHEDIR','PYTHONPYCACHEPREFIX'
    foreach ($name in $names) {
        $path = "$root\cache\$($name.ToLower())"
        New-Item -ItemType Directory -Force -Path $path | Out-Null
        [Environment]::SetEnvironmentVariable($name, $path, 'Process')
    }
    foreach ($name in 'TMPDIR','TMP','TEMP','APPTAINER_TMPDIR') {
        [Environment]::SetEnvironmentVariable($name, "$root\tmp", 'Process')
    }
    $env:PYTHONDONTWRITEBYTECODE = '1'
}
Set-Location code/training  # start at repository root
foreach ($test in Get-ChildItem tests\test_*.py) { Set-SmokeEnv; py -3 -B $test.FullName; if ($LASTEXITCODE) { break } }
Set-SmokeEnv
py -3.11 train.py --config configs\smoke_local.json --stage ae --device cuda --output-name local-cuda-nm
Set-SmokeEnv
py -3.11 train.py --config configs\smoke_local.json --stage denoiser --device cuda --output-name local-cuda-nm --ae-checkpoint runs\local-cuda-nm\ae\checkpoint_00000020.pt
Set-SmokeEnv
py -3.11 scripts\launch_pair.py --config configs\smoke_local.json --stage ae --device cpu --backend gloo --output-name local-gloo-nm --max-wall-seconds 300
Set-SmokeEnv
py -3.11 scripts\launch_pair.py --config configs\smoke_local.json --stage denoiser --device cpu --backend gloo --output-name local-gloo-nm --ae-checkpoint runs\local-gloo-nm\ae\checkpoint_00000020.pt --max-wall-seconds 300
```

The same environment in Git Bash, for the test files only:

```bash
root="$(cd .. && pwd)/scratch/smoke-local"  # start in repository root
mkdir -p "$root/cache" "$root/tmp"
export OMNIVERSO_ALLOWED_ROOT="$root" PYTHONDONTWRITEBYTECODE=1
for n in TORCHINDUCTOR_CACHE_DIR TRITON_CACHE_DIR CUDA_CACHE_PATH TORCH_HOME XDG_CACHE_HOME HF_HOME PIP_CACHE_DIR APPTAINER_CACHEDIR SINGULARITY_CACHEDIR PYTHONPYCACHEPREFIX; do
  mkdir -p "$root/cache/${n,,}"; export "$n=$root/cache/${n,,}"; done
for n in TMPDIR TMP TEMP APPTAINER_TMPDIR; do export "$n=$root/tmp"; done
cd code/training
for t in tests/test_*.py; do py -3 -B "$t" || break; done
```

The local GPU run is limited to one hour in total and the CPU checks to 15 minutes.
Each stage has a 1,500-second ceiling. A single process doubles the accumulation
of the two-process profile, so the update still uses 48 complexes.

## Node run

Node deployment and inventory scripts are omitted. The environment/storage guard helper is retained unchanged because it is a test dependency. No node run is claimed.

## Data

The real-data manifest has schema 1 and a `shards` list. Each entry has `file` and
`sha256`. Files must lie under the manifest directory. Each shard is an NPZ with:
`atom37` float32 [N,37,3] in Angstrom, `atom_mask` bool [N,37], `aatype` int8 [N],
`chain` int16 [N], `residx` int32 [N], `offsets` int64 [C+1] and `complex_id` Unicode
[C]. Offsets start at zero, increase, and end at N. Each complex has unique
(chain, residx) pairs and a present C-alpha at atom index 1. The reader reads every
shard into memory once per rank, so the total shard size must fit the host ceiling.
Synthetic smoke inputs use the same manifest and reader.

Shards remain in Angstrom. `centre_atoms` centres present atoms in FP32 in
Angstrom, then multiplies by `NM_PER_ANGSTROM = 0.1`; missing and padded atoms stay
zero. Encoder coordinate features, decoder coordinate inputs and outputs, flow
states and coordinate target velocities are in nm. AE reconstruction and
coordinate flow losses are in nm squared. The shard reader and the synthetic
constants 0.7 and 0.15 (toy Angstrom values) are unchanged.

## Precision

Parameters, accumulated gradients, losses, coordinates, output heads, the optimizer
and EMA are FP32. The trunk matmuls run in BF16 under autocast. Attention runs in
BF16 with the softmax accumulated in FP32 inside the kernel. The sequence and pair
residual streams stay FP32. LayerNorm runs in FP32. TF32 is off by default and the
choice is recorded in the run card.

FP32 covers centring before multiplication by 0.1, unit conversion, noise,
interpolation and distance calculation. Independent coordinate noise has standard
deviation 1 nm; one shared translation per complex has standard deviation 0.2 nm
(2 Angstrom) per axis. Noisy pair distances stay in nm and are bucketized against the
midpoints of the unchanged Angstrom centres (1 to 30), converted once to nm by
multiplication; a distance equal to a midpoint goes to the lower bin. The latent path remains unit Gaussian with the 0.01 AE
penalty and no latent standardisation.

## Cache, checkpoints and resume

A latent cache needs canonical encoder input. Rotation or crop before encoding is
refused. Cached latents are FP16 on disk and FP32 when read. Each cache records the
encoder, data and code hashes (including `models.py`), precision settings and the
fixed coordinate contract. The encoder receives Angstrom shards and converts
centred coordinates once to nm in FP32. A cache from another coordinate unit has
a different identity and is never reused; a mismatched cache contract is refused.

Checkpoints are written only after a completed optimizer, EMA and scheduler
boundary. Rank 0 writes the model, optimizer, EMA, scheduler, step and cursor. Every
rank writes its RNG state. The model file is written last. The last three
checkpoints and any checkpoint named by a run card are kept. Resume requires the
same stage, configuration, device type, world size and coordinate contract. Both
resume and the frozen-AE load refuse a missing or different coordinate contract
before weights are loaded. Checkpoints made before this revision lack the contract
and are refused: retrain both stages. No unit hyperparameter is added to configs.

## Run evidence

Run cards record tensor counts, file hashes, resolved paths, overrides, devices,
precision, storage estimates and timing. The GPU timing uses CUDA events. The
collective time is an upper bound on exposed communication. A failed run
writes a failure record under `failures/`. Existing run evidence requires `--resume` or a new `--output-name`.

Run cards and checkpoint payloads contain this `coordinate_contract`:

```json
{"coordinate_unit": "nm", "nm_per_angstrom": 0.1, "translation_noise_nm": 0.2, "distance_bins": "30 centres, 1 to 30 Angstrom after conversion", "reconstruction_metric": "per-coordinate RMSE in Angstrom = 10*sqrt(MSE in nm^2)"}
```

Every ten successful updates, and at the final partial window, `METRICS` logs keep
the existing sum keys and add the successful and skipped update counts. AE windows
add `coordinate_rmse_angstrom`, `sequence_cross_entropy` and the unweighted
`latent_penalty`; denoiser windows add mean `x_loss` (nm squared) and `z_loss`.
These records are persisted at each boundary in the run card's `metric_windows`.
Skipped updates are excluded; sums are reduced across DDP ranks and divided by
the successful-update count. AE RMSE is `10 * sqrt(mean reconstruction MSE in
nm^2)`, taking the root after that division. This is per-coordinate RMSE in
Angstrom. Atom RMSD would be `10 * sqrt(3 * mean MSE)`, or `sqrt(3)` times that
metric. The autoencoder also returns per-complex `coordinate_rmse_angstrom`.

## Status in cycle 1

- CPU tests: twelve test scripts plus the shared helper reportedly exit 0 on the nm revision (2026-10-12; historical logs omitted).
- Local GPU run (reduced configuration, one process): both stages finish 20 updates
  (reported 2026-10-12; historical logs omitted).
- Local two-rank CPU run with gloo (reduced configuration): both stages finish 20
  updates through `launch_pair.py` (historically reported).
- Reference-size timing on two A100 cards: not measured. Node deployment scripts are omitted from this snapshot. The budget in lock v2 section 6 waits for those numbers.
- Reference-size memory probes on the local 8 GB card were taken before the nm revision;
  shapes and counts are unchanged.
- Container: not built. Build only on a networked host, after the owner approves.
