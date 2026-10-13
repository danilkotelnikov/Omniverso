"""Offline training entry point. All persistent output uses WriteGuard."""

import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import statistics
import subprocess
import time
import zipfile

import numpy as np
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP

from data import (
    BucketSampler,
    ShardReader,
    collate,
    pack_shard,
    seed_for,
    sha256,
    synthetic_complex,
)
from models import (
    Autoencoder,
    FlowDenoiser,
    NM_PER_ANGSTROM,
    TRANSLATION_NOISE_NM,
    flow_loss,
    flow_sample,
    parameter_report,
)
from precision import set_tf32, trunk_autocast


CACHE_VARIABLES = (
    "XDG_CACHE_HOME",
    "TORCH_HOME",
    "HF_HOME",
    "TRITON_CACHE_DIR",
    "TORCHINDUCTOR_CACHE_DIR",
    "CUDA_CACHE_PATH",
    "PIP_CACHE_DIR",
    "TMPDIR",
    "APPTAINER_CACHEDIR",
    "APPTAINER_TMPDIR",
    "SINGULARITY_CACHEDIR",
    "PYTHONPYCACHEPREFIX",
)
LOCAL_ROOT = Path(__file__).resolve().parents[3] / "scratch" / "smoke-local"
ORIGIN = "omniverso-cycle1-own-training"
COORDINATE_CONTRACT = {
    "coordinate_unit": "nm",
    "nm_per_angstrom": NM_PER_ANGSTROM,
    "translation_noise_nm": TRANSLATION_NOISE_NM,
    "distance_bins": "30 centres, 1 to 30 Angstrom after conversion",
    "reconstruction_metric": "per-coordinate RMSE in Angstrom = 10*sqrt(MSE in nm^2)",
}


def require_coordinate_contract(payload):
    if payload.get("coordinate_contract") != COORDINATE_CONTRACT:
        raise ValueError(
            "Checkpoint coordinate contract is missing or incompatible; retrain both stages in nm"
        )


