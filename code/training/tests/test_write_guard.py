from test_support import guard, run_test
from pathlib import Path
from train import WriteGuard


def check():
    policy = guard()
    refused = 0
    for path in (
        Path.home() / "forbidden-training-output.bin",
        policy.root.parent / "outside.bin",
    ):
        try:
            policy.path(path)
        except ValueError:
            refused += 1
        else:
            raise AssertionError("Write guard accepted a forbidden path")
    # Storage roots other than the local smoke root and a directory under /mnt/fox2 are refused.
    for root in (Path.home() / "omniverso-root", Path("/tmp/omniverso-root")):
        try:
            WriteGuard(root)
        except ValueError:
            refused += 1
        else:
            raise AssertionError(
                "Write guard accepted a storage root outside the allowed mounts"
            )
    assert policy.path("tests/guard/output.bin").is_relative_to(policy.root)
    return {"refused_paths": refused, "accepted_paths": 1}


if __name__ == "__main__":
    run_test("A3", check)
