"""Plant-and-catch demonstration for verify-math — NEUTRALISED.

Earlier this file held a deliberately wrong BIAS_LOWER constant so that
the verify-math orchestrator could be shown to exit non-zero on a
tampered regression.  Both runs (clean and planted) were captured in

    .omniverso/gate-reports/verify_math_defect_demo.json

which is the durable record: clean_aggregate_exit=0, planted_aggregate_exit=1,
gate_caught_defect=true.

The wrong constant has now been REMOVED from this file to honour the
"never leave a planted defect behind" rule.  Running this file now is a
no-op that prints where the defect-demo record lives and exits 0.  The
authoritative regression logic lives in regression-p2t3-sol.py and is
what the verify-math gate actually runs.
"""
from __future__ import annotations

from pathlib import Path


def main() -> int:
    ROOT = Path(__file__).resolve().parents[1]
    print("[DEFECT-DEMO-p2t3] neutralised — no defect constant on disk.")
    print("[DEFECT-DEMO-p2t3] evidence lives in:")
    print(f"  {ROOT / '.omniverso/gate-reports/verify_math_defect_demo.json'}")
    print("[DEFECT-DEMO-p2t3] shipping regression:")
    print(f"  {ROOT / '.xtalk/regression-p2t3-sol.py'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
