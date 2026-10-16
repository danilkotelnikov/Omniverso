"""Write figures/src/design_tokens_G.json: palette G, sampled from the NanoDeNovo paper (IJMS 2025, 26, 9262, Fig. 8).

Fills are exact flat colours of the paper (see palette_check.SAMPLED). Dark text and loop tones are DERIVED: the sampled
colour with its OKLab lightness lowered to 0.46 to 0.52 (same hue and chroma where the sRGB gamut allows), so that text
reaches 4.5:1 on white. Everything derived is listed in PROVENANCE. Run: py -3 -B manuscript/figures/web/make_tokens_G.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import palette_check as P

ROOT = Path(__file__).resolve().parents[1]
S = P.SAMPLED


def to_oklab(h):
    l = P.lin(P.rgb(h))
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
    return m2 @ np.cbrt(m1 @ l)


def from_oklab(lab):
    m2i = np.linalg.inv(np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]]))
    m1i = np.linalg.inv(np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]]))
    l = m1i @ (m2i @ lab) ** 3
    l = np.clip(l, 0, 1)
    s = np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055)
    return "#%02X%02X%02X" % tuple(int(round(x * 255)) for x in s)


def darker(h, L):
    lab = to_oklab(h)
    lab[0] = min(lab[0], L)
    return from_oklab(lab)


def contrast_white(h):
    y = P.lin(P.rgb(h)) @ np.array([0.2126, 0.7152, 0.0722])
    return 1.05 / (y + 0.05)


FAM = {   # family: (fill, edge, note)
    "mint": (S["lightgreen"], S["forest"], "antigen; Fig. 8 humanized pills (light green) with the dark green of the cross-validation box"),
    "rose": (S["salmon"], darker(S["salmon"], 0.52), "binder, heavy chain; Fig. 8 screening tools"),
    "peri": (S["purple"], darker(S["purple"], 0.48), "light chain; Fig. 8 molecular dynamics stage"),
    "apricot": (S["amber"], darker(S["amber"], 0.52), "contact patch; Fig. 7 and Fig. 4 amber and orange"),
    "indigo": (S["navy"], S["navy"], "implemented base model; Fig. 8 design tools (Ig-VAE, ProteinMPNN, tFold-Ab)"),
    "violet": (S["pink"], S["maroon"], "complexes; Fig. 8 pale magenta with the maroon of the evaluation stage"),
    "grey": (S["cream"], "#151515", "neutral cards and modules; Fig. 8 cream pills"),
    "full": ("#FFFFFF", "#151515", "designed, not implemented: white and dashed"),
    # stage families of the paper, for block diagrams
    "green": (S["green"], S["forest"], "stage: humanization / selection (Fig. 8 bright green)"),
    "purple": (S["purple"], darker(S["purple"], 0.48), "stage: molecular dynamics (Fig. 8)"),
    "maroon": (S["maroon"], S["maroon"], "stage: physicochemical evaluation (Fig. 8)"),
    "palemint": (S["palemint"], S["forest"], "data object: scaffolds and sequences (Fig. 8 pale mint)"),
    "palelilac": (S["palelilac"], darker(S["purple"], 0.48), "data object: cross-validated complexes (Fig. 8 pale lilac)"),
    "palepink": (S["palepink"], darker(S["salmon"], 0.52), "data object: screened sets (Fig. 8 pale pink)"),
    "palesky": ("#E9F3F9", S["navy"], "pass or good-region shading (Fig. 4 pale blue box)"),
}
PROVENANCE = {k: {"fill": v[0], "edge": v[1], "note": v[2]} for k, v in FAM.items()}

E = json.loads((ROOT / "src" / "design_tokens_E.json").read_text(encoding="utf-8"))
F3 = json.loads((ROOT / "src" / "design_tokens_F3.json").read_text(encoding="utf-8"))
tok = json.loads(json.dumps(F3))
tok["name"] = "omniverso-design-G-nanodenovo"
tok["note"] = ("G: palette sampled from the NanoDeNovo paper (IJMS 2025, 26, 9262, Fig. 8): navy tools, salmon screening, green selection, purple dynamics, "
               "maroon evaluation, pale mint, cream, lilac and pink data pills. Fills are the sampled values; dark text tones are derived (see provenance). "
               "Remaps design E by hex at build time.")
tok["color"]["family"] = {k: ({"fill": v[0], "edge": v[1], **({"dash": True} if k == "full" else {})}) for k, v in FAM.items()}
tok["color"]["data"] = [S["navy"], darker(S["salmon"], 0.52), S["forest"], darker(S["purple"], 0.48), darker(S["amber"], 0.52), S["maroon"]]
tok["color"]["alias"].update({"cream": "grey", "target": "mint", "antigen": "mint"})
tok["meta"] = {"remapFrom": "design_tokens_E.json", "tag": "G", "source": "NanoDeNovo, IJMS 2025, 26(19), 9262, Figure 8 (stage colours) and Figures 1, 4, 7 (plot colours)"}
tok["meta"]["oiMap"] = {"#0072B2": S["navy"], "#D55E00": FAM["rose"][1], "#009E73": S["forest"], "#56B4E9": "#9DB2DA", "#E69F00": FAM["apricot"][1], "#CC79A7": FAM["peri"][1], "#F0E442": S["amber"]}
tok["provenance"] = PROVENANCE
white_on = [k for k, v in FAM.items() if contrast_white(v[0]) >= 4.4]
dark_on = [k for k in FAM if k not in white_on]
css = tok["css"]
css = css.split(".band.fam-indigo")[0]                # drop F3's white-text rule, rebuilt below
sel = lambda fams: ",".join(f".card.fam-{k} .t,.card.fam-{k} .s,.band.fam-{k} b,.band.fam-{k} span,.bar.fam-{k} b,.state.fam-{k} .t" for k in fams)
css += sel([k for k in white_on if k not in ("full",)]) + "{color:#fff!important}"
css += ",".join(f".stage.fam-{k},.badge.fam-{k}" for k in white_on) + "{color:#fff!important}"
css += ",".join(f".stage.fam-{k},.badge.fam-{k}" for k in dark_on) + "{color:#0A0A0A!important}"
css += ".stage,.badge{border-color:#0A0A0A!important;border-width:.8pt}.card.tool{border-width:1pt}"
tok["css"] = css
tok["render"] = {"silhouette_px": 3.4}
(ROOT / "src" / "design_tokens_G.json").write_text(json.dumps(tok, indent=1, ensure_ascii=False), encoding="utf-8")
print("white text on:", white_on)
for k, v in FAM.items():
    print(f"{k:10s} fill {v[0]} edge {v[1]}  white-contrast(fill) {contrast_white(v[0]):.1f}  text-contrast(edge) {contrast_white(v[1]):.1f}")
core = [FAM[k][0] for k in ("mint", "rose", "peri", "apricot", "indigo", "violet")]
print("core six, min CIEDE2000 over four vision types:", P.min_de(core))
