"""Rutas y utilidades comunes de la Fase 3 (supuestos y calidad)."""
from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PROCESSED = RAIZ / "data" / "processed"
SALIDA = RAIZ / "outputs" / "fase3"
SALIDA.mkdir(parents=True, exist_ok=True)

ANIOS = range(2003, 2026)
SEMILLA = 20261204


def guardar_json(obj: dict, nombre: str) -> None:
    (SALIDA / nombre).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
