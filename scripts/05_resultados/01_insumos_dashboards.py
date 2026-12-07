"""
Insumos generales para dashboards y storytelling del café de Veracruz.

Lee lo ya procesado en las Fases 1-4 (no descarga nada) y escribe en
outputs/dashboards/:
  - kpis.json                     cifras de portada
  - serie_estatal.csv             2003-2025: producción, superficie, rendimiento,
                                  precio y valor reales, clima, malas cosechas,
                                  declaratorias y precio internacional
  - clima_historico.csv           1981-2025 en los 99 municipios cafetaleros,
                                  con anomalía contra 1981-2010
  - rankings.csv                  tops y bottoms (formato largo)
  - concentracion_pareto.csv      curva de concentración de la producción
  - resumen_ddr.csv, resumen_tipologias.csv, resumen_franjas_altitud.csv
  - perfil_productor.csv          promedios del Censo Agropecuario 2022
  - escenarios_resumen.csv        +1 °C, +2 °C, -10 % de lluvia y 2027
  - municipios_dashboard.csv/.geojson  una fila por municipio con todo lo anterior
  - mapas/*.png                   coropletas listas para usar

Periodo base de las fotos: 2019-2025 (G8). Universo: 99 municipios cafetaleros
(cafetalero_10). Las series estatales usan todos los municipios que reportan.
"""
import json
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
PROC = RAIZ / "data/processed"
OUT4 = RAIZ / "outputs/fase4"
EDA = RAIZ / "outputs/fase2/eda"
SAL = RAIZ / "outputs/dashboards"
MAPAS = SAL / "mapas"
SAL.mkdir(parents=True, exist_ok=True)
MAPAS.mkdir(exist_ok=True)

BASE = (2019, 2025)


def r(x, n=1):
    return None if pd.isna(x) else round(float(x), n)


# ---------------------------------------------------------------- lecturas
panel = pd.read_csv(PROC / "panel_completo_municipio_anio.csv", dtype={"cvegeo": str})
estatal = pd.read_csv(EDA / "tab_02_series_estatales.csv")
malas = pd.read_csv(EDA / "tab_10_malas_cosechas_por_anio.csv")
mercado = pd.read_csv(PROC / "mercado_anio.csv")
clima = pd.read_csv(PROC / "clima_municipio_anio.csv", dtype={"cvegeo": str})
eventos = pd.read_csv(PROC / "eventos_municipio_anio.csv", dtype={"cvegeo": str})
cons = pd.read_csv(OUT4 / "consultas_municipios.csv", dtype={"cvegeo": str})
corte = pd.read_csv(PROC / "corte_municipio.csv", dtype={"cvegeo": str})
estat = pd.read_csv(PROC / "municipio_estatico.csv", dtype={"cvegeo": str})
esc_mun = pd.read_csv(OUT4 / "escenarios_municipio.csv", dtype={"cvegeo": str})
esc_agr = pd.read_csv(OUT4 / "escenarios_agregados.csv")
proy1 = pd.read_csv(OUT4 / "proyeccion_2027_linea1.csv")
proy2 = pd.read_csv(OUT4 / "proyeccion_2027_linea2.csv")
banda = pd.read_csv(OUT4 / "proyeccion_2027_banda.csv")

caf = set(cons["cvegeo"])  # 99 municipios cafetaleros
n_caf = len(caf)

# ---------------------------------------------------------------- serie estatal
clima_caf = clima[clima["cvegeo"].isin(caf)]
clima_anual = (clima_caf.groupby("anio")[["tmax_media_anual", "tmin_media_anual",
                                          "tmax_max_prim", "ppt_anual", "def_anual"]]
               .mean().reset_index())

ev = eventos[eventos["cvegeo"].isin(caf)].copy()
ev["con_declaratoria"] = (ev[["decl_desastre_n", "decl_emergencia_n"]].fillna(0).sum(axis=1) > 0)
ev["con_ciclon"] = ev["decl_ciclon"].fillna(0) > 0
ev_anual = (ev.groupby("anio").agg(mun_con_declaratoria=("con_declaratoria", "sum"),
                                   mun_con_decl_ciclon=("con_ciclon", "sum"))
            .reset_index())

serie = (estatal
         .merge(clima_anual, on="anio", how="left")
         .merge(malas[["anio", "mala_15"]].rename(columns={"mala_15": "pct_mun_mala_cosecha"}),
                on="anio", how="left")
         .merge(ev_anual, on="anio", how="left")
         .merge(mercado[["anio", "mer_arabica_usd_kg", "mer_arabica_real2025_mxn_t"]],
                on="anio", how="left"))
