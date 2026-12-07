"""
Fase 4, extra G15 (parte 1): FAO GAEZ v4 y escenarios UNAM (ICAyCC, AR6-CORDEX).

A. GAEZ. Aptitud (sxHr, 0-10,000) y rendimiento alcanzable (yxHr) del café de
   secano con insumos altos, ponderados por las hectáreas de café de MapSPAM 2020
   dentro de cada municipio (misma malla de 5'). Se compara con:
   - el rendimiento observado (SIAP, 2019-2025), convertido de cereza a café verde
     con el factor 57.5 kg de oro por 245 kg de cereza (supuesto, ver CEREZA_A_VERDE);
   - el óptimo de temperatura estimado en 08_optimos.R (Tmax media anual 22.7 °C);
   - la brecha contra el p75 de la tipología (07_consultas_factores.R).
   Y el cambio futuro de aptitud y rendimiento alcanzable (2020s y 2050s, RCP 4.5 y 8.5).

B. UNAM. Cambio mensual de Tmax respecto a 1981-2010 en tres horizontes
   (2021-2040, 2041-2060, 2081-2100), ponderado por el café de MapSPAM en la malla
   de 30". Se traduce a la variable del modelo (Tmax más alta de los meses de marzo
   a junio, como tmax_max_prim) usando la climatología mensual de TerraClimate
   1981-2010 del municipio. Con eso se fecha el +1 °C y el +2 °C sobre la base
   2019-2025 y se calcula la pérdida esperada por horizonte con las elasticidades
   de los escenarios A y B de 06_escenarios.R.

Salidas en outputs/fase4/: g15_gaez_*, g15_unam_*, g15_resumen.json y figuras
fig_17 y fig_18.
"""
import json
import re
import zipfile
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely.geometry import box

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data/raw"
PROC = RAIZ / "data/processed"
OUT = RAIZ / "outputs/fase4"
FIG = OUT / "figuras"
BBOX = (-98.7, 17.1, -93.6, 22.5)          # O, S, E, N (mismo recuadro que UNAM)
CRS_AREA = "EPSG:6372"                       # cónica conforme de Lambert de México (INEGI)
CEREZA_A_VERDE = 57.5 / 245                  # 1 quintal de café oro (57.5 kg) por 245 kg de cereza
MESES_PRIM = [3, 4, 5, 6]                    # meses que tocan la primavera del calendario
HORIZONTES = {"c": ("2021-2040", 2030.5), "m": ("2041-2060", 2050.5), "l": ("2081-2100", 2090.5)}
NOM_H = {"c": "cercano", "m": "medio", "l": "lejano"}
REF_MEDIO = 1995.5                           # punto medio de 1981-2010
BASE_MEDIO = 2022.0                          # punto medio de la base 2019-2025 (G8)
RES = {}

# ---------------------------------------------------------------- insumos
mg = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson").to_crs(4326)[["cvegeo", "geometry"]]
cons = pd.read_csv(OUT / "consultas_municipios.csv", dtype={"cvegeo": str})
caf = cons["cvegeo"].tolist()
mg = mg[mg["cvegeo"].isin(caf)].reset_index(drop=True)
mg["id"] = np.arange(1, len(mg) + 1)
opt = json.loads((OUT / "optimos_resumen.json").read_text(encoding="utf-8"))
TMAX_OPT = opt["corte"]["tmax_media_anual"]["optimo"]
esc = pd.read_csv(OUT / "escenarios_agregados.csv")
ver = esc[esc["unidad"] == "Veracruz"]
BETA = {v: np.log(1 + ver[(ver.variante == v) & (ver.escenario == "+1 °C")]["cambio_pct"].iloc[0] / 100)
        for v in ("A", "B")}
VALOR_BASE = ver["valor_base_mxn"].iloc[0]


def wmean(x, w):
    ok = np.isfinite(x) & np.isfinite(w) & (w > 0)
    return np.average(x[ok], weights=w[ok]) if ok.any() else np.nan


