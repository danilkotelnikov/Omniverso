#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract Omniverso-production-10.5-latex.pdf into per-chapter markdown.

Design rules (fixed before any code was written; see
`.omniverso/decisions.jsonl` for the phase-1 entry):

* Source of truth is the PDF, not the sibling .txt: pypdfium2 resolves
  fi/ffi/ff ligatures correctly, so the ligature-damage baseline is 0.
* Every U+FFFE discretionary-hyphen pair is resolved from the
  pre-computed table (492 pairs). Any pair not in the table falls back
  to /usr/share/dict lookup with the same rule and is RECORDED.
* Headings come from the 523-entry outline, mapped 0/1/2 -> H1/H2/H3.
* Page furniture (running headers, page-number footers, form feeds) is
  detected and stripped by measured pattern, not by y-cutoff heuristic.
* Paragraph reconstruction: pypdfium2's ``get_text_range`` emits one
  line per visual PDF line. We join lines within a paragraph and start
  a new paragraph whenever the vertical gap between two consecutive
  lines exceeds a per-page threshold derived from the line height.
* Where a formula is unrecoverable (LaTeX math delimiters and private-
  use glyphs pypdfium2 can't map), we emit a paragraph-level HTML
  comment rather than inventing LaTeX or silently dropping content.

The extractor writes one file per level-0 chapter to
`.omniverso/extracted-10.5/NN-slug.md` and an `index.json` with per-
chapter word counts, heading counts, unrecoverable-equation counts and
the fallback hyphen decisions for later audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import pypdfium2 as pdfium


# ---------- paths ----------

REPO = Path("/media/user2/9f71258a-7618-4107-9791-4b57b4b45af0/Omniverso")
PDF = REPO / "Omniverso-production-10.5-latex.pdf"
HYPHEN_TABLE = Path(
    "/home/user2/.claude-science/orgs/a6f57d34-f450-4c89-a214-0100321dbb34"
    "/artifacts/proj_4ec203f28e3d/64f0c640-720b-4b69-97ac-5f7b578e19eb"
    "/vae96be88_omni105-hyphen-resolution.json"
)
DEFAULT_OUT = REPO / ".omniverso" / "extracted-10.5"
DICT_PATHS = (Path("/usr/share/dict/american-english"),
              Path("/usr/share/dict/british-english"))


# ---------- constants derived from Phase-0 analysis ----------

# Front matter (title, TOC, LoF, LoT) precedes the first level-0 chapter
# opener at page index 15 (PDF page 16). We do not extract front matter.
FRONT_MATTER_END = 15  # exclusive upper bound of front-matter pages

# The bad-math glyphs pypdfium2 cannot map. These are (1) low control
# codes used as LaTeX math brackets by the pdftex glyph substitution
# and (2) Adobe private-use area characters used for large delimiters.
BAD_MATH_LOW = set(range(0x01, 0x20)) - {0x09, 0x0A, 0x0C, 0x0D}
BAD_MATH_PUA = set(range(0xF800, 0xF900))  # observed range on 10.5
BAD_MATH_CHARS = frozenset(chr(c) for c in (BAD_MATH_LOW | BAD_MATH_PUA))

DISCRETIONARY_HYPHEN = "\ufffe"  # pypdfium2's stand-in for LaTeX \-
FORM_FEED = "\x0c"


# ---------- outline / TOC ----------

def load_outline(doc: pdfium.PdfDocument) -> list[dict]:
    """Return the 523-entry outline as `[{level, page_index, title}]`."""
    outline = []
    for bm in doc.get_toc(max_depth=15):
        dest = bm.get_dest()
        pidx = dest.get_index() if dest is not None else None
        outline.append({
            "level": bm.level,
            "page_index": pidx,
            "title": bm.get_title(),
        })
    return outline


def chapter_ranges(outline: list[dict], n_pages: int) -> list[dict]:
    """Compute (start, end) page indices for each level-0 chapter."""
    lvl0 = [i for i, o in enumerate(outline) if o["level"] == 0]
    chapters = []
    for idx, i in enumerate(lvl0):
        start = outline[i]["page_index"]
        # end is the page_index of the NEXT level-0, or n_pages
        end = (outline[lvl0[idx + 1]]["page_index"]
               if idx + 1 < len(lvl0) else n_pages)
        title = outline[i]["title"]
        # subheadings that fall inside this chapter
        sub_start = i + 1
        sub_end = lvl0[idx + 1] if idx + 1 < len(lvl0) else len(outline)
        subs = [
            {"level": outline[j]["level"],
             "page_index": outline[j]["page_index"],
             "title": outline[j]["title"]}
            for j in range(sub_start, sub_end)
        ]
        chapters.append({
            "index": idx + 1,
            "title": title,
            "start": start,
            "end": end,
            "subs": subs,
        })
    return chapters


def slugify(text: str) -> str:
    """Filesystem-safe slug for a chapter title.

    ASCII letters lowered, everything else replaced with '-'.  Multiple
    dashes collapsed. Result truncated to 60 chars.
    """
    s = unicodedata.normalize("NFKD", text)
    s = s.encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60] or "untitled"


