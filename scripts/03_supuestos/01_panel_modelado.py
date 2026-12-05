"""Panel de modelado y corte transversal (Fase 3, paso 1).

Lee el panel completo de la Fase 2 y escribe en data/processed/:
- panel_modelado_municipio_anio.csv: 99 cafetaleros x 2003-2025, con el rendimiento
  imputado donde falta (D1), marcas de atípicos (D3), clima TerraClimate del año y del
  anterior sin las columnas del SMN (D4), eventos, mercado y mala cosecha con base móvil
  y base fija (D5).
- corte_municipio.csv: un renglón por cafetalero con los predictores municipales por
  bloque (estructural, social, clima) y las respuestas del periodo. Lo usan el R de
  supuestos y la Fase 4 (PCA, clustering, LDA).
- diccionario_fase3.csv: qué es cada columna nueva.

En outputs/fase3/ deja la validación de la imputación y panel_modelado_resumen.json.

Decisiones (FASE_2_EDA_Limpieza.md, sección 8.1):
- D1. ln(rendimiento) y ln(cosechada) faltantes se imputan con efectos fijos de municipio
  y año ajustados en los datos observados. Se imputan los 42 municipio-año sin reporte
  del SIAP y los 18 con siembra pero sin cosecha (A4): en ambos falta el rendimiento.
- D3. Los atípicos de rendimiento se conservan; solo se marcan (z robusto > 3.5).
- D4. Las columnas smn_* y exp_smn_* no entran al panel de modelado.
- D5. Mala cosecha con promedio móvil de 5 años (PRD) y con base fija 2006-2013.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from _comun import PROCESSED, SALIDA, SEMILLA, guardar_json  # noqa: E402

RES: dict = {}
P = pd.read_csv(PROCESSED / "panel_completo_municipio_anio.csv", dtype={"cvegeo": str})
DIC = pd.read_csv(PROCESSED / "diccionario_panel_completo.csv")
CLIMA_LARGO = pd.read_csv(PROCESSED / "clima_municipio_anio.csv", dtype={"cvegeo": str})
C = P[P.cafetalero_10 == 1].sort_values(["cvegeo", "anio"]).reset_index(drop=True)
NUEVAS: list[dict] = []


def nueva(var, bloque, nivel, unidad, definicion):
    NUEVAS.append({"variable": var, "bloque": bloque, "nivel": nivel, "unidad": unidad, "definicion": definicion})


# ------------------------------------------------------------------ D1. imputación
def ajustar_ef(d: pd.DataFrame, y: str) -> tuple[pd.Series, pd.Series, float]:
    """Efectos fijos de municipio y año por mínimos cuadrados alternados (panel casi balanceado)."""
    s = d[["cvegeo", "anio", y]].dropna()
    mu = s[y].mean()
    a = pd.Series(0.0, index=s.cvegeo.unique())
    b = pd.Series(0.0, index=sorted(s.anio.unique()))
    for _ in range(200):
        a_n = (s[y] - mu - s.anio.map(b)).groupby(s.cvegeo).mean()
        b_n = (s[y] - mu - s.cvegeo.map(a_n)).groupby(s.anio).mean()
        if max((a_n - a).abs().max(), (b_n - b).abs().max()) < 1e-10:
            a, b = a_n, b_n
            break
        a, b = a_n, b_n
    return a, b, mu


def predecir(d, a, b, mu):
    return mu + d.cvegeo.map(a) + d.anio.map(b)


def interp(e: pd.DataFrame, col: str) -> pd.Series:
    """Interpolación lineal dentro del municipio; en los bordes repite el valor más cercano."""
    return e.groupby("cvegeo")[col].transform(lambda s: s.interpolate(limit_direction="both"))


def metodos(e: pd.DataFrame) -> dict[str, pd.Series]:
    """Predicciones de ln(rendimiento) de cada método para todos los renglones de e."""
    a, b, mu = ajustar_ef(e, "ln_rend")
    ef = predecir(e, a, b, mu)
    resid = (e.ln_rend - ef).rename("r")
    return {"efectos_fijos_mun_anio": ef,
            "efectos_fijos_mas_residuo_interpolado": ef + interp(e.assign(r=resid), "r"),
            "interpolacion_lineal": interp(e, "ln_rend"),
            "media_del_municipio": e.groupby("cvegeo").ln_rend.transform("mean")}


def validar_imputacion(d: pd.DataFrame, reps: int = 50, frac: float = 0.1) -> pd.DataFrame:
    """Oculta rendimientos observados y compara métodos, en dos esquemas, 50 repeticiones cada uno:
    - aleatorio: 10 % de los renglones observados al azar (huecos interiores, sobre todo);
    - borde: el primer año observado de 30 municipios al azar (como los huecos de 2003-2005)."""
    rng = np.random.default_rng(SEMILLA)
    obs = d.index[d.ln_rend.notna()]
    primeros = d[d.ln_rend.notna()].groupby("cvegeo").head(1).index
    filas = []
    for esquema, pool, n in (("aleatorio", obs, int(frac * len(obs))), ("borde", primeros, 30)):
        for r in range(reps):
            ocultos = rng.choice(pool, size=n, replace=False)
            e = d.copy()
            real = np.exp(e.loc[ocultos, "ln_rend"])
            e.loc[ocultos, "ln_rend"] = np.nan
            for m, p in metodos(e).items():
                err = np.exp(p.loc[ocultos]) - real
                filas.append({"esquema": esquema, "rep": r, "metodo": m, "mae_t_ha": err.abs().mean(),
                              "mediana_error_pct": (err.abs() / real).median() * 100, "sesgo_t_ha": err.mean()})
    return pd.DataFrame(filas)


def imputar() -> pd.DataFrame:
    d = C.copy()
    d["ln_rend"] = np.log(d.rendimiento_t_ha.where(d.rendimiento_t_ha > 0))
    d["ln_cosechada"] = np.log(d.cosechada_ha.where(d.cosechada_ha > 0))
    val = validar_imputacion(d)
    resumen_val = val.groupby(["esquema", "metodo"])[["mae_t_ha", "mediana_error_pct", "sesgo_t_ha"]].mean().round(4)
    resumen_val.to_csv(SALIDA / "imputacion_validacion.csv")
    # Método final: efectos fijos + residuo interpolado. Su error absoluto queda a menos de 5 % del mejor
    # (la interpolación lineal) en los dos esquemas, pero en los bordes casi no tiene sesgo (la interpolación
    # sobreestima +0.15 t/ha al repetir el año vecino) y conserva el choque estatal del año, como pide D1.
    mejor = "efectos_fijos_mas_residuo_interpolado"
    mae = resumen_val.mae_t_ha.unstack("metodo")
    assert (mae[mejor] <= 1.05 * mae.min(axis=1)).all(), "el método elegido ya no está a 5 % del mejor"
    falta = d.ln_rend.isna()
    d["motivo_imputacion"] = np.where(~falta, "", np.where(d.reporta_siap == 0, "sin_reporte_siap", "sin_cosecha_nulo"))
    d["rend_imputado"] = falta.astype(int)
    d["ln_rend_mod"] = d.ln_rend.where(~falta, metodos(d)[mejor])
    a, b, mu = ajustar_ef(d, "ln_rend")
    d["rend_mod_t_ha"] = np.exp(d.ln_rend_mod)
    # superficie cosechada: mismo modelo en logaritmo; no puede pasar de la sembrada cuando existe
    a2, b2, mu2 = ajustar_ef(d, "ln_cosechada")
    cos = np.exp(predecir(d, a2, b2, mu2))
    cos = np.where(d.sembrada_ha.notna(), np.minimum(cos, d.sembrada_ha), cos)
    d["cosechada_mod_ha"] = d.cosechada_ha.where(d.cosechada_ha.notna(), cos)
    d["produccion_mod_t"] = d.produccion_t.where(~falta, d.rend_mod_t_ha * d.cosechada_mod_ha)
    imp = d[falta]
    imp[["cvegeo", "municipio", "anio", "motivo_imputacion", "sembrada_ha", "rend_mod_t_ha", "cosechada_mod_ha",
         "produccion_mod_t"]].round(3).to_csv(SALIDA / "imputados.csv", index=False)
    # peso de lo imputado en la producción estatal
    tot = d.groupby("anio").agg(obs=("produccion_t", "sum"), mod=("produccion_mod_t", "sum"))
    tot["pct_imputado"] = 100 * (tot["mod"] - tot.obs) / tot["mod"]
    RES["imputacion"] = {
        "imputados": int(falta.sum()), "por_motivo": imp.motivo_imputacion.value_counts().to_dict(),
        "por_anio": imp.groupby("anio").size().to_dict(), "municipios": int(imp.cvegeo.nunique()),
        "metodo_elegido": mejor,
        "validacion_50_reps": {f"{e}|{m}": v for (e, m), v in resumen_val.to_dict("index").items()},
        "pct_produccion_imputada_por_anio": tot.pct_imputado[tot.pct_imputado > 0].round(2).to_dict(),
        "rend_imputado_mediana": round(float(imp.rend_mod_t_ha.median()), 3),
        "rend_observado_mediana": round(float(d.loc[~falta, "rendimiento_t_ha"].median()), 3)}
    nueva("ln_rend", "produccion", "municipio-año", "ln(t/ha)", "ln(rendimiento_t_ha) observado; vacío si no hay dato")
    nueva("ln_rend_mod", "produccion", "municipio-año", "ln(t/ha)", "ln_rend con los faltantes imputados (D1): efectos fijos de municipio y año más el residuo del municipio interpolado entre sus años vecinos")
    nueva("rend_mod_t_ha", "produccion", "municipio-año", "t/ha", "exp(ln_rend_mod)")
    nueva("rend_imputado", "produccion", "municipio-año", "0/1", "1 si el rendimiento es imputado")
    nueva("motivo_imputacion", "produccion", "municipio-año", "texto", "sin_reporte_siap (A5) o sin_cosecha_nulo (A4)")
    nueva("cosechada_mod_ha", "produccion", "municipio-año", "ha", "cosechada_ha; si falta, efectos fijos en logaritmo, tope en la sembrada")
    nueva("produccion_mod_t", "produccion", "municipio-año", "t", "produccion_t; si falta, rend_mod_t_ha x cosechada_mod_ha")
    return d


# ------------------------------------------------------------------ D3. atípicos
def marcar_atipicos(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby("cvegeo").ln_rend
    med = g.transform("median")
    mad = g.transform(lambda s: (s - s.median()).abs().median())
    d["z_robusto_rend"] = 0.6745 * (d.ln_rend - med) / mad
    d["atipico_rend"] = (d.z_robusto_rend.abs() > 3.5).astype(int).where(d.ln_rend.notna())
    RES["atipicos"] = {"total": int(d.atipico_rend.sum()), "bajos": int(((d.z_robusto_rend < -3.5)).sum()),
                       "altos": int((d.z_robusto_rend > 3.5).sum()),
                       "por_anio_top": d[d.atipico_rend == 1].groupby("anio").size().nlargest(5).to_dict()}
    nueva("z_robusto_rend", "produccion", "municipio-año", "z", "0.6745 (ln_rend - mediana del municipio) / MAD del municipio")
    nueva("atipico_rend", "produccion", "municipio-año", "0/1", "|z_robusto_rend| > 3.5 (D3: se conserva y se marca)")
    return d


# ------------------------------------------------------------------ D5. mala cosecha
def mala_cosecha(d: pd.DataFrame) -> pd.DataFrame:
    rend = d.rendimiento_t_ha.where(d.rendimiento_t_ha > 0)   # solo observados: lo imputado no define la respuesta
    d["base_movil5"] = rend.groupby(d.cvegeo).transform(lambda s: s.shift(1).rolling(5, min_periods=3).mean())
    d["base_fija_2006_2013"] = rend.where(d.anio.between(2006, 2013)).groupby(d.cvegeo).transform("mean")
    filas = {}
    for base, col in (("movil", "base_movil5"), ("fija", "base_fija_2006_2013")):
        for u in (10, 15, 20):
            v = f"mala_{u}" if base == "movil" else f"mala_{u}_fija"
            ok = rend.notna() & d[col].notna() & (d.anio >= 2006)
            d[v] = np.where(ok, (rend < (1 - u / 100) * d[col]).astype(float), np.nan)
            nueva(v, "respuesta", "municipio-año", "0/1",
                  f"rendimiento observado al menos {u} % debajo de {'el promedio de los 5 años previos (mín. 3)' if base == 'movil' else 'su promedio 2006-2013'}; desde 2006")
        filas[base] = d.groupby("anio")[f"mala_15{'' if base == 'movil' else '_fija'}"].mean().mul(100)
    t = pd.DataFrame(filas).round(1)
    t.to_csv(SALIDA / "mala_cosecha_movil_vs_fija.csv")
    ambos = d.mala_15.notna() & d.mala_15_fija.notna()
    RES["mala_cosecha"] = {
        "tasa_global_pct": {k: round(float(100 * d[k].mean()), 1) for k in
                            ("mala_10", "mala_15", "mala_20", "mala_10_fija", "mala_15_fija", "mala_20_fija")},
        "n_movil": int(d.mala_15.notna().sum()), "n_fija": int(d.mala_15_fija.notna().sum()),
        "acuerdo_movil_fija_15_pct": round(float(100 * (d.mala_15[ambos] == d.mala_15_fija[ambos]).mean()), 1),
        "tasa_2020_2025": {"movil": round(float(t.loc[2020:2025, "movil"].mean()), 1),
                           "fija": round(float(t.loc[2020:2025, "fija"].mean()), 1)}}
    nueva("base_movil5", "respuesta", "municipio-año", "t/ha", "promedio del rendimiento observado de los 5 años previos (mínimo 3)")
    nueva("base_fija_2006_2013", "respuesta", "municipio", "t/ha", "promedio del rendimiento observado 2006-2013 del municipio")
    return d


# ------------------------------------------------------------------ panel de modelado
def panel_modelado(d: pd.DataFrame) -> pd.DataFrame:
    clima = DIC.loc[DIC.bloque.isin(["clima", "clima_anterior"]), "variable"]
    clima = [v for v in clima if not v.replace("ant_", "", 1).startswith(("smn_", "exp_smn_"))]   # D4
    eventos = [v for v in DIC.loc[DIC.bloque == "eventos", "variable"] if v.startswith(("decl_", "ev_cenapred_"))]
    mercado = DIC.loc[DIC.bloque == "mercado", "variable"].tolist()
    d["decl_ciclon_ant"] = d.groupby("cvegeo").decl_ciclon.shift(1)
    d["decl_desastre_ant"] = (d.groupby("cvegeo").decl_desastre_n.shift(1) > 0).astype(float).where(
        d.groupby("cvegeo").decl_desastre_n.shift(1).notna())
    d["roya_2013_2017"] = d.anio.between(2013, 2017).astype(int)
    nueva("decl_ciclon_ant", "eventos", "municipio-año", "0/1", "decl_ciclon del año anterior")
    nueva("decl_desastre_ant", "eventos", "municipio-año", "0/1", "1 si hubo alguna declaratoria de desastre el año anterior")
    nueva("roya_2013_2017", "eventos", "año", "0/1", "años de la epidemia de roya (referencia para los modelos; con efectos de año queda absorbida)")
    llave = ["cvegeo", "municipio", "nomddr", "anio"]
    prod = ["reporta_siap", "siap_sin_cosecha_nulo", "atipico_revision", "obs_cero_dudoso", "rendimiento_t_ha", "ln_rend",
            "ln_rend_mod", "rend_mod_t_ha", "rend_imputado", "motivo_imputacion", "z_robusto_rend", "atipico_rend",
            "sembrada_ha", "cosechada_ha", "cosechada_mod_ha", "produccion_t", "produccion_mod_t", "pct_siniestrada",
            "precio_real_2025_t", "valor_real_2025"]
    resp = ["base_movil5", "base_fija_2006_2013"] + [c for c in d.columns if c.startswith("mala_")]
    cols = llave + prod + resp + clima + eventos + ["decl_ciclon_ant", "decl_desastre_ant", "roya_2013_2017"] + mercado
    m = d[cols]
    m.to_csv(PROCESSED / "panel_modelado_municipio_anio.csv", index=False)
    RES["panel_modelado"] = {"renglones": len(m), "columnas": m.shape[1], "municipios": int(m.cvegeo.nunique()),
                             "clima_columnas": len(clima), "sin_smn": True,
                             "faltante_clima_pct": round(float(100 * m[clima].isna().mean().mean()), 2)}
    return m


# ------------------------------------------------------------------ corte transversal
ESTRUCTURAL = ["ca22_cafe_sup_media_up_ha", "ca22_pct_asistencia_tecnica", "ca22_pct_obtuvo_credito", "ca22_pct_apoyo_gob",
               "ca22_pct_apoyo_sembrando_vida", "ca22_pct_semilla_mejorada", "ca22_pct_fertilizantes", "ca22_pct_abonos",
               "ca22_pct_herbicida_quim", "ca22_pct_insecticida_quim", "ca22_pct_fungicida_quim", "ca22_pct_podas",
               "ca22_pct_control_biologico", "ca22_pct_monitorea_plagas", "ca22_pct_protege_ambiente",
               "ca22_pct_perd_enfermedad", "ca22_pct_perd_plaga", "ca22_pct_prob_costos", "ca22_pct_prob_intermediarios",
               "ca22_pct_prob_mano_obra"]
SOCIAL = ["ca22_pct_prod_65_mas", "ca22_pct_prod_sin_estudios", "ca22_pct_prod_indigena", "ca22_pct_productoras_mujeres",
          "ca22_pct_prod_pension", "imm2020_im", "iter_pct_hli", "iter_pct_pob_rural", "iter_graproes", "iter_pct_sinder",
          "iter_pct_internet", "iter_pct_piso_tierra"]
CLIMA_M = ["ppt_anual", "tmax_media_anual", "tmin_media_anual", "def_anual", "pdsi_media_anual", "vpd_media_anual",
           "soil_media_anual", "ppt_fmam", "tmax_max_fmam", "tmin_min_anual", "cv_ppt_anual", "sd_tmax_media_anual",
           "tend_tmax_decada", "tend_ppt_decada", "tend_def_decada", "frec_decl_ciclon", "frec_decl_desastre",
           "geo_alt_cafe_media_m"]


def pendiente_decada(s: pd.DataFrame, v: str) -> float:
    return 10 * np.polyfit(s.anio, s[v], 1)[0]


def corte(d: pd.DataFrame) -> pd.DataFrame:
    e = d.drop_duplicates("cvegeo").set_index("cvegeo")
    k = pd.DataFrame(index=e.index)
    k["municipio"] = e.municipio
    k["nomddr"] = d.groupby("cvegeo").nomddr.first()   # primer DDR no vacío (en años sin reporte viene vacío)
    e = e.assign(ca22_pct_prod_65_mas=e.ca22_pct_prod_65_80 + e.ca22_pct_prod_mas80)
    for v in ESTRUCTURAL + SOCIAL:
        k[v] = e[v]
    # clima del periodo 2003-2025 (TerraClimate) y tendencias 1981-2025
    per = d.groupby("cvegeo")
    for v in ["ppt_anual", "tmax_media_anual", "tmin_media_anual", "def_anual", "pdsi_media_anual", "vpd_media_anual",
              "soil_media_anual", "ppt_fmam", "tmax_max_fmam", "tmin_min_anual"]:
        k[v] = per[v].mean()
    k["cv_ppt_anual"] = per.ppt_anual.std() / per.ppt_anual.mean()
    k["sd_tmax_media_anual"] = per.tmax_media_anual.std()
    cl = CLIMA_LARGO[CLIMA_LARGO.cvegeo.isin(k.index)]
    for v, n in (("tmax_media_anual", "tend_tmax_decada"), ("ppt_anual", "tend_ppt_decada"), ("def_anual", "tend_def_decada")):
        k[n] = cl.groupby("cvegeo").apply(pendiente_decada, v, include_groups=False)
    ev = d[d.anio <= 2024].groupby("cvegeo")
    k["frec_decl_ciclon"] = ev.decl_ciclon.mean()
    k["frec_decl_desastre"] = ev.decl_desastre_n.apply(lambda s: (s > 0).mean())
    # altitud cafetalera: los 4 vacíos se estiman con la altitud media del municipio (DEM)
    alt = e.geo_alt_cafe_media_m
    ok = alt.notna() & e.geo_alt_media_mun_m.notna()
    b1, b0 = np.polyfit(e.geo_alt_media_mun_m[ok], alt[ok], 1)
    k["geo_alt_cafe_media_m"] = alt.fillna(b0 + b1 * e.geo_alt_media_mun_m)
    k["geo_alt_cafe_estimada"] = alt.isna().astype(int)
    # superficie media de café por unidad: 2 vacíos (unidades confidenciales) con la mediana de su DDR
    sup = k.ca22_cafe_sup_media_up_ha
    k["ca22_cafe_sup_media_estimada"] = sup.isna().astype(int)
    k["ca22_cafe_sup_media_up_ha"] = sup.fillna(sup.groupby(k.nomddr).transform("median"))
    # respuestas del periodo (solo observados)
    obs = d[d.rendimiento_t_ha > 0]
    g = obs.groupby("cvegeo")
    k["rend_periodo_t_ha"] = g.produccion_t.sum() / g.cosechada_ha.sum()
    k["ln_rend_media"] = g.ln_rend.mean()
    k["cv_rend"] = g.rendimiento_t_ha.std() / g.rendimiento_t_ha.mean()
    k["tend_rend_t_ha_anio"] = g.apply(lambda s: np.polyfit(s.anio, s.rendimiento_t_ha, 1)[0], include_groups=False)
    k["tasa_mala_15"] = d.groupby("cvegeo").mala_15.mean()
    k["produccion_media_t"] = d.groupby("cvegeo").produccion_mod_t.mean()
    k["cosechada_media_ha"] = d.groupby("cvegeo").cosechada_mod_ha.mean()
    k = k.reset_index()
    k.to_csv(PROCESSED / "corte_municipio.csv", index=False)
    bloques = pd.DataFrame([{"variable": v, "bloque": b} for b, vs in
                            (("estructural", ESTRUCTURAL), ("social", SOCIAL), ("clima", CLIMA_M)) for v in vs])
    bloques.to_csv(SALIDA / "corte_bloques.csv", index=False)
    RES["corte"] = {"municipios": len(k), "estructural": len(ESTRUCTURAL), "social": len(SOCIAL), "clima": len(CLIMA_M),
                    "altitud_estimada": k.loc[k.geo_alt_cafe_estimada == 1, "municipio"].tolist(),
                    "sup_media_estimada": k.loc[k.ca22_cafe_sup_media_estimada == 1, "municipio"].tolist(),
                    "faltantes": int(k[ESTRUCTURAL + SOCIAL + CLIMA_M].isna().sum().sum())}
    for v, u, df in (("ca22_pct_prod_65_mas", "%", "ca22_pct_prod_65_80 + ca22_pct_prod_mas80"),
                     ("cv_ppt_anual", "fracción", "coeficiente de variación de la lluvia anual 2003-2025"),
                     ("sd_tmax_media_anual", "°C", "desviación estándar de la Tmax media anual 2003-2025"),
                     ("tend_tmax_decada", "°C/década", "pendiente lineal de la Tmax media anual 1981-2025"),
                     ("tend_ppt_decada", "mm/década", "pendiente lineal de la lluvia anual 1981-2025"),
                     ("tend_def_decada", "mm/década", "pendiente lineal del déficit hídrico anual 1981-2025"),
                     ("frec_decl_ciclon", "fracción", "fracción de años 2003-2024 con declaratoria por ciclón"),
                     ("frec_decl_desastre", "fracción", "fracción de años 2003-2024 con declaratoria de desastre"),
                     ("geo_alt_cafe_estimada", "0/1", "1 si la altitud cafetalera se estimó con la altitud media del municipio"),
                     ("ca22_cafe_sup_media_estimada", "0/1", "1 si la superficie media se tomó de la mediana del DDR"),
                     ("rend_periodo_t_ha", "t/ha", "producción total / cosechada total, años observados"),
                     ("ln_rend_media", "ln(t/ha)", "media del ln(rendimiento) observado"),
                     ("cv_rend", "fracción", "coeficiente de variación del rendimiento observado"),
                     ("tend_rend_t_ha_anio", "t/ha por año", "pendiente lineal del rendimiento observado"),
                     ("tasa_mala_15", "fracción", "fracción de años con mala cosecha (15 %, base móvil)"),
                     ("produccion_media_t", "t", "producción media anual (con imputados)"),
                     ("cosechada_media_ha", "ha", "superficie cosechada media anual (con imputados)")):
        nueva(v, "corte", "municipio", u, df)
    return k


def cuadre_ca22_cordoba(d: pd.DataFrame) -> None:
    """A2: CA2022 contra SIAP 2022 por DDR, para documentar la diferencia de la zona Córdoba (DDR Fortín)."""
    x = d[d.anio == 2022][["cvegeo", "municipio", "nomddr", "produccion_t", "ca22_cafe_produccion_t",
                           "cosechada_ha", "ca22_cafe_sup_cosechada_ha"]]
    g = x.groupby("nomddr")[["produccion_t", "ca22_cafe_produccion_t", "cosechada_ha", "ca22_cafe_sup_cosechada_ha"]].sum()
    g["razon_produccion"] = g.ca22_cafe_produccion_t / g.produccion_t
    g["razon_cosechada"] = g.ca22_cafe_sup_cosechada_ha / g.cosechada_ha
    g.round(3).to_csv(SALIDA / "ca22_vs_siap_2022_por_ddr.csv")
    x.assign(razon_produccion=x.ca22_cafe_produccion_t / x.produccion_t).round(3).to_csv(
        SALIDA / "ca22_vs_siap_2022_municipios.csv", index=False)
    RES["ca22_vs_siap_2022"] = {"por_ddr_razon_produccion": g.razon_produccion.round(2).to_dict(),
                                "por_ddr_razon_cosechada": g.razon_cosechada.round(2).to_dict(),
                                "total_razon_produccion": round(float(g.ca22_cafe_produccion_t.sum() / g.produccion_t.sum()), 3)}


def marginacion() -> None:
    """Signo del índice DP2: media del índice por grado de marginación."""
    e = C.drop_duplicates("cvegeo")
    t = e.groupby("imm2020_gm").imm2020_im.agg(["count", "mean", "min", "max"]).round(2)
    orden = ["Muy alto", "Alto", "Medio", "Bajo", "Muy bajo"]
    t = t.reindex([o for o in orden if o in t.index])
    t.to_csv(SALIDA / "marginacion_indice_por_grado.csv")
    RES["marginacion"] = {"media_por_grado": t["mean"].to_dict(),
                          "mayor_indice_menor_marginacion": bool(t["mean"].is_monotonic_increasing)}


def main() -> None:
    d = imputar()
    d = marcar_atipicos(d)
    d = mala_cosecha(d)
    panel_modelado(d)
    corte(d)
    cuadre_ca22_cordoba(d)
    marginacion()
    pd.DataFrame(NUEVAS).to_csv(PROCESSED / "diccionario_fase3.csv", index=False)
    guardar_json(RES, "panel_modelado_resumen.json")
    print({k: (v if not isinstance(v, dict) else list(v)[:6]) for k, v in RES.items()})


if __name__ == "__main__":
    main()
