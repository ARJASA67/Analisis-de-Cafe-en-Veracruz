# Se enfría la taza: la caída de la producción de café en Veracruz

<p align="center">
  <a href="outputs/fase7/video/Se_enfria_la_taza_con_voz.mp4">
    <img src="outputs/fase7/video/vista_previa.gif" alt="Inicio del video Se enfría la taza" width="720">
  </a>
  <br>
  <b><a href="outputs/fase7/video/Se_enfria_la_taza_con_voz.mp4">▶ Ver el video completo (7:40)</a></b>
</p>

Proyecto principal de **Análisis Multivariado y Modelos Lineales** (7.º semestre, Ciencia de Datos).
Autor: Arturo Jaramillo Salmerón.

Diagnóstico del café de Veracruz con datos públicos, para 99 municipios cafetaleros de 2003 a 2025. Responde tres preguntas:

1. ¿En qué municipios rinde mejor y peor el café, y por qué?
2. ¿Cómo afecta el clima al rendimiento del café?
3. ¿En qué conviene invertir para producir y vender mejor el café?

**Rendimiento** son las toneladas de café cereza (el fruto recién cortado) que da cada hectárea cosechada.

[![Portada de la presentación: una taza de café con el mapa de Veracruz](outputs/fase7/portada.png)](outputs/fase7/Presentacion_Cafe_Veracruz.pdf)

## Documentos finales

- [Presentación (PDF, 71 láminas)](outputs/fase7/Presentacion_Cafe_Veracruz.pdf): el proyecto completo, del dato a la decisión, con el código y la estadística de cada etapa explicados en sencillo. Es la forma más rápida de conocerlo.
- [Video "Se enfría la taza" (7:40)](outputs/fase7/video/Se_enfria_la_taza_con_voz.mp4): el proyecto en una animación. GitHub no lo reproduce en la página; hay que descargarlo. La voz se generó con [ElevenLabs](https://elevenlabs.io).
- [Documento completo (PDF, 80 páginas)](outputs/fase6/completo/preview/Proyecto_Completo_Cafe_Veracruz.pdf) y su [versión en Word](outputs/fase6/completo/Proyecto_Completo_Cafe_Veracruz.docx): el reporte técnico más los análisis complementarios, las decisiones y lo que se descartó, los errores, cómo escalarlo y los anexos con los 99 municipios
- [Reporte técnico (PDF)](outputs/fase6/reporte/preview/Reporte_Cafe_Veracruz.pdf) y su [versión en Word](outputs/fase6/reporte/Reporte_Cafe_Veracruz.docx)
- [Resumen ejecutivo de dos páginas (PDF)](outputs/fase6/resumen/preview/Resumen_Ejecutivo_Cafe_Veracruz.pdf) y su [versión en Word](outputs/fase6/resumen/Resumen_Ejecutivo_Cafe_Veracruz.docx)
- [PRD del proyecto](docs/referencias/PRD_01_cafe_veracruz.md)

## Resultados principales

- Cada hectárea pasó de dar 2.41 toneladas de café cereza en 2003 a 1.87 en 2025. El 89% de lo que falta por producir está en 35 municipios grandes que rinden poco.
- El precio pesa más que el rendimiento. Cerrar toda la brecha deja 69 millones de pesos netos al año; recibir la misma parte del precio internacional que en 2003-2007 valdría unos 529 millones.
- Con 1 °C más se perdería de 7.5% a 14.4% de la producción, según el modelo y la fuente de temperatura. Solo una de las cuatro estimaciones es significativa.
- A 10 años, vender en grupos de 200 socios regresa 1.89 pesos por cada peso. La renovación (0.22), la asistencia técnica (0.28) y la sombra (0.06) no recuperan su costo con la evidencia actual.

Los supuestos y las limitaciones están en el reporte.

## Fases

Cada fase tiene un documento de avance en `docs/fases/` que se revisa y se aprueba antes de pasar a la siguiente.

| # | Fase | Documento | Estado |
|---|---|---|---|
| 1 | Recolección de los datos | [FASE_1_Recoleccion.md](docs/fases/FASE_1_Recoleccion.md) | Aprobada |
| 2 | Análisis exploratorio y limpieza | [FASE_2_EDA_Limpieza.md](docs/fases/FASE_2_EDA_Limpieza.md) | Aprobada |
| 3 | Verificación de supuestos y calidad de los datos | [FASE_3_Supuestos_Calidad.md](docs/fases/FASE_3_Supuestos_Calidad.md) | Aprobada |
| 4 | Construcción de los algoritmos y modelos | [FASE_4_Algoritmos_Modelos.md](docs/fases/FASE_4_Algoritmos_Modelos.md) | Aprobada |
| 5 | Resultados e interpretación | [FASE_5_Resultados_Interpretacion.md](docs/fases/FASE_5_Resultados_Interpretacion.md) | Aprobada |
| 6 | Construcción del reporte | [FASE_6_Reporte.md](docs/fases/FASE_6_Reporte.md) | Aprobada |
| 7 | Construcción de la presentación | [FASE_7_Presentacion.md](docs/fases/FASE_7_Presentacion.md) | Aprobada |

## Estructura

```
data/raw/                 Datos tal como se descargaron. Solo se versiona MANIFIESTO.csv (fuente, URL, fecha y SHA-256).
data/processed/           Bases limpias para el análisis. No se versionan, se regeneran con los scripts.
scripts/00_ejecutar_todo.py   Corre el proyecto completo.
scripts/01_recoleccion/   Un script por fuente y la verificación de los crudos.
scripts/02_limpieza/      Panel municipal, clima, uniones y análisis exploratorio.
scripts/03_supuestos/     Imputación, supuestos y calidad (Python y R).
scripts/04_modelos/       Factores, clustering, discriminante, regresión, logística y escenarios (R y Python).
scripts/05_resultados/    Beneficio y costo, respuestas a las preguntas e insumos para dashboards.
scripts/06_reporte/       Figuras y texto de los documentos, y cotejo de cifras del reporte y del resumen.
scripts/07_presentacion/  Láminas de la presentación, dibujadas desde las tablas, y su PDF. También los datos, los sonidos y la voz del video.
outputs/                  Tablas, figuras y documentos, en una carpeta por fase, más dashboards.
docs/                     Documentos por fase, PRD, costos y guía de los dashboards.
```

## Reproducir

Requisitos: Python 3.14 y R 4.6. Los paquetes se instalan una sola vez:

```
python -m pip install -r requirements.txt
Rscript scripts/03_supuestos/instalar_paquetes.R
```

Con los datos crudos ya en `data/raw/`, todo corre con un comando y tarda unos 10 minutos:

```
python scripts/00_ejecutar_todo.py
```

Primero verifica cada archivo crudo contra su huella SHA-256 y al final genera los tres documentos.

- **Sin los datos crudos** hay que agregar `--descargar`. INEGI y Banxico piden un token gratuito, que va en un archivo `.env` en la raíz como `INEGI_TOKEN` y `BANXICO_TOKEN`, y ERA5-Land una cuenta de Copernicus; esa descarga tarda horas. Algunos archivos se bajaron o capturaron a mano, como indica [FASE_1_Recoleccion.md](docs/fases/FASE_1_Recoleccion.md).
- **Los tres Word** necesitan además Microsoft Word y la carpeta `.herramientas/`, que no está en el repositorio. Sin ella corren todos los pasos menos los tres últimos.
