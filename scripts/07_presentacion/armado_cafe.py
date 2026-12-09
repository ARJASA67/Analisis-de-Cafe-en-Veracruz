"""Armado de las láminas: pie con el avance, recuadro «En simple» y las plantillas que usan los módulos laminas_*.py."""
import json
import re

from piezas_cafe import DIBUJOS, HOJA_OSC, RAIZ, REPO, SURCO, TUESTE, codigo, grano, svg
from comun_reporte import PORTADA

DECK = RAIZ / "outputs" / "fase7" / "deck" / "project"
CAPITULOS = [("Cosecha", "Recolección de datos", "Se cortan las cerezas maduras. Aquí se juntan los datos públicos, cada uno desde su fuente oficial.", "cosecha"),
             ("Beneficio", "Limpieza, uniones y exploración", "Se quita la pulpa y se seca el grano. Aquí los archivos se limpian y se vuelven una sola base.", "beneficio"),
             ("Catación", "Supuestos y calidad", "Se prueba el grano antes de tostarlo. Aquí los datos se examinan antes de modelarlos.", "catacion"),
             ("Tueste", "Análisis multivariado", "El calor saca el sabor que el grano ya traía. Aquí aparecen los factores y las zonas cafetaleras.", "tueste"),
             ("Extracción", "Modelos lineales", "El agua separa lo que importa. Aquí se mide el efecto del clima y el riesgo de una mala cosecha.", "extraccion"),
             ("La taza", "Resultados", "Lo que se sirve: dónde está el problema, cuánto dinero vale y en qué conviene invertir.", "taza"),
             ("La receta", "Reproducibilidad", "Para que cualquiera pueda preparar la misma taza, y que sepa igual.", "receta")]
HECHAS, CSS_CAP = [], []


