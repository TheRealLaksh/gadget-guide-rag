"""Render docs/PRESENTATION_SCRIPT.md to a big-type PDF (one slide per page) via headless Edge."""
import re
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "PRESENTATION_SCRIPT.md"
HTML = ROOT / "deck" / "render" / "script.html"
PDF = ROOT / "docs" / "GadgetGuide_Presentation_Script.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

md = SRC.read_text(encoding="utf-8")
md = re.sub(r"^---\s*$", "", md, flags=re.M)
body = markdown.markdown(md, extensions=["tables", "nl2br"])
# each slide (and the Q&A) starts on a new page
body = re.sub(r"<h2>", '<h2 class="pb">', body)

css = """
@page { size: A4; margin: 16mm 16mm; }
body { font-family: Calibri, Arial, sans-serif; font-size: 17pt; line-height: 1.45; color: #1B1F24; }
h1 { font-family: Arial, sans-serif; font-size: 26pt; margin: 0 0 4pt; }
h2 { font-family: Arial, sans-serif; font-size: 22pt; color: #0F8B7A; margin: 0 0 10pt; }
h2.pb { page-break-before: always; }
p { margin: 0 0 10pt; }
strong { color: #12312D; }
table { border-collapse: collapse; width: 100%; font-size: 14pt; margin: 8pt 0 14pt; }
th, td { border: 1px solid #DDE5E3; padding: 5pt 8pt; text-align: left; vertical-align: top; }
th { background: #EEF6F4; }
ol, ul { margin: 0 0 10pt 18pt; padding: 0; }
li { margin-bottom: 8pt; }
a { color: #0F8B7A; }
"""
HTML.parent.mkdir(parents=True, exist_ok=True)
HTML.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head>"
                f"<body>{body}</body></html>", encoding="utf-8")
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={PDF}", HTML.as_uri()], check=True, timeout=120)
print("wrote", PDF)