# ---------------------------------------------------------------- MapSPAM en la malla de 5'
def mapspam_ventana():
    z = RAW / "geo/mapspam/spam2020V2r2_global_physical_area.geotiff.zip"
    with zipfile.ZipFile(z) as f:
        nombres = f.namelist()
    total, tr = None, None
    for c in ("COFF", "RCOF"):
        n = [x for x in nombres if re.search(rf"_{c}_A\.tif$", x, re.I)][0]
        with rasterio.open(f"zip://{z.as_posix()}!{n}") as r:
            win = from_bounds(*BBOX, transform=r.transform).round_offsets().round_lengths()
            v = r.read(1, window=win).astype("float64")
            tr = r.window_transform(win)
        v[(v < 0) | ~np.isfinite(v)] = 0
        total = v if total is None else total + v
    return total, tr


cafe5, tr5 = mapspam_ventana()
ny, nx = cafe5.shape
RES["mapspam_ha_ventana"] = round(float(cafe5.sum()), 0)

# Fracción de cada celda de 5' dentro de cada municipio (por área)
ii, jj = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
ii, jj = ii.ravel(), jj.ravel()
x0, y0, d = tr5.c, tr5.f, tr5.a
celdas = gpd.GeoDataFrame({"i": ii, "j": jj},
                          geometry=[box(x0 + j * d, y0 - (i + 1) * d, x0 + (j + 1) * d, y0 - i * d)
                                    for i, j in zip(ii, jj)], crs=4326)
celdas = celdas[celdas.intersects(mg.union_all())]
celdas["area_celda"] = celdas.to_crs(CRS_AREA).area
inter = gpd.overlay(celdas.to_crs(CRS_AREA), mg[["cvegeo", "geometry"]].to_crs(CRS_AREA),
                    how="intersection", keep_geom_type=True)
inter["frac"] = inter.area / inter["area_celda"]
inter["cafe_ha"] = cafe5[inter["i"], inter["j"]] * inter["frac"]
inter["area_km2"] = inter.area / 1e6
sin_cafe = sorted(set(caf) - set(inter.loc[inter.cafe_ha > 0, "cvegeo"]))
RES["municipios_sin_cafe_mapspam"] = sin_cafe     # se ponderan por área


def peso_municipal(g):
    return g["cafe_ha"].values if g["cafe_ha"].sum() > 0 else g["area_km2"].values


# ---------------------------------------------------------------- A. GAEZ
GAEZ = {
    "si_hist": "CRUTS32_Hist_8110H_sxHr_cof.tif", "y_hist": "CRUTS32_Hist_8110H_yxHr_cof.tif",
    "clase_hist": "CRUTS32_Hist_8110H_siHr_cof.tif",
    "si_45_2020": "ENSEMBLE_rcp4p5_2020sH_sxHr_cof.tif", "y_45_2020": "ENSEMBLE_rcp4p5_2020sH_yxHr_cof.tif",
    "si_85_2020": "ENSEMBLE_rcp8p5_2020sH_sxHr_cof.tif", "y_85_2020": "ENSEMBLE_rcp8p5_2020sH_yxHr_cof.tif",
    "si_45_2050": "ENSEMBLE_rcp4p5_2050sH_sxHr_cof.tif", "si_85_2050": "ENSEMBLE_rcp8p5_2050sH_sxHr_cof.tif",
    # G18: sin fertilización por CO2 (aísla el efecto del clima)
    **{f"{v}0_{r}_{p}": f"ENSEMBLE_rcp{r[0]}p{r[1]}_{p}sH_{'sx' if v == 'si' else 'yx'}Hr0_cof.tif"
       for v in ("si", "y") for r in ("45", "85") for p in ("2020", "2050")},
}
capas = {}
for k, f in GAEZ.items():
    with rasterio.open(RAW / "gaez" / f) as r:
        assert abs(r.transform.a - d) < 1e-9
        win = from_bounds(*BBOX, transform=r.transform).round_offsets().round_lengths()
        assert abs(r.window_transform(win).c - tr5.c) < 1e-6 and abs(r.window_transform(win).f - tr5.f) < 1e-6, "mallas distintas"
        v = r.read(1, window=win).astype("float64")
        v[v < 0] = np.nan
        capas[k] = v

