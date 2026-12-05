# Fase 3. Supuestos y calidad

**Proyecto:** Café de Veracruz: productividad, clima y mercado ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 4 de diciembre de 2026 (sesión 5)
**Estado:** aprobada (sesión 5, 2026-12-04)

---

## 1. Objetivo de la fase

Dejar listos los datos con los que se va a modelar y comprobar, **antes de ajustar los modelos de la Fase 4**, si se cumplen los supuestos de cada método del PRD:

- **Panel municipio-año** (etapas 4 y 5: regresión lineal y logística): faltantes, escala del rendimiento, clima del mismo año o del anterior, linealidad, normalidad, varianza constante, independencia, multicolinealidad y observaciones influyentes.
- **Corte transversal por municipio** (etapas 1 a 3: PCA y factores, clustering y LDA): adecuación para factores (KMO y Bartlett), normalidad multivariada y atípicos multivariados.

Se aplicaron las decisiones D1 a D7 que aprobaste al cerrar la Fase 2 ([FASE_2_EDA_Limpieza.md](FASE_2_EDA_Limpieza.md), sección 8.1).

---

## 2. Qué se hizo

| Paso | Script | Salida principal |
|---|---|---|
| 1. Panel de modelado y corte transversal (Python) | `01_panel_modelado.py` | `data/processed/panel_modelado_municipio_anio.csv` (2,277 × 139), `corte_municipio.csv` (99 municipios), `diccionario_fase3.csv` |
| 2. Pruebas de supuestos (R) | `02_supuestos.R` | `outputs/fase3/supuestos_resumen.json` y sus tablas |
| 3. Figuras (Python) | `03_figuras.py` | `outputs/fase3/figuras/` (7 figuras) |

Los scripts están en `scripts/03_supuestos/`. El resumen del paso 1 está en [`panel_modelado_resumen.json`](../../outputs/fase3/panel_modelado_resumen.json).

### 2.1 Panel de modelado

- **Universo:** los 99 municipios cafetaleros, 2003-2025 (2,277 municipio-año).
- **Clima:** las 68 variables de TerraClimate del año y del año anterior, **sin las columnas del SMN** (D4). No tiene faltantes.
- **Eventos:** las declaratorias del Sistema de Consulta y su rezago (`decl_ciclon_ant`, `decl_desastre_ant`), los eventos de CENAPRED y una marca de los años de la roya (2013-2017).
- **Mercado:** precios por ciclo cafetalero.
- **Rendimiento:** observado (`ln_rend`) e imputado (`ln_rend_mod`), con marcas de imputación y de atípicos.
- **Respuestas de la etapa 5:** mala cosecha con base móvil y con base fija, en 10, 15 y 20%.

### 2.2 Corte transversal

Un renglón por municipio, con 50 predictores en tres bloques ([corte_bloques.csv](../../outputs/fase3/corte_bloques.csv)):

| Bloque | Variables | Qué contiene |
|---|---|---|
| Estructural | 20 | Escala de la unidad, crédito, asistencia técnica, apoyos, uso de insumos, podas, control de plagas, pérdidas y problemas (CA2022) |
| Social | 12 | Edad, escolaridad, lengua indígena y sexo de los productores (CA2022); marginación (CONAPO 2020); rezago y ruralidad (ITER 2020) |
| Clima | 18 | Clima medio 2003-2025, variabilidad, tendencias 1981-2025, frecuencia de declaratorias y altitud cafetalera |

Las respuestas del periodo (solo años observados) son el rendimiento del periodo, la media del ln(rendimiento), el coeficiente de variación, la tendencia y la tasa de mala cosecha. Valores estimados (todos marcados con una columna):

- La altitud cafetalera de los 4 municipios sin café de MapSPAM en la franja (Oluta, Los Reyes, San Juan Evangelista y Sayula de Alemán) se estimó con la altitud media del municipio.
- La superficie media por unidad de Cuitláhuac y Mariano Escobedo (unidades confidenciales en el CA2022) se tomó de la mediana de su DDR.

---

## 3. Cómo se reproduce

Una sola vez, para instalar los paquetes de R en una biblioteca del propio proyecto (`.r_lib/`, que git ignora):

