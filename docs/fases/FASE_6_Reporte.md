# Fase 6. Construcción del reporte

**Proyecto:** Se enfría la taza: la caída de la producción de café en Veracruz ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 6 y 7 de diciembre de 2026 (sesiones 12 a 21)
**Estado:** aprobada por Arturo el 7 de diciembre de 2026 (sesión 21)
**Entrega:** 9 de diciembre de 2026

---

## 1. Resumen de la fase

Quedaron tres documentos públicos en Word y PDF:

| Documento | Extensión | Para quién |
|---|---|---|
| [Reporte técnico](../../outputs/fase6/reporte/Reporte_Cafe_Veracruz.docx) | 47 páginas, 19 figuras, 71 referencias | El profesor y quien quiera revisar el método |
| [Resumen ejecutivo](../../outputs/fase6/resumen/Resumen_Ejecutivo_Cafe_Veracruz.docx) | 2 páginas, 1 figura, 2 tablas | SADER y SEDARPA |
| [Documento completo](../../outputs/fase6/completo/Proyecto_Completo_Cafe_Veracruz.docx) | 79 páginas, 22 figuras, 54 tablas, 71 referencias | Quien quiera ver todo, también las decisiones y los errores |

1. **Las cifras cuadran.** Un script compara 264 frases con números (233 del reporte y 31 del resumen) contra los CSV, los JSON y los datos. Las 264 cuadran.
2. **El cotejo encontró errores de redacción, ya corregidos.** El más importante es el del calor: el reporte decía que el signo era negativo en todas las versiones, y no es así (sección 5).
3. **Hay texto escrito en tu nombre que debes revisar.** Son las hipótesis y la reflexión personal de las Conclusiones (sección 6).
4. **El proyecto se volvió a correr completo desde los datos crudos** (regla 10 del PRD) y da lo mismo: los 33 pasos terminaron en 10 minutos y las cifras, las figuras y el texto de los dos documentos coinciden (sección 5). Esa corrida es de la sesión 17, anterior al documento completo.

**Cambios de las sesiones 19 a 21:**

- **Título.** Antes era "Café de Veracruz: productividad, clima y mercado". Los documentos de las Fases 1 a 5 y el PRD lo conservan porque son el registro del trabajo.
- **Objetivo general.** "Cuánto cuesta el clima" ahora dice "cuánto dinero se pierde por el clima".
- **Documento completo.** Reutiliza las secciones del reporte sin reescribirlas. El dato nuevo es un conteo del café en todo el país: 486 municipios cumplen la regla de municipio cafetalero, 99 de ellos en Veracruz.
- **Documentos derivados.** Hay otros tres que no se publican. Sus scripts tampoco están en el repositorio y `00_ejecutar_todo.py` se salta sus pasos si no los encuentra.

---

## 2. Qué se hizo y cómo se reproduce

| Paso | Script | Salida |
|---|---|---|
| Figuras a tamaño de página | `01_figuras_reporte.py` | 19 imágenes en `outputs/fase6/figuras/` |
| Texto y tablas del reporte | `02_contenido_reporte.py`, con `sec_*.py` y `comun_reporte.py` | `outputs/fase6/reporte/spec.json` |
| Texto y tablas del resumen | `04_resumen_ejecutivo.py` | `outputs/fase6/resumen/spec.json` |
| Cotejo de cifras | `03_cotejo_cifras.py` | `outputs/fase6/cotejo/` |
| Café por estado | `08_cafe_por_estado.py` | Dos CSV en `outputs/fase6/completo/` |
| Texto y tablas del documento completo | `06_completo.py`, con `sec_complementos.py` y `sec_proceso.py` | `outputs/fase6/completo/spec.json` y 3 figuras `rep_com_*` |
| Conversión a Word y vista previa | `generar_docx.py` | Los tres `.docx`, su PDF y las páginas como imagen |

**Todo el proyecto, con un solo comando** (regla 9 del PRD). Verifica las huellas de los datos crudos, corre las Fases 2 a 6 en orden y termina con los Word:

```powershell
python scripts/00_ejecutar_todo.py
```

Con `--desde 04_modelos/06_escenarios.R` empieza en ese paso, y con `--descargar` baja antes los crudos que falten.

