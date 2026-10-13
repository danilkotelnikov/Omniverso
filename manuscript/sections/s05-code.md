## Code {#sec_s4}

The package supplies code for training an autoencoder and a flow-matching denoiser from random initialisation on an unconditional task. The listings below are the files as supplied. The text gives the purpose, the interface and the design reason of each module. The mathematics is in the Materials and Methods and in {{SEC:sec_s1}}, and the parameter and cost arithmetic is in {{SEC:sec_s5}}.

**Obtaining and running the code.** The code is supplied as the archive `Omniverso code package.zip` with the Supplementary Information. The base model needs Python 3.11 and PyTorch 2.11; the data package needs Biopython, and the numerical checks need NumPy, SciPy and pandas. `code/training` holds the base model with its configurations and tests. `code/data` retrieves and cleans PDB entries and performs temporal, duplicate-identity and structural-fingerprint checks. The supplied cleaning code calls ANARCI with package defaults to extract CDR ranges; it does not implement the ANARCII numbering-of-record workflow or the study-specific bit-score threshold of 100. `code/numerics` checks the statements of {{SEC:sec_s1}} on small synthetic problems. `code/tools` holds the test runner and the script that reproduces the cost arithmetic of {{SEC:sec_s5}}.

The commands below unpack the archive, run the unit tests and train a reduced autoencoder and denoiser on synthetic complexes. `train.py` writes below one storage root, set by `OMNIVERSO_ALLOWED_ROOT` or `--allowed-root`; its write guard refuses every root except `scratch/smoke-local` in the parent of the directory that holds `code` and a directory below `/mnt/fox2`.

```bash
unzip "Omniverso code package.zip"
python -m pip install torch==2.11.0 numpy
python code/tools/run_tests.py                      # unit tests of the base model
cd code/training
export OMNIVERSO_ALLOWED_ROOT="$(cd ../../.. && pwd)/scratch/smoke-local"
python train.py --config configs/smoke_local.json --stage ae \
    --device cpu --backend gloo --output-name demo
python train.py --config configs/smoke_local.json --stage denoiser \
    --device cpu --backend gloo --output-name demo \
    --ae-checkpoint "$OMNIVERSO_ALLOWED_ROOT/runs/demo/ae/checkpoint_00000020.pt"
```

A run on real shards uses a copy of `configs/reference_2gpu.json` with `manifest` set, a positive `--updates` value and one process per card launched with `torchrun`; the denoiser stage also requires `--ae-checkpoint` pointing to an autoencoder checkpoint containing at least one completed update.

**Modules of the base model.** The module `precision.py` fixes which arithmetic runs in BF16 and which stays in FP32. It is the only place that switches BF16 autocast on. `fp32(device)` returns a context with autocast off, and `trunk_autocast(device, enabled)` returns the BF16 context or an empty one. `set_tf32(enabled)` sets the TF32 flags of matrix products and cuDNN and returns their values for the training log. `FloatLayerNorm` casts its input to FP32 and runs with autocast off. `attention(q, k, v, bias)` calls PyTorch's scaled dot-product attention in the query dtype, with the additive bias cast to that dtype. `linear_float(layer, x)` applies a linear layer in FP32. Layer normalisation, the output heads, the losses and the coordinate arithmetic never run in BF16, and the softmax inside attention accumulates in FP32. TF32 is off unless a run switches it on. Trunk matrix products use BF16 autocast. Layer normalisation, output heads, losses, coordinate arithmetic, stored parameters and accumulated gradients use FP32; the forward and backward passes use mixed precision.

{{CODE:code/training/precision.py}}

**models.py** defines the autoencoder, the flow denoiser, the centring and unit conversion, the flow path with its noise, the distance bins and the losses. `centre_atoms(batch)` centres the atoms of each complex on the centroid of its present atoms, computed in FP32 in ångströms, and multiplies by `NM_PER_ANGSTROM` $=0.1$. It is the only place where the unit changes; shards stay in ångströms, and missing and padded atoms are exact zeros. 

`SequenceBlock` maps a condition vector to six modulation vectors (shift, scale and gate for attention and for the feed-forward layer). It runs attention with an optional bias from the pair stream and then a gated feed-forward layer of four times the width. A block may first update the pair stream with a small residual network.

`SequenceStack` applies per-layer activation checkpointing [@chen2016training] in training when the padded length reaches `checkpoint_min_length`. `Encoder` maps the centred coordinates, the atom mask and the residue category (169 numbers per residue) to a deterministic latent of 8 numbers per residue. `Decoder` maps the centred C-alpha position and the latent to all-atom coordinates in nanometres ($37\times3$) and to 21 residue logits. `FlowDenoiser` takes the noisy state $(x,z)$, the two times $t_x$ and $t_z$ and the batch, and returns one velocity for the coordinates and one for the latent. Its pair representation of 256 numbers per residue pair is built from the noisy C-alpha distance in 30 bins, the clipped residue separation (258 categories, one for pairs in different chains) and a same-chain flag. The time condition is two sinusoidal encodings of $1000\,t_x$ and $1000\,t_z$ passed through a small network.

