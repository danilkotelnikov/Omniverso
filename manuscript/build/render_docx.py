"""Open a .docx in Word (COM), export it to PDF, count pages, render the pages to PNG with PyMuPDF.

Usage: python render_docx.py FILE.docx OUTDIR [dpi] [--update-fields]
Writes OUTDIR/<name>.pdf and OUTDIR/pNN.png. Prints the page count and Word's own statistics.
"""
import os, sys
import fitz
import pythoncom
import win32com.client

src = os.path.abspath(sys.argv[1])
out = os.path.abspath(sys.argv[2])
dpi = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 80
upd = "--update-fields" in sys.argv
os.makedirs(out, exist_ok=True)
pdf = os.path.join(out, os.path.splitext(os.path.basename(src))[0] + ".pdf")

pythoncom.CoInitialize()
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(src, ReadOnly=True, AddToRecentFiles=False, Visible=False)
    if upd:
        doc.Fields.Update()
        doc.Repaginate()
    pages = doc.ComputeStatistics(2)
    words = doc.ComputeStatistics(0)
    doc.ExportAsFixedFormat(OutputFileName=pdf, ExportFormat=17)
    doc.Close(False)
finally:
    word.Quit()

for f in os.listdir(out):
    if f.startswith("p") and f.endswith(".png"):
        os.remove(os.path.join(out, f))
pdfdoc = fitz.open(pdf)
for i, page in enumerate(pdfdoc, 1):
    page.get_pixmap(dpi=dpi).save(os.path.join(out, "p%02d.png" % i))
print("word pages", pages, "| pdf pages", len(pdfdoc), "| word count", words, "|", pdf)
