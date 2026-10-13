from test_support import (
    batch,
    config,
    flow_update,
    fresh_state,
    guard,
    relative,
    run_test,
)
from argparse import Namespace
import copy
from contextlib import redirect_stdout
import hashlib
import io
import json
import math
import os
from pathlib import Path
import time
from unittest.mock import patch

import torch

from models import (
    Autoencoder,
    FlowDenoiser,
    NM_PER_ANGSTROM,
    TRANSLATION_NOISE_NM,
    centre_atoms,
    draw_coordinate_noise,
    flow_interpolate,
    flow_sample,
)
from data import ShardReader, sha256
from precision import trunk_autocast
from train import (
    COORDINATE_CONTRACT,
    LatentCache,
    TrainingState,
    comparisons,
    configure_environment,
    load_checkpoint,
    load_frozen_autoencoder,
    run,
    save_checkpoint,
)


EXPECTED_CONTRACT = {
    "coordinate_unit": "nm",
    "nm_per_angstrom": 0.1,
    "translation_noise_nm": 0.2,
    "distance_bins": "30 centres, 1 to 30 Angstrom after conversion",
    "reconstruction_metric": "per-coordinate RMSE in Angstrom = 10*sqrt(MSE in nm^2)",
}


def check_centring():
    data = batch(count=2, padded=7)
    # Known Angstrom geometry, including nonzero missing and padded atom slots.
    data["atom37"] = (torch.arange(2 * 7 * 37 * 3, dtype=torch.float64) % 97).reshape(
        2, 7, 37, 3
    ) / 4 + 10
    mask = data["atom_mask"] & data["mask"].unsqueeze(-1)
    with trunk_autocast("cpu"):
        centred, present = centre_atoms(data)
    assert centred.dtype == torch.float32 and torch.equal(present, mask)
    assert torch.count_nonzero(centred[~mask]) == 0
    # Centre in nm independently in double precision; the implementation centres in Angstrom first.
    reference = torch.zeros_like(data["atom37"])
    for i in range(len(reference)):
        nm = data["atom37"][i][mask[i]] / 10
        reference[i][mask[i]] = nm - nm.mean(0)
    error = float((centred.double() - reference).abs().max())
    assert error <= 1e-6, error
    centroid = (centred * mask.unsqueeze(-1)).sum((1, 2)) / mask.sum((1, 2)).unsqueeze(
        -1
    )
    centroid_error = float(centroid.abs().max())
    assert centroid_error <= 1e-6, centroid_error
    scaled, _ = centre_atoms({**data, "atom37": 10 * data["atom37"]})
    torch.testing.assert_close(scaled, 10 * centred, rtol=1e-5, atol=1e-6)
    scaling_error = relative(scaled, 10 * centred)
    assert scaling_error <= 1e-5, scaling_error
    return {
        "reference_max_abs_nm": error,
        "centroid_max_abs_nm": centroid_error,
        "scaling_relative_error": scaling_error,
    }


def check_noise():
    shape = (120000, 2, 3)
    seed = 741
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        noise, translation = draw_coordinate_noise(torch.zeros(shape))
    generator = torch.Generator().manual_seed(seed)
    independent_reference = torch.randn(shape, generator=generator)
    translation_reference = 0.2 * torch.randn(shape[0], 1, 3, generator=generator)
    torch.testing.assert_close(translation, translation_reference, rtol=0, atol=0)
    torch.testing.assert_close(
        noise, independent_reference + translation_reference, rtol=0, atol=0
    )
    assert translation.shape == (shape[0], 1, 3)
    shared = noise - independent_reference
    torch.testing.assert_close(shared, translation.expand_as(shared), rtol=0, atol=1e-6)
    torch.testing.assert_close(shared[:, 0], shared[:, 1], rtol=0, atol=1e-6)
    independent_std = float((noise - translation).std())
    translation_std = float(translation.std())
    combined_std = float(noise.std())
    assert abs(independent_std - 1.0) <= 0.01, independent_std
    assert abs(translation_std - 0.2) <= 0.003, translation_std
    assert abs(combined_std - math.sqrt(1.04)) <= 0.01, combined_std
    assert noise.dtype == translation.dtype == torch.float32
    # Exercise the caller as well: a separate unused draw helper would not suffice.
    with patch("models.draw_coordinate_noise", wraps=draw_coordinate_noise) as draw:
        flow_sample(batch(count=2), torch.zeros(2, 7, 8))
        assert draw.call_count == 1
    return {
        "complex_draws": shape[0],
        "independent_std_nm": independent_std,
        "translation_std_nm": translation_std,
        "combined_std_nm": combined_std,
    }


