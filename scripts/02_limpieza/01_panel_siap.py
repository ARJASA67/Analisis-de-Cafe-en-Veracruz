"""Panel de café de Veracruz municipio-año a partir del SIAP (cierre agrícola municipal).

Pasos:
1. Lee los 23 archivos anuales (latin-1) y homologa los tres juegos de encabezados:
   2015-2020 usan "Nomcultivo Sin Um" y 2003-2020 "Precio" en lugar de
   "Preciomediorural". Se filtra Veracruz (idestado 30) y café cereza (idcultivo
   5710000; es el único producto de café que reporta el SIAP en Veracruz).
2. Revisa la calidad fila por fila (no corrige, solo marca).
3. Suma riego y temporal por municipio-año. El rendimiento y el precio se
   recalculan con los totales (producción / cosechada y valor / producción),
   porque promediar los de cada modalidad los sesgaría.
4. Arma el panel balanceado: cada municipio que alguna vez reportó café por cada
   año 2003-2025. Si el SIAP no trae fila, el renglón queda con reporta_siap = 0 y
   las variables vacías (no se rellena con ceros: ausencia de reporte no es lo
   mismo que cero producción; la decisión se toma en la Fase 3).
   Revisión manual (sesión 3): A4 sembrada > 0 sin cosecha ni siniestro queda como
   faltante (siap_sin_cosecha_nulo); A3 Catemaco 2006-2008 se marca (atipico_revision);
   A5 Acatlán y Altotonga 2009 vienen en 0 en OBSERVACAFE y se marcan (obs_cero_dudoso).
5. Marca los municipios cafetaleros con 8, 10 y 12 años con cosecha (PRD 5.3).
6. Deflacta precio y valor a pesos de 2025 con el INPC anual de INEGI.

Salidas:
- data/processed/siap_cafe_veracruz_filas.csv: filas homologadas, por modalidad.
- data/processed/panel_cafe_municipio_anio.csv: el panel.
- data/processed/municipios_cafetaleros.csv: un renglón por municipio.
- outputs/fase2/siap_calidad_filas.csv y siap_panel_resumen.json.
"""
import geopandas as gpd
import numpy as np
import pandas as pd

from _comun import ANIOS, PROCESSED, RAW, SALIDA, UMBRALES, guardar_json, inpc_anual

REN = {"nomcultivo sin um": "nomcultivo", "precio": "preciomediorural"}
NUM = ["sembrada", "cosechada", "siniestrada", "volumenproduccion", "rendimiento",
       "preciomediorural", "valorproduccion"]
CAFE = "5710000"
CERO_DUDOSO = {"30002", "30010"}  # Acatlán y Altotonga, 2009 (revisión manual A5)
RES: dict = {}


def leer_siap() -> pd.DataFrame:
    partes = []
    for f in sorted((RAW / "siap").glob("Cierre_agricola_mun_*.csv")):
        d = pd.read_csv(f, encoding="latin-1", dtype=str, low_memory=False)
        d.columns = [c.strip().lower() for c in d.columns]
        d = d.rename(columns=REN)
        d = d[(d["idestado"].str.strip() == "30") & (d["idcultivo"].str.strip() == CAFE)].copy()
        for v in NUM:
            d[v] = pd.to_numeric(d[v].str.replace(",", "", regex=False), errors="coerce")
        partes.append(d)
    c = pd.concat(partes, ignore_index=True)
    c["anio"] = c["anio"].astype(int)
    c["cve_mun"] = c["idmunicipio"].astype(int)
    c["cvegeo"] = "30" + c["idmunicipio"].str.strip().str.zfill(3)
    c = c.rename(columns={"volumenproduccion": "produccion_t", "valorproduccion": "valor_pesos",
                          "preciomediorural": "precio_pesos_t", "sembrada": "sembrada_ha",
                          "cosechada": "cosechada_ha", "siniestrada": "siniestrada_ha",
                          "rendimiento": "rendimiento_t_ha"})
    cols = ["anio", "cvegeo", "cve_mun", "nommunicipio", "idddr", "nomddr", "nommodalidad",
            "sembrada_ha", "cosechada_ha", "siniestrada_ha", "produccion_t", "rendimiento_t_ha",
            "precio_pesos_t", "valor_pesos"]
    return c[cols].sort_values(["anio", "cve_mun", "nommodalidad"]).reset_index(drop=True)


