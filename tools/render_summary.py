"""Render docs/SUMMARY.md to docs/SUMMARY.pdf (A4). Run with: uv run --with pymupdf==2.3 python tools/render_summary.py"""
from pathlib import Path

import mistune
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
CSS = """body{font-family:sans-serif;font-size:9.5pt;line-height:1.25} h1{font-size:16pt;margin:0 0 6pt} h2{font-size:12pt;margin:9pt 0 3pt}
p,ul,ol{margin:3pt 0} table{margin:4pt 0} td,th{border:0.5pt solid #999;padding:2pt 4pt;font-size:8.5pt;text-align:left}"""
html = mistune.create_markdown(plugins=["table"])((ROOT / "docs/SUMMARY.md").read_text())
story, out, page = pymupdf.Story(html, user_css=CSS), ROOT / "docs/SUMMARY.pdf", pymupdf.paper_rect("a4")
writer, more, pages = pymupdf.DocumentWriter(str(out)), 1, 0
while more:
    device = writer.begin_page(page)
    more, _ = story.place(page + (48, 42, -48, -42))
    story.draw(device)
    writer.end_page()
    pages += 1
writer.close()
print("pages:", pages)
assert pages <= 2, "the summary must fit on two pages"
