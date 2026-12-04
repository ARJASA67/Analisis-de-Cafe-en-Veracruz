"""TerraClimate (Abatzoglou et al., Univ. of Idaho / Climatology Lab): malla mensual ~4 km.

Fuente: THREDDS de Northwest Knowledge Network, servicio NCSS (recorte espacial).
  http://thredds.northwestknowledge.net:8080/thredds/catalog/TERRACLIMATE_ALL/data/catalog.html
El archivo agregado 1958-CurrentYear no responde por OPeNDAP (DDS vacío al
2026-12-01), así que se recorta cada archivo anual por separado.

Recuadro: todo el estado de Veracruz (lat 17.1 a 22.5, lon -98.7 a -93.6).
Periodo: 1981-2025, para cubrir la normal 1991-2020 y el panel 2003-2025.
Uso: llenar municipios sin estación del SMN y validar contra las estaciones.

Corrección (sesión 2, 2026-12-01): sin "temporal=all" el NCSS devuelve un solo
paso de tiempo (diciembre). La primera descarga de la Fase 1 quedó así; se movió
a data/interim/terraclimate_solo_diciembre_fase1/ y se volvió a bajar completa.
"""
from _descarga import RAW, descargar

DESTINO = RAW / "clima" / "terraclimate"
BASE = "http://thredds.northwestknowledge.net:8080/thredds/ncss/TERRACLIMATE_ALL/data/"
CAJA = dict(north=22.5, south=17.1, west=-98.7, east=-93.6)
VARIABLES = {
    "ppt": "precipitación mensual (mm)",
    "tmax": "temperatura máxima media mensual (°C)",
    "tmin": "temperatura mínima media mensual (°C)",
    "pet": "evapotranspiración de referencia (mm)",
    "def": "déficit hídrico climático (mm)",
    "pdsi": "índice de severidad de sequía de Palmer",
    "vpd": "déficit de presión de vapor (kPa)",
    "soil": "humedad del suelo (mm)",
}
ANIOS = range(1981, 2026)


def tarea(var_anio):
    var, anio = var_anio
    # En el servidor el PDSI se publica en mayúsculas (archivo y variable); el resto en minúsculas
    nombre_srv = "PDSI" if var == "pdsi" else var
    nombre = f"TerraClimate_{nombre_srv}_{anio}.nc"
    url = (f"{BASE}{nombre}?var={nombre_srv}&north={CAJA['north']}&south={CAJA['south']}"
           f"&west={CAJA['west']}&east={CAJA['east']}&horizStride=1&temporal=all&accept=netcdf")
    return descargar(url, DESTINO / var / nombre, "TerraClimate",
                     f"{VARIABLES[var]}, {anio} (12 meses), recorte Veracruz")


def main() -> None:
    # En serie a propósito: descargar() reescribe el manifiesto completo en cada
    # archivo, y dos escrituras simultáneas podrían perder filas.
    for var in VARIABLES:
        print(f"TerraClimate: {var}")
        for anio in ANIOS:
            tarea((var, anio))


if __name__ == "__main__":
    main()
