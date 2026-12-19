"""Render docs/SUMMARY.md to docs/SUMMARY.pdf (A4). Run with: uv run --with pymupdf==2.3 python tools/render_summary.py"""
from pathlib import Path

import mistune
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
CSS = """body{font-family:sans-serif;font-size:9.5pt;line-height:1.25} h1{font-size:16pt;margin:0 0 6pt} h2{font-size:12pt;margin:9pt 0 3pt}
p,ul,ol{margin:3pt 0} table{margin:4pt 0} td,th{border:0.5pt solid #999;padding:2pt 4pt;font-size:8.5pt;text-align:left}"""
html = mistune.create_markdown(plugins=["table"])((ROOT / "docs/SUMMARY.md").read_text())
first, second = html.split("<h2>Main risks")  # start page 2 here, so the heading stays with its table
out, page = ROOT / "docs/SUMMARY.pdf", pymupdf.paper_rect("a4")
writer, pages = pymupdf.DocumentWriter(str(out)), 0
for part in (first, "<h2>Main risks" + second):
    story, more = pymupdf.Story(part, user_css=CSS), 1
    while more:
        assert pages < 2, "the summary must fit on two pages"
        device = writer.begin_page(page)
        more, _ = story.place(page + (48, 42, -48, -42))
        story.draw(device)
        writer.end_page()
        pages += 1
writer.close()
print("pages:", pages)
