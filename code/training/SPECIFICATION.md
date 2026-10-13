# Specification of the cycle 1 training code

This file states every definition and value that the code in this directory implements. It was condensed from the parameter lock of cycle 1 (Parameter Lock v2) and checked against the code, file by file. The code is the authority for what runs. A value that the lock does not state is marked as such in section 17.

Labels follow the project convention. `calculated` is derived from stated inputs, `assumed` is a chosen setting, `defined` is a definition, `observed` is a measurement made by a stated run. No node timing and no training result exists. Nothing in this file is a quality claim about a model.

## 1. Scope

The code trains two networks from scratch, one after the other.

| `--stage` | What is trained | Input |
|---|---|---|
| `ae` | Autoencoder: encoder and decoder | Synthetic or real shards |
| `denoiser` | Flow denoiser, on the frozen encoder of the autoencoder checkpoint | Same shards, latents from the frozen encoder |

The model is an unconditional substrate. It has no antigen, hotspot, format or motif input. No released weight is loaded; a checkpoint is accepted only if it carries the origin tag `omniverso-cycle1-own-training`. The cycle contains no fine-tuning, no validation pipeline, no generation, no steering, no competitor run and no judge model. Later comparisons with other groups use published numbers only. Losses on synthetic data measure training behaviour and nothing else.

All runtime files belong under the storage root: `/mnt/fox2/omniverso` on the node, `<repository parent>/scratch/smoke-local` for the local checks (section 10).

## 2. Data and notation

`B` is the number of complexes in a microbatch. `L` is the padded length of the length bucket. Every mask excludes padding. The shapes below are the reference shapes.

| Field | Type | Shape | Meaning |
|---|---|---|---|
| `atom37` | float32 | [N, 37, 3] | Coordinates in Angstrom, 37 atom slots per residue. Slot 1 is the C-alpha atom |
| `atom_mask` | bool | [N, 37] | Atom present. Slot 1 is present for every residue |
| `aatype` | int8 | [N] | Residue category 0 to 20 (21 classes) |
| `chain` | int16 | [N] | Chain index |
| `residx` | int32 | [N] | Residue index within the chain. The pair (chain, residx) is unique in a complex |
| `offsets` | int64 | [C+1] | Row ranges of the C complexes in the concatenated arrays |
| `complex_id` | Unicode | [C] | Unique identifier |

Shards and the data contract remain in Angstrom. The centroid of a complex is the mean of its present atom coordinates. `centre_atoms` performs masked centring in FP32 in Angstrom, then multiplies by `NM_PER_ANGSTROM = 0.1`; a missing or padded atom is zero. Encoder coordinate features, decoder coordinate inputs and outputs, flow coordinate states and target velocities are in nm. Reconstruction and coordinate flow losses are in nm squared. Each model entry reads the original Angstrom batch and converts once; the shard reader performs no conversion. Synthetic constants 0.7 and 0.15 remain toy values in Angstrom. The coordinate state of the flow is the centred C-alpha position (3 numbers per residue). The latent state has 8 numbers per residue. The flow state has 11 numbers per residue (`defined`).

## 3. Architecture

Reference sizes come from `configs/reference_2gpu.json`. All sizes are `assumed`.

