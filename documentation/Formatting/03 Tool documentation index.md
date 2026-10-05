# Tool documentation index

The v11 corpus resolves every implementation-level claim through a locally fetched snapshot of the pinned tool's official documentation. There are 47 such snapshots under `literature/official-docs/`. Each snapshot is content-addressed in [[Data curation & availability/04 Original source objects|Data curation & availability/04 Original source objects]] and is the local ground truth for citations that would otherwise resolve to a live URL.

A snapshot is a captured HTML or PDF page taken at a stated retrieval time. It never replaces the source page for stack-lock decisions; the stack-lock record binds the pinned tool build to a snapshot digest and a retrieval date.

## Snapshots by tool family


### IMGT / immunology

| Local snapshot |
|---|
| `literature/official-docs/imgt-cdr3-gaps.html` |
| `literature/official-docs/imgt-v-domain-numbering.html` |

### NCBI IgBLAST

| Local snapshot |
|---|
| `literature/official-docs/ncbi-igblast-documentation.html` |

### MHC-II — NetMHCIIpan

| Local snapshot |
|---|
| `literature/official-docs/netmhciipan-4.3-service.html` |

### NVIDIA — architecture and performance

| Local snapshot |
|---|
| `literature/official-docs/nvidia-ampere-architecture-whitepaper.pdf` |
| `literature/official-docs/nvidia-gpu-performance.html` |
| `literature/official-docs/nvidia-matrix-multiplication.html` |
| `literature/official-docs/nvidia-mixed-precision.html` |

### NVIDIA — CUDA runtime and best practices

| Local snapshot |
|---|
| `literature/official-docs/nvidia-cuda-best-practices.html` |
| `literature/official-docs/nvidia-cuda-compatibility.html` |
| `literature/official-docs/nvidia-cuda-forward-compatibility.html` |
| `literature/official-docs/nvidia-cuda-release-notes.html` |
| `literature/official-docs/nvidia-cublas.html` |
| `literature/official-docs/nvidia-cudnn-support-matrix.html` |

### NVIDIA — NCCL, Nsight, DCGM, TensorRT

| Local snapshot |
|---|
| `literature/official-docs/nvidia-nccl-environment.html` |
| `literature/official-docs/nvidia-nccl-overview.html` |
| `literature/official-docs/nvidia-nccl-troubleshooting.html` |
| `literature/official-docs/nvidia-nsight-compute.html` |
| `literature/official-docs/nvidia-nsight-systems.html` |
| `literature/official-docs/nvidia-dcgm-feature-overview.html` |
| `literature/official-docs/nvidia-tensorrt-benchmarking.html` |
| `literature/official-docs/nvidia-tensorrt-capabilities.html` |
| `literature/official-docs/nvidia-tensorrt-optimization.html` |

### PyTorch — distributed and checkpointing

| Local snapshot |
|---|
| `literature/official-docs/pytorch-ddp.html` |
| `literature/official-docs/pytorch-ddp-tutorial.html` |
| `literature/official-docs/pytorch-fsdp.html` |
| `literature/official-docs/pytorch-fsdp2.html` |
| `literature/official-docs/pytorch-distributed-checkpoint.html` |
| `literature/official-docs/pytorch-dcp-recipe.html` |
| `literature/official-docs/pytorch-async-dcp-recipe.html` |
| `literature/official-docs/pytorch-nccl-environment.html` |

### PyTorch — precision, memory, and compilation

| Local snapshot |
|---|
| `literature/official-docs/pytorch-activation-checkpoint.html` |
| `literature/official-docs/pytorch-amp.html` |
| `literature/official-docs/pytorch-amp-examples.html` |
| `literature/official-docs/pytorch-cuda-memory.html` |
| `literature/official-docs/pytorch-cuda-semantics.html` |
| `literature/official-docs/pytorch-pinned-memory.html` |
| `literature/official-docs/pytorch-compile.html` |
| `literature/official-docs/pytorch-compiler-graph-breaks.html` |
| `literature/official-docs/pytorch-compiler-recompilation.html` |
| `literature/official-docs/pytorch-compiler-troubleshooting.html` |

### PyTorch — reproducibility, profiling, and tuning

| Local snapshot |
|---|
| `literature/official-docs/pytorch-profiler.html` |
| `literature/official-docs/pytorch-reproducibility.html` |
| `literature/official-docs/pytorch-tuning-guide.html` |
| `literature/official-docs/pytorch-previous-versions.html` |

### Torch-TensorRT

| Local snapshot |
|---|
| `literature/official-docs/torch-tensorrt-dynamic-shapes.html` |
| `literature/official-docs/torch-tensorrt-saving-models.html` |

## Related pages

- [[Data curation & availability/03 Claim approval#NVIDIA and PyTorch implementation claims|Claim approval §NVIDIA and PyTorch implementation claims]]. the propositions each snapshot resolves.
- [[Data curation & availability/04 Original source objects|Data curation & availability/04 Original source objects]]. SHA-256 digests and upstream locators.
- [[Formatting/00 Markdown schema|00 Markdown schema]]. the citation-and-locator rule.
