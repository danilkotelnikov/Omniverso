#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Codex cross-review harness for Omniverso.

Wraps `codex exec --skip-git-repo-check` around one review turn. Every
invocation produces one machine-readable record under
$OMNI/.omniverso/reconciliation/<section>-<ts>.json.

Council pairing (per contract): the reviewer opposes the author's model
family — Sol reviews Opus-authored work, Terra reviews Sonnet, Luna
reviews Haiku. Profiles below are the reviewer side; the author's model
is recorded separately in the harness call.

Model ids that this harness will actually invoke are validated against
the ids discoverable in /home/user2/.codex/config.toml (primary `model`,
notice.model_migrations values, tui.model_availability_nux keys). A
profile that names a model absent from that discovered set is refused
before any Codex call is made.

Timeouts: xhigh reasoning against a long section can take minutes. The
default is 900 s; a timeout is recorded as a FAILURE with a distinct
exit_code (124, matching the coreutils convention).

The --dry-run flag prints the exact command and payload without spending
quota.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
RECON_DIR = REPO_ROOT / ".omniverso" / "reconciliation"
CODEX_HOME_DEFAULT = "/home/user2/.codex"
CONFIG_TOML = Path(CODEX_HOME_DEFAULT) / "config.toml"

# Reviewer-side profiles. Values are the *default* model id and reasoning
# effort. Both are overridable per call. The set of legal model ids is
# intersected with what's discoverable in config.toml before any call.
# Availability measured 2026-08-30 on this machine, Codex CLI 0.146.0 and 0.151.0:
# gpt-5.6-sol returns HTTP 400 "not supported when using Codex with a ChatGPT
# account" (~/.codex/auth.json reports auth_mode=chatgpt with a null
# OPENAI_API_KEY, and `codex login` exposes no key path). gpt-5.6-terra answers
# normally on the same binary and config, which isolates the cause to per-model
# gating for this auth mode rather than to the CLI, the config, or the effort
# setting. `available_for_auth_mode` records that measurement so a caller is
# refused before spending a call, instead of discovering it in a failed record.
PROFILES: dict[str, dict[str, str | bool]] = {
    "sol":   {"model": "gpt-5.6-sol",   "reasoning": "xhigh",
              "opposes": "opus",
              "available_for_auth_mode": {"chatgpt": False, "apikey": True}},
    "terra": {"model": "gpt-5.6-terra", "reasoning": "xhigh",
              "opposes": "sonnet",
              "available_for_auth_mode": {"chatgpt": True, "apikey": True}},
    "luna":  {"model": "gpt-5.6-luna",  "reasoning": "xhigh",
              "opposes": "haiku",
              "available_for_auth_mode": {"chatgpt": None, "apikey": None}},
}


# ── model discovery ─────────────────────────────────────────────────
_MODEL_LINE_RE = re.compile(r'^\s*model\s*=\s*"([^"]+)"\s*$', re.M)
_MIGRATIONS_RE = re.compile(
    r'\[notice\.model_migrations\](.*?)(?=^\[|\Z)', re.S | re.M)
_AVAILABILITY_RE = re.compile(
    r'\[tui\.model_availability_nux\](.*?)(?=^\[|\Z)', re.S | re.M)
_QUOTED_KEY_RE = re.compile(r'"([^"]+)"')


def discover_known_models(config_path: Path = CONFIG_TOML) -> set[str]:
    """Return the set of model ids named anywhere in the codex config.

    Uses regex rather than a TOML parser to avoid the Python 3.10 host
    dependency on tomllib (stdlib in 3.11+). The three sources we scan
    are the primary `model` key, the migrations block, and the
    availability_nux block; that covers every place a model id appears
    in a codex-cli config.
    """
    if not config_path.exists():
        return set()
    text = config_path.read_text(encoding="utf-8", errors="replace")
    ids: set[str] = set()
    m = _MODEL_LINE_RE.search(text)
    if m:
        ids.add(m.group(1))
    for block_re in (_MIGRATIONS_RE, _AVAILABILITY_RE):
        b = block_re.search(text)
        if b:
            for key in _QUOTED_KEY_RE.findall(b.group(1)):
                ids.add(key)
    return ids


def resolve_profile(name: str,
                    known: set[str] | None = None) -> dict[str, str]:
    if name not in PROFILES:
        raise ValueError(
            f"unknown profile {name!r}; known profiles: {sorted(PROFILES)}")
    prof = dict(PROFILES[name])
    if known is None:
        known = discover_known_models()
    if known and prof["model"] not in known:
        raise ValueError(
            f"profile {name!r} names model {prof['model']!r} which is "
            f"absent from {CONFIG_TOML}; discovered models: {sorted(known)}. "
            "Update the profile or the config, do not silently fall back."
        )
    return prof


