"""
Fase 4, extra G15 (parte 2): clima diario de ERA5-Land por municipio cafetalero y año.

TerraClimate es mensual: sus "extremos" son extremos de medias mensuales y no puede contar
días. Con las Tmax y Tmin diarias de ERA5-Land (0.1°, día en UTC-6, bajadas con
scripts/01_recoleccion/11_clima_era5land.py) se calculan, para cada celda y luego para el
municipio:

- Días con Tmax arriba de cada umbral (28 a 34 °C), para probar el umbral en 11b.
- Grados-día de crecimiento con base de 10 °C y tope de 30 °C (método modificado:
  Tmax topada en 30 y Tmin con piso de 10; ((Tmax* + Tmin*) / 2 - 10)+).
- Grados-día de calor: suma de (Tmax - 30)+, el calor arriba del umbral de daño.
- Días con Tmin abajo de 2 °C (riesgo de helada en el suelo con el aire a 2 m arriba de 0).
- Medias y extremos (Tmax media y máxima, Tmin media y mínima, temperatura media).
- Solo en primavera, el equivalente exacto de las variables del modelo de la etapa 4 (tmax_max_prim y
  tmin_min_prim de TerraClimate): la media mensual más alta de Tmax y la más baja de Tmin del municipio
  entre los meses que toca la primavera (marzo a junio). Sirven para repetir el efecto con otra fuente.

En tres ventanas: el año completo, la floración de marzo a mayo ("mam") y la primavera del
21 de marzo al 20 de junio ("prim", la misma ventana del modelo de la etapa 4, aquí con días
exactos en lugar de meses prorrateados).

Agregación al municipio: primero se calcula cada indicador en cada celda y después se promedia
con pesos de café, para que un día arriba de 30 °C en la costa no se diluya con la sierra. El
peso de cada celda es el café de MapSPAM 2020 que cae en ella dentro del municipio (malla fina
de 0.01°, como el peso de 30" del script 10). Los municipios sin café en MapSPAM se ponderan por
área. ERA5-Land solo tiene tierra: las porciones de municipio que caen en una celda de mar se
asignan a la celda de tierra más cercana.

Trabaja con los años que ya estén completos (tmax y tmin) y avisa cuáles faltan, así que se
puede correr mientras la descarga sigue.

Salidas:
- data/processed/clima_diario_municipio_anio.csv y diccionario_clima_diario.csv
- outputs/fase4/g15_clima_diario_resumen.json
Los modelos (umbral, óptimo y contraste con TerraClimate) van en 11b_clima_diario_modelos.R.

Ejecutar desde la raíz: python scripts/04_modelos/11_clima_diario.py
"""
import json
import re
import zipfile
from calendar import isleap
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import xarray as xr
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data/raw"
PROC = RAIZ / "data/processed"
OUT = RAIZ / "outputs/fase4"
ERA = RAW / "clima/era5land_diario"
BBOX = (-98.7, 17.1, -93.6, 22.5)          # O, S, E, N (mismo recuadro que la descarga)
PASO = 0.1                                   # malla de ERA5-Land
FINO = 0.01                                  # malla fina para repartir municipio y café
ANIOS = range(2003, 2026)
UMBRALES = [28, 29, 30, 31, 32, 33, 34]      # °C, días con Tmax arriba
GD_BASE, GD_TOPE, CALOR = 10.0, 30.0, 30.0   # grados-día y umbral de calor dañino
FRIO = 2.0                                   # °C, días con Tmin abajo
MESES_PRIM = [3, 4, 5, 6]                    # meses que toca la primavera, como en TerraClimate
VENTANAS = {"anual": None, "mam": ((3, 1), (5, 31)), "prim": ((3, 21), (6, 20))}
RES = {}


# ---------------------------------------------------------------- municipios y café
def mapspam_ventana():
    z = RAW / "geo/mapspam/spam2020V2r2_global_physical_area.geotiff.zip"
    with zipfile.ZipFile(z) as f:
        nombres = f.namelist()
    total, tr = None, None
    for c in ("COFF", "RCOF"):
        n = [x for x in nombres if re.search(rf"_{c}_A\.tif$", x, re.I)][0]
        with rasterio.open(f"zip://{z.as_posix()}!{n}") as r:
            win = from_bounds(*BBOX, transform=r.transform).round_offsets().round_lengths()
            v = r.read(1, window=win).astype("float64")
            tr = r.window_transform(win)
        v[(v < 0) | ~np.isfinite(v)] = 0
        total = v if total is None else total + v
    return total, tr


