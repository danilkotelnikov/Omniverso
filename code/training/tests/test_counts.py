from test_support import run_test
from pathlib import Path
import json
import torch
from models import Autoencoder, FlowDenoiser, parameter_report


def check():
    with open(
        Path(__file__).resolve().parents[1] / "configs" / "reference_2gpu.json",
        encoding="utf-8",
    ) as handle:
        cfg = json.load(handle)["model"]
    # Meta allocation counts tensors without allocating reference-size storage.
    with torch.device("meta"):
        autoencoder = Autoencoder(cfg)
        counts = {
            "encoder": parameter_report(autoencoder.encoder)["total"],
            "decoder": parameter_report(autoencoder.decoder)["total"],
            "autoencoder": parameter_report(autoencoder)["total"],
        }
        for option in ("every_layer", "every_2", "none"):
            cfg["pair_option"] = option
            counts["denoiser_" + option] = parameter_report(FlowDenoiser(cfg))["total"]
    counts["reference_difference_from_159000000"] = (
        counts["denoiser_every_layer"] - 159000000
    )
    assert counts["autoencoder"] == counts["encoder"] + counts["decoder"]
    # Regression values for the gated feed-forward design of cycle 1 (lock v2, section 3).
    expected = {
        "encoder": 127949832,
        "decoder": 127923844,
        "autoencoder": 255873676,
        "denoiser_every_layer": 153102091,
        "denoiser_every_2": 151258123,
        "denoiser_none": 149414155,
        "reference_difference_from_159000000": -5897909,
    }
    assert counts == expected, counts
    return counts


if __name__ == "__main__":
    run_test("A2", check)
