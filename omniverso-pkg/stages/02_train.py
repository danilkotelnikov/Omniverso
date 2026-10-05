#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage 02 — train the base model.

Design constraints, enforced in code below:

  1. `--dry-run` prints the memory arithmetic for 2xA100-40GB and
     REFUSES to start if the config would exceed the budget. Nothing on
     THIS sandbox has a GPU, so no torch backend is exercised here —
     the dry-run is stdlib-only on purpose.

  2. Resumes cleanly from a checkpoint after a kill. The checkpoint
     writer is atomic (tempfile + os.replace), the step counter and the
     loss log are the same object, and re-invoking without --restart
     resumes at the last checkpoint's step + 1.

  3. Two backends:
       - "toy":   stdlib linear regression on random data. Used to prove
                  the RESUME path on this sandbox. No torch.
       - "torch": the real training loop. Imported lazily; if torch is
                  not installed the stage refuses at start with a clear
                  message rather than crashing later.

  4. No third-party imports at module load. `numpy`/`torch` are imported
     lazily inside the backend that needs them.

Every GPU number this stage prints is an ARITHMETIC MODEL. Any claim
about what a real A100 will do belongs in `pkg-train-mem-001` as
`unmeasurable_here` in the harness ledger.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import signal
import sys
import time
from pathlib import Path

# Make lib importable when the script is run as `python3 stages/02_train.py`.
_PKG_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PKG_ROOT))

from lib import config as cfg_mod  # noqa: E402
from lib import status as status_mod  # noqa: E402
from lib import memory as mem_mod  # noqa: E402


# --------------------------------------------------------------------------- #
# Checkpoint I/O
# --------------------------------------------------------------------------- #


