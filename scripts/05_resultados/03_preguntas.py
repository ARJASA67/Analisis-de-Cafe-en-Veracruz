"""
Fase 5. Tablas que faltaban para responder P1 a P3 y P7 del PRD.

El resto de las respuestas usa salidas de las Fases 2 y 4 y de 02_beneficio_costo.py,
que se tiene que correr antes. Escribe en outputs/fase5/:
  - preguntas_grupos.csv        99 municipios en cuatro grupos: tamaño (100 ha) por rendimiento (promedio estatal)
  - preguntas_municipios.csv    a qué grupo pertenece cada municipio
  - preguntas_perfil.csv        perfil de los productores por tipología (CA2022, ponderado por unidades de café)
  - preguntas_resumen.json
  - figuras/fig_03_superficie_rendimiento.png

Base 2019-2025 (G8). Producción en café cereza.

Uso: python scripts/05_resultados/03_preguntas.py   (unos 3 s)
"""
import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
SAL = RAIZ / "outputs/fase5"
HA_MIN = 100

m = pd.read_csv(SAL / "municipios_prioritarios.csv", dtype={"cvegeo": str})
d = pd.read_csv(RAIZ / "outputs/dashboards/municipios_dashboard.csv", dtype={"cvegeo": str})
assert len(m) == len(d) == 99
rend_edo = m.prod_t.sum() / m.cosechada_ha.sum()

# ------------------------------------------------------- P1 y P2: cuatro grupos
G = {(True, True): "Grande y rinde", (True, False): "Grande y rinde poco",
     (False, True): "Chico y rinde", (False, False): "Chico y rinde poco"}
m["grupo"] = [G[(h >= HA_MIN, r >= rend_edo)] for h, r in zip(m.cosechada_ha, m.rend_t_ha)]
g = m.groupby("grupo").agg(municipios=("cvegeo", "size"), prod_t=("prod_t", "sum"), ha=("cosechada_ha", "sum"),
                           brecha_t=("brecha_t", "sum"), brecha_mill=("brecha_mxn", lambda x: x.sum() / 1e6)).loc[list(G.values())]
g["pct_produccion"] = 100 * g.prod_t / m.prod_t.sum()
g["pct_superficie"] = 100 * g.ha / m.cosechada_ha.sum()
g["pct_brecha"] = 100 * g.brecha_mill / g.brecha_mill.sum()
g["rend_t_ha"] = g.prod_t / g.ha
g.round(2).to_csv(SAL / "preguntas_grupos.csv")
m[["cvegeo", "municipio", "nombre_tipologia", "prod_t", "cosechada_ha", "rend_t_ha", "brecha_mxn", "grupo"]].sort_values(
    "prod_t", ascending=False).round(3).to_csv(SAL / "preguntas_municipios.csv", index=False)

# ------------------------------------------------------------ P7: perfil por tipología
VARS = ["ca22_cafe_sup_media_up_ha", "ca22_pct_prod_65_mas", "ca22_pct_productoras_mujeres", "ca22_pct_prod_indigena",
        "ca22_pct_asistencia_tecnica", "ca22_pct_obtuvo_credito", "ca22_pct_fertilizantes", "ca22_pct_prob_costos",
        "ca22_pct_prob_intermediarios"]
c = d[d.ca22_cafe_up.notna()]


def ponderado(x):
    return pd.Series({v: np.average(x[v], weights=x.ca22_cafe_up) for v in VARS})


perfil = pd.concat({t: ponderado(x) for t, x in c.groupby("nombre_tipologia")} | {"Veracruz": ponderado(c)}, axis=1)
perfil.round(2).to_csv(SAL / "preguntas_perfil.csv")

orden = m.sort_values("brecha_mxn", ascending=False)
gp = orden[orden.grupo == "Grande y rinde poco"]
res = dict(rend_estatal=rend_edo, grupos=g.round(2).to_dict("index"),
           grandes_que_rinden_poco_por_brecha=gp.municipio.head(10).tolist(),
           brecha_10_mayores_pct=100 * orden.brecha_mxn.head(10).sum() / m.brecha_mxn.sum(),
           brecha_top10=orden.municipio.head(10).tolist())
