"""Piezas comunes de los documentos de la Fase 6: bloques, citas y referencias.

En el texto se escribe {c:clave} para citar, {f:clave} para una figura y {t:clave} para
una tabla. `numera` cambia esas marcas por [n], "Figura n" y "Tabla n" en el orden de
aparición, así que se pueden mover secciones sin renumerar a mano.

Los artículos con DOI se verificaron el 6 de diciembre de 2026 en Crossref o DataCite.
Las direcciones de datos y software también se abrieron ese día, salvo las tres de INEGI, que
piden un captcha. Holm (1979) no tiene DOI; se verificó en JSTOR y en catálogos.
"""
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
F2, F3, F4, F5 = (RAIZ / "outputs" / x for x in ("fase2/eda", "fase3", "fase4", "fase5"))
FIGURAS = RAIZ / "outputs" / "fase6" / "figuras"
TIPOS = ["Zona alta central", "Tierra baja tecnificada", "Sierra indígena de bajo manejo"]

PORTADA = {"titulo": "Se enfría la taza: la caída de la producción de café en Veracruz", "carrera": "Licenciatura en Ciencia de Datos",
           "materia": "Análisis Multivariado y Modelos Lineales", "profesor": "Act. Mahil Herrera Maldonado",
           "autores": ["Arturo Jaramillo Salmerón"], "fecha": "9 de diciembre de 2026"}


def lee(ruta):
    return pd.read_csv(ruta, encoding="utf-8")


# ------------------------------------------------------------------ formato de números
def n(x, d=0):
    """Número con coma de miles y signo menos tipográfico."""
    s = f"{x:,.{d}f}"
    if float(s.replace(",", "")) == 0:
        s = s.lstrip("-")
    return s.replace("-", "−")


def sg(x, d=1, suf="%"):
    s = n(x, d)
    return ("" if s.startswith("−") or float(s.replace(",", "")) == 0 else "+") + s + suf


def ic(a, b, d=1):
    return f"{n(a, d)} a {n(b, d)}"


def pval(p):
    return "< 0.001" if p < .001 else f"{p:.3f}"


# ------------------------------------------------------------------ bloques
def p(texto):
    return {"tipo": "parrafo", "texto": " ".join(texto.split())}


def lista(*items, numerada=False):
    return {"tipo": "lista", "numerada": numerada, "items": [" ".join(i.split()) for i in items]}


def ec(latex):
    return {"tipo": "ecuacion", "latex": latex}


def cod(titulo, codigo, lenguaje="r"):
    return {"tipo": "codigo", "lenguaje": lenguaje, "titulo": titulo, "codigo": codigo.strip("\n")}


def fig(clave, pie, ancho=16):
    ruta = FIGURAS / f"rep_{clave}.png"
    assert ruta.exists(), ruta
    return {"tipo": "imagen", "id": clave, "ruta": str(ruta), "ancho_cm": ancho, "pie": pie}


def tabla(clave, encabezados, filas, pie, anchos=None, alineacion="centro"):
    filas = [[str(c) for c in f] for f in filas]
    assert all(len(f) == len(encabezados) for f in filas), clave
    b = {"tipo": "tabla", "id": clave, "encabezados": encabezados, "filas": filas, "pie": pie, "alineacion": alineacion}
    if anchos:
        b["anchos"] = anchos
    return b


def sec(titulo, *bloques, subs=None, limite=None, **k):
    s = {"titulo": titulo, "bloques": list(bloques), **k}
    if subs:
        s["subsecciones"] = subs
    if limite:
        s["limite_palabras"] = limite
    return s


# ------------------------------------------------------------------ numeración de marcas
MARCA = re.compile(r"\{([cft]):([a-z0-9_,]+)\}")


def _textos(x):
    """Recorre el spec en orden y entrega (contenedor, llave) de cada texto."""
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(v, str) and k in ("texto", "pie", "titulo"):
                yield x, k
            elif isinstance(v, (dict, list)):
                yield from _textos(v)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            if isinstance(v, str):
                yield x, i
            else:
                yield from _textos(v)


