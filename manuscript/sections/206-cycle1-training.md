## Training of the base model {#sec_training}

The base model is specified for training from random initialisation in two stages, one after the other. No released weight is loaded. In stage `ae`, the encoder and the decoder train together to turn each residue of a complex into eight latent numbers and to decode them into atoms. The encoder is then frozen. In stage `denoiser`, the velocity network learns the field of the flow over C-alpha coordinates and latents ({{SEC:sec_model}}) from the latents that the frozen encoder returns in evaluation mode. The decoder takes no part in the second stage, and no gradient reaches the encoder. Both stages read the same shards ({{SEC:sec_data_shards}}). The model is unconditional: it has no antigen, hotspot or format input. Panel a of {{REF:fig_training}} shows the order of the stages, panel b the length buckets and panel c one distributed update.

{{IMG:fig_training}}

**Units and losses.** Unit conversion follows {{SEC:sec_state}}. The autoencoder uses the objective of {{SEC:sec_model_ae}} and receives the true centred C-alpha positions. The denoiser uses the noise and interpolation of {{SEC:sec_model_paths}} and the block-normalised loss of {{SEC:sec_model_clock}}, with independent uniform coordinate and latent times. Padding is excluded from both objectives. Reconstruction reporting follows {{SEC:sec_eval_cycle1}}.

**Optimiser and schedule.** Both stages use AdamW [@loshchilov2017decoupled] with the settings of {{REF:tab_206_settings}}. With zero weight decay AdamW reduces to Adam. The learning rate is $10^{-4}$ after a linear warm-up: the update that follows $k$ successful updates uses $10^{-4}\min\{1,(k+1)/500\}$, so the first update uses $2\times10^{-7}$ and the 500th reaches $10^{-4}$. No decay follows. Skipped updates do not advance the schedule. Gradients are clipped to a global 2-norm of 1.

| Setting | Value |
|---|---|
| Optimiser | AdamW, betas 0.9 and 0.999, epsilon $10^{-8}$, weight decay 0 |
| Learning rate | $10^{-4}$ after 500 warm-up updates, then constant |
| Gradient clipping | global 2-norm 1 |
| Moving average | decay 0.999, first copy after step 1,000 |
| Global batch | 48 complexes per update, on two ranks |
| Loss weights | coordinate 1, latent 1, latent penalty 0.01 |
| Block times | $t_x$, $t_z$ independent, uniform on $[0,1]$ |
| Checkpoint interval | 1,000 updates |

::: {custom-style="Table Caption"}
{{TAB:tab_206_settings}} Training settings shared by both stages. The learning rate applies to each optimiser update. Loss weights and block times are dimensionless.
:::

**Moving average.** A moving average of the parameters is kept for later use. Its decay is 0.999, so it averages over about 1,000 updates. The copy is taken at the first successful update whose step count exceeds 1,000, so that the average starts from weights that have left the warm-up. After the copy, each successful update sets the average to 0.999 times itself plus 0.001 times the current parameters. Only parameters are averaged, and the average is stored in every checkpoint.

**Length buckets and batch composition.** Complexes fall into three disjoint length buckets, up to 300, 301 to 400 and 401 to 500 residues. Each bucket is padded to its upper limit and masked ({{SEC:sec_data_shards}}). Every update uses 48 complexes from one bucket. Two ranks share the work, each with a microbatch $m$ and $a$ accumulation steps, so that $2ma=48$ ({{REF:tab_206_batch}}). The code derives $a$ as $48/(\text{ranks}\times m)$, so a single process doubles it and still uses 48 complexes. A bucket is drawn uniformly at random for each update. All ranks obtain the same bucket and the same 48 indices, drawn with replacement inside the bucket, and each rank takes its own slices.

| Bucket (residues) | Padded length | Microbatch per rank | Accumulation steps | Ranks | Complexes per update |
|---|---|---|---|---|---|
| up to 300 | 300 | 8 | 3 | 2 | 48 |
| 301 to 400 | 400 | 6 | 4 | 2 | 48 |
| 401 to 500 | 500 | 4 | 6 | 2 | 48 |

::: {custom-style="Table Caption"}
{{TAB:tab_206_batch}} Batch composition by length bucket. Lengths are in residues; the microbatch is counted in complexes per rank and per accumulation step.
:::

