"""Verificación de la Fase 1: integridad, cobertura y primeros cuadres.

No modifica data/raw. Escribe resultados en outputs/fase1/:
- integridad_manifiesto.csv: cada archivo crudo contra su huella SHA-256
- siap_cafe_veracruz_por_anio.csv: totales de café de Veracruz por año
- siap_municipios_cafetaleros.csv: años con cosecha por municipio y umbrales 8/10/12
- cuadre_siap_vs_uv.csv: producción SIAP contra Observatorio UV 2003-2021
- smn_estaciones.csv: metadatos y completitud 2003-2025 de cada estación
- smn_cobertura_municipios.csv: estaciones útiles por municipio cafetalero
- resumen_verificacion.json: cifras que cita el documento de la fase
"""
from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import xarray as xr

from _descarga import MANIFIESTO, RAIZ, RAW, sha256

SALIDA = RAIZ / "outputs" / "fase1"
SALIDA.mkdir(parents=True, exist_ok=True)
RES: dict = {}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# 1. Integridad -------------------------------------------------------------------
def integridad() -> None:
    with open(MANIFIESTO, encoding="utf-8") as f:
        man = {r["archivo"]: r for r in csv.DictReader(f)}
    excluir = {"MANIFIESTO.csv", "clima/smn_claves_inexistentes.txt"}
    en_disco = {p.relative_to(RAW).as_posix() for p in RAW.rglob("*")
                if p.is_file() and not p.name.endswith(".tmp")} - excluir
    filas = []
    for rel in sorted(en_disco | set(man)):
        p = RAW / rel
        estado = ("sin registro" if rel not in man else "falta en disco" if not p.exists()
                  else "ok" if sha256(p) == man[rel]["sha256"] else "huella distinta")
        if estado == "ok" and p.suffix.lower() not in (".html", ".htm"):
            inicio = p.read_bytes()[:200].lstrip().lower()
            if inicio.startswith((b"<!doctype html", b"<html", b"\xef\xbb\xbf<!doctype")):
                estado = "es HTML (error del portal)"
        filas.append({"archivo": rel, "fuente": man.get(rel, {}).get("fuente", ""), "estado": estado})
    df = pd.DataFrame(filas)
    df.to_csv(SALIDA / "integridad_manifiesto.csv", index=False)
    RES["integridad"] = df["estado"].value_counts().to_dict()
    RES["archivos_por_fuente"] = df.groupby("fuente").size().to_dict()
    RES["bytes_total"] = int(sum((RAW / r).stat().st_size for r in en_disco))


# 2. SIAP -------------------------------------------------------------------------
REN = {"nomcultivo sin um": "nomcultivo", "precio": "preciomediorural", "valor": "valorproduccion"}
NUM = ["sembrada", "cosechada", "siniestrada", "volumenproduccion", "rendimiento",
       "preciomediorural", "valorproduccion"]


def siap_cafe() -> pd.DataFrame:
    partes, variantes = [], {}
    for f in sorted((RAW / "siap").glob("Cierre_agricola_mun_*.csv")):
        d = pd.read_csv(f, encoding="latin-1", dtype=str, low_memory=False)
        variantes.setdefault(",".join(d.columns), []).append(f.stem[-4:])
        d.columns = [c.strip().lower() for c in d.columns]
        d = d.rename(columns=REN)
        d = d[(d["idestado"].str.strip() == "30") & d["nomcultivo"].str.contains("caf", case=False)].copy()
        for v in NUM:
            d[v] = pd.to_numeric(d[v].str.replace(",", ""), errors="coerce")
        d["anio"] = d["anio"].astype(int)
        d["idmunicipio"] = d["idmunicipio"].astype(int)
        partes.append(d)
    c = pd.concat(partes, ignore_index=True)
    RES["siap_variantes_encabezado"] = {k[:60] + "...": v for k, v in variantes.items()}
    RES["siap_modalidades"] = c["nommodalidad"].unique().tolist()
    RES["siap_cultivo"] = c["nomcultivo"].unique().tolist()
    g = c.groupby("anio").agg(municipios=("idmunicipio", "nunique"), filas=("idmunicipio", "size"),
                              sembrada_ha=("sembrada", "sum"), cosechada_ha=("cosechada", "sum"),
                              produccion_t=("volumenproduccion", "sum"), valor_pesos=("valorproduccion", "sum"))
    g["rendimiento_t_ha"] = g.produccion_t / g.cosechada_ha
    g["precio_medio_pesos_t"] = g.valor_pesos / g.produccion_t
    g.round(3).to_csv(SALIDA / "siap_cafe_veracruz_por_anio.csv")
    RES["siap_anios"] = [int(g.index.min()), int(g.index.max())]
    RES["siap_produccion_t"] = {int(k): round(v) for k, v in g.produccion_t.items()}
    m = (c[c.cosechada > 0].groupby(["idmunicipio", "nommunicipio"])["anio"].nunique()
         .rename("anios_con_cosecha").reset_index())
    for u in (8, 10, 12):
        m[f"cafetalero_{u}"] = m.anios_con_cosecha >= u
    m.to_csv(SALIDA / "siap_municipios_cafetaleros.csv", index=False)
    RES["municipios_con_cafe_alguna_vez"] = int(c.idmunicipio.nunique())
    RES["municipios_cafetaleros_umbral"] = {u: int(m[f"cafetalero_{u}"].sum()) for u in (8, 10, 12)}
    # Filas duplicadas por municipio-año (riego y temporal se suman en la Fase 2)
    dup = c.groupby(["anio", "idmunicipio"]).size()
    RES["siap_municipio_anio_con_mas_de_una_fila"] = int((dup > 1).sum())
    return c


