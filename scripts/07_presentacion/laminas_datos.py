"""Láminas de la apertura y de los capítulos 1 a 3: cosecha, beneficio y catación (datos, limpieza y supuestos)."""
import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr
from shapely.geometry import box

from piezas_cafe import (APAGADO, CAFE, CARAMELO, CEREZA, CREMA, EJE, ESPRESSO, GRIS, HOJA, LECHE, RAIZ, RAYA, TINTA, TIPO_TEXTO,
                         Grafica, barras, grano, mapa, marca, svg, taza_arriba)
from armado_cafe import CAPITULOS, celdas, cifra, de_codigo, lamina, lee_json, leyenda, numerados, portadilla, renglones, tabla, tecnica
from comun_reporte import F2, F3, F4, F5, PORTADA, ic, lee, n

PROC = RAIZ / "data" / "processed"
serie = lee(RAIZ / "outputs/dashboards/serie_estatal.csv").set_index("anio")
mun = lee(F5 / "preguntas_municipios.csv")
muni = lee(F4 / "consultas_municipios.csv")
manifiesto = lee(RAIZ / "data/raw/MANIFIESTO.csv")
eda = lee_json(F2 / "eda_resumen.json")
clima = lee_json(F2.parent / "clima_resumen.json")
siap = lee_json(F2.parent / "siap_panel_resumen.json")
sup = lee_json(F3 / "supuestos_resumen.json")
criterios = lee(F4 / "pca_factores_criterios.csv").set_index("bloque")
BLOQUES = [("estructural", "Los productores"), ("social", "La población"), ("clima", "El clima y el terreno")]
CORTO = {"Alto Lucero de Gutiérrez Barrios": "Alto Lucero", "Cosautlán de Carvajal": "Cosautlán", "Zontecomatlán de López y Fuentes": "Zontecomatlán",
         "Huiloapan de Cuauhtémoc": "Huiloapan", "Mixtla de Altamirano": "Mixtla"}


# ------------------------------------------------------------------ apertura
def portada():
    cafe = set(mun.cvegeo)
    w, trazos, _ = mapa(690, lambda c: "#FBF0DC" if c in cafe else None, "#A87548", "#6B4226", tolerancia=1200, grosor=1.6)
    dib = taza_arriba(1540, 540, 560, plato="#2E1C12", sombra="#23150D", asa=-142)
    dib += "".join(grano(x, y, r, a, color="#6B4226", surco="#2E1C12", brillo="#A06B42") for x, y, r, a in ((790, 930, 46, 30), (876, 1012, 40, -20), (742, 112, 38, -40)))
    dib += f'<g transform="translate({1492 - w / 2:.0f} 178)">{trazos}</g>'
    lamina("portada", f"""<div class="fondo" style="position:absolute;left:0px;top:0px;width:1920px;height:1080px">{svg(1920, 1080, dib, "Taza de café vista desde arriba con el mapa de Veracruz dibujado en la espuma; los 99 municipios cafetaleros resaltan en claro")}</div>
<h1>Se enfría<br>la taza</h1>
<p class="sub">La caída de la producción<br>de café en Veracruz</p>
<div class="datos"><p class="autor">{PORTADA["autores"][0]}</p><p>{PORTADA["carrera"]}</p><p>{PORTADA["materia"]}</p><p>{PORTADA["profesor"]}</p><p>{PORTADA["fecha"]}</p></div>""", clase="oscura portada", pie=False)


def treinta_segundos():
    renglones("treinta-segundos", "El proyecto en 30 segundos", [
        ("La pregunta", "Los cafetales de Veracruz rinden menos que antes. ¿En qué municipios y por qué, cómo afecta el clima y en qué conviene invertir?"),
        ("Los datos", f"{len(mun)} municipios cafetaleros, {len(serie)} años y {n(len(manifiesto))} archivos de fuentes públicas."),
        ("Los métodos", "Análisis de factores, clustering, discriminante, regresión con efectos fijos, regresión logística y beneficio entre costo."),
        ("La respuesta", "Lo que falta por producir se concentra en 35 municipios, pero el precio que recibe el productor pesa más que el rendimiento. Conviene empezar por vender en grupo.")])


def rendimiento():
    r = serie.rendimiento_t_ha
    renglones("rendimiento", "Qué es el rendimiento", [
        ("En una frase", "Cuántas toneladas de café cereza da cada hectárea que se cosecha."),
        ("Café cereza", "El fruto recién cortado, antes de quitarle la pulpa, secarlo y tostarlo."),
        ("Cómo se calcula", "Toneladas producidas entre hectáreas cosechadas. Una hectárea mide 100 por 100 metros. No cuenta lo sembrado que no se cosechó."),
        ("Un ejemplo", f"En 2025 Veracruz produjo {n(serie.produccion_t[2025])} toneladas en {n(serie.cosechada_ha[2025])} hectáreas: {r[2025]:.2f} toneladas por hectárea.")])


