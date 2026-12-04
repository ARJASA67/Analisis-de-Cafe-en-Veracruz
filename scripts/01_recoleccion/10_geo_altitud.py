"""Capas para la altitud de la zona cafetalera (revisión D3, sesión 4).

1. MapSPAM 2020 v2r2 (IFPRI, Harvard Dataverse, doi:10.7910/DVN/SWPENT): área física
   por cultivo en celdas de 5 minutos de arco (~9 km). Se baja el zip global de
   GeoTIFF de área física; ahí vienen café arábica (COFF) y robusta (RCOF). Es la única
   capa abierta que ubica el café: el Uso de Suelo de INEGI y la Frontera Agrícola del
   SIAP no tienen una clase "café" (investigación en docs/referencias/).
   DESCARGA MANUAL: Dataverse pide llenar un "guestbook" (nombre, correo, institución)
   antes de entregar el archivo y mapspam.info responde 403 (verificado el 2026-12-03).
   Se baja desde el navegador (https://doi.org/10.7910/DVN/SWPENT, archivo
   spam2020V2r2_global_physical_area.geotiff.zip, 66 MB) y se deja en
   data/raw/geo/mapspam/; este script solo lo registra en el manifiesto.
2. Copernicus DEM GLO-90 (ESA, bucket abierto de AWS, sin registro): modelo de
   elevación de 3 segundos de arco (~90 m). Se bajan los mosaicos de 1° x 1° que tocan
   Veracruz. Los que son solo mar no existen en el bucket y se saltan.
"""
import math

import geopandas as gpd
import requests

from _descarga import RAW, UA, descargar, registrar

MAPSPAM = ("https://dataverse.harvard.edu/api/access/datafile/13827041",
           "spam2020V2r2_global_physical_area.geotiff.zip")
DEM_URL = "https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif"


def nombre_mosaico(lat: int, lon: int) -> str:
    """Nombre del mosaico por su esquina suroeste (N19 W097 cubre 19-20 N y 97-96 W)."""
    ns = f"N{lat:02d}" if lat >= 0 else f"S{-lat:02d}"
    ew = f"E{lon:03d}" if lon >= 0 else f"W{-lon:03d}"
    return f"Copernicus_DSM_COG_30_{ns}_00_{ew}_00_DEM"


def mosaicos_veracruz() -> list[tuple[int, int]]:
    from shapely.geometry import box
    ver = gpd.read_file(RAW / "inegi_mg/mgem_30_veracruz.geojson").to_crs(4326).union_all()
    x0, y0, x1, y1 = ver.bounds
    return [(la, lo) for la in range(math.floor(y0), math.ceil(y1)) for lo in range(math.floor(x0), math.ceil(x1))
            if ver.intersects(box(lo, la, lo + 1, la + 1))]


def main() -> None:
    print("MapSPAM 2020 v2r2, área física")
    ruta = RAW / "geo/mapspam" / MAPSPAM[1]
    if ruta.exists():
        registrar(ruta, "MapSPAM 2020 v2r2 (IFPRI, Harvard Dataverse)", MAPSPAM[0],
                  "Área física por cultivo (ha), celdas de 5 arcmin; café = COFF (arábica) y RCOF (robusta). "
                  "doi:10.7910/DVN/SWPENT (descarga manual por el guestbook)")
        print(f"  registrado (manual): {ruta.name}")
    else:
        print(f"  PENDIENTE descarga manual: https://doi.org/10.7910/DVN/SWPENT -> {ruta}")
    tiles = mosaicos_veracruz()
    print(f"Copernicus GLO-90: {len(tiles)} mosaicos tocan Veracruz")
    for la, lo in tiles:
        n = nombre_mosaico(la, lo)
        url = DEM_URL.format(n=n)
        destino = RAW / "geo/copernicus_glo90" / f"{n}.tif"
        if not destino.exists() and requests.head(url, headers=UA, timeout=60).status_code == 404:
            print(f"  sin mosaico (mar): {n}")
            continue
        descargar(url, destino, "Copernicus DEM GLO-90 (ESA, AWS Open Data)",
                  "Elevación en m (EGM2008), 3 arcsec, mosaico de 1 grado")


if __name__ == "__main__":
    main()