filas = []
for cve, g in inter.groupby("cvegeo"):
    w = peso_municipal(g)
    f = {"cvegeo": cve, "cafe_mapspam_ha": g["cafe_ha"].sum()}
    for k, v in capas.items():
        if k == "clase_hist":
            continue
        f[k] = wmean(v[g["i"], g["j"]], w)
    # Parte del café en celdas de aptitud alta (SI >= 5,500: clases buena a muy alta)
    si = capas["si_hist"][g["i"], g["j"]]
    f["pct_cafe_aptitud_buena"] = 100 * w[si >= 5500].sum() / w.sum()
    f["pct_cafe_no_apto"] = 100 * w[(si <= 0) | np.isnan(si)].sum() / w.sum()
    filas.append(f)
gz = pd.DataFrame(filas).merge(
    cons[["cvegeo", "municipio", "nombre_tipologia", "prod_t_2019_2025", "cosechada_ha_2019_2025",
          "rend_t_ha_2019_2025", "tmax_media_anual", "tmin_media_anual", "geo_alt_cafe_media_m",
          "brecha_t", "rend_p75_tipologia"]], on="cvegeo")
gz["tmedia_anual"] = (gz["tmax_media_anual"] + gz["tmin_media_anual"]) / 2
gz["rend_verde_kg_ha"] = 1000 * gz["rend_t_ha_2019_2025"] * CEREZA_A_VERDE
gz["pct_del_alcanzable"] = 100 * gz["rend_verde_kg_ha"] / gz["y_hist"]
for rcp in ("45", "85"):
    gz[f"cambio_si_{rcp}_2020_pct"] = 100 * (gz[f"si_{rcp}_2020"] / gz["si_hist"] - 1)
    gz[f"cambio_y_{rcp}_2020_pct"] = 100 * (gz[f"y_{rcp}_2020"] / gz["y_hist"] - 1)
    gz[f"cambio_si_{rcp}_2050_pct"] = 100 * (gz[f"si_{rcp}_2050"] / gz["si_hist"] - 1)
    for p in ("2020", "2050"):
        gz[f"cambio_si0_{rcp}_{p}_pct"] = 100 * (gz[f"si0_{rcp}_{p}"] / gz["si_hist"] - 1)
        gz[f"cambio_y0_{rcp}_{p}_pct"] = 100 * (gz[f"y0_{rcp}_{p}"] / gz["y_hist"] - 1)
gz["arriba_optimo"] = gz["tmax_media_anual"] > TMAX_OPT
gz.round(3).to_csv(OUT / "g15_gaez_municipio.csv", index=False)

# Agregados (ponderados por producción 2019-2025 y por hectáreas cosechadas)
def agregados(d, nombre):
    wp, wa = d["prod_t_2019_2025"].values, d["cosechada_ha_2019_2025"].values
    f = {"grupo": nombre, "municipios": len(d),
         "aptitud_hist": wmean(d["si_hist"].values, wa),
         "alcanzable_hist_kg_ha": wmean(d["y_hist"].values, wa),
         "observado_verde_kg_ha": 1000 * CEREZA_A_VERDE * d["prod_t_2019_2025"].sum() / d["cosechada_ha_2019_2025"].sum()}
    f["pct_del_alcanzable"] = 100 * f["observado_verde_kg_ha"] / f["alcanzable_hist_kg_ha"]
    f["pct_cafe_aptitud_buena"] = wmean(d["pct_cafe_aptitud_buena"].values, wa)
    for c in [c for c in d.columns if c.startswith("cambio_")]:
        f[c] = wmean(d[c].values, wp)
    return f


agr = pd.DataFrame([agregados(gz, "Veracruz")]
                   + [agregados(g, t) for t, g in gz.groupby("nombre_tipologia")]
                   + [agregados(g, "Arriba del óptimo" if k else "Abajo del óptimo")
                      for k, g in gz.groupby("arriba_optimo")])
agr.round(2).to_csv(OUT / "g15_gaez_resumen.csv", index=False)

# Contrastes
sp = lambda a, b: round(float(gz[[a, b]].corr("spearman").iloc[0, 1]), 3)  # noqa: E731
# Vértice de la aptitud GAEZ contra la temperatura (cuadrática ponderada por superficie)
def vertice(x, y, w):
    ok = np.isfinite(x) & np.isfinite(y)
    b = np.polyfit(x[ok], y[ok], 2, w=np.sqrt(w[ok]))
    return (-b[1] / (2 * b[0])) if b[0] < 0 else None, b