```powershell
& "C:\Program Files\R\R-4.6.2\bin\Rscript.exe" scripts/03_supuestos/instalar_paquetes.R
```

Después, desde la raíz del proyecto:

```powershell
python scripts/03_supuestos/00_ejecutar_fase3.py
```

Corre los tres pasos en orden y necesita los procesados de la Fase 2. Paquetes de R: psych, GPArotation, FactoMineR, MVN, biotools, fixest, lmtest, sandwich, car, robustbase, fpc, pROC, ResourceSelection, data.table, jsonlite, plm y rrcov. La semilla de los procesos aleatorios es 20261204.

---

## 4. Panel municipio-año

### 4.1 Imputación de los rendimientos faltantes (D1)

![Validación de la imputación](../../outputs/fase3/figuras/fig_01_imputacion_validacion.png)

- **Se imputaron 60 municipio-año en 30 municipios:** los 42 sin reporte del SIAP y 18 de los 26 con siembra pero sin cosecha (A4; los otros 8 no son de cafetaleros). D1 hablaba de los 42 huecos; los 18 se agregaron porque también les falta el rendimiento, y cada uno queda marcado con su motivo en `motivo_imputacion`.
- **Por año:** 24 en 2003, 6 en 2004, 12 en 2005, 6 en 2006, 4 en 2007, 6 en 2009, 1 en 2011 y 1 en 2014. Pesan como máximo 3.5% de la producción del año (2003). La lista está en [imputados.csv](../../outputs/fase3/imputados.csv).
- **Validación:** se ocultaron rendimientos observados y se compararon cuatro métodos, con 50 repeticiones de cada esquema ([imputacion_validacion.csv](../../outputs/fase3/imputacion_validacion.csv)):

| Método | Huecos interiores: error medio | Huecos de borde: error medio | Sesgo en el borde |
|---|---|---|---|
| **Efectos fijos + residuo interpolado (elegido)** | 0.29 t/ha (7.8%) | 0.52 t/ha (15.3%) | −0.00 t/ha |
| Interpolación lineal | 0.29 t/ha (6.3%) | 0.50 t/ha (14.3%) | **+0.15 t/ha** |
| Solo efectos fijos de municipio y año | 0.42 t/ha (16.2%) | 0.75 t/ha (28.2%) | −0.11 t/ha |
| Media del municipio | 0.47 t/ha (17.8%) | 0.83 t/ha (33.5%) | −0.41 t/ha |

*Entre paréntesis, la mediana del error en porcentaje.*

- **Por qué se ajustó D1:** con solo efectos fijos el error es el doble, porque cada municipio tiene su propia trayectoria que el promedio no captura. El método elegido conserva los efectos fijos (el choque del año que comparten todos, como la roya) y les suma la desviación propia del municipio, interpolada entre sus años vecinos. Queda a menos de 5% del error de la interpolación lineal y, a diferencia de ella, **no tiene sesgo en los bordes**, que es donde están 42 de los 60 huecos (2003-2005). Este cambio necesita tu visto bueno (sección 8, F3).

### 4.2 Clima del mismo año contra el del año anterior (D2)

![AIC clima t contra t-1](../../outputs/fase3/figuras/fig_03_clima_t_vs_t1_aic.png)

- **Modelo de comparación:** ln(rendimiento) explicado por la lluvia anual, la Tmax y Tmin medias anuales, y la lluvia, la Tmax máxima y la Tmin mínima de la ventana de floración, con efectos fijos de municipio y año, en la misma muestra (2,217 municipio-año observados). Resultados en [clima_t_vs_t1_aic.csv](../../outputs/fase3/clima_t_vs_t1_aic.csv).
- **Gana el clima del mismo año, en las tres ventanas:** el del año anterior tiene un AIC peor por 20 a 36 puntos. La mejor ventana es la **primavera del calendario (21 de marzo a 20 de junio)**. El resultado es el mismo con el rendimiento en nivel.
- Meter los dos años juntos mejora el AIC en 3.7 puntos, pero el R² dentro del municipio solo pasa de 2.2% a 2.9%. Se queda como especificación alternativa para la Fase 4.
- **El clima del año explica poco de la variación año a año del rendimiento** (R² dentro de 2 a 3%). Confirma lo que se vio en el EDA: la roya y el manejo pesan más que el clima en el corto plazo.

