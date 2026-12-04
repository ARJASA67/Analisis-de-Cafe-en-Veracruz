"""Rutas y utilidades comunes de la Fase 2 (EDA y limpieza).

Regla: los crudos de data/raw nunca se modifican. Lo intermedio va a data/interim
(no se versiona) y las tablas limpias a data/processed.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
INTERIM = RAIZ / "data" / "interim"
PROCESSED = RAIZ / "data" / "processed"
SALIDA = RAIZ / "outputs" / "fase2"
for _d in (INTERIM, PROCESSED, SALIDA):
    _d.mkdir(parents=True, exist_ok=True)

ANIOS = range(2003, 2026)  # periodo de estudio del PRD
UMBRALES = (8, 10, 12)     # años con cosecha para llamar "cafetalero" a un municipio (PRD 5.3)


def norm(s: str) -> str:
    """Nombre sin acentos, en minúsculas y sin signos, para comparar nombres."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def inpc_anual() -> pd.Series:
    """INPC de INEGI (serie 910392), promedio anual, del corte más reciente."""
    arch = sorted((RAW / "mercado/inflacion").glob("INEGI_INPC_910392_mensual_corte_*.json"))[-1]
    obs = json.loads(arch.read_text(encoding="utf-8"))["Series"][0]["OBSERVATIONS"]
    s = pd.Series({o["TIME_PERIOD"]: float(o["OBS_VALUE"]) for o in obs if o["OBS_VALUE"]})
    anio = s.index.str[:4].astype(int)
    meses = s.groupby(anio).size()
    prom = s.groupby(anio).mean()
    return prom[meses == 12]  # solo años completos


def guardar_json(obj: dict, nombre: str) -> None:
    (SALIDA / nombre).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str),
                                 encoding="utf-8")
