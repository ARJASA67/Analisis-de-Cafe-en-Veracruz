# Fase 4. Algoritmos y modelos

**Proyecto:** Café de Veracruz: productividad, clima y mercado ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 5 y 6 de diciembre de 2026 (sesiones 6 a 9)
**Estado:** aprobada por Arturo el 6 de diciembre de 2026 (sesión 9); G1 a G20 decididas

---

## 1. Objetivo de la fase

Ajustar las seis etapas del pipeline del PRD (sección 6) sobre los datos que dejó la Fase 3, respetando las decisiones D1 a D7 y F1 a F5:

1. PCA y análisis de factores por bloque → factores interpretados.
2. Clustering → tipologías de municipios.
3. Análisis discriminante → validar las tipologías y ver qué variables las separan.
4. Regresión lineal con efectos fijos → efecto del clima en el rendimiento.
5. Regresión logística → probabilidad de mala cosecha y alerta temprana.
6. Escenarios y presupuesto → pérdida esperada en toneladas y pesos y techo de inversión.

---

## 2. Qué se hizo

| Etapa | Script | Salidas principales |
|---|---|---|
| 1. PCA y factores | `01_pca_factores.R` | `pca_factores_*.csv`, `pca_factores_resumen.json`, `data/processed/factores_municipio.csv`, fig_01 |
| 2. Clustering | `02_clustering.R` | `clustering_*.csv`, `clustering_resumen.json`, `data/processed/tipologias_municipio.csv`, fig_02 a fig_04 |
| 3. Discriminante | `03_discriminante.R` | `discriminante_*.csv`, `discriminante_resumen.json`, fig_05 y fig_06 |
| 4. Regresión | `04_regresion.R` | `regresion_*.csv`, `regresion_resumen.json`, fig_07 y fig_08 |
| 5. Logística | `05_logistica.R` | `logistica_*.csv`, `logistica_resumen.json`, fig_09 a fig_11 |
| 6. Escenarios y presupuesto (dos líneas) | `06_escenarios.R` | `escenarios_*.csv`, `escenarios_resumen.json`, fig_12 y fig_13 |
| Extra. Consultas y factores del rendimiento | `07_consultas_factores.R` | `consultas_*.csv`, `consultas_resumen.json`, fig_14 |
| Extra. Puntos óptimos y meses críticos | `08_optimos.R` | `optimos_*.csv`, `optimos_resumen.json`, fig_15 y fig_16 |
| Extra. Proyección para 2027 | `09_proyeccion_2027.R` | `proyeccion_2027_*.csv`, `proyeccion_2027_resumen.json` |
| Extra G15. GAEZ y escenarios UNAM | `10_gaez_unam.py` | `g15_gaez_*.csv`, `g15_unam_*.csv`, `g15_resumen.json`, fig_17 y fig_18 |
| Extra G15. Clima diario | `11_clima_diario.py` y `11b_clima_diario_modelos.R` | `data/processed/clima_diario_municipio_anio.csv`, `g15_diario_*.csv`, `g15_diario_resumen.json`, fig_19 |
| Extra G20. Escenarios con ERA5-Land | `11c_escenarios_era5.R` | `escenarios_era5_*.csv`, `escenarios_era5_resumen.json`, fig_20 |

Los scripts están en `scripts/04_modelos/` y las salidas en `outputs/fase4/` (figuras en `outputs/fase4/figuras/`).

---

## 3. Cómo se reproduce

Desde la raíz del proyecto, en este orden (cada script lee las salidas del anterior):

```powershell
& "C:\Program Files\R\R-4.6.2\bin\Rscript.exe" scripts/04_modelos/01_pca_factores.R
```

Y lo mismo con `02_clustering.R`, `03_discriminante.R`, `04_regresion.R`, `05_logistica.R`, `06_escenarios.R`, `07_consultas_factores.R`, `08_optimos.R` y `09_proyeccion_2027.R`. Tiempos aproximados: 75, 50, 55, 10, 5, 2, 2, 17 y 5 segundos. Usa los paquetes de `.r_lib/` (Fase 3) y las semillas fijas de cada script.

El extra G15 (sección 13.1) se corre con Python:

```powershell
python scripts/04_modelos/10_gaez_unam.py
```

Tarda unos 60 segundos. Necesita los GeoTIFF de GAEZ (`scripts/01_recoleccion/12_gaez.py`), las capas de la UNAM (`scripts/01_recoleccion/05_clima_unam.py`) y las salidas de 06, 07, 08 y 09.

El clima diario (sección 13.2) va después, en este orden:

```powershell
python scripts/04_modelos/11_clima_diario.py
```

```powershell
& "C:\Program Files\R\R-4.6.2\bin\Rscript.exe" scripts/04_modelos/11b_clima_diario_modelos.R
```

```powershell
& "C:\Program Files\R\R-4.6.2\bin\Rscript.exe" scripts/04_modelos/11c_escenarios_era5.R
```

Necesita los archivos de ERA5-Land (`scripts/01_recoleccion/11_clima_era5land.py`, con cuenta gratuita de Copernicus). La descarga tarda unas 8 horas por la fila del servidor y se puede interrumpir y retomar.

En la sesión 7 se agregó a `04_regresion.R` la escritura de `regresion_m6_coef_vcov.csv` y a `05_logistica.R` la de `logistica_L2_coef_vcov.csv`, que necesita la etapa 6. Se volvieron a correr y **ninguna de sus salidas anteriores cambió** (comparación byte a byte).

---

## 4. Etapa 1. PCA y análisis de factores

**Método.** Tres bloques (F4): estructural (16 variables), social (11) y clima (14). Extracción por mínimos residuos.

- **Número de factores:** el k que dan más criterios entre Kaiser, análisis paralelo de componentes, paralelo de factores y MAP; si empatan, gana el paralelo de componentes.
- **Rotación:** promax si alguna correlación entre factores |φ| ≥ 0.32; si no, varimax.
- **Puntajes:** método de ten Berge (conservan las correlaciones entre factores). Se guardan también los puntajes de PCA como alternativa.

**Resultado.**

| Bloque | k | Rotación | Ajuste | Factores |
|---|---|---|---|---|
| Estructural | 3 | promax | 54% de varianza | est_F1 Tecnificación y asistencia técnica; est_F2 Insumos químicos y crédito; est_F3 Manejo del cafetal y presión de mercado |
| Social | 2 (G1) | promax, φ = −0.66 | TLI 0.82 | soc_F1 Población indígena y rezago; soc_F2 Urbanización y escolaridad |
| Clima | 3 | varimax | 71% de varianza; TLI 0.60, RMSR 0.037 | cli_F1 Disponibilidad de agua; cli_F2 Altitud y frescura; cli_F3 Variabilidad climática |

**Advertencias.**

- En el bloque social el paralelo de componentes daba k = 1; se escogió k = 2 porque lo dan los demás criterios y separa dos dimensiones interpretables (G1).
- `iter_graproes` queda casi Heywood (comunalidad 0.999).
- Factores débiles: est_F2 (congruencia de 0.73 con la versión de Spearman) y cli_F3 (0.70 sin los atípicos).
- La superficie media por unidad de producción no carga en ningún factor (h² = 0.15).

Figura: fig_01 (sedimentación y análisis paralelo). Nombres en `pca_factores_nombres.csv`.

---

## 5. Etapa 2. Clustering

**Método.** Entrada: los 8 puntajes factoriales. El rendimiento y el riesgo **no** entran; solo describen las tipologías, para no hacer circular la regresión. Ward y k-medias para k = 2 a 8, con estabilidad por `clusterboot` (500 remuestras).

**Regla para k:** la mayor silueta entre los k cuyos clusters tienen todos Jaccard ≥ 0.75 y al menos 5 municipios.

**Resultado: k = 3 (G3).** Jaccard de 0.83 a 0.90, Calinski-Harabasz máximo y silueta de 0.24 (baja: las tipologías son gradientes, no grupos separados).

| Tipología | Municipios | Rendimiento medio |
|---|---|---|
| 1. Zona alta central | 49 | 2.23 t/ha |
| 2. Tierra baja tecnificada | 28 | 2.01 t/ha |
| 3. Sierra indígena de bajo manejo | 22 | 1.83 t/ha |

**Por qué se llaman así (G2).** El algoritmo solo numera los grupos; el nombre sale de lo que más distingue a cada uno (promedios municipales de `clustering_perfiles.csv`):

- **Zona alta central:** cafetales a 1,126 m, la mayor altitud, y casi todos sus municipios en las montañas del centro del estado.
- **Tierra baja tecnificada:** cafetales a 481 m, la más cálida, y donde más se usan fertilizante químico (66%) y asistencia técnica (8.2%).
- **Sierra indígena de bajo manejo:** 66% de la población habla una lengua indígena, y es donde menos se poda (24%) y se fertiliza (25%).

- Los 23 atípicos multivariados (MCD) caen todos en las tipologías 2 y 3. Sin ellos el ARI contra la solución completa es 0.33: las tipologías 2 y 3 dependen de esos municipios, lo que confirma conservarlos (F5).
- La tasa de mala cosecha no difiere entre tipologías (p = 0.12).

