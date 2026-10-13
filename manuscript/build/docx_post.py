"""Post-processing of a pandoc .docx so that it follows the RNAv layout.

Pandoc writes the text, the equations and the tables. This module then
  - turns caption paragraphs marked with TAB or FIG markers into Word captions with SEQ fields and bookmarks,
  - turns REF markers into Word cross-reference fields,
  - puts native charts at CHART markers,
  - gives tables the thesis look (rules top and bottom, rule under the header, fixed widths, 10 pt cell text),
  - maps bullet lists to the thesis style List Bullet,
  - tags Cyrillic runs with the Russian language, sets the document properties.

Markers (plain text inside the markdown), delimiters are the mathematical white square brackets U+27E6 and U+27E7:
  [[TAB:key]] at the start of a paragraph with custom-style "Table Caption"  -> caption "Table N. text"
  [[FIG:key]] at the start of a paragraph with custom-style "Image Caption"  -> caption "Figure N. text"
  [[REF:key]] anywhere in a paragraph                                        -> REF field with the cached text "Table N" or "Figure N"
  [[CHART:key]] alone in a paragraph with custom-style "Figure Holder"       -> native chart from the `charts` dict
  [[SEC:key]] anywhere                                                       -> "Section N" with a REF field to the heading whose id is `key`
"""
import copy
import re

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

from docx_chart import add_column_chart

LB, RB = "⟦", "⟧"
MARK = re.compile(LB + r"(TAB|FIG|REF|CHART|SEC|TOC):([A-Za-z0-9_]+)" + RB)
STRICT_REFS = True  # build_docx sets this to False for draft builds
TEXT_W = 9072  # dxa, A4 with 2.5 cm margins
CYR = re.compile("[Ѐ-ӿ]")


def _t(text):
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    return t


def _run(text=None, bold=False, rpr_from=None):
    r = OxmlElement("w:r")
    if rpr_from is not None and rpr_from.find(qn("w:rPr")) is not None:
        r.append(copy.deepcopy(rpr_from.find(qn("w:rPr"))))
    if bold:
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            r.insert(0, rpr)
        if rpr.find(qn("w:b")) is None:
            rpr.insert(0, OxmlElement("w:b"))
    if text is not None:
        r.append(_t(text))
    return r


def _fld(instr, cached, bold=False, rpr_from=None):
    out = []
    for kind in ("begin", None, "separate", "text", "end"):
        r = _run(bold=bold, rpr_from=rpr_from)
        if kind in ("begin", "separate", "end"):
            c = OxmlElement("w:fldChar")
            c.set(qn("w:fldCharType"), kind)
            r.append(c)
        elif kind is None:
            i = OxmlElement("w:instrText")
            i.set(qn("xml:space"), "preserve")
            i.text = " %s " % instr
            r.append(i)
        else:
            r.append(_t(cached))
        out.append(r)
    return out


def _split_run_at(run_el, start, end, new_runs):
    """Replace characters [start, end) of the text of run_el by new_runs (elements)."""
    t = run_el.find(qn("w:t"))
    text = t.text or ""
    before, after = text[:start], text[end:]
    parent = run_el.getparent()
    pos = parent.index(run_el)
    pieces = []
    if before:
        pieces.append(_run(before, rpr_from=run_el))
    pieces.extend(new_runs)
    if after:
        pieces.append(_run(after, rpr_from=run_el))
    parent.remove(run_el)
    for k, el in enumerate(pieces):
        parent.insert(pos + k, el)
    return pieces


def _find_marker(par):
    for r in par._p.iter(qn("w:r")):
        t = r.find(qn("w:t"))
        if t is not None and t.text:
            m = MARK.search(t.text)
            if m:
                return r, m
    return None, None


SEC_WORD = "Section "   # "Раздел " in the Russian build
NUM_PREFIX = ""         # "S" in the supplement: Heading 1 is numbered S1, S2, ...


