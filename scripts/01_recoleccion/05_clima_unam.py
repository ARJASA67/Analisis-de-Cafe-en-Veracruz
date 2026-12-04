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

El repositorio ri.atmosfera.unam.mx que cita el atlas no resuelve en DNS al 2026-12-01.
"""
from _descarga import RAW, descargar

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
}


def main() -> None:
    for capa, desc in CAPAS.items():
        print(f"UNAM: {capa}")
        # Las normales usan 2014 como año ficticio; los cambios proyectados usan 2030
        anio_ref = 2030 if capa.startswith("chg_") else 2014
        for mes in range(1, 13):
            fecha = f"{anio_ref}-{mes:02d}-01"
            descargar(WCS.format(capa=capa, fecha=fecha),
                      DESTINO / capa / f"{capa}_mes{mes:02d}.tif", "UNAM ICAyCC UNIATMOS",
                      f"{desc}, mes {mes:02d}, recorte Veracruz")


if __name__ == "__main__":
    main()
