# Fase 7. Construcción de la presentación

**Proyecto:** Se enfría la taza: la caída de la producción de café en Veracruz ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 7 y 8 de diciembre de 2026 (sesiones 22 a 28)
**Estado:** aprobada por Arturo: la presentación el 7 de diciembre de 2026 (sesión 26) y el video el 8 de diciembre (sesión 28)
**Entrega:** 9 de diciembre de 2026

---

## 1. Resumen de la fase

La [presentación](../../outputs/fase7/Presentacion_Cafe_Veracruz.pdf) tiene 71 láminas y está hecha para entender el proyecto sin abrir cada archivo. Cuenta el proyecto como el proceso del café, y cada capítulo es también una etapa de ciencia de datos:

| # | Capítulo | Etapa del proyecto | Láminas |
|---|---|---|---|
| | Apertura | Problema, preguntas y recorrido | 1 a 8 |
| 1 | Cosecha | Recolección de datos | 9 a 14 |
| 2 | Beneficio | Limpieza, uniones y exploración | 15 a 24 |
| 3 | Catación | Supuestos y calidad | 25 a 29 |
| 4 | Tueste | Análisis multivariado | 30 a 43 |
| 5 | Extracción | Modelos lineales | 44 a 56 |
| 6 | La taza | Resultados | 57 a 65 |
| 7 | La receta | Reproducibilidad | 66 a 71 |

Las láminas de técnica dicen el resultado en el título, la técnica y la herramienta debajo, y casi todas llevan una explicación corta con el encabezado "En simple". Al pie está la liga al script o documento del que salen.

---

## 2. Qué se hizo y cómo se reproduce

```
python -X utf8 scripts/07_presentacion/02_presentacion_cafe.py
```

Necesita las tablas de `outputs/`, los datos de `data/` y Microsoft Edge o Google Chrome para hacer el PDF. Va aparte de `00_ejecutar_todo.py`.

| Archivo de `scripts/07_presentacion/` | Qué hace |
|---|---|
| `02_presentacion_cafe.py` | Revisa las cifras, escribe las láminas y hace el PDF |
| `laminas_datos.py` | Apertura y capítulos 1 a 3 |
| `laminas_modelos.py` | Capítulos 4 y 5 |
| `laminas_resultados.py` | Capítulos 6 y 7 |
| `piezas_cafe.py`, `armado_cafe.py` | Paleta, dibujos, gráficas, mapas, código con color y formato de las láminas |
| `ver_laminas.py` | Junta varias láminas en una imagen para revisarlas |

---

## 3. Qué se verificó

- **Cifras.** Las gráficas se dibujan desde las tablas de las fases. El script compara las cifras principales escritas a mano con las tablas, y los parámetros (remuestras, umbrales, tasa) con los scripts que los usan. Si algo no coincide, se detiene.
- **Textos.** El navegador mide cada lámina y avisa si un texto se sale o se encima con otro. La última corrida no encontró ninguno.
- **Conteo de código.** Las 12,833 líneas de la lámina 70 son las del análisis y los documentos. No cuentan los scripts de esta presentación.

---

## 4. Decisiones

| Tema | Decisión |
|---|---|
| Colores | Cafés, crema y verdes. El rojo cereza se usa sobre todo para pérdidas. Cada zona cafetalera tiene además su propio marcador, para distinguirla sin depender del color |
| Calor | Se da como rango y la lámina dice que solo la estimación más alta es significativa |
| Alcance | La lámina 65, "Cómo leer estos resultados", aclara que los modelos muestran asociación y qué cifras son topes o supuestos |

---

## 5. Video

["Se enfría la taza"](../../outputs/fase7/video/Se_enfria_la_taza_con_voz.mp4) dura 7:40 (el máximo son 8:00). Es una animación de corrido, sin láminas, con 17 escenas centradas en las gráficas y con temática de café. Sus [subtítulos](../../outputs/fase7/video/Se_enfria_la_taza_con_voz.srt) van aparte. El proyecto de la animación y los audios no están en el repositorio.

| Parte | Cómo se hizo |
|---|---|
| Animación | Remotion, con los datos y las tablas del proyecto |
| Voz | Generada con inteligencia artificial en [ElevenLabs](https://elevenlabs.io) (plan gratuito, uso no comercial). El texto de la narración lo revisó y ajustó Arturo |
| Música y efectos | Hechos con Python (`06_sonidos.py`), sin grabaciones de terceros |

| Archivo de `scripts/07_presentacion/` | Qué hace |
|---|---|
| `03_propuesta_video.py` | Escenas, explicaciones agregadas y tiempos de la animación; comprueba que sus cifras estén en la presentación |
| `04_datos_video.py`, `05_datos_escenas.py` | Datos de las escenas |
| `06_sonidos.py` | Música y efectos |
| `07_unir_voz.py` | Une la voz con el video y baja la música mientras se habla |
| `08_ajustar_a_voz.py` | Ajusta la duración de cada escena a su audio y escribe el guion y los subtítulos |

**Crédito de la voz:** elevenlabs.io

---

## 6. Aprobación

- [x] Revisé la presentación
- [x] Aprobé la propuesta del video
- [x] Revisé el video terminado
