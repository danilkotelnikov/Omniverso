#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-call entry point for the notification layer.

Usage from Python:

    from tooling.notify.notify import emit
    emit(event_type="gate_pass", phase="phase-0", section="tooling/notify",
         severity="info", summary="bus + console verified in-sandbox")

Usage from the shell (hooks call this):

    tooling/notify/notify.sh --type gate_pass --phase phase-0 \
        --section tooling/notify --severity info \
        --summary "bus + console verified in-sandbox"

Emit does two things and never more:
  1. writes the event to the append-only bus,
  2. dispatches it to every configured adapter.

An adapter failure never blocks the bus write. The bus is the source of
truth; adapters are optional deliveries.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Iterable

_HERE = Path(__file__).resolve()
sys.path.insert(0, str(_HERE.parent.parent.parent))  # repo root on sys.path

from tooling.notify.events import build_event
from tooling.notify.bus import Bus
from tooling.notify.adapters.console import ConsoleAdapter
from tooling.notify.adapters.telegram import TelegramAdapter


def _default_adapters() -> list:
    """Console always. Telegram only when both env vars are set."""
    out: list = [ConsoleAdapter()]
    if os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"):
        out.append(TelegramAdapter())
    return out


def emit(event_type: str,
         phase: str,
         section: str,
         severity: str,
         summary: str,
         detail: str = "",
         evidence_ref="",
         adapters: Iterable | None = None,
         bus: Bus | None = None,
         dry_run: bool = False) -> dict:
    event = build_event(
        event_type=event_type, phase=phase, section=section,
        severity=severity, summary=summary, detail=detail,
        evidence_ref=evidence_ref,
    )
    bus = bus or Bus()
    adapters = list(adapters) if adapters is not None else _default_adapters()
    results = []
    if dry_run:
        return {"event": event, "bus_written": False, "adapters": [
            {"name": getattr(a, "name", type(a).__name__), "delivered": False,
             "detail": "dry-run"} for a in adapters
        ]}
    bus.publish(event)
    for a in adapters:
        try:
            res = a.deliver(event)
        except Exception as e:
            res = {"delivered": False, "detail": "adapter-crashed",
                   "error": f"{type(e).__name__}: {e}", "attempts": 1, "latency_ms": 0}
        res["name"] = getattr(a, "name", type(a).__name__)
        results.append(res)
    return {"event": event, "bus_written": True, "adapters": results}


def _cli(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--type", dest="event_type", required=True)
    p.add_argument("--phase", required=True)
    p.add_argument("--section", required=True)
    p.add_argument("--severity", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--detail", default="")
    p.add_argument("--evidence", default="")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-telegram", action="store_true",
                   help="disable telegram even if env vars are set")
    args = p.parse_args(argv)

    adapters: list = [ConsoleAdapter()]
    if (not args.no_telegram) and os.environ.get("TELEGRAM_BOT_TOKEN") \
            and os.environ.get("TELEGRAM_CHAT_ID"):
        adapters.append(TelegramAdapter())

    try:
        result = emit(
            event_type=args.event_type,
            phase=args.phase,
            section=args.section,
            severity=args.severity,
            summary=args.summary,
            detail=args.detail,
            evidence_ref=args.evidence,
            adapters=adapters,
            dry_run=args.dry_run,
        )
    except Exception as e:
        print(f"notify: {e}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
