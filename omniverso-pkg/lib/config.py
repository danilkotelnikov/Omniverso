"""Config loader.

Deliberately supports BOTH .yaml and .json without depending on PyYAML.
YAML support is a hand-rolled restricted subset — flat and one-level
nested mappings, scalars (int, float, bool, null, string), and inline
lists — which is all our configs need. The reason is a hard one: this
package must self-test on a bare Python interpreter (no third-party
packages) BEFORE the container is built on the target host. Pulling in
PyYAML would break that.

If a config genuinely needs richer YAML, save it as .json instead. The
loader returns identical dicts either way.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


_SCALAR_TRUE = {"true", "True", "TRUE", "yes", "Yes", "on"}
_SCALAR_FALSE = {"false", "False", "FALSE", "no", "No", "off"}
_SCALAR_NULL = {"null", "Null", "NULL", "~", ""}


def _parse_scalar(text: str) -> Any:
    t = text.strip()
    # Strip a single trailing inline comment ("  # note") — outside quotes.
    if "#" in t:
        # Only strip when the # is preceded by whitespace, so URLs with
        # fragments survive.
        m = re.search(r"\s+#", t)
        if m is not None:
            t = t[: m.start()].rstrip()
    if not t:
        return None
    if t in _SCALAR_TRUE:
        return True
    if t in _SCALAR_FALSE:
        return False
    if t in _SCALAR_NULL:
        return None
    if (t.startswith('"') and t.endswith('"')) or (t.startswith("'") and t.endswith("'")):
        return t[1:-1]
    if t.startswith("[") and t.endswith("]"):
        # Try strict JSON first — this handles [{...}, {...}] cleanly.
        try:
            return json.loads(t)
        except json.JSONDecodeError:
            pass
        inner = t[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(x) for x in _split_inline_list(inner)]
    if t.startswith("{") and t.endswith("}"):
        # Only strict JSON — inline-YAML flow-map is not worth the code.
        try:
            return json.loads(t)
        except json.JSONDecodeError:
            pass
    try:
        if any(c in t for c in ".eE") and t not in ("nan", "inf", "-inf"):
            return float(t)
        return int(t)
    except ValueError:
        return t


def _split_inline_list(text: str) -> list[str]:
    """Split a comma-separated list respecting simple quotes."""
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


def _load_yaml(text: str) -> dict:
    """Restricted YAML loader — flat + one-level nested maps only.

    Raises ValueError on anything richer so we don't silently misparse.

    Flow-map values with UNQUOTED keys (e.g. ``k: {a: 1, b: 2}``) are
    NOT supported and would silently become the string
    ``"{a: 1, b: 2}"``. Rather than let that happen we refuse the
    line and tell the user to expand it to block style OR to write
    strict JSON with quoted keys.
    """
    out: dict[str, Any] = {}
    stack: list[tuple[int, dict]] = [(0, out)]
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        while stack and indent < stack[-1][0]:
            stack.pop()
        if not stack:
            raise ValueError(f"config: bad indent at line: {raw!r}")
        parent = stack[-1][1]
        content = line.strip()
        if ":" not in content:
            raise ValueError(f"config: expected 'key: value' at line: {raw!r}")
        key, _, rest = content.partition(":")
        key = key.strip()
        rest = rest.strip()
        if rest == "":
            child: dict[str, Any] = {}
            parent[key] = child
            stack.append((indent + 2, child))
        else:
            parsed = _parse_scalar(rest)
            # Refuse the silent-misparse case: an unquoted flow-map with
            # unquoted keys ends up as a string that LOOKS like a dict.
            if (isinstance(parsed, str)
                    and parsed.strip().startswith("{")
                    and parsed.strip().endswith("}")):
                raise ValueError(
                    f"config: value for key {key!r} looks like a flow-map "
                    f"with unquoted keys, which this loader does not "
                    f"support. Expand to block style (indented children), "
                    f"or write strict JSON with quoted keys. Line: {raw!r}"
                )
            parent[key] = parsed
    return out


def load(path: str | Path) -> dict:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix in (".json",):
        return json.loads(text)
    return _load_yaml(text)