| Component | Reference shape or operation |
|---|---|
| Encoder input | B x L x 169: centred nm coordinates 111 (37 x 3), atom mask 37, category one-hot 21 |
| Encoder projection | Linear 169 to 768, plus Linear 256 to 768 on the sinusoidal residue-index encoding |
| Encoder trunk | 12 sequence blocks, width 768, 12 heads of width 64, learned constant condition vector of width 256 |
| Encoder output | B x L x 8, deterministic, FP32 (Linear 768 to 8 outside autocast) |
| Decoder input | B x L x 11: centred C-alpha in nm (3) and latent (8). Linear 11 to 768 plus index encoding as above |
| Decoder trunk | 12 sequence blocks, width 768, 12 heads, learned constant condition of width 256 |
| Decoder outputs | Coordinates in nm, B x L x 37 x 3 (Linear 768 to 111) and residue logits B x L x 21 (Linear 768 to 21), both FP32 outside autocast |
| Denoiser input | Linear 11 to 768 on the concatenated state, plus Linear 256 to 768 on the index encoding |
| Time and condition | Two sinusoidal encodings of width 256, one for `1000 t_x` and one for `1000 t_z`, concatenated (512), then Linear 512 to 256, SiLU, Linear 256 to 256 |
| Pair distance feature | Distance between the noisy C-alpha positions `x_t` in nm (FP32), assigned to the nearest of 30 centres evenly spaced from 1 to 30 Angstrom (one-hot), then Linear 30 to 256. The comparison runs in nm: the 29 midpoints of the Angstrom centres are multiplied once by 0.1, with the same multiplication that converts the coordinates, and a distance equal to a midpoint chooses the lower bin |
| Pair separation feature | Residue-index difference clipped to -128 to 128, shifted to 0 to 256; category 257 for residues in different chains. Embedding 258 x 128, then Linear 128 to 256 |
| Pair chain feature | Same-chain flag, Embedding 2 x 256 |
| Pair representation | B x L x L x 256, the sum of the three features, zero for padding |
| Denoiser trunk | 14 sequence blocks, width 768, 12 heads, pair width 256, no triangle layers |
| Velocity heads | Linear 768 to 3 (coordinates) and Linear 768 to 8 (latent), FP32 outside autocast |

The sinusoidal encoding of a value `v` at width `W` is `[sin(v f_k), cos(v f_k)]` for `k = 0 .. W/2 - 1`, with `f_k = exp(-k ln(10000) / (W/2 - 1))`. It is computed in FP32.

**Sequence block.** A block maps a condition vector (width 256) to six vectors of width 768: shift, scale and gate for attention, shift, scale and gate for the feed-forward layer. With `h` the sequence state and `m` the residue mask:

```
a  = LayerNorm(h) * (1 + scale1) + shift1
q, k, v = split(Linear 768 -> 2304 (a))                     # 12 heads of width 64
h  = (h + sigmoid(gate1) * Linear 768 -> 768 (Attention(q, k, v, bias))) * m
f  = LayerNorm(h) * (1 + scale2) + shift2
u, g = split(Linear 768 -> 6144 (f))                        # value and gate, 3072 each
h  = (h + sigmoid(gate2) * Linear 3072 -> 768 (SiLU(g) * u)) * m
```

The attention bias is zero in the autoencoder. In the denoiser it is `Linear 256 -> 12` (no bias term) applied to the pair representation, with a key mask of minus infinity for padding. After the last block the stack applies a LayerNorm and the mask. There is no dropout.

**Pair update.** In a layer with a pair update, before that layer's attention: `z = (z + MLP(z)) * pair_mask`, with `MLP = LayerNorm(256), Linear 256 -> 512, GELU, Linear 512 -> 256`. Section 14 lists which layers have one.

## 4. Parameter counts

The count test builds the modules on the meta device and sums the parameter tensors, so no reference-size storage is allocated. All values are `calculated`.

| Module | Parameters |
|---|---|
| One sequence block, without pair terms | 10,634,496 |
| Pair bias projection (256 x 12, per layer) | 3,072 |
| Pair update MLP (per layer with an update) | 263,424 |
| Encoder (input 130,560; index 197,376; condition 256; 12 blocks and final norm 127,615,488; latent head 6,152) | 127,949,832 |
| Decoder (input 9,216; index 197,376; condition 256; 12 blocks and final norm 127,615,488; coordinate head 85,359; residue head 16,149) | 127,923,844 |
| Autoencoder | 255,873,676 |
| Denoiser, pair update in every layer | 153,102,091 |
| Denoiser, pair update in every second layer | 151,258,123 |
| Denoiser, no pair update | 149,414,155 |