v_tmax, b_tmax = vertice(gz["tmax_media_anual"].values, gz["si_hist"].values, gz["cosechada_ha_2019_2025"].values)
v_tmed, _ = vertice(gz["tmedia_anual"].values, gz["si_hist"].values, gz["cosechada_ha_2019_2025"].values)
RES["gaez"] = {
    "factor_cereza_a_verde": round(CEREZA_A_VERDE, 4),
    "veracruz": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in agr.iloc[0].items()},
    "spearman": {
        "aptitud_vs_rendimiento_observado": sp("si_hist", "rend_t_ha_2019_2025"),
        "alcanzable_vs_rendimiento_observado": sp("y_hist", "rend_t_ha_2019_2025"),
        "aptitud_vs_tmax_media": sp("si_hist", "tmax_media_anual"),
        "aptitud_vs_altitud": sp("si_hist", "geo_alt_cafe_media_m"),
        "pct_del_alcanzable_vs_brecha_t_ha": round(float(gz.assign(b=gz.brecha_t / gz.cosechada_ha_2019_2025)[["pct_del_alcanzable", "b"]].corr("spearman").iloc[0, 1]), 3),
    },
    "vertice_aptitud_tmax_media_c": None if v_tmax is None else round(float(v_tmax), 2),
    "vertice_aptitud_tmedia_c": None if v_tmed is None else round(float(v_tmed), 2),
    "optimo_propio_tmax_media_c": round(TMAX_OPT, 2),
    "aptitud_media_arriba_vs_abajo_optimo": [round(float(agr.loc[agr.grupo == "Arriba del óptimo", "aptitud_hist"].iloc[0]), 0),
                                            round(float(agr.loc[agr.grupo == "Abajo del óptimo", "aptitud_hist"].iloc[0]), 0)],
}

# ---------------------------------------------------------------- B. UNAM
UN = RAW / "clima/unam_uniatmos"
with rasterio.open(UN / "cn_tmax_raster/cn_tmax_raster_mes01.tif") as r:
    tr30, shp30 = r.transform, (r.height, r.width)
ids30 = rasterize(zip(mg.geometry, mg["id"]), out_shape=shp30, transform=tr30, fill=0, dtype="int32")
# Peso de café por píxel de 30": hectáreas de MapSPAM de la celda de 5' que lo contiene / 100 píxeles
yy, xx = np.meshgrid(np.arange(shp30[0]), np.arange(shp30[1]), indexing="ij")
lon = tr30.c + (xx + 0.5) * tr30.a
lat = tr30.f + (yy + 0.5) * tr30.e
i5 = np.clip(((tr5.f - lat) / d).astype(int), 0, ny - 1)
j5 = np.clip(((lon - tr5.c) / d).astype(int), 0, nx - 1)
w30 = cafe5[i5, j5]
mun_con_cafe = np.bincount(ids30.ravel(), weights=w30.ravel(), minlength=len(mg) + 1) > 0
w30 = np.where(mun_con_cafe[ids30], w30, 1.0)          # sin café en MapSPAM: peso por área
w30 = np.where(ids30 > 0, w30, 0.0)