Coordinates inside the model are in nanometres. The flow path runs from noise at time 0 to data at time 1, and the target velocity is data minus noise. Coordinate noise has standard deviation 1 nm per coordinate, one translation per complex with standard deviation 0.2 nm (2 Å) per axis is added to every residue, and latent noise is unit Gaussian. The 30 distance-bin centres are defined in ångströms at 1 to 30. The code compares the distance $d$ in nanometres with the 29 midpoints $m_j=0.1\,(j+\tfrac12)$ nm, converted once by multiplication, so that the bin index is
$$k(d)=\#\{\,j\in\{1,\dots,29\}:m_j<d\,\}.$$
A distance equal to a midpoint takes the lower bin; dividing the distance by 0.1 instead moves exact midpoints across the boundary through FP32 rounding. The reconstruction error is the sum of squared coordinate errors over present atoms and three coordinates, divided by three times the number of present atoms, in nm$^2$; it is reported as the per-coordinate RMSE in ångströms, $10\sqrt{\mathrm{MSE}}$, which is $1/\sqrt3$ of an atom RMSD. The autoencoder loss is the reconstruction plus the residue cross-entropy plus 0.01 times the mean squared latent. The flow loss is the mean squared error of the coordinate velocity plus that of the latent velocity, each averaged over its own block with weight 1. Padded keys receive minus infinity in the attention bias, and padded residues are zeroed after both residual updates and in the sampler and decoder outputs. Padding is excluded from the masked objective. The padding test compares fixed physical inputs padded to lengths 5 and 9 in CPU FP32 and requires relative loss and gradient differences no greater than $10^{-5}$. Construction fails unless the width divides by the number of heads and the pair option is `every_layer`, `every_2` or `none` (a pair update in every layer, in layers 2, 4, ..., 14, or nowhere). With the reference configuration the encoder has 127,949,832 parameters, the decoder 127,923,844 and the autoencoder 255,873,676; the denoiser has 153,102,091, 151,258,123 or 149,414,155 parameters for the three pair options, against about 159 M for the published reference denoiser [@didi2026scaling]. The coordinate loss uses nanometre coordinates; the latent is not standardised, and both block losses receive weight 1.

{{CODE:code/training/models.py}}

**data.py** reads shards, builds synthetic complexes for the unit tests and draws the complexes of each update. `seed_for(*parts)` returns the first 32 bits of the SHA-256 of the JSON text of its arguments, and the training entry point derives the model, data, sampler and noise seeds through it.

`synthetic_complex(seed, length, complex_id)` builds a random-walk backbone with noisy side atoms, a mask that removes about 8 percent of the atoms (never the C-alpha atom), random residue categories and two chains, and `pack_shard` returns the bytes of an NPZ shard without pickle. `ShardReader(manifest)` reads a manifest of schema 1, checks each shard against its SHA-256, keeps all shards in memory and exposes `ids`, `lengths` and item access. It refuses a missing file, a shard outside the manifest directory, a hash mismatch, a wrong dtype or shape and a non-finite coordinate. It also refuses a category outside 0 to 20, a repeated `complex_id`, offsets that do not start at zero and increase, a residue without a C-alpha atom at slot 1, a repeated (chain, residue index) pair and a manifest whose units are not ångströms. `collate(complexes, length, device)` pads to a bucket length and returns the batch with masks, identifiers and residue keys.

`BucketSampler(run_id, buckets, reader, global_batch)` assigns each complex to the bucket of the smallest limit that holds it, and `draw(update_index, rank, world_size, forced_bucket)` returns the bucket and the index lists of one rank. An empty bucket is an error. The draw depends only on the run identifier and the update index. All ranks therefore pick the same bucket and the same 48 indices (with replacement), and each takes its own slice. A resumed run sees the batches it would have seen without the interruption. The global batch must divide by the world size times the microbatch.

{{CODE:code/training/data.py}}

**train.py** is the entry point. It checks the storage root, builds the data and the model of one stage (`ae` or `denoiser`), runs the update loop and writes checkpoints, logs and a run record. `WriteGuard` resolves every path and writes atomically (temporary file, flush, `fsync`, rename). `TrainingState` holds the AdamW optimiser, the warm-up schedule, the EMA, the step and the cursor, and offers `finish_update`, `payload` and `restore`. The options select the configuration and stage, the device and backend, the storage root and the run name. They also set a total update count (`--updates`), a wall-time limit for the loop (`--max-wall-seconds`), a checkpoint to resume (`--resume`) and the autoencoder checkpoint of the denoiser stage (`--ae-checkpoint`). Further options override the pair option, checkpointing, latent cache and EMA start, and `--compare-checkpoint` compares the final state with a reference checkpoint.

One update uses 48 complexes. Each rank draws its slice and runs its microsteps. A microstep collates a batch, runs the forward pass under BF16 autocast and backpropagates the sum of the per-complex losses divided by 48. Because of this scale the gradients of the ranks must be summed. A communication hook performs an FP32 sum all-reduce and refuses a non-FP32 buffer, and `no_sync` suppresses the reduction on all but the last microstep [@li2020pytorch]. In the denoiser stage the latent comes from the frozen encoder under `no_grad` or from a latent cache.

