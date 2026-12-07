"""UNAM, ICAyCC (UNIATMOS): climatologías y escenarios regionalizados a ~926 m.

Fuente: GeoNode de UNIATMOS, https://uniatmos.atmosfera.unam.mx/ (catálogo en /api/v2/resources)
Los datos se piden por WCS 2.0.1 al GeoServer del mismo portal, recortados al
recuadro de Veracruz y comprimidos con DEFLATE (sin pérdida; se verificó que el
contenido es idéntico al GeoTIFF sin comprimir).

Capas (12 meses cada una; el servidor codifica el mes climatológico como 2014-MM-01
en las normales y como 2030-MM-01 en los cambios proyectados):
- Normales observadas con estaciones del SMN 1981-2010: precipitación, Tmax, Tmin,
  Tmax extrema y Tmin extrema.
- Cambio proyectado al horizonte cercano 2021-2040 (RCP 4.5 y 8.5) de precipitación,
  Tmax y Tmin. Solo sirven de referencia para elegir los escenarios simples de la
  etapa 6 del PRD; el proyecto no proyecta clima propio.

Agregado en la sesión 8 (G15, fechar +1 °C y +2 °C):
- Cambio proyectado de Tmax media en los horizontes medio 2041-2060 y lejano
  2081-2100 (RCP 4.5 y 8.5).
- Escenarios de Tmax extrema mensual (valor absoluto) en los tres horizontes. El
  portal no publica el cambio de la Tmax extrema como capa; se obtiene restando
  la normal cn_tmaxtmax_raster.
El año ficticio con el que el servidor codifica el mes cambia por capa (2014,
2030, 2050, 2090), así que se lee de DescribeCoverage.

El repositorio ri.atmosfera.unam.mx que cita el atlas no resuelve en DNS al 2026-12-01.
"""
import re

import requests

from _descarga import RAW, UA, descargar

DESTINO = RAW / "clima" / "unam_uniatmos"
WCS = ("https://uniatmos.atmosfera.unam.mx/geoserver/wcs?service=WCS&version=2.0.1"
       "&request=GetCoverage&coverageId=uniatmosar6__{capa}&format=image/tiff"
       "&subset=Lat(17.1,22.5)&subset=Long(-98.7,-93.6)"
       "&subset=time(%22{fecha}T00:00:00.000Z%22)&geotiff:compression=DEFLATE")

CAPAS = {
    "cn_prec_raster": "Normal mensual de precipitación, SMN 1981-2010",
    "cn_tmax_raster": "Normal mensual de temperatura máxima, SMN 1981-2010",
    "cn_tmin_raster": "Normal mensual de temperatura mínima, SMN 1981-2010",
    "cn_tmaxtmax_raster": "Temperatura máxima extrema mensual, SMN 1981-2010",
    "cn_tmintmin_raster": "Temperatura mínima extrema mensual, SMN 1981-2010",
    "chg_4_5_prec_cercano_raster": "Cambio de precipitación, RCP 4.5, 2021-2040",
    "chg_4_5_tmax_cercano_raster": "Cambio de temperatura máxima, RCP 4.5, 2021-2040",
    "chg_4_5_tmin_cercano_raster": "Cambio de temperatura mínima, RCP 4.5, 2021-2040",
    "chg_8_5_prec_cercano_raster": "Cambio de precipitación, RCP 8.5, 2021-2040",
    "chg_8_5_tmax_cercano_raster": "Cambio de temperatura máxima, RCP 8.5, 2021-2040",
    "chg_8_5_tmin_cercano_raster": "Cambio de temperatura mínima, RCP 8.5, 2021-2040",
    # G15 (sesión 8)
    "chg_4_5_tmax_medio_raster": "Cambio de temperatura máxima, RCP 4.5, 2041-2060",
    "chg_4_5_tmax_lejano_raster": "Cambio de temperatura máxima, RCP 4.5, 2081-2100",
    "chg_8_5_tmax_medio_raster": "Cambio de temperatura máxima, RCP 8.5, 2041-2060",
    "chg_8_5_tmax_lejano_raster": "Cambio de temperatura máxima, RCP 8.5, 2081-2100",
    "esc_4_5_tmaxtmax_c_raster": "Tmax extrema mensual, escenario RCP 4.5, 2021-2040",
    "esc_4_5_tmaxtmax_m_raster": "Tmax extrema mensual, escenario RCP 4.5, 2041-2060",
    "esc_4_5_tmaxtmax_l_raster": "Tmax extrema mensual, escenario RCP 4.5, 2081-2100",
    "esc_8_5_tmaxtmax_c_raster": "Tmax extrema mensual, escenario RCP 8.5, 2021-2040",
    "esc_8_5_tmaxtmax_m_raster": "Tmax extrema mensual, escenario RCP 8.5, 2041-2060",
    "esc_8_5_tmaxtmax_l_raster": "Tmax extrema mensual, escenario RCP 8.5, 2081-2100",
}

DESCRIBE = ("https://uniatmos.atmosfera.unam.mx/geoserver/wcs?service=WCS&version=2.0.1"
            "&request=DescribeCoverage&coverageId=uniatmosar6__{capa}")


def anio_ficticio(capa: str) -> int:
    """Año con el que el servidor codifica los 12 meses de la capa."""
    xml = requests.get(DESCRIBE.format(capa=capa), headers=UA, timeout=120).text
    return int(re.search(r"<gml:timePosition>(\d{4})-", xml).group(1))


def main() -> None:
    for capa, desc in CAPAS.items():
        print(f"UNAM: {capa}")
        if all((DESTINO / capa / f"{capa}_mes{m:02d}.tif").exists() for m in range(1, 13)):
            continue
        anio_ref = anio_ficticio(capa)
        for mes in range(1, 13):
            fecha = f"{anio_ref}-{mes:02d}-01"
            descargar(WCS.format(capa=capa, fecha=fecha),
                      DESTINO / capa / f"{capa}_mes{mes:02d}.tif", "UNAM ICAyCC UNIATMOS",
                      f"{desc}, mes {mes:02d}, recorte Veracruz")


if __name__ == "__main__":
    main()