def promedio_municipal(ruta):
    with rasterio.open(ruta) as r:
        v = r.read(1).astype("float64")
        v[(v < -1e30) | (v == r.nodata)] = np.nan
    ok = np.isfinite(v)
    num = np.bincount(ids30[ok], weights=(v * w30)[ok], minlength=len(mg) + 1)
    den = np.bincount(ids30[ok], weights=w30[ok], minlength=len(mg) + 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (num / den)[1:]


filas = []
for rcp in ("4_5", "8_5"):
    for h, (periodo, _) in HORIZONTES.items():
        for m in range(1, 13):
            capa = f"chg_{rcp}_tmax_{NOM_H[h]}_raster"
            filas.append(pd.DataFrame({"cvegeo": mg["cvegeo"], "rcp": rcp.replace("_", "."), "horizonte": h,
                                       "mes": m, "d_tmax": promedio_municipal(UN / capa / f"{capa}_mes{m:02d}.tif")}))
            capa = f"esc_{rcp}_tmaxtmax_{h}_raster"
            filas[-1]["tmaxext_esc"] = promedio_municipal(UN / capa / f"{capa}_mes{m:02d}.tif")
cn_ext = pd.concat([pd.DataFrame({"cvegeo": mg["cvegeo"], "mes": m, "tmaxext_cn": promedio_municipal(
    UN / "cn_tmaxtmax_raster" / f"cn_tmaxtmax_raster_mes{m:02d}.tif")}) for m in range(1, 13)])
un = pd.concat(filas).merge(cn_ext, on=["cvegeo", "mes"])
un["d_tmaxext"] = un["tmaxext_esc"] - un["tmaxext_cn"]

# Climatología mensual 1981-2010 de TerraClimate (misma fuente que el modelo)
tc = pd.read_csv(PROC / "clima_tc_municipio_mes.csv", dtype={"cvegeo": str})
clim = tc[tc["anio"].between(1981, 2010)].groupby(["cvegeo", "mes"])["tmax"].mean().rename("tmax_clim").reset_index()
un = un.merge(clim, on=["cvegeo", "mes"])

# Cambio en la variable del modelo: max(clim + delta) - max(clim) en marzo-junio
prim = un[un["mes"].isin(MESES_PRIM)].copy()
prim["fut"] = prim["tmax_clim"] + prim["d_tmax"]
dv = (prim.groupby(["cvegeo", "rcp", "horizonte"])
      .apply(lambda g: pd.Series({"d_tmax_max_prim": g["fut"].max() - g["tmax_clim"].max(),
                                  "d_tmax_media_prim": g["d_tmax"].mean(),
                                  "d_tmaxext_prim": g["d_tmaxext"].mean()}), include_groups=False)
      .reset_index())
anual = un.groupby(["cvegeo", "rcp", "horizonte"])["d_tmax"].mean().rename("d_tmax_anual").reset_index()
dv = dv.merge(anual, on=["cvegeo", "rcp", "horizonte"])

# Calentamiento observado de 1981-2010 a 2019-2025 en la variable del modelo (TerraClimate)
cl = pd.read_csv(PROC / "clima_municipio_anio.csv", dtype={"cvegeo": str})
obs = (cl[cl["anio"].between(2019, 2025)].groupby("cvegeo")["tmax_max_prim"].mean()
       - cl[cl["anio"].between(1981, 2010)].groupby("cvegeo")["tmax_max_prim"].mean()).rename("obs_2019_2025")
pesos = cons.set_index("cvegeo")[["prod_t_2019_2025", "nombre_tipologia"]]


def trayectoria(deltas):
    """Puntos (año, calentamiento contra 1981-2010) para interpolar."""
    return np.array([REF_MEDIO] + [HORIZONTES[h][1] for h in "cml"]), np.array([0.0] + list(deltas))


def anio_cruce(x, y, objetivo):
    """Primer año en que la trayectoria lineal por tramos alcanza el objetivo (NaN si no llega a 2090)."""
    for k in range(1, len(x)):
        if y[k - 1] < objetivo <= y[k]:
            return x[k - 1] + (objetivo - y[k - 1]) * (x[k] - x[k - 1]) / (y[k] - y[k - 1])
    return np.nan


def fechar(dd, var, nombre):
    d = dd.pivot_table(index="cvegeo", columns=["rcp", "horizonte"], values=var)
    w = pesos.loc[d.index, "prod_t_2019_2025"].values
    out = []
    for rcp in ("4.5", "8.5"):
        deltas = [wmean(d[(rcp, h)].values, w) for h in "cml"]
        x, y = trayectoria(deltas)
        base_proy = np.interp(BASE_MEDIO, x, y)
        base_obs = wmean(obs.loc[d.index].values, w)
        f = {"grupo": nombre, "variable": var, "rcp": rcp,
             **{f"delta_{HORIZONTES[h][0]}": dl for h, dl in zip("cml", deltas)},
             "calentamiento_a_2022_proyectado": base_proy, "calentamiento_2019_2025_observado": base_obs}
        for k in (1, 2):
            f[f"anio_mas{k}c_desde_base_proyectada"] = anio_cruce(x, y, base_proy + k)
            f[f"anio_mas{k}c_desde_base_observada"] = anio_cruce(x, y, base_obs + k)
        for anio in (2030, 2040, 2050):
            inc = np.interp(anio, x, y) - base_proy
            f[f"incremento_{anio}"] = inc
            for v in ("A", "B"):
                f[f"perdida_pct_{anio}_{v}"] = 100 * (np.exp(BETA[v] * inc) - 1)
                f[f"perdida_mill_{anio}_{v}"] = -VALOR_BASE * (np.exp(BETA[v] * inc) - 1) / 1e6
        out.append(f)
    return out


fechas = []
for var in ("d_tmax_max_prim", "d_tmax_media_prim", "d_tmaxext_prim", "d_tmax_anual"):
    fechas += fechar(dv, var, "Veracruz")
for t, g in pesos.groupby("nombre_tipologia"):
    fechas += fechar(dv[dv["cvegeo"].isin(g.index)], "d_tmax_max_prim", t)
fechas = pd.DataFrame(fechas)
fechas.round(3).to_csv(OUT / "g15_unam_fechas_perdidas.csv", index=False)
dv.merge(obs.reset_index(), on="cvegeo").merge(cons[["cvegeo", "municipio", "nombre_tipologia"]], on="cvegeo") \
  .round(3).to_csv(OUT / "g15_unam_calentamiento_municipio.csv", index=False)

prin = fechas[(fechas.grupo == "Veracruz") & (fechas.variable == "d_tmax_max_prim")].set_index("rcp")
RES["unam"] = {
    "referencia": "cambios contra 1981-2010; variable del modelo: Tmax más alta de marzo a junio",
    "beta_por_c": {k: round(float(v), 4) for k, v in BETA.items()},
    **{f"rcp{r}": {c: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v)
                   for c, v in prin.loc[r].items() if c not in ("grupo", "variable", "rcp")} for r in ("4.5", "8.5")},
}