def caida():
    r = serie.rendimiento_t_ha
    g = Grafica(1120, 650, (2003, 2025), (0, 3), izq=60, der=60, arr=20, aba=56)
    g.rect(g.x(2014.5), g.arr, g.x(2018.5), g.h - g.aba, "#F3DDD3", 0).reja_y(range(4), base=0).reja_x((2003, 2010, 2016, 2025), linea=False)
    g.texto(g.x(2016.5), 62, "Crisis de<br>la roya", "ej", "center", 190, CEREZA).linea(r.index, r, CAFE, 6).puntos([2003, 2016, 2025], r[[2003, 2016, 2025]], CEREZA, 12)
    for a, dy, al in ((2003, 44, "left"), (2016, 44, "center"), (2025, -40, "center")):
        g.texto(g.x(a), g.y(r[a]) + dy, f"{r[a]:.2f}", "et fuerte", al, 110, CEREZA)
    tecnica("caida", f"Cada hectárea da {100 * (1 - r[2025] / r[2003]):.0f}% menos café que en 2003", "Rendimiento estatal de 2003 a 2025, con datos del SIAP",
            g.html("Rendimiento estatal: 2.41 en 2003, mínimo de 1.51 en 2016 y 1.87 en 2025"),
            "La misma tierra da menos. El golpe más fuerte fue la roya, un hongo que ataca la hoja del cafeto. Desde 2016 el rendimiento se recuperó solo en parte.", 0, "",
            rotulo="Toneladas de café cereza por hectárea")


def superficie():
    i = 100 * serie[["cosechada_ha", "produccion_t"]] / serie.loc[2003, ["cosechada_ha", "produccion_t"]]
    a, b = i.cosechada_ha[2025], i.produccion_t[2025]
    g = Grafica(1120, 650, (2003, 2025), (0, 125), izq=70, der=210, arr=20, aba=56)
    g.reja_y((0, 25, 50, 75, 100, 125), base=0).reja_x((2003, 2010, 2016, 2025), linea=False)
    g.linea(i.index, i.cosechada_ha, HOJA, 6).linea(i.index, i.produccion_t, CAFE, 6).puntos([2025], [a], HOJA, 11).puntos([2025], [b], CAFE, 11)
    g.texto(g.x(2025) + 24, g.y(a) - 4, f"Superficie<br>+{a - 100:.1f}%", "et fuerte", color=TIPO_TEXTO[1]).texto(g.x(2025) + 24, g.y(b) + 10, f"Producción<br>−{100 - b:.0f}%", "et fuerte", color=CAFE)
    tecnica("superficie", "La superficie es casi la misma; lo que cayó es el rendimiento", "Superficie cosechada y producción, con datos del SIAP", g.html("La superficie cosechada casi no cambia y la producción baja 22 por ciento"),
            "Veracruz cosecha casi las mismas hectáreas que en 2003. Por eso el proyecto estudia el rendimiento: las toneladas que da cada hectárea.", 0, "", rotulo="Cambio desde 2003 (2003 = 100)")


def preguntas():
    numerados("preguntas", "Tres preguntas guían el proyecto", [
        ("¿En qué municipios rinde mejor y peor el café, y por qué?", "Comparar a cada municipio con los que se le parecen."),
        ("¿Cómo afecta el clima al rendimiento del café?", "Medir cuánto baja con el calor y pasarlo a pesos."),
        ("¿En qué conviene invertir para producir y vender mejor el café?", "Saber cuánto regresa cada peso que se gasta.")])


def recorrido():
    cols = "".join(f'<div class="paso">{svg(200, 160, grano(100, 80, 90, -28, i), c[0])}<h3>{c[0]}</h3><p>{c[1]}</p></div>' for i, c in enumerate(CAPITULOS))
    lamina("recorrido", f"""<h2>Del grano a la taza: así está contado</h2>
<p class="tec">Cada capítulo es una etapa del café y una etapa del proyecto. Los granos al pie de cada lámina marcan el avance.</p>
<div class="pasos">{cols}</div>""")


def habilidades():
    celdas("habilidades", "Las técnicas, de principio a fin", [
        ("Recolección", "API con token, servicios de mapas, NetCDF y colas de trabajos"), ("Datos geoespaciales", "Mallas de clima, polígonos municipales y modelo de elevación"),
        ("Limpieza y uniones", "Una sola llave, uniones con candado e imputación con prueba"), ("Análisis multivariado", "Factores, k-medias, Ward y discriminante"),
        ("Modelos lineales", "Efectos fijos, errores robustos y regresión logística"), ("Validación", "Remuestreo, validación cruzada y prueba en años que el modelo no vio"),
        ("Del modelo a los pesos", "Escenarios con método delta y beneficio entre costo"), ("Reproducibilidad", "Un solo comando, huellas SHA-256 y cifras que se comprueban solas")], clase="oscura", mitad=True)


# ------------------------------------------------------------------ 1. cosecha
def fuentes():
    tabla("fuentes", "Siete temas para entender un cafetal", "Fuentes públicas, cada archivo con su registro en el manifiesto", (("Tema", 17), ("Qué aporta", 43), ("De dónde sale", 40)), [
        ("Producción", "Superficie, cosecha y precio por municipio y año", "SIAP"), ("Clima", "Temperatura, lluvia y sequía", "TerraClimate, ERA5-Land, SMN y UNAM"),
        ("Terreno", "Altitud y lugar de los cafetales", "Copernicus GLO-90 y MapSPAM"), ("Productores", "Manejo, crédito y asistencia técnica", "INEGI, Censo Agropecuario 2022"),
        ("Población", "Lengua, escolaridad y marginación", "INEGI, Censo 2020, y CONAPO"), ("Mercado", "Precio internacional, tipo de cambio e inflación", "Banco Mundial, Banxico e INEGI"),
        ("Eventos", "Declaratorias de desastre", "CENAPRED, CNPC y DOF")], 1, "data/raw/MANIFIESTO.csv")