serie["valor_real_2025_mill"] = serie["valor_real_2025"] / 1e6
serie["prod_indice_2003"] = 100 * serie["produccion_t"] / serie["produccion_t"].iloc[0]
serie = serie.drop(columns=["valor_real_2025"])
serie.round(3).to_csv(SAL / "serie_estatal.csv", index=False)

# ---------------------------------------------------------------- clima histórico
clima_h = clima_anual.copy()
ref = clima_h[clima_h["anio"].between(1981, 2010)].mean()
for v in ["tmax_media_anual", "tmin_media_anual", "tmax_max_prim", "ppt_anual"]:
    clima_h[f"anom_{v}"] = clima_h[v] - ref[v]
clima_h["anom_ppt_pct"] = 100 * clima_h["anom_ppt_anual"] / ref["ppt_anual"]
clima_h.round(3).to_csv(SAL / "clima_historico.csv", index=False)


def pendiente_decada(df, col, desde):
    d = df[df["anio"] >= desde]
    return 10 * np.polyfit(d["anio"], d[col], 1)[0]


# ---------------------------------------------------------------- tabla municipal
p = panel[panel["cvegeo"].isin(caf)]
ini = p[p["anio"].between(2003, 2007)].groupby("cvegeo")["produccion_t"].mean()
fin = p[p["anio"].between(2021, 2025)].groupby("cvegeo")["produccion_t"].mean()
val = (p[p["anio"].between(*BASE)].groupby("cvegeo")["valor_real_2025"].mean() / 1e6)

mun = cons.copy()
mun = mun.merge(ini.rename("prod_t_2003_2007"), on="cvegeo", how="left")
mun = mun.merge(fin.rename("prod_t_2021_2025"), on="cvegeo", how="left")
mun["cambio_prod_pct"] = 100 * (mun["prod_t_2021_2025"] / mun["prod_t_2003_2007"] - 1)
mun = mun.merge(val.rename("valor_mill_2019_2025"), on="cvegeo", how="left")
mun = mun.merge(estat[["cvegeo", "ca22_cafe_up", "iter_pobtot"]], on="cvegeo", how="left")
mun = mun.merge(corte[["cvegeo", "ca22_pct_obtuvo_credito", "ca22_pct_prod_65_mas",
                       "ca22_pct_productoras_mujeres", "ca22_pct_prob_costos",
                       "ca22_pct_prob_mano_obra", "ca22_pct_perd_plaga",
                       "frec_decl_ciclon", "tend_tmax_decada"]], on="cvegeo", how="left")
a1 = esc_mun[(esc_mun["variante"] == "A") & (esc_mun["escenario"] == "+1 °C")]
mun = mun.merge(a1[["cvegeo", "cambio_t", "cambio_mxn"]]
                .rename(columns={"cambio_t": "perdida_t_1c", "cambio_mxn": "perdida_mxn_1c"}),
                on="cvegeo", how="left")
mun["perdida_mill_1c"] = -mun["perdida_mxn_1c"] / 1e6
mun["perdida_t_1c"] = -mun["perdida_t_1c"]
mun["brecha_mill"] = mun["brecha_mxn"] / 1e6
bins = [0, 600, 900, 1200, 1500, 3000]
etq = ["< 600 m", "600-900 m", "900-1,200 m", "1,200-1,500 m", "> 1,500 m"]
mun["franja_altitud"] = pd.cut(mun["geo_alt_cafe_media_m"], bins, labels=etq)

cols_mun = ["cvegeo", "municipio", "nomddr", "nombre_tipologia", "franja_altitud",
            "prod_t_2019_2025", "cosechada_ha_2019_2025", "rend_t_ha_2019_2025",
            "valor_mill_2019_2025", "pct_produccion_estado", "rank_prod", "rank_rend",
            "prod_t_2003_2007", "prod_t_2021_2025", "cambio_prod_pct",
            "geo_alt_cafe_media_m", "tmax_media_anual", "ppt_anual", "tend_tmax_decada",
            "ca22_cafe_up", "ca22_cafe_sup_media_up_ha", "ca22_pct_asistencia_tecnica",
            "ca22_pct_obtuvo_credito", "ca22_pct_fertilizantes", "ca22_pct_prod_indigena",
            "ca22_pct_prod_65_mas", "ca22_pct_productoras_mujeres", "imm2020_im",
            "ca22_pct_prob_intermediarios", "ca22_pct_prob_costos", "ca22_pct_perd_enfermedad",
            "cv_rend", "tasa_mala_15", "frec_decl_ciclon",
            "perdida_t_1c", "perdida_mill_1c", "brecha_t", "brecha_mill"]
