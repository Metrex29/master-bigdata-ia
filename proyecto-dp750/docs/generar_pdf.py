"""Convierte docs/proyecto.md en docs/proyecto.pdf con el estilo de la extensión Markdown PDF de VS Code.

python docs/generar_pdf.py   (necesita: pip install markdown playwright, y Edge instalado)
"""
import base64
import datetime
import mimetypes
import os
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent
MD = DOCS / "proyecto.md"
PDF = DOCS / "proyecto.pdf"
EXT = Path.home() / ".vscode" / "extensions" / "yzane.markdown-pdf-2.2.0" / "styles"

css = ""
for nombre in ["markdown.css", "tomorrow.css", "markdown-pdf.css"]:
    f = EXT / nombre
    if f.exists():
        css += f.read_text(encoding="utf-8") + "\n"
css += """
body { font-family: -apple-system, 'Segoe UI', sans-serif; font-size: 13px; }
img { max-width: 100%; border: 1px solid #ddd; }
table { border-collapse: collapse; } th, td { border: 1px solid #ccc; padding: 4px 8px; }
pre { white-space: pre-wrap; }
.portada { text-align: center; margin-top: 180px; page-break-after: always; }
.portada h1 { font-size: 34px; border: none; }
h2 { page-break-before: auto; }
"""

texto = MD.read_text(encoding="utf-8")
html = markdown.markdown(texto, extensions=["tables", "fenced_code", "md_in_html"])


def incrustar(m):
    ruta = (DOCS / m.group(1)).resolve()
    if not ruta.exists():
        return m.group(0)
    tipo = mimetypes.guess_type(ruta.name)[0] or "image/png"
    return f'src="data:{tipo};base64,{base64.b64encode(ruta.read_bytes()).decode()}"'


html = re.sub(r'src="([^"]+)"', incrustar, html)
doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{html}</body></html>"

cabecera = f"<div style='font-size:9px;margin-left:1cm;width:100%'>proyecto.md · {datetime.date.today().isoformat()}</div>"
pie = "<div style='font-size:9px;margin:0 auto'><span class='pageNumber'></span> / <span class='totalPages'></span></div>"

with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    page = b.new_page()
    page.set_content(doc, wait_until="load")
    page.pdf(path=str(PDF), format="A4", display_header_footer=True, header_template=cabecera, footer_template=pie,
             margin={"top": "1.5cm", "right": "1cm", "bottom": "1cm", "left": "1cm"}, print_background=True)
    b.close()
print(PDF, os.path.getsize(PDF) // 1024, "KB")