**Solo la Fase 6.** Los scripts están en `scripts/06_reporte/`. Se corren desde la raíz y en este orden:

```powershell
python -X utf8 scripts/06_reporte/01_figuras_reporte.py
```

```powershell
python -X utf8 scripts/06_reporte/02_contenido_reporte.py
```

```powershell
python -X utf8 scripts/06_reporte/04_resumen_ejecutivo.py
```

```powershell
python -X utf8 scripts/06_reporte/03_cotejo_cifras.py
```

```powershell
python scripts/06_reporte/generar_docx.py outputs/fase6/reporte/spec.json -o outputs/fase6/reporte/Reporte_Cafe_Veracruz.docx --preview outputs/fase6/reporte/preview
```

```powershell
python scripts/06_reporte/generar_docx.py outputs/fase6/resumen/spec.json -o outputs/fase6/resumen/Resumen_Ejecutivo_Cafe_Veracruz.docx --preview outputs/fase6/resumen/preview
```

```powershell
python -X utf8 scripts/06_reporte/08_cafe_por_estado.py
```

```powershell
python -X utf8 scripts/06_reporte/06_completo.py
```

```powershell
python scripts/06_reporte/generar_docx.py outputs/fase6/completo/spec.json -o outputs/fase6/completo/Proyecto_Completo_Cafe_Veracruz.docx --preview outputs/fase6/completo/preview
```

- `generar_docx.py` necesita Word instalado y la carpeta `.herramientas/` (pandoc, docx y PyMuPDF), que no se sube a git.
- **Si editas el Word a mano, no vuelvas a correr `generar_docx.py` ni `00_ejecutar_todo.py` sin guardar antes una copia con otro nombre:** lo sobrescriben. Si prefieres cambiar el texto en los scripts, dime qué cambio quieres.

---

## 3. Qué contiene el reporte técnico

| Sección | Página | Contenido |
|---|---|---|
| Introducción | 1 | El problema, los datos y a quién va dirigido |
| Objetivo | 2 | General y seis específicos |
| Hipótesis | 3 | H1 a H6 |
| Marco Teórico | 4 | Café y clima, y los métodos con sus ecuaciones |
| Herramientas Utilizadas | 8 | Programas, paquetes y versiones |
| Desarrollo | 9 | Datos, limpieza, supuestos y las seis etapas |
| Resultados | 22 | Respuestas a P1 a P7 y beneficio/costo |
| Plan de Acción | 31 | Orden de prioridad y siete fichas con los doce campos del PRD 7.1 |
| Limitaciones | 37 | Doce, de mayor a menor peso |
| Conclusiones | 38 | Respuesta a las hipótesis, reflexión y decisión |
| Referencias | 40 | 71, en formato IEEE |

La portada y el índice van antes de la página 1. La portada no lleva grupo, como pediste.

**El resumen ejecutivo** empieza con la decisión y sigue con el problema, cuatro hallazgos, la tabla del plan, lo que regresa cada medida, quién sería responsable, qué medir y cuatro avisos. Separa lo que dicen los datos de lo que proponemos (regla 8 del PRD).

---

## 4. Entregables del PRD (sección 10)

| # | Entregable | Estado |
|---|---|---|
| 1 | Base municipal limpia con diccionario | Hecho: `data/processed/panel_completo_municipio_anio.csv` y sus diccionarios. No se sube a git (D6) |
| 2 | Repositorio con scripts reproducibles | Hecho: corre con un solo comando y está en GitHub |
| 3 | Reporte técnico con las seis etapas | Hecho |
| 4 | Plan de acción con presupuesto | Hecho, dentro del reporte |
| 5 | Mapas de tipologías, rendimiento y riesgo | Hecho, dentro del reporte |
| 6 | Resumen ejecutivo de dos páginas | Hecho |

---

## 5. Qué se verificó

**Cifras.** Cada regla del cotejo busca una frase completa con sus números, para que un número correcto en la frase equivocada también falle. Quedan 181 números sin regla en el reporte y 24 en el resumen: definiciones, umbrales, versiones, numeración y cifras de la literatura. Están listados en `outputs/fase6/cotejo/`.

**Correcciones que salieron del cotejo:**

