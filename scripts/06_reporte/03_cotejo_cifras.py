"""Cotejo de las cifras del reporte y del resumen ejecutivo contra las salidas del proyecto.

Cada regla es una frase del documento con huecos {} y los valores que deben ir en ellos, calculados
de los CSV y JSON de outputs/ o de los datos. Si la frase no aparece con esos números, la regla
falla. Al final se listan los números de los párrafos que ninguna regla cubrió, para revisarlos a
mano: deben venir de la literatura o ser definiciones.

Entradas: spec.json del reporte y del resumen, outputs/fase2 a fase5, data/.
Salidas:  outputs/fase6/cotejo/{reporte,resumen}_cotejo.csv y {reporte,resumen}_sin_regla.txt
Uso:      python -X utf8 scripts/06_reporte/03_cotejo_cifras.py
"""
import json
import math
import re
import sys
from difflib import get_close_matches
from pathlib import Path

import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage

sys.path.insert(0, str(Path(__file__).parent))
from comun_reporte import F2, F3, F4, F5, RAIZ, TIPOS, lee, n, pval  # noqa: E402

SAL = RAIZ / "outputs/fase6/cotejo"
SAL.mkdir(parents=True, exist_ok=True)


def js(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ texto del reporte
def textos(o):
    """Cada párrafo, elemento de lista o renglón de tabla como una línea."""
    if isinstance(o, str):
        yield "texto", o
    elif isinstance(o, list):
        for x in o:
            yield from textos(x)
    elif isinstance(o, dict):
        t = o.get("tipo")
        if t == "tabla":
            yield "pie", o.get("pie", "")
            for f in o["filas"]:
                yield "tabla", " | ".join(f)
        elif t == "imagen":
            yield "pie", o.get("pie", "")
        elif t not in ("codigo", "ecuacion"):
            for k, v in o.items():
                if k not in ("tipo", "titulo"):
                    yield from textos(v)


def abre(documento):
    """Las reglas que siguen se buscan en este documento."""
    global LINEAS, CUBIERTO, REGLAS
    spec = js(RAIZ / "outputs/fase6" / documento / "spec.json")
    LINEAS = [(t, s.replace("\u00a0", " ")) for t, s in textos(spec["secciones"]) if isinstance(s, str)]
    CUBIERTO = [[False] * len(s) for _, s in LINEAS]
    REGLAS = []
    return spec


ref_reporte = len(abre("reporte")["referencias"])


def v(x, d=0):
    """Formas aceptadas de un valor: si cae justo a la mitad del redondeo se aceptan las dos."""
    e = 10.0 ** -(d + 6)
    return sorted({n(x, d), n(x + e, d), n(x - e, d)})


def pv(p):
    return [pval(p), pval(p).replace("< ", "<")]


def c(frase, *valores):
    """Regla: la frase con sus huecos llenos debe aparecer al menos una vez."""
    partes = frase.split("{}")
    assert len(partes) == len(valores) + 1, frase
    formas = [x if isinstance(x, list) else [str(x)] for x in valores]
    patron = re.escape(partes[0])
    for f, resto in zip(formas, partes[1:]):
        patron += "(?:" + "|".join(map(re.escape, f)) + ")" + re.escape(resto)
    patron = r"(?<![\d.,])" + patron if not partes[0] else patron
    veces = 0
    for i, (_, s) in enumerate(LINEAS):
        for m in re.finditer(patron, s):
            veces += 1
            CUBIERTO[i][m.start():m.end()] = [True] * (m.end() - m.start())
    esperado = partes[0] + "".join(f[0] + r for f, r in zip(formas, partes[1:]))
    cerca = ""
    if not veces:
        frases = [x for _, s in LINEAS for x in re.split(r"(?<=[.:;]) ", s)]
        cerca = next(iter(get_close_matches(esperado, frases, 1, .2)), "")
    REGLAS.append({"ok": bool(veces), "veces": veces, "esperado": esperado, "mas_parecido": cerca})


# ------------------------------------------------------------------ salidas
eda, sup, pan = js(F2 / "eda_resumen.json"), js(F3 / "supuestos_resumen.json"), js(F3 / "panel_modelado_resumen.json")
cli, siap = js(F2.parent / "clima_resumen.json"), js(F2.parent / "siap_panel_resumen.json")
fac, clu, dis, reg, log, esc, era, opt, con, g15, dia = (
    js(F4 / f"{x}_resumen.json") for x in ("pca_factores", "clustering", "discriminante", "regresion", "logistica", "escenarios", "escenarios_era5",
                                           "optimos", "consultas", "g15", "g15_diario"))
bc, pre = js(F5 / "beneficio_costo_resumen.json"), js(F5 / "preguntas_resumen.json")
panel = lee(RAIZ / "data/processed/panel_modelado_municipio_anio.csv")
muni = lee(F4 / "consultas_municipios.csv")
pri = lee(F5 / "municipios_prioritarios.csv")
par = lee(F5 / "parametros_costos.csv").set_index("clave").valor_usado
orig = lee(F5 / "parametros_costos.csv").set_index("clave").valor_original
med = lee(F5 / "bc_medidas.csv").set_index(["medida", "unidad_geo", "escenario", "horizonte"]).bc
equ = lee(F5 / "bc_equilibrio.csv")
sen = lee(F5 / "bc_sensibilidad.csv").set_index(["medida", "caso", "horizonte"]).bc
plan = lee(F5 / "plan_accion.csv").set_index("medida")

# ------------------------------------------------------------------ introducción
se = eda["series_estatales"]
nac = pd.read_csv(RAIZ / "data/raw/siap/Cierre_agricola_mun_2025.csv", encoding="latin-1", low_memory=False)
nac = nac[nac.Nomcultivo.str.startswith("Café")].groupby("Nomestado").Volumenproduccion.sum().sort_values(ascending=False)
assert list(nac.index[:2]) == ["Chiapas", "Veracruz"]
c("En 2025 cosechó {} toneladas de café cereza, {}% del total nacional", v(se["produccion_2025_t"]), v(100 * nac["Veracruz"] / nac.sum()))
c("producía {} toneladas en 2003", v(se["produccion_2003_t"]))
c("pasó de dar {} a dar {} toneladas", v(se["rendimiento_2003_2025"][0], 2), v(se["rendimiento_2003_2025"][1], 2))
c("{} municipios cafetaleros durante {} años (2003 a 2025), lo que da {} observaciones", panel.cvegeo.nunique(), panel.anio.nunique(), v(len(panel)))
mani = lee(RAIZ / "data/raw/MANIFIESTO.csv")
assert mani.fuente.nunique() > 15
c("Fueron {} archivos de más de quince fuentes", v(len(mani)))

# ------------------------------------------------------------------ datos
c("con una diferencia de {}% en los {} años que comparten", v(eda["cuadre"]["max_abs_dif_pct"], 1), len(lee(F2 / "tab_01_cuadre_totales.csv")))
c("De los 99 municipios cafetaleros solo {} tienen una estación", cli["cafetaleros_con_estacion_util"])
ve = cli["validacion_estaciones"]
est = lee(F2.parent / "clima_validacion_estaciones.csv")
c("En {} estaciones la correlación mensual mediana fue de {} en lluvia, {} en temperatura máxima y {} en temperatura mínima",
  ve["estaciones"], *(v(est[k].median(), 2) for k in ("ppt_r", "tmax_r", "tmin_r")))
caf = siap["cafetaleros"]
c("Son {} y producen {}% del café del estado", caf["10"], v(siap["pct_produccion_estatal_cafetaleros_10"], 2))
c("Con un umbral de 8 años serían {} y con uno de 12 seguirían siendo {}", caf["8"], caf["12"])
im = pan["imputacion"]
assert sum(x for a, x in im["por_anio"].items() if int(a) <= 2009) / im["imputados"] > .95
c("El rendimiento faltaba en {} de los {} municipio-año", im["imputados"], v(len(panel)))
c("usan solo los {} datos observados", v(reg["n"]))
pr = lee(F2 / "tab_02_series_estatales.csv").set_index("anio").produccion_t
c("De 2014 a 2016 la producción cayó {}%", v(100 * (1 - pr[2016] / pr[2014])))
c("apenas había regresado a {} mil toneladas, {}% menos que en 2003", v(pr[2025] / 1000), v(-se["cambio_produccion_2003_2025_pct"]))
td = eda["clima"]["tendencias_1981_2025"]
c("La temperatura máxima sube {} °C por década (IC 95% de {} a {}) y la mínima {} °C",
  v(td["tmax"]["por_decada"], 2), *(v(x, 2) for x in td["tmax"]["ic95"]), v(td["tmin"]["por_decada"], 2))
c("tendencia significativa (p = {}), pero el déficit hídrico crece {} mm por década", v(td["ppt"]["p"], 2), v(td["deficit"]["por_decada"]))

# ------------------------------------------------------------------ supuestos
cri = lee(F4 / "pca_factores_criterios.csv").set_index("bloque")
for b, nombre in (("estructural", "Estructural"), ("social", "Social"), ("clima", "Clima")):
    r = cri.loc[b]
    c(nombre + " | {} | {} | {} | {} | {}", r.variables, v(r.kmo, 2), v(r.bartlett_chi2), r.bartlett_gl, pv(r.bartlett_p))
dg = sup["diagnosticos"]
c("observaciones influyentes ({} contra {}), y con {} observaciones", dg["cook_mayor_4n"], sup["diagnosticos_nivel"]["cook_mayor_4n"], v(dg["n"]))
c("RESET de Ramsey | p = {}", pv(dg["reset"]["p"]))
c("Shapiro-Wilk | W = {}, p {}", v(dg["shapiro"]["shapiro_W"], 3), pv(dg["shapiro"]["shapiro_p"]))
c("Breusch-Pagan | p {}", pv(dg["breusch_pagan"]["p"]))
c("Wooldridge | p {}", pv(dg["wooldridge"]["p"]))
c("VIF | Máximo de {}", v(dg["vif_max"], 1))
c("Distancia de Cook | Máximo de {} | Sí | Reportar con y sin los {} casos", v(dg["cook_max"], 3), dg["cook_mayor_4n"])
b_ = sup["corte"]
for x in ("estructural", "social", "clima"):      # "se rechaza en todos los bloques"
    assert all(b_[x]["mardia"][k]["p.value"] == "<0.001" for k in "12") and b_[x]["henze_zirkler"]["p.value"] == "<0.001"

# ------------------------------------------------------------------ etapa 1
blq = ("estructural", "social", "clima")
c("Quedaron {} factores estructurales, {} sociales y {} de clima, que resumen {} variables y explican {}%, {}% y {}%",
  *(fac[x]["k"] for x in blq), sum(len(fac[x]["variables"]) for x in blq), *(v(100 * fac[x]["var_explicada_fa"]) for x in blq))
assert [fac[x]["rotacion"] for x in blq] == ["promax", "promax", "varimax"]
c("muy relacionados entre sí ({})", v(fac["social"]["cor_puntajes"], 2))
sob1 = sum(abs(x) > 1 for f in fac["social"]["cargas_salientes"].values() for x in f.values())
c("la rotación promax da {} cargas mayores que 1", {2: "dos", 3: "tres"}[sob1])

# ------------------------------------------------------------------ etapa 2
ik = clu["indices_kmedias"]
ind = lee(F4 / "clustering_indices.csv").query("metodo.str.contains('medias')", engine="python").set_index("k")
assert ind.calinski_harabasz.idxmax() == clu["k_elegido"] == 3 and clu["k_validos"] == 3
c("Con 2 el Jaccard mínimo es de {} y con 4 baja a {}", v(ind.jaccard_min[2], 2), v(ind.jaccard_min[4], 2))
iw = lee(F4 / "clustering_indices.csv").query("metodo == 'ward' and jaccard_min >= .75").set_index("k")
assert list(iw.index) == [2]      # la única solución de Ward que también pasa el mínimo
c("Ward con 2 grupos también pasa el mínimo (Jaccard de {} y silueta de {})", v(iw.jaccard_min[2], 2), v(iw.silueta[2], 2))
fm = lee(RAIZ / "data/processed/factores_municipio.csv").merge(muni[["cvegeo", "nombre_tipologia"]], on="cvegeo")
w2 = pd.Series(fcluster(linkage(fm[clu["entrada"]], "ward"), 2, "maxclust"))
gs = fm.nombre_tipologia[w2 == w2.value_counts().idxmin()].value_counts()
assert set(gs.index) == {TIPOS[2], TIPOS[1]}, gs
c("Esa solución separa a los {} municipios de la sierra indígena, con {} de la tierra baja, del resto", gs[TIPOS[2]], gs[TIPOS[1]])
c("La silueta de {} es baja", v(clu["silueta_elegida"], 2))
c("Zona alta central ({} municipios)", clu["tamanos"]["1"])
c("Tierra baja tecnificada ({} municipios)", clu["tamanos"]["2"])
c("Sierra indígena de bajo manejo ({} municipios)", clu["tamanos"]["3"])
per = lee(F4 / "clustering_perfiles.csv")
per = per[per.variable == "rend_periodo_t_ha"].set_index("tipologia").media      # media simple de los municipios, solo con datos observados
rt = [v(per[k], 2) for k in (1, 2, 3)]
c("son de {}, {} y {} toneladas por hectárea, respectivamente", *rt)

# ------------------------------------------------------------------ etapa 3
A = dis["A_factores"]
ac = round(A["lda_loo"]["exactitud"] * 99)
c("Acierta en {} de 99 municipios, {} / 99 = {}%, contra {}% que se esperaría por azar", ac, ac, v(100 * ac / 99, 1), v(100 * dis["azar"]["proporcional"], 1))
c("pero bajó a {}% porque con {} municipios en un grupo", v(100 * A["qda_loo"]["exactitud"], 1), dis["tamanos"]["3"])
c("La prueba M de Box rechaza la igualdad de covarianzas (p {})", pv(A["box_m"]["p"]))
mal = A["mal_clasificados_lda"]
c("Los seis mal clasificados ({} y {})", ", ".join(mal[:-1]), mal[-1])
assert len(mal) == 6
cf = lee(F4 / "discriminante_confusion.csv").query("modelo == 'A factores, LDA LOO'").pivot(index="observada", columns="predicha", values="Freq")
for i, t in enumerate(TIPOS):
    c(t + " | {} | {} | {} | {}%", *(int(x) for x in cf.iloc[i]), v(100 * cf.iloc[i, i] / cf.iloc[i].sum()))

# ------------------------------------------------------------------ etapa 4
ai = sup["clima_t_vs_t1"]["t1_menos_t_aic_por_ventana"].values()
c("ganó el del mismo año, por {} a {} puntos de AIC", v(min(ai)), v(max(ai)))
rs = lee(F4 / "regresion_sensibilidad.csv")
tm = rs[rs.variable == "tmax_max_prim"].set_index("modelo")
rep = lee(F4 / "g15_diario_replica_tmax.csv").set_index("version")
fin, sat, er5 = tm.loc["Driscoll-Kraay (2) [principal]"], tm.loc["sin atípicos (D3)"], rep.loc["Todas las temperaturas de ERA5-Land, mes más caluroso (mismo modelo)"]
assert sat.efecto_ic_sup > 0 and er5.ic_sup > 0 and (tm.efecto_pct < 0).all()
c("cada grado más se asocia con {}% menos rendimiento", v(-fin.efecto_pct, 1))
mas = lambda x, d=1: [("" if z.startswith("−") else "+") + z for z in v(x, d)]  # noqa: E731
for fila, k in (("Lluvia anual (100 mm)", "ppt_anual"), ("T. máxima media anual (°C)", "tmax_media_anual"), ("T. mínima media anual (°C)", "tmin_media_anual"),
                ("Lluvia de primavera (100 mm)", "ppt_prim"), ("T. máxima más alta de primavera (°C)", "tmax_max_prim"), ("T. mínima más baja de primavera (°C)", "tmin_min_prim")):
    z = reg["salida_clave"][k]
    c(fila + " | {}% | {} a {} | {} | {}", mas(z["efecto_pct"]), *(v(x, 1) for x in z["ic95"]), pv(z["p"]), "Sí" if z["signo_estable"] else "No")
c("esa variable se mueve apenas {} °C", v(reg["escenarios_preliminares"]["sd_temperatura"]["tmin_media_anual"]["sd_dentro_mun_anio"], 1))
c("Sin los {} rendimientos atípicos el efecto baja a {}% y con las temperaturas de ERA5-Land a {}%",
  eda["rendimiento"]["atipicos_z_robusto_3_5"], v(sat.efecto_pct, 1), v(er5.efecto_pct_1c, 1))
otras = rep[rep.variable.isin(["e_tmax_media_prim", "e_tmax_max_prim"])]
tcm = rep.loc["TerraClimate, media de primavera"]
assert (otras.efecto_pct_1c > 0).all() and (otras.p > .05).all() and tcm.p > .05
c("con TerraClimate el efecto se queda en {}%, y con ERA5-Land la media o el día más caluroso dan cambios de {} a {}%, ninguno significativo",
  v(tcm.efecto_pct_1c, 1), ["+" + x for x in v(otras.efecto_pct_1c.min(), 1)], ["+" + x for x in v(otras.efecto_pct_1c.max(), 1)])
c("explica solo {}% de la variación del rendimiento dentro de cada municipio", v(100 * reg["diagnosticos"]["r2_dentro"], 1))
um = lee(F4 / "g15_diario_umbrales.csv")
c("cuatro variables mensuales y {} indicadores diarios", len(um[["ventana", "variable"]].drop_duplicates()))
ca = lee(F4 / "regresion_umbrales_candidatos.csv")
m_ = ca.loc[ca.delta_aic.idxmin()]
assert len(ca) == 4 and m_.borde and m_.p_bisagra > .05 and not m_.cumple_reset and not ca.adoptable.any() and not um.cumple_regla.any()
ro = reg["roya"]["x_tipologia"]["tipologia::2:roya"]
c("la tierra baja rindió {}% más que la zona alta respecto a lo normal (IC 95% de {} a {})", v(ro["efecto_pct"]), *(v(x) for x in ro["ic"]))

# ------------------------------------------------------------------ etapa 5
c("Con esa regla, {}% de los municipio-año de 2006 a 2025 fueron malos", v(100 * panel[panel.anio >= 2006].mala_15.mean(), 1))
me = lee(F4 / "logistica_metricas.csv")
pb = me[me.muestra == "prueba (2019+)"].set_index("modelo")
vc = me.set_index("modelo").loc["L3 ventana creciente"]
L1, L2, L3 = (pb.loc[x] for x in ("L1 explicativo", "L2 alerta temprana", "L3 alerta solo dinámica"))
pe, th = pb.loc["referencia: persistencia (mala el año anterior)"], pb.loc["referencia: tasa histórica del municipio"]
for nom, r in (("L3, solo dinámica", L3), ("Regla simple", pe), ("L1, explicativo", L1), ("L2, con clima", L2), ("Tasa histórica", th)):
    fila = next(s for t, s in LINEAS if t == "tabla" and s.startswith(nom))
    c(fila.split(" | ")[0] + " | " + fila.split(" | ")[1] + " | {} | {} a {}", v(r.auc, 2), v(r.auc_inf, 2), v(r.auc_sup, 2))
a_ = log["L1 explicativo"]["anios_prueba"]
assert log["L3 alerta solo dinámica"]["anios_prueba"] == [2019, 2025]
c("L1 se prueba hasta {}", a_[1])
c("L3 no usa clima y llega a {}, mientras que el modelo con clima se queda en {}", v(L3.auc, 2), v(L2.auc, 2))
c("desde 2010, L3 da {}", v(vc.auc, 2))
c("ya alcanza {}, así que el modelo mejora, pero no tanto como parecería si solo se viera el {}", v(pe.auc, 2), v(L3.auc, 2))
en = me[me.muestra.str.startswith("entrenamiento")].iloc[0]
c("La prueba solo tiene {} malas cosechas en {} casos ({}%), contra {}% en el entrenamiento", int(L3.eventos), int(L3.n), v(100 * L3.tasa, 1), v(100 * en.tasa, 1))

# ------------------------------------------------------------------ etapa 6
be, e1 = esc["base_estado"], esc["estado"]["+1 °C"]
c("({} toneladas, con un valor de {} millones de pesos de 2025)", v(be["produccion_t"]), v(be["valor_mill_mxn_2025"], 1))
c("Con 1 °C más se perdería de {}% a {}% de la producción", v(-e1["pct_B"][0], 1), v(-e1["pct_A"][0], 1))
for k, z in esc["estado"].items():
    pm = sorted((-z["mill_mxn_A"], -z["mill_mxn_B"]))
    c(k.replace("-10 %", "−10%") + " | {}% ({} a {}) | {}% ({} a {}) | {}", mas(z["pct_A"][0]), v(z["pct_A"][1], 1), v(z["pct_A"][2], 1), mas(z["pct_B"][0]), v(z["pct_B"][1], 1),
      v(z["pct_B"][2], 1), f"{n(pm[0])} a {n(pm[1])}" if pm[0] > 0 else "Sin pérdida")
er = era["veracruz"]["+1 °C"]
pc = [-x["pct"][0] for x in er.values()]
assert [k for k, x in er.items() if x["pct"][2] < 0] == ["TerraClimate A"]
c("Las cuatro estimaciones de +1 °C son pérdidas, de {}% a {}%", v(min(pc), 1), v(-e1["pct_A"][0], 1))
l2 = esc["linea2_mala_cosecha"]
act = {k[:9]: x["perdida_actual_mill_mxn"] for k, x in l2.items()}
c("que suma {} millones de pesos al año", v(act["2006-2025"]))
c("tasa de descuento $r$ de {}% real", v(100 * esc["parametros"]["tasa_descuento"]))

# ------------------------------------------------------------------ resultados: dónde
M = muni.sort_values("prod_t_2019_2025", ascending=False)
tot = M.prod_t_2019_2025.sum()
for _, r in M.head(5).iterrows():
    c(r.municipio + " | {} | {}% | {} | {}", v(r.prod_t_2019_2025), v(100 * r.prod_t_2019_2025 / tot, 1), v(r.cosechada_ha_2019_2025), v(r.rend_t_ha_2019_2025, 2))
ha = M.cosechada_ha_2019_2025.sum()
c("Los 99 municipios | {} | 100% | {} | {}", v(tot), v(ha), v(tot / ha, 2))
co = con["concentracion"]
c("Diez municipios producen {}% del café y {} producen 80%", v(co["top10"]), co["municipios_80pct"])
pt = M.groupby("nombre_tipologia").prod_t_2019_2025.sum() / tot * 100
pz = lee(F4 / "clustering_perfiles.csv").set_index(["variable", "tipologia"]).media
c("sus cafetales están a {} m en promedio", v(pz["geo_alt_cafe_media_m", 1]))
c("sus cafetales están a {} m, menos de la mitad", v(pz["geo_alt_cafe_media_m", 2]))
c("usan fertilizante químico ({}%) y reciben asistencia técnica ({}%)", v(pz["ca22_pct_fertilizantes", 2]), v(pz["ca22_pct_asistencia_tecnica", 2], 1))
c("donde {}% de la población de cada municipio, en promedio, habla una lengua indígena", v(pz["iter_pct_hli", 3]))
c("donde menos se poda ({}% de las unidades) y se fertiliza ({}%)", v(pz["ca22_pct_podas", 3]), v(pz["ca22_pct_fertilizantes", 3]))
c("la zona alta central aporta {}%, la sierra indígena {}% y la tierra baja {}%", *(v(pt[TIPOS[i]]) for i in (0, 2, 1)))
dp = con["descomposicion_produccion"]
c("{}% viene de la superficie y solo {}% del rendimiento", v(100 * dp["parte_superficie"]), v(100 * dp["parte_rendimiento"]))
c("cada hectárea le rinde {}% menos que el promedio", v(100 * (1 - M.iloc[0].rend_t_ha_2019_2025 / (tot / ha))))
c("100 hectáreas y el rendimiento promedio del estado ({} t/ha)", v(tot / ha, 2))
gr = pre["grupos"]
assert gr["Chico y rinde"]["pct_produccion"] + gr["Chico y rinde poco"]["pct_produccion"] < 1
c("Los {} municipios chicos suman menos de 1% del café", co["municipios_menos_100ha"])
ult = list(M.tail(5).municipio[::-1])
c("Los que menos producen son {}, {}, {}, {} y {}", *ult)
gp = gr["Grande y rinde poco"]
c("en los {} municipios grandes que rinden poco, con {} t/ha en promedio: hacen {}% de la producción y concentran {}% de la brecha",
  gp["municipios"], v(gp["rend_t_ha"], 2), v(gp["pct_produccion"]), v(gp["pct_brecha"]))
G = M[M.cosechada_ha_2019_2025 >= 100].sort_values("rend_t_ha_2019_2025", ascending=False)
x = G.head(3)
c("los mejores rendimientos son los de {} ({}), {} ({}) y {} ({})", *(z for _, r in x.iterrows() for z in (r.municipio, v(r.rend_t_ha_2019_2025, 2))))
x = G.tail(3).iloc[::-1]
c("los peores los de {}, {} y {}, entre {} y {} t/ha", *x.municipio, v(x.rend_t_ha_2019_2025.min(), 2), v(x.rend_t_ha_2019_2025.max(), 2))

# ------------------------------------------------------------------ resultados: factores
ft = con["factores"]
c("Los ocho factores explican {}% de la diferencia de rendimiento", v(100 * ft["r2"]))
ag, te = ft["tabla"]["cli_F1"], ft["tabla"]["est_F1"]
assert [k for k, x in ft["tabla"].items() if x["p_holm"] < .05] == ["cli_F1"]
c("va con {}% más rendimiento (IC 95% de {} a {})", v(ag["efecto_pct"], 1), *(v(x, 1) for x in ag["ic95"]))
c("La tecnificación y asistencia técnica da +{}% (IC 95% de {} a {})", v(te["efecto_pct"], 1), *(v(x, 1) for x in te["ic95"]))
pf = lee(F5 / "preguntas_perfil.csv").set_index("Unnamed: 0")
asi = pf.loc["ca22_pct_asistencia_tecnica", "Veracruz"]
c("solo {}% de las unidades que usan alguna tecnología recibe asistencia", v(asi, 1))
mp = lee(F4 / "consultas_perfil_mejores_peores.csv").set_index("variable")
fe, sm, ma_, tx = (mp.loc[k] for k in ("ca22_pct_fertilizantes", "ca22_pct_semilla_mejorada", "tasa_mala_15", "tmax_media_anual"))
c("En los mejores usa fertilizante {}% de las unidades y en los peores {}% (p = {})", v(fe.mejores_10), v(fe.peores_10), v(fe.p_wilcoxon, 2))
c("La semilla mejorada va de {}% a {}%, aunque no es concluyente (p = {})", v(sm.mejores_10), v(sm.peores_10), v(sm.p_wilcoxon, 2))
c("los peores tienen más años malos, {}% contra {}%", v(100 * ma_.peores_10), v(100 * ma_.mejores_10))
up = bc["unidades"]
orden = ["Veracruz", *TIPOS]
c("Unidades con café | {} | {} | {} | {}", *(v(up[t]["up"]) for t in orden))
for fila, var, d, suf in (("Superficie de café por unidad (ha)", "ca22_cafe_sup_media_up_ha", 1, ""), ("Productores de 65 años o más", "ca22_pct_prod_65_mas", 0, "%"),
                          ("Productores indígenas", "ca22_pct_prod_indigena", 0, "%"), ("Usan fertilizantes", "ca22_pct_fertilizantes", 0, "%"),
                          ("Recibieron asistencia técnica (a)", "ca22_pct_asistencia_tecnica", 1, "%"), ("Obtuvieron crédito", "ca22_pct_obtuvo_credito", 1, "%"),
                          ("Reportan costos altos (b)", "ca22_pct_prob_costos", 0, "%")):
    c(fila + " | " + " | ".join(["{}" + suf] * 4), *(v(pf.loc[var, t], d) for t in orden))
c("Son cafetales chicos, de {} hectáreas en promedio", v(pf.loc["ca22_cafe_sup_media_up_ha", "Veracruz"], 1))
c("donde solo {}% de las unidades fertiliza, contra {}% en la tierra baja", v(pf.loc["ca22_pct_fertilizantes", TIPOS[2]]), v(pf.loc["ca22_pct_fertilizantes", TIPOS[1]]))
assert pf.loc["ca22_pct_obtuvo_credito", "Veracruz"] < 5

# ------------------------------------------------------------------ resultados: brecha
br = con["brecha_p75"]["Veracruz"]
c("Veracruz produciría unas {} toneladas más al año, {}% más", v(round(br["brecha_t"], -2)), v(br["pct_de_su_produccion"]))
c("Al precio medio rural son {} millones de pesos", v(bc["brecha_bruta_mill"]))
c("De los {} pesos que se pagan por kilo de cereza, {} se van en cosecharlo y {} en el mantenimiento",
  v(bc["precio_kg"], 2), v(bc["cosecha_kg"], 2), v(bc["mantenimiento_kg"], 2))
c("al productor le quedan unos {} pesos. Entonces, de los {} millones quedarían {}", v(bc["margen_kg"], 2), v(bc["brecha_bruta_mill"]), v(bc["brecha_neta_mill"]))
c("el kilo adicional cuesta {} pesos en lugar de {}", v(bc["costo_marginal_oic_kg"], 2), v(bc["cosecha_kg"] + bc["mantenimiento_kg"], 2))
t5 = pre["brecha_top10"]
c("({}%) están en diez municipios, encabezados por {}, {}, {}, {} y {}", v(pre["brecha_10_mayores_pct"]), *t5[:5])

# ------------------------------------------------------------------ resultados: clima
c("la zona cafetalera se calienta {} °C por década", v(td["tmax"]["por_decada"], 2))
ox, om = opt["corte"]["tmax_media_anual"], opt["corte"]["tmedia_anual"]
c("alrededor de {} °C de máxima media anual (IC 95% de {} a {})", v(ox["optimo"], 1), *(v(x, 1) for x in ox["ic95_boot"]))
oe = next(x for x in dia["optimos"] if x["enfoque"].startswith("entre") and x["variable"] == "tmax_media_anual")
c("Con ERA5-Land el óptimo sale en {} °C", v(oe["optimo"], 1))
ar = muni.tmax_media_anual > ox["optimo"]
par_ar = 100 * muni[ar].prod_t_2019_2025.sum() / tot
assert ar.sum() == opt["municipios_sobre_optimo_tmax"]
c("Hoy {} de los 99 municipios están arriba de {} °C y hacen {}% de la producción", int(ar.sum()), v(ox["optimo"], 1), v(par_ar))
assert om["p_cuadratico"] > .05
c("el óptimo sería de {} °C", v(om["optimo"], 1))
c("más cálidos que los 10 peores ({} contra {} °C de máxima)", v(tx.mejores_10, 1), v(tx.peores_10, 1))
un = g15["unam"]
c("El primer grado llegaría entre {}, si sigue la tendencia, y {}, en el escenario RCP 8.5. El segundo, entre {} y {}",
  f"{un['anio_mas1c_si_sigue_tendencia_observada']:.0f}", f"{un['rcp8.5']['anio_mas1c_desde_base_proyectada']:.0f}",
  f"{un['anio_mas2c_si_sigue_tendencia_observada']:.0f}", f"{un['rcp8.5']['anio_mas2c_desde_base_proyectada']:.0f}")
c("de {} a {} millones de pesos al año con TerraClimate y de {} a {} con ERA5-Land", v(-e1["mill_mxn_B"]), v(-e1["mill_mxn_A"]),
  v(er["ERA5-Land A"]["perdida_anual_mill"]), v(er["ERA5-Land B"]["perdida_anual_mill"]))
gz = lee(F4 / "g15_gaez_resumen.csv").set_index("grupo")
m50 = ["cambio_si_45_2050_pct", "cambio_si_85_2050_pct", "cambio_si0_45_2050_pct", "cambio_si0_85_2050_pct"]
c("sube de {}% a {}% hacia mediados de siglo", v(gz.loc["Veracruz", m50].min()), v(gz.loc["Veracruz", m50].max()))
c("La mejora se concentra en los {} municipios más frescos", int(gz.loc["Abajo del óptimo", "municipios"]))
c("En los {} que ya están arriba del óptimo, sin el efecto del CO₂, sube apenas de {}% a {}%", int(gz.loc["Arriba del óptimo", "municipios"]),
  v(gz.loc["Arriba del óptimo", m50[2:]].min()), v(gz.loc["Arriba del óptimo", m50[2:]].max()))
lm = lee(F4 / "escenarios_linea2_municipio.csv").query("escenario == '+1 °C'")
fr = lm.sort_values("prob_actual", ascending=False)
top = fr[fr.prob_actual >= fr.prob_actual.max() - 1e-9]
assert set(top.municipio) == {"Xalapa", "Jalcomulco", "Texcatepec", "Zacualpan"}, list(top.municipio)
c("Xalapa, Jalcomulco, Texcatepec y Zacualpan ({}% de los años)", v(100 * top.prob_actual.iloc[0]))
x = lm.sort_values("perdida_actual_mxn", ascending=False).head(4)
c("{} ({} millones al año), {} ({}), {} ({}) y {} ({})", *(z for _, r in x.iterrows() for z in (r.municipio, v(r.perdida_actual_mxn / 1e6, 1))))
c("El total del estado es de {} millones y depende mucho del periodo: con los años de la roya serían {} y con 2019-2025, apenas {}",
  v(act["2006-2025"]), v(act["2006-2018"]), v(act["2019-2025"]))
ci = {(x["evento"], x["valor"]): x["tasa_mala_15"] for x in eda["malas_cosechas"]["vs_ciclon"]}
c("{}% de las cosechas fue mala contra {}% sin ella", v(100 * ci["decl_ciclon_ant", 1], 1), v(100 * ci["decl_ciclon_ant", 0], 1))
om_ = log["razones_momios_significativas"]["L2 alerta temprana"]["decl_ciclon_ant"]
c("razón de momios de {} (IC 95% de {} a {}). Como el signo", v(om_["or"], 2), *(v(x, 2) for x in om_["ic"]))

# ------------------------------------------------------------------ resultados: precio
px = lee(F5 / "precios_brecha.csv").set_index("anio")
pp = bc["precios"]
c("el productor recibía alrededor de {}% del precio internacional", v(px.parte_productor_pct.loc[2003:2019].mean()))
c("De 2020 a 2025 recibió {}% y en 2025 solo {}%", v(pp["parte_por_periodo"]["2020-2025"], 1), v(pp["parte_2025"]))
c("Ese año el arábica subió {}% en pesos reales y el precio rural {}%", *(v(100 * (px[k][2025] / px[k][2024] - 1)) for k in ("arabica_internacional", "medio_rural_veracruz")))
c("En los {} años de la serie, cuando el precio internacional sube 10% el rural sube {}% en el mismo año (elasticidad de {}, IC 95% de {} a {})",
  pp["n"], v(10 * pp["transmision"]), v(pp["transmision"], 2), *(v(x, 2) for x in pp["ic"]))
c("la misma parte que en 2003-2007 ({}%), en 2019-2025 habría cobrado {} pesos más por tonelada: {} × {} = {} millones", v(pp["parte_2003_2007"], 1),
  v(pp["contrafactual_mxn_t"]), v(tot), v(pp["contrafactual_mxn_t"]), v(pp["contrafactual_mill"]))
assert 7.5 < pp["contrafactual_mill"] / bc["brecha_neta_mill"] < 8
c("Son casi ocho veces los {} millones netos", v(bc["brecha_neta_mill"]))

# ------------------------------------------------------------------ resultados: medidas
V, K = "Veracruz", {"ren": "1. Renovación", "som": "2. Sombra", "asi": "3. Asistencia técnica", "ale": "4a. Alerta temprana", "seg": "4b. Seguro", "ven": "5. Venta organizada"}
B = lambda m, e="medio", h=10, u=V: med[K[m], u, e, h]  # noqa: E731
for fila, m in (("Renovación del cafetal", "ren"), ("Sombra", "som"), ("Asistencia técnica", "asi"), ("Alerta temprana", "ale"), ("Seguro agrícola", "seg"),
                ("Venta organizada, grupos de 100", "ven")):
    c(fila + " | {} | {} | {} | {} a {}", *(v(B(m, h=h), 2) for h in (5, 10, 15)), v(B(m, "bajo"), 2), v(B(m, "alto"), 2))
v2 = bc["venta_grupos_200"]
g200 = [v(v2[V]["5"], 2), v(v2[V]["10"], 2), v(sen[K["ven"], "grupos de 200", 15], 2)]
c("Venta organizada, grupos de 200 | {} | {} | {}", *g200)
c("la renovación regresa {} centavos, la asistencia {} y la sombra {}", *(v(100 * B(m)) for m in ("ren", "asi", "som")))
c("La alerta temprana da {}, aunque", v(B("ale"), 2))
E = lambda m, t, u=V: equ[(equ.medida == K[m]) & equ.variable.str.contains(t, regex=False) & (equ.unidad_geo == u) & (equ.horizonte == 10)].valor.item()  # noqa: E731
c("Se paga a partir de {}%", v(E("ale", "debe evitar"), 2))
c("con 50 socios regresa {}, con 100 regresa {} y con 200 regresa {}. Para recuperarse en 10 años se necesitan {} socios",
  v(sen[K["ven"], "grupos de 50", 10], 2), v(B("ven"), 2), g200[1], math.ceil(E("ven", "socios")))
c("{} en la tierra baja, {} en la zona alta y {} en la sierra indígena", *(v(v2[TIPOS[i]]["10"], 2) for i in (1, 0, 2)))
for fila, caso in (("Resultado central", "central (medio)"), ("Tasa de descuento de 5%", "tasa de 5%")):
    c(fila + " | {} | {} | {} | {}", *(v(sen[K[m], caso, 10], 2) for m in ("ren", "som", "asi", "ven")))
c("Precio de la encuesta de la OIC ({} pesos por kilo) | {} | {} | {} | {}", v(bc["precio_oic_2025"], 2),
  *(v(sen[K[m], "precio de la encuesta OIC", 10], 2) for m in ("ren", "som", "asi", "ven")))
c("La renovación necesitaría {} pesos por kilo, o {} toneladas por hectárea", v(E("ren", "precio necesario"), 1), v(E("ren", "rendimiento pleno"), 1))

# ------------------------------------------------------------------ plan: tabla resumen y fichas
P = {k: plan.loc[x] for k, x in {"ren": "1. Renovación (potencial)", "som": "2. Sombra (potencial)", "asi": "3. Asistencia técnica (solo firmes)", "ale": "4a. Alerta temprana",
                                 "seg": "4b. Seguro (toda la superficie)", "ven": "5. Venta organizada"}.items()}
ct = lambda m, e, d=0: v(P[m][f"costo_total_mill_{e}"], d)  # noqa: E731
bm = lambda m, e, d=0: v(P[m][f"beneficio_mill_{e}"], d)  # noqa: E731
bt = lambda m, e, r=-2: v(round(P[m][f"beneficio_t_{e}"], r))  # noqa: E731
c("Venta organizada en grupos de 200 | Financiar | {} millones para 10% de los productores", ct("ven", "alto"))
c("Financiar como prueba y medir su efecto | {} millones al año", ct("ale", "medio", 1))
c("Piloto con grupo de comparación | {} pesos por productor, dos años", v(P["asi"].costo_unitario_medio))
c("Piloto junto con los apoyos de CONAFOR | {} millones por cada 100 ha", v(par.sombra_costo_medio / 1e4, 1))
c("Piloto solo en cafetales de muy bajo rendimiento | {} millones por cada 100 ha", v(par.renovacion_costo_medio / 1e4, 1))
c("cotizar una póliza de café | {} pesos por hectárea y año", v(bc["seguro"]["prima_ha"]))
fo = bc["focalizacion"]
vf = fo["venta_firme"]
c("{} municipios donde un grupo de 200 recupera su costo a 10 años con las dos formas de medir las toneladas por productor: {} de la zona alta central, {} de la tierra baja y {} de la sierra indígena",
  vf["municipios"], *(vf["por_tipologia"][t] for t in TIPOS))
c("El productor recibe {}% del precio internacional (2020-2025) contra {}% antes", v(pp["parte_por_periodo"]["2020-2025"]), v(px.parte_productor_pct.loc[2003:2019].mean()))
ap = par.comercio_apoyo_grupo
c("{} millones de pesos por grupo, tope de Comercio Justo 2026", v(ap / 1e6, 1))
c("Son {} pesos por socio con 200, {} con 100 y {} con 50", *(v(ap / k) for k in (200, 100, 50)))
c("Cobertura | {} productores, 10% de los del estado (unos {} grupos de 200)", v(P["ven"].cobertura), v(P["ven"].cobertura / 200))
c("Bajo: {}; medio: {}; alto: {} millones de pesos (grupos de 200, 100 y 50)", ct("ven", "alto"), ct("ven", "medio"), ct("ven", "bajo"))
c("{} millones de pesos al año ({} a {}), unos {} pesos por productor", bm("ven", "medio"), bm("ven", "bajo"), bm("ven", "alto"), v(bc["venta_por_productor"]["sobreprecio_11"]))
c("Con 200 socios: {} a 5 años y {} a 10 años. Con 100: {} a 5 años y {} a 10 años", g200[0], g200[1], v(B("ven", h=5), 2), v(B("ven"), 2))
c("entrega {} pesos al año por productor de café", v(par.ppb_apoyo))
c("Si los recibieran los {} productores del censo serían {} millones al año, {}% del valor", v(fo["up_cafe"]), v(fo["apoyo_si_todos_mill"]), v(fo["apoyo_pct_valor"]))
c("{} veces el valor de la brecha de rendimiento", v(fo["apoyo_si_todos_mill"] / bc["brecha_bruta_mill"], 1))
c("{} pesos por socio, una sola vez; el apoyo actual es de {} pesos al año", v(ap / 200), v(par.ppb_apoyo))
c("Los {} municipios de la venta organizada", vf["municipios"])
c("10% del monto de un año: {} millones de pesos, que alcanzan para {} productores", v(fo["diez_pct_mill"]), v(fo["diez_pct_productores"]))
c("el monto está fijo en {} millones", v(fo["diez_pct_mill"]))
c("{} millones de pesos al año para esos productores", v(bc["venta_por_productor"]["diez_pct_apoyo_mill_anio"], 1))
c("Beneficio/costo | {} a 5 años y {} a 10 años", g200[0], g200[1])
c("En la sierra indígena el apoyo equivale a {}% de lo que el productor vende", v(fo["apoyo_entre_ingreso_tipologia"][TIPOS[2]]))
c("Las malas cosechas cuestan {} millones de pesos al año y L3 las distingue en años que no vio (AUC de {}, IC 95% de {} a {})",
  v(act["2006-2025"]), v(L3.auc, 2), v(L3.auc_inf, 2), v(L3.auc_sup, 2))
c("{} pesos, presupuesto de acompañamiento técnico", v(par.tecnico_anio))
c("Bajo: {}; medio: {}; alto: {} millones de pesos al año", ct("ale", "alto", 1), ct("ale", "medio", 1), ct("ale", "bajo", 1))
c("{} t y {} millones de pesos al año ({} a {} t; {} a {} millones)", bt("ale", "medio", -1), bm("ale", "medio", 1), v(P["ale"].beneficio_t_bajo), bt("ale", "alto"),
  bm("ale", "bajo", 1), bm("ale", "alto", 1))
c("{} a 5 años y {} a 10 años ({} a {})", v(B("ale", h=5), 2), v(B("ale"), 2), v(B("ale", "bajo"), 2), v(B("ale", "alto"), 2))
sg_ = fo["seguro_pago_mayor_prima"]
c("{} municipios donde el pago esperado supera la prima, {} de ellos de la zona alta central", sg_["municipios"], sg_["por_tipologia"][TIPOS[0]])
s_ = bc["seguro"]
c("es {}% del valor, casi igual a la tarifa de {}%", v(s_["prima_justa_pct"]["medio"], 2), v(100 * s_["tarifa"], 2))
c("{} pesos ({}% del valor de la cosecha por hectárea)", v(s_["prima_ha"]), v(100 * s_["tarifa"], 2))
c("{} ha, toda la superficie, como referencia", v(ha))
c("{} millones de pesos al año en los tres escenarios", ct("seg", "medio"))
c("{} millones de pesos al año en pagos ({} a {})", bm("seg", "medio"), bm("seg", "bajo"), bm("seg", "alto"))
c("{} a 5 años y {} a 10 años ({} a {})", v(B("seg", h=5), 2), v(B("seg"), 2), v(B("seg", "bajo"), 2), v(B("seg", "alto"), 2))
c("En la sierra indígena no conviene con esta tarifa ({})", v(B("seg", u=TIPOS[2]), 2))
af = bc["asistencia_firme"]
assert len(af["lista"]) == 6
c("Su brecha de rendimiento es de {}% de su producción, y en el estado solo {}% de las unidades", v(af["brecha_pct"]), v(asi, 1))
c("con resultados mixtos: +{}% y +{}% en Uganda", v(100 * par.asistencia_efecto_medio, 1), v(100 * par.asistencia_efecto_alto, 1))
c("{} pesos por dos años ({} por uno y {} por tres)", *(v(P["asi"][f"costo_unitario_{e}"]) for e in ("medio", "alto", "bajo")))
c("{} productores si se atendiera a todos", v(af["productores"]))
c("Bajo: {}; medio: {}; alto: {} millones de pesos", ct("asi", "alto"), ct("asi", "medio"), ct("asi", "bajo"))
c("{} t y {} millones de pesos al año (0 a {} t; 0 a {} millones)", bt("asi", "medio"), bm("asi", "medio", 1), bt("asi", "alto"), bm("asi", "alto", 1))
c("Beneficio/costo | {} a 5 años y {} a 10 años", v(af["bc"]["medio"]["5"], 2), v(af["bc"]["medio"]["10"], 2))
c("si cerrara casi toda la brecha ({} a 10 años), y los estudios miden aumentos de {}% a {}%, no de {}%", v(af["bc_toda_brecha"]["10"], 2),
  v(100 * par.asistencia_efecto_medio), v(100 * par.asistencia_efecto_alto), v(af["brecha_pct"]))
c("{} municipios con temperatura máxima media mayor que {} °C, solo en parcelas sin sombra suficiente (cerca de {}%)", bc["sombra"]["municipios"], v(ox["optimo"], 1),
  v(100 * par.sin_sombra_suficiente))
c("{}% de la producción está arriba del óptimo de temperatura y 1 °C más costaría de {} a {} millones", v(par_ar), v(-e1["mill_mxn_B"]), v(-e1["mill_mxn_A"]))
c("{} pesos ({} a {}), reglas 2026 de CONAFOR", *(v(P["som"][f"costo_unitario_{e}"]) for e in ("medio", "alto", "bajo")))
c("{} ha de cobertura potencial. El piloto se propone por bloques de 100 ha, {} millones", v(P["som"].cobertura), v(par.sombra_costo_medio / 1e4, 1))
c("Bajo: {}; medio: {}; alto: {} millones de pesos si", ct("som", "alto"), ct("som", "medio"), ct("som", "bajo"))
c("Pérdida evitada con 1 °C más: {} t y {} millones de pesos al año ({} a {} t; {} a {} millones)", bt("som", "medio"), bm("som", "medio"), bt("som", "bajo"),
  bt("som", "alto"), bm("som", "bajo"), bm("som", "alto"))
c("Beneficio/costo | {} a 5 años y {} a 10 años", v(B("som", h=5), 2), v(B("som"), 2))
c("{}% de la brecha está en {} municipios grandes que rinden {} t/ha", v(gp["pct_brecha"]), gp["municipios"], v(gp["rend_t_ha"], 2))
c("{} pesos [63], con un rango de {} [57] a {} [71]", *(v(P["ren"][f"costo_unitario_{e}"]) for e in ("medio", "alto", "bajo")))
c("{} ha de cobertura potencial. El piloto se propone por bloques de 100 ha, {} millones", v(P["ren"].cobertura), v(par.renovacion_costo_medio / 1e4, 1))
c("Bajo: {}; medio: {}; alto: {} millones de pesos si", ct("ren", "alto"), ct("ren", "medio"), ct("ren", "bajo"))
c("plena producción: {} t y {} millones de pesos al año ({} a {} t; {} a {} millones)", bt("ren", "medio"), bm("ren", "medio"), bt("ren", "bajo"), bt("ren", "alto"),
  bm("ren", "bajo"), bm("ren", "alto"))
c("Beneficio/costo | {} a 5 años y {} a 10 años", v(B("ren", h=5), 2), v(B("ren"), 2))
c("el resultado es negativo ({} a 10 años)", v(sen[K["ren"], "parte del rendimiento medio", 10], 2))

# ------------------------------------------------------------------ limitaciones
c("En 2022 el SIAP registró {} pesos por kilo en Veracruz y la encuesta de la OIC, en cuatro estados, {} pesos", v(bc["precio_siap_2022_nominal"], 2), v(orig.precio_encuesta_oic))
c("Con TerraClimate es de {}% por grado, con ERA5-Land de {}% y sin atípicos de {}%", v(fin.efecto_pct, 1), v(er5.efecto_pct_1c, 1), v(sat.efecto_pct, 1))
c("El clima del año explica solo {}% de la variación", v(100 * reg["diagnosticos"]["r2_dentro"], 1))
c("Las tipologías son gradientes (silueta de {})", v(clu["silueta_elegida"], 2))
c("se probó con solo {} malas cosechas", int(L3.eventos))
nf = pri[(pri.razon_sup_siap_censo > 2) | (pri.razon_sup_siap_censo < .5)]
c("En {} municipios, con {}% de la producción, la superficie por unidad", len(nf), v(100 * nf.prod_t.sum() / pri.prod_t.sum()))

# ------------------------------------------------------------------ conclusiones
c("Jaccard medio mínimo de {}, y el LDA reconoce {}% de los municipios", v(min(clu["jaccard_elegido"]), 2), v(100 * ac / 99, 1))
c("{}% por grado (p = {}) en el modelo final, pero {}% sin atípicos y {}% con ERA5-Land", v(fin.efecto_pct, 1), v(fin.p, 3), v(sat.efecto_pct, 1), v(er5.efecto_pct_1c, 1))
sc = reg["salida_clave"]
c("p = {} en la lluvia anual y p = {} en la de primavera", v(sc["ppt_anual"]["p"], 2), v(sc["ppt_prim"]["p"], 2))
c("la asistencia técnica da +{}% (IC 95% de {} a {})", v(te["efecto_pct"], 1), *(v(x, 1) for x in te["ic95"]))
c("AUC de {} (IC 95% de {} a {}) en años que el modelo no vio; la regla simple da {}", v(L3.auc, 2), v(L3.auc_inf, 2), v(L3.auc_sup, 2), v(pe.auc, 2))
c("A 10 años la renovación regresa {}, la sombra {} y la asistencia {} por cada peso", *(v(B(m), 2) for m in ("ren", "som", "asi")))
c("está en {} municipios grandes que rinden poco", gp["municipios"])
c("porque {}% de la producción está arriba de la temperatura óptima", v(par_ar))
c("explica solo {}% de lo que cambia el rendimiento de un municipio", v(100 * reg["diagnosticos"]["r2_dentro"], 1))
c("le quedan unos {} pesos, y con ese margen cerrar toda la brecha deja {} millones al año, mientras que la parte del precio internacional que se dejó de recibir vale unos {}",
  v(bc["margen_kg"], 2), v(bc["brecha_neta_mill"]), v(pp["contrafactual_mill"]))
c("vender en grupos de 200 socios o más ({} a 10 años)", g200[1])
c("con {} millones para 10% de los productores", ct("ven", "alto"))
assert P["ale"].costo_total_mill_medio < 1



# ------------------------------------------------------------------ salida
def cierra(documento):
    """Guarda el resultado, imprime las fallas y dice si todas las reglas cuadran."""
    R = pd.DataFrame(REGLAS)
    R.to_csv(SAL / f"{documento}_cotejo.csv", index=False, encoding="utf-8")
    ruido = re.compile(r"\[\d+\]|\$[^$]*\$|(?:Figura|Tabla|etapa|modelo|H)\s?\d+|\b(?:19|20)\d\d\b|CO₂|\bL[123]\b|ERA5")
    sueltos = []
    for (t, s), cub in zip(LINEAS, CUBIERTO):
        if t == "pie":
            continue
        for m in ruido.finditer(s):
            cub[m.start():m.end()] = [True] * (m.end() - m.start())
        for m in re.finditer(r"\d+(?:[.,]\d+)*", s):
            if not all(cub[m.start():m.end()]):
                sueltos.append(f"{t}: …{s[max(0, m.start() - 60):m.end() + 35]}…")
    (SAL / f"{documento}_sin_regla.txt").write_text("\n".join(sueltos), encoding="utf-8")
    for r in R[~R.ok].itertuples():
        print(f"FALLA  {r.esperado}\n       {documento}: {r.mas_parecido[:260]}")
    print(f"{documento}: {R.ok.sum()} de {len(R)} reglas cuadran; {len(sueltos)} números sin regla (outputs/fase6/cotejo/{documento}_sin_regla.txt)")
    return bool(R.ok.all())


bien = cierra("reporte")

# ------------------------------------------------------------------ resumen ejecutivo
abre("resumen")
c("financiar grupos de venta de 200 socios o más ({} millones de pesos para 10% de los productores", ct("ven", "alto"))
c("alerta temprana de malas cosechas ({} millones al año)", ct("ale", "medio", 1))
assert max(B(m) for m in ("asi", "som", "ren")) < 1
c("con {}% del total nacional. En 2003 cosechó {} toneladas de café cereza y en 2025 fueron {}", v(100 * nac["Veracruz"] / nac.sum()), v(se["produccion_2003_t"]),
  v(se["produccion_2025_t"]))
c("pasó de {} a {}", v(se["rendimiento_2003_2025"][0], 2), v(se["rendimiento_2003_2025"][1], 2))
c("{} municipios cafetaleros durante {} años", panel.cvegeo.nunique(), panel.anio.nunique())
c("{} municipios grandes que rinden poco ({} t/ha en promedio) tienen {}% de la brecha", gp["municipios"], v(gp["rend_t_ha"], 2), v(gp["pct_brecha"]))
c("Los de mayor brecha son {}, {}, {}, {} y {}", *(x.replace(" de Carvajal", "") for x in t5[:5]))
c("vale {} millones de pesos al año, pero después de pagar la cosecha y el mantenimiento quedan {}", v(bc["brecha_bruta_mill"]), v(bc["brecha_neta_mill"]))
c("que en 2003-2007 ({}% y no el {}% de 2020-2025), ganaría unos {} millones", v(pp["parte_2003_2007"], 1), v(pp["parte_por_periodo"]["2020-2025"], 1), v(pp["contrafactual_mill"]))
c("{}% del café se produce en municipios más cálidos que el óptimo estimado, {} °C de máxima media (intervalo de confianza, IC, de 95%: {} a {})", v(par_ar), v(ox["optimo"], 1),
  *(v(x, 1) for x in ox["ic95_boot"]))
mm = [x["perdida_anual_mill"] for x in er.values()]
assert len(er) == 4
c("Con 1 °C más se perdería de {}% a {}% de la producción, de {} a {} millones", v(min(pc), 1), v(max(pc), 1), v(min(mm)), v(max(mm)))
c("Cuestan unos {} millones de pesos al año", v(act["2006-2025"]))
c("un AUC de {} (IC 95% de {} a {})", v(L3.auc, 2), v(L3.auc_inf, 2), v(L3.auc_sup, 2))
c("un año malo se repite ya da {}", v(pe.auc, 2))
c("una tasa de {}% real", v(100 * esc["parametros"]["tasa_descuento"]))
c("Venta en grupos de 200 | Financiar | {} municipios donde recupera su costo | {} millones para 10%", vf["municipios"], ct("ven", "alto"))
c("Los {}, primero los 10 de mayor riesgo | {} millones al año", len(muni), ct("ale", "medio", 1))
c("{}, {}, {}, {}, {} y {} | {} pesos por productor, dos años", *(x.split(" de ")[0] for x in af["lista"]), v(P["asi"].costo_unitario_medio))
c("en los {} municipios más cálidos que el óptimo | {} millones por 100 ha", int(ar.sum()), v(par.sombra_costo_medio / 1e4, 1))
c("muy bajo rendimiento | {} millones por 100 ha", v(par.renovacion_costo_medio / 1e4, 1))
c("cotizar una póliza de café | {} pesos por ha y año", v(bc["seguro"]["prima_ha"]))
c("hasta {} millones de pesos, y no por persona", v(ap / 1e6, 1))
c("regresan {} pesos por cada peso; con 200 regresan {}. El equilibrio está en {} socios", v(sen[K["ven"], "grupos de 50", 10], 2), g200[1], math.ceil(E("ven", "socios")))
c("entrega {} pesos al año por productor de café", v(par.ppb_apoyo))
c("un solo año serían {} millones, que alcanzan para organizar a {} productores", v(fo["diez_pct_mill"]), v(fo["diez_pct_productores"]))
c("sierra indígena, donde equivale a {}% de lo que el productor vende", v(fo["apoyo_entre_ingreso_tipologia"][TIPOS[2]]))
c("registró {} pesos por kilo en Veracruz", v(bc["precio_siap_2022_nominal"], 2))
c("en cuatro estados, {} pesos", v(orig.precio_encuesta_oic))
assert max(sen[K[m], "precio de la encuesta OIC", 10] for m in ("ren", "som", "asi")) < 1      # "las medidas 3, 4 y 5 no recuperan su costo"
c("Se paga a partir de {}%", v(E("ale", "debe evitar"), 2))
c("la zona cafetalera mejora de {}% a {}% hacia mediados de siglo", v(gz.loc["Veracruz", m50].min()), v(gz.loc["Veracruz", m50].max()))
c("Las {} referencias", ref_reporte)
bien = cierra("resumen") and bien
sys.exit(0 if bien else 1)
