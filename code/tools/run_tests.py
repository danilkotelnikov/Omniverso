"""Run the tests of one part of `code/` and write its dated log.

Usage: py -3 code/tools/run_tests.py [--suite training|data|numerics|tools] [--only NAME ...] [--log PATH]

Suites and their default logs:
    training  every `training/tests/test_*.py`, run as `py -3 -B <file>`     -> training/TEST-LOG.txt
    data      every `data/tests/test_*.py`, run with pytest, one file at a time -> data/TEST-LOG.txt
    tools     `tools/test_tools.py`, run with pytest                         -> tools/TEST-LOG.txt
    numerics  the five `numerics/regression-*.py` scripts and, when the repository's `tooling/`
              is present, `check_numerics.py --quick` and `check_numerics.py` -> numerics/RUN-LOG.txt
              (the long `verify-p*.py` scripts are never run here)
The default suite is `training`. `--only` keeps the jobs whose label contains one of the given names.

Sets the storage root and the cache and temporary variables under the local smoke root (the only
home-adjacent root the training write guard accepts, see code/training/SPECIFICATION.md), so no test
writes to the home directory. The log records the date, the versions, and for each job the PASS or
FAIL lines (or the pytest summary), the exit code and the seconds. Exit code 0 only if every job
exits 0. Nothing is written outside the smoke root except the log file.
"""

from __future__ import annotations

import datetime
import os
import re
import subprocess
import sys
import time
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
REPO = CODE.parent
TRAINING, DATA, NUMERICS, TOOLS = (
    CODE / name for name in ("training", "data", "numerics", "tools")
)
SMOKE_ROOT = (TRAINING.parents[2] / "scratch" / "smoke-local").resolve()
PYTEST = ["-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider"]
KEEP = re.compile(
    r"^(PASS|FAIL|Traceback|AssertionError|ValueError|SKIPPED)|Error|\d+ (passed|failed|skipped|error)"
)
THIRD_PARTY = {
    "data": [("pytest", "pytest"), ("Biopython", "Bio"), ("PyYAML", "yaml")],
    "tools": [("pytest", "pytest")],
    "numerics": [("NumPy", "numpy"), ("SciPy", "scipy"), ("pandas", "pandas")],
}


def environment() -> dict[str, str]:
    """Process environment with the storage root and every cache and temporary path under the smoke root."""
    env = dict(os.environ)
    env["OMNIVERSO_ALLOWED_ROOT"] = str(SMOKE_ROOT)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    for name in (
        "TORCHINDUCTOR_CACHE_DIR",
        "TRITON_CACHE_DIR",
        "CUDA_CACHE_PATH",
        "TORCH_HOME",
        "XDG_CACHE_HOME",
        "HF_HOME",
        "PIP_CACHE_DIR",
        "APPTAINER_CACHEDIR",
        "SINGULARITY_CACHEDIR",
        "PYTHONPYCACHEPREFIX",
    ):
        path = SMOKE_ROOT / "cache" / name.lower()
        path.mkdir(parents=True, exist_ok=True)
        env[name] = str(path)
    (SMOKE_ROOT / "tmp").mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TMP", "TEMP", "APPTAINER_TMPDIR"):
        env[name] = str(SMOKE_ROOT / "tmp")
    return env


def versions(suite: str) -> str:
    """Version lines for the log header: the training stack, or the named third-party modules."""
    if suite == "training":
        code = (
            "import sys, torch, numpy; print('Python:', sys.version.split()[0]); print('PyTorch:', torch.__version__);"
            " print('NumPy:', numpy.__version__); print('CUDA available:', torch.cuda.is_available())"
        )
    else:
        lines = ["import sys, importlib", "print('Python:', sys.version.split()[0])"]
        for label, module in THIRD_PARTY[suite]:
            lines += [
                "try:",
                f"    print('{label}:', importlib.import_module('{module}').__version__)",
                "except ImportError:",
                f"    print('{label}: not installed')",
            ]
        code = "\n".join(lines)
    return subprocess.run(
        [sys.executable, "-B", "-c", code], capture_output=True, text=True
    ).stdout


