"""Calculations behind main section 206 and Supplementary Section S6 (cycle-1 training): FLOP per complex, update counts, storage.

Run from the repository root:  py -3 -B code/tools/flop_derivation.py
Add --counter to cross-check the matrix-product terms with PyTorch's FLOP counter on the CPU
(needs torch; imports code/training/models.py; writes nothing).

Every number printed here is "calculated" in the sense of AUTHORITY section 5. The assertions
fail if a value of section 206 or of the planning documents no longer holds.
"""

import math
import sys
from fractions import Fraction

W_, C_, H_, K_ = 768, 256, 12, 14  # width, pair width, heads, denoiser blocks
BUCKETS = (300, 400, 500)


def denoiser_terms(L, K=K_, w=W_, c=C_, h=H_):
    """Forward FLOP per complex of length L, by term."""
    return {
        "sequence": K
        * 32
        * w
        * w
        * L,  # 16 w^2 weights per block, 2 FLOP each, per residue
        "attention": K * 4 * w * L * L,  # scores and weighted sum, 2 L^2 w each
        "pair_update": K * 8 * c * c * L * L,  # 256 -> 512 -> 256 on L^2 pairs
        "pair_bias": K * 2 * c * h * L * L,  # 256 -> 12 on L^2 pairs
        "pair_builder": L
        * L
        * (2 * 30 * c + 2 * 128 * c),  # outside the formula of the planning values
        "projections": L * (2 * 11 * w + 2 * 256 * w + 2 * w * 11)
        + 2 * (512 * 256 + 256 * 256),
    }


def autoencoder_forward(L, w=W_):
    """Forward FLOP per complex of the autoencoder: 12 encoder and 12 decoder blocks, no pair stream."""
    seq = 24 * 32 * w * w * L
    att = 24 * 4 * w * L * L
    io = L * (
        2 * 169 * w
        + 2 * 256 * w
        + 2 * w * 8
        + 2 * 11 * w
        + 2 * 256 * w
        + 2 * w * 111
        + 2 * w * 21
    )
    return seq + att + io