mun_out = mun[cols_mun].round(3)
mun_out.to_csv(SAL / "municipios_dashboard.csv", index=False)

# ---------------------------------------------------------------- rankings
filas = []


def ranking(col, titulo, unidad, n=10, asc=False, filtro=None):
    d = mun if filtro is None else mun[filtro]
    d = d.dropna(subset=[col]).sort_values(col, ascending=asc).head(n)
    for i, (_, f) in enumerate(d.iterrows(), 1):
        filas.append({"ranking": titulo, "posicion": i, "municipio": f["municipio"],
                      "ddr": f["nomddr"], "tipologia": f["nombre_tipologia"],
                      "valor": round(f[col], 3), "unidad": unidad})


grandes = mun["cosechada_ha_2019_2025"] >= 100
con_base = mun["prod_t_2003_2007"] >= 500
ranking("prod_t_2019_2025", "Más producción", "t/año")
ranking("prod_t_2019_2025", "Menos producción", "t/año", asc=True)
ranking("rend_t_ha_2019_2025", "Mejor rendimiento (>=100 ha)", "t/ha", filtro=grandes)
ranking("rend_t_ha_2019_2025", "Peor rendimiento (>=100 ha)", "t/ha", asc=True, filtro=grandes)
ranking("valor_mill_2019_2025", "Más valor de la producción", "millones $ 2025/año")
ranking("cambio_prod_pct", "Más crecieron (2003-07 a 2021-25, base >=500 t)", "%", filtro=con_base)
ranking("cambio_prod_pct", "Más cayeron (2003-07 a 2021-25, base >=500 t)", "%", asc=True, filtro=con_base)
ranking("perdida_mill_1c", "Más pérdida con +1 °C (escenario A)", "millones $/año")
ranking("brecha_mill", "Más brecha contra el p75 de su tipología", "millones $/año")
ranking("cv_rend", "Rendimiento más inestable (CV)", "CV")
ranking("ca22_cafe_up", "Más unidades de producción de café (CA2022)", "UP")
rank = pd.DataFrame(filas)
rank.to_csv(SAL / "rankings.csv", index=False)

# ---------------------------------------------------------------- concentración
c = mun.sort_values("prod_t_2019_2025", ascending=False)[["municipio", "prod_t_2019_2025"]].copy()
c["pct"] = 100 * c["prod_t_2019_2025"] / c["prod_t_2019_2025"].sum()
c["pct_acumulado"] = c["pct"].cumsum()
c["n_municipios"] = range(1, len(c) + 1)
c.round(3).to_csv(SAL / "concentracion_pareto.csv", index=False)
hhi = float((c["pct"] ** 2).sum())
n_mitad = int((c["pct_acumulado"] < 50).sum() + 1)
n_80 = int((c["pct_acumulado"] < 80).sum() + 1)


# ---------------------------------------------------------------- resúmenes por grupo
def resumen(grupo):
    g = mun.groupby(grupo, observed=True)
    out = g.agg(municipios=("cvegeo", "count"),
                prod_t=("prod_t_2019_2025", "sum"),
                cosechada_ha=("cosechada_ha_2019_2025", "sum"),
                valor_mill=("valor_mill_2019_2025", "sum"),
                up_cafe=("ca22_cafe_up", "sum"),
                prod_2003_2007=("prod_t_2003_2007", "sum"),
                prod_2021_2025=("prod_t_2021_2025", "sum"),
                perdida_mill_1c=("perdida_mill_1c", "sum"),
                brecha_mill=("brecha_mill", "sum"),
                altitud_media_m=("geo_alt_cafe_media_m", "mean"),
                pct_indigena_media=("ca22_pct_prod_indigena", "mean"),
                pct_asistencia_media=("ca22_pct_asistencia_tecnica", "mean"),
                marginacion_media=("imm2020_im", "mean"),
                parcela_media_ha=("ca22_cafe_sup_media_up_ha", "mean"))
    out["rend_t_ha"] = out["prod_t"] / out["cosechada_ha"]
    out["pct_produccion"] = 100 * out["prod_t"] / out["prod_t"].sum()
    out["cambio_prod_pct"] = 100 * (out["prod_2021_2025"] / out["prod_2003_2007"] - 1)
    return out.reset_index().sort_values("prod_t", ascending=False).round(3)