Figuras: fig_02 (índices por k), fig_03 (dendrograma de Ward), fig_04 (perfiles).

---

## 6. Etapa 3. Análisis discriminante

**Con los 8 factores (LDA, modelo principal, G4):**

- Exactitud dejando uno fuera: **93.9%** (κ = 0.90), contra 37.4% del azar proporcional. Lambda de Wilks = 0.058.
- QDA: 87.9%. Con grupos de 22 municipios estima peor sus tres matrices de covarianza.
- Supuestos: la M de Box rechaza la igualdad de covarianzas (p ≈ 10⁻¹⁸) y Henze-Zirkler rechaza la normalidad en las tres tipologías. Por eso la exactitud se reporta con validación cruzada y no con pruebas que dependen de esos supuestos.

**Con variables originales:** la selección por pasos con Wilks dejó 8 variables (insecticida, HLI, problemas de costos, lluvia de febrero a mayo, tendencia de Tmax, monitoreo de plagas, problemas con intermediarios y población rural). Exactitud con validación cruzada anidada (la selección se repite dentro de cada pliegue): 93.9%.

- LD1 es el eje social (rezago e indígena contra urbanización).
- LD2 es el eje de insumos químicos y calor contra la altitud.

Figuras: fig_05 (planos discriminantes), fig_06 (estructura).

---

## 7. Etapa 4. Regresión lineal con efectos fijos

**Modelo final = M1 base:** ln(rendimiento) con 6 variables de clima, efectos fijos de municipio y de año y errores Driscoll-Kraay con 2 rezagos. n = 2,217 municipio-año con rendimiento observado.

**Umbrales (M2): ninguno se adopta (G5).** La regla pide las cuatro condiciones: ΔAIC ≤ −4, bisagra con p < 0.05 con Driscoll-Kraay, umbral fuera del borde de la rejilla y que RESET no empeore. Todas las bisagras empeoran RESET. Se descartó la regla de solo AIC, que adoptaba una bisagra en Tmin > 20.5 °C en el borde de la rejilla, con p = 0.06 y signo inestable.

**Efectos estables (en todas las sensibilidades):**

- Tmax máxima de primavera: **−8.6% por °C** (IC 95% de −13.7 a −3.2). Es estable entre especificaciones con TerraClimate, pero **no se confirma con ERA5-Land** (−3.4%, no significativo; sección 13.2).
- Tmin media anual: +49% por °C, pero **no sirve para escenarios** (ver abajo).

**Diagnósticos.** Fallan RESET, Shapiro, Breusch-Pagan y Wooldridge (por eso Driscoll-Kraay y la sensibilidad). VIF ≤ 1.8. R² dentro de 2.2%: el clima del año explica poco de la variación del rendimiento una vez quitados los efectos del municipio y del año.

**Interacciones.**

- Roya × tipología: durante la epidemia (2013-2017) la tierra baja rindió +16% contra la zona alta; la roya le pegó más a la zona alta.
- Clima × tipología (M4): la prueba conjunta rechaza (p = 0.0001), pero por variable solo la Tmin media difiere (p = 0.04); los extremos de primavera no (p = 0.47 y 0.65).
- Clima × factores (M5): nada significativo después de Holm.

**Hallazgo clave para los escenarios.** Con efectos de año, las temperaturas medias anuales varían solo ~0.1 °C (desviación estándar) dentro de cada municipio. Un +1 °C en ellas es una extrapolación de ~10 desviaciones y el modelo final daría +33%, que no es creíble. M6 cambia los efectos de año por controles (roya, precio real de la arábica y tendencia lineal) para que entre el calentamiento común; con +1 °C en todas las temperaturas da −9.9%.

Figuras: fig_07 (sensibilidad de los efectos), fig_08 (pendientes por tipología).

---

## 8. Etapa 5. Regresión logística y alerta temprana

**Respuesta:** `mala_15` (rendimiento 15% o más bajo su base móvil de 5 años, D5). Entrenamiento 2006-2018 y prueba 2019 en adelante. La prueba solo tiene 32 eventos: después de la roya casi no hubo malas cosechas.

| Modelo | Predictores | AUC prueba |
|---|---|---|
| L1 explicativo | clima, declaratorias, roya, dinámica y 8 factores | 0.75 |
| L2 alerta temprana | clima de primavera, eventos del año anterior, dinámica y tipología | 0.67 |
| L3 solo dinámica | rel_ant, base_rel, mala_ant | **0.87** (0.80-0.94); 0.84 con ventana creciente desde 2010 |

- Las anomalías y las medias de referencia se calculan solo con los años de entrenamiento (sin fuga de información).
- El clima de primavera solo da AUC 0.35 en la prueba: **no se sostiene fuera de muestra**. L3 se agregó al verlo.
- Calibración: Hosmer-Lemeshow rechaza en la prueba en todos los modelos; sobreestiman el riesgo después de 2019.
- Razones de momios de L3: base_rel 1.37, mala_ant 2.49 y rel_ant 0.80 (por cada 10%).

**L2 contra L3 (G7, `logistica_comparacion_L2_L3.csv`).**

- El AUC de L3 es mayor (DeLong p = 5 × 10⁻⁹ en la prueba y 10⁻⁶ con la ventana creciente).
- En los 10 municipios de más riesgo de cada año empatan: 12 contra 12 aciertos en la prueba y 74 contra 76 con la ventana creciente. Ordenan casi igual dentro de cada año (Spearman de 0.86 a 0.95).
- Conclusión: L3 gana en el nivel del riesgo entre años (el clima de L2 sube o baja años completos y se equivoca); para escoger a quién alertar dentro de un año los dos sirven igual.

Figuras: fig_09 (ROC), fig_10 (calibración), fig_11 (razones de momios).

---

## 9. Etapa 6. Escenarios y techo de inversión

### 9.1 Método

**Escenarios (PRD):** +1 °C, +2 °C, −10% de lluvia, +1 °C con −10% de lluvia y +2 °C con −10% de lluvia. La lluvia baja 10% sobre la normal 2003-2025 de cada municipio (anual y de primavera).

**Rango con dos modelos (G6):**

- **A. Modelo final, extremos de primavera:** se calientan solo la Tmax máxima y la Tmin mínima de primavera, que sí varían dentro del municipio. Las medias anuales no se mueven porque no están identificadas.
- **B. M6 sin efectos de año, todas las temperaturas:** se calientan las cuatro temperaturas.

**Cálculo por municipio:**

- Cambio en ln(rendimiento): eᵢ = dᵢ′b, con dᵢ el vector de desplazamientos del escenario. Cambio en % = 100 (exp(eᵢ) − 1).
- Toneladas = cambio en % × producción base (equivale a cambio de rendimiento × superficie cosechada, con la superficie fija).
- Pesos = toneladas × precio medio rural real del municipio (pesos de 2025, ponderado por la producción).
- **Base: promedio 2019-2025 (G8).** Los 99 municipios tienen los siete años completos. Producción en café cereza (SIAP).

**Intervalos de 95% por el método delta** con la covarianza Driscoll-Kraay: en el municipio, en la escala logarítmica; en tipologías y en el estado, sobre la suma, con el gradiente g = Σ Wᵢ exp(eᵢ) dᵢ.

**Techo de inversión:** valor presente de la pérdida anual a 5 y 10 años con la tasa social de descuento de **10% real** (G9; factores de anualidad 3.79 y 6.14). Es lo máximo que vale la pena gastar si una medida evitara toda la pérdida. Para una medida que cuesta C pesos por hectárea y evita una fracción f de la pérdida:

> beneficio/costo = f × techo por hectárea / C

El techo supone la pérdida completa del escenario desde el primer año, así que es una **cota superior** (G10).

### 9.2 Base

| | Veracruz | Zona alta central | Tierra baja tecnificada | Sierra indígena |
|---|---|---|---|---|
| Municipios | 99 | 49 | 28 | 22 |
| Producción (t de cereza por año) | 243,116 | 148,210 | 44,235 | 50,671 |
| Superficie cosechada (ha) | 131,889 | 78,970 | 21,540 | 31,380 |
| Valor (millones de pesos de 2025) | 1,918.5 | 1,184.6 | 343.6 | 390.4 |

Precio medio: 7,891 pesos por tonelada de cereza.

### 9.3 Resultados para Veracruz