def plan(suite: str) -> tuple[Path, list[tuple[str, list[str]]], Path, str]:
    """Return (working directory, [(label, argv)], default log path, log title) for a suite."""
    py = [sys.executable, "-B"]
    if suite == "training":
        files = sorted((TRAINING / "tests").glob("test_*.py"))
        return (
            TRAINING,
            [(f"tests/{p.name}", py + [str(p)]) for p in files],
            TRAINING / "TEST-LOG.txt",
            "Cycle 1 training code: CPU test log",
        )
    if suite == "data":
        files = sorted((DATA / "tests").glob("test_*.py"))
        return (
            DATA,
            [(f"tests/{p.name}", py + PYTEST + [str(p)]) for p in files],
            DATA / "TEST-LOG.txt",
            "Data package: test log",
        )
    if suite == "tools":
        return (
            TOOLS,
            [("test_tools.py", py + PYTEST + [str(TOOLS / "test_tools.py")])],
            TOOLS / "TEST-LOG.txt",
            "Tools: test log",
        )
    jobs = [(p.name, py + [str(p)]) for p in sorted(NUMERICS.glob("regression-*.py"))]
    gate = REPO / "tooling" / "verify_numerics" / "check_numerics.py"
    if gate.is_file():
        jobs += [
            (
                "tooling/verify_numerics/check_numerics.py --quick",
                py + [str(gate), "--quick"],
            ),
            ("tooling/verify_numerics/check_numerics.py", py + [str(gate)]),
        ]
    return (
        NUMERICS,
        jobs,
        NUMERICS / "RUN-LOG.txt",
        "Numerical checks: regression scripts and fast gate",
    )


def main() -> int:
    """Run the chosen suite job by job, print one line per job and write the log."""
    args = sys.argv[1:]
    suite, only, log = "training", [], None
    while args:
        a = args.pop(0)
        if a == "--suite":
            suite = args.pop(0)
        elif a == "--only":
            while args and not args[0].startswith("--"):
                only.append(args.pop(0))
        elif a == "--log":
            log = Path(args.pop(0))
        else:
            sys.stderr.write(f"unknown argument {a!r}\n")
            return 2
    if suite not in ("training", "data", "tools", "numerics"):
        sys.stderr.write(f"unknown suite {suite!r}\n")
        return 2
    cwd, jobs, default_log, title = plan(suite)
    jobs = [
        (label, argv)
        for label, argv in jobs
        if not only or any(name in label for name in only)
    ]
    log = log or default_log
    env = environment()
    lines = [
        title,
        "Date (UTC): "
        + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        f"Directory: {cwd.as_posix()}",
        f"Storage root (OMNIVERSO_ALLOWED_ROOT): {SMOKE_ROOT.as_posix()}",
        versions(suite).rstrip(),
        {
            "training": "Command per file: py -3 -B tests/<file>",
            "numerics": "Command per job: py -3 -B <file>",
        }.get(
            suite,
            "Command per file: py -3 -B -m pytest -q -rs -p no:cacheprovider <file>",
        ),
        "",
    ]
    worst = 0
    for label, argv in jobs:
        start = time.time()
        proc = subprocess.run(
            argv,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        seconds = round(time.time() - start)
        output = [ln for ln in (proc.stdout + proc.stderr).splitlines() if ln.strip()]
        keep = (
            output[-14:]
            if suite == "numerics"
            else [ln for ln in output if KEEP.search(ln)]
        )
        lines += (
            [f"=== {label}"]
            + (keep or ["(no PASS or FAIL line)"])
            + [f"exit code: {proc.returncode}    seconds: {seconds}", ""]
        )
        print(f"{label}: exit {proc.returncode} ({seconds} s)", flush=True)
        worst = max(worst, abs(proc.returncode))
    log.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("log:", log)
    return 1 if worst else 0


if __name__ == "__main__":
    raise SystemExit(main())
