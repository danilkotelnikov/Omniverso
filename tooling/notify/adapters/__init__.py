"""Notification adapters.

Every adapter exposes:

    class Adapter:
        name: str
        def deliver(self, event: dict) -> DeliveryResult: ...

DeliveryResult is a plain dict with keys:
    delivered:   bool
    detail:      str          # short outcome tag, e.g. "sent", "dry-run", "queued-outbox"
    latency_ms:  int          # measured end-to-end for delivered=True; 0 otherwise
    attempts:    int
    error:       str          # empty when delivered=True

Adapters MUST NOT raise on transport failure. A transport failure is a
DeliveryResult with delivered=False and a descriptive error field.
"""

from __future__ import annotations

DeliveryResult = dict
