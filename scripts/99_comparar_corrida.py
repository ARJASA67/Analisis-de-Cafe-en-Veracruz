"""Compara las salidas de dos corridas del proyecto (PRD, regla 10).

    python -X utf8 scripts/99_comparar_corrida.py CARPETA_DE_LA_OTRA_CORRIDA

Revisa data/processed y outputs. Un archivo queda "idéntico" si coincide byte a byte; en CSV, JSON y
GeoJSON también se da la mayor diferencia relativa entre números, y se exige que el texto sea igual. De las
imágenes se da la parte de pixeles que cambia. Los Word y los PDF llevan fecha interna, así que se
comparan por su spec.json. Escribe outputs/fase6/cotejo/corrida_completa.csv.
"""
import io
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
OTRA = Path(sys.argv[1]).resolve()
SAL = RAIZ / "outputs/fase6/cotejo/corrida_completa.csv"
OMITIR = {".docx", ".pdf", ".jpg", ".log"}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def dif(a, b):
    """Mayor diferencia relativa entre dos valores; infinito si el texto no es igual."""
    if a == b:
        return 0.0
    x, y = num(a), num(b)
    if x is None or y is None:
        return math.inf
    if math.isnan(x) and math.isnan(y):
        return 0.0
    return abs(x - y) / max(abs(x), abs(y), 1e-12)


def hojas(o, ruta=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from hojas(v, f"{ruta}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from hojas(v, f"{ruta}/{i}")
    else:
        yield ruta, o


def lee(p: Path, raiz: Path) -> bytes:
    """El archivo sin la carpeta de su corrida, que los spec.json guardan en la ruta de cada figura."""
    x = p.read_bytes()
    return x.replace(json.dumps(str(raiz))[1:-1].encode(), b"RAIZ") if p.name == "spec.json" else x


def compara(a: Path, b: Path):
    x, y = lee(a, RAIZ), lee(b, OTRA)
    if x == y:
        return "idéntico", 0.0, ""
    if a.suffix == ".csv":
        p, q = (pd.read_csv(io.BytesIO(z), dtype=str, keep_default_na=False) for z in (x, y))
        if p.shape != q.shape or list(p) != list(q):
            return "DISTINTO", math.inf, f"forma {p.shape} y {q.shape}"
        d = [(dif(u, v), f"{c}, fila {i}: {u} y {v}") for c in p for i, (u, v) in enumerate(zip(p[c], q[c])) if u != v]
    elif a.suffix in (".json", ".geojson"):
        p, q = (dict(hojas(json.loads(z.decode("utf-8")))) for z in (x, y))
        if p.keys() != q.keys():
            return "DISTINTO", math.inf, "llaves: " + ", ".join(sorted(p.keys() ^ q.keys())[:5])
        d = [(dif(p[k], q[k]), f"{k}: {p[k]} y {q[k]}") for k in p if p[k] != q[k]]
    elif a.suffix == ".png":
        p, q = (np.asarray(Image.open(io.BytesIO(z)).convert("RGB")).astype(int) for z in (x, y))
        if p.shape != q.shape:
            return "DISTINTO", math.inf, f"tamaño {p.shape} y {q.shape}"
        m = float((abs(p - q).max(axis=2) > 8).mean())
        return ("mismos pixeles" if m == 0 else "DISTINTO"), m, f"{100 * m:.3f}% de los pixeles"
    else:
        return "DISTINTO", math.inf, ""
    peor = max(d, default=(0.0, "solo cambia el formato"), key=lambda t: t[0])
    return ("iguales hasta 1e-6" if peor[0] <= 1e-6 else "DISTINTO"), peor[0], f"{len(d)} valores; {peor[1]}"


filas = []
for base in ("data/processed", "outputs"):
    listas = [{p.relative_to(r).as_posix() for p in (r / base).rglob("*") if p.is_file() and p.suffix not in OMITIR} for r in (RAIZ, OTRA)]
    for f in sorted(listas[0] | listas[1]):
        if (RAIZ / f) == SAL:
            continue
        if f not in listas[0] or f not in listas[1]:
            filas.append((f, "solo aquí" if f in listas[0] else "solo en la otra", None, ""))
        else:
            filas.append((f, *compara(RAIZ / f, OTRA / f)))
R = pd.DataFrame(filas, columns=["archivo", "resultado", "mayor_diferencia", "detalle"])
R.to_csv(SAL, index=False, encoding="utf-8")
print(R.groupby([R.archivo.str.extract(r"\.(\w+)$")[0], "resultado"]).size().to_string())
for r in R[~R.resultado.isin(["idéntico", "mismos pixeles"])].itertuples():
    print(f"{r.resultado}: {r.archivo}  {r.mayor_diferencia}  {str(r.detalle)[:220]}")