class Registry:
    """Caption numbering. For a supplement use fig_word="Supplementary Figure", fig_prefix="S"."""

    def __init__(self, fig_word="Figure", fig_prefix="", tab_word="Table", tab_prefix=""):
        self.n = {"tab": 0, "fig": 0}
        self.by_key = {}
        self.word = {"fig": fig_word, "tab": tab_word}
        self.prefix = {"fig": fig_prefix, "tab": tab_prefix}

    def add(self, kind, key):
        self.n[kind] += 1
        self.by_key[key] = (kind, self.n[kind])
        return self.n[kind]

    def label(self, key):
        kind, n = self.by_key[key]
        return "%s %s%d" % (self.word[kind], self.prefix[kind], n)


def _all_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


def number_captions(doc, reg):
    """First pass: give each caption marker its number, in document order."""
    for p in doc.paragraphs:
        for r in p._p.iter(qn("w:r")):
            t = r.find(qn("w:t"))
            if t is not None and t.text:
                m = MARK.match(t.text.strip())
                if m and m.group(1) in ("TAB", "FIG"):
                    reg.add("tab" if m.group(1) == "TAB" else "fig", m.group(2))
                break


_bm_id = [900]


def build_captions(doc, reg):
    for p in list(doc.paragraphs):
        r, m = _find_marker(p)
        if r is None or m.group(1) not in ("TAB", "FIG"):
            continue
        key = m.group(2)
        kind, n = reg.by_key[key]
        word = reg.word[kind]
        seq = "Table" if kind == "tab" else "Figure"
        _bm_id[0] += 1
        bs = OxmlElement("w:bookmarkStart")
        bs.set(qn("w:id"), str(_bm_id[0]))
        bs.set(qn("w:name"), "_Ref_%s_%s" % (kind, key))
        be = OxmlElement("w:bookmarkEnd")
        be.set(qn("w:id"), str(_bm_id[0]))
        new = [bs, _run(word + " " + reg.prefix[kind], bold=True)] + _fld("SEQ %s \\* ARABIC" % seq, str(n), bold=True) + [be, _run(". ", bold=True)]
        t = r.find(qn("w:t"))
        rest = t.text[m.end():].lstrip()
        pieces = _split_run_at(r, m.start(), len(t.text), new)
        # the text that followed the marker in the same run is dropped from `after`; put it back as a normal run
        if rest:
            last = pieces[-1]
            last.addnext(_run(rest, rpr_from=r))
        p.style = doc.styles["Caption"]


def heading_numbers(doc):
    """Map the bookmark name of each numbered heading (pandoc writes the {#id} as a bookmark) to its number, e.g. '4', '2.1' or '2.1.3'."""
    out, h1, h2, h3, pending = {}, 0, 0, 0, []
    for el in doc.element.body:
        if el.tag == qn("w:bookmarkStart"):
            pending.append(el.get(qn("w:name")))   # pandoc puts the section bookmark before the heading paragraph
            continue
        if el.tag in (qn("w:p"), qn("w:tbl")):
            num = None
            if el.tag == qn("w:p"):
                name = Paragraph(el, doc._body).style.name
                if name == "Heading 1":
                    h1, h2, h3 = h1 + 1, 0, 0
                    num = NUM_PREFIX + str(h1)
                elif name == "Heading 2":
                    h2, h3 = h2 + 1, 0
                    num = NUM_PREFIX + "%d.%d" % (h1, h2)
                elif name == "Heading 3":
                    h3 += 1
                    num = NUM_PREFIX + "%d.%d.%d" % (h1, h2, h3)
            if num:
                for n in pending + [bs.get(qn("w:name")) for bs in el.iter(qn("w:bookmarkStart"))]:
                    out[n] = num
            pending = []
    return out