def _atomic_write_json(path: Path, obj: dict) -> None:
    """Same atomic pattern as lib.status.write, kept local for a checkpoint."""
    path.parent.mkdir(parents=True, exist_ok=True)
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".ckpt-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, sort_keys=True)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _load_latest_ckpt(ckpt_dir: Path) -> dict | None:
    latest = ckpt_dir / "latest.json"
    if not latest.exists():
        return None
    try:
        with open(latest, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None


# --------------------------------------------------------------------------- #
# Toy backend — stdlib regression that proves the RESUME path.
# --------------------------------------------------------------------------- #


class ToyModel:
    """Stdlib 1-D linear regression with SGD, deterministic given seed.

    `state()` and `load_state()` are the only two methods a checkpointer
    needs. The loss decreases monotonically (in expectation), which
    makes the "loss curve joins after resume" gate cheap to check.
    """

    def __init__(self, seed: int, dim: int = 32) -> None:
        self.dim = dim
        self.rng = random.Random(seed)
        # Weights initialised near zero; target scale kept small so the
        # LR the config carries (3e-4 for pretrain, 3e-5 for finetune)
        # is stable on the toy — the toy is here to prove RESUME, not
        # to exercise learning-rate tuning.
        self.w = [self.rng.uniform(-0.01, 0.01) for _ in range(dim)]
        self.b = 0.0
        self.w_star = [self.rng.uniform(-0.1, 0.1) for _ in range(dim)]
        self.b_star = 0.025

    def state(self) -> dict:
        return {
            "w": list(self.w),
            "b": self.b,
            "w_star": list(self.w_star),
            "b_star": self.b_star,
            "dim": self.dim,
        }

    def load_state(self, s: dict) -> None:
        self.w = list(s["w"])
        self.b = float(s["b"])
        self.w_star = list(s["w_star"])
        self.b_star = float(s["b_star"])
        self.dim = int(s["dim"])

    def step(self, lr: float, batch: int, data_rng: random.Random) -> float:
        # One SGD step; mean-squared error on random batch drawn from
        # linear-with-noise generator.
        total = 0.0
        grad_w = [0.0] * self.dim
        grad_b = 0.0
        for _ in range(batch):
            x = [data_rng.gauss(0, 1) for _ in range(self.dim)]
            y = self.b_star + sum(a * b for a, b in zip(self.w_star, x))
            y += data_rng.gauss(0, 0.05)
            pred = self.b + sum(a * b for a, b in zip(self.w, x))
            err = pred - y
            total += err * err
            for i, xi in enumerate(x):
                grad_w[i] += err * xi
            grad_b += err
        # Average and step
        for i in range(self.dim):
            self.w[i] -= lr * grad_w[i] / batch
        self.b -= lr * grad_b / batch
        return total / batch


def _seeded_data_rng(seed: int, step: int) -> random.Random:
    """Per-step data RNG derived deterministically from (seed, step).

    This is the load-bearing property behind "the loss curve joins after
    resume": step k always sees the same batch whether we reached it in
    one go or after a kill+resume.
    """
    return random.Random((seed * 2654435761) ^ (step * 40503))


# --------------------------------------------------------------------------- #
# Dry run — memory arithmetic + refusal
# --------------------------------------------------------------------------- #


def _param_count_from_shape(hidden: int, layers: int, vocab: int, seq: int) -> int:
    """Standard decoder-only transformer param count.

    embed = 2 * vocab * hidden          # tied in/out embed counted twice for clarity
    block = 12 * hidden^2               # attn (4) + mlp (8) with GLU-free MLP
    total = embed + layers * block
    """
    embed = 2 * vocab * hidden
    block = 12 * hidden * hidden
    return embed + layers * block


def dry_run(cfg: dict, *, log=print) -> int:
    """Return exit code. 0 = fits, 1 = refused."""
    m = cfg["model"]
    hw = cfg["hardware"]
    tr = cfg["train"]
    computed_params = _param_count_from_shape(
        m["hidden_dim"], m["layers"], m["vocab"], m["seq_len"]
    )
    declared_params = int(m.get("approx_param_count", computed_params))
    breakdown = mem_mod.estimate_amp_adam(
        params=computed_params,
        hidden_dim=m["hidden_dim"],
        seq_len=m["seq_len"],
        layers=m["layers"],
        micro_batch_per_device=tr["micro_batch_per_device"],
        grad_checkpoint=True,
    )
    fits, reason = mem_mod.budget_check(
        breakdown,
        per_device_gib=hw["per_device_memory_gib"],
        safety_margin_gib=hw["safety_margin_gib"],
    )
    payload = {
        "params_from_shape": computed_params,
        "params_declared": declared_params,
        "params_ratio_declared_over_shape": round(declared_params / max(computed_params, 1), 3),
        "per_device_breakdown_GiB": breakdown.as_dict(),
        "budget_GiB": hw["per_device_memory_gib"],
        "safety_margin_GiB": hw["safety_margin_gib"],
        "n_devices": hw["n_devices"],
        "fits": bool(fits),
        "reason": reason,
    }
    log(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if fits else 1


# --------------------------------------------------------------------------- #
# Train loop with resume
# --------------------------------------------------------------------------- #


class _KillableRun:
    """Cooperative-shutdown handler.

    SIGTERM/SIGINT set a flag the loop checks each step. The loop then
    writes a final checkpoint at the CURRENT step and exits 130. That
    is the "clean shutdown" path — a SIGKILL bypasses it, and the
    resume test in run.sh exercises SIGKILL specifically because the
    weaker path was too easy.
    """

    def __init__(self) -> None:
        self.stop = False
        signal.signal(signal.SIGTERM, self._handler)
        signal.signal(signal.SIGINT, self._handler)

    def _handler(self, signum, frame):  # noqa: ARG002
        self.stop = True


def _write_loss(loss_log: Path, step: int, loss: float) -> None:
    loss_log.parent.mkdir(parents=True, exist_ok=True)
    with open(loss_log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"step": step, "loss": loss}) + "\n")


