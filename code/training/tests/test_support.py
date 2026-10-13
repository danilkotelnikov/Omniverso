"""Shared CPU-only fixtures. Execution never chooses a home-directory default."""

import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch

from data import collate, synthetic_complex
from models import FlowDenoiser, flow_loss, flow_sample
from train import TrainingState, WriteGuard


def config():
    with open(
        Path(__file__).resolve().parents[1] / "configs" / "smoke_local.json",
        encoding="utf-8",
    ) as handle:
        cfg = json.load(handle)
    cfg["model"].update(
        width=32,
        heads=4,
        pair_width=8,
        cond_width=16,
        time_width=16,
        index_width=16,
        separation_width=8,
        checkpoint_min_length=1,
    )
    cfg.update(
        bf16=False, learning_rate=0.001, warmup_steps=2, ema_start=2, global_batch=4
    )
    return cfg


def guard():
    root = os.environ.get("OMNIVERSO_ALLOWED_ROOT")
    if not root:
        raise ValueError("Export OMNIVERSO_ALLOWED_ROOT and caches before Python")
    return WriteGuard(root)


def batch(count=4, padded=7, seed=9):
    return collate(
        [synthetic_complex(seed + i, 5 + i % 2, f"test-{i}") for i in range(count)],
        padded,
    )


def gradients(model):
    return torch.cat(
        [
            p.grad.flatten() if p.grad is not None else torch.zeros_like(p).flatten()
            for p in model.parameters()
        ]
    )


def relative(left, right):
    return float(
        torch.linalg.vector_norm(left - right)
        / torch.linalg.vector_norm(right).clamp_min(1e-30)
    )


def flow_update(state):
    data = batch(seed=30 + state.cursor)
    latent = torch.zeros(4, 7, 8)
    x, z, tx, tz, target_x, target_z = flow_sample(data, latent)
    for indices in (slice(0, 2), slice(2, 4)):
        small = {name: value[indices] for name, value in data.items()}
        vx, vz = state.model(x[indices], z[indices], tx[indices], tz[indices], small)
        result = flow_loss(vx, vz, target_x[indices], target_z[indices], small["mask"])
        (result["loss"].sum() / 4).backward()
    return state.finish_update()


def fresh_state(seed=101):
    torch.manual_seed(seed)
    cfg = config()
    model = FlowDenoiser(cfg["model"]).float()
    return TrainingState(model, cfg, "cpu")


def run_test(name, function):
    torch.set_num_threads(1)
    try:
        numbers = function()
        print("PASS " + name + " " + json.dumps(numbers, sort_keys=True), flush=True)
    except Exception as error:
        print("FAIL " + name + " " + json.dumps({"error": str(error)}), flush=True)
        raise


if __name__ == "__main__":
    run_test(
        "support",
        lambda: {
            "cpu_threads": torch.get_num_threads(),
            "fixture_global_batch": config()["global_batch"],
        },
    )