class WriteGuard:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()
        self.home = Path.home().resolve()
        local = self.root == LOCAL_ROOT.resolve()
        # Only the local smoke root or a directory under the node's /mnt/fox2 mount is allowed.
        if not (local or self.root.as_posix().startswith("/mnt/fox2/")):
            raise ValueError(
                f"Refused storage root outside /mnt/fox2 and the local smoke root: {self.root}"
            )
        if self.root.is_relative_to(self.home) and not local:
            raise ValueError(f"Refused output root under user home: {self.root}")
        if self.root == Path(self.root.anchor):
            raise ValueError("Refused filesystem root as allowed root")

    def path(self, path):
        path = Path(path).expanduser()
        target = (path if path.is_absolute() else self.root / path).resolve()
        if not target.is_relative_to(self.root):
            raise ValueError(f"Refused output outside allowed root: {target}")
        if target.is_relative_to(self.home) and not target.is_relative_to(
            LOCAL_ROOT.resolve()
        ):
            raise ValueError(f"Refused output under user home: {target}")
        return target

    def mkdir(self, path):
        target = self.path(path)
        target.mkdir(parents=True, exist_ok=True)
        return target

    def atomic(self, path, writer):
        target = self.path(path)
        self.mkdir(target.parent)
        temporary = self.path(str(target) + f".tmp-{os.getpid()}")
        try:
            with open(temporary, "wb") as handle:
                writer(handle)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path(target))
            # Persist the rename on systems supporting directory fsync.
            if os.name != "nt":
                fd = os.open(target.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
        finally:
            if temporary.exists():
                self.path(temporary).unlink()
        return target

    def json(self, path, value):
        return self.atomic(
            path,
            lambda handle: handle.write(
                (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()
            ),
        )

    def save(self, path, value):
        return self.atomic(path, lambda handle: torch.save(value, handle))


def configure_environment(guard):
    values = {
        "OMNIVERSO_ALLOWED_ROOT": str(guard.root),
        "OMNIVERSO_ROOT": str(guard.root),
    }
    for name in CACHE_VARIABLES:
        default = guard.root / ("tmp" if "TMP" in name else "cache") / name.lower()
        values[name] = str(guard.mkdir(os.environ.get(name, str(default))))
    for name in ("TEMP", "TMP"):
        # Windows normally supplies home-based defaults for these variables.
        values[name] = str(guard.mkdir(guard.root / "tmp"))
    os.environ.update(values)
    return values


def rng_state(device):
    state = {
        "python": random.getstate(),
        "numpy": np.random.get_state(),
        "torch": torch.get_rng_state(),
    }
    if torch.device(device).type == "cuda":
        state["cuda"] = torch.cuda.get_rng_state(device)
    return state


def restore_rng(state, device):
    random.setstate(state["python"])
    np.random.set_state(state["numpy"])
    torch.set_rng_state(state["torch"].cpu())
    if "cuda" in state:
        torch.cuda.set_rng_state(state["cuda"].cpu(), device)


class Warmup:
    def __init__(self, optimizer, lr, warmup):
        self.optimizer, self.lr, self.warmup, self.step = optimizer, lr, warmup, 0
        self._apply()

    def _apply(self):
        value = self.lr * min(1.0, (self.step + 1) / max(1, self.warmup))
        for group in self.optimizer.param_groups:
            group["lr"] = value

    def advance(self):
        self.step += 1
        self._apply()

    def state_dict(self):
        return {"lr": self.lr, "warmup": self.warmup, "step": self.step}

    def load_state_dict(self, value):
        self.lr, self.warmup, self.step = value["lr"], value["warmup"], value["step"]
        self._apply()


class TrainingState:
    def __init__(self, model, cfg, device):
        self.model, self.cfg, self.device = model, cfg, torch.device(device)
        self.optimizer = torch.optim.AdamW(
            model.parameters(),
            lr=cfg["learning_rate"],
            betas=(0.9, 0.999),
            eps=1e-8,
            weight_decay=0.0,
            fused=self.device.type == "cuda",
        )
        self.scheduler = Warmup(
            self.optimizer, cfg["learning_rate"], cfg["warmup_steps"]
        )
        self.ema, self.step, self.cursor = {}, 0, 0

    def finish_update(self):
        parameters = [p for p in self.model.parameters() if p.grad is not None]
        norm = torch.nn.utils.clip_grad_norm_(
            parameters, self.cfg["clip_norm"], error_if_nonfinite=False
        )
        finite = (
            torch.isfinite(norm)
            & torch.stack([torch.isfinite(p.grad).all() for p in parameters]).all()
        ).int()
        if dist.is_initialized():
            dist.all_reduce(finite, op=dist.ReduceOp.MIN)
        # This scalar is the coherent skip decision, not a norm/logging transfer.
        # Its host synchronisation is accounted for in complete-update wall time.
        if not bool(finite.item()):
            self.optimizer.zero_grad(set_to_none=True)
            return False, norm
        self.optimizer.step()
        self.step += 1
        self.cursor += 1
        self.scheduler.advance()
        with torch.no_grad():
            if self.step > self.cfg["ema_start"]:
                if not self.ema:
                    self.ema = {
                        name: p.detach().clone().float()
                        for name, p in self.model.named_parameters()
                    }
                else:
                    for name, p in self.model.named_parameters():
                        self.ema[name].lerp_(
                            p.detach().float(), 1 - self.cfg["ema_decay"]
                        )
        self.optimizer.zero_grad(set_to_none=True)
        return True, norm

    def payload(self, stage, config_digest, world_size):
        return {
            "origin": ORIGIN,
            "stage": stage,
            "config_digest": config_digest,
            "coordinate_contract": COORDINATE_CONTRACT.copy(),
            "world_size": world_size,
            "device_type": self.device.type,
            "model": self.model.state_dict(),
            "optimizer": self.optimizer.state_dict(),
            "ema": self.ema,
            "scheduler": self.scheduler.state_dict(),
            "step": self.step,
            "cursor": self.cursor,
            "microstep": 0,
        }

    def restore(self, payload):
        require_coordinate_contract(payload)
        if payload.get("origin") != ORIGIN or payload.get("microstep") != 0:
            raise ValueError(
                "Input is not an own-training optimizer-boundary checkpoint"
            )
        self.model.load_state_dict(payload["model"])
        self.optimizer.load_state_dict(payload["optimizer"])
        self.ema = {
            name: value.to(self.device).float()
            for name, value in payload["ema"].items()
        }
        self.scheduler.load_state_dict(payload["scheduler"])
        self.step, self.cursor = payload["step"], payload["cursor"]


def save_checkpoint(state, guard, directory, stage, digest, rank=0, world=1, pinned=()):
    stem = f"checkpoint_{state.step:08d}"
    rng_path = guard.save(
        directory / f"{stem}.rng-rank{rank}.pt", rng_state(state.device)
    )
    if dist.is_initialized():
        dist.barrier()
    path = directory / f"{stem}.pt"
    if rank == 0:
        guard.save(path, state.payload(stage, digest, world))
        checkpoints = sorted(directory.glob("checkpoint_????????.pt"))
        keep = set(checkpoints[-3:]) | {guard.path(p) for p in pinned}
        for card_path in (guard.root / "runs").rglob("run_card.json"):
            with open(card_path, encoding="utf-8") as handle:
                card = json.load(handle)
            referenced = [
                card.get("checkpoint"),
                card.get("resolved_paths", {}).get("ae_checkpoint"),
                *card.get("pinned_checkpoints", []),
            ]
            keep.update(guard.path(p) for p in referenced if p)
        for old in checkpoints:
            if old not in keep:
                guard.path(old).unlink()
                for old_rng in directory.glob(old.stem + ".rng-rank*.pt"):
                    guard.path(old_rng).unlink()
    if dist.is_initialized():
        dist.barrier()
    return path, rng_path


def load_checkpoint(state, guard, path, stage, digest, rank=0, world=1):
    path = guard.path(path)
    payload = torch.load(path, map_location="cpu", weights_only=False)
    require_coordinate_contract(payload)
    if (
        payload["stage"] != stage
        or payload["config_digest"] != digest
        or payload["world_size"] != world
        or payload["device_type"] != state.device.type
    ):
        raise ValueError(
            "Resume requires the same stage, training configuration, device type, and world size"
        )
    state.restore(payload)
    restore_rng(
        torch.load(
            guard.path(path.with_name(path.stem + f".rng-rank{rank}.pt")),
            map_location="cpu",
            weights_only=False,
        ),
        state.device,
    )


def load_frozen_autoencoder(ae, guard, path):
    payload = torch.load(guard.path(path), map_location="cpu", weights_only=False)
    require_coordinate_contract(payload)
    if (
        payload.get("origin") != ORIGIN
        or payload.get("stage") != "ae"
        or payload.get("step", 0) < 1
    ):
        raise ValueError(
            "Autoencoder input must come from a completed own-training update"
        )
    ae.load_state_dict(payload["model"])
    return ae.encoder.eval().requires_grad_(False)


class SumCommunication:
    def __init__(self, device):
        self.device, self.events = device, []


def sum_gradients(state, bucket):
    buffer = bucket.buffer()
    if buffer.dtype != torch.float32:
        raise ValueError("DDP reduction must be float32")
    pair = None
    if state.device.type == "cuda":
        pair = (
            torch.cuda.Event(enable_timing=True),
            torch.cuda.Event(enable_timing=True),
        )
        pair[0].record(torch.cuda.current_stream(state.device))
    future = dist.all_reduce(buffer, op=dist.ReduceOp.SUM, async_op=True).get_future()

    def complete(result):
        if pair is not None:
            pair[1].record(torch.cuda.current_stream(state.device))
            state.events.append(pair)
        return result.value()[0]

    return future.then(complete)


def synthetic_manifest(cfg, guard, rank):
    directory = guard.root / "data" / cfg["run_id"]
    manifest = guard.path(directory / "manifest.json")
    if rank == 0 and not manifest.exists():
        records, lower = [], 0
        for bucket_index, bucket in enumerate(cfg["buckets"]):
            complexes = []
            for i in range(cfg["synthetic_per_bucket"]):
                identifier = f"b{bucket_index}-{i}"
                seed = seed_for(cfg["run_id"], identifier)
                length = random.Random(seed).randint(
                    max(lower + 1, bucket["length"] // 2), bucket["length"]
                )
                complexes.append(synthetic_complex(seed, length, identifier))
            path = guard.atomic(
                directory / f"shard_{bucket_index}.npz",
                lambda handle: handle.write(pack_shard(complexes)),
            )
            records.append({"file": path.name, "sha256": sha256(path)})
            lower = bucket["length"]
        guard.json(manifest, {"schema": 1, "units": "angstrom", "shards": records})
    if dist.is_initialized():
        dist.barrier()
    return manifest


class LatentCache:
    def __init__(self, encoder, reader, cfg, guard, device, rank, encoder_digest):
        if (
            not cfg.get("canonical_encoder_input", False)
            or cfg.get("rotation", False)
            or cfg.get("crop", False)
        ):
            raise ValueError(
                "Latent caching requires canonical input without rotation or crop before encoding"
            )
        contract = {
            "encoder_sha256": encoder_digest,
            "manifest_sha256": sha256(reader.manifest),
            "coordinate_contract": COORDINATE_CONTRACT.copy(),
            "bf16": cfg["bf16"],
            "tf32": cfg["tf32"],
            "code_sha256": {
                name: sha256(Path(__file__).parent / name)
                for name in ("models.py", "precision.py", "data.py")
            },
        }
        identity = hashlib.sha256(
            json.dumps(contract, sort_keys=True).encode()
        ).hexdigest()
        self.directory = guard.root / "latents" / identity
        self.guard = guard
        manifest = self.directory / "manifest.json"
        if rank == 0 and not manifest.exists():
            entries = {}
            for index, identifier in enumerate(reader.ids):
                item = reader[index]
                batch = collate([item], reader.lengths[index], device)
                with torch.no_grad(), trunk_autocast(device, cfg["bf16"]):
                    z = encoder(batch)[0].cpu().numpy().astype(np.float16)
                path = self.directory / (
                    hashlib.sha256(identifier.encode()).hexdigest() + ".npz"
                )

                def write(handle):
                    np.savez(
                        handle, latent=z, chain=item["chain"], residx=item["residx"]
                    )

                guard.atomic(path, write)
                entries[identifier] = {"file": path.name, "sha256": sha256(path)}
            guard.json(
                manifest, {"contract": contract, "schema": 1, "entries": entries}
            )
        if dist.is_initialized():
            dist.barrier()
        with open(manifest, encoding="utf-8") as handle:
            record = json.load(handle)
        if record.get("schema") != 1 or record.get("contract") != contract:
            raise ValueError(
                "Latent cache contract differs from encoder, data, code, precision, or coordinates"
            )
        self.entries = record["entries"]

    def get(self, batch, latent_width):
        result = torch.zeros(
            *batch["mask"].shape,
            latent_width,
            dtype=torch.float32,
            device=batch["mask"].device,
        )
        for i, identifier in enumerate(batch["complex_id"]):
            entry = self.entries[identifier]
            path = self.guard.path(self.directory / entry["file"])
            if sha256(path) != entry["sha256"]:
                raise ValueError(f"Latent cache SHA-256 mismatch: {path}")
            with np.load(path, allow_pickle=False) as archive:
                keys = {
                    (int(c), int(r)): j
                    for j, (c, r) in enumerate(zip(archive["chain"], archive["residx"]))
                }
                rows = [keys[(c, r)] for c, r in batch["residue_keys"][i]]
                count = len(rows)
                result[i, :count] = torch.from_numpy(
                    archive["latent"][rows].astype(np.float32)
                ).to(result.device)
        return result


def preflight(cfg, guard, trainable_count, frozen_count, world):
    shard_bytes = (
        cfg["synthetic_per_bucket"]
        * sum(b["length"] for b in cfg["buckets"])
        * (111 * 4 + 37 + 1 + 2 + 4)
        if cfg["synthetic"]
        else 0
    )
    cache_bytes = int(cfg["cache_reserve_bytes"])
    largest_shard_bytes = shard_bytes
    real_residues = 0
    if not cfg["synthetic"]:
        manifest = Path(cfg["manifest"]).resolve()
        if not manifest.is_file():
            raise ValueError(f"No shard manifest present: {manifest}")
        with open(manifest, encoding="utf-8") as handle:
            records = json.load(handle).get("shards", [])
        if not records:
            raise ValueError("No shards present in manifest")
        sizes = []
        for record in records:
            shard = (manifest.parent / record["file"]).resolve()
            if not shard.is_relative_to(manifest.parent) or not shard.is_file():
                raise ValueError(f"No shard present under manifest directory: {shard}")
            with zipfile.ZipFile(shard) as archive:
                sizes.append(sum(entry.file_size for entry in archive.infolist()))
        # ShardReader keeps every shard resident in each rank, so the total is what counts.
        largest_shard_bytes = sum(sizes)
        # Upper bound from the total uncompressed bytes, without loading a shard.
        real_residues = sum(sizes) // (111 * 4 + 37 + 1 + 2 + 4) + 1
    latent_bytes = 0
    if cfg["latent_cache"]:
        if cfg["synthetic"]:
            residues = cfg["synthetic_per_bucket"] * sum(
                b["length"] for b in cfg["buckets"]
            )
        else:
            residues = real_residues
        latent_bytes = residues * (cfg["model"]["latent_width"] * 2 + 2 + 4)
    one_checkpoint = trainable_count * 16 + world * 1024 * 1024
    checkpoint_bytes = 3 * one_checkpoint
    projected = (
        shard_bytes + cache_bytes + latent_bytes + checkpoint_bytes + one_checkpoint
    )
    required = int(projected * 1.1 + 1)
    guard.mkdir(guard.root)
    free = shutil.disk_usage(guard.root).free
    if free < required:
        raise ValueError(
            f"Insufficient free space: free={free}, required={required} bytes including 10% headroom"
        )
    # Conservative resident estimate: one shard, parameters, gradients, Adam, EMA.
    host_estimate = world * (
        largest_shard_bytes + trainable_count * 20 + frozen_count * 4
    )
    if host_estimate > cfg["host_limit_bytes"]:
        raise ValueError(
            "Projected host tensor storage exceeds configured host-memory ceiling"
        )
    return {
        "projected_bytes": projected,
        "required_bytes": required,
        "free_bytes": free,
        "shards_bytes": shard_bytes,
        "cache_reserve_bytes": cache_bytes,
        "latent_bytes": latent_bytes,
        "three_checkpoints_bytes": checkpoint_bytes,
        "atomic_checkpoint_temporary_bytes": one_checkpoint,
        "resident_shard_bytes": largest_shard_bytes,
        "host_tensor_estimate_bytes": host_estimate,
    }


def host_peak_bytes():
    if os.name != "nt":
        import resource

        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    import ctypes
    from ctypes import wintypes

    class MemoryCounters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (name, ctypes.c_size_t)
            for name in (
                "peak_working",
                "working",
                "peak_paged",
                "paged",
                "peak_nonpaged",
                "nonpaged",
                "pagefile",
                "peak_pagefile",
            )
        ]

    counters = MemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    api = ctypes.windll.psapi.GetProcessMemoryInfo
    api.argtypes = (ctypes.c_void_p, ctypes.POINTER(MemoryCounters), wintypes.DWORD)
    if not api(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
        raise OSError("Cannot read process peak working set")
    return int(counters.peak_working)


def git_identity():
    root = Path(__file__).resolve().parents[2]
    result = {}
    for name, args in (
        ("head", ["rev-parse", "HEAD"]),
        ("working_tree", ["status", "--porcelain"]),
    ):
        try:
            process = subprocess.run(
                ["git", "-C", str(root), *args],
                capture_output=True,
                text=True,
                check=False,
            )
            result[name] = {
                "value": process.stdout.strip(),
                "returncode": process.returncode,
                "stderr": process.stderr.strip(),
            }
        except OSError as error:
            result[name] = {"error": str(error)}
    return result


def tree_hashes():
    root = Path(__file__).resolve().parent
    return {
        str(path.relative_to(root)).replace("\\", "/"): sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def comparisons(left, right):
    if isinstance(left, torch.Tensor):
        if left.shape != right.shape or left.dtype != right.dtype:
            return float("inf")
        if left.numel() == 0:
            return 0.0
        return float((left.cpu().double() - right.cpu().double()).abs().max())
    if isinstance(left, dict):
        if left.keys() != right.keys():
            return float("inf")
        return max((comparisons(left[k], right[k]) for k in left), default=0.0)
    if isinstance(left, (tuple, list)):
        return (
            max((comparisons(a, b) for a, b in zip(left, right)), default=0.0)
            if len(left) == len(right)
            else float("inf")
        )
    return 0.0 if left == right else float("inf")


def percentile90(values):
    ordered = sorted(values)
    position = 0.9 * (len(ordered) - 1)
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def run(cfg, args):
    guard = WriteGuard(args.allowed_root)
    environment = configure_environment(guard)
    rank, world, local_rank = (
        int(os.environ.get(name, default))
        for name, default in (("RANK", "0"), ("WORLD_SIZE", "1"), ("LOCAL_RANK", "0"))
    )
    device = torch.device(f"cuda:{local_rank}" if args.device == "cuda" else "cpu")
    if device.type == "cuda":
        if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
            raise ValueError("CUDA and BF16 support required for GPU run")
        torch.cuda.set_device(device)
    if world > 1:
        dist.init_process_group(backend=args.backend)
    if device.type == "cpu":
        torch.set_num_threads(cfg.get("cpu_threads", 1))
    initial_seed = seed_for(cfg["run_id"], "model")
    random.seed(initial_seed)
    np.random.seed(initial_seed % 2**32)
    torch.manual_seed(initial_seed)
    tf32 = set_tf32(cfg["tf32"])
    model = (
        Autoencoder(cfg["model"]) if args.stage == "ae" else FlowDenoiser(cfg["model"])
    ).float()
    counts = {args.stage: parameter_report(model)}
    encoder = None
    if args.stage == "denoiser":
        if not cfg.get("ae_checkpoint"):
            raise ValueError(
                "Denoiser requires the checkpoint produced by this autoencoder training stage"
            )
        ae = Autoencoder(cfg["model"]).float()
        encoder = load_frozen_autoencoder(ae, guard, cfg["ae_checkpoint"])
        counts["frozen_encoder"] = parameter_report(encoder)
        del ae
    preflight_record = preflight(
        cfg,
        guard,
        counts[args.stage]["total"],
        counts.get("frozen_encoder", {}).get("total", 0),
        world,
    )
    if rank == 0:
        print("PREFLIGHT " + json.dumps(preflight_record), flush=True)
    model = model.to(device).train()
    if encoder is not None:
        encoder.to(device)
    state = TrainingState(model, cfg, device)
    effective = {
        k: v
        for k, v in cfg.items()
        if k not in ("updates", "checkpoint_every", "max_wall_seconds")
    }
    digest = hashlib.sha256(json.dumps(effective, sort_keys=True).encode()).hexdigest()
    directory = guard.mkdir(
        guard.root / "runs" / (args.output_name or cfg["run_id"]) / args.stage
    )
    pinned = []
    previous_card = None
    if (directory / "run_card.json").exists():
        if not args.resume:
            raise ValueError(
                "Run directory already has evidence; use --resume or a new --output-name"
            )
        with open(directory / "run_card.json", encoding="utf-8") as handle:
            old_card = json.load(handle)
        pinned = [
            p
            for p in [
                old_card.get("checkpoint"),
                *old_card.get("pinned_checkpoints", []),
            ]
            if p
        ]
    if args.resume:
        load_checkpoint(state, guard, args.resume, args.stage, digest, rank, world)
        if rank == 0 and pinned:
            previous_card = guard.json(
                directory / f"run_card_previous_{time.time_ns()}.json", old_card
            )
    manifest = (
        synthetic_manifest(cfg, guard, rank)
        if cfg["synthetic"]
        else Path(cfg["manifest"])
    )
    reader = ShardReader(manifest)
    sampler = BucketSampler(cfg["run_id"], cfg["buckets"], reader, cfg["global_batch"])
    cache_started = time.perf_counter()
    cache = (
        LatentCache(
            encoder,
            reader,
            cfg,
            guard,
            device,
            rank,
            sha256(guard.path(cfg["ae_checkpoint"])),
        )
        if encoder is not None and cfg["latent_cache"]
        else None
    )
    cache_build_seconds = (
        time.perf_counter() - cache_started if cache is not None else 0.0
    )
    wrapped = (
        DDP(
            model,
            device_ids=[local_rank] if device.type == "cuda" else None,
            broadcast_buffers=False,
            gradient_as_bucket_view=True,
        )
        if world > 1
        else model
    )
    communication = SumCommunication(device)
    if world > 1:
        wrapped.register_comm_hook(communication, sum_gradients)
    # Per-rank noise streams start after identical model construction or resume.
    if not args.resume:
        torch.manual_seed(seed_for(cfg["run_id"], "noise", rank))
    overrides = {
        "ema_start": cfg["ema_start"],
        "warmup_steps": cfg["warmup_steps"],
        "model": cfg["model"],
        "global_batch": cfg["global_batch"],
        "accumulation_by_bucket": [
            cfg["global_batch"] // (world * b["microbatch"]) for b in cfg["buckets"]
        ],
    }
    module_counts = {
        name or args.stage: sum(p.numel() for p in module.parameters())
        for name, module in model.named_modules()
    }
    if encoder is not None:
        module_counts.update(
            {
                "frozen_encoder" + ("." + name if name else ""): sum(
                    p.numel() for p in module.parameters()
                )
                for name, module in encoder.named_modules()
            }
        )
    card = {
        "lock_version": 2,
        "origin": ORIGIN,
        "stage": args.stage,
        "coordinate_contract": COORDINATE_CONTRACT.copy(),
        "metric_windows": [],
        "configuration": cfg,
        "config_digest": digest,
        "environment": environment,
        "git": git_identity(),
        "code_sha256": tree_hashes(),
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "devices": [
            {
                "name": torch.cuda.get_device_name(i),
                "memory_bytes": torch.cuda.get_device_properties(i).total_memory,
            }
            for i in range(torch.cuda.device_count())
        ]
        if device.type == "cuda"
        else [{"name": "cpu"}],
        "world_size": world,
        "tf32": tf32,
        "time_sampling": "independent uniform[0,1] per complex for x and z",
        "overrides": overrides,
        "parameter_counts": counts,
        "optimizer_policy": {
            "name": "AdamW",
            "betas": [0.9, 0.999],
            "epsilon": 1e-8,
            "weight_decay": 0.0,
            "fused": device.type == "cuda",
            "clip_norm_type": 2.0,
        },
        "module_counts": module_counts,
        "resolved_paths": {
            "allowed_root": str(guard.root),
            "run_directory": str(directory),
            "manifest": str(reader.manifest),
            "resume": str(guard.path(args.resume)) if args.resume else None,
            "ae_checkpoint": str(guard.path(cfg["ae_checkpoint"]))
            if encoder is not None
            else None,
        },
        "preflight": preflight_record,
        "data": {"manifest_sha256": sha256(reader.manifest), "complexes": len(reader)},
        "latent_cache_build_seconds": cache_build_seconds,
        "timing_note": "CUDA events measure stream work; complete wall time includes finite-decision transfers and checkpoints. Collective duration bounds exposed communication.",
        "pinned_checkpoints": pinned,
        "previous_run_card": str(previous_card) if previous_card else None,
        "status": "running",
    }
    card_path = directory / "run_card.json"
    if rank == 0:
        guard.json(card_path, card)
        print(
            "COUNTS "
            + json.dumps({name: entry["total"] for name, entry in counts.items()}),
            flush=True,
        )
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    records, pending, skips = [], [], 0
    run_peak_allocated, run_peak_reserved = 0, 0
    metrics = torch.zeros(4, device=device, dtype=torch.float32)
    started = time.perf_counter()
    last_wall = started
    latest = None

    def flush():
        nonlocal last_wall
        if device.type == "cuda":
            torch.cuda.synchronize(device)
        elapsed = time.perf_counter() - last_wall
        successful = sum(not item["skip"] for item in pending)
        skipped = sum(item["skip"] for item in pending)
        for item in pending:
            events = item.pop("events")
            item["wall_amortised_ms"] = elapsed * 1000 / max(1, successful)
            if events:
                item["microstep_ms"] = [
                    a.elapsed_time(b) for a, b in events["microsteps"]
                ]
                item["optimizer_ema_ms"] = events["optimizer"][0].elapsed_time(
                    events["optimizer"][1]
                )
                item["update_device_ms"] = events["total"][0].elapsed_time(
                    events["total"][1]
                )
                item["collective_ms"] = sum(
                    a.elapsed_time(b) for a, b in events["communication"]
                )
                item["exposed_communication_upper_bound_ms"] = item["collective_ms"]
            records.append(item)
        pending.clear()
        values = metrics.clone()
        if world > 1:
            dist.all_reduce(values, op=dist.ReduceOp.SUM)
        if rank == 0:
            # Each update sums per-complex losses / global_batch across ranks; skips never enter metrics.
            means = values / max(1, successful)
            window = {
                "step": state.step,
                "loss_sum_since_log": values[0].item(),
                "x_or_reconstruction_sum": values[1].item(),
                "z_or_sequence_sum": values[2].item(),
                "wall_ms_per_update": elapsed * 1000 / max(1, successful),
                "gradient_norm": float(last_norm),
                "successful_updates": successful,
                "skipped_updates": skipped,
            }
            if args.stage == "ae":
                # Average MSE first, then take its root; this is per-coordinate RMSE, not atom RMSD.
                window.update(
                    coordinate_rmse_angstrom=(10 * means[1].sqrt()).item(),
                    sequence_cross_entropy=means[2].item(),
                    latent_penalty=means[3].item(),
                )
            else:
                window.update(x_loss=means[1].item(), z_loss=means[2].item())
            card["metric_windows"].append(window)
            guard.json(card_path, card)
            print("METRICS " + json.dumps(window), flush=True)
        host_total = torch.tensor(host_peak_bytes(), dtype=torch.int64, device=device)
        if world > 1:
            dist.all_reduce(host_total, op=dist.ReduceOp.SUM)
        if host_total.item() > cfg["host_limit_bytes"]:
            raise RuntimeError(
                "Sum of rank process peak host memory exceeds the host ceiling"
            )
        metrics.zero_()
        last_wall = time.perf_counter()

    while state.step < cfg["updates"]:
        if time.perf_counter() - started > cfg["max_wall_seconds"]:
            raise RuntimeError("Configured wall-time ceiling reached")
        forced = (
            state.cursor // cfg["updates_per_bucket"]
            if cfg.get("updates_per_bucket")
            else state.cursor % len(cfg["buckets"])
            if cfg.get("bucket_schedule") == "round_robin"
            else None
        )
        bucket_index, bucket, microsteps = sampler.draw(
            state.cursor, rank, world, forced
        )
        checkpointing = (
            cfg["model"]["checkpointing"]
            and bucket["length"] >= cfg["model"]["checkpoint_min_length"]
        )
        events = (
            {"microsteps": [], "communication": []} if device.type == "cuda" else None
        )
        cpu_update_start = time.perf_counter()
        if events is not None:
            torch.cuda.reset_peak_memory_stats(device)
            total_start = torch.cuda.Event(enable_timing=True)
            total_start.record()
        start_rng = rng_state(device)
        losses = torch.zeros(4, dtype=torch.float32, device=device)
        for microstep, indices in enumerate(microsteps):
            batch = collate([reader[i] for i in indices], bucket["length"], device)
            if events is not None:
                before, after = (
                    torch.cuda.Event(enable_timing=True),
                    torch.cuda.Event(enable_timing=True),
                )
                before.record()
            sync = (
                wrapped.no_sync()
                if world > 1 and microstep < len(microsteps) - 1
                else nullcontext()
            )
            with sync:
                with trunk_autocast(device, cfg["bf16"]):
                    if args.stage == "ae":
                        result = wrapped(batch)
                        loss1, loss2 = result["reconstruction"], result["sequence"]
                    else:
                        with torch.no_grad():
                            latent = (
                                cache.get(batch, cfg["model"]["latent_width"])
                                if cache is not None
                                else encoder(batch)
                            )
                        x, z, tx, tz, target_x, target_z = flow_sample(batch, latent)
                        vx, vz = wrapped(x, z, tx, tz, batch)
                        result = flow_loss(vx, vz, target_x, target_z, batch["mask"])
                        loss1, loss2 = result["x_loss"], result["z_loss"]
                loss = result["loss"].sum() / cfg["global_batch"]
                loss.backward()
            penalty = (
                result["latent_penalty"].detach().sum() / cfg["global_batch"]
                if args.stage == "ae"
                else loss.detach().new_zeros(())
            )
            losses += torch.stack(
                (
                    loss.detach(),
                    loss1.detach().sum() / cfg["global_batch"],
                    loss2.detach().sum() / cfg["global_batch"],
                    penalty,
                )
            )
            if events is not None:
                after.record()
                events["microsteps"].append((before, after))
        if events is not None:
            opt_before, opt_after = (
                torch.cuda.Event(enable_timing=True),
                torch.cuda.Event(enable_timing=True),
            )
            opt_before.record()
        applied, last_norm = state.finish_update()
        if events is not None:
            opt_after.record()
            end = torch.cuda.Event(enable_timing=True)
            events.update(
                {
                    "optimizer": (opt_before, opt_after),
                    "total": (total_start, end),
                    "communication": communication.events[:],
                }
            )
            communication.events.clear()
        checkpoint_ms = 0.0
        if applied:
            skips = 0
            metrics += losses
            if (
                state.step % cfg["checkpoint_every"] == 0
                or state.step == cfg["updates"]
            ):
                before = time.perf_counter()
                latest, _ = save_checkpoint(
                    state, guard, directory, args.stage, digest, rank, world
                )
                checkpoint_ms = (time.perf_counter() - before) * 1000
        else:
            skips += 1
            restore_rng(start_rng, device)
            if skips >= 3:
                raise RuntimeError(
                    "Three consecutive non-finite updates; no training counter advanced"
                )
        if events is not None:
            # Includes host gaps, data work, and checkpoint storage before the end event.
            end.record()
        allocated = (
            torch.cuda.max_memory_allocated(device) if device.type == "cuda" else 0
        )
        reserved = (
            torch.cuda.max_memory_reserved(device) if device.type == "cuda" else 0
        )
        run_peak_allocated = max(run_peak_allocated, allocated)
        run_peak_reserved = max(run_peak_reserved, reserved)
        if reserved > cfg["gpu_limit_bytes"]:
            raise RuntimeError("GPU reserved-memory ceiling exceeded")
        pending.append(
            {
                "step": state.step,
                "bucket": bucket["length"],
                "bucket_index": bucket_index,
                "skip": not applied,
                "checkpoint_ms": checkpoint_ms,
                "peak_allocated_bytes": allocated,
                "peak_reserved_bytes": reserved,
                "update_wall_ms": (time.perf_counter() - cpu_update_start) * 1000,
                "checkpointing": checkpointing,
                "events": events,
            }
        )
        if (applied and state.step % 10 == 0) or state.step == cfg["updates"]:
            flush()
    if pending:
        flush()
    # Gather observations at the end, rather than synchronising every timing event.
    all_records = [None] * world
    if world > 1:
        dist.all_gather_object(all_records, records)
    else:
        all_records = [records]
    memory = {
        "rank": rank,
        "allocated_bytes": run_peak_allocated,
        "reserved_bytes": run_peak_reserved,
        "host_peak_bytes": host_peak_bytes(),
    }
    all_memory = [None] * world
    if world > 1:
        dist.all_gather_object(all_memory, memory)
    else:
        all_memory = [memory]
    if rank == 0:
        summary = {}
        for bucket in cfg["buckets"]:
            items = [
                r for r in records if r["bucket"] == bucket["length"] and not r["skip"]
            ]
            measured = items[cfg["timing_warmup_per_bucket"] :]
            times = [r.get("update_device_ms", r["update_wall_ms"]) for r in measured]
            summary[str(bucket["length"])] = {
                "updates": len(items),
                "measured_updates": len(measured),
                "median_ms": statistics.median(times) if times else None,
                "p90_ms": percentile90(times) if times else None,
                "mean_ms": statistics.mean(times) if times else None,
                "peak_allocated_bytes": max(
                    (r["peak_allocated_bytes"] for r in items), default=0
                ),
                "peak_reserved_bytes": max(
                    (r["peak_reserved_bytes"] for r in items), default=0
                ),
                "wall_mean_ms": statistics.mean(r["update_wall_ms"] for r in measured)
                if measured
                else None,
                "status": "measured" if times else "inconclusive_after_warmup",
            }
        card.update(
            {
                "status": "finished",
                "step": state.step,
                "cursor": state.cursor,
                "rank_records": all_records,
                "peak_memory": all_memory,
                "summary": summary,
                "elapsed_seconds": time.perf_counter() - started,
                "checkpoint": str(latest)
                if latest
                else str(guard.path(args.resume))
                if args.resume
                else None,
            }
        )
        if args.compare_checkpoint:
            baseline = torch.load(
                guard.path(args.compare_checkpoint),
                map_location="cpu",
                weights_only=False,
            )
            candidate = torch.load(latest, map_location="cpu", weights_only=False)
            errors = {
                name: comparisons(baseline[name], candidate[name])
                for name in ("model", "optimizer", "ema", "scheduler", "step", "cursor")
            }
            card["resume_check"] = errors
            print("RESUME_CHECK " + json.dumps(errors), flush=True)
            if max(errors.values()) > 1e-6:
                guard.json(card_path, card)
                raise RuntimeError("Resume comparison exceeds 1e-6")
        guard.json(card_path, card)
        print(
            "SUMMARY "
            + json.dumps(
                {
                    "summary": summary,
                    "peak_memory": all_memory,
                    "elapsed_seconds": card["elapsed_seconds"],
                }
            ),
            flush=True,
        )
    if world > 1:
        dist.destroy_process_group()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--stage", choices=("ae", "denoiser"), required=True)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--backend", choices=("nccl", "gloo"), default="nccl")
    parser.add_argument("--resume")
    parser.add_argument(
        "--allowed-root",
        default=os.environ.get(
            "OMNIVERSO_ALLOWED_ROOT", os.environ.get("OMNIVERSO_ROOT")
        ),
    )
    parser.add_argument("--updates", type=int)
    parser.add_argument("--max-wall-seconds", type=int)
    parser.add_argument("--output-name")
    parser.add_argument("--ae-checkpoint")
    parser.add_argument("--pair-option", choices=("every_layer", "every_2", "none"))
    parser.add_argument("--checkpointing", choices=("on", "off"))
    parser.add_argument("--latent-cache", choices=("on", "off"))
    parser.add_argument("--ema-start", type=int)
    parser.add_argument("--compare-checkpoint")
    args = parser.parse_args()
    if not args.allowed_root:
        parser.error("--allowed-root or OMNIVERSO_ALLOWED_ROOT is required")
    if (
        args.device == "cpu"
        and args.backend == "nccl"
        and int(os.environ.get("WORLD_SIZE", 1)) > 1
    ):
        parser.error("CPU DDP requires --backend gloo")
    with open(args.config, encoding="utf-8") as handle:
        cfg = json.load(handle)
    for name in ("updates", "ae_checkpoint", "ema_start", "max_wall_seconds"):
        if getattr(args, name) is not None:
            cfg[name] = getattr(args, name)
    for name in ("pair_option", "checkpointing"):
        if getattr(args, name) is not None:
            cfg["model"][name] = (
                getattr(args, name)
                if name == "pair_option"
                else getattr(args, name) == "on"
            )
    if args.latent_cache is not None:
        cfg["latent_cache"] = args.latent_cache == "on"
    if cfg.get("updates") is None or cfg["updates"] < 1:
        parser.error(
            "Set a positive --updates value after the measured budget is available"
        )
    if not cfg["synthetic"] and not cfg.get("manifest"):
        parser.error("No shard manifest present: set manifest in the configuration")
    if cfg["checkpoint_every"] < 1:
        parser.error("checkpoint_every must be positive")
    if args.stage == "ae" and cfg["latent_cache"]:
        parser.error(
            "Latent caching is valid only for the frozen encoder in the denoiser stage"
        )
    if (
        cfg.get("updates_per_bucket")
        and cfg["updates"] > len(cfg["buckets"]) * cfg["updates_per_bucket"]
    ):
        parser.error("Requested updates exceed the per-bucket smoke schedule")
    try:
        run(cfg, args)
    except Exception as error:
        # Preserve a failure receipt without overwriting an earlier run card.
        try:
            guard = WriteGuard(args.allowed_root)
            rank = int(os.environ.get("RANK", "0"))
            guard.json(
                f"failures/{cfg['run_id']}-{time.time_ns()}-rank{rank}.json",
                {
                    "error": str(error),
                    "stage": args.stage,
                    "configuration": cfg,
                    "code_sha256": tree_hashes(),
                },
            )
        except (OSError, ValueError):
            pass
        raise


if __name__ == "__main__":
    main()