def pesos_municipales(lat, lon, valida):
    """Matriz W (municipio x celda de ERA5-Land) con el café de MapSPAM de cada celda."""
    cons = pd.read_csv(OUT / "consultas_municipios.csv", dtype={"cvegeo": str})
    mg = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson").to_crs(4326)[["cvegeo", "geometry"]]
    mg = mg[mg["cvegeo"].isin(cons["cvegeo"])].sort_values("cvegeo").reset_index(drop=True)
    mg["id"] = np.arange(1, len(mg) + 1)

    # Malla fina alineada con los bordes de las celdas de ERA5-Land (centros en lat/lon)
    x0, y0 = lon.min() - PASO / 2, lat.max() + PASO / 2
    k = round(PASO / FINO)
    alto, ancho = len(lat) * k, len(lon) * k
    trf = from_origin(x0, y0, FINO, FINO)
    ids = rasterize(zip(mg.geometry, mg["id"]), out_shape=(alto, ancho), transform=trf, fill=0, dtype="int32")

    cafe5, tr5 = mapspam_ventana()
    yy, xx = np.meshgrid(np.arange(alto), np.arange(ancho), indexing="ij")
    lonf, latf = x0 + (xx + 0.5) * FINO, y0 - (yy + 0.5) * FINO
    i5 = np.clip(((tr5.f - latf) / tr5.a).astype(int), 0, cafe5.shape[0] - 1)
    j5 = np.clip(((lonf - tr5.c) / tr5.a).astype(int), 0, cafe5.shape[1] - 1)
    w = cafe5[i5, j5]
    con_cafe = np.bincount(ids.ravel(), weights=w.ravel(), minlength=len(mg) + 1) > 0
    sin_cafe = mg.loc[~con_cafe[1:], "cvegeo"].tolist()
    w = np.where(con_cafe[ids], w, 1.0)                  # sin café en MapSPAM: peso por área
    w = np.where(ids > 0, w, 0.0)

    # Celda de ERA5-Land de cada píxel fino; las de mar pasan a la celda de tierra más cercana
    ci, cj = yy // k, xx // k
    _, (ni, nj) = distance_transform_edt(~valida, return_indices=True)
    ci, cj = ni[ci, cj], nj[ci, cj]
    movidos = (~valida[yy // k, xx // k]) & (ids > 0)
    ncel = len(lat) * len(lon)
    llave = ids.ravel().astype(np.int64) * ncel + (ci * len(lon) + cj).ravel()
    W = np.bincount(llave, weights=w.ravel(), minlength=(len(mg) + 1) * ncel).reshape(len(mg) + 1, ncel)[1:]

    RES["municipios"] = len(mg)
    RES["municipios_sin_cafe_mapspam"] = sin_cafe
    RES["pct_peso_reasignado_de_mar"] = round(100 * float(w[movidos].sum() / w[ids > 0].sum()), 2)
    RES["celdas_con_peso"] = int((W.sum(0) > 0).sum())
    RES["celdas_por_municipio_mediana"] = float(np.median((W > 0).sum(1)))
    return mg["cvegeo"].to_numpy(), W / W.sum(1, keepdims=True)


# ---------------------------------------------------------------- ERA5-Land
def leer(anio, est):
    ruta = ERA / f"era5land_{est}_diaria_{anio}.nc"
    with xr.open_dataset(ruta) as d:
        v = d[list(d.data_vars)[0]].load()
    t = pd.to_datetime(v["valid_time"].values)
    assert len(t) == (366 if isleap(anio) else 365), f"{ruta.name}: días incompletos"
    lat, lon = v["latitude"].values, v["longitude"].values
    a = v.values.astype("float64")
    if np.nanmedian(a) > 200:                            # Kelvin a °C
        a = a - 273.15
    return t, lat, lon, a


def mascara(t, ini_fin):
    if ini_fin is None:
        return np.ones(len(t), bool)
    (m0, d0), (m1, d1) = ini_fin
    md = t.month * 100 + t.day
    return (md >= m0 * 100 + d0) & (md <= m1 * 100 + d1)


def indicadores(tx, tn):
    """Indicadores por celda para un bloque de días (días x celdas) -> {nombre: vector de celdas}."""
    tm = (tx + tn) / 2
    gd = np.clip((np.minimum(tx, GD_TOPE) + np.maximum(tn, GD_BASE)) / 2 - GD_BASE, 0, None)
    f = {f"dias_tmax{u}": (tx > u).sum(0) for u in UMBRALES}
    f.update({"gd10": gd.sum(0), "gdc30": np.clip(tx - CALOR, 0, None).sum(0),
              f"dias_tmin{FRIO:g}": (tn < FRIO).sum(0),
              "tmax_media": tx.mean(0), "tmax_max": tx.max(0), "tmin_media": tn.mean(0),
              "tmin_min": tn.min(0), "tmedia": tm.mean(0)})
    return f


def main():
    anios = [a for a in ANIOS if all((ERA / f"era5land_{e}_diaria_{a}.nc").exists() for e in ("tmax", "tmin"))]
    faltan = [a for a in ANIOS if a not in anios]
    RES["anios_procesados"], RES["anios_faltantes"] = anios, faltan
    print(f"Años completos: {len(anios)} de {len(ANIOS)}" + (f" (faltan {faltan})" if faltan else ""))
    if not anios:
        print("Todavía no hay ningún año con tmax y tmin; corre de nuevo cuando avance la descarga.")
        return

    W = cves = None
    filas = []
    for a in anios:
        t, lat, lon, tx = leer(a, "tmax")
        t2, lat2, lon2, tn = leer(a, "tmin")
        assert (t == t2).all() and np.allclose(lat, lat2) and np.allclose(lon, lon2)
        assert np.allclose(np.diff(lon), PASO, atol=1e-4) and np.allclose(np.diff(lat), -PASO, atol=1e-4)
        valida = np.isfinite(tx).all(0) & np.isfinite(tn).all(0)
        if W is None:
            cves, W = pesos_municipales(lat, lon, valida)
            mask0 = valida
            RES["malla"] = f"{len(lat)} x {len(lon)} celdas, {int(valida.sum())} de tierra"
        assert (valida == mask0).all(), f"{a}: la máscara de tierra cambió"
        tx, tn = tx.reshape(len(t), -1), tn.reshape(len(t), -1)
        tx[:, ~valida.ravel()] = tn[:, ~valida.ravel()] = 0.0   # sin peso; evita NaN en el producto
        fila = {"cvegeo": cves, "anio": a}
        for w, ini_fin in VENTANAS.items():
            m = mascara(t, ini_fin)
            for k, v in indicadores(tx[m], tn[m]).items():
                fila[f"{k}_{w}"] = W @ v.astype("float64")
        mens = {e: np.stack([W @ v[t.month == m].mean(0) for m in MESES_PRIM]) for e, v in (("tx", tx), ("tn", tn))}
        fila["tmax_mesmax_prim"], fila["tmin_mesmin_prim"] = mens["tx"].max(0), mens["tn"].min(0)
        filas.append(pd.DataFrame(fila))
        print(f"  {a}: listo")

    D = pd.concat(filas, ignore_index=True)
    cols = [c for c in D.columns if c not in ("cvegeo", "anio")]
    D[cols] = D[cols].round(3)
    D.to_csv(PROC / "clima_diario_municipio_anio.csv", index=False)

    # Diccionario
    desc = {**{f"dias_tmax{u}": (f"Días con Tmax > {u} °C", "días") for u in UMBRALES},
            "gd10": (f"Grados-día base {GD_BASE:g} °C, tope {GD_TOPE:g} °C (método modificado)", "°C·día"),
            "gdc30": (f"Grados-día de calor: suma de (Tmax - {CALOR:g})+", "°C·día"),
            f"dias_tmin{FRIO:g}": (f"Días con Tmin < {FRIO:g} °C", "días"),
            "tmax_media": ("Tmax diaria media", "°C"), "tmax_max": ("Tmax del día más caluroso", "°C"),
            "tmin_media": ("Tmin diaria media", "°C"), "tmin_min": ("Tmin de la noche más fría", "°C"),
            "tmedia": ("Temperatura media diaria ((Tmax + Tmin) / 2)", "°C")}
    nom_v = {"anual": "año completo", "mam": "floración, 1 de marzo a 31 de mayo",
             "prim": "primavera, 21 de marzo a 20 de junio"}
    dic = [{"variable": f"{k}_{w}", "descripcion": f"{d} ({nom_v[w]}); promedio ponderado por el café de "
            "MapSPAM de los valores de cada celda de ERA5-Land", "unidad": u}
           for w in VENTANAS for k, (d, u) in desc.items()]
    dic += [{"variable": "tmax_mesmax_prim", "descripcion": "Media mensual de Tmax del mes más caluroso de marzo a junio "
             "(equivalente a tmax_max_prim de TerraClimate)", "unidad": "°C"},
            {"variable": "tmin_mesmin_prim", "descripcion": "Media mensual de Tmin del mes más frío de marzo a junio "
             "(equivalente a tmin_min_prim de TerraClimate)", "unidad": "°C"}]
    pd.DataFrame(dic).to_csv(PROC / "diccionario_clima_diario.csv", index=False)

    # Resumen: medias de la zona cafetalera (promedio simple de municipios) por ventana
    resumen = {}
    for c in ["dias_tmax30_anual", "dias_tmax30_mam", "dias_tmax30_prim", "dias_tmax32_prim", "gd10_mam",
              "gdc30_prim", "dias_tmin2_anual", "tmax_max_prim", "tmedia_anual"]:
        g = D.groupby("anio")[c].mean()
        resumen[c] = {"media": round(float(g.mean()), 2), "min": round(float(g.min()), 2),
                      "anio_min": int(g.idxmin()), "max": round(float(g.max()), 2), "anio_max": int(g.idxmax())}
    RES["zona_cafetalera_por_anio"] = resumen
    RES["filas"], RES["columnas"] = len(D), len(cols)
    RES["generado"] = date.today().isoformat()
    (OUT / "g15_clima_diario_resumen.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Listo: {len(D)} filas x {len(cols)} variables -> data/processed/clima_diario_municipio_anio.csv")
    print(json.dumps({k: RES[k] for k in ("malla", "pct_peso_reasignado_de_mar", "celdas_por_municipio_mediana")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