def calidad(c: pd.DataFrame) -> None:
    """Marca filas con inconsistencias internas del SIAP. No modifica nada."""
    rend = c.produccion_t / c.cosechada_ha
    precio = c.valor_pesos / c.produccion_t
    reglas = {
        "faltantes_numericos": c[["sembrada_ha", "cosechada_ha", "produccion_t", "valor_pesos"]].isna().any(axis=1),
        "cosechada_mayor_que_sembrada": c.cosechada_ha > c.sembrada_ha + 0.01,
        "cosechada_mas_siniestrada_mayor_que_sembrada": c.cosechada_ha + c.siniestrada_ha > c.sembrada_ha + 0.01,
        "produccion_sin_cosecha": (c.produccion_t > 0) & (c.cosechada_ha == 0),
        "cosecha_sin_produccion": (c.cosechada_ha > 0) & (c.produccion_t == 0),
        "rendimiento_reportado_no_cuadra_1pct": (c.cosechada_ha > 0)
        & ((rend - c.rendimiento_t_ha).abs() > 0.01 * rend.abs() + 0.01),
        "precio_reportado_no_cuadra_1pct": (c.produccion_t > 0)
        & ((precio - c.precio_pesos_t).abs() > 0.01 * precio.abs() + 1),
        "sin_cosecha_ni_siniestro": (c.cosechada_ha == 0) & (c.siniestrada_ha == 0) & (c.sembrada_ha > 0),
    }
    marcas = pd.DataFrame(reglas)
    marcas.insert(0, "fila", c.index)
    malas = c.join(marcas.drop(columns="fila"))[marcas.drop(columns="fila").any(axis=1)]
    malas.to_csv(SALIDA / "siap_calidad_filas.csv", index=False)
    RES["calidad_filas"] = {"filas_totales": int(len(c)),
                            **{k: int(v.sum()) for k, v in reglas.items()}}


def panel(c: pd.DataFrame, nombres: pd.DataFrame) -> pd.DataFrame:
    suma = ["sembrada_ha", "cosechada_ha", "siniestrada_ha", "produccion_t", "valor_pesos"]
    g = c.groupby(["cvegeo", "cve_mun", "anio"], as_index=False)[suma].sum(min_count=1)
    riego = (c[c.nommodalidad == "Riego"].groupby(["cvegeo", "anio"])["sembrada_ha"].sum()
             .rename("sembrada_riego_ha"))
    ddr = c.groupby(["cvegeo", "anio"])["nomddr"].first()
    g = g.join(riego, on=["cvegeo", "anio"]).join(ddr, on=["cvegeo", "anio"])
    g["sembrada_riego_ha"] = g.sembrada_riego_ha.fillna(0)
    g["reporta_siap"] = 1

    # Panel balanceado: todos los municipios que alguna vez reportaron × 2003-2025
    mun = g[["cvegeo", "cve_mun"]].drop_duplicates()
    base = mun.merge(pd.DataFrame({"anio": list(ANIOS)}), how="cross")
    p = base.merge(g.drop(columns="cve_mun"), on=["cvegeo", "anio"], how="left")
    p["reporta_siap"] = p.reporta_siap.fillna(0).astype(int)
    p = p.merge(nombres, on="cvegeo", how="left")

    # A4 (revisión manual): sembrada > 0 sin cosecha ni siniestro es falta de captura,
    # no cosecha cero. Todo lo que sale de la cosecha queda vacío.
    sin_cosecha = (p.sembrada_ha > 0) & (p.cosechada_ha == 0) & (p.siniestrada_ha == 0)
    p["siap_sin_cosecha_nulo"] = sin_cosecha.astype(int)
    p.loc[sin_cosecha, ["cosechada_ha", "siniestrada_ha", "produccion_t", "valor_pesos"]] = np.nan
    # A3: Catemaco 2006-2008 rinde 6 t/ha con cifras repetidas; OBSERVACAFE trae lo mismo.
    # Se conserva el dato y se marca.
    p["atipico_revision"] = ((p.cvegeo == "30032") & p.anio.between(2006, 2008)).astype(int)
    # A5: huecos del SIAP que OBSERVACAFE trae en 0 (los demás vienen "S/D"). El 0 no es
    # creíble (Altotonga produce ~5,000 t/año); siguen vacíos y se marcan.
    p["obs_cero_dudoso"] = (p.cvegeo.isin(CERO_DUDOSO) & (p.anio == 2009) & (p.reporta_siap == 0)).astype(int)
    RES["revision_manual"] = {"A4_renglones_sin_cosecha_nulo": int(sin_cosecha.sum()),
                              "A3_atipico_revision": int(p.atipico_revision.sum()),
                              "A5_obs_cero_dudoso": int(p.obs_cero_dudoso.sum())}

    con_cosecha = p.cosechada_ha > 0
    p["rendimiento_t_ha"] = np.where(con_cosecha, p.produccion_t / p.cosechada_ha, np.nan)
    p["precio_pesos_t"] = np.where(p.produccion_t > 0, p.valor_pesos / p.produccion_t, np.nan)
    p["pct_siniestrada"] = np.where(p.sembrada_ha > 0, 100 * p.siniestrada_ha / p.sembrada_ha, np.nan)
    p["pct_riego"] = np.where(p.sembrada_ha > 0, 100 * p.sembrada_riego_ha / p.sembrada_ha, np.nan)

    # Pesos constantes de 2025
    inpc = inpc_anual()
    factor = (inpc[2025] / inpc).rename("factor_pesos_2025")
    p = p.join(factor, on="anio")
    p["precio_real_2025_t"] = p.precio_pesos_t * p.factor_pesos_2025
    p["valor_real_2025"] = p.valor_pesos * p.factor_pesos_2025

    anios_cosecha = p[con_cosecha].groupby("cvegeo")["anio"].nunique()
    p["anios_con_cosecha"] = p.cvegeo.map(anios_cosecha).fillna(0).astype(int)
    for u in UMBRALES:
        p[f"cafetalero_{u}"] = (p.anios_con_cosecha >= u).astype(int)

    orden = ["cvegeo", "cve_mun", "municipio", "nomddr", "anio", "reporta_siap",
             "siap_sin_cosecha_nulo", "atipico_revision", "obs_cero_dudoso",
             "sembrada_ha", "sembrada_riego_ha", "pct_riego", "cosechada_ha", "siniestrada_ha",
             "pct_siniestrada", "produccion_t", "rendimiento_t_ha", "precio_pesos_t", "valor_pesos",
             "factor_pesos_2025", "precio_real_2025_t", "valor_real_2025", "anios_con_cosecha",
             *[f"cafetalero_{u}" for u in UMBRALES]]
    return p[orden].sort_values(["cve_mun", "anio"]).reset_index(drop=True)