# ---------- hyphen resolution table ----------

@dataclass
class HyphenTable:
    lookup: dict[tuple[str, str], dict]
    dict_words: set[str]
    fallbacks: list[dict] = field(default_factory=list)

    @classmethod
    def load(cls) -> "HyphenTable":
        data = json.loads(HYPHEN_TABLE.read_text(encoding="utf-8"))
        lookup = {(p["a"], p["b"]): p for p in data["pairs"]}
        words = set()
        for dp in DICT_PATHS:
            if dp.exists():
                words.update(w.strip().lower()
                             for w in dp.read_text(encoding="utf-8",
                                                   errors="ignore").splitlines()
                             if w.strip())
        return cls(lookup=lookup, dict_words=words)

    def resolve(self, a: str, b: str) -> str:
        """Return the resolved string for `a\ufffeb`.

        Uses the pre-computed table when present. Otherwise applies the
        same rule as Phase-0: solid form wins if it's in /usr/share/dict,
        else emit a hyphen. Fallback decisions are recorded in
        `self.fallbacks` so they can be audited.
        """
        key = (a, b)
        entry = self.lookup.get(key)
        if entry is not None:
            return entry["result"]
        solid = (a + b).lower()
        if solid in self.dict_words:
            decision = "join"
            result = a + b
        else:
            decision = "hyphen"
            result = f"{a}-{b}"
        self.fallbacks.append({
            "a": a, "b": b, "decision": decision, "result": result,
        })
        return result

    def apply(self, text: str) -> str:
        """Replace every `A\ufffeB` in `text` with the resolved token."""
        if DISCRETIONARY_HYPHEN not in text:
            return text
        # A discretionary hyphen sits between two "word" fragments —
        # letters, digits, apostrophes.  We match greedy word chunks on
        # each side and stitch them back together.  Everything not part
        # of the two fragments is preserved.
        return _HYPHEN_RE.sub(
            lambda m: self.resolve(m.group("a"), m.group("b")), text
        )


_HYPHEN_RE = re.compile(
    r"(?P<a>[A-Za-z][A-Za-z0-9']*)\ufffe(?P<b>[A-Za-z0-9][A-Za-z0-9']*)"
)


# ---------- per-page line extraction ----------

@dataclass
class Line:
    text: str
    top: float
    bot: float
    x0: float
    x1: float
    y_mid: float
    page: int  # 1-based PDF page number

    @property
    def font_height(self) -> float:
        return self.top - self.bot


