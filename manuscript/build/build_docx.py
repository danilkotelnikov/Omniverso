"""Build the Word files from the assembled Markdown.

Usage: py -3 manuscript/build/build_docx.py [main|supp] [--no-assemble] [--draft] [--finalize]

  main -> manuscript/build/out/Omniverso manuscript.docx
  supp -> manuscript/build/out/Omniverso supplementary information.docx

--finalize opens the result in Word (COM), updates every field (contents, figure and table lists,
cross-references), saves, and exports a PDF next to it.
No network. Writes only under manuscript/build/out.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MS = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

import docx_post  # noqa: E402
from docx_post import Registry, post_process  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
REF_DOC = HERE / "reference.docx"

DOCS = {
    "main": dict(md="manuscript.md", name="Omniverso manuscript.docx",
                 title="Omniverso: partially latent flow matching for de novo antibody and nanobody design",
                 subject="Thesis-structured manuscript (IMRaD): introduction, materials and methods; results and conclusions pending",
                 keywords="Omniverso, antibody design, nanobody, flow matching, in silico",
                 registry=lambda: Registry()),
    "main-ru": dict(md="manuscript-ru.md", name="Omniverso manuscript (RU).docx",
                    title="Omniverso: частично латентное согласование потоков для de novo дизайна антител и нанотел",
                    subject="Рукопись по схеме IMRaD: введение, материалы и методы; результаты и выводы не заполнены",
                    keywords="Omniverso, дизайн антител, нанотела, согласование потоков",
                    registry=lambda: Registry(fig_word="Рисунок", tab_word="Таблица"), sec_word="Раздел "),
    "supp-ru": dict(md="supplementary-information-ru.md", name="Omniverso supplementary information (RU).docx",
                    title="Omniverso: дополнительные материалы",
                    subject="Математика, таблицы данных, протокол оценки, журнал запуска, код и вычислительный бюджет",
                    keywords="Omniverso, дополнительные материалы, код",
                    registry=lambda: Registry(fig_word="Рисунок", fig_prefix="S", tab_word="Таблица", tab_prefix="S"),
                    sec_word="Раздел "),
    "supp": dict(md="supplementary-information.md", name="Omniverso supplementary information.docx",
                 title="Omniverso: supplementary information",
                 subject="Supplementary mathematics, tables, code and reproducibility record",
                 keywords="Omniverso, supplementary information, code, reproducibility",
                 registry=lambda: Registry(fig_word="Supplementary Figure", fig_prefix="S",
                                           tab_word="Supplementary Table", tab_prefix="S")),
}


def build(kind: str, assemble: bool, draft: bool, finalize: bool) -> Path:
    cfg = DOCS[kind]
    if assemble:
        cmd = [sys.executable, "-B", str(HERE / "assemble.py"), kind] + (["--draft"] if draft else [])
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        print(r.stdout, end="")
        if r.returncode:
            print(r.stderr)
            raise SystemExit(r.returncode)
    docx_post.STRICT_REFS = not draft
    docx_post.SEC_WORD = cfg.get("sec_word", "Section ")
    docx_post.NUM_PREFIX = "S" if kind.startswith("supp") else ""
    md = MS / cfg["md"]
    raw = OUT / (md.stem + "_raw.docx")
    dst = OUT / cfg["name"]
    r = subprocess.run(
        ["pandoc", str(md), "-f", "markdown-smart+pipe_tables+fenced_divs+tex_math_dollars", "-o", str(raw),
         "--reference-doc=" + str(REF_DOC), "--resource-path=" + str(MS / "figures") + ";" + str(MS),
         "--highlight-style=pygments"] + (["--shift-heading-level-by=-1"] if kind.startswith("supp") else []),
        capture_output=True, text=True, encoding="utf-8")
    print("pandoc rc", r.returncode, r.stderr[:2000])
    assert r.returncode == 0
    stats = post_process(str(raw), str(dst), title=cfg["title"], subject=cfg["subject"],
                         author="D. Kotelnikov", keywords=cfg["keywords"], registry=cfg["registry"]())
    print(stats)
    rec = {"output": dst.name, "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "stats": stats,
           "markdown_sha256": hashlib.sha256(md.read_bytes()).hexdigest()}
    (OUT / (dst.stem + ".build.json")).write_text(json.dumps(rec, indent=1), encoding="utf-8")
    if finalize:
        subprocess.run([sys.executable, "-B", str(HERE / "finalize_docx.py"), str(dst)], check=True)
    return dst


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    kind = args[0] if args else "main"
    build(kind, "--no-assemble" not in sys.argv, "--draft" in sys.argv, "--finalize" in sys.argv)
