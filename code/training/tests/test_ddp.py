from test_support import guard, run_test
import copy
import os
import socket
import subprocess
import sys
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from train import (
    SumCommunication,
    TrainingState,
    comparisons,
    configure_environment,
    sum_gradients,
)

TOLERANCE = 1e-6


def check():
    if int(os.environ.get("WORLD_SIZE", 1)) != 2:
        configure_environment(guard())
        environment = dict(os.environ)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        environment.update(
            {"MASTER_ADDR": "127.0.0.1", "MASTER_PORT": str(port), "WORLD_SIZE": "2"}
        )
        if os.name == "nt":
            # This Windows wheel has no libuv; the env:// store reads USE_LIBUV.
            environment["USE_LIBUV"] = "0"
        # Two processes with env:// rendezvous. torch.distributed.run --standalone fails on this wheel.
        children = [
            subprocess.Popen(
                [sys.executable, __file__],
                env={**environment, "RANK": str(rank), "LOCAL_RANK": str(rank)},
            )
            for rank in range(2)
        ]
        codes = [child.wait(timeout=180) for child in children]
        assert codes == [0, 0], codes
        return {"processes": 2, "returncodes": codes}
    dist.init_process_group("gloo")
    rank = dist.get_rank()
    torch.manual_seed(27)
    model = torch.nn.Linear(3, 2).float()
    baseline = copy.deepcopy(model)
    distributed = DDP(model)
    distributed.register_comm_hook(SumCommunication(torch.device("cpu")), sum_gradients)
    x = torch.arange(12, dtype=torch.float32).reshape(4, 3) / 10
    target = torch.ones(4, 2)
    (baseline(x) - target).square().mean(-1).mean().backward()
    for microstep in range(2):
        index = microstep * 2 + rank
        from contextlib import nullcontext

        with distributed.no_sync() if microstep == 0 else nullcontext():
            (
                (distributed(x[index : index + 1]) - target[index : index + 1])
                .square()
                .mean(-1)
                .sum()
                / 4
            ).backward()
    errors = [
        float((p.grad - q.grad).abs().max())
        for p, q in zip(model.parameters(), baseline.parameters())
    ]
    assert max(errors) <= TOLERANCE, errors
    cfg = {
        "learning_rate": 0.001,
        "warmup_steps": 2,
        "clip_norm": 1.0,
        "ema_start": 0,
        "ema_decay": 0.999,
    }
    state = TrainingState(model, cfg, "cpu")
    assert state.finish_update()[0]
    before = copy.deepcopy(state.payload("test", "ddp", 2))
    for parameter in model.parameters():
        parameter.grad = torch.zeros_like(parameter)
    if rank == 0:
        next(model.parameters()).grad[0, 0] = float("nan")
    assert not state.finish_update()[0]
    skip_error = comparisons(before, state.payload("test", "ddp", 2))
    assert skip_error == 0.0 and all(p.grad is None for p in model.parameters())
    for parameter in model.parameters():
        parameter.grad = torch.zeros_like(parameter)
    assert state.finish_update()[0] and state.step == 2
    dist.destroy_process_group()
    return {
        "rank": rank,
        "world_size": 2,
        "gradient_max_abs": max(errors),
        "skip_state_max_abs": skip_error,
        "next_step": state.step,
        "tolerance": TOLERANCE,
    }


if __name__ == "__main__":
    run_test("DDP_A4_A9", check)