The denoiser total is: input 9,216; index 197,376; time MLP 197,120; separation embedding 33,024 and projection 33,024; chain embedding 512; distance projection 7,936; 14 layers and final norm 152,615,424; coordinate head 2,307; latent head 6,152. The reference denoiser of the earlier lock was about 159 M (`source-reported`). The reference denoiser here is 5,897,909 below 159,000,000. This implementation does not claim architectural or quality equivalence to that reference. A reduced configuration (`configs/smoke_local.json`: width 128, 2 layers per network) is used for the local checks.

## 5. Losses

All loss arithmetic is FP32. Let `R` be the number of residues of a complex and `P` its number of present atoms.

| Loss | Definition per complex |
|---|---|
| Reconstruction | MSE in nm squared: sum of squared coordinate errors over present atoms and 3 coordinates, divided by `3 P`. The target is the centred nm coordinates |
| Sequence | Cross-entropy of the 21 residue logits against the category, averaged over the `R` residues |
| Latent penalty | Mean squared latent value over the `R` residues and 8 numbers: `sum z^2 / (8 R)` |
| Autoencoder loss | `reconstruction + sequence + 0.01 * latent penalty` |
| Coordinate flow loss `L_x` | MSE in nm squared: sum of squared errors of the nm target velocity over residues and 3 coordinates, divided by `3 R` |
| Latent flow loss `L_z` | The same for the 8 latent numbers, divided by `8 R` |
| Flow loss | `1 * L_x + 1 * L_z` |

The latent penalty weight 0.01 is provisional (`assumed`). The decoder receives the true centred C-alpha positions, so the reconstruction loss measures the all-atom and residue-category recovery given the backbone positions and the latent.

The autoencoder returns the FP32 diagnostic `coordinate_rmse_angstrom = 10 * sqrt(reconstruction)` per complex. This is per-coordinate RMSE in Angstrom, because reconstruction divides by `3 P`. Atom RMSD would be `10 * sqrt(3 * reconstruction)`, which is `sqrt(3)` times the per-coordinate RMSE. Neither diagnostic performs an alignment. Latent standardisation remains unset; the latent path and its loss are unchanged.

## 6. Flow path

Noise is at time 0 and data is at time 1. For each complex, the two times `t_x` and `t_z` are drawn independently from the uniform distribution on [0, 1].

```
x_noise = eps_x + tau          eps_x ~ N(0, I) in nm per residue,  tau ~ N(0, 0.2^2 I_3) in nm, one tau per complex
z_noise = eps_z                eps_z ~ N(0, I) per residue
x_t = (1 - t_x) x_noise + t_x x_data        target velocity  x_data - x_noise
z_t = (1 - t_z) z_noise + t_z z_data        target velocity  z_data - z_noise
```

`x_data`, `x_noise`, `x_t` and the coordinate target velocity are in nm. Independent coordinate noise has standard deviation 1 nm per coordinate; `TRANSLATION_NOISE_NM = 0.2` gives a shared translation standard deviation 0.2 nm (2 Angstrom) per axis, identical across all residues of one complex. The combined marginal standard deviation is `sqrt(1.04)` nm. `z_data` is the latent of the frozen encoder in evaluation mode, computed live or read from the latent cache (section 11); latent noise remains unit Gaussian. The mixture over times that a later system may use is not known. Independent uniform times are used here.

## 7. Precision policy

| Item | Storage or arithmetic |
|---|---|
| Parameters and accumulated gradients | FP32 |
| Linear layers of the encoder, decoder and denoiser trunks | BF16 under autocast |
| Coordinate centring, unit conversion, noise, interpolation, distances | FP32, no BF16 coordinate cast; masked centring in Angstrom precedes multiplication by 0.1, and the bin boundaries are converted once from Angstrom to nm by multiplication |
| Coordinate, residue, latent and velocity output heads | FP32 outside autocast |
| LayerNorm | FP32 with autocast disabled |
| Attention | Scaled dot-product attention in the query dtype (BF16 under autocast); the softmax accumulates in FP32 inside the kernel. The additive bias is computed in FP32 and cast to the query dtype |
| Sequence and pair residual streams | FP32. The FP32 input projections, the FP32 chain embedding and the FP32 bias make both streams FP32 under autocast. The pair-feature projections themselves run as BF16 matrix products under autocast, and their sum is FP32 |
| Autoencoder loss, flow loss, latent penalty | FP32 |
| AdamW, gradient clipping, EMA | FP32 |
| Gradient reduction between ranks | FP32 sum by a communication hook (section 9); no compression |
| Cached canonical latent | FP16 on disk, FP32 when read |
| TF32 | Off for matrix products and cuDNN. The setting is recorded in the run card |
| Loss scaling | None |