res_ddr = resumen("nomddr")
res_tip = resumen("nombre_tipologia")
res_alt = resumen("franja_altitud").sort_values("franja_altitud")
res_ddr.to_csv(SAL / "resumen_ddr.csv", index=False)
res_tip.to_csv(SAL / "resumen_tipologias.csv", index=False)
res_alt.to_csv(SAL / "resumen_franjas_altitud.csv", index=False)

# ---------------------------------------------------------------- perfil del productor
peso = mun["ca22_cafe_up"].fillna(0)
perfil_vars = {
    "ca22_cafe_sup_media_up_ha": "Superficie media de café por unidad (ha)",
    "ca22_pct_prod_65_mas": "Productores de 65 años o más (%)",
    "ca22_pct_productoras_mujeres": "Productoras mujeres (%)",
    "ca22_pct_prod_indigena": "Productores indígenas (%)",
    "ca22_pct_asistencia_tecnica": "Recibió asistencia técnica (% de las UP con tecnología)",
    "ca22_pct_obtuvo_credito": "Obtuvo crédito (% de todas las UP)",
    "ca22_pct_fertilizantes": "Usa fertilizantes (%)",
    "ca22_pct_prob_costos": "Costos altos de insumos (% de las UP con problemas)",
    "ca22_pct_prob_intermediarios": "Intermediarios (% de las UP con problemas)",
    "ca22_pct_prob_mano_obra": "Falta de mano de obra (% de las UP con problemas)",
    "ca22_pct_perd_enfermedad": "Pérdidas por enfermedad (% de las UP con pérdidas biológicas)",
    "ca22_pct_perd_plaga": "Pérdidas por plaga (% de las UP con pérdidas biológicas)",
}
perfil = []
for v, nombre in perfil_vars.items():
    ok = mun[v].notna() & (peso > 0)
    perfil.append({"indicador": nombre, "variable": v,
                   "promedio_ponderado_por_up": round(np.average(mun.loc[ok, v], weights=peso[ok]), 2),
                   "mediana_municipal": round(mun[v].median(), 2),
                   "minimo": round(mun[v].min(), 2), "maximo": round(mun[v].max(), 2)})
perfil = pd.DataFrame(perfil)
perfil["nota"] = "CA2022: todas las UP agrícolas del municipio, no solo las de café; promedio ponderado por UP de café"
perfil.to_csv(SAL / "perfil_productor.csv", index=False)

# ---------------------------------------------------------------- escenarios
ver = esc_agr[esc_agr["unidad"] == "Veracruz"]
esc = ver[["variante", "escenario", "cambio_pct", "pct_inf", "pct_sup",
           "cambio_t", "cambio_mxn"]].copy()
esc["cambio_mill"] = esc["cambio_mxn"] / 1e6
esc = esc.drop(columns="cambio_mxn")
p27 = proy1[["variante", "cambio_pct", "pct_inf", "pct_sup", "cambio_t", "cambio_mill_mxn"]].copy()
p27.insert(1, "escenario", "Proyección 2027 (tendencia)")
p27 = p27.rename(columns={"cambio_mill_mxn": "cambio_mill"})
esc = pd.concat([esc, p27], ignore_index=True).round(2)
esc.to_csv(SAL / "escenarios_resumen.csv", index=False)

