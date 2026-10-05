#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify a list of citations by hitting Crossref (DOI) or the arXiv API.

Input: a JSON list of citation candidate objects, each carrying at least
one of ``doi`` or ``arxiv``, plus the local-corpus path (``local_path``)
and the human-readable ``title`` the author intends to cite.

Output: a JSON list with the same shape, extended with:
  * ``resolved_title`` — title returned by the resolver;
  * ``resolver``       — ``crossref`` or ``arxiv``;
  * ``status``         — ``ok`` when the resolver returned a title,
                         ``mismatch`` when the resolved title differs
                         from the author's declared one under a
                         normalisation rule, ``failed`` on transport
                         error, ``unavailable`` when no doi/arxiv id
                         was supplied.

The script exits 0 always. A caller decides whether a mismatch is fatal
— usually it is: a mismatched DOI is the fabricated-citation failure
this project is designed to prevent.

Standard library only. Honours the ambient ``HTTPS_PROXY``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


CROSSREF_ROOT = "https://api.crossref.org/works/"
ARXIV_ROOT    = "http://export.arxiv.org/api/query?id_list="
UA = "omniverso-citation-verifier/1.0"


def _normalize_title(s: str) -> str:
    """Lowercase, collapse non-alphanumerics; forgives spacing/punctuation."""
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def _titles_match(a: str, b: str) -> bool:
    na, nb = _normalize_title(a), _normalize_title(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    # Long-prefix rule: for long titles a prefix match is sufficient —
    # subtitle drift is a real citation-hygiene issue but not evidence
    # of a fabricated DOI.
    if len(na) > 40 and (na.startswith(nb) or nb.startswith(na)):
        return True
    return False


def _fetch(url: str, timeout: float = 25.0) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace") if hasattr(e, "read") else ""
    except Exception as e:  # network, DNS, timeout — recorded as -1
        return -1, f"{type(e).__name__}: {e}"


def resolve_doi(doi: str) -> dict[str, Any]:
    url = CROSSREF_ROOT + urllib.parse.quote(doi, safe="/:")
    status, body = _fetch(url)
    if status != 200:
        return {"status": "failed", "resolver": "crossref",
                "http_status": status, "raw": body[:400]}
    try:
        j = json.loads(body)
    except json.JSONDecodeError as e:
        return {"status": "failed", "resolver": "crossref",
                "http_status": status, "raw": f"json-decode: {e}"}
    m = j.get("message", {})
    titles = m.get("title") or []
    return {
        "status":         "ok" if titles else "failed",
        "resolver":       "crossref",
        "http_status":    status,
        "resolved_title": (titles[0] if titles else None),
        "year":           (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
        "type":           m.get("type"),
        "container":      (m.get("container-title") or [None])[0],
    }


def resolve_arxiv(arxiv_id: str) -> dict[str, Any]:
    url = ARXIV_ROOT + urllib.parse.quote(arxiv_id)
    status, body = _fetch(url)
    if status != 200:
        return {"status": "failed", "resolver": "arxiv",
                "http_status": status, "raw": body[:400]}
    # Minimal-dependency Atom parsing: pull the first <title> after <entry>.
    m = re.search(
        r"<entry\b.*?<title\b[^>]*>(?P<t>.*?)</title>", body, re.S,
    )
    title = None
    if m:
        title = re.sub(r"\s+", " ", m.group("t")).strip()
    m2 = re.search(r"<published>(?P<d>\d{4})", body)
    year = int(m2.group("d")) if m2 else None
    return {
        "status":         "ok" if title else "failed",
        "resolver":       "arxiv",
        "http_status":    status,
        "resolved_title": title,
        "year":           year,
        "type":           "preprint",
        "container":      "arXiv",
    }


def verify_one(entry: dict[str, Any]) -> dict[str, Any]:
    out = dict(entry)
    if entry.get("doi"):
        out.update(resolve_doi(entry["doi"]))
    elif entry.get("arxiv"):
        out.update(resolve_arxiv(entry["arxiv"]))
    else:
        out["status"] = "unavailable"
        out["resolver"] = None
        out["resolved_title"] = None
        return out
    if out.get("resolved_title") and entry.get("title"):
        out["title_match"] = _titles_match(entry["title"], out["resolved_title"])
        if out["status"] == "ok" and not out["title_match"]:
            out["status"] = "mismatch"
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in",  dest="src", type=Path, required=True,
                   help="input JSON list")
    p.add_argument("--out", dest="dst", type=Path, required=True,
                   help="output JSON list")
    args = p.parse_args(argv)

    entries = json.loads(args.src.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        print("input must be a JSON list", file=sys.stderr)
        return 2

    resolved = [verify_one(e) for e in entries]
    args.dst.write_text(
        json.dumps(resolved, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    summary = {
        "total":       len(resolved),
        "ok":          sum(1 for r in resolved if r.get("status") == "ok"),
        "mismatch":    sum(1 for r in resolved if r.get("status") == "mismatch"),
        "failed":      sum(1 for r in resolved if r.get("status") == "failed"),
        "unavailable": sum(1 for r in resolved if r.get("status") == "unavailable"),
    }
    print(json.dumps(summary, indent=2), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