# ---------------------------------------------------------------- figuras
plt.rcParams.update({"font.size": 11})
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2))
colores = {"Zona alta central": "#2a7f62", "Tierra baja tecnificada": "#e0a030",
           "Sierra indígena de bajo manejo": "#8c4fa8"}
for t, g in gz.groupby("nombre_tipologia"):
    ax[0].scatter(g["tmax_media_anual"], g["si_hist"], s=12 + g["prod_t_2019_2025"] / 150,
                  color=colores[t], alpha=0.75, label=t, edgecolor="white", linewidth=0.5)
    ax[1].scatter(g["y_hist"], g["rend_verde_kg_ha"], s=12 + g["prod_t_2019_2025"] / 150,
                  color=colores[t], alpha=0.75, edgecolor="white", linewidth=0.5)
xs = np.linspace(gz["tmax_media_anual"].min(), gz["tmax_media_anual"].max(), 100)
ax[0].plot(xs, np.polyval(b_tmax, xs), color="#444444", lw=1.2, label="Ajuste cuadrático")
ax[0].axvline(TMAX_OPT, color="#c0392b", ls="--", lw=1.2, label=f"Óptimo propio ({TMAX_OPT:.1f} °C)")
ax[0].set_xlabel("Tmax media anual del municipio (°C)")
ax[0].set_ylabel("Índice de aptitud GAEZ (0-10,000)")
ax[0].set_title("Aptitud agroclimática GAEZ contra temperatura", loc="left")
ax[0].legend(fontsize=8, frameon=False, loc="upper left")
lim = [0, max(gz["y_hist"].max(), gz["rend_verde_kg_ha"].max()) * 1.05]
ax[1].plot(lim, [0.25 * v for v in lim], color="#999999", lw=1, ls="--")
ax[1].text(lim[1] * 0.97, lim[1] * 0.26, "25% del alcanzable", ha="right", fontsize=8, color="#666666")
ax[1].set_xlim(lim)
ax[1].set_ylim(0, gz["rend_verde_kg_ha"].max() * 1.15)
ax[1].set_xlabel("Rendimiento alcanzable GAEZ (kg/ha de café verde)")
ax[1].set_ylabel("Rendimiento observado 2019-2025 (kg/ha, equivalente verde)")
ax[1].set_title("Observado contra alcanzable", loc="left")
fig.text(0.01, -0.02, "Tamaño del punto: producción 2019-2025. Conversión: 57.5 kg de café oro por 245 kg de cereza (supuesto). "
         "Fuente: FAO GAEZ v4, SIAP; cálculos propios.", fontsize=8, color="#555555")