# ── I/O helpers ─────────────────────────────────────────────────────
def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_text(text: str) -> str:
    return _sha256_bytes(text.encode("utf-8"))


def _iso_utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ts_slug() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")


REVIEW_TEMPLATE = """You are a Codex reviewer opposing another author on the Omniverso council.
Council rules apply: your role is to look for defects, not to certify.

Section under review is delimited by <<<SECTION>>> markers.

Review prompt from the chair is delimited by <<<PROMPT>>> markers.

Return ONE JSON object and nothing else, matching this schema:

{{
  "verdict":       "accept" | "revise" | "reject",
  "findings":     [ {{ "severity": "info"|"warn"|"error", "claim": "...", "issue": "...", "location": "line ... / heading ..." }}, ... ],
  "unresolved_questions": [ "..." ],
  "confidence":    0.0 .. 1.0,
  "summary":       "one-sentence overall assessment"
}}

<<<PROMPT>>>
{prompt}
<<<PROMPT>>>

<<<SECTION>>>
{section_text}
<<<SECTION>>>
"""


def build_prompt(section_text: str, review_prompt: str) -> str:
    return REVIEW_TEMPLATE.format(
        prompt=review_prompt.strip(),
        section_text=section_text,
    )


# ── findings extraction ─────────────────────────────────────────────
_JSON_BLOCK_RE = re.compile(r'\{.*\}', re.S)


def parse_response(raw: str) -> tuple[list[dict], dict | None]:
    """Extract findings + full parsed object from a codex response.

    codex --json emits one JSON envelope per line. The final assistant
    message lives inside an envelope of shape
        {"type": "item.completed",
         "item": {"type": "agent_message", "text": "<inner JSON as string>", ...}}
    but codex has changed this shape in the past and may again; we
    therefore look in every plausible carrier field (`text`, `message`,
    `content`, `output`, and one level of `item`) rather than pinning to
    one envelope type.

    The plain-text fallback (no --json) is preserved: scan the entire
    stdout for the last `{...}` block that decodes to a dict with a
    `findings` list.
    """
    candidates: list[dict] = []

    def _pull_from_string(s: str) -> None:
        if not isinstance(s, str) or '"findings"' not in s:
            return
        for m in _JSON_BLOCK_RE.finditer(s):
            try:
                inner = json.loads(m.group(0))
            except Exception:
                continue
            if isinstance(inner, dict) and "findings" in inner:
                candidates.append(inner)

    for line in raw.splitlines():
        s = line.strip()
        if not (s.startswith("{") and s.endswith("}")):
            continue
        try:
            obj = json.loads(s)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue

        # Direct object matching our review schema.
        if "findings" in obj:
            candidates.append(obj)

        # Common carrier fields on codex envelopes.
        for key in ("text", "message", "content", "output"):
            if key in obj:
                _pull_from_string(obj[key])

        # One level down: envelopes like item.completed.item.text
        item = obj.get("item")
        if isinstance(item, dict):
            for key in ("text", "message", "content", "output"):
                if key in item:
                    _pull_from_string(item[key])

    # Plain-text fallback.
    if not candidates:
        _pull_from_string(raw)

    if not candidates:
        return [], None
    final = candidates[-1]
    findings = final.get("findings")
    if not isinstance(findings, list):
        findings = []
    return findings, final


