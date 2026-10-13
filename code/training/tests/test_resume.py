from test_support import flow_update, fresh_state, guard, run_test
from train import comparisons, load_checkpoint, save_checkpoint

TOLERANCE = 1e-6


def check():
    uninterrupted = fresh_state()
    for _ in range(6):
        applied, _ = flow_update(uninterrupted)
        assert applied
    split = fresh_state()
    for _ in range(3):
        assert flow_update(split)[0]
    policy = guard()
    directory = policy.mkdir("tests/resume")
    path, _ = save_checkpoint(split, policy, directory, "denoiser", "test-resume")
    resumed = fresh_state(seed=555)
    load_checkpoint(resumed, policy, path, "denoiser", "test-resume")
    for _ in range(3):
        assert flow_update(resumed)[0]
    errors = {
        "parameters_max_abs": comparisons(
            uninterrupted.model.state_dict(), resumed.model.state_dict()
        ),
        "ema_max_abs": comparisons(uninterrupted.ema, resumed.ema),
        "optimizer_max_abs": comparisons(
            uninterrupted.optimizer.state_dict(), resumed.optimizer.state_dict()
        ),
        "scheduler_max_abs": comparisons(
            uninterrupted.scheduler.state_dict(), resumed.scheduler.state_dict()
        ),
    }
    assert max(errors.values()) <= TOLERANCE, errors
    assert resumed.step == uninterrupted.step == resumed.cursor == 6
    return {
        **errors,
        "uninterrupted_updates": 6,
        "split_updates": [3, 3],
        "tolerance": TOLERANCE,
    }


if __name__ == "__main__":
    run_test("A8", check)
