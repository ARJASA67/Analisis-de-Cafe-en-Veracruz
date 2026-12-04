"""Clima por municipio: TerraClimate (fuente principal) y SMN (validación).

1. TerraClimate, 8 variables mensuales 1981-2025, malla de ~4 km (1/24°).
   Cada municipio recibe el promedio de las celdas que lo tocan, ponderado por el
   área de la celda que cae dentro del polígono (así los municipios chicos, que
   pueden no contener ningún centro de celda, también reciben valor). Las celdas
   sin dato (mar) no cuentan.
2. SMN, estaciones diarias. Control de calidad diario (valores imposibles se
   anulan) y agregación mensual: lluvia total, Tmax y Tmin medias y días con
   Tmax > 30 °C. Un mes cuenta solo si le faltan 3 días o menos.
   Se lee en UTF-8 (en la Fase 1 se leyó en latin-1 y por eso la situación de
   la estación salía vacía).
3. Validación: cada estación con >= 70 % de días 2003-2025 contra la celda de
   TerraClimate que la contiene (correlación, sesgo y error medio absoluto
   mensuales) y, para municipios cafetaleros con estación, el promedio de sus
   estaciones contra el promedio municipal de TerraClimate. La estación 30340
   (Naranjos) queda fuera de la validación (revisión manual B2).

Salidas:
- data/processed/clima_tc_municipio_mes.csv (106 municipios del panel × 540 meses)
- data/processed/smn_estaciones.csv (catálogo limpio con municipio INEGI)
- data/processed/smn_estacion_mes.csv
- outputs/fase2/clima_validacion_estaciones.csv, clima_validacion_municipios.csv,
  clima_resumen.json
"""
from __future__ import annotations

import io
import re

import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr
from shapely.geometry import box

from _comun import PROCESSED, RAW, SALIDA, guardar_json

VARS = ["ppt", "tmax", "tmin", "pet", "def", "pdsi", "vpd", "soil"]
CRS_AREA = "EPSG:6372"  # Mexico ITRF2008 / LCC, conserva áreas razonablemente
RES: dict = {}

# Límites físicos para el control de calidad diario del SMN
LIM = {"PRECIP": (0, 500), "TMAX": (-5, 50), "TMIN": (-15, 40)}
MAX_FALTANTES = 3
# Revisión manual B2: Naranjos (30340) frente a ERA5 marca +4 °C de Tmax hasta 2011 y +10 °C
# desde 2012 (salto de instrumento) y Tmin con r = 0.46. Naranjos Amatlán no es cafetalero.
# Se queda en el catálogo y en smn_estacion_mes, pero no entra a la validación.
EXCLUIR_VALIDACION = {30340: "salto de instrumento frente a ERA5 (+4 °C hasta 2011, +10 °C desde 2012); municipio no cafetalero"}


# 1. TerraClimate -----------------------------------------------------------------
def cargar_tc(var: str) -> xr.DataArray:
    archivos = sorted((RAW / "clima/terraclimate" / var).glob("*.nc"))
    partes = []
    for a in archivos:
        with xr.open_dataset(a) as ds:
            x = ds[list(ds.data_vars)[0]].load()
        assert x.sizes["time"] == 12, f"{a.name} no trae 12 meses"
        partes.append(x)
    return xr.concat(partes, dim="time").rename(var)