def _bloques(secciones):
    for s in secciones:
        yield from s.get("bloques", [])
        yield from _bloques(s.get("subsecciones", []))


def numera(secciones):
    """Resuelve las marcas y devuelve la lista de referencias en orden de aparición."""
    num = {"f": {}, "t": {}}
    for b in _bloques(secciones):
        if b["tipo"] in ("imagen", "tabla"):
            d = num["f" if b["tipo"] == "imagen" else "t"]
            clave = b.pop("id")
            assert clave not in d, f"repetida: {clave}"
            d[clave] = len(d) + 1
    citas, usadas = [], set()

    def cambia(m):
        tipo, claves = m.group(1), m.group(2).split(",")
        if tipo == "c":
            for c in claves:
                assert c in REF, f"sin referencia: {c}"
                if c not in citas:
                    citas.append(c)
            return ", ".join(f"[{i}]" for i in sorted(citas.index(c) + 1 for c in claves))
        usadas.update((tipo, c) for c in claves)
        return ("Figura " if tipo == "f" else "Tabla ") + " y ".join(str(num[tipo][c]) for c in claves)

    for cont, k in _textos(secciones):
        cont[k] = MARCA.sub(cambia, cont[k])
    sin_mencion = [f"{t}:{c}" for t in num for c in num[t] if (t, c) not in usadas]
    if sin_mencion:
        print("AVISO, sin mención en el texto:", sin_mencion)
    print("Referencias sin citar:", [r for r in REF if r not in citas])
    return [REF[c] for c in citas]


# ------------------------------------------------------------------ referencias
def art(autores, titulo, revista, vol, num, pp, anio, doi=None):
    return {"tipo": "articulo", "autores": autores, "titulo": titulo, "revista": revista, "volumen": vol, "numero": num,
            "paginas": pp, "anio": anio, "doi": doi}


def web(org, titulo, url, tipo="web", fecha="6 de diciembre de 2026", **k):
    return {"tipo": tipo, "organizacion": org, "titulo": titulo, "url": url, "fecha_consulta": fecha, **k}