The BF16 attention error against an FP32 reference on the masked test case is checked by `tests/test_precision.py` (bound 2e-2). Layer checkpointing is non-reentrant and per layer. It is on when the padded length is at least `checkpoint_min_length` (300 on the node, 12 in the reduced local configuration).

## 8. Optimiser, schedule and EMA

| Item | Value |
|---|---|
| Optimiser | AdamW, betas 0.9 and 0.999, epsilon 1e-8, weight decay 0 (`assumed`); the fused kernel on CUDA |
| Learning rate | 1e-4 after linear warm-up (`assumed`) |
| Warm-up | The update with `k` earlier successful updates uses `lr * min(1, (k + 1) / W)`. The first update uses `lr / W`. `W` is `warmup_steps`: 500 in the reference configuration, 10 in the smoke configurations |
| Gradient clipping | Global 2-norm 1.0 over all parameters with a gradient |
| EMA decay | 0.999 (`assumed`) |
| EMA start | The shadow copy of the parameters is taken at the first successful update whose step count exceeds `ema_start` (1000 in the reference configuration, 10 in the smoke configurations). After that, `ema = 0.999 ema + 0.001 parameter` at every successful update. Parameters only; buffers are not averaged |

The EMA is stored in the checkpoint. Nothing in this cycle uses it for evaluation.

## 9. Update, batch and skip rules

**Batch.** One optimiser update uses 48 complexes (`global_batch`, `assumed`). The three length buckets are disjoint ranges padded to their upper limit.

| Bucket length | Microbatch per rank | Accumulation on 2 ranks | Complexes |
|---|---|---|---|
| 300 | 8 | 3 | 48 |
| 400 | 6 | 4 | 48 |
| 500 | 4 | 6 | 48 |

The accumulation is computed as `global_batch / (world size x microbatch)`, so a single process doubles it and still uses 48 complexes. The `accumulation` entries in the configuration files are documentation only. A bucket (a length range) holds the complexes with `lower < length <= upper`. In the reference configuration a bucket is drawn uniformly at random for each update. The smoke configurations force the bucket: round robin locally, 45 consecutive updates per bucket on the node.

**Loss scale.** The loss of a microstep is the sum of the per-complex losses divided by 48. DDP therefore must sum, not average, the gradients of the ranks; a communication hook does this in FP32. Only the final microstep of an update reduces gradients (`no_sync` for the earlier ones).

**Finite check and skip.** After the last microstep the global gradient norm is clipped to 1.0. One finite flag, the minimum over all ranks, decides the update. If the flag is false, the gradients are cleared and the weights, optimiser state, EMA, scheduler and cursor stay unchanged. The random state of the update is restored so the retry draws the same noise. Three consecutive skipped updates stop the run with a failure record. The flag is the only value that reaches the host on every attempt; the gradient norm reaches the host at logging boundaries.

**Cursor.** The update cursor counts successful updates. The batch of an update is drawn from the seed of the run identifier and the cursor, so every rank draws the same bucket and the same 48 indices (with replacement inside the bucket) and takes its own slice.

**Component metrics.** Every ten successful updates (and at the final partial window), the existing `loss_sum_since_log`, `x_or_reconstruction_sum` and `z_or_sequence_sum` remain window sums. DDP sums each component's per-rank contribution, already divided by the global batch. Skipped attempts contribute neither losses nor denominator. The new `successful_updates` and `skipped_updates` give the window counts. AE metrics are `coordinate_rmse_angstrom = 10 * sqrt(reconstruction sum / successful_updates)`, `sequence_cross_entropy` and the unweighted `latent_penalty`, with the latter two averaged over successful updates. The denoiser adds the corresponding means `x_loss` (nm squared) and `z_loss`. MSE is averaged before taking the root; per-complex RMSEs are not averaged. Each printed `METRICS` record is also persisted in the run card's `metric_windows` at that boundary.

