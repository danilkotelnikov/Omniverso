"""Configuration loader for the data package.

Purpose: read the package configuration files (`.yaml` or `.json`) without a
third-party YAML library.

The YAML reader accepts a restricted subset, which is all the configuration
files use:

  * nested mappings, indented by any consistent number of spaces;
  * block lists of scalars (`- item`);
  * scalars: integer, float (with a decimal point), boolean, null, quoted or
    bare string;
  * inline lists (`[a, b]`) and strict-JSON inline objects (`{"k": 1}`);
  * `#` comments on their own line or after a value.

Anything else raises `ValueError` with the offending line, so a file is never
parsed silently into the wrong structure. A `.json` file is read with the
standard library and returns the same kind of dictionary.

Invariants: `load` returns a `dict`; keys keep file order; `resolve_paths`
never touches the file system. If the environment variable
`OMNIVERSO_ALLOWED_ROOT` is set (the node script `scripts/env_fox2.sh` of the
training code sets it), `resolve_paths` refuses any path outside it; if it is
unset, no check is made.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

_TRUE = {"true", "True", "TRUE", "yes", "Yes", "on"}
_FALSE = {"false", "False", "FALSE", "no", "No", "off"}
_NULL = {"null", "Null", "NULL", "~", ""}
# A float needs a decimal point (YAML 1.1), so a bare PDB id such as 1e10 stays a string.
_INT = re.compile(r"[-+]?\d+$")
_FLOAT = re.compile(r"[-+]?(\d+\.\d*|\.\d+)([eE][-+]?\d+)?$")


def _strip_comment(text: str) -> str:
    """Remove a trailing `# comment`, leaving quoted text untouched."""
    t = text.strip()
    if t[:1] in ("'", '"'):
        end = t.find(t[0], 1)
        if end != -1 and (
            not t[end + 1 :].strip() or t[end + 1 :].lstrip().startswith("#")
        ):
            return t[: end + 1]
        return t
    if t.startswith("#"):
        return ""
    m = re.search(r"\s#", t)
    return t[: m.start()].rstrip() if m else t


def _split_inline_list(text: str) -> list[str]:
    """Split a comma-separated list, respecting single and double quotes."""
    parts: list[str] = []
    buf = ""
    quote = None
    for ch in text:
        if quote:
            buf += ch
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
            buf += ch
        elif ch == ",":
            parts.append(buf)
            buf = ""
        else:
            buf += ch
    if buf.strip():
        parts.append(buf)
    return parts


def _parse_scalar(text: str) -> Any:
    """Convert one scalar or inline value of the restricted YAML subset to Python."""
    t = _strip_comment(text)
    if t in _TRUE:
        return True
    if t in _FALSE:
        return False
    if t in _NULL:
        return None
    if len(t) >= 2 and t[0] == t[-1] and t[0] in ("'", '"'):
        return t[1:-1]
    if t.startswith("["):
        if not t.endswith("]"):
            raise ValueError(f"config: unterminated inline list: {text!r}")
        try:
            return json.loads(t)
        except json.JSONDecodeError:
            inner = t[1:-1].strip()
            return (
                [_parse_scalar(x) for x in _split_inline_list(inner)] if inner else []
            )
    if t.startswith("{"):
        try:
            return json.loads(t)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"config: inline object must be strict JSON with quoted keys: {text!r}"
            ) from exc
    if _INT.match(t):
        return int(t)
    if _FLOAT.match(t):
        return float(t)
    return t


def _significant_lines(text: str) -> list[tuple[int, str]]:
    """Return (indent, content) for every non-blank, non-comment line."""
    lines = []
    for raw in text.splitlines():
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise ValueError(f"config: tab indentation is not supported: {raw!r}")
        content = raw.strip()
        if content and not content.startswith("#"):
            lines.append((len(raw) - len(raw.lstrip(" ")), content))
    return lines


def _parse_block(lines: list[tuple[int, str]], i: int, indent: int) -> tuple[Any, int]:
    """Parse the block that starts at lines[i] with the given indent.

    Returns (value, index of the first line after the block).
    """
    if lines[i][1] == "-" or lines[i][1].startswith("- "):
        items: list[Any] = []
        while (
            i < len(lines)
            and lines[i][0] == indent
            and (lines[i][1] == "-" or lines[i][1].startswith("- "))
        ):
            items.append(_parse_scalar(lines[i][1][1:]))
            i += 1
        return items, i
    mapping: dict[str, Any] = {}
    while i < len(lines) and lines[i][0] == indent:
        content = lines[i][1]
        key, sep, rest = content.partition(":")
        if not sep or not key.strip():
            raise ValueError(f"config: expected 'key: value', got {content!r}")
        key = key.strip().strip("'\"")
        rest = _strip_comment(rest)
        i += 1
        if rest:
            mapping[key] = _parse_scalar(rest)
        elif i < len(lines) and lines[i][0] > indent:
            mapping[key], i = _parse_block(lines, i, lines[i][0])
        else:
            mapping[key] = None
    if i < len(lines) and lines[i][0] > indent:
        raise ValueError(f"config: unexpected indent at {lines[i][1]!r}")
    return mapping, i


def parse_yaml(text: str) -> dict[str, Any]:
    """Parse the restricted YAML subset described in the module docstring."""
    lines = _significant_lines(text)
    if not lines:
        return {}
    value, end = _parse_block(lines, 0, lines[0][0])
    if end != len(lines) or not isinstance(value, dict):
        raise ValueError(
            f"config: top level must be one mapping; stopped at {lines[end][1]!r}"
            if end < len(lines)
            else "config: top level must be a mapping"
        )
    return value


def load(path: str | Path) -> dict[str, Any]:
    """Read a `.json` or `.yaml` configuration file and return a dict.

    Raises FileNotFoundError if the file is missing and ValueError if it is
    not valid for its format.
    """
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"config not found: {p}")
    text = p.read_text(encoding="utf-8")
    if p.suffix == ".json":
        value = json.loads(text)
        if not isinstance(value, dict):
            raise ValueError(f"config: {p} must contain one JSON object")
        return value
    return parse_yaml(text)


def resolve_paths(cfg: dict[str, Any], root: str | Path) -> dict[str, Path]:
    """Map `cfg["paths"]` to `Path`s; relative entries are placed under `root`.

    Raises ValueError if the section is missing, or if `OMNIVERSO_ALLOWED_ROOT`
    is set and a resolved path lies outside it (the storage rule: all data files
    live under the storage root).
    """
    try:
        entries = cfg["paths"]
    except KeyError as exc:
        raise ValueError("config: missing 'paths' section") from exc
    base = Path(root)
    resolved = {
        k: (Path(v) if Path(v).is_absolute() else base / v) for k, v in entries.items()
    }
    allowed = os.environ.get("OMNIVERSO_ALLOWED_ROOT")
    if allowed:
        top = Path(allowed).resolve()
        for key, path in resolved.items():
            if not path.resolve().is_relative_to(top):
                raise ValueError(
                    f"path '{key}' = {path} lies outside OMNIVERSO_ALLOWED_ROOT = {top}"
                )
    return resolved