| Escenario | A: cambio (IC 95%) | B: cambio (IC 95%) | Pérdida anual (t) | Pérdida anual (millones $) | Techo a 10 años (millones $) | Techo a 10 años por ha ($) |
|---|---|---|---|---|---|---|
| +1 °C | −14.4% (−25.7 a −3.2) | −9.9% (−28.7 a +9.0) | 24,000 a 35,100 | 189 a 277 | 1,163 a 1,703 | 8,800 a 12,900 |
| +2 °C | −26.8% (−46.0 a −7.6) | −18.8% (−52.7 a +15.2) | 45,600 a 65,200 | 360 a 514 | 2,211 a 3,160 | 16,800 a 24,000 |
| −10% de lluvia | +2.7% (−1.4 a +6.7) | +0.1% (−3.1 a +3.3) | sin pérdida | sin pérdida | 0 | 0 |
| +1 °C y −10% de lluvia | −12.2% (−22.9 a −1.4) | −9.8% (−29.4 a +9.8) | 23,800 a 29,600 | 188 a 233 | 1,156 a 1,434 | 8,800 a 10,900 |
| +2 °C y −10% de lluvia | −24.9% (−43.7 a −6.0) | −18.7% (−53.3 a +15.9) | 45,500 a 60,400 | 359 a 477 | 2,205 a 2,930 | 16,700 a 22,200 |

El rango de cada columna va de B (límite bajo) a A (límite alto). A 5 años los techos son 62% de los de 10 años (factor 3.79 contra 6.14); están en `escenarios_rango_techo.csv`.

**Lectura.**

- Los dos modelos dan **pérdidas con +1 °C y +2 °C**, de 10% a 14% y de 19% a 27% de la producción. A es significativo; el intervalo de B incluye el cero.
- **Menos lluvia no daña** en estos modelos: los coeficientes de lluvia son negativos y no significativos (en Veracruz la lluvia no es el factor limitante del café en el rango observado). Por eso el escenario combinado pierde un poco menos que el de solo temperatura.
- Como el modelo no tiene pendientes por tipología para los extremos de primavera (G11), el **porcentaje** de pérdida es el mismo en las tres tipologías; cambian las toneladas y los pesos por el tamaño de la producción.

### 9.4 Por tipología (+1 °C)

| Tipología | Pérdida anual (millones $) | Techo a 10 años (millones $) | Techo a 10 años por ha ($) |
|---|---|---|---|
| Zona alta central | 117 a 171 | 718 a 1,052 | 9,100 a 13,300 |
| Tierra baja tecnificada | 34 a 50 | 208 a 305 | 9,700 a 14,200 |
| Sierra indígena de bajo manejo | 39 a 56 | 237 a 347 | 7,500 a 11,000 |

- La zona alta central concentra 62% de la pérdida en pesos porque produce 61% del café.
- Por hectárea, la sierra indígena tiene el techo más bajo (rinde menos y vende un poco más barato): una medida de igual costo por hectárea da menor beneficio/costo ahí, salvo que su efecto sea mayor.
- Los 10 municipios que más pierden concentran 49% de la pérdida del estado; encabezan Tezonapa, Atzalan, Zongolica, Huatusco y Coatepec (de 13.9 a 24.0 millones de pesos al año cada uno con A). La tabla completa está en `escenarios_municipio.csv`.

### 9.5 Probabilidad de mala cosecha con L2

Aplicando los escenarios a las anomalías de primavera de L2 sobre los años de entrenamiento (2007-2018, probabilidad media de 36.1%):

| Escenario | Probabilidad media | Cambio (puntos, IC 95%) |
|---|---|---|
| +1 °C | 47.0% | +10.9 (6.1 a 15.7) |
| +2 °C | 58.1% | +22.0 (12.6 a 31.3) |
| −10% de lluvia | 32.2% | −3.9 (−5.2 a −2.6) |
| +1 °C y −10% de lluvia | 42.8% | +6.7 (1.9 a 11.4) |
| +2 °C y −10% de lluvia | 53.9% | +17.8 (8.3 a 27.3) |

Coincide en dirección con la regresión. Como el clima de L2 no predice fuera de muestra (AUC 0.35), en la línea 2 del presupuesto este cambio se usa como el límite alto de un rango cuyo límite bajo es L3 (sin clima, la probabilidad no cambia), igual que en G7.

### 9.6 Dos líneas de presupuesto (G12)

Por decisión de Arturo el presupuesto lleva **dos líneas separadas que no se suman**, porque se traslapan: el cambio del rendimiento medio de la línea 1 ya incluye parte de los años malos.

| Línea | Qué mide | Qué medidas justifica |
|---|---|---|
| 1. Pérdida crónica | Cambio del rendimiento medio por el escenario (secciones 9.3 y 9.4) | Adaptación: renovación con variedades tolerantes, sombra, asistencia técnica |
| 2. Pérdida esperada por mala cosecha | Probabilidad × severidad × valor de la producción | Gestión del riesgo: alerta temprana ligada a seguro agrícola |

**Método de la línea 2.** Para cada municipio:

- P: la frecuencia de `mala_15` en 2006-2025.
- Severidad: la caída media bajo la base móvil en esos años malos (si el municipio no tuvo ninguno, la de su tipología).
- Pérdida esperada = P × severidad × valor base 2019-2025.
- En cada escenario P se mueve con los momios de L2: P′ = logit⁻¹(logit P + b′d). El límite bajo es L3, donde P no cambia.

**Resultado para Veracruz** (P media de 27%, ponderada por el valor; severidad media de 35%):

| Escenario | Pérdida esperada por año (millones $) | IC 95% de L2 |
|---|---|---|
| Clima actual | **181** | |
| +1 °C | 181 a 268 | 228 a 308 |
| +2 °C | 181 a 363 | 281 a 446 |
| −10% de lluvia | 152 a 181 | 142 a 162 |
| +1 °C y −10% de lluvia | 181 a 231 | 193 a 270 |
| +2 °C y −10% de lluvia | 181 a 325 | 242 a 407 |

- **Con el clima actual el techo de la línea 2 es de 1,115 millones de pesos a 10 años** (8,450 pesos por hectárea). A diferencia de la línea 1, esta pérdida ya ocurre hoy, sin calentamiento.
- **Depende mucho del periodo de P (G14):** con los años de la roya (2006-2018) sería de 263 millones al año; después de la roya (2019-2025, P = 7%), de 31 millones.
- Por tipología, con el clima actual: zona alta central 126 millones al año (9,840 $/ha), tierra baja 32 (9,110 $/ha), sierra indígena 23 (4,510 $/ha). Los que más pierden: Huatusco (13.9), Coatepec (12.2), Atzalan (11.0), Totutla (10.6) y Tezonapa (8.5).
- Tablas: `escenarios_linea2_mala_cosecha.csv` (con los tres periodos) y `escenarios_linea2_municipio.csv`.

Figuras: fig_12 (Veracruz, % y pesos) y fig_13 (pesos por tipología).

### 9.7 Sensibilidad a la fuente de temperatura (G20)

Script `11c_escenarios_era5.R`. La línea 1 (pérdida crónica) se repite con los modelos A y B ajustados de nuevo con las temperaturas de ERA5-Land, porque el efecto de la Tmax de primavera no se confirma con esa fuente (sección 13.2). La lluvia, la base 2019-2025, la tasa y los escenarios no cambian. Con TerraClimate el script reproduce las 40 filas de `escenarios_agregados.csv`, así que las diferencias vienen solo de la fuente.

| Escenario | Modelo | TerraClimate (principal) | ERA5-Land (sensibilidad) | Pérdida anual (millones $) | Techo a 10 años (millones $) | Techo a 10 años por ha ($) |
|---|---|---|---|---|---|---|
| +1 °C | A | −14.4% (−25.7 a −3.2) | −7.5% (−20.3 a +5.4) | 277 → 144 | 1,703 → 883 | 12,900 → 6,700 |
| +1 °C | B | −9.9% (−28.7 a +9.0) | −9.6% (−25.3 a +6.1) | 189 → 184 | 1,163 → 1,132 | 8,800 → 8,600 |
| +2 °C | A | −26.8% (−46.0 a −7.6) | −14.4% (−38.2 a +9.3) | 514 → 277 | 3,160 → 1,700 | 24,000 → 12,900 |
| +2 °C | B | −18.8% (−52.7 a +15.2) | −18.3% (−46.7 a +10.2) | 360 → 351 | 2,211 → 2,155 | 16,800 → 16,300 |
| −10% de lluvia | A | +2.7% (−1.4 a +6.7) | +2.8% (−2.0 a +7.6) | sin pérdida | 0 | 0 |
| −10% de lluvia | B | +0.1% (−3.1 a +3.3) | −0.7% (−4.3 a +2.9) | 0 → 13 | 0 → 80 | 0 → 600 |
| +1 °C y −10% de lluvia | A | −12.2% (−22.9 a −1.4) | −4.9% (−18.3 a +8.5) | 233 → 94 | 1,434 → 577 | 10,900 → 4,400 |
| +1 °C y −10% de lluvia | B | −9.8% (−29.4 a +9.8) | −10.2% (−27.3 a +6.9) | 188 → 196 | 1,156 → 1,204 | 8,800 → 9,100 |
| +2 °C y −10% de lluvia | A | −24.9% (−43.7 a −6.0) | −12.0% (−36.3 a +12.3) | 477 → 231 | 2,930 → 1,417 | 22,200 → 10,700 |
| +2 °C y −10% de lluvia | B | −18.7% (−53.3 a +15.9) | −18.8% (−48.3 a +10.6) | 359 → 361 | 2,205 → 2,221 | 16,700 → 16,800 |

