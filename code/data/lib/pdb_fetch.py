"""RCSB PDB fetch helpers for `stages/01_data.py`.

Purpose: download one structure file and its entry metadata from the two RCSB
endpoints named in `config/data.yaml` and nowhere else:

    <files_base>/<PDBID>.cif.gz   structure file
    <entry_api>/<PDBID>           entry metadata (dates, resolution, title)

Inputs: a PDB id, the endpoint bases and the network settings of the config.
Outputs: a metadata dict and a decompressed `.cif` file with its SHA-256.

Invariants:
  * Only HTTP 5xx and transport errors are retried, up to `max_retries` times,
    with exponential backoff. Any other HTTP error raises `FetchError` at once.
  * A file is written to `<name>.tmp` and renamed, so the final path is either
    complete or absent after a crash.
  * An existing file is reused without a network call when its SHA-256 matches
    the recorded one (or when no hash is recorded).
  * Tests replace `_http_get`; no test contacts the network.
"""

from __future__ import annotations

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
    """A download failed after the allowed retries, or the server refused it."""


def _http_get(
    url: str, *, user_agent: str, timeout_s: float, max_retries: int, backoff_s: float
) -> bytes:
    """GET `url` and return the body, retrying 5xx responses and transport errors."""
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0")
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(
            url, headers={"User-Agent": user_agent, "Accept-Encoding": "identity"}
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if not (500 <= e.code < 600 and attempt < max_retries):
                raise FetchError(f"HTTP {e.code} on {url}") from e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt == max_retries:
                raise FetchError(f"transport failure on {url}: {e}") from e
        time.sleep(backoff_s * (2**attempt))
    raise AssertionError("unreachable: the last attempt returns or raises")


def sha256_file(path: Path) -> str:
    """Hex SHA-256 of a file, read in 1 MiB chunks."""
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    """Write `data` to `<path>.tmp`, flush it to disk and rename it over `path`."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    with tmp.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def fetch_entry_metadata(
    pdb_id: str,
    *,
    entry_api: str,
    user_agent: str,
    timeout_s: float,
    max_retries: int,
    backoff_s: float,
) -> dict[str, Any]:
    """Return `pdb_id`, `deposit_date`, `release_date`, `resolution`, `title`.

    Dates are `YYYY-MM-DD` strings or None. `deposit_date` is the PDB initial
    deposition date, which is the date the temporal cutoff T* applies to.
    `resolution` is a float or None. The title is cut to 200 characters.
    """
    body = _http_get(
        f"{entry_api}/{pdb_id.upper()}",
        user_agent=user_agent,
        timeout_s=timeout_s,
        max_retries=max_retries,
        backoff_s=backoff_s,
    )
    d = json.loads(body.decode("utf-8"))
    acc = d.get("rcsb_accession_info") or {}
    info = d.get("rcsb_entry_info") or {}
    res_list = info.get("resolution_combined") or []
    return {
        "pdb_id": pdb_id.upper(),
        "deposit_date": (acc.get("deposit_date") or "")[:10] or None,
        "release_date": (acc.get("initial_release_date") or "")[:10] or None,
        "resolution": float(res_list[0]) if res_list else None,
        "title": ((d.get("struct") or {}).get("title") or "")[:200],
    }


def fetch_mmcif(
    pdb_id: str,
    *,
    dest_path: Path,
    files_base: str,
    user_agent: str,
    timeout_s: float,
    max_retries: int,
    backoff_s: float,
    cached_sha256: str | None = None,
) -> dict[str, Any]:
    """Fetch `<PDBID>.cif.gz`, decompress it and write the `.cif` to `dest_path`.

    If `dest_path` exists and `cached_sha256` is None or equal to the file's
    hash, no request is made. A file with a different hash is fetched again.
    Returns `pdb_id`, `path`, `bytes`, `sha256` and `from_cache`.
    """
    dest_path = Path(dest_path)
    if dest_path.exists():
        h = sha256_file(dest_path)
        if cached_sha256 is None or h == cached_sha256:
            return {
                "pdb_id": pdb_id.upper(),
                "path": str(dest_path),
                "bytes": dest_path.stat().st_size,
                "sha256": h,
                "from_cache": True,
            }

    compressed = _http_get(
        f"{files_base}/{pdb_id.upper()}.cif.gz",
        user_agent=user_agent,
        timeout_s=timeout_s,
        max_retries=max_retries,
        backoff_s=backoff_s,
    )
    with gzip.open(io.BytesIO(compressed), "rb") as fh:
        payload = fh.read()
    _atomic_write_bytes(dest_path, payload)
    return {
        "pdb_id": pdb_id.upper(),
        "path": str(dest_path),
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "from_cache": False,
    }
