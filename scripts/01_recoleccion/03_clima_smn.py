"""SMN (CONAGUA): registro diario histórico por estación climatológica de Veracruz.

Fuente: https://smn.conagua.gob.mx/tools/RESOURCES/Normales_Climatologicas/Diarios/ver/dia{clave}.txt
Cada archivo trae en su encabezado nombre, municipio, situación (operando o
suspendida), latitud, longitud y altitud, y después las columnas
FECHA, PRECIP (mm), EVAP (mm), TMAX (°C), TMIN (°C).

No hay un catálogo descargable estable (la liga del KMZ devuelve error 500 al
2026-12-01), así que se recorren las claves 30001 a 30999 y se guardan solo las
que existen. Las claves que no existen se anotan en smn/claves_inexistentes.txt.
"""
from concurrent.futures import ThreadPoolExecutor

import requests

from _descarga import RAW, UA, registrar

DESTINO = RAW / "clima" / "smn_diarios"
URL = "https://smn.conagua.gob.mx/tools/RESOURCES/Normales_Climatologicas/Diarios/ver/dia{}.txt"
CLAVES = range(30001, 31000)


def bajar(clave: int) -> tuple[int, str]:
    destino = DESTINO / f"dia{clave}.txt"
    if destino.exists():
        return clave, "existente"
    url = URL.format(clave)
    for _ in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=90)
            if r.status_code == 200 and "BASE DE DATOS CLIMATOL" in r.text[:600].upper():
                destino.write_bytes(r.content)
                return clave, "ok"
            if r.status_code in (404, 500):
                return clave, "no existe"
        except requests.RequestException:
            continue
    return clave, "error"


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    # Con 6 hilos el servidor empezó a cortar conexiones (claves 30652-30904 el 2026-12-01)
    with ThreadPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(bajar, CLAVES))
    nuevos = [c for c, e in res if e in ("ok", "existente")]
    for c in nuevos:
        registrar(DESTINO / f"dia{c}.txt", "SMN CONAGUA", URL.format(c),
                  "Registro diario histórico de la estación")
    (DESTINO.parent / "smn_claves_inexistentes.txt").write_text(
        "\n".join(str(c) for c, e in res if e == "no existe"), encoding="utf-8")
    errores = [c for c, e in res if e == "error"]
    print(f"Estaciones guardadas: {len(nuevos)} | inexistentes: "
          f"{sum(e == 'no existe' for _, e in res)} | con error: {errores}")


if __name__ == "__main__":
    main()
