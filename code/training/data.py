"""One-shard reader, deterministic synthetic inputs, and update-index sampling."""

import hashlib
import io
import json
from pathlib import Path
import random

import numpy as np
import torch


FIELDS = {
    "atom37": np.dtype("float32"),
    "atom_mask": np.dtype("bool"),
    "aatype": np.dtype("int8"),
    "chain": np.dtype("int16"),
    "residx": np.dtype("int32"),
}


def seed_for(*parts):
    # Lock v1 section 4.2: the first 32 bits of SHA-256 over the identifiers.
    return int.from_bytes(
        hashlib.sha256(json.dumps(parts).encode()).digest()[:4], "big"
    )


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def synthetic_complex(seed, length, complex_id):
    generator = torch.Generator(device="cpu").manual_seed(seed)
    ca = torch.cumsum(
        0.7 * torch.randn(length, 3, generator=generator, dtype=torch.float32), 0
    )
    atoms = ca[:, None] + 0.15 * torch.randn(
        length, 37, 3, generator=generator, dtype=torch.float32
    )
    atom_mask = torch.rand(length, 37, generator=generator) > 0.08
    atom_mask[:, 1] = True
    atoms *= atom_mask[..., None]
    return {
        "atom37": atoms.numpy(),
        "atom_mask": atom_mask.numpy(),
        "aatype": torch.randint(
            0, 21, (length,), generator=generator, dtype=torch.int8
        ).numpy(),
        "chain": (torch.arange(length) >= length // 2).to(torch.int16).numpy(),
        "residx": torch.arange(length, dtype=torch.int32).numpy(),
        "complex_id": str(complex_id),
    }


def pack_shard(complexes):
    # No object arrays or pickle: offsets index concatenated residue arrays.
    result = {name: np.concatenate([c[name] for c in complexes]) for name in FIELDS}
    result["offsets"] = np.array(
        [0] + list(np.cumsum([len(c["aatype"]) for c in complexes])), dtype=np.int64
    )
    result["complex_id"] = np.array([c["complex_id"] for c in complexes], dtype=np.str_)
    buffer = io.BytesIO()
    np.savez(buffer, **result)
    return buffer.getvalue()


class ShardReader:
    def __init__(self, manifest):
        self.manifest = Path(manifest).resolve()
        with open(self.manifest, encoding="utf-8") as handle:
            doc = json.load(handle)
        if doc.get("schema") != 1 or not doc.get("shards"):
            raise ValueError("No shards present, or unsupported manifest schema")
        if doc.get("units", "angstrom") != "angstrom":
            raise ValueError("Shard coordinates must use Angstrom units")
        self.shards = doc["shards"]
        # Every shard stays resident, so random access never rereads a shard from disk.
        self.loaded = [self._read(i) for i in range(len(self.shards))]
        self.ids, self.lengths, self.locations = [], [], []
        for i, arrays in enumerate(self.loaded):
            offsets = arrays["offsets"]
            for j, identifier in enumerate(arrays["complex_id"]):
                self.ids.append(str(identifier))
                self.lengths.append(int(offsets[j + 1] - offsets[j]))
                self.locations.append((i, j))
        if len(set(self.ids)) != len(self.ids):
            raise ValueError("complex_id must be globally unique")

    def _read(self, index):
        record = self.shards[index]
        path = (self.manifest.parent / record["file"]).resolve()
        if not path.is_relative_to(self.manifest.parent) or not path.is_file():
            raise ValueError(f"No shard present under manifest directory: {path}")
        if sha256(path).lower() != record["sha256"].lower():
            raise ValueError(f"SHA-256 mismatch: {path}")
        # npz members are read into memory once; ShardReader keeps all shards resident.
        with np.load(path, allow_pickle=False, mmap_mode="r") as archive:
            arrays = {
                name: archive[name] for name in (*FIELDS, "offsets", "complex_id")
            }
        offsets, ids = arrays["offsets"], arrays["complex_id"]
        if (
            offsets.dtype != np.int64
            or offsets.ndim != 1
            or len(offsets) != len(ids) + 1
            or offsets[0] != 0
            or np.any(np.diff(offsets) <= 0)
        ):
            raise ValueError("Invalid shard offsets")
        n = int(offsets[-1])
        shapes = {
            "atom37": (n, 37, 3),
            "atom_mask": (n, 37),
            "aatype": (n,),
            "chain": (n,),
            "residx": (n,),
        }
        for name, dtype in FIELDS.items():
            if arrays[name].dtype != dtype or arrays[name].shape != shapes[name]:
                raise ValueError(f"Invalid dtype or shape for {name}")
        if (
            ids.ndim != 1
            or ids.dtype.kind != "U"
            or not np.isfinite(arrays["atom37"]).all()
            or np.any((arrays["aatype"] < 0) | (arrays["aatype"] > 20))
        ):
            raise ValueError("Invalid coordinates, categories, or complex_id")
        for start, end in zip(offsets[:-1], offsets[1:]):
            if not arrays["atom_mask"][start:end, 1].all():
                raise ValueError("Every residue needs a C-alpha atom at index 1")
            if (
                len(
                    set(
                        zip(
                            arrays["chain"][start:end].tolist(),
                            arrays["residx"][start:end].tolist(),
                        )
                    )
                )
                != end - start
            ):
                raise ValueError("(chain, residx) must identify a unique residue")
        return arrays

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, index):
        shard, member = self.locations[index]
        arrays = self.loaded[shard]
        start, end = arrays["offsets"][member : member + 2]
        return {
            **{name: arrays[name][start:end] for name in FIELDS},
            "complex_id": self.ids[index],
        }