def check_bins():
    midpoints = torch.arange(1.5, 30.0, dtype=torch.float32)
    angstrom = torch.cat(
        (
            torch.arange(36, dtype=torch.float32),
            midpoints - 1e-4,
            midpoints,
            midpoints + 1e-4,
        )
    )
    x = torch.zeros(len(angstrom), 2, 3)
    x[:, 1, 0] = angstrom * NM_PER_ANGSTROM
    data = {
        "mask": torch.ones(len(x), 2, dtype=torch.bool),
        "residx": torch.arange(2).expand(len(x), -1),
        "chain": torch.zeros(len(x), 2, dtype=torch.long),
    }
    model = FlowDenoiser(config()["model"]).eval()
    captured = []
    bucketize = torch.bucketize

    def observe(distances, boundaries):
        result = bucketize(distances, boundaries)
        torch.testing.assert_close(
            boundaries, midpoints * NM_PER_ANGSTROM, rtol=0, atol=0
        )
        captured.append(result[:, 0, 1])
        return result

    with torch.no_grad(), patch("models.torch.bucketize", observe):
        model(
            x, torch.zeros(len(x), 2, 8), torch.zeros(len(x)), torch.ones(len(x)), data
        )
    # Independent nearest-centre reference; argmin chooses the lower centre on ties.
    reference = (angstrom[:, None] - torch.arange(1, 31)).abs().argmin(-1)
    assert len(captured) == 1
    mismatch = captured[0] != reference
    assert not mismatch.any(), {
        "angstrom": angstrom[mismatch].tolist(),
        "actual_bins": captured[0][mismatch].tolist(),
        "expected_bins": reference[mismatch].tolist(),
    }
    tie_start = 36 + len(midpoints)
    assert torch.equal(
        captured[0][tie_start : tie_start + len(midpoints)], torch.arange(29)
    )
    assert captured[0][0] == 0 and captured[0][35] == 29
    return {"distances": len(angstrom), "lower_bin_ties": len(midpoints)}


def check_path():
    data = torch.arange(24, dtype=torch.float32).reshape(4, 2, 3) / 10
    noise = -torch.ones_like(data)
    times = torch.tensor([0.0, 1.0, 0.25, 0.75])
    interpolated, velocity = flow_interpolate(data, noise, times)
    reference = torch.stack(
        [noise[i] * (1 - float(t)) + data[i] * float(t) for i, t in enumerate(times)]
    )
    torch.testing.assert_close(interpolated, reference, rtol=0, atol=1e-6)
    torch.testing.assert_close(velocity, data - noise, rtol=0, atol=1e-6)
    assert torch.equal(interpolated[0], noise[0]) and torch.equal(
        interpolated[1], data[1]
    )
    # Fixed draws test the actual sampler's endpoint, target and latent wiring.
    sample_data = batch(count=4)
    atoms, _ = centre_atoms(sample_data)
    latent = torch.arange(4 * 7 * 8, dtype=torch.float32).reshape(4, 7, 8) / 100
    coordinate_noise, latent_noise = (
        torch.full((4, 7, 3), -0.5),
        torch.ones_like(latent),
    )
    with (
        patch(
            "models.draw_coordinate_noise",
            return_value=(coordinate_noise, torch.zeros(4, 1, 3)),
        ),
        patch("models.torch.randn_like", return_value=latent_noise),
        patch("models.torch.rand", side_effect=[times, times.flip(0)]),
    ):
        x, z, tx, tz, target_x, target_z = flow_sample(sample_data, latent)
    for state, endpoint, initial, t, target in (
        (x, atoms[:, :, 1], coordinate_noise, tx, target_x),
        (z, latent, latent_noise, tz, target_z),
    ):
        keep = sample_data["mask"].unsqueeze(-1)  # padded residues carry exact zeros
        expected = (
            (1 - t[:, None, None]) * initial + t[:, None, None] * endpoint
        ) * keep
        torch.testing.assert_close(state, expected, rtol=0, atol=1e-6)
        torch.testing.assert_close(
            target, (endpoint - initial) * keep, rtol=0, atol=1e-6
        )
    return {"times": times.tolist(), "tolerance": 1e-6}