## 10. Storage contract

**Shards.** A shard is an NPZ file with the fields of section 2, read without pickle. Ragged complexes are concatenated; `offsets` has the complex count plus one entries, starts at 0, strictly increases and ends at N. A manifest (JSON, schema 1, `units` absent or `angstrom`) lists the shards as `file` and `sha256`; files must lie under the manifest directory. The reader refuses a missing file, a hash mismatch, a wrong dtype or shape, a non-finite coordinate, a category outside 0 to 20, a duplicate `complex_id`, a residue without a C-alpha atom at slot 1, and a non-unique (chain, residx). Every shard stays resident in each rank, so the total shard size must fit the host ceiling. Synthetic smoke data are written as shards and read by the same reader.

**Write guard.** Every output passes a resolved-path guard. The storage root must be the local smoke root or a directory under `/mnt/fox2`. The root and every output must lie inside it; paths under the home directory are refused, with the local smoke root as the only exception. The local smoke root is `<repository parent>/scratch/smoke-local`, computed from the location of `train.py`. The code sets every cache and temporary variable (`XDG_CACHE_HOME`, `TORCH_HOME`, `HF_HOME`, `TRITON_CACHE_DIR`, `TORCHINDUCTOR_CACHE_DIR`, `CUDA_CACHE_PATH`, `PIP_CACHE_DIR`, `TMPDIR`, `APPTAINER_CACHEDIR`, `APPTAINER_TMPDIR`, `SINGULARITY_CACHEDIR`, `PYTHONPYCACHEPREFIX`, and on Windows `TEMP` and `TMP`) to a directory under the root. `scripts/env_fox2.sh` does the same for the shell and refuses to continue if `/mnt/fox2` is not a mount point or a path resolves outside the root.

**Layout under the root.**

| Path | Content |
|---|---|
| `runs/<output name>/<stage>/run_card.json` | The run card: configuration and digest, coordinate contract, environment, code hashes, versions, devices, parameter counts per tensor and module, preflight record, per-update records, component metric windows, timing summary, peak memory per rank |
| `runs/<output name>/<stage>/checkpoint_<step>.pt` and `.rng-rank<r>.pt` | Checkpoints (section 11) |
| `data/<run id>/` | Synthetic shards and manifest |
| `latents/<identity>/` | Latent cache |
| `failures/` | One JSON file per failed run and rank |

**Preflight.** Before training, the code estimates the storage and refuses to start if the free space is smaller than the estimate plus 10 percent:

```
projected = synthetic shards + cache reserve + latent files + 3 checkpoints + 1 temporary checkpoint
checkpoint = 16 bytes x trainable parameters + 1 MiB x ranks        (model, Adam moments, EMA, rank RNG)
host estimate = ranks x (resident shard bytes + 20 x trainable + 4 x frozen parameters)   must not exceed the host ceiling
```

The cache reserve is 1 GiB on the node and 256 MiB locally. The extra checkpoint covers the fourth generation that exists during atomic rotation. During training, the sum of the peak resident host memory of all ranks is checked every ten successful updates, and the reserved GPU memory after every update.

## 11. Checkpoint and resume rule

A checkpoint is written only after a completed optimiser, EMA and scheduler step, at multiples of `checkpoint_every` and at the last update. Each file is written to a temporary name, flushed, synced and renamed.

1. Every rank writes its random state (Python, NumPy, PyTorch, CUDA).
2. A barrier.
3. Rank 0 writes the model file, which holds the model, optimiser, EMA, scheduler, step, cursor, stage, configuration digest, coordinate contract, world size and device type. The model file is the commit marker. No accumulated gradient is saved.

The last three checkpoints and every checkpoint named by a run card (its `checkpoint`, its autoencoder checkpoint, or its pinned list) are kept; older ones and their random-state files are removed.

