"""Fuentes socioeconómicas y geográficas (corte transversal municipal).

1. INEGI, Censo Agropecuario 2022, datos abiertos (https://www.inegi.org.mx/programas/ca/2022/#datos_abiertos)
   - upagro: 80 tablas por entidad y MUNICIPIO, varias también por cultivo (café incluido):
     superficie y producción, tecnología, crédito y seguro, siniestros, problemas,
     edad, escolaridad, lengua indígena, mano de obra, acciones ambientales.
   - upaf, superficie, upfores: totales y superficie geográfica.
   - Resultados definitivos de Veracruz (PDF) como referencia de cuadre.
2. INEGI, Censo de Población y Vivienda 2020, ITER de Veracruz (renglones municipales).
3. CONAPO, índice de marginación municipal 2020 (y 2015, 2010 para contexto).
   El dominio conapo.gob.mx ya no resuelve; los archivos viven en conapo.segob.gob.mx.
4. INEGI, Marco Geoestadístico: límites municipales de Veracruz en GeoJSON
   (servicio wscatgeo v2), para asignar clima a municipios en la Fase 2.
"""
from _descarga import RAW, descargar

CA = "https://www.inegi.org.mx/contenidos/programas/ca/2022/"
CONAPO = "https://conapo.segob.gob.mx/work/models/CONAPO/Datos_Abiertos/Municipio/"

ARCHIVOS = [
    # (url, ruta relativa en data/raw, fuente, nota)
    (CA + "datosabiertos/ca_2022_upagro_csv.zip", "inegi_ca2022/ca_2022_upagro_csv.zip",
     "INEGI Censo Agropecuario 2022", "Unidades de producción agropecuaria, tablas municipales"),
    (CA + "datosabiertos/ca_2022_upaf_csv.zip", "inegi_ca2022/ca_2022_upaf_csv.zip",
     "INEGI Censo Agropecuario 2022", "Universo de unidades de producción, total nacional"),
    (CA + "datosabiertos/ca_2022_superficie_csv.zip", "inegi_ca2022/ca_2022_superficie_csv.zip",
     "INEGI Censo Agropecuario 2022", "Superficie geográfica y cartográfica por municipio"),
    (CA + "datosabiertos/ca_2022_upfores_csv.zip", "inegi_ca2022/ca_2022_upfores_csv.zip",
     "INEGI Censo Agropecuario 2022", "Unidades de producción forestal, por entidad"),
    (CA + "doc/ca2022_rdVER.pdf", "inegi_ca2022/ca2022_rdVER.pdf",
     "INEGI Censo Agropecuario 2022", "Resultados definitivos, Veracruz"),
    ("https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/iter/iter_30_cpv2020_csv.zip",
     "inegi_censo2020/iter_30_cpv2020_csv.zip", "INEGI Censo 2020",
     "Principales resultados por localidad (ITER), Veracruz; incluye renglones municipales"),
    (CONAPO + "IMM_2020.xlsx", "conapo/IMM_2020.xlsx", "CONAPO", "Índice de marginación municipal 2020"),
    (CONAPO + "IMM_DP2_2015.xlsx", "conapo/IMM_DP2_2015.xlsx", "CONAPO",
     "Índice de marginación municipal 2015 (método DP2)"),
    (CONAPO + "IMM_DP2_2010.xlsx", "conapo/IMM_DP2_2010.xlsx", "CONAPO",
     "Índice de marginación municipal 2010 (método DP2)"),
    ("https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgem/30", "inegi_mg/mgem_30_veracruz.geojson",
     "INEGI Marco Geoestadístico", "Límites municipales de Veracruz (212 municipios), servicio wscatgeo v2"),
]


def main() -> None:
    for url, rel, fuente, nota in ARCHIVOS:
        print(f"{fuente}: {rel}")
        descargar(url, RAW / rel, fuente, nota)


if __name__ == "__main__":
    main()
