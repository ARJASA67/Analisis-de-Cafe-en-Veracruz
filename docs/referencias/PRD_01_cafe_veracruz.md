# PRD 01. Café de Veracruz: productividad, clima y mercado

**Autor:** Arturo Jaramillo Salmerón
**Materia:** Análisis Multivariado y Modelos Lineales (proyecto principal)
**Versión:** 1.0 (borrador para pulir)
**Fecha:** 29 de noviembre de 2026
**Plazo de entrega:** 1 a 2 semanas
**Lenguajes:** R y Python

---

## 1. Resumen

Veracruz es uno de los dos estados que más café produce en México, pero su producción depende de miles de pequeños productores, de un clima cada vez más irregular y de un mercado donde el precio internacional no llega completo al campo. El gobierno nos pide un diagnóstico basado en datos públicos y un plan de acción con presupuesto que responda tres cosas:

1. Dónde se produce bien y dónde se produce mal, y por qué.
2. Cuánto le está costando el clima a la producción y qué se puede hacer al respecto.
3. Qué estrategias de producción y venta conviene financiar, con un costo estimado y un beneficio esperado.

El entregable final es un reporte técnico con recomendaciones priorizadas, cada una con su costo, su cobertura, su beneficio esperado y el nivel de evidencia que la respalda.

---

## 2. Contexto y evidencia previa