**Coordinate contract.** Run cards and checkpoint payloads record the following `coordinate_contract`, fixed in code and not a configuration hyperparameter:

```json
{"coordinate_unit": "nm", "nm_per_angstrom": 0.1, "translation_noise_nm": 0.2, "distance_bins": "30 centres, 1 to 30 Angstrom after conversion", "reconstruction_metric": "per-coordinate RMSE in Angstrom = 10*sqrt(MSE in nm^2)"}
```

**Resume** requires the same coordinate contract, stage, configuration digest, device type and world size, and restores the sampler cursor and each rank's random state. A missing or different coordinate contract is refused before model or optimiser weights are loaded, both for resume and for the frozen autoencoder load in the denoiser stage. Checkpoints made before the nm revision have no contract and are refused; both stages must be retrained. The digest covers the whole configuration after command-line overrides, except `updates`, `checkpoint_every` and `max_wall_seconds`. An existing run directory with a run card is refused unless `--resume` is given or the output name is new. A resume test compares an uninterrupted run with a split run to 1e-6.

**Latent cache.** Caching the frozen encoder's latents needs canonical encoder input: rotation or crop before encoding is refused. A cache is identified by the coordinate contract, the SHA-256 of the encoder checkpoint, the data manifest, the BF16 and TF32 settings, and the unchanged set of code hashes: `models.py`, `precision.py` and `data.py`. Input shards remain in Angstrom and the frozen encoder centres in FP32 then converts by 0.1 to nm. Each entry holds the FP16 latent with its (chain, residx) keys and a SHA-256, and is checked when read. A cache with a different contract is refused; another coordinate unit receives another identity and is never reused. Caching is valid in the denoiser stage only.

## 12. Seed rule

`seed(parts)` is the first four bytes, read as an unsigned big-endian integer, of the SHA-256 of the JSON text of the list `parts` (`defined`). The code uses it as follows.

| Use | `parts` |
|---|---|
| Initial model weights and global generators | run id, `"model"` |
| Noise generator of rank `r` (fresh runs) | run id, `"noise"`, `r` |
| Batch of update `u` | run id, `u` |
| Synthetic complex | run id, complex identifier |

On resume the random state is restored from the checkpoint instead of reseeded.

## 13. Budget rule

The training window is 5,256,000 s (1,460 h). Optimiser updates use 0.85 of it. The provisional stage shares are 0.25 for the autoencoder and 0.75 for the denoiser. For each stage:

```
N_stage = floor( share x 0.85 x 5,256,000 s / t_mean )
```

where `t_mean` is the measured mean complete-update time over the three buckets, including the amortised checkpoint cost. Stage shares stay provisional until the node smoke is measured. At least 15 percent of the window is kept as headroom. If the reference does not fit, the medium candidate (12 denoiser layers, width 640, 10 heads, pair width 128) is measured, and the cut is recorded as time-driven. It is not accuracy-neutral by assumption. No update count is set: `train.py` refuses to start without a positive `--updates`, and the smoke time lies outside the window. The two-month clock starts when the training code is done; test training on two A100 cards comes first and is not counted.

The compute per complex for the denoiser at lengths 300, 400 and 500 is about 3.0, 5.2 and 8.0 TFLOP (`calculated`: four times the forward cost, that is forward, backward and one recomputation; the forward cost is the sequence matrix products, attention and the pair update, and the pair-bias projection adds about 1 percent). It is a planning figure and has not been measured.

## 14. Pair-stream options and measurement rule

| Option | Layers with a pair update | Denoiser parameters |
|---|---|---|
| `every_layer` (default) | All 14 | 153,102,091 |
| `every_2` | 2, 4, 6, 8, 10, 12, 14 | 151,258,123 |
| `none` | None; the pair features supply the attention bias only | 149,414,155 |

The node smoke compares the options at the same size, inputs, seeds, buckets and precision. It records, per bucket, the median, 90th percentile (linear interpolation) and mean of the complete-update time, the peak allocated and reserved GPU memory, and failures. Five warm-up and forty measured updates are taken per bucket. An alternative is chosen only from these measurements and from finite training behaviour. Timing cannot show that quality is unchanged. Checkpointing on and off, and latent caching off and on, are compared in pairs. No option has been chosen by measurement.

