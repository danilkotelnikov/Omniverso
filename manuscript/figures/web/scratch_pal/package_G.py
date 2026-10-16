"""Copy the palette-G set to the delivery folder under manuscript keys, with contact sheet, palette sheet, notes and tables.
Run: py -3 -B manuscript/figures/web/scratch_pal/package_G.py"""
import shutil
import subprocess
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
DEST = Path(r"C:/Users/danil/OneDrive/Рабочий стол/Omniverso/Omniverso figures (palette G)")
MAP = {  # page key -> manuscript key
    "fig_system_g": "fig_system", "fig_arch_h": "fig_arch", "fig_state_h": "fig_state", "fig_flow_g": "fig_flow",
    "fig_evidence_h": "fig_evidence", "fig_modules_1_h": "fig_modules_1", "fig_landscape_g": "fig_landscape",
    "figS_prob_h": "figS_prob", "figS_guid_i": "figS_guid", "figS_sel_i": "figS_sel",
}
DEST.mkdir(parents=True, exist_ok=True)
for sub in ("notes", "tables"):
    (DEST / sub).mkdir(exist_ok=True)
for page, key in MAP.items():
    for ext in ("pdf", "png"):
        src = WEB / "out" / f"{page}.G.{ext}"
        shutil.copy2(src, DEST / f"{key}.{ext}")
    note = WEB / "notes" / f"{page}.md"
    if note.exists():
        shutil.copy2(note, DEST / "notes" / f"{key}.md")
for t in sorted((WEB / "tables").glob("*")):
    if t.is_file():
        shutil.copy2(t, DEST / "tables" / t.name)
shutil.copy2(WEB / "scratch_pal" / "palette_G_from_NanoDeNovo.png", DEST / "_palette_G_from_NanoDeNovo.png")
for rv in ("REVIEW-H1.md", "REVIEW-H2.md"):
    p = WEB.parents[1] / "ledger" / "figure-research" / rv
    if p.exists():
        shutil.copy2(p, DEST / "notes" / rv)
subprocess.run([sys.executable, "-B", str(WEB / "scratch_pal" / "contact_sheet.py"), str(DEST / "_contact_sheet.png"), *MAP.keys()], check=True)
print("packaged", len(MAP), "figures to", DEST)