def main() -> None:
    mg = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson")
    nombres = mg[["cvegeo", "nomgeo"]].rename(columns={"nomgeo": "municipio"})

    c = leer_siap()
    # Las claves del SIAP deben existir en el marco geoestadístico de INEGI
    faltan = set(c.cvegeo) - set(nombres.cvegeo)
    assert not faltan, f"claves SIAP sin polígono INEGI: {faltan}"
    c.to_csv(PROCESSED / "siap_cafe_veracruz_filas.csv", index=False, encoding="utf-8")
    calidad(c)

    p = panel(c, nombres)
    p.to_csv(PROCESSED / "panel_cafe_municipio_anio.csv", index=False, encoding="utf-8")

    m = (p.groupby(["cvegeo", "cve_mun", "municipio"], as_index=False)
         .agg(anios_con_cosecha=("anios_con_cosecha", "first"),
              anios_reportados=("reporta_siap", "sum"),
              primer_anio=("anio", lambda a: a[p.loc[a.index, "reporta_siap"] == 1].min()),
              ultimo_anio=("anio", lambda a: a[p.loc[a.index, "reporta_siap"] == 1].max()),
              produccion_total_t=("produccion_t", "sum"),
              **{f"cafetalero_{u}": (f"cafetalero_{u}", "first") for u in UMBRALES})
         .sort_values("produccion_total_t", ascending=False))
    m["pct_produccion_estatal"] = 100 * m.produccion_total_t / m.produccion_total_t.sum()
    m.to_csv(PROCESSED / "municipios_cafetaleros.csv", index=False, encoding="utf-8")

    # Resumen
    caf10 = p[p.cafetalero_10 == 1]
    RES["panel"] = {"renglones": int(len(p)), "municipios": int(p.cvegeo.nunique()),
                    "anios": [int(p.anio.min()), int(p.anio.max())],
                    "renglones_sin_reporte": int((p.reporta_siap == 0).sum()),
                    "municipio_anio_con_riego": int((p.sembrada_riego_ha > 0).sum())}
    RES["cafetaleros"] = {u: int(m[f"cafetalero_{u}"].sum()) for u in UMBRALES}
    RES["pct_produccion_estatal_cafetaleros_10"] = round(
        float(m.loc[m.cafetalero_10 == 1, "pct_produccion_estatal"].sum()), 2)
    RES["cafetaleros_10_huecos"] = {
        "renglones": int(len(caf10)),
        "sin_reporte": int((caf10.reporta_siap == 0).sum()),
        "municipios_con_algun_hueco": int(caf10.groupby("cvegeo").reporta_siap.min().eq(0).sum())}
    RES["umbral_sensibilidad"] = {
        "entran_con_8_no_con_10": m.loc[(m.cafetalero_8 == 1) & (m.cafetalero_10 == 0), "municipio"].tolist(),
        "salen_con_12": m.loc[(m.cafetalero_10 == 1) & (m.cafetalero_12 == 0), "municipio"].tolist()}
    anual = c.groupby("anio")[["produccion_t", "cosechada_ha"]].sum()
    pan = p.groupby("anio")[["produccion_t", "cosechada_ha"]].sum()
    RES["totales_filas_vs_panel_iguales"] = bool(np.allclose(anual.values, pan.values))
    guardar_json(RES, "siap_panel_resumen.json")
    print(pd.Series(RES).to_string())


if __name__ == "__main__":
    main()
