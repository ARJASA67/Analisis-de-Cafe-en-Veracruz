"""Altitud de la zona cafetalera por municipio (revisión D3, sesión 4).

La altitud de las localidades del ITER es la de donde vive la gente, no la de los
cafetales. Aquí se pondera la elevación por dónde está el café:

1. Elevación: Copernicus DEM GLO-90 (3 arcsec, ~90 m), mosaicos de Veracruz, en una
   rejilla alineada a grados enteros con paso de 1/1200 de grado.
2. Café: MapSPAM 2020 v2r2, área física de arábica (COFF) + robusta (RCOF), en ha por
   celda de 5 arcmin (1/12 de grado = 100 x 100 píxeles del DEM). El área de cada celda
   se reparte por igual entre sus píxeles; un píxel pertenece al municipio que lo
   contiene (polígonos del Marco Geoestadístico de INEGI).
3. Por municipio: altitud media, p10, mediana y p90 ponderadas por el área de café,
   y el área de café de MapSPAM que cae en el municipio. También la elevación media del
   municipio completo (sin ponderar), como referencia.

Límite: MapSPAM reparte el cultivo dentro de celdas de ~9 km por un modelo, así que
la ponderación ubica la zona cafetalera, no cada parcela. Dentro de una celda se toma
toda su elevación, incluidas partes donde no hay café.
Resultado (sesión 4): MapSPAM ubica mal el café de Veracruz (solo ~47% de su área cae en
los 99 cafetaleros; pone miles de ha en Pánuco, Tierra Blanca o Isla) y en los
municipios de montaña, sin restricción, sube la altitud a zonas sin café (Xico: media
2,192 m, p90 3,180 m). Decisión de Arturo: la ponderación solo usa los píxeles dentro
de la franja agronómica del café, de 300 a 1,800 m (FRANJA). Es un supuesto, no un dato:
geo_cafe_franja_pct dice qué parte del café de MapSPAM del municipio cae en la franja.

Si el zip de MapSPAM aún no está (descarga manual, ver 01_recoleccion/10_geo_altitud.py)
se calcula solo la elevación del municipio y las columnas del café quedan vacías.

Salidas: data/processed/altitud_municipio.csv (212 municipios),
outputs/fase2/altitud_resumen.json
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.transform import from_origin
from rasterio.windows import from_bounds

sys.path.insert(0, str(Path(__file__).parent))
from _comun import PROCESSED, RAW, guardar_json  # noqa: E402

PASO = 1 / 1200              # 3 segundos de arco
FRANJA = (300.0, 1800.0)     # franja agronómica del café en m (decisión de Arturo, D3)
CELDA = 100                  # píxeles del DEM por lado de una celda de MapSPAM (5 arcmin)
MAPSPAM_ZIP = RAW / "geo/mapspam/spam2020V2r2_global_physical_area.geotiff.zip"
CULTIVOS = ("COFF", "RCOF")  # café arábica y robusta
RES: dict = {}


def municipios() -> gpd.GeoDataFrame:
    mg = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson").to_crs(4326)
    assert "cvegeo" in mg.columns and len(mg) == 212
    return mg[["cvegeo", "geometry"]].reset_index(drop=True)


def dem(limites: tuple[float, float, float, float]) -> tuple[np.ndarray, rasterio.Affine]:
    fuentes = [rasterio.open(t) for t in sorted((RAW / "geo/copernicus_glo90").glob("*.tif"))]
    try:
        arr, tr = merge(fuentes, bounds=limites, res=(PASO, PASO), nodata=np.nan, dtype="float32")
    finally:
        for f in fuentes:
            f.close()
    RES["dem"] = {"mosaicos": len(fuentes), "forma": list(arr.shape[1:])}
    return arr[0], tr


def cafe(limites, forma) -> np.ndarray | None:
    """Hectáreas de café por píxel del DEM (área de la celda de MapSPAM / 10,000)."""
    if not MAPSPAM_ZIP.exists():
        RES["mapspam"] = "PENDIENTE: falta el zip (descarga manual)"
        return None
    with zipfile.ZipFile(MAPSPAM_ZIP) as z:
        nombres = z.namelist()
    total = None
    usados = []
    for c in CULTIVOS:
        # Área física de todas las tecnologías: ..._<CULTIVO>_A.tif
        cand = [n for n in nombres if re.search(rf"_{c}_A\.tif$", n, re.I)]
        assert len(cand) == 1, f"{c}: {cand or [n for n in nombres if c in n.upper()]}"
        usados.append(cand[0])
        with rasterio.open(f"zip://{MAPSPAM_ZIP.as_posix()}!{cand[0]}") as r:
            assert abs(r.res[0] - 1 / 12) < 1e-9, r.res
            v = r.read(1, window=from_bounds(*limites, transform=r.transform), boundless=True,
                       fill_value=0).astype("float64")
            v[(v < 0) | ~np.isfinite(v)] = 0
        total = v if total is None else total + v
    RES["mapspam"] = {"archivos": usados, "ha_en_ventana": round(float(total.sum()), 1)}
    pix = np.repeat(np.repeat(total / CELDA**2, CELDA, axis=0), CELDA, axis=1).astype("float32")
    assert pix.shape == forma, (pix.shape, forma)
    return pix


def cuantil_ponderado(x: np.ndarray, w: np.ndarray, q: float) -> float:
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = np.cumsum(w) - 0.5 * w
    return float(np.interp(q * w.sum(), c, x))


def main() -> None:
    mg = municipios()
    x0, y0, x1, y1 = mg.total_bounds
    limites = (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1))  # grados enteros: alinea con MapSPAM
    z, tr = dem(limites)
    assert abs(tr.c - limites[0]) < 1e-9 and abs(tr.f - limites[3]) < 1e-9
    ids = rasterize(((g, i + 1) for i, g in enumerate(mg.geometry)), out_shape=z.shape, transform=tr,
                    fill=0, dtype="int16")
    ok = (ids > 0) & np.isfinite(z)
    n = len(mg) + 1
    cuenta = np.bincount(ids[ok], minlength=n)
    suma = np.bincount(ids[ok], weights=z[ok], minlength=n)
    out = mg[["cvegeo"]].copy()
    out["geo_alt_media_mun_m"] = (suma[1:] / np.where(cuenta[1:] > 0, cuenta[1:], np.nan)).round(1)
    assert out.geo_alt_media_mun_m.notna().all()

    pix = cafe(limites, z.shape)
    cols = ["geo_cafe_mapspam_ha", "geo_cafe_franja_pct", "geo_alt_cafe_media_m", "geo_alt_cafe_p10_m",
            "geo_alt_cafe_mediana_m", "geo_alt_cafe_p90_m"]
    if pix is None:
        for c in cols:
            out[c] = np.nan
    else:
        sel = ok & (pix > 0)
        todo = np.bincount(ids[sel], weights=pix[sel], minlength=n)
        sel &= (z >= FRANJA[0]) & (z <= FRANJA[1])
        d = pd.DataFrame({"i": ids[sel], "z": z[sel], "w": pix[sel]})
        filas = []
        for i, g in d.groupby("i"):
            x, w = g.z.to_numpy(), g.w.to_numpy()
            filas.append({"cvegeo": mg.cvegeo.iloc[i - 1], "geo_cafe_franja_pct": 100 * w.sum() / todo[i],
                          "geo_alt_cafe_media_m": np.average(x, weights=w),
                          "geo_alt_cafe_p10_m": cuantil_ponderado(x, w, 0.10),
                          "geo_alt_cafe_mediana_m": cuantil_ponderado(x, w, 0.50),
                          "geo_alt_cafe_p90_m": cuantil_ponderado(x, w, 0.90)})
        out = out.merge(pd.DataFrame(filas), on="cvegeo", how="left")
        out.insert(2, "geo_cafe_mapspam_ha", todo[1:])
        out.loc[(out.geo_cafe_mapspam_ha > 0) & out.geo_cafe_franja_pct.isna(), "geo_cafe_franja_pct"] = 0
        out[cols] = out[cols].round(1)
        # Contraste con el SIAP: superficie sembrada de café 2020
        siap = pd.read_csv(PROCESSED / "panel_cafe_municipio_anio.csv", dtype={"cvegeo": str})
        s = siap[siap.anio == 2020][["cvegeo", "sembrada_ha", "cafetalero_10"]].merge(out, on="cvegeo", how="left")
        con = s[s.sembrada_ha > 0]
        caf = s[s.cafetalero_10 == 1]
        RES["contraste_siap_2020"] = {
            "municipios_siap_con_cafe": int(len(con)),
            "de_ellos_sin_cafe_mapspam": con.loc[con.geo_cafe_mapspam_ha == 0, "cvegeo"].tolist(),
            "ha_siap": round(float(con.sembrada_ha.sum()), 1),
            "ha_mapspam_en_veracruz": round(float(out.geo_cafe_mapspam_ha.sum()), 1),
            "spearman_ha": round(float(con[["sembrada_ha", "geo_cafe_mapspam_ha"]].corr("spearman").iloc[0, 1]), 3),
            "pct_ha_mapspam_en_cafetaleros": round(float(100 * caf.geo_cafe_mapspam_ha.sum() / out.geo_cafe_mapspam_ha.sum()), 1),
            "franja_m": FRANJA,
            "cafetaleros_sin_cafe_en_franja": caf.loc[caf.geo_alt_cafe_media_m.isna(), "cvegeo"].tolist(),
            "cafetaleros_franja_pct_mediana": round(float(caf.geo_cafe_franja_pct.median()), 1),
            "cafetaleros_franja_pct_menor_50": caf.loc[caf.geo_cafe_franja_pct < 50, "cvegeo"].tolist(),
            "cafetaleros_dif_mediana_vs_media_municipio_m": round(float(
                (caf.geo_alt_cafe_media_m - caf.geo_alt_media_mun_m).median()), 1)}
    out.to_csv(PROCESSED / "altitud_municipio.csv", index=False, encoding="utf-8")
    RES["municipios_con_cafe_mapspam"] = int((out.geo_cafe_mapspam_ha > 0).sum())
    guardar_json(RES, "altitud_resumen.json")
    print(RES)


if __name__ == "__main__":
    main()