def check_reconstruction():
    data = batch(count=2)
    atoms, mask = centre_atoms(data)
    model = Autoencoder(config()["model"])

    def constant_error(ca, z, batch):
        return atoms + 0.1, torch.zeros(*ca.shape[:2], 21)

    with (
        torch.no_grad(),
        patch.object(model.decoder, "forward", constant_error),
        trunk_autocast("cpu"),
    ):
        result = model(data)
    assert (
        result["reconstruction"].dtype
        == result["coordinate_rmse_angstrom"].dtype
        == torch.float32
    )
    torch.testing.assert_close(
        result["reconstruction"], torch.full((2,), 0.01), rtol=0, atol=1e-7
    )
    torch.testing.assert_close(
        result["coordinate_rmse_angstrom"], torch.ones(2), rtol=0, atol=1e-5
    )
    atom_rmsd = (
        10
        * (
            ((result["coordinates"] - atoms).square().sum(-1) * mask).sum((1, 2))
            / mask.sum((1, 2))
        ).sqrt()
    )
    torch.testing.assert_close(
        atom_rmsd, math.sqrt(3) * result["coordinate_rmse_angstrom"], rtol=0, atol=1e-5
    )
    torch.testing.assert_close(
        atom_rmsd, torch.full((2,), math.sqrt(3)), rtol=0, atol=1e-5
    )
    return {
        "mse_nm_squared": result["reconstruction"].tolist(),
        "coordinate_rmse_angstrom": result["coordinate_rmse_angstrom"].tolist(),
        "atom_rmsd_angstrom": atom_rmsd.tolist(),
    }


def check_checkpoints(policy):
    refused = 0
    for stage in ("ae", "denoiser"):
        if stage == "ae":
            state = TrainingState(Autoencoder(config()["model"]), config(), "cpu")
            state.model(batch())["loss"].mean().backward()
            assert state.finish_update()[0]
        else:
            state = fresh_state()
            assert flow_update(state)[0]
        directory = policy.mkdir("tests/units/checkpoints/" + stage)
        path, _ = save_checkpoint(state, policy, directory, stage, "test-units")
        payload = torch.load(path, map_location="cpu", weights_only=False)
        assert payload["coordinate_contract"] == EXPECTED_CONTRACT
        for label, contract in (
            ("missing", None),
            ("wrong_unit", {**EXPECTED_CONTRACT, "coordinate_unit": "angstrom"}),
            ("wrong_noise", {**EXPECTED_CONTRACT, "translation_noise_nm": 2.0}),
        ):
            invalid = copy.deepcopy(payload)
            if contract is None:
                del invalid["coordinate_contract"]
            else:
                invalid["coordinate_contract"] = contract
            # Invalid weights prove that the contract error comes before weight loading.
            invalid["model"] = {}
            bad_path = policy.save(directory / (label + ".pt"), invalid)
            before = copy.deepcopy(state.payload(stage, "test-units", 1))
            loaders = [
                lambda: load_checkpoint(state, policy, bad_path, stage, "test-units")
            ]
            if stage == "ae":
                loaders.append(
                    lambda: load_frozen_autoencoder(state.model, policy, bad_path)
                )
            for loader in loaders:
                try:
                    loader()
                except ValueError as error:
                    assert "coordinate contract is missing or incompatible" in str(
                        error
                    ), str(error)
                    assert "retrain both stages" in str(error), str(error)
                else:
                    raise AssertionError(
                        "Incompatible coordinate checkpoint was accepted"
                    )
                assert comparisons(before, state.payload(stage, "test-units", 1)) == 0
                refused += 1
        # Valid resume and frozen-AE paths still accept current checkpoints.
        load_checkpoint(state, policy, path, stage, "test-units")
        if stage == "ae":
            load_frozen_autoencoder(state.model, policy, path)
    return {
        "refused_loads": refused,
        "valid_stage_resumes": 2,
        "valid_frozen_ae_loads": 1,
    }