def formas():
    celdas("formas", "Seis formas distintas de conseguir los datos", [
        ("Archivo directo", "El cierre agrícola del SIAP, completo, un archivo por año desde 2003"),
        ("API con token", "La inflación de INEGI y el tipo de cambio de Banxico"),
        ("Servicio de mapas (WCS)", "Las normales y los cambios de clima de la UNAM, recortados a Veracruz"),
        ("Recorte de NetCDF", "TerraClimate, mes por mes desde 1981, sin bajar el planeta entero"),
        ("Cola de trabajos", "ERA5-Land se pide a Copernicus, se espera turno y se recoge"),
        ("Formulario con sesión", "Las declaratorias de desastre por municipio, de CENAPRED")], 1, "01_recoleccion/00_ejecutar_fase1.py", tec="Un script por fuente · Python, requests y cdsapi")


def cod_descarga():
    de_codigo("codigo-descarga", "Una sola función descarga, revisa y registra", "Descargas con reintentos y escritura segura · Python, requests", "01_recoleccion/_descarga.py", '''
for intento in range(1, reintentos + 1):
    try:
        with requests.get(url, headers=encabezados, stream=True,
                          timeout=timeout, **kw) as r:
            r.raise_for_status()
            # Algunos portales (INEGI, Akamai) responden 200
            # con una página HTML de error
            …
            if "text/html" in tipo and destino.suffix.lower() not in (
                    ".html", ".htm"):
                raise RuntimeError(
                f"el servidor devolvió HTML en lugar de datos ({tipo})")
            tmp = destino.with_suffix(destino.suffix + ".tmp")
            with open(tmp, "wb") as f:
                for bloque in r.iter_content(1 << 20):
                    f.write(bloque)
            tmp.replace(destino)
        fila = registrar(destino, fuente, url_registro, nota)
''', "Si la descarga falla, lo intenta otra vez. Si llega una página de error disfrazada de archivo, la rechaza. El archivo solo toma su nombre final cuando está completo.", 1)


def huellas():
    f = manifiesto[manifiesto.fuente == "SIAP"].iloc[0]
    filas = [("fuente", f.fuente), ("archivo", f.archivo), ("fecha_descarga", f.fecha_descarga_utc), ("bytes", n(f.bytes)), ("nota", f.nota), ("sha256", f"{f.sha256[:32]}<br>{f.sha256[32:]}")]
    cuerpo = "".join(f'<div class="campo"><p class="llave">{a}</p><p class="valor">{b}</p></div>' for a, b in filas)
    tecnica("huellas", f"{n(len(manifiesto))} archivos, cada uno con su huella digital", "Manifiesto de datos con SHA-256 · Python, hashlib", f'<div class="ficha">{cuerpo}</div>',
            "La huella es un código que cambia si cambia una sola letra del archivo. Antes de cada corrida se recalculan todas. Si un dato se movió, el proyecto se detiene.",
            1, "data/raw/MANIFIESTO.csv", rotulo="Un renglón real del manifiesto")


def era5():
    with xr.open_dataset(RAIZ / "data/raw/clima/era5land_horaria/era5land_t2m_horaria_2019_04.nc") as d:
        q = d["t2m"].sel(latitude=19.45, longitude=-96.96, method="nearest")
        t = pd.Series(q.values - 273.15, index=pd.to_datetime(q.valid_time.values) - pd.Timedelta(hours=6))["2019-04-10":"2019-04-12"]
    assert len(t) == 72, len(t)
    lo, hi = np.floor(t.min() / 5) * 5, np.ceil(t.max() / 5) * 5
    g = Grafica(1120, 620, (0, 71), (lo - 2, hi + 2), izq=90, der=30, arr=20, aba=60)
    g.rect(g.x(23.5), g.arr, g.x(47.5), g.h - g.aba, CREMA, 0).reja_y(np.arange(lo, hi + 1, 5), "{:.0f} °C").linea(range(72), t.values, CARAMELO, 5)
    for k, dia in enumerate(("10 de abril", "11 de abril", "12 de abril")):
        s = t.values[24 * k:24 * k + 24]
        a, b = 24 * k + int(s.argmax()), 24 * k + int(s.argmin())
        g.puntos([a], [s.max()], CEREZA, 13).puntos([b], [s.min()], HOJA, 13, "cuadro")
        g.texto(g.x(a), g.y(s.max()) - 34, f"{s.max():.1f}", "et fuerte", "center", 100).texto(g.x(b), g.y(s.min()) + 36, f"{s.min():.1f}", "et fuerte", "center", 100)
        g.texto(g.x(24 * k + 11.5), g.h - 30, dia, "ej", "center", 200)
    e = manifiesto[manifiesto.fuente.str.contains("ERA5")]
    tecnica("era5", "De 24 temperaturas por día a una máxima y una mínima", "Agregación de ERA5-Land en hora local · Python, xarray",
            g.html("Temperatura por hora de tres días de abril de 2019 cerca de Coatepec, con la máxima y la mínima de cada día"),
            f"Son {len(e)} archivos por hora, de 2003 a 2025. El día se corta a medianoche de Veracruz; con la hora de Londres terminaría a las seis de la tarde. Si se va el internet, la descarga sigue donde se quedó.",
            1, "01_recoleccion/11_clima_era5land.py", rotulo="Temperatura por hora cerca de Coatepec, abril de 2019")


