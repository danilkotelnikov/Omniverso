"""Helpers for the plot layer of a web figure.

A web figure is an HTML page of fixed size in millimetres. Data plots stay matplotlib: draw them on a
transparent canvas of the same size as the page (new_plot_canvas), save the SVG under web/plots/<key>.svg
(save_plot_layer) and include it in the page with  <!--INLINE_SVG ../plots/<key>.svg-->  inside the .fig element.
The kit draws schematics, panel letters and labels on top at the same millimetre coordinates.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import omni_style as O  # noqa: E402

PLOTS = HERE / "plots"


def new_plot_canvas(width_mm: float, height_mm: float):
    """Figure and a millimetre axes (origin bottom-left) with a transparent background."""
    fig, cv = O.new_canvas(width_mm, height_mm)
    fig.patch.set_alpha(0.0)
    return fig, cv


def save_plot_layer(fig, key: str) -> Path:
    """Write web/plots/<key>.svg (text kept as text, transparent background) and close the figure."""
    import matplotlib.pyplot as plt

    PLOTS.mkdir(exist_ok=True)
    out = PLOTS / f"{key}.svg"
    fig.savefig(out, format="svg", transparent=True)
    plt.close(fig)
    return out
