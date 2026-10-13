from test_support import batch, config, run_test
from unittest.mock import patch
import torch
from torch.nn import functional as F
from models import Autoencoder, FlowDenoiser, flow_loss, flow_sample
from precision import attention, trunk_autocast, set_tf32


def check():
    cfg = config()["model"]
    data = batch()
    ae, flow = Autoencoder(cfg), FlowDenoiser(cfg)
    observed = {"layernorm_calls": 0, "attention_calls": 0, "bf16_linear_calls": 0}
    layer_norm, sdpa = F.layer_norm, F.scaled_dot_product_attention

    def norm_spy(x, *args, **kwargs):
        assert x.dtype == torch.float32
        assert not torch.is_autocast_enabled("cpu")
        observed["layernorm_calls"] += 1
        return layer_norm(x, *args, **kwargs)

    def attention_spy(q, k, v, *args, **kwargs):
        # Attention inputs follow the BF16 trunk; the kernel accumulates the softmax in FP32.
        assert all(t.dtype == torch.bfloat16 for t in (q, k, v, kwargs["attn_mask"]))
        observed["attention_calls"] += 1
        return sdpa(q, k, v, *args, **kwargs)

    def linear_spy(module, args, output):
        if output.dtype == torch.bfloat16:
            observed["bf16_linear_calls"] += 1

    handles = [
        module.register_forward_hook(linear_spy)
        for model in (ae, flow)
        for module in model.modules()
        if isinstance(module, torch.nn.Linear)
    ]
    flags = set_tf32(False)
    with (
        patch.object(F, "layer_norm", norm_spy),
        patch.object(F, "scaled_dot_product_attention", attention_spy),
        trunk_autocast("cpu"),
    ):
        result = ae(data)
        assert all(result[name].dtype == torch.float32 for name in result)
        sample = flow_sample(data, result["z"].detach())
        assert all(value.dtype == torch.float32 for value in sample)
        x, z, tx, tz, target_x, target_z = sample
        vx, vz = flow(x, z, tx, tz, data)
        assert vx.dtype == vz.dtype == torch.float32
        losses = flow_loss(vx, vz, target_x, target_z, data["mask"])
        assert all(value.dtype == torch.float32 for value in losses.values())
        (result["loss"].mean() + losses["loss"].mean()).backward()
    for handle in handles:
        handle.remove()
    assert (
        observed["layernorm_calls"] > 0
        and observed["attention_calls"] > 0
        and observed["bf16_linear_calls"] > 0
    )
    assert all(
        p.dtype == torch.float32 and (p.grad is None or p.grad.dtype == torch.float32)
        for model in (ae, flow)
        for p in model.parameters()
    )
    # Numerical check: BF16 attention against an FP32 reference on the same masked inputs.
    generator = torch.Generator().manual_seed(5)
    q, k, v = (torch.randn(2, 4, 6, 8, generator=generator) for _ in range(3))
    bias = torch.randn(2, 4, 6, 6, generator=generator).masked_fill(
        torch.arange(6) >= 5, float("-inf")
    )
    reference = sdpa(q, k, v, attn_mask=bias)
    with trunk_autocast("cpu"):
        low = attention(q, k, v, bias)
    error = float((low.float() - reference).norm() / reference.norm())
    assert error < 2e-2, error
    return {
        **observed,
        "coordinates_heads_losses": "float32",
        "parameters_gradients": "float32",
        "attention_inputs": "bfloat16",
        "attention_relative_error": error,
        "tf32": flags,
    }


if __name__ == "__main__":
    run_test("precision", check)
