"""GPU memory arithmetic for the training dry-run.

This does not run on a GPU and does not import torch. It computes the
per-device memory the given config would require and prints the
breakdown so a reader can check the arithmetic term-by-term rather than
trusting a single number.

The formula (per device, mixed-precision AMP with FP32 optimizer state):

    weights        = P * bytes_per_param                # FP16 forward weights
    grads          = P * bytes_per_grad                 # FP16 gradients
    optimizer_state= P * bytes_per_optimizer_param      # Adam m + v in FP32 (8 B)
                                                        # plus master copy FP32 (4 B) if AMP
    activations    = L * B_per_device * S * H * a       # attention + MLP checkpointed
                     * (1 if grad_checkpoint else layers_multiplier)
    misc           = ~1 GiB CUDA kernels + workspace

Where:
    P                 total parameters
    B_per_device      per-device micro-batch
    S                 sequence length
    H                 hidden dim
    L                 transformer layers
    a                 bytes per activation element (2 for FP16)
    layers_multiplier without gradient checkpointing, activations grow
                      proportionally to depth; with grad_checkpoint=True
                      only sqrt(L) layers are cached (Chen et al. 2016).

Numbers are stated as an ARITHMETIC MODEL, not as a measurement. Any
claim of what a real A100 will do is `unmeasurable_here` in the harness
ledger. The dry-run's job is to refuse configs whose model breaks the
budget so we don't waste an A100 hour on a config we can rule out from
paper arithmetic.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


BYTES_PER_GIB = 1024 ** 3


@dataclass
class MemoryBreakdown:
    """Per-device memory breakdown, all values in bytes."""

    weights_bytes: int
    grads_bytes: int
    optimizer_bytes: int
    activations_bytes: int
    misc_bytes: int

    @property
    def total_bytes(self) -> int:
        return (self.weights_bytes + self.grads_bytes + self.optimizer_bytes
                + self.activations_bytes + self.misc_bytes)

    @property
    def total_gib(self) -> float:
        return self.total_bytes / BYTES_PER_GIB

    def as_dict(self) -> dict:
        b = BYTES_PER_GIB
        return {
            "weights_GiB": round(self.weights_bytes / b, 3),
            "grads_GiB": round(self.grads_bytes / b, 3),
            "optimizer_GiB": round(self.optimizer_bytes / b, 3),
            "activations_GiB": round(self.activations_bytes / b, 3),
            "misc_GiB": round(self.misc_bytes / b, 3),
            "total_GiB": round(self.total_gib, 3),
        }


def estimate_amp_adam(
    params: int,
    hidden_dim: int,
    seq_len: int,
    layers: int,
    micro_batch_per_device: int,
    grad_checkpoint: bool = True,
    bytes_per_param_fp16: int = 2,
    bytes_per_grad_fp16: int = 2,
    bytes_per_optimizer_state_fp32: int = 8,     # Adam m + v
    bytes_per_master_copy_fp32: int = 4,         # AMP master weights
    bytes_per_activation_fp16: int = 2,
    misc_gib: float = 1.0,
) -> MemoryBreakdown:
    """Return the per-device memory arithmetic for AMP + Adam training.

    Callers state exactly which convention they use; changing an
    argument here is a documented design choice, not a hidden default.
    """
    weights = params * bytes_per_param_fp16
    grads = params * bytes_per_grad_fp16
    optimizer = params * (bytes_per_optimizer_state_fp32 + bytes_per_master_copy_fp32)
    # Activation memory grows with LxBxSxH. With gradient checkpointing
    # the effective depth is sqrt(L); without it, full L.
    effective_layers = math.ceil(math.sqrt(layers)) if grad_checkpoint else layers
    # Factor of ~4 accounts for attention scores + softmax + MLP + residual
    # buffers per layer; this is the standard back-of-envelope factor and
    # is explicit here so it can be argued with in review.
    per_layer_factor = 4
    activations = (
        effective_layers * per_layer_factor
        * micro_batch_per_device * seq_len * hidden_dim
        * bytes_per_activation_fp16
    )
    misc = int(misc_gib * BYTES_PER_GIB)
    return MemoryBreakdown(
        weights_bytes=weights,
        grads_bytes=grads,
        optimizer_bytes=optimizer,
        activations_bytes=activations,
        misc_bytes=misc,
    )


def budget_check(
    breakdown: MemoryBreakdown,
    per_device_gib: float,
    safety_margin_gib: float = 2.0,
) -> tuple[bool, str]:
    """Return (fits, reason). `fits=True` iff total + safety <= budget."""
    total = breakdown.total_gib
    budget = per_device_gib - safety_margin_gib
    if total <= budget:
        return True, (
            f"total {total:.2f} GiB + safety {safety_margin_gib:.1f} GiB "
            f"<= per-device {per_device_gib:.1f} GiB"
        )
    return False, (
        f"total {total:.2f} GiB EXCEEDS per-device {per_device_gib:.1f} GiB "
        f"minus safety {safety_margin_gib:.1f} GiB (= {budget:.2f} GiB budget)"
    )
