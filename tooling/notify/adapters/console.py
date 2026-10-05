#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Console adapter — prints the formatted event to stderr.

Used for local runs and as the always-on backup adapter when Telegram
credentials are absent.
"""

from __future__ import annotations

import sys
import time
from typing import TextIO

from tooling.notify.events import format_message


class ConsoleAdapter:
    name = "console"

    def __init__(self, stream: TextIO | None = None):
        self.stream = stream if stream is not None else sys.stderr

    def deliver(self, event: dict) -> dict:
        t0 = time.monotonic()
        try:
            self.stream.write(format_message(event) + "\n")
            self.stream.flush()
        except Exception as exc:
            return {
                "delivered": False,
                "detail":    "console-write-failed",
                "latency_ms": 0,
                "attempts":  1,
                "error":     f"{type(exc).__name__}: {exc}",
            }
        return {
            "delivered": True,
            "detail":    "printed",
            "latency_ms": int((time.monotonic() - t0) * 1000),
            "attempts":  1,
            "error":     "",
        }
