"""Utilidades comunes de la Fase 1 (recolección).

Reglas del PRD (sección 8):
- Los datos crudos se guardan tal como se descargaron y nunca se modifican.
- Cada archivo queda registrado en data/raw/MANIFIESTO.csv con su fuente, URL,
  fecha de descarga, tamaño y huella SHA-256.
"""
from __future__ import annotations

import csv
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
MANIFIESTO = RAW / "MANIFIESTO.csv"
CAMPOS = ["fuente", "archivo", "url", "fecha_descarga_utc", "bytes", "sha256", "nota"]
UA = {"User-Agent": "Mozilla/5.0 (proyecto academico AML; descarga de datos abiertos)"}


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _leer_manifiesto() -> dict[str, dict]:
    if not MANIFIESTO.exists():
        return {}
    with open(MANIFIESTO, encoding="utf-8", newline="") as f:
        return {r["archivo"]: r for r in csv.DictReader(f)}


def _escribir_manifiesto(filas: dict[str, dict]) -> None:
    MANIFIESTO.parent.mkdir(parents=True, exist_ok=True)
    with open(MANIFIESTO, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for k in sorted(filas):
            w.writerow(filas[k])


def registrar(ruta: Path, fuente: str, url: str, nota: str = "") -> dict:
    """Agrega o actualiza la fila del archivo en el manifiesto."""
    filas = _leer_manifiesto()
    rel = ruta.relative_to(RAW).as_posix()
    fila = {
        "fuente": fuente,
        "archivo": rel,
        "url": url,
        "fecha_descarga_utc": datetime.fromtimestamp(ruta.stat().st_mtime, timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "bytes": ruta.stat().st_size,
        "sha256": sha256(ruta),
        "nota": nota,
    }
    filas[rel] = fila
    _escribir_manifiesto(filas)
    return fila


def leer_token(nombre: str) -> str | None:
    """Lee un token de API de la variable de entorno o del archivo .env de la raíz.

    El .env está en .gitignore; los tokens nunca se imprimen ni van al manifiesto.
    """
    import os
    if os.environ.get(nombre):
        return os.environ[nombre].strip()
    env = RAIZ / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8-sig").splitlines():
            k, sep, v = linea.partition("=")
            if sep and not linea.lstrip().startswith("#") and k.strip() == nombre:
                return v.strip().strip("'\"") or None
    return None


def descargar(url: str, destino: Path, fuente: str, nota: str = "",
              reintentos: int = 3, timeout: int = 300, url_registro: str | None = None,
              **kw) -> Path:
    """Descarga url a destino si no existe todavía y lo registra.

    Si el archivo ya existe no se vuelve a bajar: los crudos son intocables.
    url_registro es la URL que se anota en el manifiesto (sin token) cuando la
    URL real lleva credenciales.
    """
    url_registro = url_registro or url
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() and destino.stat().st_size > 0:
        print(f"  ya existe: {destino.relative_to(RAIZ)}")
        if destino.relative_to(RAW).as_posix() not in _leer_manifiesto():
            registrar(destino, fuente, url_registro, nota)
        return destino
    ultimo_error = None
    encabezados = {**UA, **kw.pop("headers", {})}
    for intento in range(1, reintentos + 1):
        try:
            with requests.get(url, headers=encabezados, stream=True, timeout=timeout, **kw) as r:
                r.raise_for_status()
                # Algunos portales (INEGI, Akamai) responden 200 con una página HTML de error
                tipo = r.headers.get("content-type", "")
                if "text/html" in tipo and destino.suffix.lower() not in (".html", ".htm"):
                    raise RuntimeError(f"el servidor devolvió HTML en lugar de datos ({tipo})")
                tmp = destino.with_suffix(destino.suffix + ".tmp")
                with open(tmp, "wb") as f:
                    for bloque in r.iter_content(1 << 20):
                        f.write(bloque)
                tmp.replace(destino)
            fila = registrar(destino, fuente, url_registro, nota)
            print(f"  ok {destino.relative_to(RAIZ)} ({int(fila['bytes']):,} bytes)")
            return destino
        except Exception as e:  # noqa: BLE001
            # Los mensajes de requests incluyen la URL: se cambia por la que no lleva token
            ultimo_error = str(e).replace(url, url_registro)
            print(f"  intento {intento} falló: {ultimo_error}")
            time.sleep(3 * intento)
    raise RuntimeError(f"No se pudo descargar {url_registro}: {ultimo_error}")