def build_refs(doc, reg):
    secs = heading_numbers(doc)
    for p in _all_paragraphs(doc):
        while True:
            r, m = _find_marker(p)
            if r is None or m.group(1) not in ("REF", "SEC"):
                break
            key = m.group(2)
            if m.group(1) == "REF":
                if key not in reg.by_key:
                    if STRICT_REFS:
                        raise KeyError("REF to an unnumbered caption: %s" % key)
                    _split_run_at(r, m.start(), m.end(), [_run("[%s?]" % key, rpr_from=r)])
                    continue
                _split_run_at(r, m.start(), m.end(), _fld("REF _Ref_%s_%s \\h" % (reg.by_key[key][0], key), reg.label(key), rpr_from=r))
            else:
                if key not in secs:
                    if STRICT_REFS:
                        raise KeyError("SEC reference to an unknown heading id: %s" % key)
                    _split_run_at(r, m.start(), m.end(), [_run("[%s?]" % key, rpr_from=r)])
                    continue
                new = [_run(SEC_WORD, rpr_from=r)] + _fld("REF %s \\r \\h" % key, secs[key], rpr_from=r)
                _split_run_at(r, m.start(), m.end(), new)


def _toc_field(par, instr, placeholder):
    for r in list(par._p.findall(qn("w:r"))):
        par._p.remove(r)
    for el in _fld(instr, placeholder):
        par._p.append(el)


TOC_INSTR = {
    "toc": r'TOC \o "1-3" \h \z \u',
    "lof": r'TOC \h \z \c "Figure"',
    "lot": r'TOC \h \z \c "Table"',
}


def build_tocs(doc):
    for p in list(doc.paragraphs):
        r, m = _find_marker(p)
        if r is None or m.group(1) != "TOC":
            continue
        _toc_field(p, TOC_INSTR[m.group(2)], "Right-click and choose Update field.")


CAP_LABEL = re.compile(r"^(?:(?:Supplementary )?(?:Figure|Table)|Рисунок|Таблица) S?\d+\. ")
SENT_END = re.compile(r"(?<=[a-zа-яё0-9\)\]])\.\s+(?=(?:[A-ZА-ЯЁ(\[]|[a-zа-я],\s))")


def split_caption_notes(doc):
    """Keep the first sentence of each caption in the Caption paragraph (it feeds the lists of figures
    and tables); move the rest into a Figure Note paragraph right after it."""
    n = 0
    for p in list(doc.paragraphs):
        if p.style.name != "Caption":
            continue
        text = p.text
        m = CAP_LABEL.match(text)
        start = m.end() if m else 0
        mm = SENT_END.search(text, start)
        if not mm:
            continue
        cut = mm.end()
        pos, moved = 0, []
        # every child of the paragraph in order: runs carry the text; inline math (m:oMath), bookmarks and
        # hyperlinks have no text of their own and travel with the position they stand at
        for run in [c for c in p._p if c.tag != qn("w:pPr")]:
            if moved:
                moved.append(run)
                continue
            t_el = run.find(qn("w:t")) if run.tag == qn("w:r") else None
            rt = t_el.text if t_el is not None and t_el.text else ""
            if t_el is not None and pos + len(rt) > cut:
                k = cut - pos
                head, tail = rt[:k], rt[k:]
                t_el.text = head
                t_el.set(qn("xml:space"), "preserve")
                new_run = _run(tail, rpr_from=run)
                run.addnext(new_run)
                moved.append(new_run)
            elif pos >= cut:
                moved.append(run)
            pos += len(rt)
        if not moved:
            continue
        new_p = OxmlElement("w:p")
        p._p.addnext(new_p)
        np_ = Paragraph(new_p, p._parent)
        np_.style = doc.styles["Figure Note"]
        for r in moved:
            p._p.remove(r)
            new_p.append(r)
        first_t = new_p.find(qn("w:r") + "/" + qn("w:t"))
        if first_t is not None and first_t.text:
            first_t.text = first_t.text.lstrip()
        n += 1
    return n


def build_charts(doc, charts):
    for p in list(doc.paragraphs):
        r, m = _find_marker(p)
        if r is None or m.group(1) != "CHART":
            continue
        spec = charts[m.group(2)]
        for run in list(p.runs):
            run._r.getparent().remove(run._r)
        add_column_chart(doc, p, spec["categories"], spec["series"], **spec["kw"])