def cuadre_uv(c: pd.DataFrame) -> None:
    uv = pd.read_excel(RAW / "observatorio_uv/ver_mun_produccion_2003_2021.xlsx", header=None)
    cab = uv.iloc[2].tolist()
    uv = uv.iloc[3:].rename(columns=dict(enumerate(cab)))
    uv = uv[uv["Municipio"].notna() & (uv["Municipio"].astype(str).str.strip() != "")]
    largo = uv.melt(id_vars="Municipio", var_name="anio", value_name="uv_t")
    largo["anio"] = pd.to_numeric(largo["anio"], errors="coerce")
    largo = largo.dropna(subset=["anio"])
    largo["anio"] = largo["anio"].astype(int)
    largo["uv_t"] = pd.to_numeric(largo["uv_t"], errors="coerce")  # "S/D" -> NaN
    largo["clave"] = largo["Municipio"].map(norm)
    s = c.groupby(["anio", "nommunicipio"], as_index=False)["volumenproduccion"].sum()
    s["clave"] = s["nommunicipio"].map(norm)
    j = largo.merge(s, on=["anio", "clave"], how="outer", indicator=True)
    j = j[(j.anio >= 2003) & (j.anio <= 2021)]
    j["dif_rel"] = (j.uv_t - j.volumenproduccion) / j.volumenproduccion
    j.to_csv(SALIDA / "cuadre_siap_vs_uv_detalle.csv", index=False)
    ambos = j[j._merge == "both"].dropna(subset=["uv_t", "volumenproduccion"])
    t = ambos.groupby("anio").agg(siap_t=("volumenproduccion", "sum"), uv_t=("uv_t", "sum"),
                                  pares=("clave", "size"),
                                  pares_iguales=("dif_rel", lambda x: int((x.abs() < 0.005).sum())))
    t["dif_rel_total"] = (t.uv_t - t.siap_t) / t.siap_t
    t.round(4).to_csv(SALIDA / "cuadre_siap_vs_uv.csv")
    RES["cuadre_uv"] = {
        "pares_municipio_anio": int(len(ambos)),
        "pares_dentro_0.5pct": int((ambos.dif_rel.abs() < 0.005).sum()),
        "anios_total_dentro_0.5pct": int((t.dif_rel_total.abs() < 0.005).sum()),
        "anios_comparados": int(len(t)),
        "nombres_solo_en_uv": sorted(j[j._merge == "left_only"]["Municipio"].dropna().unique().tolist())[:20],
        "nombres_solo_en_siap": sorted(j[j._merge == "right_only"]["nommunicipio"].dropna().unique().tolist())[:20],
    }
    # Total estatal 2003 publicado por entidad (UV, compilado de SIAP) contra la suma municipal
    edo = pd.read_excel(RAW / "observatorio_uv/mex_edo_produccion_1980_2003.xlsx", header=None)
    cab = edo.iloc[2].tolist()
    fila = edo[edo[0].astype(str).str.contains("Veracruz", case=False)]
    serie = {int(a): float(v) for a, v in zip(cab[1:], fila.iloc[0, 1:])
             if pd.notna(a) and pd.notna(v) and str(a).replace(".0", "").isdigit()}
    comunes = sorted(set(serie) & set(RES["siap_produccion_t"]))
    RES["cuadre_estatal_uv"] = {a: {"estatal_uv": serie[a], "suma_mun_siap": RES["siap_produccion_t"][a],
                                    "dif_rel": round((RES["siap_produccion_t"][a] - serie[a]) / serie[a], 5)}
                                for a in comunes}


