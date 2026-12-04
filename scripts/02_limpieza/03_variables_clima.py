"""Variables climáticas por municipio-año (Fase 2, paso 4).

Decisiones de Arturo (sesión 2):
- Floración como experimento, tres ventanas que se comparan en los modelos:
    prim  primavera del calendario, 21 de marzo al 20 de junio
    mam   marzo a mayo (propuesta de Claude)
    fmam  febrero a mayo (ventana ampliada)
- Temperatura: tomar todo en cuenta. Además de las medias van el Tmax más alto y
  el Tmin más bajo, del año y de cada ventana.
- Días con Tmax > 30 °C: se incluyen, pero marcados como experimentales (prefijo
  "exp_" y marca en el diccionario) para medir cómo afectan al modelo y decidir
  después si se quitan.
- Los datos van tal cual: sin normalizar, estandarizar ni calcular anomalías.

Fuentes:
- TerraClimate (mensual, 106 municipios del panel, 1981-2025): fuente principal.
  Con datos mensuales, la ventana "prim" corta marzo y junio: esos meses entran
  ponderados por los días que caen dentro (marzo 11/31, junio 20/30). La lluvia se
  prorratea con ese peso (supone lluvia pareja dentro del mes) y las medias se
  ponderan por días. El "más alto" y "más bajo" usan los meses que tocan la
  ventana (en TerraClimate son extremos de medias mensuales, no de días).
- SMN (diario): solo existe donde hay estación, así que cubre pocos municipios.
  De ahí salen los días con Tmax > 30 °C y los extremos absolutos de un solo día.
  Un año o ventana de una estación cuenta solo si tiene >= 90 % de días válidos;
  los meses marcados como atípicos en 02_clima_municipal.py se excluyen. El valor
  del municipio es el promedio de sus estaciones válidas (columna smn_estaciones_*).

Salidas:
- data/processed/clima_municipio_anio.csv
- data/processed/diccionario_clima_municipio_anio.csv
- outputs/fase2/clima_variables_resumen.json
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from _comun import PROCESSED, RAW, SALIDA, guardar_json

sys.path.insert(0, str(Path(__file__).parent))
_c2 = importlib.import_module("02_clima_municipal")  # reutiliza la lectura y el control de calidad diario

VENTANAS = {
    "prim": ("Primavera del calendario, 21 de marzo al 20 de junio", (3, 21), (6, 20)),
    "mam": ("Marzo a mayo", (3, 1), (5, 31)),
    "fmam": ("Febrero a mayo", (2, 1), (5, 31)),
}
MIN_VALIDOS = 0.90
UMBRAL_CALOR = 30.0
# Revisión manual B1: extremos de un día contrastados con ERA5 (Open-Meteo). Los datos
# oficiales se conservan; solo se marcan.
EXTREMOS_REVISADOS = [
    # clave, cvegeo, fecha, variable, valor SMN, ERA5 ese día, Daymet V4 ese día (1 km), contexto, veredicto
    # Daymet: data/raw/clima/daymet/ (API de píxel único, sesión 4). Contexto: investigación en
    # docs/referencias/INVESTIGACION_FUENTES_LLM_sesion4.md (DOF, boletines de CONAGUA)
    (30008, "30010", "2004-12-28", "TMIN", -7.0, "enfriamiento, mín 4.3 °C (la rejilla suaviza heladas de altura)",
     "0.3 °C, la semana más fría", "Declaratoria de emergencia por frente frío en Altotonga y Atzalan con fecha 29-dic-2004 (Sistema de Consulta de Declaratorias)", "plausible"),
    (30008, "30010", "2004-12-29", "TMIN", -7.0, "enfriamiento, mín 4.3 °C (la rejilla suaviza heladas de altura)",
     "0.3 °C, la semana más fría", "Declaratoria de emergencia por frente frío en Altotonga y Atzalan con fecha 29-dic-2004 (Sistema de Consulta de Declaratorias)", "plausible"),
    (30012, "30023", "2010-11-06", "TMIN", -4.0, "día más frío del periodo en ERA5 (2.1 °C)",
     "-0.5 °C, el día más frío de la ventana", "Frente frío 7 (boletín CONAGUA 298-10), heladas 5-7 nov", "plausible"),
    (30148, "30003", "2013-04-19", "TMAX", 48.0, "30.2 °C, entra un frente (el 18 fue 39.1 °C)",
     "37.8 °C (el 18 también 37.8)", "Surada antes del frente frío 39; ningún aviso de récord. Probable 38 mal capturado",
     "dudoso"),
]
RES: dict = {}
DIC: list[dict] = []


def dic(var, fuente, unidad, definicion, experimental=False):
    DIC.append({"variable": var, "fuente": fuente, "unidad": unidad, "definicion": definicion,
                "experimental": int(experimental)})


def peso_mes(anio: int, mes: int, ini: tuple, fin: tuple) -> float:
    """Fracción de los días del mes que caen dentro de la ventana [ini, fin]."""
    dias = pd.Period(f"{anio}-{mes:02d}", "M").days_in_month
    a = pd.Timestamp(anio, *ini)
    b = pd.Timestamp(anio, *fin)
    m0, m1 = pd.Timestamp(anio, mes, 1), pd.Timestamp(anio, mes, dias)
    dentro = (min(b, m1) - max(a, m0)).days + 1
    return max(dentro, 0) / dias


# TerraClimate -------------------------------------------------------------------
def terraclimate() -> pd.DataFrame:
    tc = pd.read_csv(PROCESSED / "clima_tc_municipio_mes.csv", dtype={"cvegeo": str})
    tc["dias"] = pd.to_datetime(dict(year=tc.anio, month=tc.mes, day=1)).dt.days_in_month
    g = tc.groupby(["cvegeo", "anio"])
    wavg = lambda v: (tc[v] * tc.dias).groupby([tc.cvegeo, tc.anio]).sum() / g.dias.sum()  # noqa: E731
    a = pd.DataFrame({
        "ppt_anual": g.ppt.sum(),
        "tmax_media_anual": wavg("tmax"),
        "tmax_max_anual": g.tmax.max(),
        "tmin_media_anual": wavg("tmin"),
        "tmin_min_anual": g.tmin.min(),
        "pet_anual": g.pet.sum(),
        "def_anual": g["def"].sum(),
        "pdsi_media_anual": wavg("pdsi"),
        "pdsi_min_anual": g.pdsi.min(),
        "vpd_media_anual": wavg("vpd"),
        "vpd_max_anual": g.vpd.max(),
        "soil_media_anual": wavg("soil"),
        "soil_min_anual": g.soil.min(),
    })
    F = "TerraClimate"
    dic("ppt_anual", F, "mm", "Lluvia total del año")
    dic("tmax_media_anual", F, "°C", "Tmax media del año (meses ponderados por días)")
    dic("tmax_max_anual", F, "°C", "Tmax más alta del año: la del mes más cálido")
    dic("tmin_media_anual", F, "°C", "Tmin media del año (meses ponderados por días)")
    dic("tmin_min_anual", F, "°C", "Tmin más baja del año: la del mes más frío")
    dic("pet_anual", F, "mm", "Evapotranspiración de referencia total del año")
    dic("def_anual", F, "mm", "Déficit hídrico climático total del año")
    dic("pdsi_media_anual", F, "índice", "PDSI medio del año (negativo = sequía)")
    dic("pdsi_min_anual", F, "índice", "PDSI más bajo del año (mes más seco)")
    dic("vpd_media_anual", F, "kPa", "Déficit de presión de vapor medio del año")
    dic("vpd_max_anual", F, "kPa", "Déficit de presión de vapor más alto del año")
    dic("soil_media_anual", F, "mm", "Humedad del suelo media del año")
    dic("soil_min_anual", F, "mm", "Humedad del suelo más baja del año")

    for w, (desc, ini, fin) in VENTANAS.items():
        p = np.array([peso_mes(an, me, ini, fin) for an, me in zip(tc.anio, tc.mes)])
        t = tc.assign(p=p, pd_=p * tc.dias)[p > 0]
        gw = t.groupby(["cvegeo", "anio"])
        wv = lambda v: (t[v] * t.pd_).groupby([t.cvegeo, t.anio]).sum() / gw.pd_.sum()  # noqa: E731,B023
        a[f"ppt_{w}"] = (t.ppt * t.p).groupby([t.cvegeo, t.anio]).sum()
        a[f"tmax_media_{w}"] = wv("tmax")
        a[f"tmax_max_{w}"] = gw.tmax.max()
        a[f"tmin_media_{w}"] = wv("tmin")
        a[f"tmin_min_{w}"] = gw.tmin.min()
        a[f"def_{w}"] = (t["def"] * t.p).groupby([t.cvegeo, t.anio]).sum()
        a[f"pdsi_min_{w}"] = gw.pdsi.min()
        nota = " (marzo y junio prorrateados por días)" if w == "prim" else ""
        dic(f"ppt_{w}", F, "mm", f"Lluvia total, {desc}{nota}")
        dic(f"tmax_media_{w}", F, "°C", f"Tmax media, {desc}")
        dic(f"tmax_max_{w}", F, "°C", f"Tmax más alta entre los meses que tocan la ventana, {desc}")
        dic(f"tmin_media_{w}", F, "°C", f"Tmin media, {desc}")
        dic(f"tmin_min_{w}", F, "°C", f"Tmin más baja entre los meses que tocan la ventana, {desc}")
        dic(f"def_{w}", F, "mm", f"Déficit hídrico total, {desc}{nota}")
        dic(f"pdsi_min_{w}", F, "índice", f"PDSI más bajo, {desc}")
    return a


# SMN ----------------------------------------------------------------------------
def smn_diario(cves: set[str]) -> pd.DataFrame:
    est = pd.read_csv(PROCESSED / "smn_estaciones.csv", dtype={"cvegeo": str})
    est = est[est.cvegeo.isin(cves)]
    atip = pd.read_csv(PROCESSED / "smn_estacion_mes.csv",
                       usecols=["clave", "anio", "mes", "atipico_tmax", "atipico_tmin"])
    atip = atip[atip.atipico_tmax | atip.atipico_tmin].set_index(["clave", "anio", "mes"])
    partes = []
    for clave, cve in zip(est.clave, est.cvegeo):
        _, d = _c2.leer_estacion(RAW / "clima/smn_diarios" / f"dia{clave}.txt")
        d = d[(d.FECHA >= "1981-01-01") & (d.FECHA <= "2025-12-31")].copy()
        if d.empty:
            continue
        for v, (lo, hi) in _c2.LIM.items():
            d.loc[(d[v] < lo) | (d[v] > hi), v] = np.nan
        inv = d.TMAX < d.TMIN
        d.loc[inv, ["TMAX", "TMIN"]] = np.nan
        d["anio"], d["mes"] = d.FECHA.dt.year, d.FECHA.dt.month
        clave_mes = pd.MultiIndex.from_arrays([np.full(len(d), clave), d.anio, d.mes])
        if len(atip):
            fl = atip.reindex(clave_mes)
            d.loc[fl.atipico_tmax.fillna(False).to_numpy(bool), "TMAX"] = np.nan
            d.loc[fl.atipico_tmin.fillna(False).to_numpy(bool), "TMIN"] = np.nan
        d["clave"], d["cvegeo"] = clave, cve
        partes.append(d[["clave", "cvegeo", "FECHA", "anio", "TMAX", "TMIN"]])
    return pd.concat(partes, ignore_index=True)


def resumir_smn(d: pd.DataFrame, etiqueta: str, dias_periodo) -> pd.DataFrame:
    """Por estación-año: días > 30 °C y extremos absolutos, si hay >= 90 % de días válidos."""
    g = d.groupby(["clave", "cvegeo", "anio"])
    r = pd.DataFrame({"n_tmax": g.TMAX.count(), "n_tmin": g.TMIN.count(),
                      "dias30": g.TMAX.apply(lambda s: int((s > UMBRAL_CALOR).sum())),
                      "tmax_abs": g.TMAX.max(), "tmin_abs": g.TMIN.min()}).reset_index()
    total = r.anio.map(dias_periodo)
    ok_max = r.n_tmax >= MIN_VALIDOS * total
    ok_min = r.n_tmin >= MIN_VALIDOS * total
    r.loc[~ok_max, ["dias30", "tmax_abs"]] = np.nan
    r.loc[~ok_min, "tmin_abs"] = np.nan
    m = r.groupby(["cvegeo", "anio"]).agg(
        dias30=("dias30", "mean"), tmax_abs=("tmax_abs", "mean"), tmin_abs=("tmin_abs", "mean"),
        estaciones=("dias30", "count"))
    return m.rename(columns={"dias30": f"exp_smn_dias_tmax30_{etiqueta}",
                             "tmax_abs": f"smn_tmax_abs_{etiqueta}",
                             "tmin_abs": f"smn_tmin_abs_{etiqueta}",
                             "estaciones": f"smn_estaciones_{etiqueta}"})


def smn(cves: set[str]) -> pd.DataFrame:
    d = smn_diario(cves)
    anios = range(1981, 2026)
    salida = [resumir_smn(d, "anual", {a: 366 if pd.Timestamp(a, 12, 31).day_of_year == 366 else 365
                                       for a in anios})]
    F = "SMN (estaciones)"
    dic("exp_smn_dias_tmax30_anual", F, "días",
        "EXPERIMENTAL. Días del año con Tmax > 30 °C, promedio de las estaciones del municipio", True)
    dic("smn_tmax_abs_anual", F, "°C", "Tmax más alta de un solo día en el año (promedio entre estaciones)")
    dic("smn_tmin_abs_anual", F, "°C", "Tmin más baja de un solo día en el año (promedio entre estaciones)")
    dic("smn_estaciones_anual", F, "estaciones", "Estaciones con >= 90 % de días válidos de Tmax en el año")
    for w, (desc, ini, fin) in VENTANAS.items():
        dw = d[[(pd.Timestamp(a, *ini) <= f <= pd.Timestamp(a, *fin)) for a, f in zip(d.anio, d.FECHA)]]
        largo = {a: (pd.Timestamp(a, *fin) - pd.Timestamp(a, *ini)).days + 1 for a in anios}
        salida.append(resumir_smn(dw, w, largo))
        dic(f"exp_smn_dias_tmax30_{w}", F, "días", f"EXPERIMENTAL. Días con Tmax > 30 °C, {desc}", True)
        dic(f"smn_tmax_abs_{w}", F, "°C", f"Tmax más alta de un solo día, {desc}")
        dic(f"smn_tmin_abs_{w}", F, "°C", f"Tmin más baja de un solo día, {desc}")
        dic(f"smn_estaciones_{w}", F, "estaciones", f"Estaciones con >= 90 % de días válidos de Tmax, {desc}")
    return pd.concat(salida, axis=1)


def marcar_extremos(c: pd.DataFrame) -> pd.DataFrame:
    """B1: lista de extremos revisados y marca municipio-año del que se juzgó dudoso."""
    ex = pd.DataFrame(EXTREMOS_REVISADOS, columns=["clave", "cvegeo", "fecha", "variable", "valor_smn",
                                                   "era5", "daymet", "contexto", "veredicto"])
    ex["anio"] = pd.to_datetime(ex.fecha).dt.year
    ex["municipio_en_panel"] = ex.cvegeo.isin(set(c.cvegeo))
    ex.to_csv(SALIDA / "smn_extremos_revisados.csv", index=False, encoding="utf-8")
    dud = set(zip(ex.loc[ex.veredicto == "dudoso", "cvegeo"], ex.loc[ex.veredicto == "dudoso", "anio"]))
    c["smn_extremo_dudoso"] = [int((cv, a) in dud) for cv, a in zip(c.cvegeo, c.anio)]
    dic("smn_extremo_dudoso", "SMN, ERA5 y Daymet (revisión manual B1)", "0/1",
        "1 si en el año hay un extremo de un día del SMN que ERA5 y Daymet desmienten (San Juanillo, Acayucan, "
        "19-abr-2013, Tmax 48 °C; afecta smn_tmax_abs del año, mam y fmam). El dato no se borra. "
        "Lista completa en outputs/fase2/smn_extremos_revisados.csv")
    RES["extremos_revisados"] = ex[["clave", "fecha", "variable", "valor_smn", "veredicto"]].astype(str).to_dict("records")
    return c


def main() -> None:
    a = terraclimate()
    cves = set(a.index.get_level_values("cvegeo"))
    s = smn(cves)
    c = a.join(s, how="left").reset_index()
    for col in [x for x in c.columns if x.startswith("smn_estaciones_")]:
        c[col] = c[col].fillna(0).astype(int)
    c = marcar_extremos(c)
    mun = pd.read_csv(PROCESSED / "municipios_cafetaleros.csv", dtype={"cvegeo": str})
    c = c.merge(mun[["cvegeo", "municipio", "cafetalero_10"]], on="cvegeo", how="left")
    lead = ["cvegeo", "municipio", "cafetalero_10", "anio"]
    c = c[lead + [x for x in c.columns if x not in lead]].sort_values(["cvegeo", "anio"])
    c.to_csv(PROCESSED / "clima_municipio_anio.csv", index=False, float_format="%.4f", encoding="utf-8")

    d = pd.DataFrame(DIC)
    d = pd.concat([pd.DataFrame([
        {"variable": "cvegeo", "fuente": "INEGI", "unidad": "", "definicion": "Clave geoestadística municipal", "experimental": 0},
        {"variable": "municipio", "fuente": "INEGI", "unidad": "", "definicion": "Nombre oficial", "experimental": 0},
        {"variable": "cafetalero_10", "fuente": "SIAP", "unidad": "0/1", "definicion": "Municipio con cosecha de café en >= 10 años de 2003-2025", "experimental": 0},
        {"variable": "anio", "fuente": "", "unidad": "año", "definicion": "Año calendario", "experimental": 0}]), d])
    d.to_csv(PROCESSED / "diccionario_clima_municipio_anio.csv", index=False, encoding="utf-8")

    caf = c[(c.cafetalero_10 == 1) & c.anio.between(2003, 2025)]
    exp = [x for x in c.columns if x.startswith("exp_")]
    RES["renglones"] = int(len(c))
    RES["columnas"] = int(len(c.columns))
    RES["experimentales"] = exp
    RES["ventanas"] = {w: v[0] for w, v in VENTANAS.items()}
    RES["tc_faltantes"] = int(c[[x for x in a.columns]].isna().sum().sum())
    RES["cafetaleros_2003_2025"] = {
        "renglones": int(len(caf)),
        "municipios_con_dias30_algun_anio": int(caf.groupby("cvegeo")["exp_smn_dias_tmax30_anual"].apply(
            lambda s: s.notna().any()).sum()),
        "renglones_con_dias30_anual": int(caf["exp_smn_dias_tmax30_anual"].notna().sum()),
        **{f"renglones_con_dias30_{w}": int(caf[f"exp_smn_dias_tmax30_{w}"].notna().sum()) for w in VENTANAS},
    }
    cols = ["ppt_anual", "tmax_max_anual", "tmin_min_anual", "ppt_prim", "ppt_mam", "ppt_fmam",
            "tmax_max_prim", "tmax_max_mam", "tmax_max_fmam", "exp_smn_dias_tmax30_anual",
            "smn_tmax_abs_anual", "smn_tmin_abs_anual"]
    RES["descriptivos_cafetaleros_2003_2025"] = caf[cols].describe().round(2).to_dict()
    guardar_json(RES, "clima_variables_resumen.json")
    print({k: v for k, v in RES.items() if k != "descriptivos_cafetaleros_2003_2025"})


if __name__ == "__main__":
    main()