def extract_page_lines(page: pdfium.PdfPage, page_num: int) -> list[Line]:
    """Return one `Line` per visual line on `page`, in reading order."""
    tp = page.get_textpage()
    n = tp.count_chars()
    out: list[Line] = []
    cur_text: list[str] = []
    cur_boxes: list[tuple[float, float, float, float]] = []

    def flush():
        if not cur_text and not cur_boxes:
            return
        text = "".join(cur_text)
        if cur_boxes:
            top = max(b[3] for b in cur_boxes)
            bot = min(b[1] for b in cur_boxes)
            x0 = min(b[0] for b in cur_boxes)
            x1 = max(b[2] for b in cur_boxes)
        else:
            top = bot = x0 = x1 = 0.0
        out.append(Line(text=text, top=top, bot=bot, x0=x0, x1=x1,
                        y_mid=(top + bot) / 2, page=page_num))

    for i in range(n):
        ch = tp.get_text_range(i, 1)
        if ch == "\r":
            continue
        if ch == "\n":
            flush()
            cur_text.clear()
            cur_boxes.clear()
            continue
        cur_text.append(ch)
        box = tp.get_charbox(i)
        if box != (0, 0, 0, 0):
            cur_boxes.append(box)
    flush()
    tp.close()
    return out


# ---------- page-furniture removal ----------

# Running header: "N.M. Title 8" or "N.M.K. Title 8"
_RUNNING_HEADER_RE = re.compile(r"^\d+(?:\.\d+)*\.\s+.+\s+\d+$")
# Chapter-numbered header (rare): "2 Chapter Title 8"
_CHAPTER_HEADER_RE = re.compile(r"^\d+\s+\S.+\s+\d+$")
# Bare page number
_BARE_NUM_RE = re.compile(r"^\d+$")


def strip_page_furniture(lines: list[Line], is_chapter_opener: bool
                         ) -> tuple[list[Line], dict]:
    """Return (lines_without_furniture, stripped_summary)."""
    stripped = {"header": 0, "footer": 0, "bare_first": 0, "form_feed": 0}

    # Form-feed characters
    cleaned = []
    for L in lines:
        if FORM_FEED in L.text:
            stripped["form_feed"] += L.text.count(FORM_FEED)
            L = Line(
                text=L.text.replace(FORM_FEED, ""),
                top=L.top, bot=L.bot, x0=L.x0, x1=L.x1,
                y_mid=L.y_mid, page=L.page,
            )
        cleaned.append(L)

    if not cleaned:
        return cleaned, stripped

    # First line: strip if running header, or bare-page-num for the
    # unnumbered-header pages (Original source / Stored extraction).
    # Chapter openers never have a running header — their first line
    # is the chapter title.
    first = cleaned[0].text.strip()
    if not is_chapter_opener:
        if _RUNNING_HEADER_RE.match(first) or _CHAPTER_HEADER_RE.match(first):
            stripped["header"] += 1
            cleaned = cleaned[1:]
        elif _BARE_NUM_RE.match(first):
            stripped["bare_first"] += 1
            cleaned = cleaned[1:]

    if not cleaned:
        return cleaned, stripped

    # Last line: strip if a bare page number.
    last = cleaned[-1].text.strip()
    if _BARE_NUM_RE.match(last):
        stripped["footer"] += 1
        cleaned = cleaned[:-1]

    return cleaned, stripped


# ---------- heading detection ----------

def normalise_for_match(s: str) -> str:
    """Loose match key: lowercase alphanumerics only."""
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s


def compile_headings(chapter: dict) -> list[dict]:
    """Prepare heading match keys and levels for a chapter."""
    headings = []
    # H1 (chapter title itself)
    headings.append({
        "level": 1,
        "title": chapter["title"],
        "page_index": chapter["start"],
        "key": normalise_for_match(chapter["title"]),
        "matched": False,
    })
    # H2 and H3
    for sub in chapter["subs"]:
        headings.append({
            "level": sub["level"] + 1,  # outline 1 -> H2, outline 2 -> H3
            "title": sub["title"],
            "page_index": sub["page_index"],
            "key": normalise_for_match(sub["title"]),
            "matched": False,
        })
    return headings


_NUM_PREFIX_RE = re.compile(r"^(?P<num>\d+(?:\.\d+)*)\s+(?P<rest>.+)$")


