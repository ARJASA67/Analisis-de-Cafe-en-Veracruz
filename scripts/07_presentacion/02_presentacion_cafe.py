"""Presentación del proyecto, contada como el proceso del café: del grano a la taza.

Es para quien llega al repositorio y quiere entender el proyecto sin abrir cada archivo. Cada lámina muestra una sola
cosa: una técnica, una gráfica o un fragmento de código. Las gráficas se dibujan desde las tablas de las fases, los
fragmentos se comparan con los scripts y las cifras escritas a mano se comprueban en `revisa`.

Escribe outputs/fase7/deck/project/ (una lámina por archivo, el índice y el estilo) y el PDF, hecho con Edge o Chrome.

Uso (desde la raíz):
    python -X utf8 scripts/07_presentacion/02_presentacion_cafe.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from piezas_cafe import CSS, FUENTES, RAIZ, VISTA  # noqa: E402
from armado_cafe import CAPITULOS, CSS_CAP, DECK, HECHAS  # noqa: E402
from comun_reporte import PORTADA  # noqa: E402
import laminas_datos  # noqa: E402
import laminas_modelos  # noqa: E402
import laminas_resultados  # noqa: E402

SALIDA = RAIZ / "outputs" / "fase7"
NAVEGADORES = [Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
               Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")]
ORDEN = laminas_datos.ORDEN + laminas_modelos.ORDEN + laminas_resultados.ORDEN


# ------------------------------------------------------------------ cifras escritas a mano
def revisa():
    """Lo que está escrito a mano en las láminas: cifras contra las tablas y parámetros contra los scripts que los usan."""
    esc, bc, g = laminas_modelos.esc, laminas_resultados.bc, laminas_resultados.grupos.loc[laminas_resultados.FOCO]
    uno, dos = (sorted(abs(v["pct"][0]) for v in esc[k].values()) for k in ("+1 °C", "+2 °C"))
    igual = {"municipios con la brecha (lámina 2)": (g.municipios, 35), "+1 °C": ([round(uno[0], 1), round(uno[-1] - .01, 1)], [7.5, 14.4]), "+2 °C": ([round(dos[0], 1), round(dos[-1], 1)], [14.4, 26.8]),
             "caída del rendimiento (índice)": (round(100 * (1 - laminas_datos.serie.rendimiento_t_ha[2025] / laminas_datos.serie.rendimiento_t_ha[2003])), 23),
             "precio sobre rendimiento": (bc["precios"]["contrafactual_mill"] > bc["brecha_neta_mill"], True)}
    mal = {k: v for k, v in igual.items() if v[0] != v[1]}
    assert not mal, mal
    en_codigo = [("04_modelos/01_pca_factores.R", r"N_ITER <- 1000\b"), ("04_modelos/01_pca_factores.R", r"PHI_OBLICUA <- 0\.32\b"), ("04_modelos/02_clustering.R", r"B_BOOT <- 500\b"), ("04_modelos/02_clustering.R", r"JACCARD_MIN <- 0\.75\b"),
                 ("04_modelos/05_logistica.R", r"INICIO_VENTANA <- 2010\b"), ("04_modelos/05_logistica.R", r"FIN_ENTRENA <- 2018\b"), ("04_modelos/08_optimos.R", r"B_BOOT <- 2000\b"), ("05_resultados/02_beneficio_costo.py", r"TASA = 0\.10\b"),
                 ("05_resultados/02_beneficio_costo.py", r"ALERTA_F = .*medio=\.01\b"), ("05_resultados/02_beneficio_costo.py", r"COM_N = .*alto=200\b"), ("03_supuestos/01_panel_modelado.py", r"reps: int = 50\b"), ("02_limpieza/03b_altitud_cafe.py", r"FRANJA = \(300\.0, 1800\.0\)")]
    falta = [x for x in en_codigo if not re.search(x[1], (RAIZ / "scripts" / x[0]).read_text(encoding="utf-8"))]
    assert not falta, falta


# ------------------------------------------------------------------ salida
def navegador(*args):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as perfil:
        return subprocess.run([str(next(x for x in NAVEGADORES if x.exists())), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--virtual-time-budget=15000", *args],
                              check=True, capture_output=True, timeout=240).stdout.decode("utf-8", "replace")


MEDIR = """<script>document.fonts.ready.then(() => { const mal = [];
for (const s of document.querySelectorAll('section')) { const b = s.getBoundingClientRect(), pie = s.querySelector('.pieza'), tope = pie ? pie.getBoundingClientRect().top - b.top : 1080;
 for (const e of s.querySelectorAll('h1,h2,h3,p,td,th,svg,.simple,.cod')) { if (e.closest('.fondo') || e.closest('.pieza')) continue; const r = e.getBoundingClientRect();
  let x1 = r.right - b.left, y1 = r.bottom - b.top, x0 = r.left - b.left;
  if (e.matches('.l')) { const g = document.createRange(); g.selectNodeContents(e); const q = g.getBoundingClientRect(); x0 = q.left - b.left; x1 = q.right - b.left; }
  if (e.scrollWidth > e.clientWidth + 2 && e.matches('p,.cod')) mal.push(s.id + ' | ancho ' + e.scrollWidth + '>' + e.clientWidth + ' | ' + e.textContent.slice(0, 50));
  if (y1 > tope - 4 || x1 > 1900 || x0 < 20 || r.top - b.top < 20) mal.push(s.id + ' | fuera x ' + Math.round(x0) + '-' + Math.round(x1) + ' y ' + Math.round(y1) + ' tope ' + Math.round(tope) + ' | ' + e.tagName + ' ' + e.textContent.slice(0, 50)); }
 const ls = [...s.querySelectorAll('.l')].map(e => { const g = document.createRange(); g.selectNodeContents(e); const q = g.getBoundingClientRect(); return [q, e.textContent]; });
 for (let i = 0; i < ls.length; i++) for (let j = i + 1; j < ls.length; j++) { const a = ls[i][0], c = ls[j][0];
  if (Math.min(a.right, c.right) - Math.max(a.left, c.left) > 3 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 8) mal.push(s.id + ' | encimados: ' + ls[i][1].slice(0, 30) + ' / ' + ls[j][1].slice(0, 30)); } }
const q = document.createElement('pre'); q.id = 'medidas'; q.textContent = mal.join('\\n'); document.body.appendChild(q); });</script>"""


def pdf(css):
    """PDF de todas las láminas. Antes mide en el navegador si algún texto se sale o se encima con otro."""
    cuerpo = "".join((DECK / "slides" / f"{k}.html").read_text(encoding="utf-8") for k in HECHAS)
    cabeza = (f'<!DOCTYPE html><html lang="es-MX"><head><meta charset="utf-8"><title>{PORTADA["titulo"]}</title><link rel="stylesheet" href="{FUENTES}">'
              f"<style>{css}{VISTA}</style></head><body>{cuerpo}")
    vista = SALIDA / "vista_previa.html"
    vista.write_text(cabeza + MEDIR + "</body></html>", encoding="utf-8")
    dom = navegador("--dump-dom", "--window-size=1920,1080", vista.as_uri())
    m = re.search(r'<pre id="medidas">(.*?)</pre>', dom, re.S)
    assert m, "el navegador no midió las láminas"
    print("Textos fuera de lugar:\n" + m.group(1) if m.group(1).strip() else "Ningún texto fuera de lugar")
    vista.write_text(cabeza + "</body></html>", encoding="utf-8")
    destino = SALIDA / "Presentacion_Cafe_Veracruz.pdf"
    destino.unlink(missing_ok=True)
    navegador("--no-pdf-header-footer", f"--print-to-pdf={destino}", vista.as_uri())
    assert destino.exists(), "el navegador no escribió el PDF"
    vista.unlink()
    return destino


def main():
    revisa()
    shutil.rmtree(DECK / "slides", ignore_errors=True)
    for f in ORDEN:
        f()
    css = CSS.lstrip() + "\n".join(CSS_CAP) + "\n"
    cara = lambda fam: {"family": fam, "href": FUENTES}                             # noqa: E731
    secciones = {"inicio": {"description": "El rendimiento del café cayó 23%; el proyecto pregunta dónde, cuánto cuesta y qué hacer.", "start": "portada"}}
    secciones |= {c[3]: {"description": f"{c[0]}: {c[1].lower()}.", "start": f"cap-{c[3]}"} for c in CAPITULOS if f"cap-{c[3]}" in HECHAS}
    indice = {"v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-08T01:05:06Z"}, "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]}, "title": PORTADA["titulo"],
              "order": HECHAS, "cover": "portada", "sections": secciones,
              "faces": {"bitter": cara("Bitter"), "work-sans": cara("Work Sans"), "jetbrains-mono": cara("JetBrains Mono")}, "designSystems": []}
    (DECK / "deck.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    (DECK / "deck.css").write_text(css, encoding="utf-8", newline="\n")
    print(pdf(css).relative_to(RAIZ), f"con {len(HECHAS)} láminas")


if __name__ == "__main__":
    main()
