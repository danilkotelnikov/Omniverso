#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RCSB PDB fetch helpers used by omniverso-pkg/stages/01_data.py.

Two endpoints only, both allowlisted on the platform:

    files.rcsb.org/download/<PDBID>.cif.gz   — structure files
    data.rcsb.org/rest/v1/core/entry/<PDBID> — metadata (dates, resolution)

The stage is resumable: each fetch writes to a `.tmp` next to the final
path and renames atomically on success. A killed process leaves the
final path either fully written or absent; a rerun sees the presence of
the final path and skips the network call.
"""

from __future__ import annotations

import contextlib
import gzip
import hashlib
import io
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


class FetchError(RuntimeError):
    pass


def _http_get(url: str, *, user_agent: str, timeout_s: float,
              max_retries: int, backoff_s: float) -> bytes:
    """GET with bounded retries. Only 5xx and transport errors are retried."""
    last_exc: Exception | None = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": user_agent, "Accept-Encoding": "identity"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                if resp.status >= 500:
                    raise urllib.error.HTTPError(
                        url, resp.status, "server error", resp.headers, None
                    )
                return resp.read()
        except urllib.error.HTTPError as e:
            if 500 <= e.code < 600 and attempt < max_retries:
                last_exc = e
                time.sleep(backoff_s * (2 ** attempt))
                continue
            raise FetchError(f"HTTP {e.code} on {url}") from e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt < max_retries:
                last_exc = e
                time.sleep(backoff_s * (2 ** attempt))
                continue
            raise FetchError(f"transport failure on {url}: {e}") from e
    raise FetchError(f"exhausted retries on {url}: {last_exc}")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    with tmp.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def fetch_entry_metadata(pdb_id: str, *, entry_api: str,
                         user_agent: str, timeout_s: float,
                         max_retries: int, backoff_s: float) -> dict[str, Any]:
    """Return a small subset of the RCSB entry metadata.

    Fields extracted:
        deposit_date    ISO date string (YYYY-MM-DD)
        release_date    ISO date string (YYYY-MM-DD)
        resolution      float or null
        title           short title string
    """
    url = f"{entry_api}/{pdb_id.upper()}"
    body = _http_get(url, user_agent=user_agent, timeout_s=timeout_s,
                     max_retries=max_retries, backoff_s=backoff_s)
    d = json.loads(body.decode("utf-8"))
    acc = d.get("rcsb_accession_info") or {}
    info = d.get("rcsb_entry_info") or {}
    struct = d.get("struct") or {}
    res_list = info.get("resolution_combined") or []
    return {
        "pdb_id":       pdb_id.upper(),
        "deposit_date": (acc.get("deposit_date") or "")[:10] or None,
        "release_date": (acc.get("initial_release_date") or "")[:10] or None,
        "resolution":   float(res_list[0]) if res_list else None,
        "title":        (struct.get("title") or "")[:200],
    }


def fetch_mmcif(pdb_id: str, *, dest_path: Path, files_base: str,
                user_agent: str, timeout_s: float,
                max_retries: int, backoff_s: float,
                cached_sha256: str | None = None) -> dict[str, Any]:
    """Fetch <PDBID>.cif.gz, decompress, and write .cif to dest_path.

    Skips the network call entirely if dest_path exists AND its SHA-256
    matches `cached_sha256` (when provided). If dest_path exists but
    `cached_sha256` is None, we accept the file as-is and record its
    hash. This is what makes the stage resumable.

    Returns a dict with byte counts and the SHA-256 of the final
    uncompressed .cif payload.
    """
    dest_path = Path(dest_path)
    if dest_path.exists():
        h = _sha256_file(dest_path)
        if cached_sha256 is None or h == cached_sha256:
            return {
                "pdb_id":     pdb_id.upper(),
                "path":       str(dest_path),
                "bytes":      dest_path.stat().st_size,
                "sha256":     h,
                "from_cache": True,
            }
        # sha mismatch: fall through and re-fetch

    url = f"{files_base}/{pdb_id.upper()}.cif.gz"
    compressed = _http_get(url, user_agent=user_agent, timeout_s=timeout_s,
                           max_retries=max_retries, backoff_s=backoff_s)
    with gzip.open(io.BytesIO(compressed), "rb") as fh:
        payload = fh.read()
    _atomic_write_bytes(dest_path, payload)
    return {
        "pdb_id":     pdb_id.upper(),
        "path":       str(dest_path),
        "bytes":      len(payload),
        "sha256":     hashlib.sha256(payload).hexdigest(),
        "from_cache": False,
    }