# 3. SMN --------------------------------------------------------------------------
def smn(muni: gpd.GeoDataFrame, cafeteros: set[int]) -> None:
    filas = []
    for f in sorted((RAW / "clima/smn_diarios").glob("dia*.txt")):
        txt = f.read_text(encoding="utf-8")  # los archivos del SMN vienen en UTF-8
        meta = {k: (re.search(rf"{k}\s*:\s*(.+)", txt) or [None, ""])[1].strip()
                for k in ("ESTACI.N", "NOMBRE", "MUNICIPIO", "SITUACI.N", "LATITUD", "LONGITUD", "ALTITUD")}
        cuerpo = txt[txt.find("FECHA"):]
        d = pd.read_csv(io.StringIO(cuerpo), sep=r"\s+", na_values=["NULO", "Nulo"], on_bad_lines="skip")
        d["FECHA"] = pd.to_datetime(d["FECHA"], format="%Y-%m-%d", errors="coerce")
        d = d.dropna(subset=["FECHA"])
        p = d[(d.FECHA >= "2003-01-01") & (d.FECHA <= "2025-12-31")]
        dias = (pd.Timestamp("2025-12-31") - pd.Timestamp("2003-01-01")).days + 1
        filas.append({
            "clave": int(f.stem[3:]), "nombre": meta["NOMBRE"], "municipio_smn": meta["MUNICIPIO"],
            "situacion": meta["SITUACI.N"],
            "lat": float(re.sub(r"[^\d\.\-]", "", meta["LATITUD"]) or np.nan),
            "lon": float(re.sub(r"[^\d\.\-]", "", meta["LONGITUD"]) or np.nan),
            "altitud_m": pd.to_numeric(re.sub(r"[^\d\.\-]", "", meta["ALTITUD"]), errors="coerce"),
            "primer_dato": d.FECHA.min(), "ultimo_dato": d.FECHA.max(),
            **{f"pct_{v.lower()}_2003_2025": round(100 * p[v].notna().sum() / dias, 1)
               for v in ("PRECIP", "TMAX", "TMIN") if v in p},
        })
    e = pd.DataFrame(filas)
    e.to_csv(SALIDA / "smn_estaciones.csv", index=False)
    g = gpd.GeoDataFrame(e, geometry=gpd.points_from_xy(e.lon, e.lat), crs="EPSG:4326")
    g = gpd.sjoin(g, muni[["cve_mun", "nomgeo", "geometry"]], how="left", predicate="within")
    util = g[(g.pct_precip_2003_2025 >= 70) & (g.pct_tmax_2003_2025 >= 70)]
    cob = (muni[["cve_mun", "nomgeo"]].assign(cafetalero=muni.cve_mun.isin(cafeteros))
           .merge(g.groupby("cve_mun").size().rename("estaciones_total"), on="cve_mun", how="left")
           .merge(util.groupby("cve_mun").size().rename("estaciones_utiles_70pct"), on="cve_mun", how="left")
           .fillna({"estaciones_total": 0, "estaciones_utiles_70pct": 0}))
    cob.to_csv(SALIDA / "smn_cobertura_municipios.csv", index=False)
    caf = cob[cob.cafetalero]
    RES["smn"] = {
        "estaciones": int(len(e)),
        "operando": int(e.situacion.str.contains("OPERANDO", case=False).sum()),
        "con_70pct_lluvia_y_tmax_2003_2025": int(len(util)),
        "municipios_cafetaleros": int(len(caf)),
        "cafetaleros_con_alguna_estacion": int((caf.estaciones_total > 0).sum()),
        "cafetaleros_con_estacion_util": int((caf.estaciones_utiles_70pct > 0).sum()),
        "cobertura_pedida_prd": cob[cob.nomgeo.map(norm).isin(
            [norm(x) for x in ("Coatepec", "Huatusco", "Córdoba", "Zongolica", "Atzalan")])]
            [["nomgeo", "estaciones_total", "estaciones_utiles_70pct"]].to_dict("records"),
    }