def is_heading_line(line_text: str, heading: dict) -> bool:
    """Does `line_text` open the heading title?

    LaTeX rendered every heading in this PDF as "N", "N.M ", or "N.M.K "
    followed by the title text.  We strip that numeric prefix and
    require an EXACT normalised equality between the remainder and the
    heading's registered title.  A line with no numeric prefix is
    treated as a body line and rejected — this discriminates a real
    heading from a body sentence that contains the same words
    ("post-decode evaluation targets" ~ "5.7 Evaluation") or from a
    table row that begins with the H3 title ("Packed state and master
    clock ..." ~ "Packed state").
    """
    if not heading["key"]:
        return False
    stripped = line_text.strip()
    m = _NUM_PREFIX_RE.match(stripped)
    if m is None:
        return False
    rest_key = normalise_for_match(m.group("rest"))
    if rest_key == heading["key"]:
        return True
    # Allow a very short trailing tail (e.g., a colon, or one glyph
    # pypdfium2 added at end).
    if rest_key.startswith(heading["key"]) \
            and (len(rest_key) - len(heading["key"])) <= 3:
        return True
    return False


# ---------- paragraph reconstruction ----------

@dataclass
class Block:
    kind: str  # 'h1' | 'h2' | 'h3' | 'p' | 'equation_unrecoverable'
    text: str
    pages: list[int]