# ---------------------------------------------------------------- KPIs
s = serie.set_index("anio")
b = s.loc[BASE[0]:BASE[1]]
pico, valle = s["produccion_t"].idxmax(), s["produccion_t"].idxmin()
pre_roya = s.loc[2010:2012, "produccion_t"].mean()
roya = s.loc[2016:2018, "produccion_t"].mean()
a = ver.set_index(["variante", "escenario"])
kpis = {
    "periodo_base": f"{BASE[0]}-{BASE[1]}",
    "municipios_cafetaleros": n_caf,
    "municipios_que_reportan_2025": int(s.loc[2025, "municipios_con_cosecha"]),
    "produccion_2025_t": r(s.loc[2025, "produccion_t"], 0),
    "produccion_media_base_t": r(b["produccion_t"].mean(), 0),
    "cosechada_2025_ha": r(s.loc[2025, "cosechada_ha"], 0),
    "sembrada_2025_ha": r(s.loc[2025, "sembrada_ha"], 0),
    "rendimiento_2025_t_ha": r(s.loc[2025, "rendimiento_t_ha"], 2),
    "rendimiento_medio_base_t_ha": r(b["produccion_t"].sum() / b["cosechada_ha"].sum(), 2),
    "valor_2025_mill_2025": r(s.loc[2025, "valor_real_2025_mill"], 0),
    "valor_medio_base_mill_2025": r(b["valor_real_2025_mill"].mean(), 0),
    "corr_precio_rural_vs_arabica_intl": r(serie[["precio_real_2025_t", "mer_arabica_real2025_mxn_t"]].corr().iloc[0, 1], 2),
    "precio_medio_rural_2025_por_t": r(s.loc[2025, "precio_real_2025_t"], 0),
    "unidades_produccion_cafe_ca2022": int(mun["ca22_cafe_up"].sum()),
    "produccion_por_up_t": r(b["produccion_t"].mean() / mun["ca22_cafe_up"].sum(), 2),
    "anio_pico": int(pico), "produccion_pico_t": r(s.loc[pico, "produccion_t"], 0),
    "anio_minimo": int(valle), "produccion_minima_t": r(s.loc[valle, "produccion_t"], 0),
    "cambio_2003_2025_pct": r(100 * (s.loc[2025, "produccion_t"] / s.loc[2003, "produccion_t"] - 1)),
    "caida_roya_2010_12_a_2016_18_pct": r(100 * (roya / pre_roya - 1)),
    "recuperacion_2016_a_2025_pct": r(100 * (s.loc[2025, "produccion_t"] / s.loc[2016, "produccion_t"] - 1)),
    "rend_2003_2012_t_ha": r(s.loc[2003:2012, "produccion_t"].sum() / s.loc[2003:2012, "cosechada_ha"].sum(), 2),
    "rend_2016_2025_t_ha": r(s.loc[2016:2025, "produccion_t"].sum() / s.loc[2016:2025, "cosechada_ha"].sum(), 2),
    "superficie_cosechada_cambio_2003_2025_pct": r(100 * (s.loc[2025, "cosechada_ha"] / s.loc[2003, "cosechada_ha"] - 1)),
    "top1_municipio": c.iloc[0]["municipio"], "top1_pct": r(c.iloc[0]["pct"]),
    "top10_pct_produccion": r(c.iloc[9]["pct_acumulado"]),
    "municipios_para_50pct": n_mitad, "municipios_para_80pct": n_80,
    "hhi_produccion": r(hhi, 0),
    "tmax_cafetal_1981_2010_c": r(ref["tmax_media_anual"], 2),
    "tmax_cafetal_2016_2025_c": r(clima_h[clima_h["anio"].between(2016, 2025)]["tmax_media_anual"].mean(), 2),
    "tendencia_tmax_c_por_decada_1981_2025": r(pendiente_decada(clima_h, "tmax_media_anual", 1981), 2),
    "tendencia_tmax_max_prim_c_por_decada_2003_2025": r(pendiente_decada(clima_h, "tmax_max_prim", 2003), 2),
    "ppt_media_1981_2010_mm": r(ref["ppt_anual"], 0),
    "anio_mas_caluroso": int(clima_h.loc[clima_h["tmax_media_anual"].idxmax(), "anio"]),
    "pct_mun_mala_cosecha_media_2006_2025": r(malas[malas["anio"] >= 2006]["mala_15"].mean()),
    "escenario_1c_pct_A": r(a.loc[("A", "+1 °C"), "cambio_pct"]),
    "escenario_1c_pct_B": r(ver[(ver["variante"] == "B") & (ver["escenario"] == "+1 °C")]["cambio_pct"].iloc[0]),
    "escenario_1c_perdida_mill_A": r(-a.loc[("A", "+1 °C"), "cambio_mxn"] / 1e6, 0),
    "escenario_2c_pct_A": r(a.loc[("A", "+2 °C"), "cambio_pct"]),
    "proyeccion_2027_t_rango": [r(proy1["prod_2027_desde_2025_t"].min(), 0),
                                r(proy1["prod_2027_desde_2025_t"].max(), 0)],
    "brecha_p75_t": r(mun["brecha_t"].sum(), 0),
    "brecha_p75_mill": r(mun["brecha_mill"].sum(), 0),
}
(SAL / "kpis.json").write_text(json.dumps(kpis, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------------------------------------------------------- mapas
mg = gpd.read_file(RAIZ / "data/raw/inegi_mg/mgem_30_veracruz.geojson")[["cvegeo", "geometry"]]
mg = mg.to_crs(4326)
geo = mg.merge(mun_out, on="cvegeo", how="left")
g_out = geo[geo["municipio"].notna()].copy()
g_out["geometry"] = g_out.geometry.simplify(0.002, preserve_topology=True)
g_out["franja_altitud"] = g_out["franja_altitud"].astype(str)
g_out.to_file(SAL / "municipios_dashboard.geojson", driver="GeoJSON")

plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans"})
TIP_COL = {"Zona alta central": "#2a7f62", "Tierra baja tecnificada": "#e0a030",
           "Sierra indígena de bajo manejo": "#8c4fa8"}


def mapa(col, titulo, archivo, cmap="YlOrBr", etiqueta="", centro=None, categ=None):
    fig, ax = plt.subplots(figsize=(7, 9))
    mg.plot(ax=ax, color="#eeeeee", edgecolor="white", linewidth=0.3)
    d = geo[geo[col].notna()]
    if categ:
        for k, color in categ.items():
            d[d[col] == k].plot(ax=ax, color=color, edgecolor="white", linewidth=0.3)
        from matplotlib.patches import Patch
        ax.legend(handles=[Patch(color=v, label=k) for k, v in categ.items()],
                  loc="lower left", frameon=False)
    else:
        kw = {}
        if centro is not None:
            lim = np.nanpercentile(np.abs(d[col] - centro), 95)
            kw = {"vmin": centro - lim, "vmax": centro + lim}
        d.plot(ax=ax, column=col, cmap=cmap, edgecolor="white", linewidth=0.3, legend=True,
               legend_kwds={"label": etiqueta, "shrink": 0.5}, **kw)
    ax.set_title(titulo, fontsize=13, loc="left")
    ax.set_axis_off()
    ax.text(0, -0.02, "Gris: municipios no cafetaleros. Fuente: SIAP, INEGI, TerraClimate; cálculos propios.",
            transform=ax.transAxes, fontsize=8, color="#555555")
    fig.savefig(MAPAS / archivo, dpi=160, bbox_inches="tight")
    plt.close(fig)


mapa("prod_t_2019_2025", "Producción media de café cereza, 2019-2025", "mapa_01_produccion.png",
     etiqueta="toneladas por año")
mapa("rend_t_ha_2019_2025", "Rendimiento medio, 2019-2025", "mapa_02_rendimiento.png",
     cmap="YlGn", etiqueta="t/ha")
mapa("nombre_tipologia", "Tres tipologías de municipios cafetaleros", "mapa_03_tipologias.png",
     categ=TIP_COL)
mapa("cambio_prod_pct", "Cambio en la producción: 2003-07 contra 2021-25", "mapa_04_cambio_produccion.png",
     cmap="RdBu", etiqueta="%", centro=0)
mapa("perdida_mill_1c", "Pérdida anual estimada con +1 °C (escenario A)", "mapa_05_perdida_1c.png",
     cmap="Reds", etiqueta="millones de pesos por año")
mapa("imm2020_im", "Índice de marginación 2020 (CONAPO)", "mapa_06_marginacion.png",
     cmap="PuRd", etiqueta="índice (más alto, más marginado)")
mapa("geo_alt_cafe_media_m", "Altitud media de la zona cafetalera", "mapa_07_altitud.png",
     cmap="terrain", etiqueta="metros")
mapa("brecha_mill", "Brecha de rendimiento contra el p75 de su tipología", "mapa_08_brecha.png",
     cmap="Purples", etiqueta="millones de pesos por año")

print(json.dumps(kpis, ensure_ascii=False, indent=1))
print("\nDDR\n", res_ddr[["nomddr", "municipios", "prod_t", "pct_produccion", "rend_t_ha", "cambio_prod_pct"]].to_string())
print("\nTipologías\n", res_tip[["nombre_tipologia", "municipios", "prod_t", "pct_produccion", "rend_t_ha",
                                 "cambio_prod_pct", "perdida_mill_1c", "altitud_media_m", "pct_indigena_media"]].to_string())
print("\nAltitud\n", res_alt[["franja_altitud", "municipios", "prod_t", "pct_produccion", "rend_t_ha", "cambio_prod_pct"]].to_string())
print("\nPerfil\n", perfil.to_string())
print("\nEscenarios\n", esc.to_string())
for t in rank["ranking"].unique():
    d = rank[rank["ranking"] == t].head(5)
    print(f"\n{t}: " + "; ".join(f"{m} ({v})" for m, v in zip(d["municipio"], d["valor"])))
