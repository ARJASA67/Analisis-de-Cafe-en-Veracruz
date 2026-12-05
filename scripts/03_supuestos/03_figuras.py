"""Figuras de la Fase 3 (paso 3). Solo lee las tablas de outputs/fase3/ que escriben 01 y 02."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from _comun import SALIDA  # noqa: E402

FIG = SALIDA / "figuras"
FIG.mkdir(exist_ok=True)
TXT, TXT2, GRID, SURF, NEUTRO = "#191919", "#666666", "#e6e6e6", "#ffffff", "#d9d9d9"
AZUL, NARANJA, AQUA, GRIS = "#257de0", "#f47230", "#00b894", "#9a9a9a"
plt.rcParams.update({
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": NEUTRO, "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
    "text.color": TXT, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.dpi": 160, "savefig.bbox": "tight",
    "legend.frameon": False, "lines.linewidth": 2,
})
SUP = json.loads((SALIDA / "supuestos_resumen.json").read_text(encoding="utf-8"))


def guardar(fig, nombre: str, fuente: str, script: str) -> None:
    fig.text(0.0, -0.02, f"Fuente: {fuente}. Script: scripts/03_supuestos/{script}", fontsize=7.5, color=TXT2,
             ha="left", va="top", transform=fig.transFigure)
    fig.savefig(FIG / f"{nombre}.png")
    plt.close(fig)


def imputacion() -> None:
    t = pd.read_csv(SALIDA / "imputacion_validacion.csv")
    nombres = {"efectos_fijos_mas_residuo_interpolado": "Efectos fijos + residuo\ninterpolado (elegido)",
               "interpolacion_lineal": "Interpolación lineal", "efectos_fijos_mun_anio": "Solo efectos fijos",
               "media_del_municipio": "Media del municipio"}
    orden = list(nombres)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for a_, (esq, tit) in zip(ax, (("aleatorio", "Huecos interiores (10 % al azar)"),
                                   ("borde", "Huecos en el borde (primer año observado)"))):
        s = t[t.esquema == esq].set_index("metodo").loc[orden[::-1]]
        col = [AZUL if m == orden[0] else NEUTRO for m in s.index]
        a_.barh([nombres[m] for m in s.index], s.mae_t_ha, color=col, height=0.6)
        for i, (v, b) in enumerate(zip(s.mae_t_ha, s.sesgo_t_ha)):
            a_.text(v + 0.01, i, f"{v:.2f} (sesgo {b:+.2f})", va="center", fontsize=8, color=TXT2)
        a_.set_title(tit)
        a_.set_xlabel("error absoluto medio, t/ha")
        a_.set_xlim(0, 1.15)
        a_.grid(axis="y", visible=False)
    fig.suptitle("Validación de la imputación: 50 repeticiones ocultando rendimientos observados", x=0.0, ha="left",
                 fontsize=12, fontweight="bold", y=1.03)
    guardar(fig, "fig_01_imputacion_validacion", "SIAP 2003-2025, 99 municipios cafetaleros", "01_panel_modelado.py")


def mala_cosecha() -> None:
    t = pd.read_csv(SALIDA / "mala_cosecha_movil_vs_fija.csv", index_col=0).loc[2006:]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.axvspan(2012.5, 2017.5, color=GRID, alpha=0.6, lw=0)
    ax.text(2015, 97, "roya", ha="center", color=TXT2, fontsize=8.5)
    ax.plot(t.index, t.movil, color=AZUL, marker="o", ms=4, label="Base móvil: promedio de los 5 años previos (PRD)")
    ax.plot(t.index, t.fija, color=NARANJA, marker="o", ms=4, label="Base fija: promedio 2006-2013")
    ax.set_ylim(0, 100)
    ax.set_ylabel("% de municipios con mala cosecha")
    ax.set_xticks(range(2006, 2026, 2))
    ax.legend(loc="upper right")
    ax.set_title("Mala cosecha (15 %): la base móvil mide choques; la fija, la pérdida que no se recuperó")
    guardar(fig, "fig_02_mala_cosecha_movil_vs_fija", "SIAP, rendimiento observado", "01_panel_modelado.py")


def clima_aic() -> None:
    t = pd.read_csv(SALIDA / "clima_t_vs_t1_aic.csv")
    t = t[t.escala == "ln_rend"]
    vent = {"prim": "Primavera (21-mar a 20-jun)", "mam": "Marzo-mayo", "fmam": "Febrero-mayo"}
    colores = {"t": AZUL, "t-1": NARANJA, "t y t-1": GRIS}
    fig, ax = plt.subplots(figsize=(9, 3.8))
    w = 0.26
    for i, esp in enumerate(["t", "t-1", "t y t-1"]):
        s = t[t.clima == esp].set_index("ventana").loc[list(vent)]
        x = np.arange(3) + (i - 1) * w
        ax.bar(x, s.delta_aic, width=w, color=colores[esp], label={"t": "clima del mismo año", "t-1": "año anterior",
                                                                    "t y t-1": "ambos (referencia)"}[esp])
        for xi, v in zip(x, s.delta_aic):
            ax.text(xi, v + 0.6, f"{v:.0f}", ha="center", fontsize=8, color=TXT2)
    ax.set_xticks(range(3), list(vent.values()))
    ax.set_ylabel("ΔAIC contra el mejor modelo (menor = mejor)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left")
    g = SUP["clima_t_vs_t1"]["ganador"]
    ax.set_title(f"D2: el clima del mismo año gana en las 3 ventanas (elegido: {g['clima']}, {vent[g['ventana']].lower()})")
    guardar(fig, "fig_03_clima_t_vs_t1_aic", "SIAP y TerraClimate; ln(rendimiento) con efectos fijos de municipio y año, n = 2,217",
            "02_supuestos.R")


def escala() -> None:
    bc = pd.read_csv(SALIDA / "boxcox_perfil.csv")
    r = pd.read_csv(SALIDA / "residuos_nivel_log.csv")
    e = SUP["escala"]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.8))
    fig.subplots_adjust(wspace=0.3)
    ax[0].plot(bc.lambda_ if "lambda_" in bc else bc["lambda"], bc.loglik, color=AZUL)
    lo, hi = e["boxcox_ic95"]
    ax[0].axvspan(lo, hi, color=AZUL, alpha=0.15, lw=0)
    for v, t_ in ((0, "log"), (1, "nivel")):
        ax[0].axvline(v, color=TXT2, lw=0.8, ls="--")
        ax[0].text(v, ax[0].get_ylim()[0], f" {t_}", color=TXT2, fontsize=8, va="bottom")
    ax[0].set_title(f"Box-Cox: λ = {e['boxcox_lambda']:.2f}\nIC 95 % de {lo:.2f} a {hi:.2f}")
    ax[0].set_xlabel("λ")
    ax[0].set_ylabel("log-verosimilitud")
    for a_, col, tit, k in ((ax[1], "nivel", "Residuos en nivel", "residuos_nivel"),
                            (ax[2], "log", "Residuos en logaritmo", "residuos_log")):
        z = np.sort(r[col].dropna())
        q = stats.norm.ppf((np.arange(1, len(z) + 1) - 0.5) / len(z))
        a_.scatter(q, z, s=5, color=AZUL if col == "nivel" else NARANJA, alpha=0.5, lw=0)
        a_.plot([-4, 4], [-4, 4], color=TXT2, lw=0.8)
        a_.set_xlim(-4, 4)
        a_.set_ylim(-8, 5)
        d = e[k]
        a_.set_title(f"{tit}\nasimetría {d['asimetria']:+.2f}, curtosis {d['curtosis_exceso']:+.1f}")
        a_.set_xlabel("cuantil normal teórico")
        a_.set_ylabel("residuo estandarizado")
    fig.suptitle("Escala del rendimiento: ni el logaritmo ni el nivel son la transformación óptima", x=0.0, ha="left",
                 fontsize=12, fontweight="bold", y=1.04)
    guardar(fig, "fig_04_escala_rendimiento", "SIAP y TerraClimate; modelo base con efectos fijos, n = 2,217", "02_supuestos.R")


def sensibilidad() -> None:
    s = pd.read_csv(SALIDA / "sensibilidad_coeficientes.csv")
    esp = ["base (observados)", "con imputados (D1)", "sin atipicos (D3)", "sin influyentes (Cook > 4/n)",
           "robusta MM (D3)", "EE iid", "EE HC1 (hetero)", "EE Driscoll-Kraay"]
    nombres = {"ppt_anual": "Lluvia anual (por 100 mm)", "ppt_prim": "Lluvia de primavera (por 100 mm)",
               "tmax_media_anual": "Tmax media anual (por °C)", "tmin_media_anual": "Tmin media anual (por °C)",
               "tmax_max_prim": "Tmax máxima de primavera (por °C)", "tmin_min_prim": "Tmin mínima de primavera (por °C)"}
    esc = {v: (100 if v.startswith("ppt") else 1) for v in nombres}
    fig, axs = plt.subplots(2, 3, figsize=(12, 6.2), sharey=True)
    for a_, (v, tit) in zip(axs.ravel(), nombres.items()):
        d = s[s.variable == v].set_index("especificacion").loc[esp[::-1]]
        f = 100 * esc[v]   # en % del rendimiento
        y = np.arange(len(d))
        col = [AZUL if e_ == esp[0] else (NARANJA if "EE" not in e_ else GRIS) for e_ in d.index]
        a_.hlines(y, d.ic_inf * f, d.ic_sup * f, color=col, lw=2)
        a_.scatter(d.coef * f, y, color=col, zorder=3, s=18)
        a_.axvline(0, color=TXT2, lw=0.8)
        a_.set_yticks(y, d.index, fontsize=8)
        a_.set_title(tit, fontsize=9.5)
        a_.set_xlabel("% del rendimiento (IC 95 %)")
        a_.grid(axis="y", visible=False)
    fig.suptitle("Sensibilidad de los efectos del clima (azul: base con EE agrupado por municipio; gris: otros errores estándar)",
                 x=0.0, ha="left", fontsize=12, fontweight="bold", y=1.02)
    fig.tight_layout()
    guardar(fig, "fig_05_sensibilidad_coeficientes", "SIAP y TerraClimate; ln(rendimiento) con efectos fijos de municipio y año",
            "02_supuestos.R")


def kmo() -> None:
    t = pd.read_csv(SALIDA / "kmo_msa_por_variable.csv")
    fig, axs = plt.subplots(1, 3, figsize=(13, 7.5), gridspec_kw={"width_ratios": [20, 12, 18]})
    for a_, b in zip(axs, ("estructural", "social", "clima")):
        d = t[t.bloque == b].sort_values("msa_inicial")
        col = [NARANJA if q else AZUL for q in d.quitada.fillna("").astype(bool)]
        etiquetas = d.variable.str.replace("ca22_", "").str.replace("iter_", "")
        a_.barh(etiquetas, d.msa_inicial.fillna(0), color=col, height=0.65)
        for i, (m, q) in enumerate(zip(d.msa_inicial, d.quitada.fillna(""))):
            if pd.isna(m):   # quitada antes del KMO por ser casi idéntica a otra variable
                a_.text(0.01, i, "casi idéntica a otra (|r| > 0.95)", va="center", fontsize=7.5, color=NARANJA)
        a_.axvline(0.5, color=TXT2, lw=0.8, ls="--")
        k = SUP["corte"][b]
        a_.set_title(f"{b.capitalize()}: KMO {k['kmo_inicial']:.2f} → {k['kmo_final']:.2f}", fontsize=10)
        a_.set_xlim(0, 1)
        a_.set_xlabel("MSA inicial")
        a_.tick_params(axis="y", labelsize=7.5)
        a_.grid(axis="y", visible=False)
    fig.suptitle("Adecuación para PCA y factores por bloque (naranja: variable que sale, por MSA < 0.5 o por ser casi idéntica a otra)",
                 x=0.0, ha="left", fontsize=12, fontweight="bold", y=1.01)
    fig.tight_layout()
    guardar(fig, "fig_06_kmo_msa", "Censo Agropecuario 2022, ITER 2020, CONAPO 2020, TerraClimate, CENAPRED; 99 municipios",
            "02_supuestos.R")


def mahalanobis() -> None:
    t = pd.read_csv(SALIDA / "mahalanobis_robusta.csv")
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for a_, b, tit in ((axs[0], "estructural_social", "Estructural y social"), (axs[1], "clima", "Clima")):
        d = t[t.bloque == b]
        a_.scatter(np.sqrt(d.d2_clasica), np.sqrt(d.d2_robusta), s=16, lw=0,
                   color=np.where(d.atipico, NARANJA, AZUL), alpha=0.8)
        c = np.sqrt(d.corte.iloc[0])
        a_.axhline(c, color=TXT2, lw=0.8, ls="--")
        a_.axvline(c, color=TXT2, lw=0.8, ls=":")
        for i, (_, r) in enumerate(d[d.atipico].nlargest(5, "d2_robusta").iterrows()):
            a_.annotate(r.municipio, (np.sqrt(r.d2_clasica), np.sqrt(r.d2_robusta)), fontsize=7, color=TXT2,
                        xytext=(-4, 4 if i % 2 == 0 else -10), textcoords="offset points", ha="right")
        a_.set_title(f"{tit}: {int(d.atipico.sum())} de {len(d)} sobre el corte χ² 97.5 %")
        a_.set_xlabel("distancia de Mahalanobis clásica")
        a_.set_ylabel("distancia robusta (MCD)")
    fig.suptitle("Atípicos multivariados: la distancia robusta separa municipios que la clásica esconde", x=0.0, ha="left",
                 fontsize=12, fontweight="bold", y=1.03)
    fig.tight_layout()
    guardar(fig, "fig_07_mahalanobis_robusta", "corte transversal de 99 municipios cafetaleros", "02_supuestos.R")


if __name__ == "__main__":
    for f in (imputacion, mala_cosecha, clima_aic, escala, sensibilidad, kmo, mahalanobis):
        f()
    print("figuras:", sorted(p.name for p in FIG.glob("*.png")))
