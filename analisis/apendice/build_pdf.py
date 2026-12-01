"""Construye Apendice_S2.pdf: añade el código íntegro al Markdown, lo convierte a HTML con pandoc
y lo imprime a PDF con Chromium (Playwright para Node)."""
import subprocess, pathlib

HERE = pathlib.Path(__file__).parent
CODE = HERE.parent / "code"
FILES = ["00_folds.py", "01_replicate_caret.R", "02_nested_models.py", "04_ordinal_models.py", "03_evaluate.py",
         "05_figures.py", "06_learning_curve.py", "07_matched_operating_point.py", "08_roc_bands.py", "09_figuras_apendice.py",
         "10_figura_forest_tabla.py", "11_figura_roc_bandas.py", "12_figura_calibracion.py", "13_figura_literatura.py"]
md = (HERE / "Apendice_S2_metodos.md").read_text()
parts = [md]
for i, f in enumerate(FILES, 1):
    lang = "r" if f.endswith(".R") else "python"
    parts.append(f"\n## {f}\n\n```{lang}\n{(CODE / f).read_text().rstrip()}\n```\n")
full = HERE / "_completo.md"; full.write_text("\n".join(parts))
css = HERE / "estilo.css"
css.write_text("""
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: 'Roboto',sans-serif; font-size: 9.6pt; line-height: 1.45; color: #191919; max-width: none; margin: 0; padding: 0; }
header#title-block-header { border-bottom: 2px solid #257de0; margin-bottom: 14pt; padding-bottom: 8pt; }
h1.title { font-size: 17pt; margin: 0 0 4pt; } p.subtitle { font-size: 10.5pt; color: #555; margin: 0; }
h1 { font-size: 13.5pt; color: #1a5fb0; margin: 18pt 0 6pt; border-bottom: 1px solid #dde6f3; padding-bottom: 2pt; break-after: avoid; }
h2 { font-size: 11pt; margin: 12pt 0 4pt; break-after: avoid; }
p, li { text-align: left; } strong { color: #111; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 8pt; break-inside: auto; }
th, td { border-bottom: 1px solid #e3e3e3; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #f0f4fa; font-weight: 600; } tr { break-inside: avoid; }
figure { margin: 8pt 0 12pt; break-inside: avoid; } figure img { width: 100%; }
table.s6 { font-size: 7.4pt; table-layout: fixed; } table.s6 td, table.s6 th { padding: 2.5pt 3pt; } tr.grupo td { background: #f1f5fb; padding-top: 4pt; }
.doi { font-size: 6.8pt; color: #666; word-break: break-all; }
figcaption { font-size: 8.5pt; color: #444; margin-top: 3pt; }
pre { background: #f7f7f5; border: 1px solid #e6e6e6; border-radius: 3pt; padding: 6pt; font-size: 7.2pt; line-height: 1.3; white-space: pre-wrap; word-break: break-word; }
code { font-family: 'JetBrains Mono','DejaVu Sans Mono',monospace; font-size: 0.92em; }
math { font-size: 1.05em; font-family: 'Roboto',sans-serif; } nav#TOC { font-size: 9pt; } nav#TOC ul { list-style: none; padding-left: 12pt; }
""")
html = HERE / "_completo.html"
subprocess.run(["pandoc", str(full), "-s", "--embed-resources", "--mathml", "--toc", "--toc-depth=2", "-N",
                "--metadata", "toc-title=Índice", "-c", str(css), "--highlight-style=tango",
                "--resource-path", str(HERE), "-o", str(html)], check=True)
out = HERE / "Material_suplementario_S2_metodos_y_codigo.pdf"
js = HERE / "_pdf.js"
js.write_text(f"""const {{ chromium }} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const pg = await b.newPage();
  await pg.goto('{html.resolve().as_uri()}'); await pg.waitForTimeout(500);
  await pg.pdf({{ path: '{out}', format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: "<div style='font-family:Roboto;font-size:7pt;width:100%;text-align:center;color:#888'>Material suplementario S2 · <span class='pageNumber'></span> / <span class='totalPages'></span></div>",
    margin: {{ top: '16mm', bottom: '16mm', left: '15mm', right: '15mm' }} }});
  await b.close();
}})();
""")
subprocess.run(["node", str(js)], check=True)
print(out)
