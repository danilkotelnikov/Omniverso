from test_support import batch, config, run_test
import torch
from models import Autoencoder, FlowDenoiser, flow_loss, flow_sample
from train import TrainingState


def check():
    torch.manual_seed(19)
    cfg = config()
    cfg.update(learning_rate=0.003, warmup_steps=2, ema_start=2)
    cfg["model"]["checkpointing"] = False
    data = batch()
    autoencoder = Autoencoder(cfg["model"])
    ae_state = TrainingState(autoencoder, cfg, "cpu")
    ae_losses = []
    for _ in range(30):
        result = autoencoder(data)
        ae_losses.append(float(result["loss"].mean().detach()))
        result["loss"].mean().backward()
        assert ae_state.finish_update()[0]
    encoder = autoencoder.encoder.eval().requires_grad_(False)
    with torch.no_grad():
        latent = encoder(data)
    fixed = flow_sample(data, latent)
    model = FlowDenoiser(cfg["model"])
    state = TrainingState(model, cfg, "cpu")
    history = []
    for _ in range(100):
        x, z, tx, tz, target_x, target_z = fixed
        vx, vz = model(x, z, tx, tz, data)
        loss = flow_loss(vx, vz, target_x, target_z, data["mask"])
        history.append(
            (
                float(loss["x_loss"].mean().detach()),
                float(loss["z_loss"].mean().detach()),
            )
        )
        loss["loss"].mean().backward()
        assert state.finish_update()[0]
    assert ae_losses[-1] < ae_losses[0]
    assert history[-1][0] < history[0][0] and history[-1][1] < history[0][1], history
    return {
        "ae_initial": ae_losses[0],
        "ae_final": ae_losses[-1],
        "ae_updates": 30,
        "x_initial": history[0][0],
        "x_final": history[-1][0],
        "z_initial": history[0][1],
        "z_final": history[-1][1],
        "flow_updates": 100,
    }


if __name__ == "__main__":
    run_test("A6_synthetic", check)