Las flechas van de TerraClimate a ERA5-Land.

**Lectura.**

- **El modelo A pierde cerca de la mitad** (−14.4% a −7.5% con +1 °C) y deja de ser significativo. No baja a −3.4% porque A también calienta la Tmin del mes más frío de primavera.
- **El modelo B casi no cambia** (−9.9% a −9.6%), aunque tampoco era significativo con TerraClimate.
- **Las cuatro estimaciones de +1 °C son pérdidas, de 7.5% a 14.4% de la producción** (de 144 a 277 millones de pesos al año). El signo se sostiene en las dos fuentes; la significancia solo está en A con TerraClimate.
- **Para la Fase 5:** con +1 °C el techo a 10 años es de 8,800 a 12,900 pesos por hectárea y, con la sensibilidad, baja hasta 6,700. Una medida que solo se paga con más de 6,700 pesos por hectárea depende de la fuente de temperatura.
- La línea 2 (mala cosecha) no se repitió. Con el clima actual no depende de la temperatura; sus escenarios con L2 siguen usando solo TerraClimate.
- Por tipología: `escenarios_era5_agregados.csv`. Coeficientes: `escenarios_era5_coeficientes.csv`. Figura: fig_20.

---

## 10. Extra. Consultas y factores que explican la producción y el rendimiento

Script `07_consultas_factores.R`. Producción y rendimiento son promedios anuales de 2019-2025 (G8); el rendimiento del periodo es la suma de la producción entre la suma de la superficie. El promedio del estado es de 1.84 t/ha de cereza.

### 10.1 Las cuatro consultas

**¿Qué municipio produce más?** Tezonapa: 21,283 t por año (8.8% del estado), con 15,043 ha. Le siguen Atzalan (14,926 t, 6.1%), Zongolica (12,495 t, 5.1%), Huatusco (12,173 t, 5.0%) y Coatepec (11,669 t, 4.8%). Tezonapa también es el primero en toda la serie 2003-2025.

**¿Qué municipio produce menos?** Oluta: 6.6 t por año en 4 ha. Le siguen Apazapan (13 t), Acayucan (16 t), Papantla (17 t) y Sayula de Alemán (18 t). Los cinco son de tierra baja tecnificada, debajo de 470 m: son municipios donde el café es marginal.

**¿Qué municipio tiene mejores rendimientos?** Huiloapan de Cuauhtémoc: 3.09 t/ha, pero en solo 67 ha. Le siguen Ixhuatlancillo (3.06, 13 ha), Catemaco (3.05, 742 ha), Tenochtitlán (2.90) y Yecuatla (2.82). Entre los que cosechan 100 ha o más, el primero es **Catemaco** (3.05 t/ha; 3.58 en 2003-2025, el mejor de toda la serie), seguido de Tenochtitlán, Yecuatla, Atzacan (2.71) y Juchique de Ferrer (2.65).

**¿Qué municipio tiene peores rendimientos?** Texcatepec: 1.26 t/ha. Le siguen Ilamatlán (1.26), Zacualpan (1.27), Huayacocotla (1.29) y Alto Lucero de Gutiérrez Barrios (1.30). Cuatro de los cinco son de la sierra indígena de bajo manejo, en el norte del estado. En toda la serie 2003-2025 los peores son los municipios marginales de tierra baja (Acayucan, 1.23 t/ha).

### 10.2 Producción: la superficie manda

- **El 99% de la diferencia de producción entre municipios viene de la superficie** y solo 1% del rendimiento (descomposición de la varianza de ln(producción); superficie y rendimiento no están correlacionados).
- La producción está concentrada: los 5 primeros hacen 30% del café del estado, los 10 primeros 49% y 28 municipios hacen 80%. 29 municipios cosechan menos de 100 ha.
- Los que más producen no son los que mejor rinden: Tezonapa produce más que nadie con 1.41 t/ha, 23% debajo del promedio del estado.

**Brecha de rendimiento.** Si cada municipio llegara al percentil 75 del rendimiento de su tipología (G13), con su misma superficie, Veracruz produciría 36,600 t más por año (+15%), unos **293 millones de pesos al año**. Por tipología: zona alta central 169 millones (+14%), sierra indígena 77 millones (+20%, la brecha relativa más grande) y tierra baja 47 millones (+13%). Tezonapa sola aporta 58 millones; le siguen Coatepec (28), Emiliano Zapata (17), Atzalan (16) y Cosautlán de Carvajal (15).

### 10.3 Factores asociados al rendimiento entre municipios

ln(rendimiento 2003-2025) contra los 8 factores de la etapa 1, estandarizados. MCO con errores HC3 y regresión robusta MM. R² = 0.34 (ajustada 0.28). Es una asociación entre municipios, no causal.

| Factor | Cambio por 1 DE | IC 95% | p (Holm) | MM |
|---|---|---|---|---|
| **Disponibilidad de agua** | **+9.9%** | 4.6 a 15.4 | 0.002 | +8.3%, p < 0.001 |
| Altitud y frescura | +5.4% | −0.1 a 11.1 | 0.40 | +3.9%, p = 0.12 |
| Insumos químicos y crédito | +4.1% | −0.9 a 9.3 | 0.68 | +3.0%, p = 0.16 |
| Variabilidad climática | −3.0% | −7.3 a 1.5 | 0.94 | −1.9% |
| Manejo del cafetal y presión de mercado | +1.8% | −3.2 a 7.0 | 1 | +4.6%, p = 0.04 |
| Urbanización y escolaridad | +2.2% | −3.9 a 8.6 | 1 | +0.7% |
| Población indígena y rezago | −1.9% | −6.9 a 3.3 | 1 | −0.9% |
| Tecnificación y asistencia técnica | +0.8% | −4.3 a 6.3 | 1 | +0.7% |

- **El único factor robusto es la disponibilidad de agua** (lluvia de primavera alta, poco déficit hídrico, suelo húmedo). Explica 15 de los 34 puntos de R².
- El manejo del cafetal (podas, semilla mejorada) solo sale en la regresión robusta; la tecnificación medida con el CA2022 no se asocia con el rendimiento.

**Perfil de los 10 mejores contra los 10 peores** (con 100 ha o más; medianas; `consultas_perfil_mejores_peores.csv`):

| Variable | 10 mejores | 10 peores | p (Wilcoxon) |
|---|---|---|---|
| Rendimiento 2019-2025 | 2.63 t/ha | 1.31 t/ha | < 0.001 |
| % usa fertilizantes | 51% | 27% | 0.04 |
| % semilla mejorada | 32% | 16% | 0.08 |
| Lluvia anual | 1,953 mm | 1,721 mm | 0.09 |
| Altitud cafetalera | 602 m | 939 m | 0.08 |
| % productores indígenas | 31% | 58% | 0.44 |
| Variabilidad del rendimiento (CV) | 0.25 | 0.43 | < 0.001 |
| Tasa de mala cosecha | 20% | 33% | < 0.001 |

- Los mejores son de la zona alta central (5) y de la tierra baja (5, sobre todo Los Tuxtlas: Catemaco, Soteapan, Mecayapan, Hueyapan de Ocampo). Los peores son cuatro municipios de la sierra de Huayacocotla (Texcatepec, Ilamatlán, Zacualpan y Zontecomatlán), cinco del DDR Fortín (Fortín, Córdoba, Amatlán de los Reyes, Coetzala y Naranjal), donde los datos del CA2022 son dudosos (limitación 6), y Alto Lucero.
- Los peores no solo rinden menos: **varían más y tienen más malas cosechas**, así que la línea 2 del presupuesto pesa más ahí.

Figura: fig_14 (efectos de los factores).

---

## 11. Extra. Puntos óptimos y meses críticos

Script `08_optimos.R`.

**Óptimos entre municipios.** ln(rendimiento) contra x + x², con los factores estructurales y sociales como controles. Si la curva tiene máximo, el óptimo es −b₁/(2b₂), con IC por bootstrap de municipios (2,000 remuestras).

| Variable | Óptimo | IC 95% | p del término cuadrático | Remuestras con máximo | Lectura |
|---|---|---|---|---|---|
| **Tmax media anual** | **22.7 °C** | 19.1 a 23.9 | 0.002 | 98% | Hay óptimo. 69 de los 99 municipios (86% de la producción) están arriba |
| Temperatura media anual | 17.9 °C | −0.2 a 20.5 | 0.15 | 85% | Indicio de óptimo, no significativo |
| Altitud cafetalera | no hay | | 0.92 | 42% | La curva es plana |
| Tmin media anual | no hay | | 0.70 | 37% | |
| Lluvia anual | no hay | | 0.07 | 9% | Sube sin llegar a un máximo: más lluvia, más rendimiento |