def style_tables(doc, widths=None, header_rows=1, keep_together=None):
    """widths: list (one entry per table, in order) of relative column weights; None keeps pandoc's autofit."""
    widths = widths or []
    keep_together = set(keep_together or [])
    for ti, tbl in enumerate(doc.tables):
        t = tbl._tbl
        tblPr = t.tblPr
        for tag in ("w:tblW", "w:tblLayout", "w:jc", "w:tblBorders"):
            for old in tblPr.findall(qn(tag)):
                tblPr.remove(old)
        w = OxmlElement("w:tblW")
        w.set(qn("w:w"), str(TEXT_W))
        w.set(qn("w:type"), "dxa")
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        style = tblPr.find(qn("w:tblStyle"))
        anchor = style
        for el in (w, jc, lay):
            if anchor is not None:
                anchor.addnext(el)
            else:
                tblPr.insert(0, el)
            anchor = el
        cols = len(t.tblGrid.findall(qn("w:gridCol")))
        if ti < len(widths) and widths[ti]:
            wts = widths[ti]
        else:
            lens = [4.0] * cols
            for row in tbl.rows:
                for ci, cell in enumerate(row.cells):
                    if ci < cols:
                        longest_word = max((len(w) for w in cell.text.split()), default=0)
                        lens[ci] = max(lens[ci], min(max(longest_word + 2, len(cell.text) ** 0.62), 48.0))
            wts = lens
        assert len(wts) == cols, "table %d has %d columns, widths give %d" % (ti, cols, len(wts))
        tot = float(sum(wts))
        dx = [int(round(TEXT_W * x / tot)) for x in wts]
        dx[-1] += TEXT_W - sum(dx)
        for gc, d in zip(t.tblGrid.findall(qn("w:gridCol")), dx):
            gc.set(qn("w:w"), str(d))
        for ri, row in enumerate(tbl.rows):
            trPr = row._tr.get_or_add_trPr()
            if trPr.find(qn("w:cantSplit")) is None:
                trPr.append(OxmlElement("w:cantSplit"))
            if ri < header_rows and trPr.find(qn("w:tblHeader")) is None:
                trPr.append(OxmlElement("w:tblHeader"))
            for ci, cell in enumerate(row.cells):
                tcPr = cell._tc.get_or_add_tcPr()
                for old in tcPr.findall(qn("w:tcW")):
                    tcPr.remove(old)
                tcw = OxmlElement("w:tcW")
                tcw.set(qn("w:w"), str(dx[ci]))
                tcw.set(qn("w:type"), "dxa")
                tcPr.insert(0, tcw)
                if ri < header_rows:
                    for old in tcPr.findall(qn("w:tcBorders")):
                        tcPr.remove(old)
                    b = OxmlElement("w:tcBorders")
                    bt = OxmlElement("w:bottom")
                    for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "000000")):
                        bt.set(qn("w:" + k), v)
                    b.append(bt)
                    tcPr.append(b)
                for par in cell.paragraphs:
                    par.style = doc.styles["Table Text"]
                    ppr = par._p.get_or_add_pPr()
                    if ppr.find(qn("w:keepNext")) is None and ri < len(tbl.rows) - 1 and (len(tbl.rows) <= 8 or ri <= header_rows or ti in keep_together):
                        kn = OxmlElement("w:keepNext")
                        ppr.insert(1, kn)
                    if ri < header_rows:
                        for run in par.runs:
                            run.bold = True


def keep_notes_with_tables(doc):
    """A table note (style Figure Note) directly after a table stays on the page of the last row."""
    for tbl in doc.element.body.findall(qn("w:tbl")):
        nxt = tbl.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            ps = nxt.find(qn("w:pPr") + "/" + qn("w:pStyle"))
            if ps is not None and ps.get(qn("w:val")) == "FigureNote":
                for tr in tbl.findall(qn("w:tr"))[-1:]:
                    for p in tr.iter(qn("w:p")):
                        ppr = p.find(qn("w:pPr"))
                        if ppr is not None and ppr.find(qn("w:keepNext")) is None:
                            ppr.insert(1, OxmlElement("w:keepNext"))