fig.tight_layout()
fig.savefig(FIG / "fig_17_gaez_aptitud_rendimiento.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# Tendencia observada 2003-2025 de tmax_max_prim (09_proyeccion_2027.R), para contrastar
TEND = pd.read_csv(OUT / "proyeccion_2027_tendencia_clima.csv").set_index("variable").loc["tmax_max_prim", "pendiente_anual"]
RES["unam"]["tendencia_observada_c_por_anio"] = round(float(TEND), 3)
RES["unam"]["anio_mas1c_si_sigue_tendencia_observada"] = round(BASE_MEDIO + 1 / TEND, 1)
RES["unam"]["anio_mas2c_si_sigue_tendencia_observada"] = round(BASE_MEDIO + 2 / TEND, 1)

fig, ax = plt.subplots(figsize=(9, 5.2))
xx = np.arange(BASE_MEDIO, 2091)
for rcp, color in (("4.5", "#3b7dd8"), ("8.5", "#c0392b")):
    f = prin.loc[rcp]
    x, y = trayectoria([f[f"delta_{HORIZONTES[h][0]}"] for h in "cml"])
    ax.plot(xx, np.interp(xx, x, y) - f["calentamiento_a_2022_proyectado"], color=color, lw=2,
            label=f"RCP {rcp} (escenarios UNAM, AR6-CORDEX)")
    ax.scatter([HORIZONTES[h][1] for h in "cml"], y[1:] - f["calentamiento_a_2022_proyectado"], color=color, zorder=4, s=25)
ax.plot(xx[xx <= 2045], TEND * (xx[xx <= 2045] - BASE_MEDIO), color="#555555", ls=":", lw=2,
        label=f"Si siguiera la tendencia observada 2003-2025 (+{TEND:.2f} °C/año)")
for k in (1, 2):
    ax.axhline(k, color="#999999", ls="--", lw=1)
    ax.text(BASE_MEDIO + 1, k + 0.05, f"+{k} °C", ha="left", fontsize=9, color="#555555")
ax.set_xlim(BASE_MEDIO, 2091)
ax.set_ylim(-0.1, 3.6)
ax.set_xlabel("Año")
ax.set_ylabel("Calentamiento adicional sobre la base 2019-2025 (°C)\nTmax más alta de marzo a junio")
ax.set_title("¿Cuándo llega el +1 °C y el +2 °C a la zona cafetalera?", loc="left")
ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.text(0.01, -0.04, "Promedio ponderado por producción 2019-2025 de los 99 municipios cafetaleros. Puntos: centro de 2021-2040, 2041-2060 y 2081-2100.\n"
         f"Lo observado en 2019-2025 ya está {prin.loc['4.5', 'calentamiento_2019_2025_observado']:.1f} °C sobre 1981-2010; los escenarios esperaban "
         f"{prin.loc['4.5', 'calentamiento_a_2022_proyectado']:.1f}-{prin.loc['8.5', 'calentamiento_a_2022_proyectado']:.1f} °C. "
         "Fuente: ICAyCC-UNAM, TerraClimate; cálculos propios.", fontsize=8, color="#555555")
fig.tight_layout()
fig.savefig(FIG / "fig_18_calendario_calentamiento.png", dpi=160, bbox_inches="tight")
plt.close(fig)

(OUT / "g15_resumen.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
print(json.dumps(RES, ensure_ascii=False, indent=1, default=float))
print(agr.round(2).to_string())
print(fechas[["grupo", "variable", "rcp", "delta_2021-2040", "delta_2041-2060", "delta_2081-2100",
              "calentamiento_a_2022_proyectado", "calentamiento_2019_2025_observado",
              "anio_mas1c_desde_base_proyectada", "anio_mas2c_desde_base_proyectada",
              "anio_mas1c_desde_base_observada", "perdida_mill_2030_A", "perdida_mill_2050_A",
              "perdida_mill_2050_B"]].round(2).to_string())