- **Temperatura:** arriba de una Tmax media de ~23 °C el rendimiento baja. Llevar a la mediana de los municipios (25.2 °C) a ese óptimo daría +4.9% de rendimiento; en la práctica se logra con sombra, que baja la temperatura del cafetal.
- **Altitud:** no tiene óptimo propio una vez controlados el manejo y el contexto social. Por franjas, el rendimiento es parecido de 300 a 1,500 m (de 1.98 a 2.31 t/ha) y baja arriba de 1,500 m (1.84 t/ha; 9 municipios, menos de 1% de la producción). La altitud importa por la temperatura que trae, no por sí misma.
- **Lluvia:** entre municipios, más lluvia va con más rendimiento (coincide con el factor de disponibilidad de agua). Dentro de un municipio, un año más seco no baja el rendimiento (etapa 4): lo que cuenta es la disponibilidad de agua de la zona, no la lluvia de un año.

**Óptimo dentro del municipio (panel).** Con términos cuadráticos de los extremos de primavera no hay curvatura (p = 0.54 y 0.32; el AIC baja solo 0.8). Con efectos de año la temperatura varía poco dentro del municipio y no alcanza para ubicar un óptimo.

**Meses críticos.** ln(rendimiento) contra la Tmax y la lluvia de cada mes, de julio del año anterior a diciembre del año de cosecha:

- Mes por mes, el calor de **abril** (−7.2% por °C, p = 0.006) y de **junio** (−10.3%, p = 0.003) baja el rendimiento, pero mayo sale positivo (+14.8%) y solo mayo pasa la corrección de Holm.
- Los signos alternos entre meses vecinos indican que se compensan (están correlacionados). Sumados por fase del ciclo (floración de febrero a abril, llenado del grano de mayo a septiembre, etc.) ningún efecto es significativo.
- Conclusión: el dato mensual no aísla un mes crítico mejor que el indicador de la etapa 4, la **Tmax máxima de primavera (−8.6% por °C)**. La época sensible es el calor extremo de la primavera (floración e inicio del llenado del grano).

**Época de siembra.** El SIAP no registra cuándo se siembra el café porque es un cultivo perenne, así que **no se puede estimar con estos datos**. La recomendación del calendario (plantar o renovar al inicio de las lluvias, sombrear antes de la primavera) tendrá que venir de la literatura, con nivel de evidencia B.

Figuras: fig_15 (curvas y óptimos entre municipios) y fig_16 (efecto de cada mes).

### 11.1 Qué factores afectan la producción y el rendimiento (resumen para la Fase 5)

1. **Superficie:** explica casi toda la diferencia de producción. Los grandes productores (Tezonapa, Atzalan, Zongolica, Huatusco, Coatepec) son grandes por hectáreas, no por rendimiento.
2. **Agua:** las zonas con más disponibilidad de agua rinden ~10% más por cada desviación estándar.
3. **Calor:** arriba de ~23 °C de Tmax media el rendimiento baja entre municipios, y dentro de cada municipio cada °C de Tmax máxima de primavera le quita 8.6%. 86% de la producción está en municipios arriba del óptimo.
4. **Roya:** en 2013-2017 la zona alta perdió 16% más que la tierra baja.
5. **Manejo:** los mejores municipios usan el doble de fertilizantes y de semilla mejorada que los peores, aunque los factores del CA2022 no lo confirman en la regresión.
6. **Riesgo:** los peores municipios también son los más variables y con más malas cosechas.

---

## 12. Extra. Proyección para 2027

Script `09_proyeccion_2027.R`. **No es un pronóstico del clima de 2027:** extrapola la tendencia 2003-2025 del clima y aplica los modelos de la etapa 6, con los periodos de G14. Superficie y precio fijos en el promedio 2019-2025.

**Tendencia del clima** (común a los municipios; de 2022, centro del periodo base, a 2027):

| Variable | Tendencia por año | p | Cambio a 2027 |
|---|---|---|---|
| Tmax máxima de primavera | +0.104 °C | 0.006 | **+0.52 °C** (0.19 a 0.85) |
| Tmax media anual | +0.060 °C | < 0.001 | +0.30 °C |
| Tmin media anual | +0.041 °C | < 0.001 | +0.21 °C |
| Tmin mínima de primavera | +0.046 °C | 0.12 | +0.23 °C |
| Lluvia anual y de primavera | sin tendencia | 0.87 y 0.44 | |

**Línea 1, rendimiento medio en 2027:**

- Modelo A: **−6.3%** (IC 95% de −12.5 a −1.4), es decir 227,900 t, 120 millones de pesos menos que la base.
- Modelo B: −2.4% (de −6.4 a +1.8), es decir 237,300 t.
- **Sensibilidad partiendo de 2025:** la producción venía recuperándose de la roya (217 mil t en 2019, 267 mil t en 2025). Si 2027 parte del nivel de 2025, con dos años de tendencia, serían de 260,500 t (A) a 264,800 t (B), unos 2,060 a 2,090 millones de pesos. Los modelos no proyectan la recuperación; solo restan el efecto del calor.

**Variabilidad del año.** 2027 puede ser bueno o malo. Banda de 80% con la razón histórica del rendimiento del estado sobre sus 5 años anteriores:

| Periodo (G14) | Producción 2027, P10 a P90 (modelo A) | Valor (millones $) |
|---|---|---|
| 2006-2025 (principal) | 172,800 a 264,100 t (mediana 235,900) | 1,363 a 2,084 |
| 2006-2018 (años de roya) | 155,600 a 270,600 t | 1,228 a 2,135 |
| 2019-2025 (después de la roya) | 220,300 a 252,200 t | 1,739 a 1,990 |

Con el modelo B todo sube ~4%. La variabilidad del año pesa mucho más que la tendencia del clima: en 2027 el calentamiento resta de 2% a 6%, mientras que un mal año como 2016 resta 38%.

**Línea 2, mala cosecha en 2027** (rango L3 a L2):

| Periodo (G14) | Municipios con mala cosecha esperados | Pérdida esperada (millones $) |
|---|---|---|
| 2006-2025 (principal) | 24.5 a 29.1 de 99 | 181 a 215 |
| 2006-2018 (años de roya) | 35.8 a 41.0 | 263 a 303 |
| 2019-2025 (después de la roya) | 4.6 a 5.6 | 31 a 38 |

Los municipios con mayor probabilidad (de 46% a 51% con L2) son Xalapa, Jalcomulco, Texcatepec, Zacualpan, Apazapan, Actopan, Alto Lucero, Coatepec, Coscomatepec e Ilamatlán (`proyeccion_2027_municipios_riesgo.csv`). Para un aviso más preciso hace falta el rendimiento de 2026: con él, L3 puede alertar para 2027 municipio por municipio.

---

## 13. Huecos de datos y fuentes para cubrirlos

Lo que no se pudo estimar se debe sobre todo a **la resolución de los datos**, no a que falte el tema:

- Promedios municipales que esconden la variación dentro del municipio (la altitud de los predios de un municipio varía cientos de metros).
- Clima mensual que no ve los extremos diarios.
- Ninguna fuente registra la fecha de siembra.
- Además hay un límite del periodo: en 23 años la temperatura de un municipio varía poco de un año a otro, y eso no se arregla con otra fuente, solo con datos diarios (más variación) o con más años.