## 15. Limits

| Limit | Value |
|---|---|
| Local GPU run | One hour in total, 8 GiB of GPU memory (each stage has a 1,500 s ceiling) |
| Local CPU checks | 15 minutes in total (the launch commands give each stage 300 s) |
| Node smoke | Target two to three hours; ceiling 12 elapsed hours on two cards, 24 aggregate GPU-hours |
| Reserved GPU memory | At most 34 GiB per card (36,507,222,016 bytes) |
| Host memory | At most 96 GiB (103,079,215,104 bytes) of the 128 GB of the node (`assumed`; the available amount is not measured) |

## 16. Decided items

These choices were made during implementation because the lock leaves them open.

| Item | Choice | Reason |
|---|---|---|
| Local smoke-root exception to the home ban | The exact local root only | The required Windows root is inside the home directory |
| Communication hook | FP32 sum | DDP averaging would halve the gradients under the 1/48 loss scale |
| Attention precision | BF16 under autocast, FP32 softmax accumulation | Matches the BF16 compute policy |
| Block design | Six modulation vectors, sigmoid gates, gated feed-forward of four times the width | Small explicit adaptive block; brings the autoencoder to about 256 M |
| Pair MLP | Twice the width, before attention | Every pair update affects the current layer; no unused final-layer parameters |
| Autoencoder condition and index | Learned constant condition, sinusoidal index | The autoencoder has no time or antigen input |
| Distance and separation encoding | 30 nearest-centre bins; clipped signed separation | Fixes the end points and the inter-chain case |
| Residue keys | Centroid over present atoms; C-alpha required; (chain, residx) unique | Makes masks, decoder input and cache lookup explicit |
| Shard format | Ragged NPZ with offsets | No pickle, no object arrays |
| Sampling | With replacement inside disjoint buckets | Small smoke shards still fill a batch of 48 |
| Local buckets | 12, 16 and 24, round robin | Each bucket appears in twenty reduced updates |
| Single-process accumulation | Derived from the global batch | Keeps the update at 48 complexes |
| Synthetic data | 16 complexes per bucket; cache reserve 1 GiB node, 256 MiB local | Bounds smoke storage |
| Update count | Unset; node checkpoint cadence 40, local cadence 10 | The budget waits for measurement |
| Latent cache | Hash-indexed FP16 files, with residue keys, code and precision identity | Refuses stale caches |
| First learning rate | Base rate divided by the warm-up length | Reproducible schedule boundaries |
| Resume | Same stage, configuration, device type and world size | No silent change of data or noise streams |
| Skip | RNG rollback; stop after three consecutive skips | An invalid batch neither advances nor loops |
| Run evidence | Needs `--resume` or a new output name | Keeps earlier results and named checkpoints |
| Control reads | One finite flag per attempt; collective duration as an upper bound on exposed communication | Event time does not prove overlap |
| Container base | Must already hold Python 3.11 and NumPy | No dependency beyond the pinned set |
| Storage for rotation | One extra checkpoint reserved | A fourth generation exists during rotation |
| Host check | Rank peaks every ten updates | Needs only the standard library |
| Initialisation and layers | PyTorch defaults; LayerNorm epsilon 1e-5; GELU in the pair MLP; SiLU in the feed-forward gate and the time MLP | Uses the supplied layers |
| Sinusoids | Base 10,000; time input is 1,000 times t | Fixed features at the required widths |
| Dropout | None | Keeps padding and restart comparisons deterministic |

Open facts: the corpus and its licence; the time-sampling mixture that a later design may use; the final latent penalty weight (0.01 is provisional); the node inventory (operating system, driver, card model and memory, topology, PyTorch, container runtime, storage layout) and the measured available host memory.

## 17. Differences between Parameter Lock v2 and the code

The comparison covers every row of the lock tables. The 2026-10-12 nm coordinate contract is recorded in this specification. The architecture and parameter counts are unchanged. The following differences remain.

