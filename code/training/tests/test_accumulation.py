from test_support import batch, config, gradients, relative, run_test
import copy
import torch
from models import Autoencoder, FlowDenoiser, flow_loss, flow_sample

TOLERANCE = 1e-6


def check():
    torch.manual_seed(12)
    cfg = config()["model"]
    cfg["checkpointing"] = False
    data = batch(count=6)
    latent = torch.zeros(6, 7, 8)
    x, z, tx, tz, target_x, target_z = flow_sample(data, latent)
    errors = {}
    for stage, model in (("ae", Autoencoder(cfg)), ("denoiser", FlowDenoiser(cfg))):
        accumulated = copy.deepcopy(model)

        def loss(network, sl):
            small = {name: value[sl] for name, value in data.items()}
            if stage == "ae":
                return network(small)["loss"]
            vx, vz = network(x[sl], z[sl], tx[sl], tz[sl], small)
            return flow_loss(vx, vz, target_x[sl], target_z[sl], small["mask"])["loss"]

        loss(model, slice(None)).mean().backward()
        for start in (0, 2, 4):
            (loss(accumulated, slice(start, start + 2)).sum() / 6).backward()
        errors[stage + "_gradient_relative"] = relative(
            gradients(accumulated), gradients(model)
        )
        assert errors[stage + "_gradient_relative"] <= TOLERANCE, errors
    return {**errors, "microbatches": 3, "total_complexes": 6, "tolerance": TOLERANCE}


if __name__ == "__main__":
    run_test("A4", check)
