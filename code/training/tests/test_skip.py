from test_support import flow_update, fresh_state, run_test
import copy
import torch
from train import comparisons


def check():
    state = fresh_state()
    state.cfg["ema_start"] = 0
    assert flow_update(state)[0]
    before = copy.deepcopy(state.payload("denoiser", "skip", 1))
    for p in state.model.parameters():
        p.grad = torch.zeros_like(p)
    next(state.model.parameters()).grad.flatten()[0] = float("nan")
    applied, _ = state.finish_update()
    assert not applied
    after = state.payload("denoiser", "skip", 1)
    errors = {
        name + "_max_abs": comparisons(before[name], after[name])
        for name in ("model", "optimizer", "ema", "step", "cursor", "scheduler")
    }
    assert max(errors.values()) == 0, errors
    assert all(p.grad is None for p in state.model.parameters())
    assert flow_update(state)[0] and state.step == 2
    return {
        **errors,
        "skipped_updates": 1,
        "next_step": state.step,
        "gradients_cleared": True,
    }


if __name__ == "__main__":
    run_test("A9", check)
