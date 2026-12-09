"""Datos reales de las escenas 4 a 15 del video: escribe outputs/fase7/video/animacion/src/escenas.json.

Uso, desde la raíz: python -X utf8 scripts/07_presentacion/05_datos_escenas.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
F4, F5, PROC = RAIZ / "outputs/fase4", RAIZ / "outputs/fase5", RAIZ / "data/processed"
X = ["ppt_anual", "tmax_media_anual", "tmin_media_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim"]
ORDEN = ["tmax_max_prim", "tmin_media_anual", "tmin_min_prim", "ppt_prim", "ppt_anual", "tmax_media_anual"]
CORTO = {"Cosautlán de Carvajal": "Cosautlán"}
r = lambda v, d=3: None if pd.isna(v) else round(float(v), d)      # noqa: E731


def main():
    out = {}
    # ---- municipios
    tip = pd.read_csv(F4 / "discriminante_puntajes.csv").set_index("cvegeo")
    fac = pd.read_csv(PROC / "factores_municipio.csv").set_index("cvegeo")
    pre = pd.read_csv(F5 / "preguntas_municipios.csv").set_index("cvegeo")
    assert len(tip) == 99 and int((tip.tipologia == tip.A_lda_loo).sum()) == 93
    F = [c for c in fac.columns if "_F" in c]
    Z = (fac[F] - fac[F].mean()) / fac[F].std()
    g = tip.tipologia.reindex(Z.index)
    eta = {c: ((Z[c].groupby(g).mean() ** 2) * g.value_counts()).sum() / (Z[c] ** 2).sum() for c in F}
    peor = sorted(eta, key=eta.get)[:2]                             # los dos factores que menos separan las zonas
    print("factores que menos separan:", peor, {k: round(v, 2) for k, v in eta.items()})
    P = pd.read_csv(PROC / "panel_modelado_municipio_anio.csv")
    out["mun"] = [{"cve": int(c), "tipo": int(q.tipologia), "pred": int(q.A_lda_loo), "ld": [r(q.A_LD1), r(q.A_LD2)], "ant": [r(Z.loc[c, peor[0]]), r(Z.loc[c, peor[1]])],
                   "foco": bool(pre.grupo[c] == "Grande y rinde poco")} for c, q in tip.iterrows()]
    assert sum(m["foco"] for m in out["mun"]) == 35
    tabla = P.pivot(index="cvegeo", columns="anio", values="rendimiento_t_ha").reindex(index=tip.index, columns=range(2003, 2026))
    out["panel"] = [[r(v, 2) for v in f] for f in tabla.values]
    per = pd.read_csv(F4 / "clustering_perfiles.csv").query("variable == 'rend_periodo_t_ha'").set_index("tipologia").media
    out["rendTipo"] = [r(per[t], 2) for t in (1, 2, 3)]
    b = pd.read_csv(F4 / "pca_factores_cargas.csv").groupby("bloque").variable.nunique()
    out["bloques"] = [int(b[k]) for k in ("estructural", "social", "clima")]
    assert sum(out["bloques"]) == 41

    # ---- regresión con efectos fijos de municipio y año
    M = P[P.ln_rend.notna() & P[X].notna().all(axis=1)].sort_values(["cvegeo", "anio"]).reset_index(drop=True).copy()
    D = np.column_stack([np.ones(len(M)), pd.get_dummies(M.cvegeo, drop_first=True, dtype=float), pd.get_dummies(M.anio, drop_first=True, dtype=float)])
    res = lambda A, y: y - A @ np.linalg.lstsq(A, y, rcond=None)[0]   # noqa: E731
    y = M.ln_rend.values
    Xd = res(D, M[X].values.astype(float))
    yd = res(D, y)
    beta = np.linalg.lstsq(Xd, yd, rcond=None)[0]
    clave = pd.read_csv(F4 / "regresion_salida_clave.csv").set_index("variable")
    j = X.index("tmax_max_prim")
    assert len(M) == 2217 and np.allclose(beta, clave.coef[X], atol=1e-3 * np.abs(clave.coef[X]).max()), (beta, clave.coef[X])
    otros = [k for k in range(6) if k != j]
    px, py = res(Xd[:, otros], Xd[:, j]), res(Xd[:, otros], yd)
    e = yd - Xd @ beta
    ant = M.assign(e=e, sig=M.groupby("cvegeo").anio.shift(1), ea=pd.Series(e).groupby(M.cvegeo).shift(1))
    ant = ant[(ant.anio - ant.sig) == 1]
    pos = {c: i for i, c in enumerate(tip.index)}
    out["obs"] = [[pos[c], int(a) - 2003, r(l), r(w), r(u), r(v), r(f), r(q)] for c, a, l, w, u, v, f, q in zip(M.cvegeo, M.anio, y, yd, px, py, y - e, e)]
    q = pd.qcut(px, 12, labels=False)
    out["grupos"] = [[r(px[q == k].mean()), r(py[q == k].mean(), 4)] for k in range(12)]
    out["beta"] = r(beta[j], 4)
    out["rezago"] = [[r(a), r(c)] for a, c in zip(ant.ea, ant.e)]
    out["rho"] = r(np.polyfit(ant.ea, ant.e, 1)[0])
    s = pd.qcut(y - e, 6, labels=False)
    out["abanico"] = [[r((y - e)[s == k].mean()), r(e[s == k].std())] for k in range(6)]
    print("desviación de los errores por sexto de lo estimado:", out["abanico"], "| rezago", out["rho"])

    # ---- coeficientes con una variación típica: error común y Driscoll-Kraay
    sd = pd.read_csv(F4 / "regresion_variacion_clima.csv").set_index("variable").sd_dentro_mun_anio
    sen = pd.read_csv(F4 / "regresion_sensibilidad.csv").set_index(["modelo", "variable"])
    pct = lambda c, ee, v: [r(100 * (np.exp((c + z * ee) * sd[v]) - 1), 2) for z in (-1.96, 0, 1.96)]      # noqa: E731
    out["coef"] = [{"v": v, "comun": pct(sen.coef["iid", v], sen.ee["iid", v], v), "dk": pct(clave.coef[v], clave.ee[v], v)} for v in ORDEN]
    for c in out["coef"]:
        print(c)
    assert [c["dk"][0] > 0 or c["dk"][2] < 0 for c in out["coef"]] == [True, True, False, False, False, False]
    assert round(clave.efecto_pct["tmax_max_prim"], 1) == -8.6

    # ---- un grado más, en millones
    d = pd.read_csv(F4 / "escenarios_era5_agregados.csv").query("escenario == '+1 °C' and unidad == 'Veracruz'")
    out["grado"] = [{"fuente": q.fuente, "modelo": q.variante, "v": r(-q.cambio_mxn / 1e6, 1), "firme": bool(q.mxn_sup < 0)} for q in d.itertuples()]
    print(out["grado"])
    assert sorted(round(x["v"]) for x in out["grado"]) == [144, 184, 189, 277] and [x["v"] for x in out["grado"] if x["firme"]] == [max(x["v"] for x in out["grado"])]

    # ---- curva ROC
    d = pd.read_csv(F4 / "logistica_predicciones.csv").query("modelo == 'L3 alerta solo dinámica' and muestra == 'prueba'").sort_values("prob", ascending=False)
    k = d.groupby("prob", sort=False).mala_15.agg(["sum", "size"])
    tpr, fpr = np.r_[0, k["sum"].cumsum() / k["sum"].sum()], np.r_[0, (k["size"] - k["sum"]).cumsum() / (k["size"] - k["sum"]).sum()]
    out["auc"] = r(np.trapezoid(tpr, fpr))
    assert abs(out["auc"] - .87) < .0061, out["auc"]             # la tabla de métricas lo reporta como 0.87
    giro = np.r_[True, (np.diff(tpr)[1:] > 0) != (np.diff(tpr)[:-1] > 0), True]
    out["roc"] = [[r(a, 4), r(c, 4)] for a, c in zip(fpr[giro], tpr[giro])]

    # ---- brecha, precio y medidas
    top = pre[pre.grupo == "Grande y rinde poco"].sort_values("brecha_mxn", ascending=False).head(5)
    out["top"] = [[CORTO.get(m, m), r(v / 1e6, 1)] for m, v in zip(top.municipio, top.brecha_mxn)]
    bc = json.loads((F5 / "beneficio_costo_resumen.json").read_text(encoding="utf-8"))
    out["frascos"] = [r(bc["brecha_neta_mill"], 1), r(bc["precios"]["contrafactual_mill"], 1)]
    m = bc["bc_10"]
    out["medidas"] = [["Venta en grupos de 200", r(bc["venta_grupos_200"]["Veracruz"]["10"], 2)]] + [[n, r(m[k]["medio"], 2)] for n, k in (
        ("Alerta temprana", "4a. Alerta temprana"), ("Seguro agrícola", "4b. Seguro"), ("Asistencia técnica", "3. Asistencia técnica"), ("Renovación", "1. Renovación"), ("Sombra", "2. Sombra"))]
    assert [round(v) for v in out["frascos"]] == [69, 529] and [v for _, v in out["medidas"]] == [1.89, 1.2, 1.01, .28, .22, .06], out["medidas"]
    print(out["top"], out["bloques"], out["rendTipo"], out["grupos"], out["beta"])
    (RAIZ / "outputs/fase7/video/animacion/src/escenas.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