1. **Calor.** El reporte decía que el efecto era negativo en todas las versiones. Solo es cierto con el mes más caluroso de la primavera. Con la media de la primavera de TerraClimate es de −0.5%, y con ERA5-Land la media o el día más caluroso dan de +0.2% a +8.7%. Ninguno es significativo. Se corrigió en la etapa 4 y en Limitaciones.
2. **Clustering.** La regla de estabilidad se aplicó a k-medias, y ahí solo pasaban 3 grupos. **Ward con 2 grupos también pasa** (Jaccard de 0.79 y silueta de 0.27). Cuando aprobaste G3 no se mencionó (I3).
3. **Venta organizada.** El equilibrio es de 106.01 socios, así que se necesitan 107 y no 106.
4. **GAEZ.** En los municipios arriba del óptimo la aptitud sin CO₂ sube de 1% a 5% a mediados de siglo. El 6% que decía era de otro periodo.
5. **Detalles:** son tres las cargas mayores que 1 del bloque social, la correlación con las estaciones del SMN es la mediana y L1 se prueba hasta 2024.

**Una frase más, de la sesión 17.** Las Conclusiones decían que aplicar las medidas a todo el estado sería apostar a "un efecto que nadie ha comprobado aquí". El ensayo de variedades de Zentla es de Veracruz, por lo que ahora dice "que no se ha medido aquí a esa escala".

**Referencias.** Los DOI se verificaron en Crossref o DataCite y las direcciones se abrieron, salvo las tres de INEGI, que piden un captcha. Holm (1979) no tiene DOI y se verificó por búsqueda.

**Formato.** Las páginas se revisaron como imagen en el PDF que genera Word.

**Corrida completa desde los datos crudos (sesión 17).** Se hizo en una copia del proyecto que solo tenía los scripts y `data/raw`, sin ninguna salida previa. Después se comparó archivo por archivo con `scripts/99_comparar_corrida.py`:

| Qué se comparó | Resultado |
|---|---|
| Datos crudos | Las 1,373 huellas SHA-256 coinciden con el manifiesto |
| Temperaturas diarias de ERA5-Land (46 archivos calculados de los horarios) | Sin ninguna diferencia |
| Tablas y resúmenes de las Fases 2 a 6, sus datos procesados y los insumos de los dashboards | Idénticos byte a byte, salvo `consultas_factores_rendimiento.csv`, que cambia en el séptimo decimal relativo de unos valores p (redondeo de la computadora) |
| Figuras (67) | Idénticas byte a byte |
| Cotejo de cifras | 233 de 233 y 31 de 31 |
| Reporte y resumen | Mismo texto en cada página, 47 y 2 páginas |

- Las únicas diferencias reales son dos archivos de `outputs/fase1/`: los guardados son del 1 de diciembre, cuando había 935 crudos, y hoy son 1,373. No afectan ningún resultado.
- El detalle está en `outputs/fase6/cotejo/corrida_completa.csv`.

**Lo que no se verificó:**

- El documento completo no tiene un cotejo por frases propio. Sus secciones del reporte sí pasan por él; de los párrafos nuevos se comprobó que cada número aparece en las fases, el reporte o un CSV.
- La corrida completa usó la misma computadora, las mismas versiones y los mismos scripts. Comprueba que el resultado se reproduce, no que el método esté libre de errores. Tampoco se volvieron a descargar los datos.
- Varias cifras de contexto de [COSTOS_FASE_5.md](../referencias/COSTOS_FASE_5.md) siguen marcadas "buscador": no se leyeron en su fuente original.
- El documento solo se abrió con el Word de esta computadora. En otra versión el resumen podría pasarse de dos páginas. Para entregarlo conviene el PDF.

---

## 6. Lo que se escribió en tu nombre

### Hipótesis

Las redacté yo cuando ya se conocían los resultados, a partir de las preguntas y los umbrales del PRD. La limitación 12 del reporte lo dice.