def check_run_evidence(policy):
    run_id = "units-" + str(time.time_ns())
    cfg = config()
    cfg.update(
        run_id=run_id,
        updates=10,
        synthetic_per_bucket=4,
        checkpoint_every=10,
        buckets=[{"length": 6, "microbatch": 2}, {"length": 8, "microbatch": 2}],
    )
    cfg["model"]["checkpointing"] = False
    finish_update, ae_forward = TrainingState.finish_update, Autoencoder.forward
    from train import flow_loss

    output = {}
    for stage in ("ae", "denoiser"):
        cfg["latent_cache"] = stage == "denoiser"
        attempts, microsteps = [], []
        skipped = False

        def observe_result(result):
            names = (
                ("loss", "reconstruction", "sequence", "latent_penalty")
                if stage == "ae"
                else ("loss", "x_loss", "z_loss")
            )
            microsteps.append(
                {
                    name: float(result[name].detach().sum()) / cfg["global_batch"]
                    for name in names
                }
            )
            return result

        def observed_ae(model, data):
            return observe_result(ae_forward(model, data))

        def observed_flow(*args):
            return observe_result(flow_loss(*args))

        def skip_once(state):
            nonlocal skipped
            if state.step == 2 and not skipped:
                next(
                    p for p in state.model.parameters() if p.grad is not None
                ).grad.flatten()[0] = float("nan")
                skipped = True
            applied, norm = finish_update(state)
            attempts.append(
                {
                    "applied": applied,
                    "metrics": {
                        name: sum(m[name] for m in microsteps) for name in microsteps[0]
                    },
                }
            )
            microsteps.clear()
            return applied, norm

        args = Namespace(
            stage=stage,
            device="cpu",
            backend="gloo",
            allowed_root=str(policy.root),
            output_name=run_id,
            resume=None,
            compare_checkpoint=None,
        )
        log = io.StringIO()
        with (
            patch.dict(os.environ, {"RANK": "0", "WORLD_SIZE": "1", "LOCAL_RANK": "0"}),
            patch.object(TrainingState, "finish_update", skip_once),
            patch.object(Autoencoder, "forward", observed_ae),
            patch("train.flow_loss", observed_flow),
            redirect_stdout(log),
        ):
            run(cfg, args)
        with open(
            policy.path(f"runs/{run_id}/{stage}/run_card.json"), encoding="utf-8"
        ) as handle:
            card = json.load(handle)
        assert card["coordinate_contract"] == EXPECTED_CONTRACT
        assert len(attempts) == 11 and sum(a["applied"] for a in attempts) == 10
        assert sum(r["skip"] for r in card["rank_records"][0]) == 1
        windows = [
            json.loads(line[len("METRICS ") :])
            for line in log.getvalue().splitlines()
            if line.startswith("METRICS ")
        ]
        assert windows == card["metric_windows"] and len(windows) == 1
        window = windows[0]
        assert window["successful_updates"] == 10 and window["skipped_updates"] == 1
        totals = {
            name: sum(a["metrics"][name] for a in attempts if a["applied"])
            for name in attempts[0]["metrics"]
        }
        expected = {"loss_sum_since_log": totals["loss"]}
        if stage == "ae":
            expected.update(
                x_or_reconstruction_sum=totals["reconstruction"],
                z_or_sequence_sum=totals["sequence"],
                coordinate_rmse_angstrom=10 * math.sqrt(totals["reconstruction"] / 10),
                sequence_cross_entropy=totals["sequence"] / 10,
                latent_penalty=totals["latent_penalty"] / 10,
            )
        else:
            expected.update(
                x_or_reconstruction_sum=totals["x_loss"],
                z_or_sequence_sum=totals["z_loss"],
                x_loss=totals["x_loss"] / 10,
                z_loss=totals["z_loss"] / 10,
            )
        for name, value in expected.items():
            assert math.isclose(window[name], value, rel_tol=1e-5, abs_tol=1e-6), (
                stage,
                name,
                window[name],
                value,
            )
        checkpoint = torch.load(
            policy.path(card["checkpoint"]), map_location="cpu", weights_only=False
        )
        assert checkpoint["coordinate_contract"] == EXPECTED_CONTRACT
        output[stage] = {
            "successful_updates": 10,
            "skipped_updates": 1,
            "metric_keys": sorted(expected),
        }
        cfg["ae_checkpoint"] = (
            card["checkpoint"] if stage == "ae" else cfg["ae_checkpoint"]
        )
        if stage == "denoiser":
            encoder_digest = sha256(policy.path(cfg["ae_checkpoint"]))
            expected_cache = {
                "encoder_sha256": encoder_digest,
                "manifest_sha256": sha256(card["resolved_paths"]["manifest"]),
                "coordinate_contract": EXPECTED_CONTRACT,
                "bf16": cfg["bf16"],
                "tf32": cfg["tf32"],
                "code_sha256": {
                    name: sha256(Path(__file__).resolve().parents[1] / name)
                    for name in ("models.py", "precision.py", "data.py")
                },
            }
            identity = hashlib.sha256(
                json.dumps(expected_cache, sort_keys=True).encode()
            ).hexdigest()
            manifest = policy.path(f"latents/{identity}/manifest.json")
            with open(manifest, encoding="utf-8") as handle:
                record = json.load(handle)
            assert record["contract"] == expected_cache
            record["contract"]["coordinate_contract"]["coordinate_unit"] = "angstrom"
            policy.json(manifest, record)
            reader = ShardReader(card["resolved_paths"]["manifest"])
            encoder = Autoencoder(cfg["model"]).encoder.eval()
            try:
                LatentCache(encoder, reader, cfg, policy, "cpu", 0, encoder_digest)
            except ValueError as error:
                assert "Latent cache contract differs" in str(error), str(error)
            else:
                raise AssertionError(
                    "Latent cache from another coordinate unit was accepted"
                )
            output[stage]["incompatible_cache_refused"] = True
    return output