(SAL / "preguntas_resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

# ------------------------------------------------------------------- figura
TINTA, GRIS, REJ = "#1f2328", "#6b7280", "#e5e7eb"
COL = {"Grande y rinde": "#2a78d6", "Grande y rinde poco": "#d9622b", "Chico y rinde": "#9ca3af", "Chico y rinde poco": "#9ca3af"}
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.edgecolor": REJ, "text.color": TINTA,
                     "axes.labelcolor": TINTA, "xtick.color": GRIS, "ytick.color": GRIS})
fig, ax = plt.subplots(figsize=(9, 5.2))
for k, x in m.groupby("grupo"):
    ax.scatter(x.cosechada_ha, x.rend_t_ha, s=12 + x.prod_t / 45, color=COL[k], alpha=.75, edgecolor="white", linewidth=.8, zorder=3)
ax.axhline(rend_edo, color=TINTA, lw=1, ls=(0, (4, 3)), zorder=1)
ax.axvline(HA_MIN, color=TINTA, lw=1, ls=(0, (4, 3)), zorder=1)
ax.set_xscale("log")
ax.set_xlim(3, 36000)
ax.set_ylim(.98, 3.4)
ax.set_xticks([10, 100, 1000, 10000], ["10", "100", "1,000", "10,000"])
ax.minorticks_off()
LUGAR = {"Tezonapa": (0, -27, "center"), "Coatepec": (0, -21, "center"), "Huatusco": (4, 13, "left"), "Atzalan": (15, -12, "left"),
         "Zongolica": (12, 9, "left"), "Catemaco": (0, 9, "center"), "Texcatepec": (0, -14, "center"),
         "Juchique de Ferrer": (14, 7, "left")}
for n, (dx, dy, ha) in LUGAR.items():
    f = m[m.municipio == n].iloc[0]
    ax.annotate(n, (f.cosechada_ha, f.rend_t_ha), textcoords="offset points", xytext=(dx, dy), ha=ha, fontsize=9, zorder=4)
ax.text(34500, rend_edo + .015, f"promedio estatal: {rend_edo:.2f}", fontsize=8.5, color=GRIS, va="bottom", ha="right")


def rotulo(x, y, k, ha):
    f = g.loc[k]
    ax.text(x, y, f"{k}\n{f.municipios:.0f} municipios, {f.pct_produccion:.0f}% del café", color=COL[k] if "Grande" in k else GRIS,
            fontsize=9.5, ha=ha, va="top", fontweight="bold")


rotulo(34500, 3.36, "Grande y rinde", "right")
rotulo(115, 1.14, "Grande y rinde poco", "left")
ax.text(3.2, 3.36, f"Menos de {HA_MIN} ha\n{int(g.municipios.iloc[2:].sum())} municipios, {g.pct_produccion.iloc[2:].sum():.0f}% del café",
        color=GRIS, fontsize=9.5, va="top", fontweight="bold")
ax.set_xlabel("Superficie cosechada (ha, escala logarítmica)")
ax.set_ylabel("Rendimiento (t de cereza por ha)")
ax.set_title("Casi la mitad del café sale de municipios grandes que rinden menos que el promedio", loc="left", fontsize=11, pad=12)
ax.grid(color=REJ, lw=.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left", "bottom"):
    ax.spines[s].set_visible(False)
ax.tick_params(length=0)
fig.text(.01, .005, "Promedio anual 2019-2025 (SIAP). El tamaño del punto es la producción. 99 municipios cafetaleros.", fontsize=8, color=GRIS)
fig.tight_layout(rect=(0, .03, 1, 1))
fig.savefig(SAL / "figuras/fig_03_superficie_rendimiento.png", dpi=180)
plt.close(fig)

if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 30)
    print(g.round(2).to_string())
    print(perfil.round(1).to_string())
    print(json.dumps({k: v for k, v in res.items() if k != "grupos"}, ensure_ascii=False, indent=1))
