"""Genera un .docx con el generador de la skill practicas-arturo en Windows.

El generador original usa LibreOffice y poppler, que no están en esta laptop.
Aquí se importa su copia local (.herramientas/skill, sin editarla) y se cambian
solo esas piezas: el PDF lo hace Word y las páginas se leen con PyMuPDF.

El generador siempre pone portada. Con "sin_portada": true en la config del spec se
quita esa sección en una copia temporal de build_docx.js, sin tocar la de la skill.
Con "solo_portada": true pasa lo contrario: queda una página con el marco y, debajo del
título, el texto de la primera sección.

Uso (desde la raíz del proyecto):
    python scripts/06_reporte/generar_docx.py spec.json -o salida.docx [--preview carpeta]
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HERR = RAIZ / ".herramientas"

# El generador escribe y lee texto con acentos; sin el modo UTF-8 Windows usa cp1252
if not sys.flags.utf8_mode:
    entorno = {**os.environ, "PYTHONUTF8": "1"}
    sys.exit(subprocess.run([sys.executable, *sys.argv], env=entorno).returncode)

os.environ["PATH"] = str(HERR / "pandoc-3.14") + os.pathsep + os.environ["PATH"]
os.environ["NODE_PATH"] = str(HERR / "node" / "node_modules")
sys.path.insert(0, str(HERR / "skill" / "scripts"))
sys.path.append(str(HERR / "py"))   # al final, para no tapar el numpy del sistema

import generar_practica as gp  # noqa: E402
import pymupdf  # noqa: E402

PS_WORD = r"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
try {
  $word.Visible = $false
  $word.DisplayAlerts = 0
  $doc = $word.Documents.Open($env:DOCX_ENTRADA, $false, $true)
  $doc.SaveAs([ref]$env:PDF_SALIDA, [ref]17)
  $doc.Close([ref]0)
} finally {
  $word.Quit()
  [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
"""


def word_a_pdf(docx, carpeta):
    """Convierte con Word (solo lectura, formato 17 = PDF)."""
    pdf = Path(carpeta).resolve() / (Path(docx).stem + ".pdf")
    pdf.unlink(missing_ok=True)
    entorno = {**os.environ, "DOCX_ENTRADA": str(Path(docx).resolve()), "PDF_SALIDA": str(pdf)}
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_WORD],
                       env=entorno, capture_output=True, timeout=300)
    if not pdf.exists():
        print("AVISO: Word no generó el PDF:\n" + r.stderr.decode("utf-8", "replace"))
        return None
    return pdf


def texto_por_pagina(pdf):
    with pymupdf.open(pdf) as d:
        return [re.sub(r"\s+", " ", p.get_text()) for p in d]


_run = subprocess.run


def sin_portada(js, spec):
    """Copia build_docx.js junto al spec temporal, sin la primera sección (la portada)."""
    fuente, ancla = Path(js).read_text(encoding="utf-8"), "const doc = new Document("
    if fuente.count(ancla) != 1:
        sys.exit("ERROR: cambió build_docx.js y no se puede quitar la portada")
    copia = Path(spec).with_name("build_sin_portada.js")
    copia.write_text(fuente.replace(ancla, "sections.shift();\n" + ancla), encoding="utf-8")
    return str(copia)


# Portada compacta con el texto de la primera sección entre el título y el autor
CAMBIOS_PORTADA = [
    ("spacing: { before: 500, after: 700 }", "spacing: { before: 300, after: 600 }"),
    ("before: 900, after: 900, color: ACC", "before: 600, after: 600, color: ACC"),
    ("spacing: { after: 1100 }, children: [] }));", """spacing: { after: 440 }, children: [] }));
  const s0 = spec.secciones[0];
  out.push(c(s0.titulo, 14, { bold: true, after: 140, color: ACC }));
  s0.bloques.forEach(b => out.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 500, right: 500 },
    spacing: { after: 800, line: LINE }, children: runs(b.texto, { size: 24 }) })));"""),
    ("autores.length - 1 ? 700 : 60", "autores.length - 1 ? 360 : 60"),
    ("const doc = new Document(", "sections.splice(1); const doc = new Document("),
]


def solo_portada(js, spec):
    """Copia build_docx.js con la portada como única página."""
    fuente = Path(js).read_text(encoding="utf-8")
    for viejo, nuevo in CAMBIOS_PORTADA:
        if fuente.count(viejo) != 1:
            sys.exit(f"ERROR: cambió build_docx.js y no se encuentra: {viejo}")
        fuente = fuente.replace(viejo, nuevo)
    copia = Path(spec).with_name("build_solo_portada.js")
    copia.write_text(fuente, encoding="utf-8")
    return str(copia)


def localiza(paginas, entradas, con_indice):
    """Sin portada el cuerpo empieza en la página 1; el original supone que empieza en la 2."""
    if not (SIN_PORTADA or SOLO_PORTADA):
        return _localiza(paginas, entradas, con_indice)
    pag, cuerpo = _localiza(["", *paginas], entradas, con_indice)
    return [x and x - 1 for x in pag], cuerpo - 1


def run_adaptado(args, *a, **k):
    """Intercepta pdftoppm (la vista previa) y node cuando cambia la portada; lo demás pasa igual."""
    if (SIN_PORTADA or SOLO_PORTADA) and isinstance(args, list) and args and args[0] == "node":
        args = ["node", (sin_portada if SIN_PORTADA else solo_portada)(args[1], args[2]), *args[2:]]
    if isinstance(args, list) and args and args[0] == "pdftoppm":
        pdf, prefijo = args[-2], Path(args[-1])
        with pymupdf.open(pdf) as d:
            for i, p in enumerate(d, 1):
                p.get_pixmap(dpi=80).save(f"{prefijo}-{i:02d}.jpg")
        return None
    return _run(args, *a, **k)


gp.to_pdf = word_a_pdf
gp.pdf_pages_text = texto_por_pagina
gp.subprocess.run = run_adaptado
_localiza, gp.locate_pages = gp.locate_pages, localiza
SIN_PORTADA = SOLO_PORTADA = False

if __name__ == "__main__":
    ruta = next((x for x in sys.argv[1:] if x.endswith(".json")), None)
    config = json.loads(Path(ruta).read_text(encoding="utf-8")).get("config", {}) if ruta else {}
    SIN_PORTADA, SOLO_PORTADA = bool(config.get("sin_portada")), bool(config.get("solo_portada"))
    gp.main()
