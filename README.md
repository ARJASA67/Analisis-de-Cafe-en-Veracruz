# Café de Veracruz: productividad, clima y mercado

Proyecto principal de **Análisis Multivariado y Modelos Lineales** (7.º semestre, Ciencia de Datos).
Autor: Arturo Jaramillo Salmerón.

El PRD completo está en [docs/referencias/PRD_01_cafe_veracruz.md](docs/referencias/PRD_01_cafe_veracruz.md).

## Fases

Cada fase tiene un documento de avance en `docs/fases/` que se revisa y se aprueba antes de pasar a la siguiente.

| # | Fase | Documento | Estado |
|---|---|---|---|
| 1 | Recolección de los datos | [FASE_1_Recoleccion.md](docs/fases/FASE_1_Recoleccion.md) | En revisión |
| 2 | Análisis exploratorio y limpieza | | Pendiente |
| 3 | Verificación de supuestos y calidad de los datos | | Pendiente |
| 4 | Construcción de los algoritmos y modelos | | Pendiente |
| 5 | Resultados e interpretación | | Pendiente |
| 6 | Construcción del reporte | | Pendiente |
| 7 | Construcción de la presentación | | Pendiente |

## Estructura

```
data/raw/         Datos tal como se descargaron (no se editan). MANIFIESTO.csv guarda fuente, URL, fecha y SHA-256.
data/interim/     Intermedios de limpieza (no se versionan).
data/processed/   Bases limpias para el análisis.
scripts/01_recoleccion/   Un script por fuente y la verificación de la fase.
outputs/fase1/    Resultados de la verificación de la Fase 1.
docs/fases/       Documentos de avance por fase.
docs/referencias/ PRD y material de consulta.
```

## Reproducir

Requisitos: Python 3.14 con los paquetes de `requirements.txt` y R 4.6 (desde la Fase 3).

```
python -m pip install -r requirements.txt
python scripts/01_recoleccion/00_ejecutar_fase1.py
```

El segundo comando descarga todo lo que falte en `data/raw/` y al final verifica cada archivo contra su huella SHA-256.
Los archivos pesados de clima (`*.nc`, `*.tif`) no se versionan en git; se reconstruyen con el mismo comando.
