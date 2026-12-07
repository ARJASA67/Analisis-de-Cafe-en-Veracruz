"""FAO GAEZ v4: aptitud y rendimiento alcanzable del café (G15).

Fuente: FAO/IIASA GAEZ v4. El ImageServer de gaez-services.fao.org da URLs
directas a los GeoTIFF globales en S3 (5 arc-min, ~9 km). Se usan las variantes
con efecto de CO2 (sin "0" en el nombre) y, desde G18, también sin él ("0"); secano e insumos altos ("Hr").

Variables:
- sxHr: índice de aptitud (0-10,000).
- yxHr: rendimiento alcanzable (kg/ha de café verde).
- siHr: clase de aptitud.
Periodos: histórico 1981-2010 (CRU TS 3.2) y ensamble de modelos para los años
2020 (2011-2040) y 2050 (2041-2070) con RCP 4.5 y 8.5.

Los archivos son globales y se guardan tal cual; el recorte a Veracruz y la
extracción por municipio se hacen después.
"""
from _descarga import RAW, descargar

BASE = "https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/res05/"
DESTINO = RAW / "gaez"
ARCHIVOS = {
    "CRUTS32/Hist/8110H/sxHr_cof.tif": "Índice de aptitud, histórico 1981-2010",
    "CRUTS32/Hist/8110H/yxHr_cof.tif": "Rendimiento alcanzable, histórico 1981-2010",
    "CRUTS32/Hist/8110H/siHr_cof.tif": "Clase de aptitud, histórico 1981-2010",
    "ENSEMBLE/rcp4p5/2020sH/sxHr_cof.tif": "Índice de aptitud, RCP 4.5, años 2020",
    "ENSEMBLE/rcp4p5/2020sH/yxHr_cof.tif": "Rendimiento alcanzable, RCP 4.5, años 2020",
    "ENSEMBLE/rcp8p5/2020sH/sxHr_cof.tif": "Índice de aptitud, RCP 8.5, años 2020",
    "ENSEMBLE/rcp8p5/2020sH/yxHr_cof.tif": "Rendimiento alcanzable, RCP 8.5, años 2020",
    "ENSEMBLE/rcp4p5/2050sH/sxHr_cof.tif": "Índice de aptitud, RCP 4.5, años 2050",
    "ENSEMBLE/rcp8p5/2050sH/sxHr_cof.tif": "Índice de aptitud, RCP 8.5, años 2050",
    # G18 (sesión 8): las mismas capas futuras sin fertilización por CO2 ("0" en el nombre)
    "ENSEMBLE/rcp4p5/2020sH/sxHr0_cof.tif": "Índice de aptitud sin CO2, RCP 4.5, años 2020",
    "ENSEMBLE/rcp4p5/2020sH/yxHr0_cof.tif": "Rendimiento alcanzable sin CO2, RCP 4.5, años 2020",
    "ENSEMBLE/rcp8p5/2020sH/sxHr0_cof.tif": "Índice de aptitud sin CO2, RCP 8.5, años 2020",
    "ENSEMBLE/rcp8p5/2020sH/yxHr0_cof.tif": "Rendimiento alcanzable sin CO2, RCP 8.5, años 2020",
    "ENSEMBLE/rcp4p5/2050sH/sxHr0_cof.tif": "Índice de aptitud sin CO2, RCP 4.5, años 2050",
    "ENSEMBLE/rcp4p5/2050sH/yxHr0_cof.tif": "Rendimiento alcanzable sin CO2, RCP 4.5, años 2050",
    "ENSEMBLE/rcp8p5/2050sH/sxHr0_cof.tif": "Índice de aptitud sin CO2, RCP 8.5, años 2050",
    "ENSEMBLE/rcp8p5/2050sH/yxHr0_cof.tif": "Rendimiento alcanzable sin CO2, RCP 8.5, años 2050",
}


def main() -> None:
    for rel, desc in ARCHIVOS.items():
        nombre = rel.replace("/", "_")  # CRUTS32_Hist_8110H_sxHr_cof.tif
        print(f"GAEZ: {nombre}")
        descargar(BASE + rel, DESTINO / nombre, "FAO GAEZ v4", f"Café, secano, insumos altos: {desc}")


if __name__ == "__main__":
    main()