# 4. Mallas -----------------------------------------------------------------------
def mallas() -> None:
    tc = {}
    for var_dir in sorted((RAW / "clima/terraclimate").iterdir()):
        archivos = sorted(var_dir.glob("*.nc"))
        anios = [int(a.stem[-4:]) for a in archivos]
        # Cada archivo anual debe traer los 12 meses (la primera descarga solo traía diciembre)
        incompletos = []
        for a in archivos:
            with xr.open_dataset(a) as ds:
                if ds.sizes["time"] != 12:
                    incompletos.append(a.name)
        with xr.open_dataset(archivos[-1]) as ds:
            v = list(ds.data_vars)[0]
            x = ds[v]
            tc[var_dir.name] = {"archivos": len(archivos), "anios": [min(anios), max(anios)],
                                "archivos_sin_12_meses": len(incompletos),
                                "malla": [int(ds.sizes["lat"]), int(ds.sizes["lon"])],
                                "pct_celdas_sin_dato": round(float(x.isnull().mean()) * 100, 1),
                                "media_ultimo_anio": round(float(x.mean()), 2)}
    RES["terraclimate"] = tc
    unam = {d.name: len(list(d.glob("*.tif"))) for d in sorted((RAW / "clima/unam_uniatmos").iterdir())}
    RES["unam_capas_meses"] = unam


