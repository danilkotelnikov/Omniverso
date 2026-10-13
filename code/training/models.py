"""Deterministic autoencoder and unconditional block-time flow network."""

import math

import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint

from precision import FloatLayerNorm, attention, fp32, linear_float


# Shards use Angstrom; centred model coordinates and coordinate noise use nm.
NM_PER_ANGSTROM = 0.1
TRANSLATION_NOISE_NM = 0.2


def parameter_report(module):
    tensors = {
        name: {
            "shape": list(p.shape),
            "count": p.numel(),
            "dtype": str(p.dtype),
            "trainable": p.requires_grad,
        }
        for name, p in module.named_parameters()
    }
    return {"total": sum(p.numel() for p in module.parameters()), "tensors": tensors}


class CountedModule(nn.Module):
    def parameter_report(self):
        return parameter_report(self)


def sinusoidal(values, width):
    with fp32(values.device):
        frequencies = torch.exp(
            torch.arange(width // 2, device=values.device, dtype=torch.float32)
            * (-math.log(10000.0) / max(width // 2 - 1, 1))
        )
        phase = values.float().unsqueeze(-1) * frequencies
        return torch.cat((phase.sin(), phase.cos()), -1)


def centre_atoms(batch):
    with fp32(batch["atom37"].device):
        mask = batch["atom_mask"] & batch["mask"].unsqueeze(-1)
        atoms = batch["atom37"].float()
        centroid = (atoms * mask.unsqueeze(-1)).sum((1, 2)) / mask.sum(
            (1, 2)
        ).clamp_min(1).unsqueeze(-1)
        centred = (atoms - centroid[:, None, None, :]) * mask.unsqueeze(-1)
        return centred * NM_PER_ANGSTROM, mask


class SequenceBlock(CountedModule):
    def __init__(self, width, heads, cond_width, pair_width=0, update_pair=False):
        super().__init__()
        self.heads = heads
        self.width = width
        self.norm1 = FloatLayerNorm(width)
        self.norm2 = FloatLayerNorm(width)
        self.modulation = nn.Linear(cond_width, 6 * width)
        self.qkv = nn.Linear(width, 3 * width)
        self.projection = nn.Linear(width, width)
        # Gated feed-forward with hidden width 4 * width: 12 * width^2 weights per block.
        self.ff_in = nn.Linear(width, 8 * width)
        self.ff_out = nn.Linear(4 * width, width)
        self.pair_bias = (
            nn.Linear(pair_width, heads, bias=False) if pair_width else None
        )
        self.pair_mlp = (
            nn.Sequential(
                FloatLayerNorm(pair_width),
                nn.Linear(pair_width, 2 * pair_width),
                nn.GELU(),
                nn.Linear(2 * pair_width, pair_width),
            )
            if update_pair
            else None
        )

    def forward(self, h, pair, cond, mask):
        if self.pair_mlp is not None:
            pair = (pair + self.pair_mlp(pair)) * (
                mask[:, :, None] & mask[:, None, :]
            ).unsqueeze(-1)
        shift1, scale1, gate1, shift2, scale2, gate2 = (
            self.modulation(cond).unsqueeze(1).chunk(6, -1)
        )
        qkv = self.qkv(self.norm1(h) * (1 + scale1) + shift1)
        b, length, _ = qkv.shape
        q, k, v = qkv.reshape(
            b, length, 3, self.heads, self.width // self.heads
        ).permute(2, 0, 3, 1, 4)
        bias = (
            self.pair_bias(pair).permute(0, 3, 1, 2).float()
            if self.pair_bias is not None
            else h.new_zeros(b, self.heads, length, length, dtype=torch.float32)
        )
        # Mask keys. Padded queries are zeroed after both residuals.
        bias = bias.masked_fill(~mask[:, None, None, :], float("-inf"))
        attended = (
            attention(q, k, v, bias).transpose(1, 2).reshape(b, length, self.width)
        )
        h = (h + gate1.sigmoid() * self.projection(attended)) * mask.unsqueeze(-1)
        value, gate = self.ff_in(self.norm2(h) * (1 + scale2) + shift2).chunk(2, -1)
        h = (h + gate2.sigmoid() * self.ff_out(F.silu(gate) * value)) * mask.unsqueeze(
            -1
        )
        return h, pair


class SequenceStack(CountedModule):
    def __init__(
        self,
        layers,
        width,
        heads,
        cond_width,
        pair_width=0,
        pair_option="none",
        checkpoint_min_length=300,
        checkpointing=True,
    ):
        super().__init__()
        if width % heads or pair_option not in ("every_layer", "every_2", "none"):
            raise ValueError("Invalid width/heads or pair_option")
        self.checkpointing = checkpointing
        self.checkpoint_min_length = checkpoint_min_length
        self.layers = nn.ModuleList(
            [
                SequenceBlock(
                    width,
                    heads,
                    cond_width,
                    pair_width,
                    pair_width > 0
                    and (
                        pair_option == "every_layer"
                        or (pair_option == "every_2" and i % 2 == 1)
                    ),
                )
                for i in range(layers)
            ]
        )
        self.norm = FloatLayerNorm(width)

    def forward(self, h, pair, cond, mask):
        for layer in self.layers:
            if (
                self.checkpointing
                and self.training
                and h.shape[1] >= self.checkpoint_min_length
            ):
                h, pair = checkpoint(layer, h, pair, cond, mask, use_reentrant=False)
            else:
                h, pair = layer(h, pair, cond, mask)
        return self.norm(h) * mask.unsqueeze(-1)


class Encoder(CountedModule):
    def __init__(self, cfg):
        super().__init__()
        width, cond = cfg["width"], cfg["cond_width"]
        self.input = nn.Linear(111 + 37 + 21, width)
        self.index = nn.Linear(cfg["index_width"], width)
        self.index_width = cfg["index_width"]
        self.condition = nn.Parameter(torch.zeros(cond))
        self.stack = SequenceStack(
            cfg["ae_layers"],
            width,
            cfg["heads"],
            cond,
            checkpointing=cfg["checkpointing"],
            checkpoint_min_length=cfg["checkpoint_min_length"],
        )
        self.latent_head = nn.Linear(width, cfg["latent_width"])

    def forward(self, batch):
        # Encoder coordinate features are centred nm, converted from the Angstrom batch once.
        atoms, atom_mask = centre_atoms(batch)
        with fp32(atoms.device):
            features = torch.cat(
                (
                    atoms.flatten(-2),
                    atom_mask.float(),
                    F.one_hot(batch["aatype"].long(), 21).float(),
                ),
                -1,
            )
            h = self.input(features) + self.index(
                sinusoidal(batch["residx"], self.index_width)
            )
        cond = self.condition.expand(h.shape[0], -1)
        h = self.stack(h, None, cond, batch["mask"])
        return linear_float(self.latent_head, h) * batch["mask"].unsqueeze(-1)


class Decoder(CountedModule):
    def __init__(self, cfg):
        super().__init__()
        width, cond = cfg["width"], cfg["cond_width"]
        self.input = nn.Linear(3 + cfg["latent_width"], width)
        self.index = nn.Linear(cfg["index_width"], width)
        self.index_width = cfg["index_width"]
        self.condition = nn.Parameter(torch.zeros(cond))
        self.stack = SequenceStack(
            cfg["ae_layers"],
            width,
            cfg["heads"],
            cond,
            checkpointing=cfg["checkpointing"],
            checkpoint_min_length=cfg["checkpoint_min_length"],
        )
        self.coordinate_head = nn.Linear(width, 111)
        self.residue_head = nn.Linear(width, 21)

    def forward(self, ca, z, batch):
        # C-alpha input and all-atom coordinate output are in nm; latents are unchanged.
        with fp32(ca.device):
            h = self.input(torch.cat((ca.float(), z.float()), -1)) + self.index(
                sinusoidal(batch["residx"], self.index_width)
            )
        h = self.stack(h, None, self.condition.expand(h.shape[0], -1), batch["mask"])
        keep = batch["mask"].unsqueeze(-1)
        coords = (linear_float(self.coordinate_head, h) * keep).reshape(
            *h.shape[:2], 37, 3
        )
        logits = linear_float(self.residue_head, h) * keep
        return coords, logits


class Autoencoder(CountedModule):
    def __init__(self, cfg):
        super().__init__()
        self.encoder, self.decoder = Encoder(cfg), Decoder(cfg)
        self.latent_penalty = cfg.get("latent_penalty", 0.01)

    def forward(self, batch):
        # Reconstruction targets and predictions are in nm, so reconstruction MSE is in nm^2.
        atoms, mask = centre_atoms(batch)
        z = self.encoder(batch)
        coords, logits = self.decoder(atoms[:, :, 1], z, batch)
        with fp32(atoms.device):
            reconstruction = (
                (coords.float() - atoms).square() * mask.unsqueeze(-1)
            ).sum((1, 2, 3)) / (3 * mask.sum((1, 2)).clamp_min(1))
            sequence = F.cross_entropy(
                logits.float().transpose(1, 2), batch["aatype"].long(), reduction="none"
            )
            sequence = (sequence * batch["mask"]).sum(1) / batch["mask"].sum(
                1
            ).clamp_min(1)
            penalty = (z.float().square() * batch["mask"].unsqueeze(-1)).sum((1, 2)) / (
                z.shape[-1] * batch["mask"].sum(1).clamp_min(1)
            )
            loss = reconstruction + sequence + self.latent_penalty * penalty
            # Per-coordinate RMSE in Angstrom; atom RMSD would be 10 * sqrt(3 * reconstruction).
            coordinate_rmse_angstrom = 10 * reconstruction.sqrt()
        return {
            "loss": loss,
            "reconstruction": reconstruction,
            "sequence": sequence,
            "latent_penalty": penalty,
            "coordinate_rmse_angstrom": coordinate_rmse_angstrom,
            "z": z,
            "coordinates": coords,
            "logits": logits,
        }


class FlowDenoiser(CountedModule):
    def __init__(self, cfg):
        super().__init__()
        width, pair_width, cond = cfg["width"], cfg["pair_width"], cfg["cond_width"]
        self.input = nn.Linear(3 + cfg["latent_width"], width)
        self.index_width, self.time_width = cfg["index_width"], cfg["time_width"]
        self.index = nn.Linear(self.index_width, width)
        self.time = nn.Sequential(
            nn.Linear(2 * self.time_width, cond), nn.SiLU(), nn.Linear(cond, cond)
        )
        self.separation = nn.Embedding(258, cfg["separation_width"])
        self.separation_to_pair = nn.Linear(cfg["separation_width"], pair_width)
        self.chain_pair = nn.Embedding(2, pair_width)
        self.distance_to_pair = nn.Linear(30, pair_width)
        self.register_buffer("distance_centres", torch.linspace(1, 30, 30))
        self.stack = SequenceStack(
            cfg["denoiser_layers"],
            width,
            cfg["heads"],
            cond,
            pair_width,
            cfg["pair_option"],
            cfg["checkpoint_min_length"],
            cfg["checkpointing"],
        )
        self.coordinate_head = nn.Linear(width, 3)
        self.latent_head = nn.Linear(width, cfg["latent_width"])

    def forward(self, x, z, tx, tz, batch):
        with fp32(x.device):
            x, z = x.float(), z.float()
            h = self.input(torch.cat((x, z), -1)) + self.index(
                sinusoidal(batch["residx"], self.index_width)
            )
            # Explicit subtraction avoids length-dependent cdist algorithms.
            distances = (x[:, :, None] - x[:, None, :]).square().sum(-1).sqrt()
            # Lock v2 nearest-centre bins are defined in Angstrom (centres 1 to 30). The midpoints are converted
            # once to nm with the multiplication that converts the coordinates, so a distance that equals a
            # midpoint falls in the lower bin and no division adds rounding noise to the comparison.
            boundaries = (
                (self.distance_centres[1:] + self.distance_centres[:-1]) / 2
            ) * NM_PER_ANGSTROM
            bins = F.one_hot(
                torch.bucketize(distances.contiguous(), boundaries), 30
            ).float()
        same_chain = batch["chain"][:, :, None] == batch["chain"][:, None, :]
        separation = (batch["residx"][:, :, None] - batch["residx"][:, None, :]).clamp(
            -128, 128
        ) + 128
        separation = torch.where(same_chain, separation, 257).long()
        pair = (
            self.distance_to_pair(bins)
            + self.separation_to_pair(self.separation(separation))
            + self.chain_pair(same_chain.long())
        )
        pair = pair * (batch["mask"][:, :, None] & batch["mask"][:, None, :]).unsqueeze(
            -1
        )
        cond = self.time(
            torch.cat(
                (
                    sinusoidal(tx * 1000, self.time_width),
                    sinusoidal(tz * 1000, self.time_width),
                ),
                -1,
            )
        )
        h = self.stack(h, pair, cond, batch["mask"])
        vx = linear_float(self.coordinate_head, h) * batch["mask"].unsqueeze(-1)
        vz = linear_float(self.latent_head, h) * batch["mask"].unsqueeze(-1)
        return vx, vz


def draw_coordinate_noise(x_data):
    with fp32(x_data.device):
        # Independent 1 nm coordinate noise plus one shared 0.2 nm translation per complex.
        independent = torch.randn_like(x_data, dtype=torch.float32)
        translation = TRANSLATION_NOISE_NM * torch.randn(
            x_data.shape[0], 1, 3, device=x_data.device, dtype=torch.float32
        )
        return independent + translation, translation


def flow_interpolate(data, noise, time):
    with fp32(data.device):
        weight = time.float()[:, None, None]
        data, noise = data.float(), noise.float()
        return (1 - weight) * noise + weight * data, data - noise


def flow_sample(batch, latent):
    atoms, _ = centre_atoms(batch)
    with fp32(atoms.device):
        x_data, z_data = atoms[:, :, 1], latent.float()
        x_noise, _ = draw_coordinate_noise(x_data)
        z_noise = torch.randn_like(z_data)
        tx = torch.rand(x_data.shape[0], device=atoms.device)
        tz = torch.rand(x_data.shape[0], device=atoms.device)
        x, target_x = flow_interpolate(x_data, x_noise, tx)
        z, target_z = flow_interpolate(z_data, z_noise, tz)
        # Padded residues carry exact zeros, as the padding rule of Lock v2 requires.
        keep = batch["mask"].unsqueeze(-1)
        return x * keep, z * keep, tx, tz, target_x * keep, target_z * keep


def flow_loss(vx, vz, target_x, target_z, mask):
    # Coordinate state and target velocity are in nm; x_loss is in nm^2. Latent loss is unchanged.
    with fp32(vx.device):
        count = mask.sum(1).clamp_min(1)
        lx = ((vx.float() - target_x.float()).square() * mask.unsqueeze(-1)).sum(
            (1, 2)
        ) / (3 * count)
        lz = ((vz.float() - target_z.float()).square() * mask.unsqueeze(-1)).sum(
            (1, 2)
        ) / (vz.shape[-1] * count)
        return {"loss": lx + lz, "x_loss": lx, "z_loss": lz}
