from test_support import config, gradients, relative, run_test
import copy
import torch
from data import collate, synthetic_complex
from models import Autoencoder, FlowDenoiser, flow_loss

TOLERANCE = 1e-5


def check():
    torch.manual_seed(14)
    cfg = config()["model"]
    item = synthetic_complex(3, 5, "padding")
    short, long = collate([item], 5), collate([item], 9)
    errors = {}
    for checkpointing in (False, True):
        for option in ("every_layer", "every_2", "none"):
            cfg.update(checkpointing=checkpointing, pair_option=option)
            for stage, model in (
                ("ae", Autoencoder(cfg)),
                ("denoiser", FlowDenoiser(cfg)),
            ):
                other = copy.deepcopy(model)
                x, z = torch.randn(1, 5, 3), torch.randn(1, 5, 8)
                target_x, target_z = torch.randn_like(x), torch.randn_like(z)

                def loss(network, data):
                    if stage == "ae":
                        return network(data)["loss"].mean()
                    length = data["mask"].shape[1]

                    def pad(value):
                        return torch.nn.functional.pad(value, (0, 0, 0, length - 5))

                    vx, vz = network(
                        pad(x), pad(z), torch.tensor([0.4]), torch.tensor([0.7]), data
                    )
                    return flow_loss(
                        vx, vz, pad(target_x), pad(target_z), data["mask"]
                    )["loss"].mean()

                left, right = loss(model, short), loss(other, long)
                left.backward()
                right.backward()
                gradient_error = relative(gradients(other), gradients(model))
                loss_error = float((left - right).abs() / left.abs().clamp_min(1e-30))
                assert max(gradient_error, loss_error) <= TOLERANCE, (
                    stage,
                    option,
                    checkpointing,
                    gradient_error,
                    loss_error,
                )
                errors[f"{stage}_{option}_checkpoint{int(checkpointing)}"] = {
                    "gradient_relative": gradient_error,
                    "loss_relative": loss_error,
                }
    return {"lengths": [5, 9], "tolerance": TOLERANCE, "cases": errors}


if __name__ == "__main__":
    run_test("A7", check)