def main():
    print("--- denoiser, training TFLOP per complex (4 x forward)")
    train = {}
    for L in BUCKETS:
        t = denoiser_terms(L)
        plan = t["sequence"] + t["attention"] + t["pair_update"] + t["pair_bias"]
        full = plan + t["pair_builder"] + t["projections"]
        train[L] = 4 * plan / 1e12
        print(
            L,
            {k: round(v / 1e9, 2) for k, v in t.items()},
            "plan x4 = %.3f, full x4 = %.3f TFLOP" % (4 * plan / 1e12, 4 * full / 1e12),
        )
    assert [round(train[L], 1) for L in BUCKETS] == [3.0, 5.2, 8.0]
    assert [round(train[L], 3) for L in BUCKETS] == [3.006, 5.203, 7.998]

    print("--- pair-update options and the medium candidate (TFLOP per complex)")
    for L in BUCKETS:
        t = denoiser_terms(L)
        base = t["sequence"] + t["attention"] + t["pair_bias"]
        every2 = 4 * (base + t["pair_update"] / 2) / 1e12
        none = 4 * base / 1e12
        med = denoiser_terms(L, K=12, w=640, c=128, h=10)
        medium = (
            4
            * (
                med["sequence"]
                + med["attention"]
                + med["pair_update"]
                + med["pair_bias"]
            )
            / 1e12
        )
        print(
            L,
            "every_2 %.3f  none %.3f  medium %.3f (%.3f of reference)"
            % (every2, none, medium, medium / train[L]),
        )

    print("--- autoencoder training TFLOP per complex")
    ae = {L: 4 * autoencoder_forward(L) / 1e12 for L in BUCKETS}
    print({L: round(v, 3) for L, v in ae.items()})
    assert [round(ae[L], 3) for L in BUCKETS] == [0.572, 0.774, 0.982]

    print(
        "--- per update (48 complexes) and implied rates at 312 TFLOP/s per card (two ranks)"
    )
    mean_den = sum(train.values()) / 3
    mean_ae = sum(ae.values()) / 3
    print(
        "denoiser per update",
        {L: round(48 * train[L], 1) for L in BUCKETS},
        "mean",
        round(48 * mean_den, 1),
    )
    print(
        "autoencoder per update",
        {L: round(48 * ae[L], 1) for L in BUCKETS},
        "mean",
        round(48 * mean_ae, 1),
    )
    for t in (0.5, 1.2, 2.5):
        print(
            "t=%.1f s: denoiser %.0f TFLOP/s (%.0f%%), autoencoder %.0f TFLOP/s (%.0f%%)"
            % (
                t,
                24 * mean_den / t,
                100 * 24 * mean_den / t / 312,
                24 * mean_ae / t,
                100 * 24 * mean_ae / t / 312,
            )
        )

    print("--- budget")
    W, f = 5256000, Fraction(85, 100)
    assert W / 3600 == 1460 and f * W == 4467600
    for t, expect in (
        (Fraction(1, 2), (8935200, 2233800, 6701400)),
        (Fraction(6, 5), (3723000, 930750, 2792250)),
        (Fraction(5, 2), (1787040, 446760, 1340280)),
    ):
        got = (
            int(f * W / t),
            math.floor(Fraction(1, 4) * f * W / t),
            math.floor(Fraction(3, 4) * f * W / t),
        )
        print(float(t), got)
        assert got == expect

    print("--- storage (bytes)")
    for name, n in (("autoencoder", 255873676), ("denoiser", 153102091)):
        ck = 16 * n + 2 * 2**20  # one checkpoint, two ranks
        projected = (
            4 * ck + 2**30
        )  # 3 kept + 1 temporary + 1 GiB cache reserve, no shards
        print(
            name,
            "checkpoint",
            ck,
            "projected",
            projected,
            "required",
            int(projected * 1.1 + 1),
        )
    assert int((4 * (16 * 153102091 + 2 * 2**20) + 2**30) * 1.1 + 1) == 11968730682
    assert int((4 * (16 * 255873676 + 2 * 2**20) + 2**30) * 1.1 + 1) == 19203850266

    print("--- memory scale")
    for B, L, est in ((8, 300, 24), (6, 400, 31), (4, 500, 32)):
        s = B * (L / 300) ** 2
        print(
            B,
            L,
            "BL^2",
            B * L * L,
            "s %.2f" % s,
            "stored pair stream %.1f GB" % (14 * B * L * L * 256 * 4 / 1e9),
            "5.6 + (s-1) x 2.6 = %.1f vs %d" % (5.6 + (s - 1) * 2.6, est),
        )


def counter():
    import json

    sys.dont_write_bytecode = True
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "code" / "training"))
    import torch
    from torch.utils.flop_counter import FlopCounterMode, _FlopCounterMode
    from models import FlowDenoiser, flow_sample

    class Counter(FlopCounterMode):  # no module tracker: it needs gradients
        def __enter__(self):
            self.flop_counts.clear()
            self.mode = _FlopCounterMode(self)
            self.mode.__enter__()
            return self

        def __exit__(self, *a):
            result = self.mode.__exit__(*a)
            self.mode = None
            return result

    cfg = json.load(
        open(
            Path(__file__).resolve().parents[2]
            / "code"
            / "training"
            / "configs"
            / "reference_2gpu.json"
        )
    )["model"]
    torch.manual_seed(0)
    model = FlowDenoiser(cfg).eval()
    for L in BUCKETS:
        g = torch.Generator().manual_seed(1)
        batch = {
            "atom37": torch.randn(1, L, 37, 3, generator=g) * 0.7,
            "atom_mask": torch.ones(1, L, 37, dtype=torch.bool),
            "aatype": torch.randint(0, 21, (1, L), generator=g),
            "chain": (torch.arange(L) >= L // 2).long()[None],
            "residx": torch.arange(L)[None],
            "mask": torch.ones(1, L, dtype=torch.bool),
        }
        with torch.no_grad():
            x, z, tx, tz, _, _ = flow_sample(batch, torch.randn(1, L, 8))
            with Counter(display=False) as counter_:
                model(x, z, tx, tz, batch)
        t = denoiser_terms(L)
        formula = sum(
            v for k, v in t.items() if k != "attention"
        )  # the counter does not see the attention kernel
        counted = counter_.get_total_flops()
        print(
            L,
            "counted %.4e  formula without attention %.4e  difference %.4f%%"
            % (counted, formula, 100 * (formula - counted) / counted),
        )
        assert abs(formula - counted) / counted < 1e-4


if __name__ == "__main__":
    main()
    if "--counter" in sys.argv:
        counter()
