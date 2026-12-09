"""Láminas de los capítulos 6 y 7: la taza (resultados y decisiones) y la receta (reproducibilidad), con el cierre."""
import importlib
import math
import subprocess
import sys
from collections import Counter

from piezas_cafe import APAGADO, CARAMELO, CEREZA, ESPRESSO, HOJA, LECHE, RAIZ, REPO, TIPO_TEXTO, Grafica, barras, grano, mapa, svg, taza_arriba
from armado_cafe import celdas, cifra, de_codigo, lamina, lee_json, leyenda, numerados, portadilla, renglones, simple, tecnica
from comun_reporte import F5, PORTADA, lee, n
from laminas_datos import CORTO, mun

bc = lee_json(F5 / "beneficio_costo_resumen.json")
grupos = lee(F5 / "preguntas_grupos.csv").set_index("grupo")
plan = lee(F5 / "plan_accion.csv").set_index("medida")
precios = lee(F5 / "precios_brecha.csv").set_index("anio").parte_productor_pct
cotejo = {d: lee(RAIZ / f"outputs/fase6/cotejo/{d}_cotejo.csv") for d in ("reporte", "resumen")}
corrida = lee(RAIZ / "outputs/fase6/cotejo/corrida_completa.csv")
equilibrio = math.ceil(lee(F5 / "bc_equilibrio.csv").query("unidad_geo == 'Veracruz' and medida == '5. Venta organizada' and horizonte == 10").valor.iloc[0])
FOCO = "Grande y rinde poco"
VENTA_200 = bc["venta_grupos_200"]["Veracruz"]["10"]
COSTO_VENTA = plan.costo_total_mill_alto["5. Venta organizada"]          # grupos de 200 socios
PUBLICOS = [x for x in subprocess.run(["git", "ls-files", "scripts"], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\n")
            if x and not x.startswith("scripts/07_presentacion/")]          # se cuenta el análisis y los documentos, no esta presentación


def pasos_publicos():
    """Pasos de 00_ejecutar_todo.py que corren con los scripts que están en GitHub."""
    sys.path.insert(0, str(RAIZ / "scripts"))
    todo = importlib.import_module("00_ejecutar_todo")
    fuera = {d for d, s in todo.NO_PUBLICOS.items() if f"scripts/06_reporte/{s}" not in PUBLICOS}
    return [p[0] for p in todo.PASOS if f"scripts/{p[0]}" in PUBLICOS and not any(len(p) > 1 and f"/{d}/" in p[1] for d in fuera)]


# ------------------------------------------------------------------ 6. la taza
def brecha():
    g, f = mun.set_index("cvegeo").grupo, grupos.loc[FOCO]
    w, trazos, _ = mapa(690, lambda c: None if c not in g.index else CEREZA if g[c] == FOCO else "#A9C6A6", "#EADFCD", LECHE)
    top = mun[mun.grupo == FOCO].sort_values("brecha_mxn", ascending=False).head(5)
    filas = [(CORTO.get(r.municipio, r.municipio), r.brecha_mxn / 1e6, n(r.brecha_mxn / 1e6), CEREZA) for r in top.itertuples()]
    ley = leyenda(*((svg(32, 28, f'<rect x="0" y="0" width="32" height="28" rx="5" fill="{c}"/>', t), t) for c, t in ((CEREZA, "Grandes que rinden poco"), ("#A9C6A6", "Otros cafetaleros"))))
    lamina("brecha", f"""<h2>{f.municipios:.0f} municipios tienen {f.pct_brecha:.0f}% de lo que falta por producir</h2>
<p class="tec">Brecha contra el percentil 75 del rendimiento de su propia zona, promedio de 2019 a 2025 · Python, pandas</p>
<div class="cuerpo">{svg(w, 690, trazos, "Mapa de Veracruz con los municipios grandes que rinden poco en rojo")}<div style="width:850px;display:flex;flex-direction:column;gap:34px">
<div>{ley}<p class="tit" style="margin-top:20px">Valor de lo que falta en los cinco primeros, millones al año</p>{barras(filas, 850, 50, 270, 7.4, "Los cinco municipios con mayor brecha, encabezados por Tezonapa", 32)}</div>
{simple(f"Cada municipio se compara con los mejores de su zona, no con todo el estado. Los que están en rojo cosechan mucha superficie, pero sacan {f.rend_t_ha:.2f} toneladas por hectárea.")}</div></div>""", 6, "05_resultados/03_preguntas.py")


def parte_precio():
    p = bc["precios"]
    a, b = p["parte_2003_2007"], p["parte_por_periodo"]["2020-2025"]
    g = Grafica(1120, 620, (2003, 2025), (0, 60), izq=80, der=40, arr=20, aba=56)
    g.reja_y((0, 20, 40, 60), "{}%", base=0).reja_x((2003, 2010, 2015, 2020, 2025), linea=False).linea(precios.index, precios, APAGADO, 5).puntos(precios.index, precios, CARAMELO, 9)
    g.linea([2003, 2007], [a, a], HOJA, 9).linea([2020, 2025], [b, b], CEREZA, 9)
    g.texto(g.x(2005), g.y(12.5), f"{a:.1f}%", "gran", "center", 260, TIPO_TEXTO[1]).texto(g.x(2005), g.y(5), "promedio 2003-2007", "ej", "center", 300)
    g.texto(g.x(2022), g.y(12.5), f"{b:.1f}%", "gran", "center", 260, CEREZA).texto(g.x(2022), g.y(5), "promedio 2020-2025", "ej", "center", 300)
    tecnica("parte-precio", "El productor recibe una parte menor del precio", "Precio pagado en Veracruz (SIAP) entre el internacional del arábica (Banco Mundial), en café verde · Python, pandas", g.html("Parte del precio internacional que recibe el productor de 2003 a 2025"),
            "De cada 100 pesos que vale el café en el mercado mundial, al productor le llegaban unos 40. Ahora le llegan unos 31. La parte sube y baja cada año, por eso se comparan promedios.",
            6, "05_resultados/02_beneficio_costo.py", rotulo="Parte del precio internacional que recibe el productor")


def precio_rendimiento():
    v, r = bc["precios"]["contrafactual_mill"], bc["brecha_neta_mill"]
    e, g = 2.6, Grafica(1700, 470, fondo=ESPRESSO, tinta=LECHE)
    for y, x, et, c in ((60, v, "Recibir la misma parte del precio que en 2003-2007", "#E3B27E"), (300, r, "Cerrar toda la brecha de rendimiento, ya pagados los costos", "#8FAE7B")):
        g.rect(0, y, x * e, y + 130, c, 6).texto(0, y - 34, et, "et", "left", 1000, LECHE).texto(x * e + 28, y + 65, f"{x:.0f}", "gran", "left", 220, c)
    lamina("precio-rendimiento", f"""<h2>El precio pesa más que el rendimiento</h2>
<p class="tec">Dos escenarios con la misma vara: millones de pesos de 2025 al año para los productores · Python, pandas</p>
<div class="abajo">{g.html("Recuperar la parte del precio vale 529 millones al año; cerrar la brecha de rendimiento deja 69")}
{simple("Producir más también cuesta más: hay que cosechar y cuidar el cafetal. Por eso queda poco. Las dos cifras son topes para comparar; ninguna medida los alcanza por sí sola.", True, True)}</div>""", 6, "05_resultados/02_beneficio_costo.py", "oscura")


def cod_valor():
    de_codigo("codigo-valor", "Los pesos del futuro se traen a hoy", "Valor presente con tasa real de 10% y punto de equilibrio por bisección · Python", "05_resultados/02_beneficio_costo.py", '''
def vp(flujo, tasa=TASA):
    """Valor presente de una lista que empieza en el año 1."""
    return sum(x / (1 + tasa) ** (i + 1)
               for i, x in enumerate(flujo))
…
def raiz(f, a, b):
    …
    if f(a) > 0 or f(b) < 0:
        return None
    for _ in range(80):
        c = (a + b) / 2
        a, b = (c, b) if f(c) < 0 else (a, c)
    return (a + b) / 2
''', f"Un peso dentro de diez años vale menos que uno hoy. La primera función hace esa conversión. La segunda busca el punto donde una medida apenas recupera su costo: así se supo que un grupo de venta necesita {equilibrio} socios.", 6, "grande")


def que_es_medida():
    celdas("que-es-medida", "Seis medidas en las que se puede invertir", [
        ("Venta en grupos de 200", "200 productores o más juntan su cosecha y la venden directo a cooperativas o exportadores, a mejor precio."),
        ("Alerta temprana", "Un aviso anual: el modelo señala qué municipios tienen más riesgo de una mala cosecha, para que se preparen a tiempo."),
        ("Seguro agrícola", "Se paga una cuota y, si la cosecha cae más de 15%, el seguro cubre parte de la pérdida."),
        ("Asistencia técnica", "Dos años de acompañamiento para podar, fertilizar y controlar plagas."),
        ("Renovación del cafetal", "Cambiar los cafetos viejos por variedades que resisten la roya y producen más."),
        ("Sombra", "Sembrar árboles que protejan al cafeto del calor.")], 6, "docs/fases/FASE_5_Resultados_Interpretacion.md", tec="En qué consiste cada una, antes de comparar cuánto regresan")


def medidas():
    m = bc["bc_10"]
    d = [("Venta en grupos de 200", VENTA_200), ("Alerta temprana", m["4a. Alerta temprana"]["medio"]), ("Seguro agrícola", m["4b. Seguro"]["medio"]),
         ("Asistencia técnica", m["3. Asistencia técnica"]["medio"]), ("Renovación del cafetal", m["1. Renovación"]["medio"]), ("Sombra", m["2. Sombra"]["medio"])]
    al = m["4a. Alerta temprana"]
    tecnica("medidas", "Vender en grupo es lo que más regresa", "Beneficio entre costo a 10 años, escenario medio, tasa real de 10% · Python, pandas",
            barras([(a, v, f"{v:.2f}", HOJA if v >= 1.1 else CARAMELO if v >= 1 else APAGADO) for a, v in d], 1120, 92, 360, 340, "Beneficio por peso: venta en grupos 1.89, alerta 1.20, seguro 1.01, asistencia 0.28, renovación 0.22 y sombra 0.06", 52, (1, "se recupera el peso")),
            f"Arriba de 1 se gana y abajo se pierde. El tamaño del grupo decide: la venta recupera su costo desde {equilibrio} socios. La alerta supone que el aviso evita 1% de la pérdida; según cuánto evite, iría de {al['bajo']:.2f} a {al['alto']:.2f}.",
            6, "05_resultados/02_beneficio_costo.py", rotulo="Pesos que regresan por cada peso gastado")


def decisiones():
    numerados("decisiones", "Tres decisiones para que la taza no se enfríe", [
        ("Financiar la venta en grupos de 200 socios o más", f"{COSTO_VENTA:.0f} millones de pesos, una sola vez, para 10% de los productores."),
        ("Probar una alerta temprana de malas cosechas", f"{plan.costo_unitario_medio['4a. Alerta temprana'] / 1e6:.1f} millones de pesos al año para los {len(mun)} municipios."),
        ("Medir en pilotos la asistencia, la sombra y la renovación", "Con un grupo de comparación, y crecer solo si recuperan su costo.")], 6, "05_resultados/02_beneficio_costo.py")


def como_leer():
    renglones("como-leer", "Cómo leer estos resultados", [
        ("Asociación", "Los modelos dicen qué va junto con qué. No prueban que una cosa cause la otra."),
        ("El calor", "El signo se mantiene, pero el tamaño depende de la fuente de temperatura. Por eso se da un rango."),
        ("La alerta", "Ordena bien quién corre más riesgo. La prueba tuvo pocas malas cosechas, así que su probabilidad exacta se debe tomar con cuidado."),
        ("Los montos", "Las pérdidas y lo que falta por producir son topes, en pesos de 2025. Los efectos de las medidas vienen de estudios hechos en otros lugares.")], 6, "docs/fases/FASE_5_Resultados_Interpretacion.md")


# ------------------------------------------------------------------ 7. la receta
def un_comando():
    p = pasos_publicos()
    c = Counter(x[:2] for x in p)
    et = [("01", "Verificar los crudos"), ("02", "Limpiar y unir"), ("03", "Revisar supuestos"), ("04", "Ajustar los modelos"), ("05", "Pasar a pesos"), ("06", "Escribir los documentos")]
    assert sum(c.values()) == len(p) and set(c) == {k for k, _ in et}
    g = Grafica(1120, 480)
    for i, (k, t) in enumerate(et):
        y = 40 + i * 80
        g.texto(350, y, t, "et", "right", 350)
        g.d += "".join(grano(390 + j * 50, y, 21, -28, i) for j in range(c[k]))
        g.texto(390 + c[k] * 50, y, str(c[k]), "et fuerte", "left", 60)
    orden = '<div class="cod grande" style="width:1120px"><div class="lineas"><p>python scripts/00_ejecutar_todo.py</p></div></div>'
    tecnica("un-comando", "Todo el proyecto corre con un comando", f"{len(p)} pasos en orden, de los datos crudos a los documentos · Python y R", f'<div style="display:flex;flex-direction:column;gap:36px">{orden}{g.html("Pasos de cada etapa")}</div>',
            "Cada grano es un paso. Si un archivo crudo cambió o un paso falla, el programa se detiene y dice desde dónde seguir. La corrida completa toma unos 10 minutos en una laptop.", 7, "00_ejecutar_todo.py")


def cod_cotejo():
    total = sum(map(len, cotejo.values()))
    assert all(d.ok.all() for d in cotejo.values())
    frase = next(x for x in cotejo["reporte"].esperado if x.startswith("AUC de"))
    de_codigo("codigo-cotejo", f"{total} frases con cifras se comprueban solas", f"Cotejo automático del texto contra las tablas: {len(cotejo['reporte'])} reglas del reporte y {len(cotejo['resumen'])} del resumen · Python", "06_reporte/03_cotejo_cifras.py", '''
def c(frase, *valores):
    """Regla: la frase con sus huecos llenos debe aparecer al menos una vez."""
…
c("AUC de {} (IC 95% de {} a {}) en años que el modelo no vio; la regla simple da {}",
  v(L3.auc, 2), v(L3.auc_inf, 2), v(L3.auc_sup, 2), v(pe.auc, 2))
''', f"Los huecos se llenan con los números de las tablas y la frase completa se busca en el reporte: «{frase}». Si una cifra cambia y el texto no, el programa lo marca.", 7, "ancho grande")


def dos_corridas():
    d = corrida.assign(ext=corrida.archivo.str.rsplit(".").str[-1])
    q = d[d.resultado == "idéntico"].groupby("ext").size()
    otros = d[~d.resultado.isin(["idéntico", "solo aquí"])]
    assert len(otros) == 3 and (otros.resultado == "iguales hasta 1e-6").sum() == 1 and (d.ext == "png").sum() == q["png"]
    assert otros[otros.resultado == "DISTINTO"].archivo.str.startswith("outputs/fase1/").all()
    filas = [("Tablas (CSV)", q["csv"], str(q["csv"]), HOJA), ("Figuras (PNG)", q["png"], str(q["png"]), HOJA), ("Resúmenes (JSON)", q["json"], str(q["json"]), HOJA)]
    tecnica("dos-corridas", "Se corrió dos veces y dio lo mismo", "Segunda corrida desde los crudos, en una carpeta limpia, comparada archivo por archivo · Python", barras(filas, 1120, 150, 310, 4.6, "155 tablas, 67 figuras y 26 resúmenes idénticos", 74),
            "Repetir todo en una carpeta limpia muestra que nada depende de un resultado viejo. Solo una tabla de resultados cambia, y en el séptimo decimal. También se actualizó el registro de los archivos crudos.", 7, "99_comparar_corrida.py", rotulo="Archivos idénticos, byte por byte")


def herramientas():
    c = Counter()
    for x in PUBLICOS:
        if x.endswith((".py", ".R")):
            c[x.rsplit(".")[-1]] += len((RAIZ / x).read_text(encoding="utf-8").splitlines())
    celdas("herramientas", f"{n(c['py'] + c['R'])} líneas de código, en dos lenguajes", [
        ("Datos", "Python con pandas y numpy"), ("Mapas y clima", "geopandas, rasterio y xarray"), ("Multivariado", "R con psych, fpc, cluster y MASS"),
        ("Modelos lineales", "R con fixest, lmtest, car y robustbase"), ("Clasificación", "R con glm y pROC"), ("Documentos", "Word, PDF y esta presentación, generados con código")],
           7, "00_ejecutar_todo.py", tec=f"{n(c['py'])} líneas de Python y {n(c['R'])} de R en el repositorio")


def cierre():
    doc = "outputs/fase6"
    ligas = [("Resumen ejecutivo, 2 páginas", f"{doc}/resumen/preview/Resumen_Ejecutivo_Cafe_Veracruz.pdf"), ("Reporte técnico", f"{doc}/reporte/preview/Reporte_Cafe_Veracruz.pdf"),
             ("Documento completo, con decisiones y anexos", f"{doc}/completo/preview/Proyecto_Completo_Cafe_Veracruz.pdf"), ("El proceso, fase por fase", "docs/fases"), ("Todo el código", "scripts")]
    assert all((RAIZ / r).exists() for _, r in ligas)
    cuerpo = "".join(f'<p><a href="{REPO}/{"blob" if "." in r else "tree"}/main/{r}">{t}</a></p>' for t, r in ligas)
    dib = taza_arriba(1560, 560, 430, plato="#2E1C12", sombra="#23150D", asa=-142)
    dib += "".join(grano(x, y, r, a, color="#6B4226", surco="#2E1C12", brillo="#A06B42") for x, y, r, a in ((1010, 900, 44, 30), (1096, 968, 38, -20)))
    lamina("cierre", f"""<div class="fondo" style="position:absolute;left:0px;top:0px;width:1920px;height:1080px">{svg(1920, 1080, dib, "Taza de café vista desde arriba")}</div>
<h2 style="width:900px;font-size:76px">Para seguir leyendo</h2>
<div class="ligas" style="width:900px">{cuerpo}</div>
<div style="margin-top:auto;width:900px"><p style="font-size:36px;font-weight:600">{PORTADA["autores"][0]}</p><p style="font-size:28px;color:#CDBCA5">{REPO.replace("https://", "")}</p></div>""", 7, clase="oscura")


ORDEN = [lambda: portadilla(6), brecha, parte_precio, precio_rendimiento, cod_valor, que_es_medida, medidas, decisiones, como_leer,
         lambda: portadilla(7), un_comando, cod_cotejo, dos_corridas, herramientas, cierre]
