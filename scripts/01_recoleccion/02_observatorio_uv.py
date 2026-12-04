"""Observatorio de la Cafeticultura Veracruzana (UV): tablas compiladas desde SIAP.

Fuente: https://www.uv.mx/observacafe/generacion-de-informacion/datos-secundarios/
Los archivos están en un OneDrive/SharePoint de la UV compartido como "cualquiera
con el vínculo". La liga pública abre un visor; de ese visor se toma la URL de
descarga (FileGetUrl) con la misma sesión anónima.

Uso en el proyecto: atajo y validación cruzada contra el SIAP (PRD, sección 8.4).
"""
import json
import re

import requests

from _descarga import RAW, UA, descargar

DESTINO = RAW / "observatorio_uv"
SP = "https://uvmx-my.sharepoint.com/:x:/g/personal/jazgarcia_uv_mx/"

# (nombre de archivo local, id de la liga compartida, descripción tal como aparece en la página)
TABLAS = [
    # Estadística estatal y local (Veracruz por municipio)
    ("ver_mun_produccion_2003_2021.xlsx", "EYpJTSn9xZFLmomAXrWdL7EBNPE9xl1fZQ9e1bffDc5jSg?e=b9E2mo",
     "Producción de café cereza en Veracruz por municipios 2003-2021 (SIAP)"),
    ("ver_mun_superficie_sembrada_2003_2019.xlsx", "EVYMhKF5M4tFi7loIHBaIUsBtlPXtyED9i7TuWgzBRKhmg?e=YEXCB2",
     "Superficie sembrada de café cereza en Veracruz por municipios 2003-2019 (SIAP)"),
    ("ver_mun_rendimiento_2003_2021.xlsx", "EWjhuNjGUT5LlL04Rz-87BABN06TlKJ9YjYsR-IrUnU9AQ?e=rttODV",
     "Rendimiento por hectárea de café cereza en Veracruz por municipios 2003-2021 (SIAP)"),
    ("ver_mun_valor_produccion_2003_2021.xlsx", "ETNJrMIsJrdMjFekjkW1-5kBjgIvjM_-baETRxqbv3qHQw?e=cVgF0j",
     "Valor de la producción de café cereza en Veracruz por municipios 2003-2021 (SIAP)"),
    ("ver_mun_precio_medio_rural_2003_2021.xlsx", "EfgfQi0HN1RCnKy4CCUO5DsBTdjPjyMnIT8p7dF19rhPXw?e=g6nav3",
     "Precio medio rural de café en Veracruz por municipio 2003-2021 (SIAP)"),
    ("ver_mun_beneficios_cafe_1999_2009.xlsx", "EamW-vn51GFBlsfW-zNFiuABwgGfDTE1g4YedraHZ4nYbA?e=L39Y4A",
     "Beneficios de café por municipio 1999-2009 (INEGI, Censos Económicos)"),
    ("ver_unidades_produccion_cafe_2007.xlsx", "EbhBmR_4jZ9IkBBQLQGpwuAB2opIM63ZI6WZqG7-U00uZQ?e=mXA3tS",
     "Unidades de producción de café cereza 2007 (INEGI, Censo Agropecuario 2007)"),
    # Estadísticas nacionales por entidad 1980-2003 (sirven para cuadrar el año 2003)
    ("mex_edo_superficie_cultivada_1980_2003.xlsx", "Ed2AW-5Lys1Buf2uOZFPGBYBvUEw2t5rDWXqZgXIdOO6SA?e=Vpl0Ib",
     "Superficie cultivada de café cereza por entidad 1980-2003 (SIAP)"),
    ("mex_edo_superficie_cosechada_1980_2003.xlsx", "ET-00DsJG89MhHmoNEwIKvoBltG7Q7UEwSZ07kJU4FzRGQ?e=SVLqNF",
     "Superficie cosechada de café cereza por entidad 1980-2003 (SIAP)"),
    ("mex_edo_produccion_1980_2003.xlsx", "EfRfsL3xAvRHuCMhAdQmtooB9YdNLaMXhpBKRd70RAUSow?e=UcJJOW",
     "Volumen de la producción de café cereza por entidad 1980-2003 (SIAP)"),
    ("mex_edo_rendimiento_1980_2003.xlsx", "EWorPg4ZDGxCjlS5TWA-dpEBj3w1zCYjmPCJVsJgR0B8Kw?e=aaEoRr",
     "Rendimiento de café cereza por entidad 1980-2003 (SIAP)"),
    ("mex_edo_precio_medio_rural_1980_2003.xlsx", "ETkPKkX_bNZLh7ERLSUHaHEB9K7iTkC8MCkx4GyBoZMI6g?e=iAIaiG",
     "Precio medio rural de café cereza por entidad 1980-2003 (SIAP)"),
    ("mex_edo_valor_produccion_1980_2003.xlsx", "ETo2ZomxZw5KkyoTrQx1YukBSf10DquqkJBy1Cgan5bCLA?e=qsttGJ",
     "Valor de la producción de café cereza por entidad 1980-2003 (SIAP)"),
    # Internacional (contexto de mercado)
    ("int_precios_oic_variedad_1990_2022.xlsx", "EbCBJT6iJ1ZIhJwThUZ3IQkB1PgtvysMeAwMzZNbKs0q7g?e=rXt8pB",
     "Precios internacionales de café según variedad 1990-2022 (OIC)"),
    ("int_oic_produccion_consumo_precios_productor_1990_2019.xlsx",
     "ETKLWZw1kW5GrdBzZNbjx0kBvo1ADvkQCgbCp19SoBKtCg?e=svWEnv",
     "Producción, consumo, comercio y precios al productor 1990-2019 (OIC)"),
]

FICHAS = [
    "https://www.uv.mx/observacafe/files/2023/06/FichaTecnica_1_Produccion-de-cafe-cereza.pdf",
    "https://www.uv.mx/observacafe/files/2023/06/FichaTecnica_2_superficie-sembrada-de-cafe-cereza.pdf",
    "https://www.uv.mx/observacafe/files/2023/06/FichaTecnica_3_Precio-medio-rural-de-cafe-cereza.pdf",
    "https://www.uv.mx/observacafe/files/2023/06/FichaTecnica_6_indice-de-aridez.pdf",
]


def url_descarga(sesion: requests.Session, liga: str) -> str:
    r = sesion.get(liga, timeout=60)
    r.raise_for_status()
    m = re.search(r'"FileGetUrl":"([^"]*)"', r.text)
    if not m:
        raise RuntimeError(f"El visor no trae FileGetUrl: {liga}")
    return json.loads('"' + m.group(1) + '"')


def main() -> None:
    s = requests.Session()
    s.headers.update(UA)
    for nombre, ident, desc in TABLAS:
        destino = DESTINO / nombre
        print(f"UV: {nombre}")
        if destino.exists():
            descargar(SP + ident, destino, "Observatorio UV", desc)
            continue
        url = url_descarga(s, SP + ident)
        # La descarga necesita la cookie de la sesión anónima del visor
        descargar(url, destino, "Observatorio UV", f"{desc}. Liga compartida: {SP + ident}",
                  cookies=s.cookies)
    for url in FICHAS:
        descargar(url, DESTINO / "fichas_tecnicas" / url.rsplit("/", 1)[1],
                  "Observatorio UV", "Ficha técnica de indicador")


if __name__ == "__main__":
    main()