# ------------------------------------------------------------------ 2. beneficio
ESCALA = ["#EBDCC4", "#D3B48C", "#B07A45", "#7C4E2C", "#452A1A"]


def panel():
    p = lee(PROC / "panel_cafe_municipio_anio.csv").pivot(index="cvegeo", columns="anio", values="rendimiento_t_ha")
    p = p.loc[p.mean(axis=1).sort_values(ascending=False).index]
    assert p.shape == (106, 23)
    g = Grafica(1120, 640, (0, 23), izq=0, der=0, arr=0, aba=90)
    g.d += f'<rect x="0" y="0" width="1120" height="550" fill="{LECHE}" stroke="{RAYA}" stroke-width="2"/>'
    cortes, capas = [1, 1.5, 2, 2.5], {}
    for i, fila in enumerate(p.values):
        paso, j = [None if np.isnan(v) else int(np.digitize(v, cortes)) for v in fila], 0
        while j < 23:
            k = j
            while k < 23 and paso[k] == paso[j]:
                k += 1
            if paso[j] is not None:
                a = round(g.x(k)) - round(g.x(j))
                capas.setdefault(paso[j], []).append(f"M{g.x(j):.0f},{i * 550 / 106:.1f}h{a}v5.2h{-a}z")
            j = k
    g.d += "".join(f'<path d="{"".join(capas[k])}" fill="{ESCALA[k]}"/>' for k in sorted(capas))
    for a in (2003, 2010, 2016, 2025):
        g.texto(min(max(g.x(a - 2003 + .5), 34), 1086), 572, str(a), "ej", "center", 100)
    for k, et in enumerate(("menos de 1", "1 a 1.5", "1.5 a 2", "2 a 2.5", "más de 2.5")):
        g.rect(k * 192, 610, k * 192 + 26, 634, ESCALA[k]).texto(k * 192 + 36, 622, et, "ej", ancho=150)
    g.rect(975, 610, 1001, 634, LECHE, extra=f'stroke="{EJE}" stroke-width="2"').texto(1011, 622, "sin dato", "ej", ancho=105)
    s = siap["panel"]
    tecnica("panel", "La base: un renglón por municipio y por año", f"Panel de {s['municipios']} municipios × {len(serie)} años = {n(s['renglones'])} renglones · Python, pandas", g.html("Mapa de calor del rendimiento de 106 municipios en 23 años"),
            f"Cada raya horizontal es un municipio y cada columna, un año. Cafetalero es el que cosechó en 10 años o más: son {siap['cafetaleros']['10']} y hacen {siap['pct_produccion_estatal_cafetaleros_10']}% de la producción.",
            2, "02_limpieza/01_panel_siap.py", rotulo="Rendimiento de cada municipio y año, toneladas por hectárea")


def malla():
    m = gpd.read_file(RAIZ / "data/raw/inegi_mg/mgem_30_veracruz.geojson")
    geo = m[m.cvegeo.astype(int) == 30038].to_crs(4326).geometry.iloc[0]
    with xr.open_dataset(next((RAIZ / "data/raw/clima/terraclimate/tmax").glob("*.nc"))) as d:
        lat, lon = d.lat.values, d.lon.values
    dy, dx = abs(lat[1] - lat[0]), abs(lon[1] - lon[0])
    x0, y0, x1, y1 = geo.bounds
    cel = [(a, o, box(o - dx / 2, a - dy / 2, o + dx / 2, a + dy / 2)) for a in lat for o in lon if x0 - dx / 2 < o < x1 + dx / 2 and y0 - dy / 2 < a < y1 + dy / 2]
    xs, ys = [c[1] for c in cel], [c[0] for c in cel]
    lim = min(xs) - dx / 2, max(xs) + dx / 2, min(ys) - dy / 2, max(ys) + dy / 2
    e = min(1080 / (lim[1] - lim[0]), 640 / (lim[3] - lim[2]))
    g = Grafica(round((lim[1] - lim[0]) * e), round((lim[3] - lim[2]) * e), lim[:2], lim[2:], izq=0, der=0, arr=0, aba=0)
    verdes, cuantas = ["#E1E9D6", "#C6D6B8", "#A5C198", "#82AC7C"], 0
    for a, o, c in cel:
        f = c.intersection(geo).area / c.area
        cuantas += f > 0
        g.rect(g.x(o - dx / 2) + 2, g.y(a + dy / 2) + 2, g.x(o + dx / 2) - 2, g.y(a - dy / 2) - 2, verdes[min(int(f * 4), 3)] if f else "#F4EDE2")
        if f:
            g.texto(g.x(o), g.y(a), f"{100 * f:.0f}%" if f >= .005 else "&lt;1%", "ej", "center", 90, TINTA)
    pol = max(getattr(geo, "geoms", [geo]), key=lambda q: q.area).simplify(.0008)
    g.d += f'<path d="M{"L".join(f"{g.x(a):.1f},{g.y(b):.1f}" for a, b in pol.exterior.coords)}Z" fill="none" stroke="{ESPRESSO}" stroke-opacity=".6" stroke-width="4" stroke-linejoin="round"/>'
    tecnica("malla", "De una malla de clima al dato de cada municipio", "Promedio ponderado por área de intersección · Python, geopandas y xarray",
            g.html(f"Municipio de Coatepec sobre {cuantas} celdas de la malla de clima, con la parte de cada celda que cae dentro"),
            f"El clima viene en cuadros de unos 4 km que no respetan fronteras. Cada cuadro cuenta según la parte que cae dentro del municipio. Son {clima['tc']['celdas_por_municipio']['mean']:.0f} cuadros por municipio, en promedio.",
            2, "02_limpieza/02_clima_municipal.py", rotulo="Coatepec: parte de cada cuadro que queda dentro del municipio")