### 4.3 Escala del rendimiento

![Escala del rendimiento](../../outputs/fase3/figuras/fig_04_escala_rendimiento.png)

- **Box-Cox** con los mismos efectos fijos: λ = 0.73, IC 95% de 0.67 a 0.80. **No incluye ni el 0 (logaritmo) ni el 1 (nivel).**
- Los residuos en nivel se parecen más a una normal (asimetría −0.14 y curtosis 1.5) que en logaritmo (−1.53 y 5.4). El logaritmo estira los desplomes, como Naolinco en 2015 con 0.24 t/ha.
- En cambio, el logaritmo sale mejor en las demás pruebas:

| Prueba | Logaritmo | Nivel |
|---|---|---|
| RESET (forma funcional), p | 0.005 | 0.0000004 |
| Breusch-Pagan, p | 1e-27 | 3e-46 |
| Wooldridge (correlación serial), p | 2e-32 | 4e-66 |
| Observaciones con Cook > 4/n | 83 | 120 |

- **Conclusión:** con 2,217 observaciones y errores estándar robustos, la normalidad de los residuos es el supuesto que menos pesa; la forma funcional y la varianza pesan más. Por eso conviene seguir con el **logaritmo del PRD** y reportar el nivel como sensibilidad (sección 8, F1).

### 4.4 Diagnósticos del modelo base

Modelo: ln(rendimiento) ~ lluvia anual + Tmax media + Tmin media + lluvia, Tmax máxima y Tmin mínima de primavera | municipio + año. Son 2,217 municipio-año.

| Supuesto (PRD, etapa 4) | Prueba | Resultado | Qué se hace |
|---|---|---|---|
| Linealidad | RESET de Ramsey | F = 5.3, p = 0.005: **no se cumple** | Términos cuadráticos en temperatura: el AIC mejora 5.7, pero el RESET sigue significativo (p = 0.0008). En la Fase 4 se prueban umbrales e interacción con la roya |
| Normalidad de residuos | Shapiro-Wilk, Q-Q | W = 0.907, p < 0.001: **no se cumple** (cola izquierda) | Inferencia robusta; con n = 2,217 los coeficientes siguen siendo consistentes |
| Homocedasticidad | Breusch-Pagan | BP = 376, p < 0.001: **no se cumple** | Errores estándar robustos |
| Independencia | Wooldridge para panel | F = 145, p < 0.001: **hay correlación serial** | Errores agrupados por municipio o Driscoll-Kraay (F2) |
| Multicolinealidad | VIF | Máximo 1.8 (Tmin media): **se cumple** | Ninguna |
| Influyentes | Cook y leverage | 83 con Cook > 4/n, pero el máximo es 0.017; ninguno con leverage alto | Se reporta con y sin ellos (abajo) |

**Sensibilidad de los efectos del clima** ([sensibilidad_coeficientes.csv](../../outputs/fase3/sensibilidad_coeficientes.csv)). Cada cifra es el % de cambio en el rendimiento por °C, o por 100 mm de lluvia, con su IC 95%:

![Sensibilidad de los coeficientes](../../outputs/fase3/figuras/fig_05_sensibilidad_coeficientes.png)

| Variable | Base, EE por municipio | Base, EE Driscoll-Kraay | Con imputados | Sin atípicos | Robusta MM |
|---|---|---|---|---|---|
| Tmax máxima de primavera (°C) | −9.0 (−12.9 a −5.1) | −9.0 (−14.7 a −3.2) | −7.9 | −3.0 (−5.9 a −0.1) | −7.1 |
| Tmin media anual (°C) | +40.0 (+22.0 a +57.9) | +40.0 (+10.6 a +69.4) | +39.5 | +21.7 (+6.7 a +36.6) | +31.5 |
| Tmin mínima de primavera (°C) | −6.6 (−10.1 a −3.1) | −6.6 (−16.1 a +2.9) | −6.0 | −2.1 (−5.1 a +0.9) | −4.5 |
| Lluvia de primavera (100 mm) | −3.0 (−5.7 a −0.3) | −3.0 (−6.9 a +0.9) | −3.0 | −4.5 (−6.8 a −2.3) | −3.4 |
| Tmax media anual (°C) | +4.4 (−12.3 a +21.0) | +4.4 (−19.0 a +27.7) | +3.8 | −15.2 (−28.8 a −1.7) | −9.7 |
| Lluvia anual (100 mm) | −0.8 (−1.7 a +0.2) | −0.8 (−2.7 a +1.1) | −0.6 | +0.1 | −0.0 |

