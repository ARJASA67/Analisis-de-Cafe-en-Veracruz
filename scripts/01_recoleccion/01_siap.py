"""SIAP (DGSIAP, SADER): Cierre de la producción agrícola por municipio, 2003-2025.

Fuente: https://nube.agricultura.gob.mx/datosAbiertos/Agricola.php
Nota: los dominios anteriores (nube.siap.gob.mx, infosiap.siap.gob.mx) ya no
resuelven en DNS (verificado el 2026-12-01). El SIAP migró a nube.agricultura.gob.mx.

Se descarga el archivo nacional completo de cada año (todos los cultivos y
estados) para conservar el crudo íntegro; el filtro a café de Veracruz ocurre
en la Fase 2.
"""
from _descarga import RAW, descargar

BASE = "https://nube.agricultura.gob.mx/index.php?view="
VISTA_MUNICIPAL = "10AE434F-A2158368-A120BC5A-EDF4AFAA"
VISTA_DICCIONARIO = "5D24F995-E734D711-1EA6F8D2-9D1387D7"
ANIOS = range(2003, 2026)
DESTINO = RAW / "siap"


def main() -> None:
    print("SIAP: diccionario de datos")
    descargar(BASE + VISTA_DICCIONARIO, DESTINO / "Diccionario_agricola_2003_a_2025.xlsx",
              "SIAP", "Diccionario oficial de variables del cierre agrícola municipal")
    for anio in ANIOS:
        print(f"SIAP: cierre municipal {anio}")
        descargar(f"{BASE}{VISTA_MUNICIPAL}&ANIO={anio}",
                  DESTINO / f"Cierre_agricola_mun_{anio}.csv", "SIAP",
                  f"Cierre agrícola municipal {anio}, todos los cultivos")


if __name__ == "__main__":
    main()
