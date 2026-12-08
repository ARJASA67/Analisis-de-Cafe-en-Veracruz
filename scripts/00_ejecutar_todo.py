"""Corre el proyecto completo con un solo comando, desde los datos crudos hasta los documentos en Word.

    python scripts/00_ejecutar_todo.py                 usa los crudos que ya están en data/raw
    python scripts/00_ejecutar_todo.py --descargar     antes baja lo que falte (ver los avisos)
    python scripts/00_ejecutar_todo.py --desde 04_modelos/06_escenarios.R

Siempre empieza por verificar cada archivo crudo contra su huella SHA-256 del manifiesto.
Se detiene en el primer script que falle. Sobrescribe data/processed y outputs, incluidos los
Word de outputs/fase6: si los editaste a mano, guarda antes una copia con otro nombre.

Avisos de --descargar: INEGI y Banxico necesitan tokens en .env; ERA5-Land necesita una cuenta del
CDS en ~/.cdsapirc y tarda horas. Las declaratorias del DOF se capturaron a mano.

Requisitos: requirements.txt, R 4.6 con scripts/03_supuestos/instalar_paquetes.R y, para los Word,
Microsoft Word y la carpeta .herramientas (ver docs/fases/FASE_6_Reporte.md, sección 2).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
F6 = "outputs/fase6"

DESCARGA = ["01_recoleccion/00_ejecutar_fase1.py", "01_recoleccion/11_clima_era5land.py", "01_recoleccion/12_gaez.py"]
PASOS: list[list[str]] = [[x] for x in (
    "01_recoleccion/99_verificar_fase1.py",
    "01_recoleccion/11_clima_era5land.py",
    "02_limpieza/01_panel_siap.py", "02_limpieza/02_clima_municipal.py", "02_limpieza/03_variables_clima.py",
    "02_limpieza/03b_altitud_cafe.py", "02_limpieza/04_uniones.py", "02_limpieza/05_eda.py",
    "03_supuestos/01_panel_modelado.py", "03_supuestos/02_supuestos.R", "03_supuestos/03_figuras.py",
    "04_modelos/01_pca_factores.R", "04_modelos/02_clustering.R", "04_modelos/03_discriminante.R", "04_modelos/04_regresion.R",
    "04_modelos/05_logistica.R", "04_modelos/06_escenarios.R", "04_modelos/07_consultas_factores.R", "04_modelos/08_optimos.R",
    "04_modelos/09_proyeccion_2027.R", "04_modelos/10_gaez_unam.py", "04_modelos/11_clima_diario.py",
    "04_modelos/11b_clima_diario_modelos.R", "04_modelos/11c_escenarios_era5.R",
    "05_resultados/01_insumos_dashboards.py", "05_resultados/02_beneficio_costo.py", "05_resultados/03_preguntas.py",
    "06_reporte/01_figuras_reporte.py", "06_reporte/02_contenido_reporte.py", "06_reporte/04_resumen_ejecutivo.py",
    "06_reporte/03_cotejo_cifras.py", "06_reporte/08_cafe_por_estado.py", "06_reporte/06_completo.py",
    "06_reporte/05_titulo_objetivo.py", "06_reporte/07_materia.R", "06_reporte/07_materia.py")]
PASOS[1].append("--solo-diarias")      # las diarias se calculan de los archivos por hora, sin conectarse
PASOS += [["06_reporte/generar_docx.py", f"{F6}/{d}/spec.json", "-o", f"{F6}/{d}/{nombre}.docx", "--preview", f"{F6}/{d}/preview"]
          for d, nombre in (("reporte", "Reporte_Cafe_Veracruz"), ("resumen", "Resumen_Ejecutivo_Cafe_Veracruz"),
                            ("completo", "Proyecto_Completo_Cafe_Veracruz"), ("titulo", "Titulo_Objetivo_Cafe_Veracruz"),
                            ("materia", "Proyecto_AML_Cafe_Veracruz"))]
PASOS += [["06_reporte/09_panfleto.py"]]
# Estos documentos no se publican: si sus scripts no están, sus pasos se saltan
NO_PUBLICOS = {"titulo": "05_titulo_objetivo.py", "materia": "07_materia.py"}
PASOS = [p for p in PASOS if (AQUI / p[0]).exists() and not any(len(p) > 1 and f"{F6}/{d}/" in p[1] and not (AQUI / "06_reporte" / s).exists()
                                                                 for d, s in NO_PUBLICOS.items())]


def rscript() -> str:
    r = shutil.which("Rscript") or next(iter(sorted(glob.glob("C:/Program Files/R/R-*/bin/Rscript.exe"), reverse=True)), None)
    if not r:
        sys.exit("No encontré Rscript: instala R 4.6 o agrégalo al PATH.")
    return r


def crudos_dañados() -> dict:
    """99_verificar_fase1.py solo informa; aquí se detiene si un crudo falta o cambió."""
    r = json.loads((RAIZ / "outputs/fase1/resumen_verificacion.json").read_text(encoding="utf-8"))["integridad"]
    return {k: v for k, v in r.items() if k not in ("ok", "sin registro")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--descargar", action="store_true", help="baja antes los crudos que falten")
    ap.add_argument("--desde", help="empieza en este paso, p. ej. 04_modelos/06_escenarios.R")
    a = ap.parse_args()
    pasos = ([[x] for x in DESCARGA] if a.descargar else []) + PASOS
    if a.desde:
        nombres = [p[0] for p in pasos]
        if a.desde not in nombres:
            sys.exit("Ese paso no existe. Opciones:\n  " + "\n  ".join(nombres))
        pasos = pasos[nombres.index(a.desde):]
    entorno = {**os.environ, "PYTHONUTF8": "1"}
    r, inicio = rscript(), time.time()
    for i, (script, *args) in enumerate(pasos, 1):
        print(f"\n===== [{i}/{len(pasos)}] {script} =====", flush=True)
        t = time.time()
        programa = r if script.endswith(".R") else sys.executable
        cod = subprocess.run([programa, str(AQUI / script), *args], cwd=RAIZ, env=entorno).returncode
        print(f"----- {script}: {'bien' if cod == 0 else f'FALLÓ ({cod})'}, {time.time() - t:.0f} s", flush=True)
        if script.endswith("99_verificar_fase1.py") and not cod and (mal := crudos_dañados()):
            sys.exit(f"Hay crudos que no coinciden con el manifiesto: {mal}. Ver outputs/fase1/integridad_manifiesto.csv")
        if cod:
            sys.exit(f"Se detuvo en {script}. Corrige y sigue con: python scripts/00_ejecutar_todo.py --desde {script}")
    print(f"\nListo: {len(pasos)} pasos en {(time.time() - inicio) / 60:.1f} minutos.")


if __name__ == "__main__":
    main()