def _median_gap(lines: list[Line]) -> float:
    """Median inter-line gap on a set of body lines."""
    if len(lines) < 2:
        return 12.0
    gaps = sorted(lines[i].bot - lines[i + 1].top for i in range(len(lines) - 1))
    return gaps[len(gaps) // 2]


def reconstruct_chapter(chapter: dict, doc: pdfium.PdfDocument,
                        hyphen: HyphenTable) -> tuple[list[Block], dict]:
    """Turn the chapter's pages into a list of blocks."""
    headings = compile_headings(chapter)
    blocks: list[Block] = []
    metrics = Counter()

    # Collect all lines from every page in the chapter, tagged with page.
    all_lines: list[Line] = []
    strip_totals = Counter()
    for pi in range(chapter["start"], chapter["end"]):
        raw = extract_page_lines(doc[pi], pi + 1)
        cleaned, strip = strip_page_furniture(
            raw, is_chapter_opener=(pi == chapter["start"])
        )
        for k, v in strip.items():
            strip_totals[k] += v
        all_lines.extend(cleaned)

    if not all_lines:
        metrics["empty_chapter"] = 1
        return blocks, {"strip": dict(strip_totals), "metrics": dict(metrics)}

    # Merge chapter-title multi-line wrap (e.g., "10 Immunoglobulin Contract
    # and Nanobody\nConstraints") into one line so heading matching works.
    # A wrap is: two consecutive heading-font lines (fh > 14 pt) on the
    # SAME page whose font sizes are within 30% of each other and that
    # sit next to each other vertically.  The font-height gate discards
    # body paragraphs that happen to contain one outsized glyph (fh
    # inflated to ~24 by a stray inline character) — those never have
    # a partner of similar size directly below them.  We also require
    # the continuation to be short (<= 4 tokens): every real wrapped
    # heading we observed on this PDF ends with a single trailing word
    # ("revision", "Constraints", "Alternatives", "Channels",
    # "Qualification").
    merged: list[Line] = []
    i = 0
    while i < len(all_lines):
        cur = all_lines[i]
        if cur.font_height > 14.0:
            j = i + 1
            parts = [cur.text]
            top = cur.top
            bot = cur.bot
            x0 = cur.x0
            x1 = cur.x1
            while j < len(all_lines):
                nxt = all_lines[j]
                gap = bot - nxt.top
                same_page = nxt.page == cur.page
                similar_font = 0.7 * cur.font_height <= nxt.font_height \
                               <= 1.3 * cur.font_height
                small_gap = -5.0 < gap < 15.0
                short_cont = len(nxt.text.split()) <= 4
                if not (nxt.font_height > 14.0 and same_page
                        and similar_font and small_gap and short_cont):
                    break
                parts.append(nxt.text.strip())
                bot = min(bot, nxt.bot)
                x0 = min(x0, nxt.x0)
                x1 = max(x1, nxt.x1)
                j += 1
            merged.append(Line(
                text=" ".join(p.strip() for p in parts if p.strip()),
                top=top, bot=bot, x0=x0, x1=x1,
                y_mid=(top + bot) / 2, page=cur.page,
            ))
            i = j
        else:
            merged.append(cur)
            i += 1
    all_lines = merged

    # Classify each line: heading vs body.  Headings are found by
    # scanning `headings` in outline order; each heading is matched at
    # most once.
    line_kind: list[str | None] = [None] * len(all_lines)
    line_heading: list[dict | None] = [None] * len(all_lines)
    heading_cursor = 0

    # For each line, look ahead a small window of pending headings and
    # match the FIRST one whose title is contained in the line.  The
    # window is bounded (we never rewind), so the outer loop is O(n_lines).
    LOOKAHEAD = 3  # allow small out-of-order tolerance
    for idx, L in enumerate(all_lines):
        # Note: we deliberately do NOT auto-skip headings whose declared
        # page is behind us — any that fail to match are recorded in the
        # unmatched-headings report.  The cursor only advances when the
        # LOOKAHEAD loop below finds a real match.
        for offset in range(min(LOOKAHEAD, len(headings) - heading_cursor)):
            h = headings[heading_cursor + offset]
            if L.page - 1 < h["page_index"]:
                break  # heading is still ahead; wait
            if is_heading_line(L.text, h):
                line_kind[idx] = f"h{h['level']}"
                line_heading[idx] = h
                h["matched"] = True
                # Everything strictly before this becomes permanently
                # unmatched (recorded honestly in the summary).
                heading_cursor = heading_cursor + offset + 1
                break

    # Group non-heading lines into paragraphs by y-gap.  We recompute
    # the paragraph threshold per page from the median body line gap.
    from collections import defaultdict
    lines_by_page: dict[int, list[int]] = defaultdict(list)
    for idx, L in enumerate(all_lines):
        lines_by_page[L.page].append(idx)

    page_gap_threshold: dict[int, float] = {}
    for pg, idxs in lines_by_page.items():
        body_lines = [all_lines[j] for j in idxs
                      if line_kind[j] is None and all_lines[j].font_height <= 14]
        med = _median_gap(body_lines) if len(body_lines) >= 3 else 4.5
        # A paragraph break is a gap noticeably larger than typical.
        # Empirically the median body gap is ~ -5 to +4 pt (baseline-to-top
        # of next). Paragraph breaks are >= ~13 pt.
        page_gap_threshold[pg] = med + 8.0 if med > 0 else 8.0

    # Now walk lines and emit blocks.
    para_buf: list[str] = []
    para_pages: list[int] = []
    para_has_bad_math = False
    prev_line: Line | None = None

    def flush_para():
        nonlocal para_buf, para_pages, para_has_bad_math
        if not para_buf:
            return
        text = " ".join(s.strip() for s in para_buf if s.strip())
        text = hyphen.apply(text)
        # Normalise multiple internal spaces.
        text = re.sub(r"\s+", " ", text).strip()
        pages_uniq = sorted(set(para_pages))
        if para_has_bad_math:
            metrics["unrecoverable_equations"] += 1
            first_pg = pages_uniq[0]
            note = (f"<!-- EQUATION: unrecoverable from PDF, "
                    f"see p.{first_pg} -->")
            # Emit BOTH the salvage text (with the bad chars replaced
            # by U+FFFD, so counts stay honest) AND the marker.
            salvaged = "".join(
                ch if ch not in BAD_MATH_CHARS else "\ufffd" for ch in text
            )
            blocks.append(Block(kind="equation_unrecoverable",
                                text=f"{note}\n{salvaged}",
                                pages=pages_uniq))
        else:
            blocks.append(Block(kind="p", text=text, pages=pages_uniq))
        para_buf = []
        para_pages = []
        para_has_bad_math = False

    for idx, L in enumerate(all_lines):
        kind = line_kind[idx]
        h = line_heading[idx]
        if kind and kind.startswith("h"):
            flush_para()
            blocks.append(Block(
                kind=kind,
                text=hyphen.apply(re.sub(r"\s+", " ",
                                         h["title"] if kind == "h1" else L.text)
                                  ).strip(),
                pages=[L.page],
            ))
            prev_line = L
            continue
        # Body line: decide whether to start a new paragraph.
        if prev_line is None:
            new_para = True
        elif prev_line.page != L.page:
            # Cross-page: only start a new paragraph if the previous
            # page ended near its bottom OR the new line's font differs.
            # Simplification: check if prev line looks like paragraph
            # end (short line, ends with '.', '!', '?', ':', ';') and
            # the new line starts sentence-cased or bullet -> break.
            prev_short = (prev_line.x1 - prev_line.x0) < 380.0
            ends_terminally = prev_line.text.rstrip().endswith(
                (".", "!", "?", ":", ";", ")", "]", "\""))
            starts_bullet = L.text.lstrip().startswith(("• ", "· "))
            new_para = starts_bullet or (prev_short and ends_terminally)
        else:
            gap = prev_line.bot - L.top
            thr = page_gap_threshold.get(L.page, 8.0)
            new_para = gap > thr
            if not new_para:
                # bullets always start a new paragraph
                if L.text.lstrip().startswith(("• ", "· ")):
                    new_para = True
        if new_para:
            flush_para()
        if any(ch in BAD_MATH_CHARS for ch in L.text):
            para_has_bad_math = True
        para_buf.append(L.text)
        para_pages.append(L.page)
        prev_line = L

    flush_para()

    # Record unmatched TOC headings (we still list them; extractor MUST
    # NOT invent content).
    unmatched = [h for h in headings if not h["matched"]]
    if unmatched:
        metrics["unmatched_headings"] = len(unmatched)

    return blocks, {
        "strip": dict(strip_totals),
        "metrics": dict(metrics),
        "headings_total": len(headings),
        "headings_unmatched": [h["title"] for h in unmatched],
    }


# ---------- markdown emission ----------

def blocks_to_markdown(blocks: list[Block], chapter: dict) -> str:
    """Serialise blocks to markdown with page comments."""
    lines: list[str] = []
    # A single "source" comment at the very top gives the page range.
    lines.append(
        f"<!-- source: Omniverso-production-10.5-latex.pdf "
        f"pages {chapter['start'] + 1}-{chapter['end']} "
        f"(chapter {chapter['index']}) -->"
    )
    lines.append("")
    for b in blocks:
        pg_hint = (f"<!-- p.{b.pages[0]} -->"
                   if len(b.pages) == 1
                   else f"<!-- p.{b.pages[0]}-{b.pages[-1]} -->")
        if b.kind == "h1":
            lines.append(pg_hint)
            lines.append(f"# {b.text}")
            lines.append("")
        elif b.kind == "h2":
            lines.append(pg_hint)
            lines.append(f"## {b.text}")
            lines.append("")
        elif b.kind == "h3":
            lines.append(pg_hint)
            lines.append(f"### {b.text}")
            lines.append("")
        elif b.kind == "equation_unrecoverable":
            lines.append(pg_hint)
            lines.append(b.text)
            lines.append("")
        else:  # 'p'
            lines.append(pg_hint)
            # Escape a leading '# ' or '## ' etc. so that a body
            # paragraph beginning with a shell-comment (chapter 17's
            # illustrative command inventory is the observed case)
            # does not turn into a spurious markdown heading when the
            # file is re-parsed.
            text = b.text
            if re.match(r"^#{1,6}(\s|$)", text):
                text = "\\" + text
            lines.append(text)
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# ---------- driver ----------

def word_count(text: str) -> int:
    """PDF-agnostic word count: contiguous non-whitespace runs.

    Matches the "pypdfium2 raw" measurement in Phase-0 (130 029 words on
    the entire PDF), so the reconciliation numbers are directly
    comparable.
    """
    return len(text.split())


def raw_pdf_words(doc: pdfium.PdfDocument) -> tuple[int, int, dict]:
    """Return (total, front_matter, per-chapter dict of raw word counts).

    Front-matter pages are those before FRONT_MATTER_END.  Per-chapter
    counts sum the raw ``get_text_range`` of the pages inside each
    chapter range.  These are the numbers Phase-0's 130 029 was drawn
    from.
    """
    outline = load_outline(doc)
    chapters = chapter_ranges(outline, len(doc))
    per_chapter = {}
    total = 0
    fm = 0
    for pi in range(len(doc)):
        tp = doc[pi].get_textpage()
        txt = tp.get_text_range()
        tp.close()
        w = word_count(txt)
        total += w
        if pi < FRONT_MATTER_END:
            fm += w
    for ch in chapters:
        w = 0
        for pi in range(ch["start"], ch["end"]):
            tp = doc[pi].get_textpage()
            txt = tp.get_text_range()
            tp.close()
            w += word_count(txt)
        per_chapter[ch["index"]] = w
    return total, fm, per_chapter


def extract_all(out_dir: Path) -> dict:
    """Extract the whole PDF; return the summary dict for VALIDATION."""
    doc = pdfium.PdfDocument(str(PDF))
    outline = load_outline(doc)
    chapters = chapter_ranges(outline, len(doc))
    hyphen = HyphenTable.load()

    out_dir.mkdir(parents=True, exist_ok=True)

    raw_total, raw_front, raw_per_chapter = raw_pdf_words(doc)

    index = {
        "source_pdf": str(PDF.name),
        "source_pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
        "pdf_pages": len(doc),
        "outline_entries": len(outline),
        "front_matter_pages": FRONT_MATTER_END,
        "raw_pdf_words": {
            "total": raw_total,
            "front_matter": raw_front,
            "chapters": raw_per_chapter,
        },
        "chapters": [],
    }

    total_words_out = 0
    total_unrecoverable_eq = 0
    total_ufffe_residual = 0

    for ch in chapters:
        blocks, info = reconstruct_chapter(ch, doc, hyphen)
        md = blocks_to_markdown(blocks, ch)
        residual = md.count(DISCRETIONARY_HYPHEN)
        total_ufffe_residual += residual
        words = word_count(md)
        total_words_out += words
        eq_unrec = sum(1 for b in blocks if b.kind == "equation_unrecoverable")
        total_unrecoverable_eq += eq_unrec

        slug = slugify(ch["title"])
        fname = f"{ch['index']:02d}-{slug}.md"
        (out_dir / fname).write_text(md, encoding="utf-8")

        index["chapters"].append({
            "index": ch["index"],
            "title": ch["title"],
            "slug": slug,
            "file": fname,
            "start_page": ch["start"] + 1,
            "end_page": ch["end"],  # inclusive last physical page
            "n_pages": ch["end"] - ch["start"],
            "raw_pdf_words": raw_per_chapter[ch["index"]],
            "extracted_words": words,
            "blocks": len(blocks),
            "headings": sum(1 for b in blocks if b.kind.startswith("h")),
            "paragraphs": sum(1 for b in blocks if b.kind == "p"),
            "unrecoverable_equations": eq_unrec,
            "residual_ufffe": residual,
            "strip": info["strip"],
            "headings_total": info["headings_total"],
            "headings_unmatched": info["headings_unmatched"],
        })

    index["totals"] = {
        "extracted_words": total_words_out,
        "unrecoverable_equations": total_unrecoverable_eq,
        "residual_ufffe": total_ufffe_residual,
        "hyphen_pairs_in_table": len(hyphen.lookup),
        "hyphen_fallback_decisions": len(hyphen.fallbacks),
    }
    index["hyphen_fallbacks"] = hyphen.fallbacks

    (out_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return index


# ---------- CLI ----------

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT,
                    help="Output directory (default: %(default)s)")
    args = ap.parse_args(argv)
    summary = extract_all(args.out)
    print(json.dumps({
        "chapters": len(summary["chapters"]),
        "total_words_extracted": summary["totals"]["extracted_words"],
        "raw_pdf_words_total": summary["raw_pdf_words"]["total"],
        "residual_ufffe": summary["totals"]["residual_ufffe"],
        "unrecoverable_equations": summary["totals"]["unrecoverable_equations"],
        "hyphen_fallback_decisions":
            summary["totals"]["hyphen_fallback_decisions"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
