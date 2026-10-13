"""Explicit compute policy. Storage and accumulated gradients stay float32."""

from contextlib import nullcontext

import torch
from torch import nn
from torch.nn import functional as F


def fp32(device):
    return torch.autocast(device_type=torch.device(device).type, enabled=False)


def trunk_autocast(device, enabled=True):
    if not enabled:
        return nullcontext()
    return torch.autocast(device_type=torch.device(device).type, dtype=torch.bfloat16)


def set_tf32(enabled):
    torch.backends.cuda.matmul.allow_tf32 = bool(enabled)
    torch.backends.cudnn.allow_tf32 = bool(enabled)
    return {
        "matmul": bool(torch.backends.cuda.matmul.allow_tf32),
        "cudnn": bool(torch.backends.cudnn.allow_tf32),
    }


class FloatLayerNorm(nn.LayerNorm):
    def forward(self, x):
        with fp32(x.device):
            return F.layer_norm(
                x.float(), self.normalized_shape, self.weight, self.bias, self.eps
            )


def attention(q, k, v, bias):
    # The kernel runs in the query dtype (BF16 under autocast) and accumulates the softmax in FP32.
    return F.scaled_dot_product_attention(
        q, k, v, attn_mask=bias.to(q.dtype), dropout_p=0.0
    )


def linear_float(layer, x):
    with fp32(x.device):
        return layer(x.float())
