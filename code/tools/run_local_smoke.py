"""Run the reduced local smoke checks of the cycle-1 training code and keep their logs.

Usage: py -3 code/tools/run_local_smoke.py [--suffix nm] [--log PATH]

Runs, in this order, with the storage root and caches of `run_tests.environment()`:
  1. autoencoder stage on the local GPU (reduced configuration, 20 updates)
  2. denoiser stage on the local GPU on the checkpoint of step 1
  3. autoencoder stage on two local CPU ranks with gloo (`scripts/launch_pair.py`)
  4. denoiser stage on two local CPU ranks on the checkpoint of step 3
Each output name is `local-cuda-<suffix>` or `local-gloo-<suffix>`; an existing name is refused by
`train.py`, so choose a new suffix for a new run. The log records the command, the exit code and the
last lines of each run. Exit code 0 only if every run exits 0. Local limits: one hour in total.
"""

from __future__ import annotations

import datetime
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_tests import SMOKE_ROOT, TRAINING, environment  # noqa: E402


def main() -> int:
    """Run the four reduced smoke runs in order, write the log, return 1 if any run failed."""
    args = sys.argv[1:]
    suffix = args[args.index("--suffix") + 1] if "--suffix" in args else "nm"
    log = (
        Path(args[args.index("--log") + 1])
        if "--log" in args
        else TRAINING / "LOCAL-RUNS.txt"
    )
    env = environment()
    py = [sys.executable, "-B"]
    cfg = "configs/smoke_local.json"
    cuda, gloo = f"local-cuda-{suffix}", f"local-gloo-{suffix}"
    runs = [
        (
            "ae on GPU",
            py
            + [
                "train.py",
                "--config",
                cfg,
                "--stage",
                "ae",
                "--device",
                "cuda",
                "--output-name",
                cuda,
            ],
        ),
        (
            "denoiser on GPU",
            py
            + [
                "train.py",
                "--config",
                cfg,
                "--stage",
                "denoiser",
                "--device",
                "cuda",
                "--output-name",
                cuda,
                "--ae-checkpoint",
                f"runs/{cuda}/ae/checkpoint_00000020.pt",
            ],
        ),
        (
            "ae on two CPU ranks (gloo)",
            py
            + [
                "scripts/launch_pair.py",
                "--config",
                cfg,
                "--stage",
                "ae",
                "--device",
                "cpu",
                "--backend",
                "gloo",
                "--output-name",
                gloo,
                "--max-wall-seconds",
                "300",
            ],
        ),
        (
            "denoiser on two CPU ranks (gloo)",
            py
            + [
                "scripts/launch_pair.py",
                "--config",
                cfg,
                "--stage",
                "denoiser",
                "--device",
                "cpu",
                "--backend",
                "gloo",
                "--output-name",
                gloo,
                "--ae-checkpoint",
                f"runs/{gloo}/ae/checkpoint_00000020.pt",
                "--max-wall-seconds",
                "300",
            ],
        ),
    ]
    lines = [
        "Cycle 1 training code: local smoke runs (reduced configuration)",
        "Date (UTC): "
        + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        f"Storage root: {SMOKE_ROOT.as_posix()}",
        "",
    ]
    worst = 0
    for name, cmd in runs:
        start = time.time()
        proc = subprocess.run(
            cmd,
            cwd=TRAINING,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        seconds = round(time.time() - start)
        tail = (proc.stdout + proc.stderr).strip().splitlines()[-12:]
        lines += [
            f"=== {name}",
            "command: " + " ".join(cmd[2:]),
            *tail,
            f"exit code: {proc.returncode}    seconds: {seconds}",
            "",
        ]
        print(f"{name}: exit {proc.returncode} ({seconds} s)", flush=True)
        worst = max(worst, abs(proc.returncode))
        if proc.returncode:
            break
    log.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("log:", log)
    return 1 if worst else 0


if __name__ == "__main__":
    raise SystemExit(main())
