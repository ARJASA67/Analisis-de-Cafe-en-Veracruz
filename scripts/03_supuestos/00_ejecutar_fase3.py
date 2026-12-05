"""Corre la Fase 3 completa: panel de modelado (Python), supuestos (R) y figuras (Python).

Uso, desde la raíz del proyecto: python scripts/03_supuestos/00_ejecutar_fase3.py
Requiere los procesados de la Fase 2 (scripts/02_limpieza) y R 4.6 con los paquetes de
docs/fases/FASE_3_Supuestos_Calidad.md, sección 3.
"""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).parent
RAIZ = AQUI.parents[1]


def rscript() -> str:
    r = shutil.which("Rscript") or next(iter(sorted(glob.glob("C:/Program Files/R/R-*/bin/Rscript.exe"), reverse=True)), None)
    if not r:
        sys.exit("No encontré Rscript: instala R 4.6 o agrégalo al PATH.")
    return r


def correr(cmd: list[str]) -> None:
    print(">>", " ".join(Path(c).name if i < 2 else c for i, c in enumerate(cmd)), flush=True)
    subprocess.run(cmd, cwd=RAIZ, check=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})


if __name__ == "__main__":
    correr([sys.executable, str(AQUI / "01_panel_modelado.py")])
    correr([rscript(), str(AQUI / "02_supuestos.R")])
    correr([sys.executable, str(AQUI / "03_figuras.py")])