Qué dice esta tabla, sin interpretar todavía los efectos (eso es de la Fase 4):

- **Con imputados (D1)** casi nada cambia: la imputación no mueve los resultados.
- **Signo estable en todas las versiones:** Tmax máxima de primavera (negativo), Tmin media anual (positivo), Tmin mínima de primavera y lluvia de primavera (negativos). **Signo inestable:** lluvia anual y Tmax media anual. Según la regla 7 del PRD, estas dos no se pueden reportar como hallazgo firme.
- **Los atípicos pesan** (D3): sin ellos los efectos de temperatura bajan a la mitad. La regresión robusta MM queda en medio. Se conservan los atípicos, y la Fase 4 reporta las dos versiones.
- **Driscoll-Kraay ensancha mucho los intervalos**, porque toma en cuenta que los municipios comparten el clima de cada año. Con él, la lluvia y la Tmin mínima de primavera dejan de ser significativas. Esto define la decisión F2.

### 4.5 Mala cosecha: base móvil contra base fija (D5)

![Mala cosecha móvil contra fija](../../outputs/fase3/figuras/fig_02_mala_cosecha_movil_vs_fija.png)

| Base | Tasa 15% | Tasa 10% | Tasa 20% | 2020-2025 |
|---|---|---|---|---|
| Móvil, 5 años previos (PRD, principal) | 24.9% | 29.7% | 20.6% | 2.4% |
| Fija, promedio 2006-2013 (sensibilidad) | 40.5% | 46.7% | 35.0% | 49.3% |

Las dos bases coinciden en 74% de los municipio-año ([mala_cosecha_movil_vs_fija.csv](../../outputs/fase3/mala_cosecha_movil_vs_fija.csv)), pero **miden cosas distintas**:

- La móvil detecta **choques**: un año malo comparado con los recientes. Es la que sirve para la alerta temprana de la etapa 5.
- La fija detecta **la pérdida que no se recuperó**: desde 2020, la mitad de los municipios sigue al menos 15% debajo de su nivel anterior a la roya.

Se queda la móvil como principal (D5). La fija se reportará como contexto, porque ese es el hallazgo de fondo del proyecto.

---

## 5. Corte transversal por municipio

### 5.1 Adecuación para PCA y factores

![KMO y MSA por bloque](../../outputs/fase3/figuras/fig_06_kmo_msa.png)

El PRD pide KMO mayor a 0.6 y Bartlett significativo. Se quitaron primero las variables casi idénticas a otra (|r| > 0.95) y luego, una por una, las de MSA < 0.5 ([kmo_msa_por_variable.csv](../../outputs/fase3/kmo_msa_por_variable.csv)):

| Bloque | Variables | KMO | Bartlett | Qué salió |
|---|---|---|---|---|
| Estructural | 20 → 16 | 0.74 → **0.79** | χ² = 1,018, gl 120, p < 0.001 | Pérdidas por enfermedad y por plaga, apoyos de gobierno, problemas de mano de obra (MSA < 0.5) |
| Social | 12 → 11 | **0.84** | χ² = 900, gl 55, p < 0.001 | % con pensión (r = 0.97 con % de 65 años o más) |
| Clima | 18 → 14 | 0.68 → **0.69** | χ² = 1,439, gl 91, p < 0.001 | Tmin media, Tmin mínima anual y Tmax máxima de feb-may, por casi idénticas a la Tmax media anual (r de 0.97 a 0.99; entre municipios las temperaturas se mueven juntas con la altitud); frecuencia de declaratorias de desastre, por MSA < 0.5 |
| Estructural y social juntos | 32 → 31 | 0.76 | χ² = 2,482, gl 465, p < 0.001 | % con pensión |

