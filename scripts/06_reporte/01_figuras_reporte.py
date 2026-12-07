"""
Fase 6. Figuras del reporte técnico, a tamaño de página.

Se dibujan desde las tablas de las Fases 2 a 5 (no se vuelve a ajustar ningún modelo,
salvo la curva del óptimo, que repite el ajuste de 08_optimos.R y se compara con su tabla).
Ancho de 16 cm y letra Arial de 8 a 9 puntos, para insertarlas en Word sin reducirlas.

Escribe outputs/fase6/figuras/rep_*.png

Uso: python scripts/06_reporte/01_figuras_reporte.py   (unos 30 s)
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn.metrics import roc_auc_score, roc_curve  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
F2, F3, F4, F5 = (RAIZ / f"outputs/{c}" for c in ("fase2/eda", "fase3", "fase4", "fase5"))
DASH, PROC = RAIZ / "outputs/dashboards", RAIZ / "data/processed"
SAL = RAIZ / "outputs/fase6/figuras"
SAL.mkdir(parents=True, exist_ok=True)

CM = 1 / 2.54
TINTA, GRIS, REJ = "#1f2328", "#5f6670", "#e3e6ea"
AZUL, NARANJA = "#2a78d6", "#d9622b"
TIP = {"Zona alta central": "#008a5e", "Tierra baja tecnificada": "#d98e00",
       "Sierra indígena de bajo manejo": "#8c4fa8"}
TIP_N = dict(zip((1, 2, 3), TIP))
MARCA = dict(zip(TIP, ("o", "^", "s")))
SEQ = LinearSegmentedColormap.from_list("azul", ["#dbe8f8", "#7fb0ea", "#2a78d6", "#123f7a"])
SEQ_R = LinearSegmentedColormap.from_list("naranja", ["#fbe6da", "#f0a883", "#d9622b", "#7d2f0d"])
plt.rcParams.update({
    "font.family": "Arial", "font.size": 8.5, "axes.titlesize": 9, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "legend.frameon": False, "axes.edgecolor": "#b8bec6", "axes.linewidth": .7,
    "text.color": TINTA, "axes.labelcolor": TINTA, "axes.titlecolor": TINTA, "xtick.color": GRIS,
    "ytick.color": GRIS, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": REJ, "grid.linewidth": .6, "axes.axisbelow": True, "lines.linewidth": 1.6,
    "axes.unicode_minus": True, "savefig.dpi": 300})
miles = FuncFormatter(lambda v, _: f"{v:,.0f}")


def lienzo(filas=1, cols=1, alto=7.0, **k):
    return plt.subplots(filas, cols, figsize=(16 * CM, alto * CM), layout="constrained", **k)


def guarda(fig, nombre):
    fig.savefig(SAL / f"rep_{nombre}.png")
    plt.close(fig)
    print("rep_" + nombre)


def lee(ruta):
    return pd.read_csv(ruta, dtype={"cvegeo": str})


mun = lee(DASH / "municipios_dashboard.csv")

# ------------------------------------------------------------------ 1. series estatales
s = lee(F2 / "tab_02_series_estatales.csv")
fig, ax = lienzo(1, 3, 5.6)
for a, (col, div, tit) in zip(ax, (("produccion_t", 1000, "Producción (miles de t)"),
                                   ("cosechada_ha", 1000, "Superficie (miles de ha)"),
                                   ("rendimiento_t_ha", 1, "Rendimiento (t/ha)"))):
    y = s[col] / div
    a.axvspan(2013, 2017, color="#f4e3da", lw=0, zorder=0)
    a.plot(s.anio, y, color=AZUL)
    for i in (0, int(y.idxmin()) if col != "cosechada_ha" else 0, len(y) - 1):
        a.plot(s.anio[i], y[i], "o", ms=4, color=AZUL, mec="white", mew=.8)
        a.annotate(f"{y[i]:,.0f}" if div > 1 else f"{y[i]:.2f}", (s.anio[i], y[i]), xytext=(0, 6 if i == len(y) - 1 else -12),
                   textcoords="offset points", ha="center", fontsize=8)
    a.set(title=tit, ylim=(0, y.max() * 1.18), xticks=[2005, 2015, 2025], xlim=(2001.5, 2026.8))
ax[0].text(2015, ax[0].get_ylim()[1] * .06, "Roya", ha="center", fontsize=8, color=GRIS)
guarda(fig, "series")

# ------------------------------------------------------------------ 2. mapas
mg = gpd.read_file(RAIZ / "data/raw/inegi_mg/mgem_30_veracruz.geojson")[["cvegeo", "geometry"]].to_crs(6372)
geo = mg.merge(mun, on="cvegeo")


def base(a, tit):
    mg.plot(ax=a, color="#eeeff1", edgecolor="white", lw=.25)
    a.set_title(tit)
    a.set_axis_off()


def mapa(a, col, tit, cmap, etiqueta, **k):
    base(a, tit)
    geo.plot(ax=a, column=col, cmap=cmap, edgecolor="white", lw=.25, **k)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(k.get("vmin", geo[col].min()), k.get("vmax", geo[col].max())))
    cb = a.figure.colorbar(sm, ax=a, orientation="horizontal", shrink=.62, pad=.02, aspect=24,
                           extend="max" if "vmax" in k and geo[col].max() > k["vmax"] else "neither")
    cb.set_label(etiqueta, fontsize=8)
    cb.outline.set_visible(False)
    cb.ax.xaxis.set_major_formatter(miles if geo[col].max() > 100 else FuncFormatter(lambda v, _: f"{v:g}"))


def rotula(a, nombres):
    for n, (dx, dy, ha) in nombres.items():
        p = geo.loc[geo.municipio == n, "geometry"].iloc[0].representative_point()
        a.annotate(n, (p.x, p.y), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=7.5,
                   arrowprops=dict(arrowstyle="-", color=GRIS, lw=.5, shrinkA=0, shrinkB=0))


fig, ax = lienzo(1, 2, 9.6)
mapa(ax[0], "prod_t_2019_2025", "a) Producción media anual", SEQ, "toneladas de cereza")
rotula(ax[0], {"Tezonapa": (8, -34, "center"), "Atzalan": (34, 20, "left"), "Huatusco": (44, 10, "left"),
               "Coatepec": (44, 12, "left"), "Zongolica": (-34, -22, "right")})
mapa(ax[1], "rend_t_ha_2019_2025", "b) Rendimiento medio", SEQ, "t/ha")
rotula(ax[1], {"Catemaco": (14, 24, "center"), "Tenochtitlán": (40, 14, "left"), "Tezonapa": (8, -34, "center"),
               "Texcatepec": (-12, -34, "center")})
guarda(fig, "mapa_produccion_rendimiento")

fig, ax = lienzo(1, 1, 11.5)
base(ax, "")
for t, c in TIP.items():
    geo[geo.nombre_tipologia == t].plot(ax=ax, color=c, edgecolor="white", lw=.3)
n = mun.nombre_tipologia.value_counts()
ax.legend(handles=[Patch(color=c, label=f"{t} ({n[t]})") for t, c in TIP.items()] + [Patch(color="#eeeff1", label="No cafetalero")],
          loc="upper right", bbox_to_anchor=(1.25, .95), fontsize=8.5)
rotula(ax, {"Tezonapa": (8, -34, "center"), "Coatepec": (44, 12, "left"), "Huayacocotla": (-22, 22, "right"),
            "Catemaco": (14, 24, "center"), "Huatusco": (50, 6, "left")})
guarda(fig, "mapa_tipologias")

l2 = lee(F4 / "escenarios_linea2_municipio.csv").drop_duplicates("cvegeo")[["cvegeo", "prob_actual", "perdida_actual_mxn"]]
assert abs(l2.perdida_actual_mxn.sum() / 1e6 - 181) < 1
geo = geo.merge(l2, on="cvegeo")
geo["prob_pct"], geo["perdida_mill"] = 100 * geo.prob_actual, geo.perdida_actual_mxn / 1e6
fig, ax = lienzo(1, 2, 9.6)
mapa(ax[0], "prob_pct", "a) Frecuencia de mala cosecha", SEQ_R, "% de los años 2006-2025")
mapa(ax[1], "perdida_mill", "b) Pérdida esperada por año", SEQ_R, "millones de pesos de 2025")
rotula(ax[0], {"Xalapa": (48, 16, "left"), "Texcatepec": (-12, -34, "center")})
rotula(ax[1], {"Huatusco": (50, -2, "left"), "Coatepec": (44, 10, "left"), "Atzalan": (34, 20, "left"), "Tezonapa": (8, -34, "center")})
guarda(fig, "mapa_riesgo")
print(geo.sort_values("prob_pct", ascending=False)[["municipio", "prob_pct"]].head(6).to_string())

# ------------------------------------------------------------------ 3. clima
c = lee(F2 / "tab_06_clima_anual_cafetaleros.csv")
fig, ax = lienzo(2, 2, 8.6, sharex=True)
for a, (col, tit, u) in zip(ax.flat, (("tmax", "Temperatura máxima media (°C)", "°C"), ("tmin", "Temperatura mínima media (°C)", "°C"),
                                      ("deficit", "Déficit hídrico (mm)", "mm"), ("ppt", "Lluvia anual (mm)", "mm"))):
    r = stats.linregress(c.anio, c[col])
    a.plot(c.anio, c[col], color=AZUL, lw=1.2)
    a.plot(c.anio, r.intercept + r.slope * c.anio, color=NARANJA, lw=1.4, ls="-" if r.pvalue < .05 else (0, (4, 3)))
    txt = f"{10 * r.slope:+.2f} {u} por década" if u == "°C" else f"{10 * r.slope:+.0f} {u} por década"
    a.set_title(tit)
    a.text(.02, .97, txt.replace("-", "−") + ("" if r.pvalue < .05 else f" (p = {r.pvalue:.2f})"), transform=a.transAxes, va="top", fontsize=8)
    a.set_ylim(top=c[col].max() + .22 * np.ptp(c[col]))
    if u == "mm":
        a.yaxis.set_major_formatter(miles)
guarda(fig, "clima")

# ------------------------------------------------------------------ 4. precio
p = lee(F5 / "precios_brecha.csv")
fig, ax = lienzo(1, 2, 6.2)
for col, color, et, dy in (("arabica_internacional_indice_2003", AZUL, "Arábica internacional", -2),
                           ("medio_rural_veracruz_indice_2003", NARANJA, "Medio rural de Veracruz", -14)):
    ax[0].plot(p.anio, p[col], color=color, label=et)
    ax[0].annotate(f"{p[col].iloc[-1]:.0f}", (2025, p[col].iloc[-1]), xytext=(4, 0), textcoords="offset points", va="center")
ax[0].set(title="a) Precios reales, 2003 = 100", ylim=(0, 490), xlim=(2002, 2028), xticks=[2005, 2010, 2015, 2020, 2025])
ax[0].legend(loc="upper left")
ax[1].plot(p.anio, p.parte_productor_pct, color=NARANJA, marker="o", ms=3)
for a0, a1 in ((2003, 2012), (2013, 2019), (2020, 2025)):
    m = p[p.anio.between(a0, a1)].parte_productor_pct.mean()
    ax[1].hlines(m, a0, a1, color=TINTA, lw=1.1, ls=(0, (4, 3)))
    ax[1].text((a0 + a1) / 2, 53, f"{a0}-{a1}\n{m:.1f}%", ha="center", va="bottom", fontsize=8)
ax[1].set(title="b) Parte del precio internacional que\n    recibe el productor (%)", ylim=(0, 62), xticks=[2005, 2010, 2015, 2020, 2025])
guarda(fig, "precios")

# ------------------------------------------------------------------ 5. residuos
r = lee(F3 / "residuos_nivel_log.csv")
fig, ax = lienzo(1, 2, 6.6)
for a, col, tit in zip(ax, ("log", "nivel"), ("a) ln(rendimiento)", "b) Rendimiento en t/ha")):
    z = np.sort((r[col] - r[col].mean()) / r[col].std())
    q = stats.norm.ppf((np.arange(1, len(z) + 1) - .5) / len(z))
    a.plot([-4, 4], [-4, 4], color=GRIS, lw=1)
    a.plot(q, z, "o", ms=2.4, color=AZUL, alpha=.6, mec="none")
    a.set(title=tit, xlabel="Cuantil normal teórico", ylabel="Residuo estandarizado", xlim=(-3.8, 3.8))
    a.text(.04, .95, f"Asimetría {stats.skew(r[col]):.2f}\nCurtosis {stats.kurtosis(r[col]):.1f}".replace("-", "−"), transform=a.transAxes, va="top", fontsize=8)
guarda(fig, "qq_residuos")

# ------------------------------------------------------------------ 6. sedimentación
v = lee(F4 / "pca_factores_autovalores.csv")
K = {"estructural": 3, "social": 2, "clima": 3}
fig, ax = lienzo(1, 3, 5.8)
for a, (b, k) in zip(ax, K.items()):
    d = v[(v.bloque == b) & (v.orden <= 10)]
    a.axhline(1, color="#b8bec6", lw=.9)
    a.plot(d.orden, d.autovalor, color=AZUL, marker="o", ms=3.5, label="Autovalor")
    a.plot(d.orden, d.paralelo_pc_p95, color=NARANJA, ls=(0, (4, 3)), label="Análisis paralelo (p95)")
    a.plot(d.orden[:k], d.autovalor[:k], "o", ms=6.5, color=AZUL, mec="white", mew=.8)
    a.set(title=f"{b.capitalize()}: {k} factores", xlabel="Componente", xticks=[1, 4, 7, 10], ylim=(0, None))
ax[0].set_ylabel("Autovalor")
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=2)
guarda(fig, "sedimentacion")

# ------------------------------------------------------------------ 7. índices de k
i = lee(F4 / "clustering_indices.csv")
i = i[i.metodo == "kmedias"]
fig, ax = lienzo(1, 3, 5.2)
for a, (col, tit) in zip(ax, (("silueta", "Silueta media"), ("calinski_harabasz", "Calinski-Harabasz"), ("jaccard_min", "Jaccard mínimo"))):
    a.plot(i.k, i[col], color=AZUL, marker="o", ms=3.5)
    f = i[i.k == 3].iloc[0]
    a.plot(3, f[col], "o", ms=7.5, color=NARANJA, mec="white", mew=.8)
    a.annotate(f"{f[col]:.1f}" if f[col] > 5 else f"{f[col]:.2f}", (3, f[col]), xytext=(6, 5), textcoords="offset points")
    a.set(title=tit, xlabel="Número de clusters (k)", xticks=range(2, 9))
    a.margins(y=.18)
ax[2].axhline(.75, color=GRIS, lw=.9, ls=(0, (4, 3)))
ax[2].text(8.1, .755, "0.75", ha="right", va="bottom", fontsize=8, color=GRIS)
guarda(fig, "indices_k")

# ------------------------------------------------------------------ 8. perfiles
e = lee(F4 / "clustering_perfiles.csv")
e = e[e.tipo == "factor (z)"]
orden = list(dict.fromkeys(e.nombre))[::-1]
fig, ax = lienzo(1, 1, 8.0)
for y, nom in enumerate(orden):
    d = e[e.nombre == nom]
    ax.hlines(y, d.media.min(), d.media.max(), color="#c9ced6", lw=1.4, zorder=1)
    for _, f in d.iterrows():
        t = TIP_N[f.tipologia]
        ax.plot(f.media, y, MARCA[t], ms=7, color=TIP[t], mec="white", mew=.8)
ax.axvline(0, color=GRIS, lw=.9)
ax.set(yticks=range(len(orden)), yticklabels=orden, xlabel="Puntaje medio del factor (desviaciones estándar)")
ax.tick_params(axis="y", labelcolor=TINTA, labelsize=8.5)
ax.grid(axis="y", visible=False)
fig.legend(handles=[Line2D([], [], color=TIP[t], marker=MARCA[t], ls="", ms=6.5, label=t) for t in TIP], loc="outside upper center", ncol=3)
guarda(fig, "perfiles")

# ------------------------------------------------------------------ 9. discriminante
d = lee(F4 / "discriminante_puntajes.csv")
fig, ax = lienzo(1, 1, 8.4)
for t, g in d.groupby("nombre_tipologia"):
    ax.plot(g.A_LD1, g.A_LD2, MARCA[t], ms=5.5, color=TIP[t], alpha=.85, mec="white", mew=.6, label=t)
mal = d[d.A_lda_loo != d.tipologia]
ax.plot(mal.A_LD1, mal.A_LD2, "o", ms=10, mfc="none", mec=TINTA, mew=.9, label=f"Mal clasificado ({len(mal)})")
ax.set(xlabel="Primera función discriminante (rezago social − / + urbanización)", ylabel="Segunda función (insumos y calor − / + altitud)")
fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=4, columnspacing=1, handletextpad=.3)
guarda(fig, "discriminante")
print("LD mal clasificados:", list(mal.municipio))

# ------------------------------------------------------------------ 10. efecto de la Tmax de primavera
q = lee(F4 / "regresion_sensibilidad.csv")
q = q[q.variable == "tmax_max_prim"].set_index("modelo")
w = lee(F4 / "g15_diario_replica_tmax.csv").set_index("version")
filas = [("Modelo final (Driscoll-Kraay)", q.loc["Driscoll-Kraay (2) [principal]"]), ("Errores agrupados por municipio", q.loc["agrupado por municipio"]),
         ("Con rendimientos imputados", q.loc["con imputados (D1)"]), ("Rendimiento en nivel", q.loc["nivel (t/ha, F1)"]),
         ("Regresión robusta MM", q.loc["robusta MM (D3)"]), ("Sin influyentes (Cook)", q.loc["sin influyentes (Cook > 4/n)"]),
         ("Sin atípicos", q.loc["sin atípicos (D3)"])]
filas = [(n, f.efecto_pct, f.efecto_ic_inf, f.efecto_ic_sup, AZUL) for n, f in filas]
f = w.iloc[2]
assert "Todas las temperaturas" in w.index[2]
filas.append(("Con temperaturas de ERA5-Land", f.efecto_pct_1c, f.ic_inf, f.ic_sup, NARANJA))
fig, ax = lienzo(1, 1, 7.4)
for y, (n, m, lo, hi, col) in enumerate(filas[::-1]):
    ax.hlines(y, lo, hi, color=col, lw=1.8)
    ax.plot(m, y, "o", ms=6, color=col, mec="white", mew=.8)
    ax.text(m, y + .22, f"{m:.1f}%".replace("-", "−"), ha="center", va="bottom", fontsize=8)
ax.axvline(0, color=GRIS, lw=.9)
ax.set(yticks=range(len(filas)), yticklabels=[x[0] for x in filas][::-1], xlabel="Cambio del rendimiento por +1 °C en el mes más caluroso de primavera (%, IC 95%)", ylim=(-.5, len(filas) - .3))
ax.tick_params(axis="y", labelcolor=TINTA, labelsize=8.5)
ax.grid(axis="y", visible=False)
guarda(fig, "efecto_tmax")

# ------------------------------------------------------------------ 11. óptimo de Tmax
M = lee(F4 / "consultas_municipios.csv").merge(lee(PROC / "factores_municipio.csv")[["cvegeo", "est_F1", "est_F2", "est_F3", "soc_F1", "soc_F2"]], on="cvegeo")
op = lee(F4 / "optimos_corte.csv").set_index("variable").loc["tmax_media_anual"]
Z = M[["est_F1", "est_F2", "est_F3", "soc_F1", "soc_F2"]].apply(lambda x: (x - x.mean()) / x.std())
t = M.tmax_media_anual
X = np.column_stack([np.ones(99), t, t**2, Z])
b = np.linalg.lstsq(X, np.log(M.rend_t_ha_2003_2025), rcond=None)[0]
assert abs(-b[1] / (2 * b[2]) - op.optimo) < 1e-3
parcial = np.exp(np.log(M.rend_t_ha_2003_2025) - Z.values @ b[3:])   # rendimiento sin el efecto de los controles
g = np.linspace(t.min(), t.max(), 120)
fig, ax = lienzo(1, 1, 7.6)
ax.axvspan(op.ic_inf, op.ic_sup, color="#f4e3da", lw=0, zorder=0)
for n in TIP:
    k = M.cvegeo.map(mun.set_index("cvegeo").nombre_tipologia) == n
    ax.plot(t[k], parcial[k], MARCA[n], ms=5, color=TIP[n], alpha=.8, mec="white", mew=.6, label=n)
ax.plot(g, np.exp(b[0] + b[1] * g + b[2] * g**2), color=TINTA, lw=1.8)
ax.axvline(op.optimo, color=NARANJA, lw=1.3, ls=(0, (4, 3)))
ax.text(op.optimo + .12, ax.get_ylim()[1] * .985, f"Óptimo: {op.optimo:.1f} °C\n(IC 95% de {op.ic_inf:.1f} a {op.ic_sup:.1f})", va="top", fontsize=8)
ax.set(xlabel="Temperatura máxima media anual del municipio (°C)", ylabel="Rendimiento 2003-2025 ajustado (t/ha)")
fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=3)
guarda(fig, "optimo_tmax")

# ------------------------------------------------------------------ 12. factores del rendimiento
h = lee(F4 / "consultas_factores_rendimiento.csv").sort_values("efecto_pct")
fig, ax = lienzo(1, 1, 7.0)
for y, (_, f) in enumerate(h.iterrows()):
    col = AZUL if f.p_holm < .05 else "#9aa3ae"
    ax.hlines(y, f.efecto_inf, f.efecto_sup, color=col, lw=1.8)
    ax.plot(f.efecto_pct, y, "o", ms=6, color=col, mec="white", mew=.8)
    ax.text(19.3, y, f"{f.efecto_pct:+.1f}%".replace("-", "−"), ha="right", va="center", fontsize=8)
ax.axvline(0, color=GRIS, lw=.9)
ax.set(yticks=range(len(h)), yticklabels=h.nombre, ylim=(-.6, len(h) - .4), xlim=(-8.5, 19.5), xlabel="Cambio del rendimiento por una desviación estándar del factor (%, IC 95%)")
ax.tick_params(axis="y", labelcolor=TINTA, labelsize=8.5)
ax.grid(axis="y", visible=False)
ax.legend(handles=[Line2D([], [], color=AZUL, marker="o", label="Significativo (Holm)"), Line2D([], [], color="#9aa3ae", marker="o", label="No significativo")], loc="lower right", bbox_to_anchor=(.88, 0))
guarda(fig, "factores_rendimiento")

# ------------------------------------------------------------------ 13. ROC y calibración
L = lee(F4 / "logistica_predicciones.csv")
met = lee(F4 / "logistica_metricas.csv")
fig, ax = lienzo(1, 2, 7.8)
ax[0].plot([0, 1], [0, 1], color="#b8bec6", lw=1)
for mod, col, ls, n in (("L3 alerta solo dinámica", AZUL, "-", "L3, solo dinámica"), ("L1 explicativo", GRIS, (0, (1, 1)), "L1, explicativo"),
                        ("L2 alerta temprana", NARANJA, (0, (4, 2)), "L2, con clima")):
    x = L[(L.modelo == mod) & (L.muestra == "prueba")]
    fp, tp, _ = roc_curve(x.mala_15, x.prob)
    auc = roc_auc_score(x.mala_15, x.prob)
    assert abs(auc - met[(met.modelo == mod) & met.muestra.str.startswith("prueba")].auc.iloc[0]) < 1e-4
    ax[0].plot(fp, tp, color=col, ls=ls, label=f"{n}: {auc:.2f}")
ax[0].set(title="a) Curva ROC, prueba 2019-2025", xlabel="Falsas alarmas (1 − especificidad)", ylabel="Malas cosechas detectadas (sensibilidad)", aspect="equal")
ax[0].legend(loc="lower right", title="AUC", title_fontsize=8)
for mod, muestra, col, mk, n in (("L3 alerta solo dinámica", "entrenamiento", "#9aa3ae", "s", "Entrenamiento, 2006-2018"),
                                 ("L3 alerta solo dinámica", "prueba", AZUL, "o", "Prueba, 2019-2025"),):
    x = L[(L.modelo == mod) & (L.muestra == muestra)].copy()
    x["g"] = pd.qcut(x.prob, 10, duplicates="drop")
    z = x.groupby("g", observed=True).agg(p=("prob", "mean"), o=("mala_15", "mean"))
    ax[1].plot(z.p, z.o, color=col, marker=mk, ms=4.5, label=n)
ax[1].plot([0, 1], [0, 1], color="#b8bec6", lw=1)
ax[1].set(title="b) Calibración de L3 por deciles", xlabel="Probabilidad predicha", ylabel="Frecuencia observada", xlim=(0, 1), ylim=(0, 1), aspect="equal")
ax[1].legend(loc="upper left")
guarda(fig, "roc_calibracion")

# ------------------------------------------------------------------ 14. escenarios por fuente
E = lee(F4 / "escenarios_era5_agregados.csv")
E = E[E.unidad == "Veracruz"]
esc = ["+1 °C", "+2 °C", "−10% de lluvia", "+1 °C y −10% de lluvia", "+2 °C y −10% de lluvia"]
E["escenario"] = E.escenario.str.replace("-10", "−10").str.replace(" %", "%")
disp = list(dict.fromkeys(E.escenario))
print(disp)
fig, ax = lienzo(1, 1, 9.4)
combos = [("TerraClimate", "A", AZUL, "o", "A, TerraClimate"), ("TerraClimate", "B", AZUL, "s", "B, TerraClimate"),
          ("ERA5-Land", "A", NARANJA, "o", "A, ERA5-Land"), ("ERA5-Land", "B", NARANJA, "s", "B, ERA5-Land")]
for y, s_ in enumerate(disp[::-1]):
    for j, (fu, va, col, mk, _) in enumerate(combos):
        f = E[(E.escenario == s_) & (E.fuente == fu) & (E.variante == va)].iloc[0]
        yy = y + .27 - .18 * j
        ax.hlines(yy, f.pct_inf, f.pct_sup, color=col, lw=1.5, alpha=.9)
        ax.plot(f.cambio_pct, yy, mk, ms=5.5, color=col if mk == "o" else "white", mec=col, mew=1.3)
        ax.text(26.5, yy, f"{f.cambio_pct:+.1f}%".replace("-", "−"), ha="right", va="center", fontsize=7.5)
ax.axvline(0, color=GRIS, lw=.9)
ax.set(yticks=range(len(disp)), yticklabels=disp[::-1], xlabel="Cambio en la producción de Veracruz (%, IC 95%)", xlim=(-56, 27))
ax.tick_params(axis="y", labelcolor=TINTA, labelsize=8.5)
ax.grid(axis="y", visible=False)
fig.legend(handles=[Line2D([], [], color=c_, marker=m_, mfc=c_ if m_ == "o" else "white", mec=c_, ms=5.5, label=n_) for _, _, c_, m_, n_ in combos], loc="outside upper center", ncol=4)
guarda(fig, "escenarios")

# ------------------------------------------------------------------ 15. calendario
u = lee(F4 / "g15_unam_fechas_perdidas.csv")
u = u[(u.grupo == "Veracruz") & (u.variable == "d_tmax_max_prim")].set_index("rcp")
tend = lee(F4 / "proyeccion_2027_tendencia_clima.csv").set_index("variable").loc["tmax_max_prim", "pendiente_anual"]
xx = np.arange(2022, 2091)
fig, ax = lienzo(1, 1, 7.4)
for rcp, col in ((8.5, NARANJA), (4.5, AZUL)):
    f = u.loc[rcp]
    y = np.interp(xx, [1995.5, 2030.5, 2050.5, 2090.5], [0, f["delta_2021-2040"], f["delta_2041-2060"], f["delta_2081-2100"]]) - f.calentamiento_a_2022_proyectado
    ax.plot(xx, y, color=col)
    ax.annotate(f"RCP {rcp}", (2090, y[-1]), xytext=(4, 0), textcoords="offset points", va="center")
    for k in (1, 2):
        a0 = f[f"anio_mas{k}c_desde_base_proyectada"]
        if rcp == 8.5:
            ax.plot(a0, k, "o", ms=5.5, color=col, mec="white", mew=.8)
            ax.annotate(f"{a0:.0f}" if a0 % 1 < .5 else f"{np.round(a0):.0f}", (a0, k), xytext=(4, -10), textcoords="offset points")
z = xx[xx <= 2044]
ax.plot(z, tend * (z - 2022), color=TINTA, ls=(0, (2, 1.5)))
ax.annotate(f"Tendencia 2003-2025\n({tend:+.2f} °C por año)", (2044, tend * 22), xytext=(4, 2), textcoords="offset points", va="center")
for k in (1, 2):
    a0 = 2022 + k / tend
    ax.plot(a0, k, "o", ms=5.5, color=TINTA, mec="white", mew=.8)
    ax.annotate(f"{a0:.0f}" if a0 % 1 < .5 else f"{np.round(a0):.0f}", (a0, k), xytext=(-5, 4), textcoords="offset points", ha="right")
ax.set(xlim=(2022, 2100), ylim=(0, 3.6), xticks=range(2030, 2091, 10), ylabel="°C sobre la base 2019-2025")
guarda(fig, "calendario")

# ------------------------------------------------------------------ 16. superficie contra rendimiento
P = lee(F5 / "preguntas_municipios.csv")
re = P.prod_t.sum() / P.cosechada_ha.sum()
col = {"Grande y rinde": AZUL, "Grande y rinde poco": NARANJA}
fig, ax = lienzo(1, 1, 8.6)
for k, x in P.groupby("grupo"):
    ax.scatter(x.cosechada_ha, x.rend_t_ha, s=10 + x.prod_t / 60, color=col.get(k, "#9aa3ae"), alpha=.8, edgecolor="white", lw=.6, zorder=3)
ax.axhline(re, color=GRIS, lw=.9, ls=(0, (4, 3)))
ax.axvline(100, color=GRIS, lw=.9, ls=(0, (4, 3)))
ax.set_xscale("log")
ax.xaxis.set_major_formatter(miles)
G = lee(F5 / "preguntas_grupos.csv").set_index("grupo")
for k, (x, y, ha, va) in {"Grande y rinde": (.99, .99, "right", "top"), "Grande y rinde poco": (.99, .01, "right", "bottom"),
                          "Chico y rinde": (.01, .99, "left", "top"), "Chico y rinde poco": (.01, .01, "left", "bottom")}.items():
    ax.text(x, y, f"{k}: {G.municipios[k]:.0f} municipios,\n{G.pct_brecha[k]:.0f}% de la brecha" if G.pct_brecha[k] > .5 else f"{k}: {G.municipios[k]:.0f} municipios,\nmenos de 1% de la brecha",
            transform=ax.transAxes, ha=ha, va=va, fontsize=8)
for n, (dx, dy, ha) in {"Tezonapa": (-16, -4, "right"), "Coatepec": (12, -2, "left"), "Catemaco": (8, 4, "left"), "Atzalan": (12, 10, "left"), "Zongolica": (6, 13, "center"), "Texcatepec": (-6, -8, "right")}.items():
    f = P[P.municipio == n].iloc[0]
    ax.annotate(n, (f.cosechada_ha, f.rend_t_ha), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=8, zorder=5)
ax.set(xlabel="Superficie cosechada media 2019-2025 (ha, escala logarítmica)", ylabel="Rendimiento 2019-2025 (t/ha)", ylim=(.9, 3.5))
guarda(fig, "superficie_rendimiento")

# ------------------------------------------------------------------ 17. beneficio/costo
B = lee(F5 / "bc_medidas.csv")
B = B[(B.unidad_geo == "Veracruz") & (B.horizonte == 10)].pivot(index="medida", columns="escenario", values="bc")
bc200 = lee(F5 / "bc_sensibilidad.csv")
print(bc200[bc200.medida.str.startswith("5")].to_string())
filas = [("Renovación", B.loc["1. Renovación"]), ("Sombra", B.loc["2. Sombra"]), ("Asistencia técnica", B.loc["3. Asistencia técnica"]),
         ("Seguro agrícola", B.loc["4b. Seguro"]), ("Alerta temprana", B.loc["4a. Alerta temprana"]), ("Venta organizada", B.loc["5. Venta organizada"])]
fig, ax = lienzo(1, 1, 7.4)
for y, (n, f) in enumerate(filas):
    c_ = AZUL if f.medio >= 1 or n == "Venta organizada" else "#9aa3ae"
    ax.hlines(y, f.bajo, min(f.alto, 2.45), color=c_, lw=1.8)
    ax.plot(f.medio, y, "o", ms=6.5, color=c_, mec="white", mew=.8)
    ax.text(f.medio, y + .2, f"{f.medio:.2f}", ha="center", va="bottom", fontsize=8, zorder=5, bbox=dict(fc="white", ec="none", pad=.6))
    if f.alto > 2.45:
        ax.plot(2.45, y, ">", ms=6, color=c_)
        ax.text(2.45, y - .2, f"alto: {f.alto:.1f}", ha="right", va="top", fontsize=8, color=GRIS)
ax.plot(1.89, 5, "D", ms=6.5, color=NARANJA, mec="white", mew=.8)
ax.text(1.89, 5.2, "1.89 con grupos de 200", ha="center", va="bottom", fontsize=8)
ax.axvline(1, color=TINTA, lw=1)
ax.text(1.02, -.62, "recupera su costo →", fontsize=8, color=GRIS, va="center")
ax.set(yticks=range(6), yticklabels=[x[0] for x in filas], xlim=(0, 2.55), ylim=(-.9, 5.7), xlabel="Pesos que regresan por cada peso a 10 años (escenarios bajo, medio y alto)")
ax.tick_params(axis="y", labelcolor=TINTA, labelsize=8.5)
ax.grid(axis="y", visible=False)
guarda(fig, "beneficio_costo")
