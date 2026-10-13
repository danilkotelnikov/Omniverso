"""Open a .docx in Word, update all fields (TOC, lists of figures and tables, REF fields), save, export PDF.

Usage: py -3 manuscript/build/finalize_docx.py FILE.docx
Needs Word and pywin32. Writes FILE.docx (updated in place) and FILE.pdf next to it.
"""
import os
import sys

import pythoncom
import win32com.client

src = os.path.abspath(sys.argv[1])
pdf = os.path.splitext(src)[0] + ".pdf"
pythoncom.CoInitialize()
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(src, ReadOnly=False, AddToRecentFiles=False, Visible=False)
    doc.Repaginate()
    for _ in range(2):  # two passes: the contents list shifts page numbers
        for toc in doc.TablesOfContents:
            toc.Update()
        for tof in doc.TablesOfFigures:
            tof.Update()
        doc.Fields.Update()
        doc.Repaginate()
    pages = doc.ComputeStatistics(2)
    words = doc.ComputeStatistics(0)
    doc.Save()
    doc.ExportAsFixedFormat(OutputFileName=pdf, ExportFormat=17)
    doc.Close(False)
finally:
    word.Quit()
print("word pages", pages, "| words", words, "|", pdf)