| Item | Parameter Lock v2 | Code |
|---|---|---|
| Internal coordinate unit and evidence | The reference design works in nm; conditioning and loss balance (coordinate contract below) | Masked FP32 Angstrom centring then multiplication by 0.1; coordinates and target velocities in nm, coordinate losses in nm squared; a fixed coordinate contract is required for checkpoints and caches |
| Update count rule | `N = floor(share x 0.85 x W / t_mean)` | No code evaluates it. `configs/reference_2gpu.json` carries a `budget` block (window, shares, headroom) that no function reads, and it enters the configuration digest |
| Headroom of 15 percent | Required | Not enforced |
| Medium candidate (12 layers, width 640, 10 heads, pair width 128) | Measured if the reference does not fit | No configuration file for it |
| Warm-up length of the reference run | Not stated | 500 updates in `reference_2gpu.json` |
| Checkpoint cadence of the reference run | Not stated | Every 1,000 updates |
| Bucket choice in the reference run | Not stated | Uniform over the three buckets |
| Seed rule | First 32 bits of SHA-256 over run identifier, role and index | The hashed list differs by call site (section 12): the batch seed has no role and the model seed has no index |
| Resume | Same configuration | Same configuration except `updates`, `checkpoint_every` and `max_wall_seconds` |
| Mount check for `/mnt/fox2` | Refused if unmounted | Done in `scripts/env_fox2.sh`. `train.py` checks the path prefix only |
| Local smoke root | `<repository-parent>/scratch/smoke-local` | `<repository parent>/scratch/smoke-local`, computed from the location of `train.py`. It moves with the code |
| Bucket accumulation entries | 3, 4, 6 on two ranks | Listed in the configuration but not read; the code derives them from the global batch and the world size |

## 18. Tests

Each file in `tests/` runs on the CPU with plain asserts and prints `PASS` or `FAIL` with JSON. The environment is in the README. There are twelve test scripts plus one shared helper. Historical execution logs are omitted from this snapshot; `code/tools/run_tests.py` can produce a fresh log. The length-300 memory probes and every node measurement remain to be run.

| File | What it checks |
|---|---|
| `test_counts.py` | The seven parameter counts of section 4 |
| `test_accumulation.py` | Three accumulated microbatches give the gradient of the full batch mean (relative error at most 1e-6), autoencoder and denoiser |
| `test_padding.py` | Loss and gradient do not depend on the padded length (5 against 9), for both networks, the three pair options and checkpointing on and off (at most 1e-5) |
| `test_precision.py` | LayerNorm runs in FP32, attention inputs are BF16, outputs, parameters and gradients are FP32, the attention error bound, TF32 off |
| `test_numerical.py` | On synthetic data, the autoencoder loss falls over 30 updates and both flow losses fall over 100 updates |
| `test_resume.py` | Six updates equal three updates, a checkpoint, a resume and three more (at most 1e-6, including EMA and optimiser) |
| `test_skip.py` | A non-finite gradient leaves every state unchanged, clears the gradients, and the next update proceeds |
| `test_ddp.py` | Two gloo ranks: the FP32 sum with `no_sync` matches the single-process gradient (at most 1e-6), a NaN on one rank skips the update on both |
| `test_shards.py` | Shard reader, sampler determinism across restarts and across ranks, refusal of a corrupted shard |
| `test_write_guard.py` | Home paths, outside paths and roots outside the allowed mounts are refused |
| `test_storage_scan.py` | No file in this directory contains the names of released-weight loaders or of a competitor model; the shell environment script sets every variable and checks the mount |
| `test_support.py` | The shared fixtures load |
| `test_units.py` | One Angstrom-to-nm conversion with masks and FP32 centring; at least 100,000 seeded noise draws; unchanged Angstrom bins and midpoint ties; controlled flow endpoints and velocities; exact zeros on padded residues; per-coordinate RMSE versus atom RMSD; contract refusal before weights; reduced synthetic run cards and metric windows excluding a skipped attempt |

Because of the storage scan, no file in this directory may contain those names. This includes this specification and the test log.