def space_after_tables(doc, points=8):
    body = doc.element.body
    for tbl in body.findall(qn("w:tbl")):
        nxt = tbl.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            p = Paragraph(nxt, doc._body)
            if p.paragraph_format.space_before is None and not p.style.name.startswith("Heading"):
                from docx.shared import Pt
                p.paragraph_format.space_before = Pt(points)


def bullets_to_list_bullet(doc):
    numbering = doc.part.numbering_part.element
    fmt = {}
    for num in numbering.findall(qn("w:num")):
        aid = num.find(qn("w:abstractNumId")).get(qn("w:val"))
        for an in numbering.findall(qn("w:abstractNum")):
            if an.get(qn("w:abstractNumId")) == aid:
                lvl = an.find(qn("w:lvl"))
                f = lvl.find(qn("w:numFmt"))
                fmt[num.get(qn("w:numId"))] = f.get(qn("w:val")) if f is not None else None
    n = 0
    for p in doc.paragraphs:
        ppr = p._p.pPr
        if ppr is None or ppr.numPr is None:
            continue
        numid = ppr.numPr.numId.val if ppr.numPr.numId is not None else None
        if numid is None or str(numid) == "10":
            continue  # heading numbering
        kind = fmt.get(str(numid))
        if kind in ("decimal", "lowerLetter", "upperLetter", "lowerRoman", "upperRoman"):
            continue  # ordered lists keep pandoc's own numbering
        assert kind == "bullet", "unsupported list format (numId %s, %s)" % (numid, kind)
        ppr.remove(ppr.numPr)
        p.style = doc.styles["List Bullet"]
        n += 1
    return n


def prefix_heading_numbering(doc, prefix):
    """Put a prefix before the heading numbers of the multilevel list that Heading 1 to 3 use."""
    numbering = doc.part.numbering_part.element
    for a in numbering.findall(qn("w:abstractNum")):
        for lvl in a.findall(qn("w:lvl")):
            ps = lvl.find(qn("w:pStyle"))
            if ps is not None and ps.get(qn("w:val")) in ("1", "21", "31"):
                t = lvl.find(qn("w:lvlText"))
                if t is not None and not t.get(qn("w:val")).startswith(prefix):
                    t.set(qn("w:val"), prefix + t.get(qn("w:val")))


def tag_cyrillic(doc):
    for p in _all_paragraphs(doc):
        for r in p._p.iter(qn("w:r")):
            t = r.find(qn("w:t"))
            if t is not None and t.text and CYR.search(t.text):
                rpr = r.find(qn("w:rPr"))
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                for old in rpr.findall(qn("w:lang")):
                    rpr.remove(old)
                l = OxmlElement("w:lang")
                l.set(qn("w:val"), "ru-RU")
                rpr.append(l)


def post_process(src, dst, *, title, subject, author, keywords, table_widths=None, charts=None, header_rows=1, keep_together=None, registry=None):
    doc = Document(src)
    reg = registry or Registry()
    number_captions(doc, reg)
    build_captions(doc, reg)
    build_refs(doc, reg)
    n_split = split_caption_notes(doc)
    build_tocs(doc)
    if charts:
        build_charts(doc, charts)
    style_tables(doc, table_widths, header_rows, keep_together)
    keep_notes_with_tables(doc)
    space_after_tables(doc)
    nb = bullets_to_list_bullet(doc)
    tag_cyrillic(doc)
    if NUM_PREFIX:
        prefix_heading_numbering(doc, NUM_PREFIX)
    cp = doc.core_properties
    cp.title, cp.subject, cp.author, cp.keywords, cp.comments = title, subject, author, keywords, ""
    left = [p.text for p in _all_paragraphs(doc) if LB in p.text]
    assert not left, "unresolved markers: %s" % left[:3]
    doc.save(dst)
    return {"tables": len(doc.tables), "captions": dict(reg.n), "caption_notes_split": n_split, "bullets": nb, "charts": len(charts or {})}