def collate(complexes, length, device="cpu"):
    count = len(complexes)
    result = {
        "atom37": torch.zeros(count, length, 37, 3, dtype=torch.float32),
        "atom_mask": torch.zeros(count, length, 37, dtype=torch.bool),
        "aatype": torch.zeros(count, length, dtype=torch.long),
        "chain": torch.zeros(count, length, dtype=torch.long),
        "residx": torch.zeros(count, length, dtype=torch.long),
        "mask": torch.zeros(count, length, dtype=torch.bool),
    }
    for i, item in enumerate(complexes):
        n = len(item["aatype"])
        if not 0 < n <= length:
            raise ValueError("Complex length outside selected bucket")
        for name in FIELDS:
            result[name][i, :n] = torch.as_tensor(item[name].copy())
        result["mask"][i, :n] = True
    return {
        **{name: value.to(device) for name, value in result.items()},
        "complex_id": [c["complex_id"] for c in complexes],
        "residue_keys": [
            list(zip(c["chain"].tolist(), c["residx"].tolist())) for c in complexes
        ],
    }


class BucketSampler:
    def __init__(self, run_id, buckets, reader, global_batch=48):
        self.run_id, self.buckets, self.global_batch = run_id, buckets, global_batch
        lower = 0
        self.members = []
        for bucket in buckets:
            upper = bucket["length"]
            indices = [
                i for i, length in enumerate(reader.lengths) if lower < length <= upper
            ]
            if not indices:
                raise ValueError(f"Empty length bucket ({lower}, {upper}]")
            self.members.append(indices)
            lower = upper

    def draw(self, update_index, rank, world_size, forced_bucket=None):
        rng = random.Random(seed_for(self.run_id, update_index))
        bucket_index = (
            rng.randrange(len(self.buckets))
            if forced_bucket is None
            else int(forced_bucket)
        )
        bucket = self.buckets[bucket_index]
        microbatch = bucket["microbatch"]
        if self.global_batch % (world_size * microbatch):
            raise ValueError("Global batch must divide world size times microbatch")
        accumulation = self.global_batch // (world_size * microbatch)
        indices = rng.choices(self.members[bucket_index], k=self.global_batch)
        local = [
            indices[
                (step * world_size + rank) * microbatch : (step * world_size + rank + 1)
                * microbatch
            ]
            for step in range(accumulation)
        ]
        return bucket_index, bucket, local
