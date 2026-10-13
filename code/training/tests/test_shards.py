from test_support import guard, run_test
from data import BucketSampler, ShardReader, pack_shard, sha256, synthetic_complex


def check():
    policy = guard()
    directory = policy.mkdir("tests/shards")
    items = [synthetic_complex(4, 5, "short"), synthetic_complex(5, 9, "long")]
    path = policy.atomic(
        directory / "shard.npz", lambda handle: handle.write(pack_shard(items))
    )
    manifest = policy.json(
        directory / "manifest.json",
        {"schema": 1, "shards": [{"file": path.name, "sha256": sha256(path)}]},
    )
    reader = ShardReader(manifest)
    assert reader.lengths == [5, 9]
    sampler = BucketSampler(
        "resume-cursor",
        [{"length": 6, "microbatch": 1}, {"length": 10, "microbatch": 1}],
        reader,
        4,
    )
    draws = [sampler.draw(i, 0, 2) for i in range(8)]
    assert draws[3:] == [sampler.draw(i, 0, 2) for i in range(3, 8)]
    assert all(sampler.draw(i, 0, 2)[0] == sampler.draw(i, 1, 2)[0] for i in range(8))
    policy.atomic(path, lambda handle: handle.write(b"bad shard"))
    try:
        ShardReader(manifest)
    except ValueError as error:
        assert "SHA-256 mismatch" in str(error)
    else:
        raise AssertionError("Corrupted shard was accepted")
    return {
        "complexes": 2,
        "draws": 8,
        "resume_draws_equal": 5,
        "corrupt_shards_refused": 1,
    }


if __name__ == "__main__":
    run_test("shards", check)