D1 = "1 de diciembre de 2026"
REF = {
    # datos
    "siap": web("SIAP", "Cierre de la producción agrícola municipal, 2003-2025", "https://nube.agricultura.gob.mx/datosAbiertos/Agricola.php", "dataset", D1),
    "observacafe": web("Universidad Veracruzana", "Datos secundarios", "https://www.uv.mx/observacafe/generacion-de-informacion/datos-secundarios/", "dataset", D1, sitio="Observatorio de la Cafeticultura Veracruzana"),
    "ca2022": web("INEGI", "Censo Agropecuario 2022, datos abiertos", "https://www.inegi.org.mx/programas/ca/2022/", "dataset", D1),
    "censo2020": web("INEGI", "Censo de Población y Vivienda 2020, principales resultados por localidad (ITER)", "https://www.inegi.org.mx/programas/ccpv/2020/", "dataset", D1),
    "conapo": web("CONAPO", "Índice de marginación por municipio 2020", "https://conapo.segob.gob.mx/work/models/CONAPO/Datos_Abiertos/Municipio/IMM_2020.xlsx", "dataset", D1),
    "smn": web("Servicio Meteorológico Nacional, CONAGUA", "Información estadística climatológica, registros diarios por estación", "https://smn.conagua.gob.mx/", "dataset", D1),
    "terraclimate": art(["Abatzoglou, John T.", "Dobrowski, Solomon Z.", "Parks, Sean A.", "Hegewisch, Katherine C."],
                        "TerraClimate, a high-resolution global dataset of monthly climate and climatic water balance from 1958-2015", "Scientific Data", 5, 1, None, 2018, "10.1038/sdata.2017.191"),
    "era5land": art(["Muñoz-Sabater, Joaquín", "x", "x", "x", "x", "x", "x"], "ERA5-Land: a state-of-the-art global reanalysis dataset for land applications",
                    "Earth System Science Data", 13, 9, "4349-4383", 2021, "10.5194/essd-13-4349-2021"),
    "unam": web("Instituto de Ciencias de la Atmósfera y Cambio Climático, UNAM", "UNIATMOS, climatología y escenarios de cambio climático", "https://uniatmos.atmosfera.unam.mx/", "dataset", "5 de diciembre de 2026"),
    "gaez": web("FAO e IIASA", "Global Agro-Ecological Zones (GAEZ v4)", "https://www.fao.org/gaez/en/", "dataset", "6 de diciembre de 2026"),
    "dem": web("European Space Agency", "Copernicus DEM GLO-90", "https://doi.org/10.5270/ESA-c5d3d65", "dataset", "3 de diciembre de 2026"),
    "mapspam": web("International Food Policy Research Institute", "Global Spatially-Disaggregated Crop Production Statistics Data for 2020 Version 2.0 Release 2", "https://doi.org/10.7910/DVN/SWPENT", "dataset", "3 de diciembre de 2026", sitio="Harvard Dataverse"),
    "bm": web("Banco Mundial", "Commodity Price Data (The Pink Sheet), precios mensuales", "https://www.worldbank.org/en/research/commodity-markets", "dataset", D1),
    "banxico": web("Banco de México", "Sistema de Información Económica, tipo de cambio FIX", "https://www.banxico.org.mx/SieAPIRest/service/v1", "dataset", "2 de diciembre de 2026"),
    "inpc": web("INEGI", "Índice Nacional de Precios al Consumidor, Banco de Información Económica", "https://www.inegi.org.mx/app/indicadores/", "dataset", "2 de diciembre de 2026"),
    "cenapred": web("CENAPRED", "Base histórica de impacto de desastres 2000-2024 y sistema de consulta de declaratorias", "http://www.atlasnacionalderiesgos.gob.mx/", "dataset", "3 de diciembre de 2026"),
    # café
    "damatta": art(["DaMatta, Fábio M.", "Ramalho, José D. Cochicho"], "Impacts of drought and temperature stress on coffee physiology and production: a review",
                   "Brazilian Journal of Plant Physiology", 18, 1, "55-81", 2006, "10.1590/S1677-04202006000100006"),
    "robles": web(None, "Apuntes sobre la producción de café en México", "https://lists.sfu.ca/REDERAM/cache/22836/3.pdf", autores=["Robles Berlanga, Héctor M."], anio=2025),
    "oic": web("International Coffee Organization", "Mexico's Coffee Value Chain: Insights into production costs, actual income of coffee farmers, and supply chain efficiency (2024)",
               "https://ico.org/global-knowledge-hub/wp-content/uploads/2026/06/Mexico_Coffee-Value-Chain-Study_.pdf"),
    "padron": art(["Rodríguez-Padrón, Benigno", "Trejo-Pech, Carlos Omar", "Ayala-Montejo, Juan José", "Sáenz-Segura, Fernando", "Pita-Duque, Ángel"],
                  "Análisis financiero de producción orgánica y convencional de café en Veracruz, México", "Acta Agrícola y Pecuaria", 12, 1, None, 2026, "10.30973/aap/2026.12.0121014"),
    "ayala": art(["Ayala Montejo, Diana", "Valdés Velarde, Eduardo", "Romo Lozano, José Luis"],
                 "Análisis y priorización de sistemas de producción asociadas al café y aguacate", "Revista Mexicana de Ciencias Agrícolas", 12, 3, "525-539", 2021, "10.29312/remexca.v12i3.2377"),
    "lopez": art(["López-García, Francisco Javier", "Escamilla-Prado, Esteban", "Zamarripa-Colmenero, Alfredo", "Cruz-Castillo, J. Guillermo"],
                 "Producción y calidad en variedades de café (Coffea arabica L.) en Veracruz, México", "Revista Fitotecnia Mexicana", 39, 3, "297-304", 2016, "10.35196/rfm.2016.3.297-304"),
    "valdes": art(["Valdés-Velarde, Eduardo", "Vázquez-Domínguez, Laura Patrícia", "Tinoco-Rueda, Juan Ángel", "Sánchez-Hernández, Rufo", "Salcedo-Pérez, Eduardo", "Lagunes-Fortiz, Erika"],
                  "Servicio ecosistémico de carbono almacenado en cafetales bajo sombra en sistema agroforestal", "Revista Mexicana de Ciencias Agrícolas", None, 28, "287-297", 2022, "10.29312/remexca.v13i28.3283"),
    "koutouleas": art(["Koutouleas, Athina"] + ["x"] * 13, "Shade effects on yield across different Coffea arabica cultivars - how much is too much? A meta-analysis",
                      "Agronomy for Sustainable Development", 42, 4, None, 2022, "10.1007/s13593-022-00788-2"),
    "patil": art(["Patil, Somashekhargouda"] + ["x"] * 16, "Mitigating climate risks in coffee production through agroforestry: global evidence from a systematic review and meta-analysis",
                 "Frontiers in Climate", 7, None, None, 2025, "10.3389/fclim.2025.1699037"),
    "hoffmann": web(None, "Uganda Coffee Agronomy Training Impact Evaluation Report", "https://cgspace.cgiar.org/server/api/core/bitstreams/0eff747f-5118-417a-b378-3fa53bb7d306/content",
                    autores=["Hoffmann, Vivian", "Murphy, Mike", "Harigaya, Tomoko"], sitio="IFPRI"),
    "duflo": web(None, "Chat Over Coffee? Diffusion of Agronomic Practices and Market Spillovers in Rwanda", "https://doi.org/10.3386/w31368",
                 autores=["Duflo, Esther", "Keniston, Daniel", "Suri, Tavneet", "Zipfel, Céline"], sitio="NBER Working Paper 31368"),
    "perez": art(["Pérez-Akaki, Pablo", "Bautista, Sael J."], "Denominaciones de origen Café Marcala y Café Veracruz: análisis comparativo de sus características institucionales y sus efectos sociales",
                 "Encrucijadas. Revista Crítica de Ciencias Sociales", 23, 1, "a2304", 2023),
    "conafor": web("CONAFOR", "Reglas de operación 2026 del programa Desarrollo Forestal Sustentable para el Bienestar", "https://sidof.segob.gob.mx/notas/docFuente/5778365", sitio="Diario Oficial de la Federación"),
    "ppb": web("SADER", "Reglas de operación 2026 del programa Producción para el Bienestar", "https://sidof.segob.gob.mx/notas/docFuente/5777639", sitio="Diario Oficial de la Federación"),
    "comercio": web("SADER", "Reglas de operación 2026 de Comercio Justo", "https://sidof.segob.gob.mx/notas/docFuente/5777819", sitio="Diario Oficial de la Federación"),
    "psader": web("SADER", "Avance y resultados del programa sectorial, junio de 2026", "https://www.gob.mx/cms/uploads/attachment/file/1101282/08-PS-SADER.pdf"),
    "seguro": web("SADER", "Programa de Aseguramiento Agropecuario, informe del segundo trimestre de 2020", "https://www.gob.mx/cms/uploads/attachment/file/565234/INFORME_PAA_2DO_TRIM_2020__1_.pdf"),
    "tsd": web("Unidad de Inversiones, SHCP", "Estimación de la Tasa Social de Descuento para proyectos de inversión pública (2022)", "https://www.gob.mx/cms/uploads/attachment/file/978693/Estimacion_de_la_TSD_Mexico_Mayo_2022.pdf"),
    # métodos
    "johnson": {"tipo": "libro", "autores": ["Johnson, Richard A.", "Wichern, Dean W."], "titulo": "Applied Multivariate Statistical Analysis", "edicion": "6th", "editorial": "Pearson Prentice Hall", "lugar": "Upper Saddle River, NJ", "anio": 2007},
    "kaiser": art(["Kaiser, Henry F."], "An index of factorial simplicity", "Psychometrika", 39, 1, "31-36", 1974, "10.1007/BF02291575"),
    "bartlett": art(["Bartlett, M. S."], "Tests of significance in factor analysis", "British Journal of Statistical Psychology", 3, 2, "77-85", 1950, "10.1111/j.2044-8317.1950.tb00285.x"),
    "horn": art(["Horn, John L."], "A rationale and test for the number of factors in factor analysis", "Psychometrika", 30, 2, "179-185", 1965, "10.1007/BF02289447"),
    "velicer": art(["Velicer, Wayne F."], "Determining the number of components from the matrix of partial correlations", "Psychometrika", 41, 3, "321-327", 1976, "10.1007/BF02293557"),
    "tenberge": art(["ten Berge, Jos M. F.", "Krijnen, Wim P.", "Wansbeek, Tom", "Shapiro, Alexander"], "Some new results on correlation-preserving factor scores prediction methods", "Linear Algebra and its Applications", 289, "1-3", "311-318", 1999, "10.1016/S0024-3795(97)10007-6"),
    "ward": art(["Ward, Joe H."], "Hierarchical grouping to optimize an objective function", "Journal of the American Statistical Association", 58, 301, "236-244", 1963, "10.1080/01621459.1963.10500845"),
    "hartigan": art(["Hartigan, J. A.", "Wong, M. A."], "Algorithm AS 136: A k-means clustering algorithm", "Applied Statistics", 28, 1, "100-108", 1979, "10.2307/2346830"),
    "rousseeuw": art(["Rousseeuw, Peter J."], "Silhouettes: a graphical aid to the interpretation and validation of cluster analysis", "Journal of Computational and Applied Mathematics", 20, None, "53-65", 1987, "10.1016/0377-0427(87)90125-7"),
    "calinski": art(["Caliński, T.", "Harabasz, J."], "A dendrite method for cluster analysis", "Communications in Statistics", 3, 1, "1-27", 1974, "10.1080/03610927408827101"),
    "hennig": art(["Hennig, Christian"], "Cluster-wise assessment of cluster stability", "Computational Statistics & Data Analysis", 52, 1, "258-271", 2007, "10.1016/j.csda.2006.11.025"),
    "fisher": art(["Fisher, R. A."], "The use of multiple measurements in taxonomic problems", "Annals of Eugenics", 7, 2, "179-188", 1936, "10.1111/j.1469-1809.1936.tb02137.x"),
    "box": art(["Box, G. E. P."], "A general distribution theory for a class of likelihood criteria", "Biometrika", 36, "3-4", "317-346", 1949, "10.1093/biomet/36.3-4.317"),
    "mardia": art(["Mardia, K. V."], "Measures of multivariate skewness and kurtosis with applications", "Biometrika", 57, 3, "519-530", 1970, "10.1093/biomet/57.3.519"),
    "henze": art(["Henze, N.", "Zirkler, B."], "A class of invariant consistent tests for multivariate normality", "Communications in Statistics - Theory and Methods", 19, 10, "3595-3617", 1990, "10.1080/03610929008830400"),
    "wooldridge": {"tipo": "libro", "autores": ["Wooldridge, Jeffrey M."], "titulo": "Econometric Analysis of Cross Section and Panel Data", "editorial": "MIT Press", "lugar": "Cambridge, MA", "anio": 2002},
    "driscoll": art(["Driscoll, John C.", "Kraay, Aart C."], "Consistent covariance matrix estimation with spatially dependent panel data", "Review of Economics and Statistics", 80, 4, "549-560", 1998, "10.1162/003465398557825"),
    "ramsey": art(["Ramsey, J. B."], "Tests for specification errors in classical linear least-squares regression analysis", "Journal of the Royal Statistical Society, Series B", 31, 2, "350-371", 1969, "10.1111/j.2517-6161.1969.tb00796.x"),
    "shapiro": art(["Shapiro, S. S.", "Wilk, M. B."], "An analysis of variance test for normality (complete samples)", "Biometrika", 52, "3-4", "591-611", 1965, "10.1093/biomet/52.3-4.591"),
    "breusch": art(["Breusch, T. S.", "Pagan, A. R."], "A simple test for heteroscedasticity and random coefficient variation", "Econometrica", 47, 5, "1287-1294", 1979, "10.2307/1911963"),
    "cook": art(["Cook, R. Dennis"], "Detection of influential observation in linear regression", "Technometrics", 19, 1, "15-18", 1977, "10.1080/00401706.1977.10489493"),
    "yohai": art(["Yohai, Victor J."], "High breakdown-point and high efficiency robust estimates for regression", "The Annals of Statistics", 15, 2, "642-656", 1987, "10.1214/aos/1176350366"),
    "hosmerlibro": {"tipo": "libro", "autores": ["Hosmer, David W.", "Lemeshow, Stanley", "Sturdivant, Rodney X."], "titulo": "Applied Logistic Regression", "edicion": "3rd", "editorial": "Wiley", "lugar": "Hoboken, NJ", "anio": 2013},
    "hanley": art(["Hanley, J. A.", "McNeil, B. J."], "The meaning and use of the area under a receiver operating characteristic (ROC) curve", "Radiology", 143, 1, "29-36", 1982, "10.1148/radiology.143.1.7063747"),
    "delong": art(["DeLong, Elizabeth R.", "DeLong, David M.", "Clarke-Pearson, Daniel L."], "Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach", "Biometrics", 44, 3, "837-845", 1988, "10.2307/2531595"),
    "hosmer": art(["Hosmer, David W.", "Lemeshow, Stanley"], "Goodness of fit tests for the multiple logistic regression model", "Communications in Statistics - Theory and Methods", 9, 10, "1043-1069", 1980, "10.1080/03610928008827941"),
    "akaike": art(["Akaike, H."], "A new look at the statistical model identification", "IEEE Transactions on Automatic Control", 19, 6, "716-723", 1974, "10.1109/TAC.1974.1100705"),
    "holm": art(["Holm, Sture"], "A simple sequentially rejective multiple test procedure", "Scandinavian Journal of Statistics", 6, 2, "65-70", 1979),
    # software
    "python": web("Python Software Foundation", "Python", "https://www.python.org/", "software", version="3.14.10"),
    "pandas": web("The pandas development team", "pandas", "https://pandas.pydata.org/", "software", version="3.1.1"),
    "geopandas": web("GeoPandas developers", "GeoPandas", "https://geopandas.org/", "software", version="1.2.0"),
    "matplotlib": web("The Matplotlib development team", "Matplotlib", "https://matplotlib.org/", "software", version="3.11.2"),
    "r": web("R Core Team", "R: A Language and Environment for Statistical Computing", "https://cran.r-project.org/", "software", version="4.6.2"),
    "psych": web(None, "psych: Procedures for Psychological, Psychometric, and Personality Research", "https://cran.r-project.org/package=psych", "software", autores=["Revelle, William"], version="2.6.9"),
    "fpc": web(None, "fpc: Flexible Procedures for Clustering", "https://cran.r-project.org/package=fpc", "software", autores=["Hennig, Christian"], version="2.2.15"),
    "fixest": web(None, "fixest: Fast Fixed-Effects Estimations", "https://cran.r-project.org/package=fixest", "software", autores=["Bergé, Laurent"], version="0.14.2"),
    "proc": art(["Robin, Xavier"] + ["x"] * 6, "pROC: an open-source package for R and S+ to analyze and compare ROC curves", "BMC Bioinformatics", 12, None, None, 2011, "10.1186/1471-2105-12-77"),
}
