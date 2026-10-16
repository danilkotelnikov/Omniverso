"""Copy the figure workspace (source and finished palette-G outputs, no caches, no scratch, no node_modules) into a clone of the GitHub repo.
Run: py -3 -B stage_for_github.py <clone-root>"""
import shutil
import sys
from pathlib import Path

SRC = Path(r"C:/Users/danil/omniverso-work/repo/manuscript")
DST = Path(sys.argv[1]) / "manuscript"
W = SRC / "figures" / "web"
SKIP_DIRS = {"__pycache__", "node_modules", "scratch", ".cx.lock"}
n = 0


def cp(src: Path, dst: Path):
    global n
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    n += 1


def tree(sub: str, pattern="*", recurse=False):
    base = W / sub
    it = base.rglob(pattern) if recurse else base.glob(pattern)
    for p in sorted(it):
        if p.is_file() and not (set(p.relative_to(W).parts) & SKIP_DIRS) and p.suffix != ".log":
            cp(p, DST / "figures" / "web" / p.relative_to(W))


for name in ("build.mjs", "qa_fig.py", "palette_check.py", "make_tokens_G.py", "plots_common.py", "package.json", "package-lock.json",
             "BRIEF-E.md", "BRIEF-G.md", "BRIEF-H.md", "STATUS-E.md"):
    if (W / name).exists():
        cp(W / name, DST / "figures" / "web" / name)
tree("kit")
tree("plots")
tree("figs")
tree("notes")
tree("tables")
for p in sorted((W / "struct").glob("*")):
    if p.is_file() and p.suffix in {".py", ".md", ".sh"}:
        cp(p, DST / "figures" / "web" / "struct" / p.name)
for p in sorted((W / "struct" / "out_G").glob("*")):
    if p.is_file() and (p.name.endswith("_t.png") or p.suffix == ".json"):
        cp(p, DST / "figures" / "web" / "struct" / "out_G" / p.name)
FINAL = ["fig_system_g", "fig_flow_g", "fig_arch_h", "fig_state_h", "fig_evidence_h", "fig_modules_1_h", "fig_landscape_g", "figS_prob_h", "figS_guid_i", "figS_sel_i"]
for k in FINAL:
    for ext in ("pdf", "png"):
        q = W / "out" / f"{k}.G.{ext}"
        if q.exists():
            cp(q, DST / "figures" / "web" / "out" / q.name)
for name in ("palette_sheet.py", "contact_sheet.py", "package_G.py", "redact.py", "stage_for_github.py"):
    if (W / "scratch_pal" / name).exists():
        cp(W / "scratch_pal" / name, DST / "figures" / "web" / "scratch_pal" / name)
for p in sorted((SRC / "figures" / "src").glob("*")):
    if p.is_file() and (p.suffix in {".json", ".py"}):
        cp(p, DST / "figures" / "src" / p.name)
cp(SRC / "ledger" / "FIGURE-GRAMMAR.md", DST / "ledger" / "FIGURE-GRAMMAR.md")
for p in sorted((SRC / "ledger" / "figure-research").glob("*.md")):
    cp(p, DST / "ledger" / "figure-research" / p.name)
print("copied", n, "files to", DST)
