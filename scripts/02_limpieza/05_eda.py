"""Análisis exploratorio del panel (Fase 2, paso 6).

Lee el panel completo y escribe en outputs/fase2/eda/ las figuras (fig_*.png), las
tablas (tab_*.csv) y eda_resumen.json, que alimentan docs/fases/FASE_2_EDA_Limpieza.md.
No modifica ningún dato: es solo lectura.

Universo: los 99 municipios cafetaleros (cosecha en al menos 10 años de 2003-2025),
salvo donde se dice otra cosa. Rendimiento estatal o municipal de varios años =
producción total / superficie cosechada total (no el promedio de rendimientos).

Contenido:
 1. Cuadre de totales contra el Observatorio del Café UV (PRD 8.3)
 2. Series estatales de producción, superficie, rendimiento y precio real
 3. Distribución del rendimiento y atípicos dentro de cada municipio
 4. Ranking municipal (P1 y P2) y mapas
 5. Faltantes por bloque y huecos del SIAP
 6. Tendencias del clima 1981-2025 en la zona cafetalera (pendiente con IC 95 %)
 7. Correlación del rendimiento con el clima dentro de cada municipio (vista previa de P4)
 8. Correlaciones entre predictores de corte transversal (vista previa de multicolinealidad)
 9. Mercado: precio internacional y precio medio rural en índice 2003 = 100
10. Malas cosechas (definición del PRD) y declaratorias por ciclón
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from _comun import PROCESSED, RAW, SALIDA  # noqa: E402

EDA = SALIDA / "eda"
EDA.mkdir(parents=True, exist_ok=True)
RES: dict = {}

# Paleta de referencia (skill dataviz), modo claro
TXT, TXT2, GRID, SURF, NEUTRO = "#191919", "#666666", "#e6e6e6", "#ffffff", "#d9d9d9"
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
SEQ = LinearSegmentedColormap.from_list("azul", ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])
DIV = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f39a9a", "#c42f30"])
plt.rcParams.update({
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": NEUTRO, "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
    "text.color": TXT, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.dpi": 160, "savefig.bbox": "tight",
    "legend.frameon": False, "lines.linewidth": 2,
})


def guardar(fig, nombre: str, fuente: str) -> None:
    fig.text(0.0, -0.02, f"Fuente: {fuente}. Script: scripts/02_limpieza/05_eda.py", fontsize=7.5, color=TXT2,
             ha="left", va="top", transform=fig.transFigure)
    fig.savefig(EDA / f"{nombre}.png")
    plt.close(fig)


def miles(ax, eje="y"):
    f = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}")
    (ax.yaxis if eje == "y" else ax.xaxis).set_major_formatter(f)


def tendencia(x, y) -> dict:
    """Pendiente MCO con IC 95 %."""
    m = np.isfinite(x) & np.isfinite(y)
    r = stats.linregress(x[m], y[m])
    t = stats.t.ppf(0.975, m.sum() - 2)
    return {"pendiente": r.slope, "ic95": [r.slope - t * r.stderr, r.slope + t * r.stderr], "p": r.pvalue, "n": int(m.sum())}


def wilson(k: int, n: int) -> list[float]:
    if n == 0:
        return [np.nan, np.nan]
    z, p = 1.96, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


# ------------------------------------------------------------------ datos
P = pd.read_csv(PROCESSED / "panel_completo_municipio_anio.csv", dtype={"cvegeo": str})
D = pd.read_csv(PROCESSED / "diccionario_panel_completo.csv")
CAF = P[P.cafetalero_10 == 1].copy()
N_CAF = CAF.cvegeo.nunique()
F_SIAP = "SIAP, cierre agrícola municipal 2003-2025"


def cuadre() -> None:
    """1. Suma municipal del SIAP contra el renglón Total de OBSERVACAFE (UV), 2003-2021."""
    o = pd.read_csv(RAW / "observatorio_uv/ver_mun_produccion_cereza_2003_2021_verificacion.csv",
                    sep=";", encoding="latin-1", skiprows=2, dtype=str)
    tot = o[o.iloc[:, 0].str.strip().str.lower() == "total"].iloc[0, 1:20]
    obs = pd.Series({int(k): float(v.replace(",", ".")) for k, v in tot.items()})
    siap = P.groupby("anio").produccion_t.sum()
    t = pd.DataFrame({"siap_suma_municipal_t": siap.loc[obs.index], "observatorio_total_t": obs})
    t["dif_pct"] = 100 * (t.siap_suma_municipal_t / t.observatorio_total_t - 1)
    t.index.name = "anio"
    t.round(3).to_csv(EDA / "tab_01_cuadre_totales.csv")
    RES["cuadre"] = {"anios": [int(t.index.min()), int(t.index.max())],
                     "max_abs_dif_pct": round(float(t.dif_pct.abs().max()), 4),
                     "dentro_de_0_5pct": bool((t.dif_pct.abs() < 0.5).all())}


def series_estatales() -> None:
    """2. Totales estatales por año (todos los municipios con café)."""
    g = P.groupby("anio")
    s = pd.DataFrame({
        "municipios_con_cosecha": g.apply(lambda x: int((x.cosechada_ha > 0).sum())),
        "sembrada_ha": g.sembrada_ha.sum(), "cosechada_ha": g.cosechada_ha.sum(),
        "produccion_t": g.produccion_t.sum(), "valor_real_2025": g.valor_real_2025.sum()})
    s["rendimiento_t_ha"] = s.produccion_t / s.cosechada_ha
    s["precio_real_2025_t"] = s.valor_real_2025 / s.produccion_t
    s.round(3).to_csv(EDA / "tab_02_series_estatales.csv")
    a = s.index.to_numpy(dtype=float)
    pico = int(s.produccion_t.idxmax())
    RES["series_estatales"] = {
        "produccion_2003_t": round(float(s.produccion_t.loc[2003])), "produccion_2025_t": round(float(s.produccion_t.loc[2025])),
        "produccion_max": [pico, round(float(s.produccion_t.max()))],
        "produccion_min": [int(s.produccion_t.idxmin()), round(float(s.produccion_t.min()))],
        "cambio_produccion_2003_2025_pct": round(float(100 * (s.produccion_t.loc[2025] / s.produccion_t.loc[2003] - 1)), 1),
        "cosechada_2003_2025_ha": [round(float(s.cosechada_ha.loc[2003])), round(float(s.cosechada_ha.loc[2025]))],
        "rendimiento_2003_2025": [round(float(s.rendimiento_t_ha.loc[2003]), 2), round(float(s.rendimiento_t_ha.loc[2025]), 2)],
        "rendimiento_min": [int(s.rendimiento_t_ha.idxmin()), round(float(s.rendimiento_t_ha.min()), 2)],
        "tendencia_rendimiento_t_ha_anio": {k: (np.round(v, 4).tolist() if isinstance(v, list) else round(float(v), 4))
                                           for k, v in tendencia(a, s.rendimiento_t_ha.to_numpy()).items()},
        "precio_real_2003_2025": [round(float(s.precio_real_2025_t.loc[2003])), round(float(s.precio_real_2025_t.loc[2025]))],
    }
    fig, ax = plt.subplots(2, 2, figsize=(10, 6.4))
    for a_, col, tit, uni in [(ax[0, 0], "produccion_t", "Producción de café cereza", "toneladas"),
                              (ax[0, 1], "cosechada_ha", "Superficie cosechada", "hectáreas"),
                              (ax[1, 0], "rendimiento_t_ha", "Rendimiento (producción / superficie cosechada)", "t/ha"),
                              (ax[1, 1], "precio_real_2025_t", "Precio medio rural, pesos de 2025", "pesos por tonelada")]:
        a_.plot(s.index, s[col], color=AZUL, marker="o", markersize=3.5)
        a_.set_title(tit)
        a_.set_ylabel(uni)
        a_.set_ylim(0, s[col].max() * 1.12)
        if col != "rendimiento_t_ha":
            miles(a_)
    fig.suptitle("Veracruz, 2003-2025: la producción cayó 46 % entre 2014 y 2016 y solo se recuperó en parte", x=0.0, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    guardar(fig, "fig_01_series_estatales", F_SIAP)


def distribucion_y_atipicos() -> None:
    """3. Distribución del rendimiento municipal y atípicos dentro de cada municipio."""
    r = CAF.loc[CAF.rendimiento_t_ha > 0, ["cvegeo", "municipio", "anio", "rendimiento_t_ha", "cosechada_ha"]].copy()
    r["log_rend"] = np.log(r.rendimiento_t_ha)
    # z robusto dentro del municipio: (x - mediana) / (1.4826 * MAD)
    g = r.groupby("cvegeo").log_rend
    med = g.transform("median")
    mad = g.transform(lambda s: 1.4826 * np.median(np.abs(s - s.median())))
    r["z_robusto"] = (r.log_rend - med) / mad.replace(0, np.nan)
    at = r[r.z_robusto.abs() > 3.5].sort_values("z_robusto")
    at.round(3).to_csv(EDA / "tab_03_atipicos_rendimiento.csv", index=False)
    RES["rendimiento"] = {
        "n_municipio_anio": int(len(r)),
        "media": round(float(r.rendimiento_t_ha.mean()), 3), "mediana": round(float(r.rendimiento_t_ha.median()), 3),
        "min": round(float(r.rendimiento_t_ha.min()), 3), "max": round(float(r.rendimiento_t_ha.max()), 3),
        "asimetria": round(float(stats.skew(r.rendimiento_t_ha)), 2),
        "asimetria_log": round(float(stats.skew(r.log_rend)), 2),
        "atipicos_z_robusto_3_5": int(len(at)),
        "atipicos_bajos": int((at.z_robusto < 0).sum()), "atipicos_altos": int((at.z_robusto > 0).sum()),
    }
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    ax[0].hist(r.rendimiento_t_ha, bins=40, color=AZUL, edgecolor=SURF, linewidth=0.6)
    ax[0].set_title("Rendimiento")
    ax[0].set_xlabel("t/ha")
    ax[0].set_ylabel("municipio-año")
    ax[1].hist(r.log_rend, bins=40, color=AZUL, edgecolor=SURF, linewidth=0.6)
    ax[1].set_title("Logaritmo del rendimiento")
    ax[1].set_xlabel("ln(t/ha)")
    for a_, s in zip(ax, (r.rendimiento_t_ha, r.log_rend)):
        a_.text(0.98, 0.95, f"asimetría {stats.skew(s):.2f}", transform=a_.transAxes, ha="right", va="top", color=TXT2)
    fig.suptitle(f"El rendimiento tiene cola a la derecha; en logaritmo queda casi simétrico ({len(r):,} municipio-año)",
                 x=0.0, ha="left", fontsize=11, fontweight="bold")
    fig.tight_layout()
    guardar(fig, "fig_02_distribucion_rendimiento", F_SIAP + "; 99 municipios cafetaleros")


def ranking_y_mapas() -> pd.DataFrame:
    """4. P1 y P2: cuánto produce y qué tan bien produce cada municipio."""
    filas = []
    for (cv, mun), g in CAF.groupby(["cvegeo", "municipio"]):
        c = g[g.cosechada_ha > 0]
        rend = c.rendimiento_t_ha
        tr = tendencia(c.anio.to_numpy(float), rend.to_numpy()) if len(c) >= 5 else {"pendiente": np.nan}
        filas.append({"cvegeo": cv, "municipio": mun, "anios_con_cosecha": len(c),
                      "produccion_media_t": c.produccion_t.mean(), "cosechada_media_ha": c.cosechada_ha.mean(),
                      "rendimiento_periodo_t_ha": c.produccion_t.sum() / c.cosechada_ha.sum(),
                      "cv_rendimiento_pct": 100 * rend.std() / rend.mean(),
                      "tendencia_rend_t_ha_decada": 10 * tr["pendiente"],
                      "pct_produccion_estatal": 100 * c.produccion_t.sum() / P.produccion_t.sum(),
                      "alt_cafe_media_m": g.geo_alt_cafe_media_m.iloc[0], "imm2020_im": g.imm2020_im.iloc[0]})
    k = pd.DataFrame(filas).sort_values("produccion_media_t", ascending=False)
    k["rank_produccion"] = np.arange(1, len(k) + 1)
    k["rank_rendimiento"] = k.rendimiento_periodo_t_ha.rank(ascending=False, method="min").astype(int)
    k.round(3).to_csv(EDA / "tab_04_ranking_municipal.csv", index=False)
    top10 = k.head(10)
    RES["ranking"] = {
        "top10_pct_produccion": round(float(top10.pct_produccion_estatal.sum()), 1),
        "top5_produccion": top10.municipio.head(5).tolist(),
        "top5_rendimiento": k.sort_values("rendimiento_periodo_t_ha", ascending=False).municipio.head(5).tolist(),
        "bottom5_rendimiento": k.sort_values("rendimiento_periodo_t_ha").municipio.head(5).tolist(),
        "spearman_tamano_vs_rendimiento": round(float(stats.spearmanr(k.cosechada_media_ha, k.rendimiento_periodo_t_ha)[0]), 3),
        "spearman_altitud_vs_rendimiento": round(float(k[["alt_cafe_media_m", "rendimiento_periodo_t_ha"]]
                                                       .corr("spearman").iloc[0, 1]), 3),
        "municipios_tendencia_rend_negativa": int((k.tendencia_rend_t_ha_decada < 0).sum()),
    }
    # Dispersión tamaño vs rendimiento
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.scatter(k.cosechada_media_ha, k.rendimiento_periodo_t_ha, s=36, color=AZUL, edgecolor=SURF, linewidth=1.5, zorder=3)
    ax.set_xscale("log")
    ax.set_xlabel("superficie cosechada media (ha, escala logarítmica)")
    ax.set_ylabel("rendimiento 2003-2025 (t/ha)")
    marcar = pd.concat([k.head(5), k.nlargest(3, "rendimiento_periodo_t_ha"), k.nsmallest(3, "rendimiento_periodo_t_ha")]).drop_duplicates("cvegeo")
    # Posición a mano de las etiquetas que se encimaban (D7, Fase 6)
    pos = {"Atzalan": (6, 10, "left"), "Huatusco": (14, 1, "left"), "Ixhuatlán del Café": (6, -11, "left"),
           "Tezonapa": (0, 8, "center"), "Ixhuatlancillo": (0, 8, "center"), "Mariano Escobedo": (8, -3, "left"),
           "San Juan Evangelista": (12, -15, "right"), "Acayucan": (8, -3, "left")}
    for _, f in marcar.iterrows():
        dx, dy, ha = pos.get(f.municipio, (5, 3, "left"))
        ax.annotate(f.municipio, (f.cosechada_media_ha, f.rendimiento_periodo_t_ha), xytext=(dx, dy),
                    textcoords="offset points", fontsize=8, color=TXT, ha=ha)
    ax.set_title(f"Producir mucho no es producir bien (Spearman {RES['ranking']['spearman_tamano_vs_rendimiento']:+.2f})")
    guardar(fig, "fig_03_tamano_vs_rendimiento", F_SIAP + "; 99 municipios cafetaleros")
    # Mapas
    mg = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson")[["cvegeo", "geometry"]].merge(k, on="cvegeo", how="left")
    fig, ax = plt.subplots(1, 2, figsize=(11, 6.2))
    for a_, col, tit in [(ax[0], "pct_produccion_estatal", "Participación en la producción estatal (%)"),
                         (ax[1], "rendimiento_periodo_t_ha", "Rendimiento 2003-2025 (t/ha)")]:
        mg[mg[col].isna()].plot(ax=a_, color="#efefef", edgecolor=SURF, linewidth=0.3)
        mg[mg[col].notna()].plot(ax=a_, column=col, cmap=SEQ, edgecolor=SURF, linewidth=0.3, legend=True,
                                 legend_kwds={"shrink": 0.5, "orientation": "horizontal", "pad": 0.02})
        a_.set_title(tit, loc="center")
        a_.set_axis_off()
    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.03, wspace=0.02)
    fig.suptitle("Dónde está el café y dónde rinde más (gris: no cafetalero)", x=0.02, ha="left", fontsize=12, fontweight="bold")
    guardar(fig, "fig_04_mapas_produccion_rendimiento", F_SIAP + "; límites municipales INEGI")
    return k


def faltantes() -> None:
    """5. Faltantes por bloque (cafetaleros) y huecos del SIAP."""
    f = pd.read_csv(SALIDA / "uniones_faltantes_por_columna.csv")
    b = f.groupby("bloque").agg(columnas=("variable", "size"), pct_faltante_medio=("pct_faltante_cafetaleros", "mean"),
                                columnas_con_mas_de_20pct=("pct_faltante_cafetaleros", lambda s: int((s > 20).sum())))
    b = b.sort_values("pct_faltante_medio")
    b.round(2).to_csv(EDA / "tab_05_faltantes_por_bloque.csv")
    altas = f[f.pct_faltante_cafetaleros > 20].sort_values("pct_faltante_cafetaleros", ascending=False)
    altas.to_csv(EDA / "tab_05b_columnas_mas_20pct_faltante.csv", index=False)
    huecos = CAF[CAF.reporta_siap == 0]
    RES["faltantes"] = {"por_bloque_pct": b.pct_faltante_medio.round(2).to_dict(),
                        "columnas_mas_20pct": int(len(altas)),
                        "siap_huecos_cafetaleros": int(len(huecos)), "siap_municipios_con_hueco": int(huecos.cvegeo.nunique()),
                        "siap_huecos_por_anio": huecos.anio.value_counts().sort_index().to_dict()}
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.4]})
    ax[0].barh(b.index, b.pct_faltante_medio, color=AZUL, height=0.6)
    for i, v in enumerate(b.pct_faltante_medio):
        ax[0].text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=8, color=TXT)
    ax[0].set_title("Faltante medio por bloque, cafetaleros")
    ax[0].set_xlabel("% de municipio-año")
    ax[0].grid(axis="y", visible=False)
    con = CAF[CAF.cvegeo.isin(huecos.cvegeo)].pivot_table(index="municipio", columns="anio", values="reporta_siap")
    con = con.loc[con.sum(axis=1).sort_values().index]
    ax[1].imshow(con.to_numpy(), aspect="auto", cmap=LinearSegmentedColormap.from_list("h", [NARANJA, "#cce3fd"]),
                 interpolation="nearest")
    ax[1].set_yticks(range(len(con)), con.index, fontsize=7)
    ax[1].set_xticks(range(0, len(con.columns), 2), con.columns[::2], fontsize=7, rotation=90)
    ax[1].grid(False)
    ax[1].set_title(f"Años sin reporte del SIAP (naranja), {len(con)} municipios")
    fig.tight_layout()
    guardar(fig, "fig_05_faltantes", "panel_completo_municipio_anio.csv")


def clima_tendencias() -> None:
    """6. Clima anual 1981-2025 promediado en los municipios cafetaleros (TerraClimate)."""
    m = pd.read_csv(PROCESSED / "clima_tc_municipio_mes.csv", dtype={"cvegeo": str})
    m = m[m.cvegeo.isin(CAF.cvegeo.unique())]
    a = m.groupby(["cvegeo", "anio"]).agg(tmax=("tmax", "mean"), tmin=("tmin", "mean"), ppt=("ppt", "sum"),
                                          deficit=("def", "sum")).groupby("anio").mean()
    a.round(3).to_csv(EDA / "tab_06_clima_anual_cafetaleros.csv")
    x = a.index.to_numpy(float)
    tend = {}
    for c in a.columns:
        t = tendencia(x, a[c].to_numpy())
        tend[c] = {"por_decada": round(10 * t["pendiente"], 3), "ic95": [round(10 * v, 3) for v in t["ic95"]],
                   "p": round(float(t["p"]), 4)}
    # Cambio de normales: 1981-2010 vs 2011-2025
    n1, n2 = a.loc[1981:2010].mean(), a.loc[2011:2025].mean()
    RES["clima"] = {"tendencias_1981_2025": tend, "media_1981_2010": n1.round(2).to_dict(), "media_2011_2025": n2.round(2).to_dict()}
    fig, ax = plt.subplots(2, 2, figsize=(10, 6.4))
    for a_, c, tit, uni in [(ax[0, 0], "tmax", "Temperatura máxima media", "°C"),
                            (ax[0, 1], "tmin", "Temperatura mínima media", "°C"),
                            (ax[1, 0], "ppt", "Precipitación anual", "mm"),
                            (ax[1, 1], "deficit", "Déficit hídrico anual (PET - ET real)", "mm")]:
        a_.plot(a.index, a[c], color=AZUL, marker="o", markersize=3)
        t = stats.linregress(x, a[c])
        a_.plot(x, t.intercept + t.slope * x, color=NARANJA, linewidth=1.5, linestyle="--")
        lo, hi = tend[c]["ic95"]
        a_.set_title(f"{tit}: {tend[c]['por_decada']:+.2f} {uni}/década (IC 95 % {lo:+.2f} a {hi:+.2f})", fontsize=9.5)
        a_.set_ylabel(uni)
        if c in ("ppt", "deficit"):
            miles(a_)
    fig.suptitle("Clima de la zona cafetalera, 1981-2025 (promedio de 99 municipios; línea naranja: tendencia lineal)",
                 x=0.0, ha="left", fontsize=11, fontweight="bold")
    fig.tight_layout()
    guardar(fig, "fig_06_clima_tendencias", "TerraClimate (Abatzoglou et al.), clima_tc_municipio_mes.csv")


def clima_vs_rendimiento() -> None:
    """7. Correlación del ln(rendimiento) con el clima, quitando efectos fijos de municipio y año."""
    tc = [v for v in D.loc[D.bloque == "clima", "variable"] if not v.startswith(("smn_", "exp_smn_"))]
    cols = tc + [f"ant_{v}" for v in tc]
    d = CAF[CAF.rendimiento_t_ha > 0][["cvegeo", "anio", "rendimiento_t_ha"] + cols].copy()
    d["y"] = np.log(d.rendimiento_t_ha)
    filas = []
    for v in cols:
        s = d[["cvegeo", "anio", "y", v]].dropna()
        # doble demeaning (aproxima efectos fijos de municipio y año en un panel casi balanceado)
        dm = s[["y", v]] - s.groupby("cvegeo")[["y", v]].transform("mean") - s.groupby("anio")[["y", v]].transform("mean") \
            + s[["y", v]].mean()
        r, p = stats.pearsonr(dm.y, dm[v])
        rm = s.groupby("cvegeo")[["y", v]].transform(lambda z: z - z.mean())
        filas.append({"variable": v, "rezago": "t-1" if v.startswith("ant_") else "t", "n": len(s),
                      "r_dentro_municipio": stats.pearsonr(rm.y, rm[v])[0], "r_efectos_fijos_mun_anio": r, "p": p})
    t = pd.DataFrame(filas).sort_values("r_efectos_fijos_mun_anio", key=np.abs, ascending=False)
    t.round(4).to_csv(EDA / "tab_07_clima_vs_rendimiento.csv", index=False)
    RES["clima_vs_rendimiento"] = {
        "top8": t.head(8)[["variable", "r_efectos_fijos_mun_anio"]].round(3).values.tolist(),
        "max_abs_r": round(float(t.r_efectos_fijos_mun_anio.abs().max()), 3),
        "variables_p_menor_0_01": int((t.p < 0.01).sum()), "variables": int(len(t))}
    top = t.head(16).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    col = [AZUL if r < 0 else NARANJA for r in top.r_efectos_fijos_mun_anio]
    ax.barh(top.variable, top.r_efectos_fijos_mun_anio, color=col, height=0.6)
    ax.axvline(0, color=TXT2, linewidth=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("correlación de Pearson con ln(rendimiento), sin efectos de municipio ni de año")
    ax.set_title("Las 16 variables de clima más asociadas al rendimiento (ant_ = año anterior)")
    ax.text(0.99, 0.02, "azul: negativa · naranja: positiva", transform=ax.transAxes, ha="right", fontsize=8, color=TXT2)
    guardar(fig, "fig_07_clima_vs_rendimiento", "SIAP y TerraClimate; 99 municipios cafetaleros")


def predictores_transversales(k: pd.DataFrame) -> None:
    """8. Correlaciones entre predictores de corte transversal (un renglón por municipio)."""
    cand = ["ca22_cafe_sup_media_up_ha", "ca22_sup_media_up_ha", "ca22_pct_asistencia_tecnica", "ca22_pct_obtuvo_credito",
            "ca22_pct_obtuvo_seguro", "ca22_pct_apoyo_gob", "ca22_pct_fertilizantes", "ca22_pct_abonos", "ca22_pct_podas",
            "ca22_pct_perd_clima", "ca22_pct_perd_enfermedad", "ca22_pct_prod_65_80", "ca22_pct_prod_sin_estudios",
            "ca22_pct_prod_indigena", "ca22_pct_productoras_mujeres", "ca22_pct_prob_intermediarios",
            "imm2020_im", "iter_pct_hli", "iter_pct_pob_rural", "iter_graproes",
            "geo_alt_cafe_media_m", "iter_alt_pond_pob_m", "geo_alt_media_mun_m"]
    est = CAF.drop_duplicates("cvegeo").set_index("cvegeo")[cand]
    clim = CAF.groupby("cvegeo")[["ppt_anual", "tmax_media_anual", "tmin_media_anual", "def_anual", "pdsi_media_anual"]].mean()
    x = est.join(clim).join(k.set_index("cvegeo")[["rendimiento_periodo_t_ha"]])
    c = x.corr("spearman")
    c.round(3).to_csv(EDA / "tab_08_correlaciones_transversales.csv")
    # todos los pares |r| > 0.9 entre predictores numéricos del panel (corte transversal)
    num = CAF.drop_duplicates("cvegeo").select_dtypes("number")
    num = num.loc[:, [v for v in num.columns if v.startswith(("ca22_", "imm2020_", "iter_", "geo_"))]]
    num = num.loc[:, num.std() > 0]
    cc = num.corr("spearman").abs()
    pares = (cc.where(np.triu(np.ones(cc.shape, bool), 1)).stack().rename("abs_spearman").reset_index()
             .query("abs_spearman > 0.9").sort_values("abs_spearman", ascending=False))
    pares.round(3).to_csv(EDA / "tab_08b_pares_muy_correlacionados.csv", index=False)
    RES["transversal"] = {"variables_candidatas": len(x.columns) - 1,
                          "pares_abs_spearman_mayor_0_9": int(len(pares)), "variables_revisadas": int(num.shape[1]),
                          "corr_con_rendimiento_top": c["rendimiento_periodo_t_ha"].drop("rendimiento_periodo_t_ha")
                          .sort_values(key=np.abs, ascending=False).head(8).round(3).to_dict()}
    fig, ax = plt.subplots(figsize=(10, 9))
    im = ax.imshow(c.to_numpy(), cmap=DIV, vmin=-1, vmax=1)
    ax.set_xticks(range(len(c)), c.columns, rotation=90, fontsize=7)
    ax.set_yticks(range(len(c)), c.index, fontsize=7)
    ax.grid(False)
    fig.colorbar(im, ax=ax, shrink=0.6, label="Spearman")
    ax.set_title("Correlaciones entre predictores municipales y el rendimiento del periodo (99 municipios)")
    guardar(fig, "fig_08_correlaciones_transversales", "Censo Agropecuario 2022, ITER 2020, CONAPO 2020, TerraClimate, SIAP")


def mercado() -> None:
    """9. Precios reales en índice 2003 = 100 (cereza local vs café verde internacional)."""
    m = pd.read_csv(PROCESSED / "mercado_anio.csv").set_index("anio").loc[2003:2025]
    g = P.groupby("anio")
    rural = (g.valor_real_2025.sum() / g.produccion_t.sum()).loc[2003:2025]
    s = pd.DataFrame({"arabica_internacional": m.mer_arabica_real2025_mxn_t, "robusta_internacional": m.mer_robusta_real2025_mxn_t,
                      "medio_rural_veracruz": rural})
    idx = 100 * s / s.loc[2003]
    out = s.join(idx.add_suffix("_indice_2003"))
    out["razon_rural_entre_arabica"] = s.medio_rural_veracruz / s.arabica_internacional
    out.round(3).to_csv(EDA / "tab_09_precios_reales.csv")
    RES["mercado"] = {"corr_rural_arabica": round(float(s.medio_rural_veracruz.corr(s.arabica_internacional)), 3),
                      "corr_rural_arabica_cambios": round(float(s.medio_rural_veracruz.pct_change().corr(s.arabica_internacional.pct_change())), 3),
                      "indice_2025": idx.loc[2025].round(1).to_dict(),
                      "razon_rural_arabica_2003_2025": [round(float(out.razon_rural_entre_arabica.loc[2003]), 3),
                                                        round(float(out.razon_rural_entre_arabica.loc[2025]), 3)]}
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for c, color, nombre in [("arabica_internacional", AZUL, "Arábica internacional"), ("robusta_internacional", AQUA, "Robusta internacional"),
                             ("medio_rural_veracruz", NARANJA, "Precio medio rural, Veracruz")]:
        ax.plot(idx.index, idx[c], color=color, label=nombre)
        ax.annotate(nombre, (idx.index[-1], idx[c].iloc[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=TXT)
    ax.axhline(100, color=TXT2, linewidth=0.8)
    ax.set_ylabel("índice, 2003 = 100 (pesos de 2025)")
    ax.legend(loc="upper left")
    ax.set_xlim(2003, 2029)
    ax.set_title("El precio al productor sigue al precio internacional (cereza vs café verde, en índice)")
    guardar(fig, "fig_09_precios", "Banco Mundial (Pink Sheet), Banxico FIX, INEGI INPC, SIAP; ciclo cafetalero oct-sep")


def malas_cosechas() -> None:
    """10. Mala cosecha (PRD etapa 5): rendimiento al menos u % debajo del promedio de los 5 años previos."""
    d = CAF.sort_values(["cvegeo", "anio"]).copy()
    d["rend"] = d.rendimiento_t_ha.where(d.rendimiento_t_ha > 0)
    d["base5"] = d.groupby("cvegeo").rend.transform(lambda s: s.shift(1).rolling(5, min_periods=3).mean())
    filas = []
    for u in (10, 15, 20):
        d[f"mala_{u}"] = np.where(d.rend.notna() & d.base5.notna(), (d.rend < (1 - u / 100) * d.base5).astype(float), np.nan)
    por_anio = d.groupby("anio")[["mala_10", "mala_15", "mala_20"]].mean().mul(100)
    por_anio["con_dato"] = d.groupby("anio").mala_15.count()
    por_anio["cafetaleros_decl_ciclon"] = d.groupby("anio").decl_ciclon.sum(min_count=1)
    por_anio["cafetaleros_decl_desastre"] = d.groupby("anio").decl_desastre_n.apply(lambda s: (s > 0).sum() if s.notna().any() else np.nan)
    por_anio.round(2).to_csv(EDA / "tab_10_malas_cosechas_por_anio.csv")
    # Tasa de mala cosecha (15 %) según declaratoria de ciclón en el mismo año calendario o en el anterior
    d["decl_ciclon_ant"] = d.groupby("cvegeo").decl_ciclon.shift(1)
    for ev in ("decl_ciclon", "decl_ciclon_ant"):
        for val in (0, 1):
            s = d[(d[ev] == val) & d.mala_15.notna()].mala_15
            filas.append({"evento": ev, "valor": val, "n": len(s), "tasa_mala_15": s.mean(),
                          "ic95": wilson(int(s.sum()), len(s))})
    t = pd.DataFrame(filas)
    t.assign(ic95_inf=t.ic95.map(lambda v: round(float(v[0]), 3)), ic95_sup=t.ic95.map(lambda v: round(float(v[1]), 3))
             ).drop(columns="ic95").round(4).to_csv(EDA / "tab_10b_mala_cosecha_vs_ciclon.csv", index=False)
    RES["malas_cosechas"] = {
        "tasa_global_pct": {u: round(float(100 * d[f"mala_{u}"].mean()), 1) for u in (10, 15, 20)},
        "anios_peores_15": por_anio.mala_15.nlargest(4).round(1).to_dict(),
        "vs_ciclon": t.assign(tasa_mala_15=t.tasa_mala_15.round(3), ic95=t.ic95.map(lambda v: [round(x, 3) for x in v])).to_dict("records")}
    fig, ax = plt.subplots(2, 1, figsize=(10, 5.8), sharex=True)
    ax[0].bar(por_anio.index, por_anio.mala_15, color=AZUL, width=0.7)
    ax[0].set_ylabel("% de cafetaleros")
    ax[0].set_title("Años de mala cosecha: rendimiento al menos 15 % debajo del promedio de los 5 años previos")
    ax[0].grid(axis="x", visible=False)
    ax[1].bar(por_anio.index, por_anio.cafetaleros_decl_ciclon, color=NARANJA, width=0.7)
    ax[1].set_ylabel("municipios")
    ax[1].set_title("Cafetaleros con declaratoria por ciclón tropical (2025 sin dato)")
    ax[1].grid(axis="x", visible=False)
    fig.tight_layout()
    guardar(fig, "fig_10_malas_cosechas_ciclones", F_SIAP + "; CENAPRED, Sistema de Consulta de Declaratorias")


def descriptivos() -> None:
    """Tabla de descriptivos de las variables principales (cafetaleros, municipio-año)."""
    vs = ["sembrada_ha", "cosechada_ha", "produccion_t", "rendimiento_t_ha", "precio_real_2025_t", "pct_siniestrada",
          "ppt_anual", "tmax_media_anual", "tmin_media_anual", "def_anual", "pdsi_media_anual", "ppt_fmam", "tmax_max_fmam",
          "exp_smn_dias_tmax30_anual", "decl_desastre_n", "decl_emergencia_n", "decl_ciclon", "imm_vig_im",
          "mer_arabica_real2025_mxn_t"]
    x = CAF[vs]
    t = pd.DataFrame({"n": x.count(), "pct_faltante": 100 * x.isna().mean(), "media": x.mean(), "de": x.std(),
                      "min": x.min(), "p25": x.quantile(0.25), "mediana": x.median(), "p75": x.quantile(0.75),
                      "max": x.max(), "asimetria": x.skew()})
    t.index.name = "variable"
    t.round(3).to_csv(EDA / "tab_00_descriptivos.csv")


def main() -> None:
    RES["universo"] = {"renglones_panel": int(len(P)), "columnas_panel": int(P.shape[1]), "cafetaleros_10": N_CAF,
                       "municipio_anio_cafetaleros": int(len(CAF))}
    cuadre()
    descriptivos()
    series_estatales()
    distribucion_y_atipicos()
    k = ranking_y_mapas()
    faltantes()
    clima_tendencias()
    clima_vs_rendimiento()
    predictores_transversales(k)
    mercado()
    malas_cosechas()
    (EDA / "eda_resumen.json").write_text(json.dumps(RES, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(RES, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