# 5. Socioeconómicos, mercado y eventos --------------------------------------------
def otros(cafeteros_nombres: set[str]) -> None:
    z = zipfile.ZipFile(RAW / "inegi_ca2022/ca_2022_upagro_csv.zip")
    a = pd.read_csv(io.BytesIO(z.read("conjunto_datos/ca2022_agr05.csv")), encoding="latin-1", low_memory=False)
    v = a[a.ENT_FED.astype(str).str.startswith("30") & a.CULTIVO.astype(str).str.contains("Caf", case=False)]
    est = v[v.NOM_MUN.isna()].iloc[0]
    mun = v[v.NOM_MUN.notna()].copy()
    mun["nombre"] = mun.NOM_MUN.str.replace(r"^\d{3}\s+", "", regex=True).map(norm)
    RES["ca2022_cafe_veracruz"] = {
        "up_con_cafe": int(est.UP_AGCA_PER), "sup_cosechada_ha": round(float(est.SUPCOS_AGCA_PER), 1),
        "produccion_t": round(float(est.TON_AGCA), 1), "municipios_con_fila": int(len(mun)),
        "cafetaleros_siap_presentes": int(len(cafeteros_nombres & set(mun.nombre))),
        "suma_municipal_t": round(float(mun.TON_AGCA.sum()), 1),
        "tablas_en_upagro": len([n for n in z.namelist() if n.startswith("conjunto_datos/ca2022_")]),
    }
    co = pd.read_excel(RAW / "conapo/IMM_2020.xlsx", sheet_name="IMM_2020")
    col_ent = [c for c in co.columns if "ENT" in str(c).upper()][0]
    RES["conapo_municipios_veracruz"] = int((pd.to_numeric(co[col_ent], errors="coerce") == 30).sum())
    it = zipfile.ZipFile(RAW / "inegi_censo2020/iter_30_cpv2020_csv.zip")
    nom = [n for n in it.namelist() if n.endswith("CSV20.csv") and "conjunto" in n][0]
    i = pd.read_csv(io.BytesIO(it.read(nom)), encoding="utf-8", usecols=["MUN", "LOC"], dtype=str)
    RES["iter_renglones_municipales"] = int(((i.LOC == "0000") & (i.MUN != "000")).sum())
    p = pd.read_excel(RAW / "mercado/banco_mundial/CMO-Historical-Data-Monthly_2026-11.xlsx",
                      sheet_name="Monthly Prices", header=None)
    cab = [str(x) for x in p.iloc[4].tolist()]  # en pandas 3, astype(str) conserva los NaN
    cols = {i: h for i, h in enumerate(cab) if "Coffee" in h}
    serie = p.iloc[6:, [0, *cols]].rename(columns={0: "mes", **cols})
    serie = serie[serie.mes.astype(str).str.match(r"\d{4}M\d{2}")]
    RES["banco_mundial_cafe"] = {h: {"desde": serie.mes.iloc[0], "hasta": serie.dropna(subset=[h]).mes.iloc[-1],
                                     "ultimo_usd_kg": float(serie.dropna(subset=[h])[h].iloc[-1])}
                                 for h in cols.values()}
    fx = pd.read_csv(RAW / "mercado/tipo_cambio/FRED_EXMXUS_mensual.csv")
    RES["tipo_cambio_mensual"] = [fx.iloc[0, 0], fx.iloc[-1, 0], float(fx.iloc[-1, 1])]
    cpi = pd.read_csv(RAW / "mercado/inflacion/FRED_MEXCPIALLMINMEI_mensual.csv")
    RES["inpc_mensual"] = [cpi.iloc[0, 0], cpi.iloc[-1, 0]]
    # Series con token (09_mercado_api.py): se toma el corte más reciente
    inegi = sorted((RAW / "mercado/inflacion").glob("INEGI_INPC_910392_mensual_corte_*.json"))
    if inegi:
        obs = json.loads(inegi[-1].read_text(encoding="utf-8"))["Series"][0]["OBSERVATIONS"]
        ip = pd.Series({pd.Period(o["TIME_PERIOD"].replace("/", "-"), "M"): float(o["OBS_VALUE"])
                        for o in obs if o["OBS_VALUE"]}).sort_index()
        cp = pd.Series(pd.to_numeric(cpi.iloc[:, 1], errors="coerce").values, index=pd.PeriodIndex(cpi.iloc[:, 0], freq="M"))
        # Distinta base (2Q jul 2018 vs 2015): se comparan las variaciones anuales
        comun = ip.index.intersection(cp.index)
        dif = (ip.pct_change(12)[comun] - cp.pct_change(12)[comun]).abs().dropna() * 100
        RES["inpc_inegi"] = {"archivo": inegi[-1].name, "desde": str(ip.index[0]), "hasta": str(ip.index[-1]),
                             "ultimo": ip.iloc[-1], "meses_comunes_fred": int(len(dif)),
                             "dif_max_inflacion_anual_pp": round(float(dif.max()), 3)}
    for serie, clave in (("SF17908", "fix_mensual_banxico"), ("SF43718", "fix_diario_banxico")):
        arch = sorted((RAW / "mercado/tipo_cambio").glob(f"BANXICO_FIX_{serie}_*_corte_*.json"))
        if not arch:
            continue
        dat = json.loads(arch[-1].read_text(encoding="utf-8"))["bmx"]["series"][0]["datos"]
        s = pd.Series({pd.to_datetime(d["fecha"], dayfirst=True): float(d["dato"].replace(",", ""))
                       for d in dat if d["dato"] not in ("N/E", "")}).sort_index()
        RES[clave] = {"archivo": arch[-1].name, "desde": str(s.index[0].date()), "hasta": str(s.index[-1].date()),
                      "n": int(len(s)), "ultimo": s.iloc[-1]}
        if serie == "SF17908":
            fm = pd.Series(fx.iloc[:, 1].values, index=pd.PeriodIndex(fx.iloc[:, 0], freq="M"))
            fm = pd.to_numeric(fm, errors="coerce")
            sm = s.copy()
            sm.index = sm.index.to_period("M")
            comun = sm.index.intersection(fm.dropna().index)
            rel = ((sm[comun] - fm[comun]) / fm[comun]).abs() * 100
            RES[clave].update({"meses_comunes_fred_h10": int(len(comun)),
                               "dif_media_vs_h10_pct": round(float(rel.mean()), 3),
                               "dif_max_vs_h10_pct": round(float(rel.max()), 3)})
    ev = RAW / "eventos/cenapred/Basehistorica_2000_a_2024.xlsx"
    if ev.exists():
        b = pd.read_excel(ev)
        col_edo = [c for c in b.columns if "Estado" in str(c)][0]
        ver = b[b[col_edo].astype(str).str.contains("Veracruz", case=False)]
        col_anio = [c for c in b.columns if str(c).startswith("A")][0]
        RES["cenapred_eventos_veracruz"] = {"total": int(len(ver)),
                                            "anios": [int(ver[col_anio].min()), int(ver[col_anio].max())]}


def main() -> None:
    integridad()
    c = siap_cafe()
    cuadre_uv(c)
    muni = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson")
    muni["cve_mun"] = muni["cve_mun"].astype(int)
    m = pd.read_csv(SALIDA / "siap_municipios_cafetaleros.csv")
    cafeteros = set(m.loc[m.cafetalero_10, "idmunicipio"])
    smn(muni, cafeteros)
    mallas()
    otros(set(m.loc[m.cafetalero_10, "nommunicipio"].map(norm)))
    (SALIDA / "resumen_verificacion.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(RES, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
