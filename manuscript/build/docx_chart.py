"""Native Word charts for python-docx: a chart part plus an embedded Excel workbook, as Word itself writes them.

add_column_chart(doc, paragraph, categories, series, ...) puts an editable clustered column chart into `paragraph`.
Right-click the chart in Word, choose Edit Data, and the numbers are in the embedded workbook.
Modelled on the six charts of RNAv.docx: Times New Roman 10 pt, thin dark axes, light grid, no frame, no title
(the caption sits under the figure).
"""
import io
from xml.sax.saxutils import escape

import xlsxwriter
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import parse_xml

PALETTE = ["1F3864", "E69F00", "56B4E9", "009E73", "CC79A7", "999999"]  # navy of the template, then Okabe-Ito
NS_C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_next_docpr = [3000]


def _col(i):
    return "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]


def _txpr(size=1000, bold=False, rot=None):
    rot_attr = ' rot="%d" vert="horz"' % rot if rot is not None else ""
    return ('<c:txPr><a:bodyPr%s/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="%d" b="%d"><a:solidFill><a:srgbClr val="000000"/></a:solidFill>'
            '<a:latin typeface="Times New Roman"/><a:cs typeface="Times New Roman"/></a:defRPr></a:pPr><a:endParaRPr lang="en-GB"/></a:p></c:txPr>'
            % (rot_attr, size, 1 if bold else 0))


def _axis_title(text, size=1000, rot=None):
    body = '<a:bodyPr rot="%d" vert="horz"/>' % rot if rot is not None else "<a:bodyPr/>"
    return ('<c:title><c:tx><c:rich>%s<a:lstStyle/><a:p><a:pPr><a:defRPr sz="%d" b="0"/></a:pPr><a:r><a:rPr lang="en-GB" sz="%d" b="0">'
            '<a:solidFill><a:srgbClr val="000000"/></a:solidFill><a:latin typeface="Times New Roman"/><a:cs typeface="Times New Roman"/></a:rPr>'
            '<a:t>%s</a:t></a:r></a:p></c:rich></c:tx><c:overlay val="0"/></c:title>' % (body, size, size, escape(text)))


def chart_xml(categories, series, *, cat_title, val_title, colors=None, legend=None, labels=True, label_fmt="General",
              gap=60, overlap=0, val_min=0, val_max=None, major_unit=None, ext_rid="rId1", size=1000, label_size=900):
    colors = colors or PALETTE
    legend = (len(series) > 1) if legend is None else legend
    n = len(categories)
    cat_cache = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (i, escape(str(c))) for i, c in enumerate(categories))
    sers = []
    for k, (name, vals) in enumerate(series):
        col = _col(k + 1)
        pts = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (i, repr(float(v)) if v is not None else "") for i, v in enumerate(vals) if v is not None)
        dl = ""
        if labels:
            dl = ('<c:dLbls><c:numFmt formatCode="%s" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>%s'
                  '<c:dLblPos val="outEnd"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/>'
                  '<c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>' % (escape(label_fmt), _txpr(label_size)))
        sers.append(
            '<c:ser><c:idx val="%d"/><c:order val="%d"/><c:tx><c:strRef><c:f>Sheet1!$%s$1</c:f><c:strCache><c:ptCount val="1"/>'
            '<c:pt idx="0"><c:v>%s</c:v></c:pt></c:strCache></c:strRef></c:tx>'
            '<c:spPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill></c:spPr><c:invertIfNegative val="0"/>%s'
            '<c:cat><c:strRef><c:f>Sheet1!$A$2:$A$%d</c:f><c:strCache><c:ptCount val="%d"/>%s</c:strCache></c:strRef></c:cat>'
            '<c:val><c:numRef><c:f>Sheet1!$%s$2:$%s$%d</c:f><c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="%d"/>%s</c:numCache></c:numRef></c:val>'
            '</c:ser>' % (k, k, col, escape(name), colors[k % len(colors)], dl, n + 1, n, cat_cache, col, col, n + 1, n, pts))
    scaling = '<c:scaling><c:orientation val="minMax"/>%s%s</c:scaling>' % (
        '<c:max val="%s"/>' % val_max if val_max is not None else "", '<c:min val="%s"/>' % val_min if val_min is not None else "")
    leg = ('<c:legend><c:legendPos val="b"/><c:overlay val="0"/>%s</c:legend>' % _txpr(size)) if legend else ""
    mu = '<c:majorUnit val="%s"/>' % major_unit if major_unit else ""
    ax_line = '<c:spPr><a:ln w="9525"><a:solidFill><a:srgbClr val="595959"/></a:solidFill></a:ln></c:spPr>'
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<c:chartSpace xmlns:c="%s" xmlns:a="%s" xmlns:r="%s"><c:date1904 val="0"/><c:lang val="en-GB"/><c:roundedCorners val="0"/>'
        '<c:chart><c:autoTitleDeleted val="1"/><c:plotArea><c:layout/><c:barChart><c:barDir val="col"/><c:grouping val="clustered"/>'
        '<c:varyColors val="0"/>%s<c:gapWidth val="%d"/><c:overlap val="%d"/><c:axId val="111111111"/><c:axId val="222222222"/></c:barChart>'
        '<c:catAx><c:axId val="111111111"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="b"/>%s'
        '<c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="out"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>%s%s'
        '<c:crossAx val="222222222"/><c:crosses val="autoZero"/><c:auto val="1"/><c:lblAlgn val="ctr"/><c:lblOffset val="100"/><c:tickLblSkip val="1"/><c:noMultiLvlLbl val="0"/></c:catAx>'
        '<c:valAx><c:axId val="222222222"/>%s<c:delete val="0"/><c:axPos val="l"/>'
        '<c:majorGridlines><c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="D9D9D9"/></a:solidFill></a:ln></c:spPr></c:majorGridlines>%s'
        '<c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="out"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>%s%s'
        '<c:crossAx val="111111111"/><c:crosses val="autoZero"/><c:crossBetween val="between"/>%s</c:valAx>'
        '<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr></c:plotArea>%s<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart>'
        '<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>%s<c:externalData r:id="%s"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>'
        % (NS_C, NS_A, NS_R, "".join(sers), gap, overlap,
           (_axis_title(cat_title, size) if cat_title else ""), ax_line, _txpr(size - 100, rot=0),
           scaling, _axis_title(val_title, size, rot=-5400000), ax_line, _txpr(size), mu,
           leg, _txpr(size), ext_rid)).encode("utf-8")