After the last microstep `finish_update` clips the global gradient 2-norm to 1.0 and forms a finite flag, takes its minimum over the ranks, and applies or skips the update. A skip clears the gradients, leaves weights, optimiser, EMA, schedule and cursor unchanged, and restores the random state so that the retry draws the same noise. Three consecutive skips stop the run. An applied update advances the step, the cursor and the warm-up and then updates the EMA, which copies the parameters at the first successful update after `ema_start` and uses decay 0.999 afterwards.

A checkpoint is written after a complete optimiser, EMA and schedule step. Every rank writes its random state, a barrier follows, and rank 0 writes the model file last, so the model file marks a complete checkpoint. The last three checkpoints and every checkpoint named by the run record are kept.

A resume needs the same stage, configuration digest, device type, world size and coordinate contract, and a checkpoint without the origin tag of this code is refused before any weight loads. Checkpoints are PyTorch pickles and must come from a trusted source. The denoiser stage needs an autoencoder checkpoint of at least one completed update. The latent cache is valid only in the denoiser stage with canonical encoder input (no rotation, no crop). It is keyed by the encoder checksum, the data manifest, the precision flags, the coordinate contract and the hashes of `models.py`, `precision.py` and `data.py`. Before training, the free storage must exceed the estimated need by 10 percent and the host-memory estimate must stay below the configured ceiling. One script with a few explicit rules (summed gradients, one finite flag, a model file written last, a refused mismatch) makes each failure stop the run or leave the state as it was.

{{CODE:code/training/train.py}}

**Reference configuration.** A run is set by one JSON file. {{REF:tab_s5_config}} gives the keys of `reference_2gpu.json` that set the model, the data and the optimiser, with their values. The files `smoke_node.json` and `smoke_local.json` share the core configuration fields; the reduced configurations add bucket-control fields. The first keeps the reference network with a short run. The second uses a network of width 128 with two blocks per stage and buckets of 12, 16 and 24 residues, for checks on a single machine. The `accumulation` entries of the buckets record the accumulation steps for two ranks; the code computes the accumulation from the global batch, the world size and the microbatch.

| Key | Meaning | Value |
|---|---|---|
| `model.ae_layers`, `model.denoiser_layers` | Blocks per network | 12, 14 |
| `model.width`, `model.heads` | Trunk width; attention heads | 768, 12 |
| `model.latent_width` | Latent numbers per residue | 8 |
| `model.pair_width` | Pair representation width | 256 |
| `model.cond_width`, `time_width`, `index_width`, `separation_width` | Widths of the condition, time and index encodings and of the separation embedding | 256, 256, 256, 128 |
| `model.pair_option` | Pair update in every layer, every second layer or none | `every_layer` |
| `model.checkpointing`, `model.checkpoint_min_length` | Activation checkpointing; padded length from which it applies | true, 300 |
| `model.latent_penalty` | Weight of the latent penalty | 0.01 |
| `buckets` | Padded length, microbatch per rank, accumulation steps | 300/8/3, 400/6/4, 500/4/6 |
| `global_batch` | Complexes per update | 48 |
| `bf16`, `tf32` | BF16 trunk; TF32 matrix products | true, false |
| `learning_rate`, `warmup_steps` | Peak rate; linear warm-up length in updates | $10^{-4}$, 500 |
| `clip_norm` | Clip of the global gradient 2-norm | 1.0 |
| `ema_decay`, `ema_start` | EMA decay; step after which the copy is taken | 0.999, 1000 |
| `latent_cache`, `canonical_encoder_input`, `rotation`, `crop` | Latent cache switch and its preconditions | false, true, false, false |
| `synthetic`, `synthetic_per_bucket` | Use generated complexes; number per bucket | false, 16 |
| `manifest`, `ae_checkpoint` | Shard manifest; autoencoder checkpoint | null, null |
| `updates` | Total successful updates (set with `--updates`) | null |
| `checkpoint_every` | Checkpoint interval in updates | 1000 |
| `timing_warmup_per_bucket`, `cpu_threads` | Updates per bucket excluded from timing; CPU threads | 5, 1 |

::: {custom-style="Table Caption"}
{{TAB:tab_s5_config}} Model, data and optimiser keys of the reference configuration `reference_2gpu.json` and their values. Learning rates are per update; lengths are in residues.
:::

The three complete configuration files are supplied in the code archive. The table above reports the model, data and optimisation settings required to reproduce the reference architecture.

**Tests.** The package ships unit tests that check parameter counts, units, padding, gradient accumulation, resume and the skip rule. The resume test compares an uninterrupted six-update run with its three-plus-three-update resumed counterpart. They run on the CPU with `python code/tools/run_tests.py`, and the two files that carry the unit contract and the parameter counts are printed below.

{{CODE:code/training/tests/test_units.py}}

{{CODE:code/training/tests/test_counts.py}}

**Licence and citation.** The code is released under the GNU Affero General Public License, version 3. The licence covers the code and grants no rights on any dataset, whose terms attach to the data object (main text, Materials and Methods, Data). The code loads no released weights and uses no code or weights of other generative models. Users of the code cite this article.