def _truncate_loss_log_to(loss_log: Path, step: int) -> None:
    """Rewrite the loss log keeping only entries with step<=arg.

    This is an OVERWRITE, not a delete: the file exists with fewer
    entries after. It runs on resume so the loss log stays consistent
    with the checkpoint step — if the process was killed after emitting
    loss for step 23 but before checkpointing, resume from step 20 will
    re-emit 21..23 and the log would otherwise carry both copies.
    """
    if not loss_log.exists():
        return
    kept: list[str] = []
    with open(loss_log, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if int(entry.get("step", 0)) <= step:
                kept.append(line)
    # Atomic overwrite via tempfile + replace, same pattern as ckpt.
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=str(loss_log.parent), prefix=".loss-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        for line in kept:
            fh.write(line + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, loss_log)


def train_toy(
    cfg: dict,
    out_root: Path,
    status_dir: Path,
    stage_name: str,
    *,
    fresh: bool = False,
    slow_every_ms: int = 0,
) -> int:
    """Toy CPU training loop with the full resume machinery.

    `slow_every_ms` sleeps between steps to make SIGKILL timing reliable
    in the resume test. Real training does not use this.
    """
    tr = cfg["train"]
    ck = cfg["checkpoint"]
    total_steps = int(tr.get("toy_total_steps", tr["total_steps"]))
    lr = float(cfg["optimizer"]["lr"])
    seed = int(tr["seed"])

    ckpt_dir = out_root / ck["dir"]
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    loss_log = out_root / "logs" / f"{stage_name}_loss.jsonl"

    model = ToyModel(seed=seed)
    resumed_from = None
    start_step = 0

    if fresh:
        # Fresh run clears the loss log so we don't append onto a prior
        # run's entries. This is an OVERWRITE with empty content; the
        # file exists after with zero bytes, no unlink is involved.
        if loss_log.exists():
            loss_log.parent.mkdir(parents=True, exist_ok=True)
            with open(loss_log, "w", encoding="utf-8") as fh:
                fh.truncate(0)
    else:
        ck_prev = _load_latest_ckpt(ckpt_dir)
        if ck_prev is not None:
            model.load_state(ck_prev["model"])
            start_step = int(ck_prev["step"])
            resumed_from = {"path": str(ckpt_dir / "latest.json"), "step": start_step}
            # Trim any loss entries past the checkpoint step so a
            # SIGKILL between "loss written" and "checkpoint written"
            # doesn't leave a duplicated tail in the log.
            _truncate_loss_log_to(loss_log, start_step)

    started_at = status_mod.utc_now()
    status_mod.write(
        status_dir=status_dir, stage=stage_name,
        state="running", step=start_step, total_steps=total_steps,
        checkpoint={"path": str(ckpt_dir / "latest.json"), "step": start_step} if start_step else None,
        resumed_from=resumed_from,
        started_at=started_at,
        extra={"backend": "toy", "lr": lr, "seed": seed},
    )

    killable = _KillableRun()
    every = int(ck["every_n_steps"])
    for step in range(start_step + 1, total_steps + 1):
        data_rng = _seeded_data_rng(seed, step)
        loss = model.step(lr=lr, batch=8, data_rng=data_rng)
        _write_loss(loss_log, step, loss)
        if slow_every_ms:
            time.sleep(slow_every_ms / 1000.0)
        if step % every == 0 or step == total_steps or killable.stop:
            obj = {
                "step": step,
                "model": model.state(),
                "written_at": status_mod.utc_now(),
                "config": {"seed": seed, "lr": lr, "backend": "toy"},
            }
            _atomic_write_json(ckpt_dir / "latest.json", obj)
            status_mod.write(
                status_dir=status_dir, stage=stage_name,
                state="checkpoint" if step < total_steps else "done",
                step=step, total_steps=total_steps,
                checkpoint={"path": str(ckpt_dir / "latest.json"), "step": step},
                resumed_from=resumed_from,
                started_at=started_at,
                extra={"backend": "toy", "last_loss": loss},
            )
        if killable.stop:
            return 130
    return 0


# --------------------------------------------------------------------------- #
# Torch backend — a thin wrapper that refuses gracefully if torch is absent.
# --------------------------------------------------------------------------- #


def train_torch(cfg: dict, out_root: Path, status_dir: Path, stage_name: str) -> int:
    """Real training loop. Imports torch lazily; refuses if unavailable.

    The full loop, DDP setup, and grad-accumulation schedule are what
    would be filled in on the target Xeon. This host has no GPU and
    doesn't ship torch by default, so the refusal is the only path that
    fires here.
    """
    try:
        import torch  # noqa: F401
    except ImportError as e:
        status_mod.write(
            status_dir=status_dir, stage=stage_name,
            state="failed", step=0, total_steps=int(cfg["train"]["total_steps"]),
            error=f"torch backend requested but torch is not installed: {e}",
            extra={"backend": "torch"},
        )
        print(f"REFUSED: torch backend requested but torch is not installed ({e})",
              file=sys.stderr)
        return 2
    # If we ever get here on a host with torch, the full DDP loop goes
    # in this block. Kept as a documented shell for now — the target
    # Xeon closes the gap.
    status_mod.write(
        status_dir=status_dir, stage=stage_name,
        state="failed", step=0, total_steps=int(cfg["train"]["total_steps"]),
        error="torch backend loop is not implemented in this drop; run backend.name=toy",
        extra={"backend": "torch"},
    )
    print("REFUSED: torch backend loop is not implemented in this drop.",
          file=sys.stderr)
    return 2


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #


def _parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", default=str(_PKG_ROOT / "config" / "train.yaml"))
    p.add_argument("--out-root", default=str(_PKG_ROOT))
    p.add_argument("--status-dir", default=str(_PKG_ROOT / "status"))
    p.add_argument("--stage-name", default="train",
                   help="'train' or 'finetune'. Reads init.from when finetune.")
    p.add_argument("--dry-run", action="store_true",
                   help="Compute the memory arithmetic and refuse-or-permit; do not train.")
    p.add_argument("--fresh", action="store_true",
                   help="Ignore any existing checkpoint and start from step 0.")
    p.add_argument("--slow-every-ms", type=int, default=0,
                   help="Toy-backend only: sleep this many ms after every step. "
                        "Used by the resume test to make SIGKILL timing reliable.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv if argv is not None else sys.argv[1:])
    cfg = cfg_mod.load(args.config)
    out_root = Path(args.out_root)
    status_dir = Path(args.status_dir)

    if args.dry_run:
        return dry_run(cfg)

    # Fine-tune wiring: load init.from checkpoint into the ckpt dir the
    # loop reads BEFORE the loop starts. If strict and missing, refuse.
    if args.stage_name == "finetune":
        init = cfg.get("init", {})
        src = out_root / init.get("from", "")
        dst_dir = out_root / cfg["checkpoint"]["dir"]
        dst = dst_dir / "latest.json"
        if init.get("strict", True) and not src.exists():
            status_mod.write(
                status_dir=status_dir, stage=args.stage_name,
                state="failed", step=0, total_steps=int(cfg["train"]["total_steps"]),
                error=f"finetune requires init.from={src} but it does not exist",
                extra={"init_from": str(src)},
            )
            print(f"REFUSED: finetune needs {src}", file=sys.stderr)
            return 2
        if src.exists() and not dst.exists():
            dst_dir.mkdir(parents=True, exist_ok=True)
            with open(src, "r", encoding="utf-8") as fh:
                base = json.load(fh)
            # Seed the finetune ckpt with the train ckpt's weights but
            # reset the step counter to 0. The finetune stage is a new
            # loop; only the WEIGHTS come across.
            seeded = {"step": 0, "model": base["model"],
                      "written_at": status_mod.utc_now(),
                      "config": {"seeded_from": str(src)}}
            _atomic_write_json(dst, seeded)

    backend = cfg["backend"]["name"]
    if backend == "toy":
        return train_toy(cfg, out_root, status_dir, args.stage_name,
                         fresh=args.fresh, slow_every_ms=args.slow_every_ms)
    if backend == "torch":
        return train_torch(cfg, out_root, status_dir, args.stage_name)
    print(f"unknown backend: {backend}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