def estaciones():
    d = lee(F2.parent / "clima_validacion_estaciones.csv")
    v_ = clima["validacion_estaciones"]
    g = Grafica(1120, 620, (.6, 1), (0, 3), izq=240, der=130, arr=50, aba=90)
    g.texto(g.w - 4, 22, "Mediana", "ej", "right", 120).reja_x((.6, .7, .8, .9, 1), "{:.1f}").texto((g.izq + g.w - g.der) / 2, 594, "Correlación con la estación (1 es idéntico)", "ej", "center", 700)
    for k, (v, et, c) in enumerate((("tmin", "Temperatura<br>mínima", HOJA), ("tmax", "Temperatura<br>máxima", CARAMELO), ("ppt", "Lluvia", CAFE))):
        y0, usados, med = g.y(2.5 - k), [], d[f"{v}_r"].median()
        for r in sorted(d[f"{v}_r"]):
            x, paso = g.x(r), 0
            while any((x - a) ** 2 + ((paso + 1) // 2 * (-1) ** paso * 14 - b) ** 2 < 196 for a, b in usados):
                paso += 1
            usados.append((x, (paso + 1) // 2 * (-1) ** paso * 14))
        g.d += f'<path d="{"".join(marca(a, y0 + b, 7) for a, b in usados)}" fill="{c}" fill-opacity=".85" stroke="{LECHE}" stroke-width="1.5"/>'
        g.d += f'<line x1="{g.x(med):.0f}" x2="{g.x(med):.0f}" y1="{y0 - 62:.0f}" y2="{y0 + 62:.0f}" stroke="{ESPRESSO}" stroke-width="5"/>'
        g.texto(g.w - 4, y0, f"{v_[v]['mediana_r'] + 1e-9:.2f}", "et fuerte", "right", 100).texto(g.izq - 24, y0, et, "et", "right", 220)
    tecnica("estaciones", "El clima de la malla se comprobó con termómetros", f"Validación contra {len(d)} estaciones del SMN, mes a mes · Python, pandas", g.html("Correlación de cada estación con TerraClimate; medianas de 0.96, 0.93 y 0.82"),
            "Cada punto es una estación y la raya marca la mediana. La malla sigue muy de cerca a la temperatura medida en tierra. A la lluvia también, aunque cambia más de un cerro a otro.",
            2, "02_limpieza/02_clima_municipal.py", rotulo="Parecido entre TerraClimate y las estaciones")


def altitud():
    a = lee(PROC / "altitud_municipio.csv").merge(muni[["cvegeo", "municipio"]], on="cvegeo").dropna(subset=["geo_alt_cafe_media_m"])
    a["dif"] = a.geo_alt_cafe_media_m - a.geo_alt_media_mun_m
    a = a.loc[a.dif.abs().sort_values(ascending=False).index].head(9).sort_values("geo_alt_cafe_media_m")
    g = Grafica(1120, 600, (0, 2500), (0, len(a)), izq=310, der=50, arr=10, aba=56)
    g.reja_x((0, 500, 1000, 1500, 2000, 2500), "{:,} m", base=0)
    for i, r in enumerate(a.itertuples()):
        y = i + .5
        g.linea([r.geo_alt_media_mun_m, r.geo_alt_cafe_media_m], [y, y], APAGADO, 6).puntos([r.geo_alt_media_mun_m], [y], EJE, 12, "cuadro").puntos([r.geo_alt_cafe_media_m], [y], HOJA, 14)
        g.texto(g.izq - 20, g.y(y), CORTO.get(r.municipio, r.municipio), "et", "right", 290)
    ley = leyenda((svg(30, 30, f'<path d="{marca(15, 15, 12, "cuadro")}" fill="{EJE}"/>', "Cuadro"), "Todo el municipio"), (svg(30, 30, f'<circle cx="15" cy="15" r="14" fill="{HOJA}"/>', "Círculo"), "Donde hay café"))
    tecnica("altitud", "Se midió la altitud de los cafetales, no la del municipio", "Modelo de elevación GLO-90 cruzado con el área de café de MapSPAM · Python, rasterio",
            f"<div>{ley}{g.html('Altitud media del municipio y de su zona cafetalera en los nueve casos con más diferencia')}</div>",
            "Un municipio puede ir del llano a la punta de un cerro. Por eso solo cuenta el terreno con café entre 300 y 1,800 metros. Aquí están los nueve donde más cambia el dato.", 2, "02_limpieza/03b_altitud_cafe.py")


def cod_uniones():
    u = eda["universo"]
    de_codigo("codigo-uniones", "Cada unión lleva candado", f"Uniones por clave INEGI con validación de llaves · Python, pandas · panel final de {n(u['renglones_panel'])} renglones y {u['columnas_panel']} columnas", "02_limpieza/04_uniones.py", '''
p = (panel
     .merge(clima[clima_cols], on=["cvegeo", "anio"], how="left", validate="1:1")
     .merge(ant, on=["cvegeo", "anio"], how="left", validate="1:1")
     .merge(vig, on=["cvegeo", "anio"], how="left", validate="1:1")
     .merge(mer, on="anio", how="left", validate="m:1")
     .merge(ev, on=["cvegeo", "anio"], how="left", validate="1:1")
     .merge(est, on="anio", how="left", validate="m:1")
     .merge(estatico.drop(columns="municipio"), on="cvegeo", how="left", validate="m:1"))
assert len(p) == n0 and not p.duplicated(["cvegeo", "anio"]).any()
''', "Al pegar tablas es fácil duplicar renglones sin darse cuenta. Aquí <b>validate</b> detiene el programa si una llave se repite donde no debe. Al final se comprueba que no sobre ni falte ningún renglón.", 2, "ancho grande")


def cuadre():
    d = lee(F2 / "tab_01_cuadre_totales.csv").dropna(subset=["dif_pct"])
    g = Grafica(1120, 590, (2003, 2021), (0, 420), izq=80, der=50, arr=20, aba=56)
    g.reja_y((0, 100, 200, 300, 400), base=0).reja_x((2003, 2009, 2015, 2021), linea=False).linea(d.anio, d.observatorio_total_t / 1000, APAGADO, 18).puntos(d.anio, d.siap_suma_municipal_t / 1000, HOJA, 10)
    ley = leyenda((svg(30, 30, f'<circle cx="15" cy="15" r="11" fill="{HOJA}"/>', "Círculo"), "Suma de los municipios"), (svg(44, 30, f'<rect x="0" y="7" width="44" height="16" rx="8" fill="{APAGADO}"/>', "Línea"), "Total del Observatorio de la Cafeticultura"))
    tecnica("cuadre", "La suma de los municipios da el total del estado", "Cuadre contra el Observatorio de la Cafeticultura Veracruzana · Python, pandas", f"<div>{ley}{g.html('La suma municipal coincide con el total estatal en 19 años')}</div>",
            f"Antes de analizar se sumaron los municipios y se compararon con el total que publica la Universidad Veracruzana. En {len(d)} años la diferencia es de {d.dif_pct.abs().max():.1f}%.",
            2, "02_limpieza/05_eda.py", rotulo="Producción, miles de toneladas")


def imputacion():
    d = lee(F3 / "imputacion_validacion.csv").query("esquema == 'borde'").set_index("metodo")
    filas = [("efectos_fijos_mas_residuo_interpolado", "Efectos fijos más<br>residuo interpolado"), ("interpolacion_lineal", "Interpolación lineal"),
             ("efectos_fijos_mun_anio", "Solo efectos fijos"), ("media_del_municipio", "Media del municipio")]
    g = Grafica(1120, 560)
    xa, ea, xb, eb = 300, 400, 980, 400
    g.texto(xa, 24, "Error medio", "et fuerte").texto(xb, 24, "Sesgo", "et fuerte", "center", 200)
    g.d += f'<path d="M{xa},60V550M{xb},60V550" stroke="{EJE}" stroke-width="2"/>'
    for i, (k, et) in enumerate(filas):
        y, c = 60 + (i + .5) * 122, HOJA if i == 0 else APAGADO
        v, s = d.mae_t_ha[k], d.sesgo_t_ha[k]
        g.rect(xa, y - 26, xa + v * ea, y + 26, c).rect(xb, y - 26, xb + (s * eb if abs(s * eb) > 3 else 3), y + 26, c).texto(xa - 20, y, et, "et" + (" fuerte" if i == 0 else ""), "right", 285)
        g.texto(xa + v * ea + 14, y, f"{v:.2f}", "et fuerte").texto(xb + max(s, 0) * eb + 14, y, n(s, 2) if abs(s) >= .005 else "0.00", "et fuerte", "left", 80)
    r = lee_json(F3 / "panel_modelado_resumen.json")["imputacion"]["imputados"]
    tecnica("imputacion", "Los datos que faltan se llenan con un método probado", "Cuatro métodos, 50 repeticiones ocultando datos conocidos · Python, numpy", g.html("Error y sesgo de cuatro métodos para llenar datos faltantes"),
            f"Se escondieron datos que sí se conocían para ver qué método los adivinaba mejor. El elegido falla casi lo mismo que el mejor, pero no se carga hacia arriba ni hacia abajo. Llenó {r} de {n(len(mun) * len(serie))} rendimientos.",
            2, "03_supuestos/01_panel_modelado.py", rotulo="Resultado al inicio de la serie, toneladas por hectárea")


def calienta():
    d = lee(F2 / "tab_06_clima_anual_cafetaleros.csv").set_index("anio").tmax
    b, a = np.polyfit(d.index, d, 1)
    t = eda["clima"]["tendencias_1981_2025"]
    assert abs(10 * b - t["tmax"]["por_decada"]) < .001
    g = Grafica(1120, 620, (1981, 2025), (22.8, np.ceil(d.max() * 2) / 2), izq=100, der=40, arr=20, aba=60)
    g.reja_y((23, 24, 25, 26), "{} °C").reja_x((1981, 1990, 2000, 2010, 2025), linea=False)
    g.linea(d.index, d, CARAMELO, 3).puntos(d.index, d, CARAMELO, 8).linea([1981, 2025], [a + b * 1981, a + b * 2025], CEREZA, 6)
    tecnica("calienta", "La zona cafetalera ya se calentó", f"Tendencia lineal de 1981 a 2025, IC 95% de {ic(t['tmax']['ic95'][0] + 1e-6, t['tmax']['ic95'][1], 2)} °C por década · Python, statsmodels", g.html("Temperatura máxima media de los municipios cafetaleros con tendencia al alza"),
            f"Las tardes son más cálidas que en los ochenta. También sube la mínima (+{t['tmin']['por_decada']:.2f} °C por década) y falta más agua. La lluvia total no cambia de forma clara.",
            2, "02_limpieza/05_eda.py", cifra(f"+{t['tmax']['por_decada']:.2f} °C", "cada diez años", "media mala"), rotulo="Temperatura máxima media en los municipios cafetaleros")


DIVERGE = ["#1F5E38", "#5C9468", "#A9C6A6", "#EFE7DA", "#DDB58A", "#B07A45", "#6B4226"]


def correlaciones():
    c = lee(F2 / "tab_08_correlaciones_transversales.csv").set_index("Unnamed: 0").iloc[:28, :28]
    lado, izq = 22, 250
    g = Grafica(izq + 28 * lado, 28 * lado, izq=izq)
    capas = {}
    for i, fila in enumerate(c.values):
        for j, v in enumerate(fila):
            capas.setdefault(int(np.digitize(v, (-.7, -.4, -.15, .15, .4, .7))), []).append(f"M{izq + j * lado},{i * lado}h21v21h-21z")
    g.d += "".join(f'<path d="{"".join(v)}" fill="{DIVERGE[k]}"/>' for k, v in capas.items())
    for a, b, et in ((0, 16, "Productores"), (16, 20, "Población"), (20, 23, "Altitud"), (23, 28, "Clima")):
        g.d += f'<path d="M{izq - 14},{a * lado + 4}V{b * lado - 5}" stroke="{EJE}" stroke-width="4"/>'
        g.texto(izq - 32, (a + b) / 2 * lado, et, "et", "right", 215)
    esc = svg(322, 26, "".join(f'<rect x="{k * 46}" y="0" width="44" height="26" fill="{x}"/>' for k, x in enumerate(DIVERGE)), "Escala de menos uno a uno")
    t = eda["transversal"]
    tecnica("correlaciones", "Muchas variables cuentan la misma historia", f"Correlación de Spearman entre {t['variables_candidatas']} variables municipales · Python, pandas",
            f'<div style="width:1120px"><div style="margin-left:60px">{g.html("Mapa de calor de correlaciones entre variables de productores, población, altitud y clima")}</div><div class="ley" style="margin-left:310px;margin-top:20px"><p style="margin-right:0px">−1</p>{esc}<p>+1</p></div></div>',
            f"Al revisar {t['variables_revisadas']} variables hay {t['pares_abs_spearman_mayor_0_9']} pares casi iguales. Si todas entraran tal cual, lo repetido pesaría de más. Por eso sigue el análisis multivariado, que junta lo que dice lo mismo.",
            2, "02_limpieza/05_eda.py")


# ------------------------------------------------------------------ 3. catación
def boxcox():
    d = lee(F3 / "boxcox_perfil.csv")
    d = d[d["lambda"].between(-.25, 1.5)]
    e = sup["escala"]
    lo, hi = d.loglik.min(), d.loglik.max()
    g = Grafica(1120, 620, (-.25, 1.5), (lo, hi + (hi - lo) * .2), izq=30, der=30, arr=20, aba=90)
    g.rect(g.x(e["boxcox_ic95"][0]), g.arr, g.x(e["boxcox_ic95"][1]), g.h - g.aba, "#DCE7D3", 0).reja_x((0, .5, 1, 1.5), linea=False)
    g.d += f'<line x1="{g.izq}" x2="{g.w - g.der}" y1="{g.h - g.aba}" y2="{g.h - g.aba}" stroke="{EJE}" stroke-width="2"/>'
    g.vertical(0, CAFE).vertical(1, CAFE).linea(d["lambda"], d.loglik, ESPRESSO, 6).puntos([e["boxcox_lambda"]], [hi], HOJA, 14)
    g.texto(g.x(0) + 16, 44, "Logaritmo", "et fuerte", color=CAFE).texto(g.x(1) + 16, 44, "Toneladas, tal cual", "et fuerte", color=CAFE)
    g.texto(g.x(e["boxcox_lambda"]), g.y(hi) + 46, f"λ = {e['boxcox_lambda']:.2f}", "et fuerte", "center", 160, TIPO_TEXTO[1]).texto((g.izq + g.w - g.der) / 2, 594, "Exponente λ de la transformación", "ej", "center", 500)
    tecnica("boxcox", "¿Toneladas o logaritmo? El dato queda a medio camino", f"Perfil de Box-Cox, IC 95% de {ic(*e['boxcox_ic95'], 2)} · R, paquete MASS", g.html("Perfil de verosimilitud de Box-Cox con máximo en 0.73"),
            "La mejor transformación queda entre las dos. Se eligió el logaritmo porque se aleja menos de lo que piden las pruebas de forma, varianza y autocorrelación. Además, sus efectos se leen en porcentaje.",
            3, "03_supuestos/02_supuestos.R", rotulo="Qué tan bien ajusta cada transformación (log-verosimilitud)")


def seis_pruebas():
    d = sup["diagnosticos"]
    tabla("seis-pruebas", "Seis pruebas al modelo, y qué se hizo con cada una", "Diagnóstico del modelo base con efectos de municipio y año · R, paquetes fixest, lmtest y car",
          (("Prueba", 20), ("Qué pregunta", 29), ("Resultado", 22), ("Qué se hizo", 29)), [
              ("RESET de Ramsey", "¿La forma del modelo alcanza?", f"F = {d['reset']['F']:.1f}, p = {d['reset']['p']:.3f}", "Se probaron curvas y umbrales"),
              ("Shapiro-Wilk", "¿Los errores son normales?", f"W = {d['shapiro']['shapiro_W']:.3f}", f"Inferencia robusta con n = {n(d['n'])}"),
              ("Breusch-Pagan", "¿La varianza es pareja?", f"BP = {d['breusch_pagan']['BP']:.0f}", "Errores estándar robustos"),
              ("Wooldridge", "¿Un año arrastra al siguiente?", f"F = {d['wooldridge']['F']:.0f}", "Errores de Driscoll-Kraay"),
              ("VIF", "¿Las variables se repiten?", f"máximo de {d['vif_max']:.1f}", "Cumple: no se quita ninguna"),
              ("Distancia de Cook", "¿Un solo dato manda?", f"máximo de {d['cook_max']:.3f}", "Se repitió sin los influyentes")], 3, "03_supuestos/02_supuestos.R",
          "Un modelo lineal supone cosas sobre los datos. Cuando un supuesto no se cumple, se cambia la forma de calcular el error para no dar por seguro algo que no lo es.")


def kmo():
    filas = [(et, criterios.kmo[b], f"{criterios.kmo[b] + 1e-9:.2f}", HOJA) for b, et in BLOQUES]
    tecnica("kmo", "Los tres bloques se pueden resumir en factores", "KMO y esfericidad de Bartlett (p < 0.001 en los tres) · R, paquete psych", barras(filas, 1120, 150, 350, 720, "KMO de 0.79, 0.85 y 0.69, todos arriba de 0.6", 70, (.6, "mínimo de 0.6")),
            "El KMO va de 0 a 1 y dice cuánto comparten las variables. Si fuera bajo, resumirlas no tendría sentido. Las que casi no compartían nada se quitaron una por una.",
            3, "04_modelos/01_pca_factores.R", rotulo="KMO de cada bloque de variables")


def mahalanobis():
    d = lee(F3 / "mahalanobis_robusta.csv").query("bloque == 'clima'")
    corte, lg = d.corte.iloc[0], np.log10
    g = Grafica(1120, 640, (lg(d.d2_clasica.min() * .85), lg(60)), (lg(d.d2_robusta.min() * .8), lg(600)), izq=80, der=30, arr=20, aba=90)
    for v in (5, 10, 30, 100, 300):
        g.d += f'<line x1="{g.izq}" x2="{g.w - g.der}" y1="{g.y(lg(v)):.0f}" y2="{g.y(lg(v)):.0f}" stroke="{RAYA}" stroke-width="2"/>'
        g.texto(g.izq - 14, g.y(lg(v)), str(v), "ej", "right", 70)
    for v in (5, 10, 20, 40):
        g.texto(g.x(lg(v)), g.h - g.aba + 24, str(v), "ej", "center", 70)
    solo, ambas = d[(d.d2_robusta > corte) & (d.d2_clasica <= corte)], d[(d.d2_clasica > corte) & (d.d2_robusta > corte)]
    nada = d[d.d2_robusta <= corte]
    assert len(solo) + len(ambas) == d.atipico.sum() and not (nada.d2_clasica > corte).any()
    g.vertical(lg(corte), GRIS).horizontal(lg(corte), GRIS)
    for q, c, f, r in ((nada, APAGADO, "circulo", 9), (solo, CEREZA, "triangulo", 12), (ambas, CAFE, "cuadro", 11)):
        g.puntos(lg(q.d2_clasica), lg(q.d2_robusta), c, r, f, .9)
    g.texto(g.izq + 24, g.y(lg(380)), f"Solo los ve la robusta: {len(solo)}", "et fuerte", color=CEREZA).texto(g.w - 40, g.y(lg(13)), f"Los ven<br>las dos: {len(ambas)}", "et fuerte", "right", 200, CAFE)
    g.texto((g.izq + g.w - g.der) / 2, 614, "Distancia clásica al centro", "ej", "center", 400)
    tecnica("mahalanobis", f"La distancia clásica escondía {len(solo)} municipios fuera de lo común", "Distancia de Mahalanobis robusta (MCD con 75% de los casos, corte χ² al 97.5%) · R, robustbase", g.html("Distancia clásica contra robusta en el bloque de clima"),
            "Los casos raros jalan el promedio hacia ellos y así parecen normales. La versión robusta mide desde el centro de la mayoría. Esos municipios se marcan, no se borran, y los modelos se repiten sin ellos.",
            3, "03_supuestos/02_supuestos.R", rotulo="Distancia robusta al centro, bloque de clima (escala logarítmica)")


ORDEN = [portada, treinta_segundos, rendimiento, caida, superficie, preguntas, recorrido, habilidades,
         lambda: portadilla(1), fuentes, formas, cod_descarga, huellas, era5,
         lambda: portadilla(2), panel, malla, estaciones, altitud, cod_uniones, cuadre, imputacion, calienta, correlaciones,
         lambda: portadilla(3), boxcox, seis_pruebas, kmo, mahalanobis]