def workbook_bytes(categories, series, corner="Text"):
    buf = io.BytesIO()
    wb = xlsxwriter.Workbook(buf, {"in_memory": True})
    ws = wb.add_worksheet("Sheet1")
    ws.write(0, 0, corner)
    for k, (name, _) in enumerate(series):
        ws.write(0, k + 1, name)
    for i, c in enumerate(categories):
        ws.write(i + 1, 0, str(c))
        for k, (_, vals) in enumerate(series):
            if vals[i] is not None:
                ws.write_number(i + 1, k + 1, float(vals[i]))
    ws.set_column(0, 0, 28)
    ws.set_column(1, len(series), 16)
    wb.close()
    return buf.getvalue()


def _count_parts(doc, prefix):
    return sum(1 for p in doc.part.package.iter_parts() if str(p.partname).startswith(prefix))


def add_column_chart(doc, paragraph, categories, series, *, cat_title, val_title, width_cm=14.0, height_cm=7.0,
                     name="Chart", descr="", **kw):
    """Insert a native clustered column chart into `paragraph`. `series` is a list of (name, [values])."""
    pkg = doc.part.package
    n = _count_parts(doc, "/word/charts/chart") + 1
    chart_part = Part(PackURI("/word/charts/chart%d.xml" % n), "application/vnd.openxmlformats-officedocument.drawingml.chart+xml", b"", pkg)
    xlsx_part = Part(PackURI("/word/embeddings/Microsoft_Excel_Worksheet%d.xlsx" % n),
                     "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", workbook_bytes(categories, series), pkg)
    rid_x = chart_part.relate_to(xlsx_part, RT.PACKAGE)
    chart_part._blob = chart_xml(categories, series, cat_title=cat_title, val_title=val_title, ext_rid=rid_x, **kw)
    rid = doc.part.relate_to(chart_part, RT.CHART)
    cx, cy = int(width_cm * 360000), int(height_cm * 360000)
    _next_docpr[0] += 1
    drawing = parse_xml(
        '<w:drawing xmlns:w="%s" xmlns:wp="%s" xmlns:a="%s" xmlns:c="%s" xmlns:r="%s"><wp:inline distT="0" distB="0" distL="0" distR="0">'
        '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="%d" name="%s" descr="%s"/><wp:cNvGraphicFramePr/>'
        '<a:graphic><a:graphicData uri="%s"><c:chart r:id="%s"/></a:graphicData></a:graphic></wp:inline></w:drawing>'
        % (NS_W, NS_WP, NS_A, NS_C, NS_R, cx, cy, _next_docpr[0], escape(name, {'"': "&quot;"}), escape(descr, {'"': "&quot;"}), NS_C, rid))
    run = paragraph.add_run()
    run._r.append(drawing)
    return run
