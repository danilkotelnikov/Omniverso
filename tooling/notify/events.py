#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Typed event schema for the Omniverso notification layer.

The bus is the source of truth (append-only JSONL). Adapters are one
directional views on the bus: they read an event dict and deliver it
somewhere. The schema below is what adapters agree on.

Every event has the same shape. Fields that do not apply carry an empty
string or an empty dict — never None — so the JSON line always parses
identically and downstream consumers can group and filter without special
cases.

Field                Meaning
────────────────     ─────────────────────────────────────────────────────
ts                   ISO-8601 UTC ('Z' suffix)
event_type           one of EVENT_TYPES
phase                phase-0 | phase-1 | ... | meta
section              path segment or documentation section this concerns
severity             info | warn | error | critical
summary              one-line human summary (used as the message subject)
detail               free-text body; kept short (< 1500 chars)
evidence_ref         string or dict pointing at the artefact that proves the event

Targets Python 3.10 for host compatibility.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Iterable

EVENT_TYPES: tuple[str, ...] = (
    "gate_pass",
    "gate_fail",
    "section_committed",
    "build_error",
    "run_complete",
    "review_finding",
    "reconciliation_done",
)

SEVERITIES: tuple[str, ...] = ("info", "warn", "error", "critical")

# Plain-text prefixes; the contract explicitly rules out severity emoji.
SEVERITY_PREFIX = {
    "info":     "[INFO]",
    "warn":     "[WARN]",
    "error":    "[ERROR]",
    "critical": "[CRITICAL]",
}

EVENT_TYPE_PREFIX = {
    "gate_pass":           "[GATE PASS]",
    "gate_fail":           "[GATE FAIL]",
    "section_committed":   "[COMMIT]",
    "build_error":         "[BUILD ERROR]",
    "run_complete":        "[RUN OK]",
    "review_finding":      "[REVIEW]",
    "reconciliation_done": "[RECONCILE]",
}


def iso_utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_event(
    event_type: str,
    phase: str,
    section: str,
    severity: str,
    summary: str,
    detail: str = "",
    evidence_ref: Any = "",
    ts: str | None = None,
) -> dict:
    """Return a validated event dict.

    Raises ValueError on any schema violation. Never mutates its inputs.
    """
    if event_type not in EVENT_TYPES:
        raise ValueError(f"unknown event_type={event_type!r}; expected one of {EVENT_TYPES}")
    if severity not in SEVERITIES:
        raise ValueError(f"unknown severity={severity!r}; expected one of {SEVERITIES}")
    if not isinstance(phase, str) or not phase.strip():
        raise ValueError("phase must be a non-empty string")
    if not isinstance(section, str):
        raise ValueError("section must be a string (may be empty)")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("summary must be a non-empty string")
    if len(summary) > 200:
        raise ValueError("summary must be <= 200 characters")
    if not isinstance(detail, str):
        raise ValueError("detail must be a string")
    if len(detail) > 4000:
        raise ValueError("detail must be <= 4000 characters")
    if evidence_ref is None:
        evidence_ref = ""
    return {
        "ts":            ts or iso_utc_now(),
        "event_type":    event_type,
        "phase":         phase,
        "section":       section,
        "severity":      severity,
        "summary":       summary.strip(),
        "detail":        detail,
        "evidence_ref":  evidence_ref,
    }


def event_id(event: dict) -> str:
    """Stable content hash used for de-duplication in the outbox."""
    canonical = json.dumps(
        {k: event[k] for k in sorted(event) if k != "ts"},
        ensure_ascii=False, sort_keys=True,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def format_message(event: dict) -> str:
    """Render an event as plain-text message body (used by every adapter).

    Layout:
        <[EVENT TYPE]> <[SEVERITY]> <phase> :: <section>
        <summary>
        <detail>          # if present
        evidence: <ref>   # if present
    """
    et = EVENT_TYPE_PREFIX.get(event["event_type"], "[EVENT]")
    sev = SEVERITY_PREFIX.get(event["severity"], "[INFO]")
    header = f"{et} {sev} {event['phase']} :: {event['section']}".rstrip(" :")
    lines = [header, event["summary"].strip()]
    if event.get("detail"):
        lines.append(event["detail"].strip())
    ref = event.get("evidence_ref")
    if ref:
        if isinstance(ref, (dict, list)):
            ref = json.dumps(ref, ensure_ascii=False, sort_keys=True)
        lines.append(f"evidence: {ref}")
    return "\n".join(lines)


_SECTION_RE = re.compile(r"^[A-Za-z0-9._/-]{0,200}$")


def is_valid_section(section: str) -> bool:
    """Cheap sanity check for section fields — no shell metacharacters."""
    return bool(_SECTION_RE.match(section))


def iter_types(names: Iterable[str]) -> list[str]:
    """Filter a list of event-type names to those known to this schema."""
    return [n for n in names if n in EVENT_TYPES]