| Dato | Fuente |
|---|---|
| Veracruz ocupa el segundo lugar nacional en producción de café. | [Parada Molina et al., UVserva](https://dialnet.unirioja.es/descarga/articulo/9154462.pdf) |
| La cosecha promedio del estado ronda 300 mil toneladas de café cereza por ciclo. | [Posta, 2025](https://www.posta.com.mx/mexico/veracruz-ocupa-el-segundo-lugar-en-produccion-nacional-de-cafe/v-vl2006387) |
| En 2021 los municipios con más producción fueron Tezonapa, Atzalan, Zongolica y Coatepec. | [Observatorio del Café UV](https://www.uv.mx/observacafe/que-observamos) |
| En el país cada productor tiene en promedio 1.6 ha y un rendimiento de 1.3 t/ha, el más bajo entre los grandes productores. Más del 90 % del café se cultiva bajo policultivos arbolados. | [Robles Berlanga, nov. 2025](https://lists.sfu.ca/REDERAM/cache/22836/3.pdf) |
| Veracruz es uno de los tres estados con rendimiento promedio superior al reportado a nivel nacional con datos de 2022 (los otros son Puebla y Michoacán). | [Robles Berlanga, nov. 2025](https://lists.sfu.ca/REDERAM/cache/22836/3.pdf) |
| Se estima un riesgo de pérdida media de producción de 7 a 10 %, principalmente por menor precipitación. | [Terra Latinoamericana](https://www.scielo.org.mx/pdf/tl/v31n4/2395-8030-tl-31-04-00305.pdf) |
| Los municipios del norte con producción de café son más vulnerables a ciclones tropicales y lluvias. | [Valdés Rodríguez, 2025](https://era.ujat.mx/index.php/rera/article/download/4015/1836/30756) |
| El arábica cotizó 268.18 centavos de dólar por libra en mayo de 2026 y 256.75 en junio de 2026 en ICE Nueva York. | [ICO mayo](https://ico.org/documents/cy2025-26/cmr-0526-c.pdf), [ICO junio](https://ico.org/documents/cy2025-26/cmr-0626-c.pdf) |
| Productores afectados por la roya reportan que el kilo de cereza se paga en 12 pesos y que solo 4 quedan para el productor. | [Excélsior](https://www.excelsior.com.mx/nacional/cafetaleros-denuncian-que-roya-desplomo-produccion) |
| Productores alertan que las importaciones de robusta barato presionan a la baja las compras nacionales para la cosecha 2026-2027. | [Excélsior](https://www.excelsior.com.mx/nacional/cafetaleros-veracruz-alertan-importaciones-baratas) |

**Nota:** las cifras periodísticas sirven como contexto. Ninguna cifra de prensa entra al modelo ni a una recomendación sin confirmarse con una fuente oficial.

---

## 3. Destinatarios del análisis

- **Secretaría de Agricultura y Desarrollo Rural (SADER):** opera Producción para el Bienestar y los apoyos al café.
- **Gobierno de Veracruz, Secretaría de Desarrollo Agropecuario, Rural y Pesca (SEDARPA):** política estatal cafetalera.
- **INIFAP:** investigación y paquetes tecnológicos.
- **Ayuntamientos de los municipios cafetaleros.**

---

## 4. Preguntas del proyecto y qué tan viable es responderlas

Esta es la parte más importante para pulir. Cada pregunta queda clasificada según lo que los datos públicos permiten afirmar con precisión.

| # | Pregunta | Viabilidad | Cómo se responde y qué ajuste necesita |
|---|---|---|---|
| P1 | ¿Qué zonas producen más café? | **Viable** | Ranking municipal de producción, rendimiento y valor con SIAP. Se reporta en volumen y en rendimiento por hectárea, porque producir mucho no es lo mismo que producir bien. |
| P2 | ¿Qué zonas producen menos café? | **Viable** | Mismo procedimiento. Se distingue entre municipios con poca superficie y municipios con bajo rendimiento. |
| P3 | ¿Cómo mejorar ambas? | **Viable con ajuste** | Los datos muestran qué factores se asocian con mejor rendimiento, pero no prueban causalidad. Las recomendaciones combinan esos hallazgos con evidencia agronómica publicada y se etiquetan con su nivel de evidencia. |
| P4 | ¿Cómo está afectando el cambio climático la producción? | **Viable con ajuste** | Se puede medir la sensibilidad del rendimiento a la lluvia y la temperatura, y las tendencias climáticas de cada municipio. No se puede atribuir formalmente una pérdida al cambio climático antropogénico, eso requiere modelos climáticos. La pregunta se reformula como: "¿cuánto rendimiento se pierde por cada grado o cada milímetro de cambio y cómo han cambiado esas variables?". |
| P5 | ¿Cómo reducirlo o frenarlo? | **Reformulada** | Veracruz no puede frenar el cambio climático global. La pregunta se divide en **adaptación** (sombra, variedades tolerantes, manejo de suelo y agua) y **mitigación local** (carbono en sistemas agroforestales y no deforestar). La mitigación se sustenta con literatura, no con datos propios. |
| P6 | ¿Qué estrategias mejoran la venta y la producción? | **Viable con ajuste** | Se cuantifica la brecha entre precio internacional y precio medio rural, y su evolución. Las estrategias de venta (calidad, denominación de origen, organización para vender) se proponen con evidencia externa y su efecto se estima con supuestos explícitos. |
| P7 | ¿Qué factores no ambientales afectan la producción? | **Viable** | Censo Agropecuario 2022 y Censo 2020: tamaño de la unidad, edad, crédito, asistencia técnica, programas de apoyo, organización, marginación. Es la pregunta más sólida para el análisis multivariado. |

### Lo que este proyecto no hará

- No afirmará causalidad sin un diseño que la sostenga.
- No medirá emisiones o captura de carbono con datos propios.
- No proyectará escenarios climáticos propios. Usará escenarios simples (por ejemplo +1 °C o −10 % de lluvia) aplicados a los coeficientes estimados.
- No trabajará a nivel parcela. La unidad mínima es el municipio.

---

## 5. Datos

### 5.1 Fuentes principales

| Fuente | Contenido | Nivel | Periodo | Acceso | Uso |
|---|---|---|---|---|---|
| **SIAP, Cierre de la producción agrícola** | Superficie sembrada y cosechada, producción, rendimiento, precio medio rural, valor | Municipal, anual | 2003 a 2024 (verificar 2025) | [nube.siap.gob.mx/cierreagricola](http://nube.siap.gob.mx/cierreagricola/) y datos abiertos | Variable dependiente y mercado |
| **Observatorio del Café UV** | Producción de café cereza en Veracruz por municipio 2003 a 2021, ya compilada desde SIAP. También indicadores como el índice de aridez | Municipal | 2003 a 2021 | [Datos secundarios](https://www.uv.mx/observacafe/generacion-de-informacion/datos-secundarios/), [Indicadores](https://www.uv.mx/observacafe/generacion-de-informacion/indicadores/) | Atajo y validación cruzada del SIAP |
| **SMN CONAGUA, base climatológica** | Lluvia y temperaturas máxima y mínima diarias. Unas 5,500 estaciones y 55 millones de registros desde 1900 | Estación, diario | 1900 a la fecha | [SMN](https://www.gob.mx/cms/uploads/attachment/file/449572/12.__EstacionesMeteorol_gicas_RH.pdf), [API SMN](https://smn.conagua.gob.mx/es/web-service-api) | Variables climáticas |
| **Repositorio UNAM ICAyCC** | Datos del SMN ya validados y procesados por estación | Estación, mensual | Varios | [Atlas y repositorio](https://uniatmos.atmosfera.unam.mx/documentos/atlas-repositorio-CC-AFE.pdf) | Atajo para el clima si el tiempo aprieta |
| **INEGI, Censo Agropecuario 2022** | Unidades de producción, cultivos, destino de la producción, crédito, seguro, problemas, programas de apoyo y acciones para proteger el medio ambiente | Municipal (verificar desglose por cultivo) | 2022 | [Ejemplo de temas captados](https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2023/CA_Def/CA_Def2022_Mor.pdf) | Factores no ambientales (P7) |
| **INEGI, Censo de Población y Vivienda 2020** | Escolaridad, servicios, población hablante de lengua indígena | Municipal | 2020 | INEGI | Contexto socioeconómico |
| **CONAPO, Índice de marginación municipal 2020** | Índice compuesto | Municipal | 2020 | CONAPO | Contexto |
| **ICO, informes de mercado** | Precios internacionales | Mensual | 2003 a 2026 | [ICO](https://ico.org/) | Brecha de precio (P6) |
| **Banxico SIE** | Tipo de cambio | Diario y mensual | 2003 a 2026 | [API SIE](https://www.banxico.org.mx/SieAPIRest/service/v1) | Convertir precios a pesos |

### 5.2 Fuente complementaria opcional

Si la cobertura de estaciones en la zona cafetalera es pobre, se usa una malla climática global (CHIRPS para lluvia, por ejemplo) agregada por municipio. Se valida contra las estaciones del SMN que sí existan. Esto se reporta como limitación y no sustituye a la fuente oficial.

### 5.3 Unidad de análisis

- **Panel:** municipio cafetalero por año, de 2003 al último año disponible. El número exacto de municipios se confirma el día 1. Se define como cafetalero a todo municipio con superficie cosechada de café en al menos 10 de los años del periodo. El umbral se documenta y se prueba con otros valores.
- **Corte transversal:** municipio con promedios y tendencias del periodo. Lo usan el PCA, el clustering y el LDA.

### 5.4 Variables

| Bloque | Variables |
|---|---|
| Producción (respuesta) | Rendimiento (t/ha cosechada), producción (t), superficie cosechada, proporción cosechada/sembrada, valor de la producción |
| Mercado | Precio medio rural (pesos/t), precio internacional en pesos, brecha de precio |
| Clima por año | Lluvia anual y de la temporada de floración, temperatura máxima media, días con más de 30 °C, anomalías respecto a la normal 1991-2020 |
| Clima por municipio | Normales, tendencias por década, variabilidad |
| Estructura productiva | Superficie media por unidad, % unidades con crédito, con asistencia técnica, con seguro, con apoyo de programas, que venden organizadas |
| Social | Marginación, escolaridad, % población indígena, edad de los productores |
| Geografía | Altitud media de la zona cafetalera, región |
| Eventos | Declaratorias de desastre por año |

---

## 6. Pipeline analítico

Los seis métodos de la materia se encadenan. Cada etapa alimenta a la siguiente.

```
Datos limpios
   │
   ├─► [1] PCA / Análisis de factores  ─► factores de clima y factores estructurales
   │                                         │
   │                                         ▼
   ├─► [2] Clustering  ─────────────────► tipologías de municipios cafetaleros
   │                                         │
   │                                         ▼
   ├─► [3] LDA  ────────────────────────► validación de tipologías y variables que las separan
   │
   ├─► [4] Regresión lineal  ───────────► sensibilidad del rendimiento al clima y a la estructura
   │
   ├─► [5] Regresión logística  ────────► probabilidad de un año de mala cosecha
   │
   └─► [6] Escenarios y presupuesto  ───► pérdidas esperadas, costo y beneficio de cada medida
```

### Etapa 1. PCA y análisis de factores

- **Objetivo:** reducir decenas de variables climáticas y estructurales a pocos factores interpretables, como "estrés por calor", "humedad" o "capital productivo".
- **Requisitos previos:** KMO mayor a 0.6 y prueba de esfericidad de Bartlett significativa. Variables estandarizadas.
- **Decisiones a documentar:** número de factores (criterio de Kaiser, gráfico de sedimentación y análisis paralelo), rotación (varimax si se busca independencia, promax si se esperan factores correlacionados), comunalidades.
- **Salida:** puntajes factoriales por municipio.

### Etapa 2. Clustering

- **Objetivo:** responder P1 y P2 con tipologías y no solo con un ranking. Por ejemplo: "alto rendimiento y bajo riesgo climático", "bajo rendimiento por falta de apoyo técnico", "alto riesgo climático".
- **Métodos:** jerárquico de Ward para explorar y k-medias para la partición final.
- **Validación:** coeficiente de silueta, índice de Calinski-Harabasz y estabilidad por bootstrap (Jaccard medio mayor a 0.75 por cluster).

### Etapa 3. Análisis discriminante (LDA)

- **Objetivo:** confirmar que las tipologías son reales y ver qué variables originales las separan más.
- **Supuestos:** normalidad multivariada (Mardia o Henze-Zirkler) e igualdad de matrices de covarianza (M de Box). Si no se cumplen, se compara con QDA o se reporta la limitación.
- **Validación:** exactitud con validación cruzada dejando uno fuera y matriz de confusión.

### Etapa 4. Regresión lineal con verificación de supuestos

- **Modelo base:** log(rendimiento) explicado por anomalías climáticas del año, factores estructurales y tipología, con efectos fijos por municipio y por año.
- **Supuestos que se verifican y reportan:**

| Supuesto | Prueba | Acción si falla |
|---|---|---|
| Linealidad | Gráficos de residuos parciales, RESET de Ramsey | Términos cuadráticos en clima (el café tiene un óptimo de temperatura) |
| Normalidad de residuos | Shapiro-Wilk, Q-Q | Transformación o inferencia robusta |
| Homocedasticidad | Breusch-Pagan, White | Errores estándar robustos HC3 |
| Independencia | Durbin-Watson, prueba de Wooldridge para panel | Errores agrupados por municipio |
| Multicolinealidad | VIF menor a 5 | Usar factores de la etapa 1 |
| Observaciones influyentes | Distancia de Cook, leverage | Reportar con y sin ellas |

- **Salida clave:** cuánto cambia el rendimiento por cada grado de temperatura o cada 100 mm de lluvia, con intervalo de confianza del 95 %.

### Etapa 5. Regresión logística

- **Variable respuesta:** año de mala cosecha. Se define como un rendimiento al menos 15 % menor que el promedio de los cinco años previos del mismo municipio. El umbral se prueba con 10 % y 20 %.
- **Predictores:** anomalías climáticas, eventos extremos, factores estructurales y tipología.
- **Validación:** separación temporal (entrenar hasta 2018, probar de 2019 en adelante), AUC, curva de calibración, prueba de Hosmer-Lemeshow y razones de momios con intervalos.
- **Uso para gobierno:** un sistema de alerta temprana que marca municipios en riesgo antes de la cosecha.

### Etapa 6. Escenarios y presupuesto

- Se aplican los coeficientes de las etapas 4 y 5 a escenarios simples: +1 °C, +2 °C, −10 % de lluvia y su combinación.
- Pérdida esperada en toneladas = cambio en rendimiento por superficie cosechada.
- Pérdida esperada en pesos = toneladas por precio medio rural.
- Esa pérdida es el techo de lo que vale la pena invertir para evitarla y sirve para calcular la relación beneficio/costo de cada medida.

---

## 7. Recomendaciones y presupuesto

### 7.1 Formato obligatorio de cada recomendación

| Campo | Contenido |
|---|---|
| Qué | La medida concreta |
| Dónde | Municipios o tipología a la que aplica |
| Por qué | Hallazgo del análisis que la justifica |
| Nivel de evidencia | **A:** datos propios y literatura coinciden. **B:** solo literatura. **C:** supuesto razonado |
| Unidad de costo | Por hectárea, por productor o por municipio |
| Costo unitario | Con fuente y fecha |
| Cobertura | Número de hectáreas o productores |
| Costo total | Escenarios bajo, medio y alto |
| Beneficio esperado | Toneladas y pesos por año |
| Relación beneficio/costo | A 5 y 10 años |
| Responsable sugerido | Dependencia |
| Indicador de seguimiento | Cómo saber si funcionó |

### 7.2 Líneas de acción candidatas

Se confirman o descartan según los resultados.

1. **Renovación de cafetales con variedades tolerantes a roya y calor**, priorizada en la tipología de bajo rendimiento.
2. **Fortalecimiento de la sombra y sistemas agroforestales** en municipios con alto estrés por calor. Es adaptación y también mitigación. Hay evaluaciones financieras previas de sistemas agroforestales en Veracruz, por ejemplo en [Tlapacoyan](https://www.redalyc.org/pdf/2631/263146726011.pdf).
3. **Asistencia técnica focalizada** donde la falta de apoyo técnico explique la brecha de rendimiento.
4. **Alerta temprana de mala cosecha** con el modelo logístico, ligada a seguro agrícola.
5. **Estrategia comercial para reducir la brecha de precio:** acopio organizado, calidad y café de especialidad, uso de la denominación de origen Café Veracruz.
6. **Rediseño de la focalización de apoyos existentes.** Producción para el Bienestar entrega un mínimo de 7,300 pesos por productor en 2026 ([El Imparcial](https://www.elimparcial.com/dinero/2026/04/29/produccion-para-el-bienestar-sube-apoyo-minimo-a-7300-pesos-en-2026-y-confirma-pagos-desde-el-30-de-abril-para-productores-con-deposito-en-banco-del-bienestar/)) y su pago a cafetaleros fue el 7 de septiembre de 2026 ([Infobae](https://www.infobae.com/mexico/2026/04/30/produccion-para-el-bienestar-2026-estas-son-las-fechas-de-pago-por-cultivo-desde-hoy-30-de-abril/)). La propuesta no pide más dinero sin justificar. Estima cuánto rendiría el mismo presupuesto si se focalizara por tipología.

### 7.3 Fuentes de costos a buscar

- Reglas de operación 2026 de Producción para el Bienestar ([DOF](https://sidof.segob.gob.mx/notas/docFuente/5786092)).
- Paquetes tecnológicos de INIFAP para café.
- Costos de producción y de renovación publicados por FIRA o por estudios académicos de Veracruz.
- Si un costo no tiene fuente, se marca como supuesto y la recomendación baja a nivel C.

---

## 8. Estándares de precisión y verificación

Todos los datos y resultados deben poder comprobarse. Estas reglas aplican a todo el proyecto.

1. **Trazabilidad:** cada cifra del reporte lleva su fuente, la fecha de descarga y el script que la produce.
2. **Datos crudos intocables:** se guardan tal como se descargaron, con su huella SHA-256. Toda limpieza ocurre en scripts.
3. **Cuadre de totales:** la suma municipal de producción debe coincidir con el total estatal publicado por el SIAP con un margen menor a 0.5 %. Si no cuadra, se documenta por qué.
4. **Validación cruzada de fuentes:** SIAP contra el Observatorio UV en los años que se traslapan. Estaciones del SMN contra la malla climática si se usa.
5. **Incertidumbre siempre visible:** toda estimación lleva intervalo de confianza del 95 %. Ningún número sale como punto solo.
6. **Validación fuera de muestra:** los modelos predictivos se evalúan con datos que no vieron.
7. **Sensibilidad:** los resultados clave se recalculan con umbrales y especificaciones alternativas. Si cambian de signo, no se reportan como hallazgo firme.
8. **Separación entre hallazgo y recomendación:** el reporte distingue lo que dicen los datos de lo que propone el autor.
9. **Reproducibilidad:** el proyecto completo debe correr de cero con un solo comando.
10. **Revisión final independiente:** antes de entregar, se vuelve a correr todo desde los datos crudos y se cotejan las cifras del reporte una por una.

---

## 9. Stack técnico

| Tarea | R | Python |
|---|---|---|
| Limpieza y uniones | | pandas, geopandas |
| PCA y factores | psych, FactoMineR, GPArotation | factor_analyzer |
| Supuestos multivariados | MVN, biotools (M de Box) | pingouin |
| Clustering | cluster, fpc (bootstrap) | scikit-learn |
| LDA | MASS | scikit-learn |
| Regresión y diagnóstico | fixest, lmtest, sandwich, car | statsmodels, linearmodels |
| Logística | glm, pROC, ResourceSelection | statsmodels, scikit-learn |
| Mapas | sf, tmap | geopandas |
| Reporte | Quarto | Jupyter |

**Reparto sugerido:** Python para descarga, limpieza y mapas. R para supuestos, modelos y pruebas, donde los paquetes de diagnóstico son más completos.

---

## 10. Entregables

1. Base de datos municipal limpia con diccionario de variables.
2. Repositorio con scripts reproducibles.
3. Reporte técnico con los resultados de las seis etapas.
4. Plan de acción con presupuesto en el formato de la sección 7.
5. Mapas de tipologías, rendimiento y riesgo.
6. Resumen ejecutivo de dos páginas para tomadores de decisión.

---

## 11. Cronograma (12 días)

| Día | Actividad | Criterio de terminado |
|---|---|---|
| 1 | Descarga SIAP y Observatorio UV. Diccionario de datos | Panel de producción completo y totales cuadrados |
| 2 | Clima: estaciones SMN o repositorio UNAM. Asignación a municipios | Variables climáticas por municipio y año |
| 3 | Censo Agropecuario 2022, Censo 2020 y marginación. Base unificada. Análisis exploratorio | Base final sin duplicados ni claves rotas |
| 4 | PCA y análisis de factores | KMO, Bartlett y factores interpretados |
| 5 | Clustering y LDA | Tipologías estables y validadas |
| 6 y 7 | Regresión lineal con todos los supuestos | Tabla de diagnóstico completa |
| 8 | Regresión logística y validación temporal | AUC y calibración reportadas |
| 9 | Escenarios y costeo de recomendaciones | Tabla beneficio/costo |
| 10 | Redacción del reporte y del resumen ejecutivo | Borrador completo |
| 11 | Verificación independiente desde cero | Todas las cifras cotejadas |
| 12 | Margen y presentación | Entrega |

**Prioridad si el tiempo no alcanza:** se mantiene completo el rigor de las etapas 1 a 5. Lo que se recorta primero es la cantidad de escenarios y el nivel de detalle del costeo, nunca la verificación de supuestos.

---

## 12. Riesgos y mitigaciones

| Riesgo | Probabilidad | Mitigación |
|---|---|---|
| Pocas estaciones climáticas en la zona cafetalera | Alta | Repositorio UNAM o malla climática validada |
| Censo Agropecuario sin desglose por cultivo a nivel municipal | Media | Usar indicadores de todo el sector agrícola del municipio y declararlo |
| Cambios de nombre o clave de municipios | Media | Catálogo del Marco Geoestadístico del INEGI |
| Rendimientos atípicos por errores de captura | Media | Reglas de detección documentadas y análisis con y sin ellos |
| Pocos años de mala cosecha para la logística | Media | Probar umbrales y usar regularización si hay separación perfecta |
| Costos de intervención sin fuente oficial | Alta | Marcar como supuesto y bajar el nivel de evidencia |
| Plazo de 1 a 2 semanas | Alta | Cronograma con prioridades explícitas |

---

## 13. Criterios de éxito

- Las siete preguntas tienen respuesta o una reformulación justificada.
- Se aplican los seis métodos con todos sus supuestos documentados.
- Cada recomendación tiene costo, beneficio y nivel de evidencia.
- Un tercero puede reproducir todas las cifras desde los datos crudos.

---

## 14. Pendientes por verificar antes de empezar

- [ ] Último año disponible del cierre agrícola municipal del SIAP.
- [ ] Si el Censo Agropecuario 2022 publica tabulados de café por municipio.
- [ ] Cobertura de estaciones SMN en Coatepec, Huatusco, Córdoba, Zongolica y Atzalan.
- [ ] Fuente oficial del precio medio rural de café en Veracruz para 2025 y 2026.
- [ ] Costos de renovación de cafetal por hectárea con fuente.
- [ ] Vigencia y reglas de uso de la denominación de origen Café Veracruz.
