#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Notification-layer self-test.

Run this ON THE HOST to verify actual delivery. The sandbox cannot reach
api.telegram.org and will always show it as unreachable.

Modes
─────
    selftest.py --dry-run
        Build a synthetic event of each type and print what each adapter
        would send. Does not touch the network. Safe everywhere.

    selftest.py --live
        Send one real message via every configured adapter. Requires
        TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID for the Telegram adapter.
        Prints an outcome table.

    selftest.py --drain
        Attempt to drain the Telegram outbox.

    selftest.py --bus-only
        Publish one event to the bus and confirm it round-trips. Uses no
        adapters. Runs everywhere, including the sandbox.

Exit codes
──────────
    0 — every requested check passed
    1 — one or more checks failed
    2 — usage or unexpected error
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve()
sys.path.insert(0, str(_HERE.parent.parent.parent))

from tooling.notify.events import build_event, EVENT_TYPES, format_message
from tooling.notify.bus import Bus, BUS_PATH
from tooling.notify.adapters.console import ConsoleAdapter
from tooling.notify.adapters.telegram import TelegramAdapter


def _synth_event(event_type: str) -> dict:
    return build_event(
        event_type=event_type,
        phase="phase-0",
        section="tooling/notify",
        severity="info",
        summary=f"selftest event: {event_type}",
        detail=("This is a scheduled Omniverso notification-layer selftest. "
                "If you see this message, the notifier is reachable."),
        evidence_ref="tooling/notify/selftest.py",
    )


def _print_dryrun() -> int:
    print("=== dry-run: message text that each adapter would send ===")
    for et in EVENT_TYPES:
        ev = _synth_event(et)
        print(f"\n--- {et} ---")
        print(format_message(ev))
    return 0


def _bus_roundtrip() -> int:
    bus = Bus()
    n_before = bus.count()
    ev = _synth_event("gate_pass")
    bus.publish(ev)
    n_after = bus.count()
    tail = bus.read_all()[-1]
    ok = (n_after == n_before + 1
          and tail["event_type"] == "gate_pass"
          and tail["summary"] == ev["summary"])
    print(json.dumps({
        "bus_path": str(BUS_PATH),
        "count_before": n_before,
        "count_after":  n_after,
        "tail_matches": ok,
    }, ensure_ascii=False, sort_keys=True))
    return 0 if ok else 1


def _live() -> int:
    ev = _synth_event("run_complete")
    results = []
    for adapter in (ConsoleAdapter(), TelegramAdapter()):
        res = adapter.deliver(ev)
        res["adapter"] = adapter.name
        results.append(res)
    Bus().publish(ev)
    print(json.dumps({"event": ev, "adapters": results},
                     ensure_ascii=False, sort_keys=True, indent=2))
    ok = all(r["delivered"] for r in results if r["adapter"] == "console")
    return 0 if ok else 1


def _drain() -> int:
    adapter = TelegramAdapter()
    if not adapter.token or not adapter.chat_id:
        print(json.dumps({"error": "TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID missing"}))
        return 2
    summary = adapter.drain_outbox()
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0 if summary["still_queued"] == 0 else 1


def _cli(argv=None) -> int:
    p = argparse.ArgumentParser()
    grp = p.add_mutually_exclusive_group(required=True)
    grp.add_argument("--dry-run", action="store_true")
    grp.add_argument("--live",    action="store_true")
    grp.add_argument("--drain",   action="store_true")
    grp.add_argument("--bus-only", action="store_true")
    args = p.parse_args(argv)
    if args.dry_run:  return _print_dryrun()
    if args.live:     return _live()
    if args.drain:    return _drain()
    if args.bus_only: return _bus_roundtrip()
    return 2


if __name__ == "__main__":
    sys.exit(_cli())