**Distributed update.** The loss of a microstep is the sum of the per-complex losses divided by 48. Summed over microsteps and ranks, it is the mean over the 48 complexes of the update, whatever the bucket. The data-parallel wrapper of PyTorch averages gradients over ranks by default [@li2020pytorch], which would halve them under this scale. A communication hook therefore replaces the average by an FP32 sum and refuses a buffer of any other type. Only the last microstep exchanges gradients. The earlier ones run without synchronisation and accumulate locally.

**Non-finite gradients.** After the last microstep the gradient is clipped, and every rank checks that its norm and every entry are finite. The ranks share one flag, the minimum over ranks. If it is false, gradients are cleared, and the weights, optimiser state, moving average, schedule and data cursor stay as they were. The random state saved at the start of the update is restored, so the retry uses the same batch and the same noise. Three consecutive skips stop the run.

**Mixed precision.** Trunk matrix products and attention run in BF16 under autocast. BF16 has the exponent range of FP32 [@kalamkar2019bfloat16]. The specified configuration uses BF16 trunk arithmetic without loss scaling and retains the stated optimiser settings. Attention softmax is accumulated in FP32 inside the kernel, and the attention bias is computed in FP32. BF16 keeps 8 significant bits, so a coordinate of 3 nm would be rounded on a grid of 0.016 nm, or 0.16 Å, and for this reason no coordinate enters BF16. Parameters, accumulated gradients, optimiser state, the moving average and both residual streams stay in FP32. So do layer normalisation, centring, unit conversion, noise, interpolation, distances, the output heads, the losses, the latent penalty, clipping and the gradient exchange between ranks. TF32 is off.

**Activation checkpointing.** Activation checkpointing recomputes the intermediate tensors of each layer in the backward pass, at the cost of one extra forward pass [@chen2016training; @korthikanti2022reducing]. It is applied to every layer of the trunks.

**Latents and seeds.** The frozen encoder supplies the latent of each complex from the canonical input, with no rotation and no crop before encoding, because the encoder reads the whole complex. A cache of these latents may replace the live encoder pass, and it is valid only under that condition. Every random draw derives from a SHA-256 hash of the run identifier, the rank and the update index ({{SEC:sec_compute}}).

**Run record, checkpoints and resume.** Each base-model training run records its data manifest and configuration and writes checkpoints and a training log. A checkpoint is written after a completed optimiser, moving-average and scheduler step, every 1,000 updates and at the last update. It holds the model, optimiser state, moving average, scheduler, step, data cursor and the random state of every rank, and the model file is renamed last, as the commit marker. Resume restores all of these and requires the same stage, configuration, device type and number of ranks.

**Number of updates.** The number of successful updates of stage $s$ follows from the measured update time. For an allocated stage time $T_s$ it is

$$N_s=\left\lfloor\frac{T_s}{\bar t_s}\right\rfloor,\qquad \bar t_s=\frac{1}{3}\sum_{b}t_{s,b}+\frac{c_s}{I}.$$

Here $t_{s,b}$ is the measured time of one complete update of stage $s$ in length bucket $b$ on the two cards, the sum runs over the three buckets, $c_s$ is the time of one checkpoint write and $I=1{,}000$ is the checkpoint interval. Compute each bucket mean from complete-update wall times after subtracting the corresponding `checkpoint_ms`, converting milliseconds to seconds. The supplied timing-summary means include checkpoint writes and must not be used directly. The term $c_s/I$ then adds the amortised checkpoint cost once. $N_s$ is calculated before launch and supplied to the training script through the option `--updates`. A skipped update does not advance the count. We estimate the matrix-product work of the checkpointed denoiser blocks as four times their forward work: a forward pass, a backward pass of twice that cost and one recomputed forward pass. Including the modulation layers, this is about 3.0, 5.3 and 8.1 TFLOP for one complex at lengths 300, 400 and 500, and it excludes the forward pass of the frozen encoder (derivation in Supplementary Section S5). The pair update takes 88 to 92 percent of the forward arithmetic and only 2.4 percent of the parameters, so the measured time, and not the parameter count, sets the number of updates.