| Hueco | Fuente candidata | Acceso | Qué resolvería |
|---|---|---|---|
| Extremos diarios de temperatura (umbrales, grados-día en la floración, óptimo dentro del municipio) | [CHIRTS-ERA5](https://www.chc.ucsb.edu/data) (Tmax y Tmin diarias, 0.05°, 1980 a casi hoy); [ERA5-Land daily statistics](https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics) (0.1°, 1950 a hoy); MexHiResClimDB ([Carrera-Hernández, ESSD 2025](https://essd.copernicus.org/articles/17/6911/2025/); diario, 1951-2020) | Descarga libre (CHC y Copernicus con registro gratuito) | Días arriba de 30 °C en floración, umbrales que la Tmax mensual no detecta |
| Óptimos de referencia (temperatura, lluvia, altitud) | INIFAP, *Requerimientos agroecológicos de cultivos*, 2.ª ed. ([Ruiz Corral et al.](https://www.researchgate.net/profile/Jose_Ruiz_Corral/publication/343047223_REQUERIMIENTOS_AGROECOLOGICOS_DE_CULTIVOS_2da_Edicion/links/5f1310e04585151299a4c447/REQUERIMIENTOS-AGROECOLOGICOS-DE-CULTIVOS-2da-Edicion.pdf)); [FAO GAEZ v4/v5](https://www.fao.org/gaez/en/) (aptitud y rendimiento alcanzable de café, ~1 km en v5) | Libre | Contrastar el óptimo de 22.7 °C con la literatura (nivel A si coinciden) |
| Altitud, variedad, edad y densidad por predio | Padrón Nacional Cafetalero (SADER) y el padrón estatal georreferenciado que define la ley cafetalera de Veracruz | No se encontró descarga abierta; solicitud por transparencia | Óptimo de altitud real; efecto de la variedad y de la edad del cafetal (renovación) |
| Manejo y rendimiento por unidad de producción | Microdatos del Censo Agropecuario 2022 ([INEGI, Laboratorio de microdatos](https://gaia.inegi.org.mx/documentos/ca2022/ca2022_docmet_mdm.pdf)) | Con proyecto registrado ante INEGI | Efecto de la tecnificación con miles de unidades en lugar de 99 municipios |
| Calendario del cultivo | SIAP, avance de siembras y cosechas mensual (la cosecha va de noviembre a abril, según el [escenario del SIAP](https://www.gob.mx/cms/uploads/attachment/file/691851/Escenario_cafe_jul21.pdf)) | Libre, por estado | Calendario de cosecha; la fecha de siembra seguiría viniendo de la literatura (nivel B) |
| Roya por municipio | Vigilancia epidemiológica de SENASICA desde 2013 ([ficha técnica](https://www.gob.mx/cms/uploads/attachment/file/466535/24.Ficha_T_cnica_Roya_del_cafeto_REVISION_UTC.pdf)) | Solo informes en PDF; base por solicitud | Separar el efecto de la roya del clima por municipio |
| Clima futuro con fecha (más allá de la tendencia lineal) | Repositorio del ICAyCC-UNAM, escenarios CORDEX y [horizonte 2021-2040](https://ri.atmosfera.unam.mx:8296/AR6/srv/api/records/a6aa1621-8771-4bf5-b2a0-6f10fd4295ba) (Tmax extrema mensual, GeoTIFF y NetCDF) | Libre | Ponerle fecha a los escenarios de +1 °C y +2 °C |
| Datos secundarios del café de Veracruz | [ObservaCafé UV](https://www.uv.mx/observacafe/generacion-de-informacion/datos-secundarios/) | Libre | Verificación cruzada |

**Prioridad (G15):**
1. Datos diarios (CHIRTS-ERA5 o ERA5-Land): se descargan hoy y atacan directamente el hueco principal.
2. GAEZ e INIFAP: dan el contraste con la literatura que pide el PRD para el nivel de evidencia.
3. Escenarios de la UNAM: le ponen fecha a los escenarios.

Las solicitudes por transparencia (padrón y roya) y el laboratorio de microdatos tardan semanas y quedan como recomendación para un estudio posterior.

### 13.1 Incorporación de GAEZ y de los escenarios UNAM (sesión 8)

Script `10_gaez_unam.py`. Los datos diarios (ERA5-Land) van en la sección 13.2.

**Fuentes descargadas:**
- FAO GAEZ v4: 9 GeoTIFF de café de secano con insumos altos, 5′ (~9 km), con efecto de CO₂. Aptitud y rendimiento alcanzable 1981-2010, 2020s y 2050s, RCP 4.5 y 8.5. 12 MB.
- UNAM (ICAyCC, AR6-CORDEX, 30″ ≈ 926 m): cambio mensual de Tmax en 2041-2060 y 2081-2100, y Tmax extrema en los tres horizontes. 120 archivos, unos 50 MB. El enlace del repositorio citado no servía; las capas salen del mismo GeoServer de UNIATMOS que ya usaba la Fase 1.

**Cómo se calculó:**
- Ponderación por las hectáreas de café de MapSPAM 2020 dentro de cada municipio (GAEZ está en la misma malla de 5′). Solo un municipio (30137) no tiene café en MapSPAM y se pondera por área.
- GAEZ da el rendimiento en café verde. El SIAP da café cereza. Para compararlos se usó 57.5 kg de café oro por 245 kg de cereza (factor 0.235). **Es un supuesto**: cambia el nivel del "% del alcanzable", no las correlaciones.
- Los cambios de la UNAM están referidos a 1981-2010. Se tradujeron a la variable del modelo (Tmax más alta de marzo a junio) con la climatología mensual de TerraClimate 1981-2010 de cada municipio. Luego se interpoló entre los centros de los horizontes (2030, 2050 y 2090) para fechar el +1 °C y el +2 °C sobre la base 2019-2025.

#### Resultados de GAEZ

| Indicador | Valor |
|---|---|
| Índice de aptitud medio de la zona cafetalera (0-10,000) | 2,813 (aptitud moderada a marginal) |
| Café en celdas de aptitud buena o mejor (índice ≥ 5,500) | 1.8% |
| Rendimiento alcanzable (insumos altos) | 1,885 kg/ha de café verde |
| Rendimiento observado 2019-2025, equivalente verde | 433 kg/ha |
| Observado como % del alcanzable | **23%** (de 20% en la sierra indígena a 24% en la zona alta central y la tierra baja) |

- **GAEZ no explica el rendimiento observado.** Spearman de la aptitud contra el rendimiento: −0.01. Del alcanzable contra el rendimiento: −0.18. Lo que separa a los municipios es el manejo y la historia (roya), no la aptitud agroclimática gruesa.
- **El "% del alcanzable" sí coincide con nuestra brecha** (Spearman −0.69 contra la brecha por hectárea): los municipios lejos de su potencial son los mismos que quedan lejos del p75 de su tipología. GAEZ respalda la meta G13 desde otra fuente.
- **Óptimo de temperatura:** la aptitud GAEZ tiene su máximo en 20.9 °C de temperatura media, dentro del rango de 18 a 21 °C que da la literatura para el arábica. Nuestro óptimo en temperatura media (17.9 °C) no fue significativo. En Tmax media, GAEZ tiene su máximo en 25.8 °C contra nuestro 22.7 °C.
- Leído junto con lo nuestro: GAEZ califica como más aptas las zonas templadas a cálidas (aptitud sube con la Tmax, Spearman +0.41, y baja con la altitud, −0.30), pero el rendimiento observado no las favorece. Nuestro óptimo de Tmax queda **abajo** del de GAEZ. La diferencia se puede explicar porque GAEZ no ve la roya, que pega más en las zonas cálidas y bajas, ni los extremos de primavera que mide nuestro modelo. Se reporta como contraste, con nivel de evidencia B (fuentes que no coinciden).
- **Futuro según GAEZ:** la aptitud **sube** de 12% a 13% en los 2020s y de 17% a 18% en los 2050s, y el rendimiento alcanzable sube de 14% a 15%. Contradice nuestros escenarios (pérdidas de 10% a 14% con +1 °C).
- **Sensibilidad sin CO₂ (G18):** con las capas sin fertilización por CO₂ GAEZ **sigue subiendo**, aunque menos:

  | Cambio contra 1981-2010 | Con CO₂ | Sin CO₂ |
  |---|---|---|
  | Aptitud, 2020s (RCP 4.5 / 8.5) | +12% / +13% | +10% / +11% |
  | Aptitud, 2050s (RCP 4.5 / 8.5) | +18% / +17% | +13% / +10% |
  | Rendimiento alcanzable, 2020s (RCP 4.5 / 8.5) | +14% / +15% | +10% / +10% |
  | Rendimiento alcanzable, 2050s (RCP 4.5 / 8.5) | sin capa | +12% / +14% |

  El CO₂ explica de 2 a 7 puntos. El resto viene de **cómo GAEZ ve el frío**: en los 30 municipios abajo del óptimo de 22.7 °C la aptitud sin CO₂ sube de 46% a 66%, y en los 69 de arriba (86% de la producción) solo de 1% a 6%. En la tierra baja tecnificada casi no cambia (de 1% a 5%). Es decir, GAEZ coincide con nosotros en que las zonas cálidas no ganan nada con el calentamiento; la diferencia está en que GAEZ premia el calentamiento de las zonas altas, limitadas por frío, y no ve los extremos de primavera ni la roya, que son los que pesan en nuestro modelo.

#### Resultados de los escenarios UNAM

Cambio de la Tmax más alta de marzo a junio contra 1981-2010, ponderado por producción:

| | 2021-2040 | 2041-2060 | 2081-2100 |
|---|---|---|---|
| RCP 4.5 | +0.9 °C | +1.4 °C | +1.7 °C |
| RCP 8.5 | +1.2 °C | +2.0 °C | +4.3 °C |

**Fechas del +1 °C y el +2 °C sobre la base 2019-2025:**

| Trayectoria | +1 °C | +2 °C |
|---|---|---|
| RCP 8.5 (UNAM) | 2049 | 2066 |
| RCP 4.5 (UNAM) | 2081 (2060-2067 con las otras medidas de temperatura) | No llega antes de 2090 |
| Tendencia observada 2003-2025 (+0.10 °C/año) | 2032 | 2041 |

**Pérdida esperada por año en cada horizonte** (con las elasticidades de los escenarios A y B, base 1,918.5 millones):

| Año | RCP 4.5 | RCP 8.5 |
|---|---|---|
| 2030 | 40 a 59 millones (2% a 3%) | 53 a 79 millones (3% a 4%) |
| 2040 | 91 a 136 millones (5% a 7%) | 127 a 188 millones (7% a 10%) |
| 2050 | 142 a 209 millones (7% a 11%) | 200 a 292 millones (10% a 15%) |

- Las tres tipologías se calientan casi igual hasta 2041-2060 (diferencias de 0.1 °C o menos; 0.2 °C en 2081-2100 con RCP 8.5), lo que respalda G11 (pendientes comunes).
- **Hallazgo importante:** lo observado ya va adelantado. En 2019-2025 la Tmax más alta de primavera está 1.7 °C sobre 1981-2010. Los escenarios esperaban de 0.7 a 0.9 °C para estos años, y RCP 4.5 no llega a 1.7 °C sino hasta 2081-2100. O la variabilidad reciente (2024 fue extremo) infla lo observado, o los modelos regionales se quedan cortos en los extremos de primavera de la zona. Por eso se presentan las dos fechas: la de los escenarios (de 2049 en adelante) y la de la tendencia (alrededor de 2032).
- Medidas alternativas (Tmax media de primavera, Tmax extrema y Tmax anual) dan fechas parecidas con RCP 8.5 (2044 a 2048) y adelantan el RCP 4.5 a 2060-2067.

**Archivos:** `g15_gaez_municipio.csv`, `g15_gaez_resumen.csv`, `g15_unam_calentamiento_municipio.csv`, `g15_unam_fechas_perdidas.csv`, `g15_resumen.json`, `figuras/fig_17_gaez_aptitud_rendimiento.png` y `figuras/fig_18_calendario_calentamiento.png`.

### 13.2 Clima diario de ERA5-Land (sesión 9)

Scripts `11_clima_diario.py` (indicadores) y `11b_clima_diario_modelos.R` (modelos).

**Fuente.** ERA5-Land por hora (temperatura a 2 m, 0.1° ≈ 11 km), enero de 2003 a diciembre de 2025: 277 archivos, 636 MB. Se usó el producto por hora porque los pedidos del diario llevaban más de 3 horas detenidos en la fila de Copernicus. La Tmax y la Tmin de cada día se calcularon con el día local (UTC−6).

**Cómo se calculó.** Cada indicador se calcula en cada celda y después se promedia en el municipio con las hectáreas de café de MapSPAM 2020. Son días con Tmax arriba de 28 a 34 °C, grados-día de calor (arriba de 30 °C) y grados-día de crecimiento (base 10 °C), en tres ventanas: año completo, floración (marzo a mayo) y primavera (21 de marzo a 20 de junio). Salen 2,277 municipio-año sin faltantes; los modelos usan los mismos 2,217 de la etapa 4.

#### Contraste con TerraClimate

Las dos fuentes coinciden bien en lo que miden igual:

| Variable (mismo cálculo en las dos) | Diferencia media (ERA5-Land − TerraClimate) | r en niveles | r dentro de municipio y año |
|---|---|---|---|
| Tmax media anual | −0.6 °C | 0.94 | 0.66 |
| Tmin media anual | −0.1 °C | 0.95 | 0.72 |
| Tmax del mes más caluroso de primavera | −0.3 °C | 0.95 | 0.84 |
| Tmin del mes más frío de primavera | −0.1 °C | 0.94 | 0.91 |

La última columna es la variación que usa el modelo. El día más caluroso de la primavera es otra medida: está 4.9 °C arriba del mes más caluroso y se le parece poco dentro de municipio y año (r = 0.35).

#### Umbrales: ninguno se adopta

Se probaron 27 variables diarias (9 indicadores por 3 ventanas), cada una en lugar de la Tmax máxima de primavera de TerraClimate y además de ella: 54 modelos. La regla pide ΔAIC ≤ −4, p < 0.05 y umbral fuera del borde de la rejilla.

- **Ninguno cumple la regla.**
- En lugar de la variable de TerraClimate, todas empeoran el AIC (de +12.4 a +16.8).
- Sumadas a ella, la mejor es días arriba de 34 °C en floración (ΔAIC = −4.1), pero no es significativa (p = 0.18), está en el borde de la rejilla y tiene signo positivo, que no tiene sentido agronómico.
- **Días arriba de 30 °C en la floración:** −1.3% de rendimiento por cada 10 días más (p = 0.60). En la primavera: −2.4% (p = 0.20). El signo es el esperado, pero no se distingue de cero.
- Solo 1 de los 54 coeficientes tiene p < 0.05 (días arriba de 28 °C en primavera, p = 0.04). Por puro azar se esperarían unos 3.
- Los grados-día tampoco explican el rendimiento (p de 0.24 a 0.98).

#### El efecto de la Tmax de primavera no se confirma con la otra fuente

El −8.6% por °C es el coeficiente que mueve los escenarios con el modelo final, así que se repitió el modelo con ERA5-Land. Se reportan todas las versiones:

| Versión del modelo | Efecto por +1 °C | IC 95% | p |
|---|---|---|---|
| **Base: TerraClimate, mes más caluroso** | **−8.6%** | −14.0 a −2.9 | 0.006 |
| ERA5-Land, mes más caluroso (solo se cambia esa variable) | −3.4% | −10.8 a +4.6 | 0.37 |
| ERA5-Land, mes más caluroso (todas las temperaturas) | −3.4% | −10.0 a +3.6 | 0.31 |
| TerraClimate, media de primavera | −0.5% | −8.7 a +8.4 | 0.90 |
| ERA5-Land, media de primavera (solo esa variable) | +3.6% | −4.0 a +11.8 | 0.35 |
| ERA5-Land, media de primavera (todas las temperaturas) | +8.7% | −2.4 a +21.0 | 0.12 |
| ERA5-Land, día más caluroso (solo esa variable) | +0.2% | −5.4 a +6.1 | 0.95 |
| ERA5-Land, día más caluroso (todas las temperaturas) | +0.8% | −4.5 a +6.4 | 0.75 |

(El IC del modelo base difiere un poco del de la sección 7 porque aquí se usa la distribución t con los grados de libertad de Driscoll-Kraay.)

- Con el mismo cálculo, ERA5-Land da **el mismo signo pero 40% del tamaño**, y no es significativo. Su intervalo incluye tanto el −8.6% como el cero: no contradice a TerraClimate, pero tampoco lo confirma.
- Con la media de primavera el efecto desaparece, incluso con TerraClimate. El resultado depende de medir el calor con el mes más caluroso.
- Posibles razones, que estos datos no permiten separar: ERA5-Land es más grueso (11 km contra 4 km) y en la sierra mezcla altitudes, lo que tiende a encoger el coeficiente; o el efecto de TerraClimate está en parte inflado.
- **Consecuencia:** el −8.6% es evidencia de una sola fuente y una sola definición. Las pérdidas de la sección 9 que salen del modelo final heredan esa incertidumbre, que su intervalo no incluye. La sección 9.7 las repite con ERA5-Land (G20).

#### Óptimo de temperatura

| Enfoque | Variable | ERA5-Land | TerraClimate |
|---|---|---|---|
| Entre municipios | **Tmax media anual** | **22.4 °C** (IC de 13.7 a 24.5; p = 0.017; 94% de las remuestras con máximo) | 22.7 °C (19.1 a 23.9; p = 0.002) |
| Entre municipios | Temperatura media anual | 17.1 °C (IC de −4.1 a 21.0; p = 0.25) | 17.9 °C (p = 0.15) |
| Entre municipios | Temperatura media de floración | 18.1 °C (IC de −10.3 a 21.7; p = 0.15) | no se calculó |
| Entre municipios | Tmin media anual | no hay | no hay |
| Dentro del municipio | 5 variables de temperatura y grados-día | no hay (la curva no tiene máximo; p de 0.08 a 0.69) | no hay |

- **El óptimo de Tmax media cerca de 22.5 °C se confirma con la segunda fuente**, aunque con un intervalo más ancho hacia abajo. 71% de los municipios están arriba del óptimo (69 de 99 con TerraClimate).
- **El dato diario no resuelve el óptimo dentro del municipio.** El límite no era la resolución mensual, sino que el rendimiento municipal anual responde poco a la variación del clima de un año a otro.

**Archivos:** `g15_clima_diario_resumen.json`, `g15_diario_contraste_tc.csv`, `g15_diario_umbrales.csv`, `g15_diario_replica_tmax.csv`, `g15_diario_optimos.csv`, `g15_diario_resumen.json` y `figuras/fig_19_clima_diario.png`.

---

## 14. Limitaciones

1. **Pocas variaciones de temperatura dentro del municipio.** Los efectos se identifican con años más cálidos o más frescos que el promedio, no con un calentamiento sostenido. Los escenarios suponen que un año 1 °C más cálido se parece a un clima 1 °C más cálido (sin adaptación de los productores), por eso se presentan como rango y como cota.
2. **R² dentro bajo (2.2%)** y RESET falla: hay no linealidad que los umbrales no capturaron.
3. **Tipologías con silueta baja (0.24):** son gradientes. Las tipologías 2 y 3 dependen de los atípicos multivariados.
4. **Discriminante sin normalidad ni covarianzas iguales:** la exactitud se valida por remuestreo, no por las pruebas paramétricas.
5. **Logística con 32 eventos en la prueba** y mala calibración después de 2019.
6. **CA2022 en las cabeceras urbanas del DDR Fortín:** sus porcentajes pueden no representar a los productores del municipio (afecta a los factores y a las tipologías).
7. **Precio medio rural** como valor de la pérdida: no incluye el valor agregado de la cadena (beneficio, tostado), así que la pérdida para la economía del estado es mayor.
8. **GAEZ es grueso (~9 km) y no ve la roya ni los extremos diarios.** Sirve de contraste, no como insumo de los modelos. El factor de cereza a café verde (0.235) es un supuesto.
9. **Los escenarios UNAM son promedios de un ensamble a escala mensual.** Las fechas del +1 °C y el +2 °C salen de interpolar linealmente entre centros de horizontes de 20 años.
10. **El efecto de la Tmax de primavera depende de la fuente y de la definición.** Con TerraClimate es −8.6% por °C; con el mismo cálculo en ERA5-Land es −3.4% y no es significativo (sección 13.2). En los escenarios, la pérdida del modelo A con +1 °C baja de 14.4% a 7.5% (sección 9.7).
11. **ERA5-Land (~11 km) suaviza la sierra:** un municipio cafetalero tiene una mediana de 4 celdas, así que los días arriba de un umbral son aproximados donde la altitud cambia rápido.

---

## 15. Pendientes para la Fase 5

1. Costear las líneas de acción de la sección 7 del PRD (renovación, sombra, asistencia técnica, alerta temprana con seguro, comercialización y focalización) con costos por hectárea con fuente, y calcular el beneficio/costo con los techos de esta etapa.
2. Confirmar la fuente vigente de la tasa social de descuento de la SHCP.
3. Opcional: `scripts/04_modelos/00_ejecutar_fase4.py` para correr la fase completa.
4. Para la Fase 6: etiquetas legibles en las figuras de la Fase 4 (fig_06 y otras usan nombres crudos de variables) y las correcciones de fig_03 y fig_04 de la Fase 2 (D7).

---

## 16. Decisiones

### 16.1 Tomadas en la sesión 6 (2026-12-05)

| # | Decisión |
|---|---|
| G1 | Bloque social con k = 2 factores (el paralelo de componentes daba 1) |
| G2 | Nombres de los 8 factores y de las 3 tipologías (secciones 4 y 5) |
| G3 | k = 3 tipologías |
| G4 | LDA como modelo principal sobre QDA, aunque falla la M de Box: el QDA clasifica peor con grupos de 22 |
| G5 | Modelo final sin umbrales, con la regla de cuatro condiciones (se descartó la de solo AIC) |
| G6 | Escenarios de temperatura como rango con el modelo final (extremos de primavera) y M6 (todas las temperaturas); se descartó usar un solo modelo |
| G7 | Alerta temprana: reportar L2 (con clima) y L3 (solo dinámica) y compararlos, en lugar de escoger uno |

Decisiones de método que también se documentan: k de factores por mayoría de criterios; clustering sin las respuestas; exactitud del LDA con validación cruzada anidada; la tipología entra a la regresión como interacción porque los efectos de municipio la absorben; anomalías de la logística calculadas solo con los años de entrenamiento.

### 16.2 Necesitan tu aprobación (etapa 6)

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| G8 | Periodo base de producción y precio | a) 2019-2025; b) toda la serie 2003-2025; c) últimos 3 años | **a**: es el café de hoy, después de la roya, y los 99 municipios tienen los 7 años completos |
| G9 | Tasa de descuento | a) 10% real (tasa social de la SHCP); b) 10% con sensibilidad a 5% | **a**, y agregar 5% en la Fase 5 si alguna medida queda cerca de beneficio/costo = 1 |
| G10 | Forma del techo | a) Pérdida completa desde el año 1 (cota superior); b) pérdida que crece linealmente hasta el escenario | **a**: más simple y conservadora para decidir si una medida vale la pena; se dice que es cota superior |
| G11 | Pendientes del clima por tipología | a) Comunes; b) por tipología (M4) | **a**: los extremos de primavera no difieren entre tipologías (p = 0.47 y 0.65) |
| G12 | Riesgo de mala cosecha con L2 | a) Solo ilustrativo; b) usarlo en el presupuesto | **a**: el clima de L2 no predice fuera de muestra |

