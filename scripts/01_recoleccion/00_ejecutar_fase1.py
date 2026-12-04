"""Corre toda la Fase 1 de cero con un solo comando:

    python scripts/01_recoleccion/00_ejecutar_fase1.py

Cada script se salta los archivos que ya existen (los crudos no se vuelven a bajar ni se
modifican) y al final se verifica la integridad contra data/raw/MANIFIESTO.csv.
Los scripts corren en serie porque todos escriben el mismo manifiesto.
"""
import runpy
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

PASOS = [
    "01_siap.py",
    "02_observatorio_uv.py",
    "03_clima_smn.py",
    "04_clima_terraclimate.py",
    "05_clima_unam.py",
    "06_socioeconomico.py",
    "07_mercado.py",
    "08_eventos.py",
    "09_mercado_api.py",
    "10_geo_altitud.py",
    "99_verificar_fase1.py",
]

if __name__ == "__main__":
    for paso in PASOS:
        print(f"\n===== {paso} =====")
        runpy.run_path(str(AQUI / paso), run_name="__main__")