| | Hipótesis alternativa | ¿Se cumplió? |
|---|---|---|
| H1 | Todos los grupos de municipios son estables (Jaccard medio de 0.75 o más) | Sí |
| H2 | El rendimiento cambia con la temperatura máxima de primavera; esperamos que baje | A medias |
| H3 | El rendimiento cambia con la lluvia; esperamos que baje cuando llueve menos | No |
| H4 | Al menos un factor no ambiental se asocia con el rendimiento, en especial la asistencia técnica | No |
| H5 | El modelo logístico distingue las malas cosechas en años que no vio (AUC mayor que 0.5) | Sí |
| H6 | Al menos una medida para producir más recupera su costo en 10 años | No |

### Reflexión personal

Estos dos párrafos de las Conclusiones (página 38) están en primera persona y los inventé con tu voz. **Confirma que es lo que piensas o cámbialos:**

> Honestamente, cuando empecé pensaba que el reporte iba a terminar recomendando renovar cafetales y dar asistencia técnica, porque es lo que uno escucha siempre. Los números me llevaron a otro lado. También me costó aceptar el resultado del calor. Con la primera fuente de temperatura tenía un efecto claro y significativo, y habría sido muy fácil quedarme ahí. Al repetirlo con otra fuente bajó a menos de la mitad, y aprendí que un valor p pequeño no sirve de mucho si el resultado depende de qué archivo se descargó.

> Algo parecido pasó con los modelos. El mejor para anticipar malas cosechas fue el más sencillo, con tres variables y sin clima, y buena parte de su mérito ya lo tenía la regla de que un año malo suele repetirse. Comparar contra algo tan simple fue lo que me permitió saber cuánto aportaba el modelo en realidad.

Los dos párrafos finales, sobre qué mejorarías y qué decidirías, también están en primera persona. Se basan en las limitaciones y en el plan que aprobaste (H6 de la Fase 5).

---

## 7. Decisiones que necesitan tu aprobación

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| I1 | Hipótesis H1 a H6 | a) Dejarlas con la aclaración de la limitación 12; b) cambiarlas | **a**: cubren las etapas del PRD y el reporte no esconde cuándo se redactaron |
| I2 | Reflexión personal | a) Dejarla como está; b) decirme qué piensas tú y la reescribo; c) escribirla tú en el Word | **b o c**, si algo no es lo que piensas. Es la parte que más te pueden preguntar |
| I3 | Tipologías | a) Conservar los 3 grupos y reportar que Ward con 2 también pasaba; b) cambiar a 2 grupos | **a**: con 2 grupos solo se separa la sierra indígena del resto y se pierde la diferencia entre la zona alta y la tierra baja. Cambiarlo obliga a repetir las etapas 3 a 6 |
| I4 | FASE_5 dice 106 socios | a) Corregir a 107; b) dejarlo, porque la fase ya está aprobada | **a**: es un redondeo y el reporte ya dice 107 |
| I5 | Regla 10 del PRD: correr todo desde los datos crudos | a) Correr de la limpieza en adelante con los datos ya descargados y comparar las salidas; b) también volver a descargar; c) no hacerlo | **Decidida (a) y hecha en la sesión 17** |
| I6 | Un solo comando para todo (regla 9) | a) Crear un script que corra las fases en orden; b) dejar los comandos por fase | **Hecho, porque I5 lo necesitaba:** `scripts/00_ejecutar_todo.py` |
| I7 | Git y README | a) Actualizar el README, que todavía dice que la Fase 1 está en revisión, y subir las Fases 4 a 6; b) solo una de las dos; c) nada | **a**: el repositorio es el entregable 2. Antes del commit te pregunto si voy como coautor |

**Respuesta de Arturo (sesión 17, 2026-12-06):** I1 a, las hipótesis se quedan como están; I2 a, la reflexión personal se queda como está; I3 a, se conservan las 3 tipologías; I4 a, FASE_5 ya dice 107 socios; I5 a e I6 a, hechas; I7 a, README actualizado y Fases 4 a 6 en GitHub, sin coautor.

---

## 8. Qué sigue

Fase 7, Construcción de la presentación.

---

## 9. Aprobación

- [x] Revisé las hipótesis y la reflexión personal (sección 6)
- [x] Decidí I1 a I7 (sección 7)
- [x] Apruebo pasar a la Fase 7

**Respuesta de Arturo (sesión 21, 2026-12-07):** "Apruebo todo". Pidió el título nuevo, aclarar el objetivo y subir el documento completo a GitHub.