def check_padding():
    """Padded residues carry exact zeros in the sampler outputs and in the decoder outputs."""
    data = batch(count=2, padded=7)
    mask = data["mask"].clone()
    mask[:, -2:] = False
    data["mask"] = mask
    latent = torch.randn(2, 7, 8)
    x, z, tx, tz, target_x, target_z = flow_sample(data, latent)
    for name, tensor in (
        ("x", x),
        ("z", z),
        ("target_x", target_x),
        ("target_z", target_z),
    ):
        assert torch.count_nonzero(tensor[~mask]) == 0, name
        assert torch.count_nonzero(tensor[mask]) > 0, name
    model = Autoencoder(config()["model"]).eval()
    atoms, _ = centre_atoms(data)
    with torch.no_grad():
        coords, logits = model.decoder(atoms[:, :, 1], latent, data)
    assert (
        torch.count_nonzero(coords[~mask]) == 0
        and torch.count_nonzero(logits[~mask]) == 0
    )
    return {
        "padded_residues": int((~mask).sum()),
        "zero_outputs": ["x", "z", "target_x", "target_z", "coordinates", "logits"],
    }


def check():
    # Match the existing resume/DDP fixtures: the caller exports the allowed root and caches before Python.
    policy = guard()
    configure_environment(policy)
    assert NM_PER_ANGSTROM == 0.1 and TRANSLATION_NOISE_NM == 0.2
    assert COORDINATE_CONTRACT == EXPECTED_CONTRACT
    checks = {
        "centring": check_centring,
        "noise": check_noise,
        "bins": check_bins,
        "flow_path": check_path,
        "padding": check_padding,
        "reconstruction": check_reconstruction,
        "checkpoints": lambda: check_checkpoints(policy),
        "run_evidence": lambda: check_run_evidence(policy),
    }
    results, failures = {}, {}
    for name, function in checks.items():
        try:
            results[name] = function()
        except Exception as error:
            failures[name] = str(error)
    # Retain evidence for independent checks even if a midpoint criterion fails.
    assert not failures, json.dumps(
        {"failures": failures, "passed": results}, sort_keys=True
    )
    return results


if __name__ == "__main__":
    run_test("units", check)