# ── the harness ─────────────────────────────────────────────────────
def run_review(section_path: Path,
               review_prompt: str,
               profile: str = "sol",
               model_override: str | None = None,
               reasoning_override: str | None = None,
               timeout_s: int = 900,
               codex_home: str = CODEX_HOME_DEFAULT,
               dry_run: bool = False,
               out_dir: Path = RECON_DIR,
               use_json: bool = True,
               author_model: str = "") -> dict:
    """Run one Codex review turn.

    Returns the record dict (also written to disk unless dry_run=True).
    """
    section_path = Path(section_path)
    if not section_path.exists():
        raise FileNotFoundError(section_path)
    section_bytes = section_path.read_bytes()
    section_text = section_bytes.decode("utf-8", errors="replace")
    section_sha = _sha256_bytes(section_bytes)

    prof = resolve_profile(profile)
    model = model_override or prof["model"]
    reasoning = reasoning_override or prof["reasoning"]

    prompt = build_prompt(section_text, review_prompt)
    prompt_sha = _sha256_text(prompt)

    ts = _iso_utc_now()
    ts_slug = _ts_slug()

    section_slug = re.sub(r'[^A-Za-z0-9._-]+', '-', str(section_path.name)).strip('-')
    out_path = out_dir / f"{section_slug}-{ts_slug}.json"

    cmd = [
        "codex", "exec", "--skip-git-repo-check",
        "-c", f"model={model}",
        "-c", f"model_reasoning_effort={reasoning}",
    ]
    if use_json:
        cmd.append("--json")
    # The prompt is passed as the final positional argument.
    cmd.append(prompt)

    if dry_run:
        return {
            "dry_run":            True,
            "would_write":        str(out_path),
            "command":            cmd[:-1] + ["<prompt: %d chars>" % len(prompt)],
            "model":              model,
            "reasoning_effort":   reasoning,
            "profile":            profile,
            "author_model":       author_model,
            "section":            str(section_path),
            "section_sha256":     section_sha,
            "prompt_sha256":      prompt_sha,
            "timeout_s":          timeout_s,
        }

    env = os.environ.copy()
    env["CODEX_HOME"] = codex_home

    t0 = time.monotonic()
    try:
        completed = subprocess.run(
            cmd, env=env, capture_output=True, text=True,
            timeout=timeout_s, check=False,
        )
        duration = time.monotonic() - t0
        exit_code = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
        timed_out = False
    except subprocess.TimeoutExpired as e:
        duration = time.monotonic() - t0
        exit_code = 124  # coreutils convention
        stdout = (e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, (bytes, bytearray)) else (e.stdout or ""))
        stderr = (e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, (bytes, bytearray)) else (e.stderr or ""))
        timed_out = True

    findings, parsed = parse_response(stdout) if stdout else ([], None)

    record = {
        "ts":               ts,
        "section":          str(section_path),
        "section_sha256":   section_sha,
        "model":            model,
        "reasoning_effort": reasoning,
        "profile":          profile,
        "author_model":     author_model,
        "prompt_sha256":    prompt_sha,
        "findings":         findings,
        "parsed_response":  parsed,
        "raw_response":     stdout,
        "raw_stderr":       stderr,
        "exit_code":        exit_code,
        "timed_out":        timed_out,
        "duration_s":       round(duration, 3),
        "command":          cmd[:-1] + ["<prompt>"],
        "codex_home":       codex_home,
        "review_prompt":    review_prompt,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(record, ensure_ascii=False, sort_keys=True, indent=2),
        encoding="utf-8",
    )
    record["record_path"] = str(out_path)
    return record


def _cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Codex cross-review harness.")
    p.add_argument("--section", required=True,
                   help="path to the markdown section to review")
    p.add_argument("--prompt", required=True,
                   help="the review prompt (a short instruction to the reviewer)")
    p.add_argument("--profile", default="sol", choices=sorted(PROFILES),
                   help="reviewer profile; default 'sol' (opposes Opus)")
    p.add_argument("--model", default=None, help="override the profile model id")
    p.add_argument("--reasoning", default=None,
                   help="override reasoning effort (low|medium|high|xhigh)")
    p.add_argument("--author-model", default="",
                   help="model family the reviewed section was authored by")
    p.add_argument("--timeout", type=int, default=900)
    p.add_argument("--codex-home", default=CODEX_HOME_DEFAULT)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-json", dest="use_json", action="store_false",
                   help="disable --json streaming; fall back to plain text output")
    p.add_argument("--out-dir", default=str(RECON_DIR))
    args = p.parse_args(argv)

    try:
        result = run_review(
            section_path=Path(args.section),
            review_prompt=args.prompt,
            profile=args.profile,
            model_override=args.model,
            reasoning_override=args.reasoning,
            timeout_s=args.timeout,
            codex_home=args.codex_home,
            dry_run=args.dry_run,
            out_dir=Path(args.out_dir),
            use_json=args.use_json,
            author_model=args.author_model,
        )
    except Exception as e:
        print(json.dumps({"error": f"{type(e).__name__}: {e}"},
                         ensure_ascii=False), file=sys.stderr)
        return 2

    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    if result.get("dry_run"):
        return 0
    if result.get("timed_out"):
        return 124
    return 0 if result.get("exit_code") == 0 else 1


if __name__ == "__main__":
    sys.exit(_cli())
