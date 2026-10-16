"""Run a ChimeraX script under a lock, so that only one ChimeraX window renders at a time.

Usage from the repo root:
    py -3 -B manuscript/figures/web/struct/run_cx.py <script.py> [group ...]
Waits up to 25 minutes for the lock, runs ChimeraX with a 10 minute limit, prints the exit code and the script's error file if there is one.
A ChimeraX window opens briefly: the renderer needs it (--offscreen does not work on this machine).
"""
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = HERE / ".cx.lock"
EXE = r"C:/Program Files/ChimeraX 1.10.dev202504170618/bin/ChimeraX.exe"


def acquire(wait_s=1500):
    t0 = time.time()
    while True:
        try:
            LOCK.mkdir()
            return
        except FileExistsError:
            if time.time() - LOCK.stat().st_mtime > 900:  # stale lock of a crashed run
                try:
                    LOCK.rmdir()
                except OSError:
                    pass
                continue
            if time.time() - t0 > wait_s:
                sys.exit("could not get the ChimeraX lock")
            time.sleep(4)


def main(argv):
    script = Path(argv[0]).resolve()
    arg = " ".join([str(script).replace("\\", "/")] + argv[1:])
    acquire()
    try:
        proc = subprocess.Popen([EXE, "--nostatus", "--script", arg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            code = proc.wait(timeout=600)
        except subprocess.TimeoutExpired:
            proc.kill()
            code = "timeout"
    finally:
        try:
            LOCK.rmdir()
        except OSError:
            pass
    print("ChimeraX exit:", code)
    err = HERE / f"last_error_{script.stem}.txt"
    if err.exists():
        print(err.read_text(encoding="utf-8")[-1500:])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
