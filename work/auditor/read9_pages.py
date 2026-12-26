"""Auditor, read9. Finds the printed page of a quote in report.pdf. Give it the text made by: pdftotext -enc UTF-8 work/lead/report/report.pdf out.txt
Run: python3 work/auditor/read9_pages.py out.txt quotes.txt      (one quote a line)"""
import re, sys
P = [re.sub(r"\s+", "", x).replace("’", "'") for x in open(sys.argv[1], encoding="utf-8", errors="replace").read().split("\f")]
for q in open(sys.argv[2], encoding="utf-8").read().splitlines():
    if q.strip(): print([i + 1 for i, x in enumerate(P) if re.sub(r"\s+", "", q).replace("’", "'") in x], q)