def pesos_celdas(muni: gpd.GeoDataFrame, lat: np.ndarray, lon: np.ndarray) -> pd.DataFrame:
    """Fracción de cada celda dentro de cada municipio (por área)."""
    dlat, dlon = abs(lat[1] - lat[0]), abs(lon[1] - lon[0])
    ii, jj = np.meshgrid(np.arange(len(lat)), np.arange(len(lon)), indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    celdas = gpd.GeoDataFrame(
        {"i": ii, "j": jj},
        geometry=[box(lon[j] - dlon / 2, lat[i] - dlat / 2, lon[j] + dlon / 2, lat[i] + dlat / 2)
                  for i, j in zip(ii, jj)], crs="EPSG:4326")
    # Solo celdas cercanas a los municipios del panel
    celdas = celdas[celdas.intersects(muni.union_all().buffer(0.1))]
    inter = gpd.overlay(celdas.to_crs(CRS_AREA), muni[["cvegeo", "geometry"]].to_crs(CRS_AREA),
                        how="intersection", keep_geom_type=True)
    inter["area"] = inter.area
    return inter[["cvegeo", "i", "j", "area"]]


def tc_municipal(muni: gpd.GeoDataFrame) -> tuple[pd.DataFrame, dict]:
    datos = {v: cargar_tc(v) for v in VARS}
    ref = datos["ppt"]
    lat, lon = ref.lat.values, ref.lon.values
    w = pesos_celdas(muni, lat, lon)
    tiempos = pd.to_datetime(ref.time.values)
    salida = []
    for cve, g in w.groupby("cvegeo"):
        fila = {"cvegeo": cve, "anio": tiempos.year, "mes": tiempos.month}
        for v, x in datos.items():
            vals = x.values[:, g.i.values, g.j.values]  # (tiempo, celdas)
            pes = np.where(np.isnan(vals), 0, g.area.values)
            with np.errstate(invalid="ignore"):
                fila[v] = np.nansum(vals * pes, axis=1) / pes.sum(axis=1)
        salida.append(pd.DataFrame(fila))
    tc = pd.concat(salida, ignore_index=True)
    n_celdas = w.groupby("cvegeo").size()
    RES["tc"] = {"meses": len(tiempos), "desde": str(tiempos[0].date()), "hasta": str(tiempos[-1].date()),
                 "municipios": int(tc.cvegeo.nunique()),
                 "celdas_por_municipio": n_celdas.describe().round(1).to_dict(),
                 "faltantes": {v: int(tc[v].isna().sum()) for v in VARS}}
    return tc, datos


# 2. SMN --------------------------------------------------------------------------
def leer_estacion(f) -> tuple[dict, pd.DataFrame]:
    txt = f.read_text(encoding="utf-8")
    meta = {}
    for k, nombre in (("ESTACIÓN", "clave"), ("NOMBRE", "nombre"), ("MUNICIPIO", "municipio_smn"),
                      ("SITUACIÓN", "situacion"), ("LATITUD", "lat"), ("LONGITUD", "lon"),
                      ("ALTITUD", "altitud_m")):
        m = re.search(rf"^\s*{k}\s*:\s*(.*)$", txt, flags=re.M)
        meta[nombre] = m.group(1).strip() if m else ""
    for k in ("lat", "lon", "altitud_m"):
        meta[k] = pd.to_numeric(re.sub(r"[^\d\.\-]", "", meta[k]), errors="coerce")
    meta["clave"] = int(f.stem[3:])
    cuerpo = txt[txt.find("FECHA"):]
    d = pd.read_csv(io.StringIO(cuerpo), sep=r"\s+", na_values=["NULO", "Nulo"], skiprows=[1],
                    on_bad_lines="skip")
    d["FECHA"] = pd.to_datetime(d["FECHA"], format="%Y-%m-%d", errors="coerce")
    d = d.dropna(subset=["FECHA"]).drop_duplicates("FECHA")
    for v in ("PRECIP", "TMAX", "TMIN"):
        d[v] = pd.to_numeric(d.get(v), errors="coerce")
    return meta, d[["FECHA", "PRECIP", "TMAX", "TMIN"]]


def marcar_atipicos(sm: pd.DataFrame, z_max: float = 5.0) -> None:
    """Marca meses atípicos contra la climatología de la propia estación en ese mes.

    z robusto = (x - mediana) / (1.4826 · MAD), por estación y mes del año. La lluvia
    se compara en log(1 + mm) porque es muy asimétrica. Además, una Tmax media
    mensual mayor a 45 °C se marca siempre (no ocurre en Veracruz). No se borra
    nada: la columna atipico_<var> permite excluirlos.
    """
    for v in ("ppt", "tmax", "tmin"):
        x = np.log1p(sm[v]) if v == "ppt" else sm[v]
        g = x.groupby([sm.clave, sm.mes])
        med = g.transform("median")
        mad = (x - med).abs().groupby([sm.clave, sm.mes]).transform("median") * 1.4826
        z = (x - med) / mad.replace(0, np.nan)
        sm[f"atipico_{v}"] = (z.abs() > z_max).fillna(False)
    sm["atipico_tmax"] |= sm.tmax > 45


def smn(muni: gpd.GeoDataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    metas, meses, qc = [], [], {"fuera_de_rango": 0, "tmax_menor_que_tmin": 0, "dias": 0}
    for f in sorted((RAW / "clima/smn_diarios").glob("dia*.txt")):
        meta, d = leer_estacion(f)
        qc["dias"] += len(d)
        for v, (lo, hi) in LIM.items():
            mal = d[v].notna() & ((d[v] < lo) | (d[v] > hi))
            qc["fuera_de_rango"] += int(mal.sum())
            d.loc[mal, v] = np.nan
        inv = d.TMAX.notna() & d.TMIN.notna() & (d.TMAX < d.TMIN)
        qc["tmax_menor_que_tmin"] += int(inv.sum())
        d.loc[inv, ["TMAX", "TMIN"]] = np.nan
        d["mes"] = d.FECHA.dt.to_period("M")
        g = d.groupby("mes")
        m = pd.DataFrame({
            "dias_ppt": g.PRECIP.count(), "ppt": g.PRECIP.sum(min_count=1),
            "dias_tmax": g.TMAX.count(), "tmax": g.TMAX.mean(),
            "dias_tmin": g.TMIN.count(), "tmin": g.TMIN.mean(),
            "dias_tmax_30": g.TMAX.apply(lambda s: int((s > 30).sum())),
        })
        dias_mes = m.index.days_in_month
        for v in ("ppt", "tmax", "tmin"):
            m.loc[m[f"dias_{v}"] < dias_mes - MAX_FALTANTES, v] = np.nan
        m.loc[m.dias_tmax < dias_mes - MAX_FALTANTES, "dias_tmax_30"] = np.nan
        m = m.reset_index()
        m.insert(0, "clave", meta["clave"])
        meses.append(m)
        p = d[(d.FECHA >= "2003-01-01") & (d.FECHA <= "2025-12-31")]
        dias = (pd.Timestamp("2025-12-31") - pd.Timestamp("2003-01-01")).days + 1
        meta.update({"primer_dato": d.FECHA.min().date(), "ultimo_dato": d.FECHA.max().date(),
                     **{f"pct_{v.lower()}_2003_2025": round(100 * p[v].notna().sum() / dias, 1)
                        for v in ("PRECIP", "TMAX", "TMIN")}})
        metas.append(meta)
    e = pd.DataFrame(metas)
    g = gpd.GeoDataFrame(e, geometry=gpd.points_from_xy(e.lon, e.lat), crs="EPSG:4326")
    g = gpd.sjoin(g, muni[["cvegeo", "municipio", "geometry"]], how="left", predicate="within")
    e = pd.DataFrame(g.drop(columns=["geometry", "index_right"]))
    e["util_70"] = (e.pct_precip_2003_2025 >= 70) & (e.pct_tmax_2003_2025 >= 70)
    sm = pd.concat(meses, ignore_index=True)
    sm["anio"], sm["mes"] = sm.mes.dt.year, sm.mes.dt.month
    marcar_atipicos(sm)
    RES["smn"] = {"estaciones": int(len(e)), "situacion": e.situacion.value_counts().to_dict(),
                  "meses_atipicos": {v: int(sm[f"atipico_{v}"].sum()) for v in ("ppt", "tmax", "tmin")},
                  "meses_atipicos_2003_2025": {v: int(sm.loc[sm.anio >= 2003, f"atipico_{v}"].sum())
                                               for v in ("ppt", "tmax", "tmin")},
                  "fuera_de_veracruz_o_sin_municipio": int(e.cvegeo.isna().sum()),
                  "utiles_70": int(e.util_70.sum()), "control_calidad_diario": qc,
                  "regla_mes_valido": f"faltan <= {MAX_FALTANTES} días"}
    return e, sm


# 3. Validación ---------------------------------------------------------------------
def metricas(a: pd.Series, b: pd.Series) -> dict:
    ok = a.notna() & b.notna()
    if ok.sum() < 24:
        return {"n": int(ok.sum())}
    a, b = a[ok], b[ok]
    return {"n": int(ok.sum()), "r": round(float(np.corrcoef(a, b)[0, 1]), 3),
            "sesgo": round(float((b - a).mean()), 2), "mae": round(float((b - a).abs().mean()), 2)}


def validar(e: pd.DataFrame, sm: pd.DataFrame, datos: dict, tc: pd.DataFrame,
            cafeteros: set[str]) -> None:
    sm = sm[(sm.anio >= 2003) & (sm.anio <= 2025)].copy()
    for v in ("ppt", "tmax", "tmin"):  # los meses atípicos no entran a la validación
        sm.loc[sm[f"atipico_{v}"], v] = np.nan
    ref = datos["ppt"]
    tiempos = pd.to_datetime(ref.time.values)
    t_idx = pd.MultiIndex.from_arrays([tiempos.year, tiempos.month], names=["anio", "mes"])
    e = e[~e.clave.astype(int).isin(EXCLUIR_VALIDACION)]
    RES["excluidas_de_validacion"] = {str(k): v for k, v in EXCLUIR_VALIDACION.items()}
    filas = []
    for _, est in e[e.util_70].iterrows():
        i = int(np.abs(ref.lat.values - est.lat).argmin())
        j = int(np.abs(ref.lon.values - est.lon).argmin())
        s = sm[sm.clave == est.clave].set_index(["anio", "mes"])
        fila = {"clave": est.clave, "nombre": est.nombre, "cvegeo": est.cvegeo, "municipio": est.municipio,
                "altitud_m": est.altitud_m, "cafetalero": est.cvegeo in cafeteros}
        for v in ("ppt", "tmax", "tmin"):
            celda = pd.Series(datos[v].values[:, i, j], index=t_idx)
            m = metricas(s[v].reindex(t_idx), celda)  # sesgo = TerraClimate - estación
            fila.update({f"{v}_{k}": x for k, x in m.items()})
        filas.append(fila)
    ve = pd.DataFrame(filas)
    ve.to_csv(SALIDA / "clima_validacion_estaciones.csv", index=False)

    # Municipio: promedio de estaciones útiles contra el promedio municipal de TerraClimate
    utiles = e.loc[e.util_70 & e.cvegeo.isin(cafeteros), ["clave", "cvegeo"]]
    sm_u = sm.merge(utiles, on="clave").groupby(["cvegeo", "anio", "mes"])[["ppt", "tmax", "tmin"]].mean()
    tcm = tc.set_index(["cvegeo", "anio", "mes"])
    filas = []
    for cve in utiles.cvegeo.unique():
        a, b = sm_u.loc[cve], tcm.loc[cve].reindex(sm_u.loc[cve].index)
        fila = {"cvegeo": cve, "estaciones": int((utiles.cvegeo == cve).sum())}
        for v in ("ppt", "tmax", "tmin"):
            fila.update({f"{v}_{k}": x for k, x in metricas(a[v], b[v]).items()})
        filas.append(fila)
    vm = pd.DataFrame(filas)
    vm.to_csv(SALIDA / "clima_validacion_municipios.csv", index=False)

    def resumen(df):
        return {v: {"mediana_r": round(float(df[f"{v}_r"].median()), 3),
                    "mediana_sesgo": round(float(df[f"{v}_sesgo"].median()), 2),
                    "mediana_mae": round(float(df[f"{v}_mae"].median()), 2)}
                for v in ("ppt", "tmax", "tmin") if f"{v}_r" in df}
    RES["validacion_estaciones"] = {"estaciones": int(len(ve)), **resumen(ve),
                                    "cafetaleras": {"estaciones": int(ve.cafetalero.sum()),
                                                    **resumen(ve[ve.cafetalero])}}
    RES["validacion_municipios_cafetaleros"] = {"municipios": int(len(vm)), **resumen(vm)}


def main() -> None:
    mg = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson").rename(columns={"nomgeo": "municipio"})
    panel = pd.read_csv(PROCESSED / "municipios_cafetaleros.csv", dtype={"cvegeo": str})
    cafeteros = set(panel.loc[panel.cafetalero_10 == 1, "cvegeo"])
    muni_panel = mg[mg.cvegeo.isin(panel.cvegeo)]

    tc, datos = tc_municipal(muni_panel)
    tc.to_csv(PROCESSED / "clima_tc_municipio_mes.csv", index=False, float_format="%.4f")

    e, sm = smn(mg)
    e.to_csv(PROCESSED / "smn_estaciones.csv", index=False)
    sm.to_csv(PROCESSED / "smn_estacion_mes.csv", index=False, float_format="%.3f")

    validar(e, sm, datos, tc, cafeteros)
    RES["cafetaleros_con_estacion_util"] = int(e.loc[e.util_70, "cvegeo"].isin(cafeteros).groupby(
        e.loc[e.util_70, "cvegeo"]).any().sum())
    guardar_json(RES, "clima_resumen.json")
    print(pd.Series(RES).to_string())


if __name__ == "__main__":
    main()