### 16.3 Respuesta de Arturo (sesión 7, 2026-12-05)

| # | Decisión |
|---|---|
| G8 | Aprobada: base 2019-2025 |
| G9 | Aprobada: tasa social de descuento de 10% real |
| G10 | Aprobada: techo con la pérdida completa desde el año 1 (cota superior) |
| G11 | Aprobada: pendientes del clima comunes a las tres tipologías |
| G12 | Rehecha: la pérdida por mala cosecha entra al presupuesto como una **segunda línea separada**, que no se suma a la de pérdida crónica (sección 9.6) |

Además pidió las consultas de la sección 10 y, como extra a los modelos, los puntos óptimos de la sección 11.

### 16.4 Nuevas, necesitan tu aprobación

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| G13 | Meta para la brecha de rendimiento | a) Percentil 75 de la tipología; b) percentil 90; c) el mejor municipio de la tipología | **a**: alcanzable con el clima y el contexto de cada grupo; b y c inflan la meta con municipios de pocas hectáreas |
| G14 | Periodo de la probabilidad de mala cosecha en la línea 2 | a) 2006-2025, con 2006-2018 y 2019-2025 como sensibilidad; b) solo 2019-2025 | **a**: 2019-2025 solo tiene 32 eventos y es un periodo excepcionalmente bueno; se reportan los tres |
| G15 | Qué fuentes nuevas incorporar (sección 13) | a) Datos diarios + GAEZ/INIFAP + escenarios UNAM; b) solo datos diarios; c) ninguna, se dejan como recomendación | **a**, en ese orden |

