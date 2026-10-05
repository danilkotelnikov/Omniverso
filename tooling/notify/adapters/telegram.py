#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Telegram adapter — HTTPS POST to Bot API sendMessage.

Runs on the HOST. api.telegram.org is on the platform's built-in
exfiltration denylist and is therefore unreachable from the Claude
Science sandbox. Do not attempt to call this from inside the sandbox;
selftest.py is the tool for verifying delivery, and it must be run on
the host.

Design notes
────────────
- Stdlib only: uses urllib so the host does not need requests installed.
- Retry with exponential backoff for transient network failures and 5xx.
- Rate limiting: token bucket capped at 20 msg/s (Telegram allows ~30 but
  a cushion protects us from bursts and their 429s).
- Rate-limit 429 with retry_after header is honoured.
- Offline outbox: on any non-recoverable failure the event is appended
  to $OMNI/.omniverso/outbox.jsonl and reported delivered=False with
  detail='queued-outbox'. A later selftest --drain replays the outbox.

Targets Python 3.10 for host compatibility.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from tooling.notify.events import format_message

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUTBOX_PATH = REPO_ROOT / ".omniverso" / "outbox.jsonl"

API_ROOT = "https://api.telegram.org"

# ── rate limiter ─────────────────────────────────────────────────────
class _TokenBucket:
    def __init__(self, rate_per_s: float, capacity: int):
        self.rate = float(rate_per_s)
        self.capacity = int(capacity)
        self.tokens = float(capacity)
        self.last = time.monotonic()

    def take(self, n: int = 1) -> None:
        while True:
            now = time.monotonic()
            self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
            self.last = now
            if self.tokens >= n:
                self.tokens -= n
                return
            deficit = n - self.tokens
            time.sleep(deficit / self.rate)


class TelegramAdapter:
    name = "telegram"

    def __init__(self,
                 token: str | None = None,
                 chat_id: str | None = None,
                 timeout_s: float = 10.0,
                 max_attempts: int = 5,
                 rate_per_s: float = 20.0,
                 outbox_path: Path = OUTBOX_PATH):
        self.token = token if token is not None else os.environ.get("TELEGRAM_BOT_TOKEN", "")
        self.chat_id = chat_id if chat_id is not None else os.environ.get("TELEGRAM_CHAT_ID", "")
        self.timeout_s = float(timeout_s)
        self.max_attempts = int(max_attempts)
        self.outbox_path = Path(outbox_path)
        self._bucket = _TokenBucket(rate_per_s=rate_per_s, capacity=int(rate_per_s))

    # ── low-level ────────────────────────────────────────────────────
    def _post(self, method: str, payload: dict) -> tuple[int, dict, dict]:
        """POST to Bot API. Returns (http_status, headers, body_dict)."""
        url = f"{API_ROOT}/bot{self.token}/{method}"
        data = urllib.parse.urlencode(payload).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                return resp.status, dict(resp.headers), (json.loads(body) if body else {})
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(body) if body else {}
            except Exception:
                parsed = {"raw": body}
            return e.code, dict(e.headers or {}), parsed

    # ── high-level ───────────────────────────────────────────────────
    def _queue(self, event: dict, reason: str) -> None:
        self.outbox_path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps({"queued_ts": time.time(), "reason": reason, "event": event},
                          ensure_ascii=False, sort_keys=True)
        fd = os.open(str(self.outbox_path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, (line + "\n").encode("utf-8"))
        finally:
            os.close(fd)

    def deliver(self, event: dict) -> dict:
        if not self.token or not self.chat_id:
            self._queue(event, "no-credentials")
            return {
                "delivered": False,
                "detail":    "queued-outbox",
                "latency_ms": 0,
                "attempts":  0,
                "error":     "TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID missing",
            }

        text = format_message(event)
        payload = {
            "chat_id": self.chat_id,
            "text":    text,
            "disable_web_page_preview": "true",
        }

        attempts = 0
        last_error = ""
        t0 = time.monotonic()
        backoff = 1.0
        while attempts < self.max_attempts:
            attempts += 1
            self._bucket.take(1)
            try:
                status, headers, body = self._post("sendMessage", payload)
            except (urllib.error.URLError, OSError) as e:
                last_error = f"transport: {type(e).__name__}: {e}"
                time.sleep(backoff); backoff = min(backoff * 2, 30.0)
                continue

            if status == 200 and body.get("ok"):
                return {
                    "delivered": True,
                    "detail":    "sent",
                    "latency_ms": int((time.monotonic() - t0) * 1000),
                    "attempts":  attempts,
                    "error":     "",
                }

            # 429 rate-limit → honour retry_after
            if status == 429:
                retry_after = int(body.get("parameters", {}).get("retry_after", 1))
                last_error = f"429 rate-limited; retry_after={retry_after}"
                time.sleep(retry_after)
                continue

            # 5xx: retryable
            if 500 <= status < 600:
                last_error = f"{status} {body.get('description','')}"
                time.sleep(backoff); backoff = min(backoff * 2, 30.0)
                continue

            # 4xx (other than 429): permanent — do not retry
            last_error = f"{status} {body.get('description','')}"
            break

        self._queue(event, last_error)
        return {
            "delivered": False,
            "detail":    "queued-outbox",
            "latency_ms": int((time.monotonic() - t0) * 1000),
            "attempts":  attempts,
            "error":     last_error,
        }

    # ── outbox drain ─────────────────────────────────────────────────
    def drain_outbox(self) -> dict:
        """Attempt to resend everything in the outbox.

        Successfully delivered lines are removed; failures stay. Returns a
        summary dict. Idempotent because Telegram happily accepts repeats.
        """
        if not self.outbox_path.exists():
            return {"scanned": 0, "sent": 0, "still_queued": 0}
        remaining: list[str] = []
        sent = 0
        with self.outbox_path.open("r", encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        for ln in lines:
            try:
                rec = json.loads(ln)
                res = self.deliver(rec["event"])
            except Exception as e:
                remaining.append(ln)
                continue
            if res["delivered"]:
                sent += 1
            else:
                remaining.append(ln)
        # Rewrite the outbox atomically.
        tmp = self.outbox_path.with_suffix(".tmp")
        tmp.write_text("".join(remaining), encoding="utf-8")
        os.replace(str(tmp), str(self.outbox_path))
        return {"scanned": len(lines), "sent": sent, "still_queued": len(remaining)}