- **Los tres bloques son aptos para PCA y factores.** El de clima es el más justo (0.69), pero pasa el mínimo del PRD.
- Las variables que salen por MSA no se pierden: pueden entrar directo como predictores en las regresiones. Ojo con las pérdidas por enfermedad, que en el EDA sí se asociaban con el rendimiento (−0.25).
- Los VIF dentro de cada bloque llegan a 12-29. Es justo lo que el PCA resuelve.

### 5.2 Normalidad

- **Univariada:** no pasan Shapiro 15 de 16 variables del bloque estructural, 10 de 11 del social y 11 de 14 del de clima. Muchas son porcentajes con valores cerca de 0.
- **Multivariada:** Mardia (asimetría y curtosis) y Henze-Zirkler rechazan la normalidad en todos los bloques (p < 0.001).
- **Qué implica:** el PCA y el clustering no necesitan normalidad. El LDA sí la supone (etapa 3), así que ahí se compara con QDA o con una versión no paramétrica y se reporta la limitación, como prevé el PRD.

### 5.3 Atípicos multivariados

![Mahalanobis robusta](../../outputs/fase3/figuras/fig_07_mahalanobis_robusta.png)

Se usó la distancia de Mahalanobis robusta (MCD con 75% de los casos), con corte en χ² al 97.5% ([mahalanobis_robusta.csv](../../outputs/fase3/mahalanobis_robusta.csv)):

| Bloque | Atípicos | Quiénes, en general |
|---|---|---|
| Estructural y social | 17 de 99 | Municipios serranos indígenas (Tehuipango, Texcatepec, Zontecomatlán, Chumatlán, Tlachichilco), más Apazapan, Banderilla e Ixhuatlancillo |
| Estructural | 21 de 99 | Mezcla de municipios chicos y grandes (Martínez de la Torre, Paso del Macho) |
| Social | 23 de 99 | Municipios indígenas de alta marginación |
| Clima | 22 de 99 | Sur de tierras bajas (Sayula, San Juan Evangelista, Oluta, Acayucan), norte frío (Huayacocotla) y costa (Nautla, Vega de Alatorre) |

- **No son errores, son municipios distintos al núcleo cafetalero** (centro: Coatepec, Huatusco, Córdoba). La distancia clásica los esconde porque ellos mismos inflan la covarianza.
- Con 11 a 31 variables y solo 99 municipios, el corte χ² marca de más. Por eso se usan como **marca**, no para excluir: en la Fase 4 el clustering y el LDA se repiten sin ellos para ver si las tipologías cambian (F5).

---

## 6. Otros pendientes resueltos

### 6.1 Signo del índice de marginación

Media del índice de marginación 2020 (método DP2) por grado, en los cafetaleros ([marginacion_indice_por_grado.csv](../../outputs/fase3/marginacion_indice_por_grado.csv)):

| Grado | Muy alto | Alto | Medio | Bajo | Muy bajo |
|---|---|---|---|---|---|
| Índice medio | 46.6 | 51.1 | 53.5 | 55.3 | 57.9 |

**Confirmado: un índice más alto significa menos marginación.** La correlación de +0.26 con el rendimiento del EDA quiere decir que los municipios menos marginados rinden más.

### 6.2 CA2022 contra SIAP en la zona de Córdoba (A2)

Producción de café de 2022 por distrito de desarrollo rural (DDR) en los 99 cafetaleros ([ca22_vs_siap_2022_por_ddr.csv](../../outputs/fase3/ca22_vs_siap_2022_por_ddr.csv)):

| DDR | SIAP (t) | CA2022 (t) | CA / SIAP |
|---|---|---|---|
| Fortín (Córdoba) | 115,563 | 206,971 | **1.79** |
| Coatepec | 48,717 | 53,036 | 1.09 |
| Martínez de la Torre | 57,460 | 26,889 | **0.47** |
| Huayacocotla | 7,245 | 776 | 0.11 |
| Total de cafetaleros | | | 1.23 |