Respuesta de Arturo (sesión 7): **G13 aprobada** (percentil 75 de la tipología). **G14 aprobada** al pedir la proyección para 2027 con los periodos recomendados.

### 16.5 Nuevas, necesitan tu aprobación (sesión 8)

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| G16 | Fecha del +1 °C y el +2 °C en el reporte | a) Rango entre la tendencia observada (2032 y 2041) y los escenarios UNAM (RCP 8.5: 2049 y 2066); b) solo los escenarios UNAM; c) solo la tendencia | **a**: la tendencia es una extrapolación de 23 años y los escenarios ya se quedan cortos frente a lo observado; el rango muestra las dos cosas |
| G17 | Papel de GAEZ | a) Contraste con la literatura (nivel B) y respaldo de la brecha G13; b) insumo de los modelos (por ejemplo, como covariable) | **a**: no explica el rendimiento (ρ = −0.01) y sus escenarios futuros incluyen CO₂ y no ven la roya |
| G18 | Capas de GAEZ sin CO₂ (`sxHr0`, `yxHr0`, ~12 MB más) | a) Bajarlas para separar clima y CO₂; b) no | **a** si GAEZ va a aparecer en el reporte con su escenario futuro; si no, b |

Respuesta de Arturo (sesión 8): **G16, G17 y G18 aprobadas**, como se recomendaron.

### 16.6 Nuevas (sesión 9)

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| G19 | Variables diarias en el modelo de la etapa 4 | a) No adoptar ninguna y reportarlas como prueba de robustez; b) cambiar la Tmax máxima de primavera por días arriba de 30 °C | **a**: ninguna cumple la regla de adopción y b empeora el AIC en 13 |
| G20 | Cómo presentar el −8.6% por °C en los escenarios y el presupuesto | a) Dejarlo como estimación principal y agregar la sensibilidad con ERA5-Land (−3.4%); b) dejarlo como está y decirlo solo en limitaciones; c) usar ERA5-Land como principal | **a**: el techo de inversión depende de ese número y el lector debe ver cuánto baja con la otra fuente. c descarta la fuente con más detalle y mejor AIC en el modelo A |

Respuesta de Arturo (sesión 9): **G19 y G20 aprobadas**, opción a en las dos. El modelo de la etapa 4 se queda sin variables diarias, que se reportan como prueba de robustez (sección 13.2). La sensibilidad de G20 está en la sección 9.7. Se hizo en un script aparte (`11c`) porque `11_clima_diario.py` depende de salidas posteriores a `06_escenarios.R`.

---

## 17. Qué sigue (Fase 5, Resultados e interpretación, cuando la apruebes)

Responder las preguntas P1 a P6 del PRD con los resultados de esta fase y armar el plan de acción con el formato de la sección 7 del PRD: costo con fuente, cobertura, beneficio en toneladas y pesos y relación beneficio/costo a 5 y 10 años por tipología.

---

## 18. Aprobación

- [x] Revisé los resultados de las seis etapas
- [x] Decidí G8 a G12 (sección 16.3)
- [x] Decidí G13 y G14 (sección 16.4)
- [x] Decidí G15 (sección 16.4): incorporar datos diarios, GAEZ y escenarios UNAM (sesión 7; terminada en la sesión 9)
- [x] Decidí G16 a G18 (sección 16.5)
- [x] Decidí G20 (sección 16.6)
- [x] Decidí G19 (sección 16.6)
- [x] Apruebo pasar a la Fase 5 (sesión 9, 2026-12-06)

Comentarios o correcciones:

> 
