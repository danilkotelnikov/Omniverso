## Computing, software and availability {#sec_compute}

**Hardware and software.** The training configuration uses one node with two NVIDIA A100 cards of 40 GB each, with one process per card and data-parallel gradient sums [@li2020pytorch]. The code is written in Python 3.11 with PyTorch 2.11 built for CUDA 12.8 [@paszke2019pytorch] and NumPy [@harris2020array]. The number of updates follows from the measured update time ({{SEC:sec_training}}).

**Code.** The base-model code is supplied as an archive with the Supplementary Information; Supplementary Section S4 describes its contents and use. The archive holds the training code: the autoencoder, the denoiser, the flow path and losses, the shard reader, the precision policy, the update loop, checkpoints and run records. It also holds three configurations, the scripts that launch a run and the unit tests that run on a CPU. Support code retrieves and cleans PDB entries and performs temporal, duplicate-identity and structural-fingerprint checks. The four-axis split protocol is specified in {{SEC:sec_data_leakage}}. Numerical checks cover the statements of Supplementary Section S1. The archive contains no trained weight, no structure data and no code of other systems. The code is licensed under AGPL-3.0 ({{SEC:sec_scope}}).

**Data.** The base model reads public protein structures. The sources and their licence classes are given in {{SEC:sec_data_sources}}. No dataset is redistributed with this paper. The unit tests use synthetic complexes that a seeded function generates, so that they need no download.

**Weights.** No trained weights accompany this paper. A weight set is released only if the licences of all its training sources allow it ({{SEC:sec_scope}}).
