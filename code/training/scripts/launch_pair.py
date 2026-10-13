"""Start two training ranks on this machine with an env:// rendezvous.

torch.distributed.run fails on the Windows wheel used for local checks (no libuv).
The node uses torchrun instead. Arguments after this script go to train.py.
Run it from any directory: the script changes to code/training first.
"""

import os
from pathlib import Path
import socket
import subprocess
import sys

TRAINING = Path(__file__).resolve().parents[1]


def main():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    base = dict(
        os.environ, MASTER_ADDR="127.0.0.1", MASTER_PORT=str(port), WORLD_SIZE="2"
    )
    if os.name == "nt":
        base["USE_LIBUV"] = "0"
    children = [
        subprocess.Popen(
            [sys.executable, "train.py", *sys.argv[1:]],
            cwd=TRAINING,
            env={**base, "RANK": str(rank), "LOCAL_RANK": str(rank)},
        )
        for rank in range(2)
    ]
    codes = [child.wait() for child in children]
    print("LAUNCH_PAIR returncodes", codes, flush=True)
    raise SystemExit(max(codes))


if __name__ == "__main__":
    main()