- La diferencia se concentra en las cabeceras urbanas del DDR Fortín: Ixtaczoquitlán (44 veces), Córdoba (16), Rafael Delgado (16) y Fortín (7). Es consistente con la hipótesis de la revisión: el censo registra la producción donde vive el productor o está su unidad, y el SIAP donde está el cultivo.
- El SIAP sigue mandando en producción (A2). **Advertencia para el bloque estructural:** en esos municipios urbanos los porcentajes del CA2022 describen a productores que pueden cultivar en otro municipio. Se anota como limitación del reporte.

---

## 7. Pendientes para la Fase 4

1. **No linealidad** (el RESET falla aun con cuadráticos): probar umbrales de temperatura (días o grados sobre un óptimo) y la interacción del clima con los años de la roya.
2. **Atípicos de rendimiento (D3):** reportar cada efecto con y sin ellos, y con la regresión robusta MM.
3. **Clima de dos años:** reportar el modelo con t y t−1 juntos como especificación alternativa.
4. **LDA:** como no hay normalidad multivariada, comparar con QDA y revisar la M de Box.
5. **Tipologías:** repetir el clustering sin los atípicos multivariados.
6. **CA2022 en el DDR Fortín:** anotar la limitación en la interpretación de las tipologías.

---

## 8. Decisiones que necesitan tu aprobación

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| F1 | Escala del rendimiento en la regresión | a) Logaritmo (PRD); b) nivel; c) Box-Cox con λ = 0.75 | **a**, con el nivel como sensibilidad (sección 4.3) |
| F2 | Error estándar principal | a) Driscoll-Kraay (correlación serial y entre municipios del mismo año); b) agrupado por municipio (PRD); c) agrupado por municipio y año | **a**, con b como sensibilidad: es el más conservador y el único que considera que los municipios comparten el clima del año (sección 4.4) |
| F3 | Método de imputación | a) Efectos fijos + residuo interpolado; b) solo efectos fijos (D1 literal) | **a**: mitad del error y sin sesgo en los bordes (sección 4.1) |
| F4 | Bloques para el PCA y los factores | a) Tres bloques: estructural (16), social (11) y clima (14); b) estructural y social juntos (31) y clima (14) | **a**: KMO más alto y factores más fáciles de interpretar |
| F5 | Atípicos multivariados en clustering y LDA | a) Conservarlos y repetir sin ellos como sensibilidad; b) excluirlos al construir las tipologías | **a**: son municipios reales y distintos, no errores |

### 8.1 Decisiones tomadas (sesión 5, 2026-12-04)

Arturo aprobó las recomendaciones en todos los puntos:

| # | Decisión |
|---|---|
| F1 | ln(rendimiento) en la regresión; el nivel como sensibilidad |
| F2 | Errores estándar Driscoll-Kraay como principales; agrupados por municipio como sensibilidad |
| F3 | Imputación con efectos fijos de municipio y año más el residuo del municipio interpolado |
| F4 | PCA y factores en tres bloques: estructural (16 variables), social (11) y clima (14) |
| F5 | Los atípicos multivariados se conservan; clustering y LDA se repiten sin ellos como sensibilidad |

---

## 9. Qué sigue (Fase 4, Algoritmos y modelos, cuando la apruebes)

Las seis etapas del PRD en orden: PCA y factores por bloque → clustering (Ward y k-medias, con silueta, Calinski-Harabasz y Jaccard por bootstrap) → LDA → regresión lineal con efectos fijos → regresión logística con separación temporal (entrenar hasta 2018, probar de 2019 en adelante) → escenarios de +1 °C, +2 °C y −10% de lluvia. Se documenta en `docs/fases/FASE_4_Algoritmos_Modelos.md`.

---

## 10. Aprobación

- [x] Revisé las pruebas de supuestos y los resultados
- [x] Decidí F1 a F5 (sección 8)
- [x] Apruebo pasar a la Fase 4

Comentarios o correcciones:

> Aprobada por Arturo en el chat, sesión 5 (2026-12-04), con las recomendaciones de la sección 8.1.
