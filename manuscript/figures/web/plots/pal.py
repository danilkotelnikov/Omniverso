"""Palette G for the matplotlib plot layers (sampled from the NanoDeNovo paper; tokens in figures/src/design_tokens_G.json).

    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
    from pal import FILL, EDGE, DATA, INK, SUB, RULE, mix

FILL["rose"], EDGE["rose"], and so on, for every family of the tokens file (mint = antigen, rose = binder or heavy chain, peri = light chain,
apricot = contact patch, indigo = base model, violet = complexes, grey = cream cards, green, purple, maroon, palemint, palelilac, palepink).
DATA is the ordered categorical list for lines and markers on white: navy, dark salmon, forest green, dark purple, dark amber, maroon.
A heat map ramp: RAMP = white to palelilac to navy. Do not use Okabe-Ito colours any more.
"""
from __future__ import annotations

import json
from pathlib import Path

_TOK = json.loads((Path(__file__).resolve().parents[2] / "src" / "design_tokens_G.json").read_text(encoding="utf-8"))
_C = _TOK["color"]
FILL = {k: v["fill"] for k, v in _C["family"].items()}
EDGE = {k: v["edge"] for k, v in _C["family"].items()}
DATA = list(_C["data"])
INK, SUB, RULE, LINE = _C["ink"], _C["sub"], _C["rule"], _C["line"]
RAMP = ["#FFFFFF", FILL["palelilac"], FILL["indigo"]]


def mix(a: str, b: str, t: float = 0.5) -> str:
    """Mix two #rrggbb colours: t = 0 gives a, t = 1 gives b."""
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02X" % round(x + (y - x) * t) for x, y in zip(pa, pb))