def lee_json(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ armado de las láminas
def avance(cap, oscura):
    """Siete granos que se van tostando; los capítulos que faltan van en gris."""
    vacio, sv = ("#4A3628", "#2E1C12") if oscura else ("#E2D5C2", "#FBF6EE")
    s = "".join(grano(19 + i * 42, 20, 16, -28, color=TUESTE[i] if i < cap else vacio, surco=SURCO[i] if i < cap else sv, brillo="none") for i in range(7))
    if oscura:      # sobre fondo oscuro el último tueste no se distingue: se le pone un borde claro
        s = "".join(f'<ellipse cx="{19 + i * 42}" cy="20" rx="18.5" ry="13.5" fill="none" stroke="#B5A28D" stroke-width="2" transform="rotate(-28 {19 + i * 42} 20)"/>' for i in range(cap)) + s
    return svg(296, 40, s, f"Capítulo {cap} de 7")


def pie_lamina(cap, script, oscura):
    if not cap:
        return f'<div class="pieza"><p>{PORTADA["titulo"]}</p><p>{len(HECHAS) + 1}</p></div>'
    liga = f'<p><a href="{REPO}/blob/main/{script}">{script}</a></p>' if script else ""
    return f'<div class="pieza"><div class="izq">{avance(cap, oscura)}<p>{cap}. {CAPITULOS[cap - 1][0]}</p></div>{liga}<p>{len(HECHAS) + 1}</p></div>'


def lamina(clave, cuerpo, cap=0, script="", clase="", pie=True):
    """Escribe la lámina. `script` es la ruta en el repositorio que aparece al pie."""
    assert clave not in HECHAS, clave
    if script:
        script = script if script.startswith(("scripts/", "data/", "docs/", "outputs/")) else f"scripts/{script}"
        assert (RAIZ / script).exists(), script
    if pie:
        cuerpo += "\n" + pie_lamina(cap, script, bool(clase))
    texto = f'<section id="{clave}" class="{clase}" data-transition="fade">\n{cuerpo}\n</section>\n'
    elementos = len(re.findall(r"<(?!/|svg|path|circle|rect|line|polyline|ellipse|g\b)\w", texto))
    assert elementos <= 200, (clave, elementos)
    (DECK / "slides").mkdir(parents=True, exist_ok=True)
    (DECK / "slides" / f"{clave}.html").write_text(texto, encoding="utf-8", newline="\n")
    HECHAS.append(clave)


def simple(dice, ancha=False, oscura=False):
    """Recuadro «En simple»: la explicación sin tecnicismos."""
    c = "#B4CDA1" if oscura else HOJA_OSC
    icono = svg(44, 40, f'<path d="M5,14h26v9a13,12 0 0 1 -26,0z" fill="{c}"/><path d="M31,17c10,-3 10,11 -1,10" fill="none" stroke="{c}" stroke-width="4"/><path d="M13,9c-3,-3 2,-4 0,-8M22,9c-3,-3 2,-4 0,-8" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>', "Taza")
    return f'<div class="simple{" ancha" if ancha else ""}"><div class="cab">{icono}<p>En simple</p></div><p class="dice">{dice}</p></div>'


def tecnica(clave, titulo, tec, visual, dice, cap, script, extra="", abajo=False, rotulo=""):
    """Lámina de técnica: resultado en el título, técnica y herramienta debajo, un solo dibujo y su explicación."""
    if rotulo:
        visual = f'<div><p class="tit">{rotulo}</p>{visual}</div>'
    cuerpo = (f'<div class="abajo">{visual}{simple(dice, True)}</div>' if abajo else
              f'<div class="cuerpo">{visual}<div class="lado">{extra}{simple(dice)}</div></div>')
    lamina(clave, f'<h2>{titulo}</h2>\n<p class="tec">{tec}</p>\n{cuerpo}', cap, script)


def de_codigo(clave, titulo, tec, ruta, texto, dice, cap, clase=""):
    """Lámina de código: un fragmento real y lo que hace."""
    bloque = codigo(ruta, texto, clase)
    cuerpo = (f'<div class="abajo">{bloque}{simple(dice, True, True)}</div>' if "ancho" in clase else
              f'<div class="cuerpo">{bloque}<div class="lado">{simple(dice, oscura=True)}</div></div>')
    lamina(clave, f'<h2>{titulo}</h2>\n<p class="tec">{tec}</p>\n{cuerpo}', cap, ruta, "oscura")


def cifra(valor, pie, clase=""):
    return f'<div><p class="cifra {clase}">{valor}</p><p class="pie">{pie}</p></div>'


def portadilla(k):
    nombre, ciencia, que, clave = CAPITULOS[k - 1]
    w, h, dib = DIBUJOS[k - 1]()
    x, y = 1810 - w, (1080 - h) // 2
    CSS_CAP.append(f".c{k} {{ background: {TUESTE[k - 1]}; }}")
    lamina(f"cap-{clave}", f"""<div class="fondo" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px">{svg(w, h, dib, nombre)}</div>
<p class="num">{k}</p>
<h1>{nombre}</h1>
<p class="ciencia">{ciencia}</p>
<p class="que">{que}</p>""", k, clase=f"capitulo c{k}")


def renglones(clave, titulo, filas, cap=0, script="", clase=""):
    cuerpo = "".join(f'<div class="renglon"><p class="rot">{a}</p><p class="que">{b}</p></div>' for a, b in filas)
    lamina(clave, f'<h2>{titulo}</h2>\n<div class="renglones">{cuerpo}</div>', cap, script, clase)


def numerados(clave, titulo, filas, cap=0, script="", clase="oscura"):
    cuerpo = "".join(f'<div class="renglon"><p class="num">{i}</p><div class="cont"><h3>{a}</h3><p class="texto">{b}</p></div></div>' for i, (a, b) in enumerate(filas, 1))
    lamina(clave, f'<h2>{titulo}</h2>\n<div class="renglones">{cuerpo}</div>', cap, script, clase)


def celdas(clave, titulo, filas, cap=0, script="", clase="", tec="", mitad=False):
    cuerpo = "".join(f'<div class="celda{" mitad" if mitad else ""}"><h3>{a}</h3><p class="texto">{b}</p></div>' for a, b in filas)
    linea = f'<p class="tec">{tec}</p>\n' if tec else ""
    lamina(clave, f'<h2>{titulo}</h2>\n{linea}<div class="rejilla">{cuerpo}</div>', cap, script, clase)


def tabla(clave, titulo, tec, columnas, filas, cap, script, dice=""):
    """columnas: (encabezado, ancho en %). La primera columna va en negritas."""
    t = "<table><tr>" + "".join(f'<th style="width:{a}%">{c}</th>' for c, a in columnas) + "</tr>"
    t += "".join("<tr>" + "".join(f"<td>{f'<b>{x}</b>' if i == 0 else x}</td>" for i, x in enumerate(f)) + "</tr>" for f in filas) + "</table>"
    lamina(clave, f'<h2>{titulo}</h2>\n<p class="tec">{tec}</p>\n<div class="abajo"><div style="width:1700px">{t}</div>{simple(dice, True) if dice else ""}</div>', cap, script)


def leyenda(*pares):
    """Leyenda: (svg, texto)."""
    return '<div class="ley">' + "".join(f"{a}<p>{b}</p>" for a, b in pares) + "</div>"
