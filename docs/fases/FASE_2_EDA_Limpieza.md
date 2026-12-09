# Fase 2. Limpieza, uniones y análisis exploratorio

**Proyecto:** Café de Veracruz: productividad, clima y mercado ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 1 al 3 de diciembre de 2026 (sesiones 2 a 5)
**Estado:** aprobada (sesión 5, 2026-12-04)

---

## 1. Objetivo de la fase

Convertir los crudos de la Fase 1 en **un solo panel municipio-año de café de Veracruz, 2003-2025**, limpio, documentado y listo para modelar, y hacer el análisis exploratorio que pide el PRD antes de cualquier modelo: distribuciones, faltantes, atípicos, tendencias y primeras asociaciones.

Reglas que se respetaron en toda la fase (PRD, sección 8):

- Los crudos de `data/raw/` nunca se modifican. Toda corrección vive en `scripts/02_limpieza/` y queda marcada con una columna, no se borra.
- Cada decisión dudosa se te consultó en la [revisión manual](REVISION_MANUAL_FASE_2.md) (A1 a E2) y se aplicó tal como la decidiste.
- Cada columna del panel tiene fuente, unidad, nivel y fórmula en el [diccionario](../../data/processed/diccionario_panel_completo.csv).

---

## 2. Qué se hizo

| Paso | Script | Salida principal | Resultado |
|---|---|---|---|
| 1. Panel de producción | `01_panel_siap.py` | `panel_cafe_municipio_anio.csv`, `municipios_cafetaleros.csv` | 106 municipios × 23 años = 2,438 renglones; 99 cafetaleros |
| 2. Clima por municipio | `02_clima_municipal.py` | `clima_tc_municipio_mes.csv`, `smn_estacion_mes.csv` | TerraClimate 1981-2025 sin faltantes; SMN validado en 76 estaciones |
| 3. Variables de clima | `03_variables_clima.py` | `clima_municipio_anio.csv` | 4,770 renglones × 55 columnas, 3 ventanas de floración |
| 3b. Altitud cafetalera | `03b_altitud_cafe.py` | `altitud_municipio.csv` | Altitud ponderada por el área de café en la franja 300-1,800 m |
| 4. Uniones | `04_uniones.py` | `panel_completo_municipio_anio.csv` | **2,438 renglones × 343 columnas** |
| 5. Revisión manual | (tú) | [REVISION_MANUAL_FASE_2.md](REVISION_MANUAL_FASE_2.md) | 16 puntos resueltos y aplicados en los pasos 1 a 4 |
| 6. EDA | `05_eda.py` | `outputs/fase2/eda/` | 10 figuras, 15 tablas y `eda_resumen.json` |

Los scripts están en `scripts/02_limpieza/` y los procesados en `data/processed/`.

### 2.1 Panel de producción (SIAP)

- Se filtró el café cereza de Veracruz en los 23 cierres agrícolas, se homologaron los encabezados (cambian entre años) y se sumaron riego y temporal: 2,336 filas del SIAP, de las cuales solo 71 municipio-año tienen riego.
- El panel es **balanceado**: todos los municipios que alguna vez reportaron café, en todos los años. 173 renglones no tienen reporte del SIAP y se quedan vacíos (no se rellenan con cero).
- **Municipio cafetalero:** produjo café en al menos 10 de los 23 años (PRD 5.3). Son **99 municipios, que hacen el 99.87% de la producción estatal**. Sensibilidad: con 8 años entra San Andrés Tuxtla (100); con 12 no sale ninguno (99). El umbral no mueve el universo.
- Marcas de la revisión: `atipico_revision` (Catemaco 2006-2008, A3), `siap_sin_cosecha_nulo` (26 renglones con sembrada pero sin cosecha ni siniestro, pasan a vacío, A4) y `obs_cero_dudoso` (Acatlán y Altotonga 2009, A5).

### 2.2 Clima por municipio

- **TerraClimate (fuente principal):** promedio de las celdas de ~4 km dentro de cada polígono municipal; 31 celdas por municipio en promedio (mínimo 4). 540 meses, 1981-2025, **0 faltantes** en las 8 variables.
- **SMN (validación):** 379 estaciones (126 operando). Control de calidad diario sobre 4.2 millones de días: 17 valores fuera de rango anulados y 0 días con Tmax < Tmin. Un mes es válido si le faltan 3 días o menos.
- Extremos revisados contra ERA5 y Daymet (B1): se conservan y se marcan con `smn_extremo_dudoso`. Naranjos (30340) quedó fuera de la validación por un salto de instrumento (B2).

### 2.3 Variables de clima por año

- Por municipio y año: lluvia, Tmax, Tmin, déficit hídrico, PDSI, VPD y humedad del suelo, anuales y en **tres ventanas de floración**: primavera del calendario (21-mar a 20-jun), marzo-mayo y febrero-mayo.
- Del SMN salen las variables de extremos (`smn_tmax_abs_*`, `smn_tmin_abs_*`) y los días con más de 30 °C, marcados como experimentales (`exp_smn_*`) porque solo 43 cafetaleros tienen estación útil algún año.
- **Clima del año anterior (E1):** las mismas variables con prefijo `ant_` (51 columnas), porque el café de un año depende de la floración y el llenado del año previo.

### 2.4 Altitud cafetalera (D3)

- Elevación: Copernicus DEM GLO-90. Ubicación del café: MapSPAM 2020 v2r2 (arábica + robusta).
- Altitud media, p10, mediana y p90 **ponderadas por el área de café y restringidas a la franja de 300 a 1,800 m** (tu decisión: sin franja la altitud caía en zonas sin café, como Xico a 2,192 m).
- En los cafetaleros va de 310 a 1,768 m y correlaciona 0.92 con la altitud del ITER. Quedan vacíos 4 cafetaleros sin café de MapSPAM en la franja: Oluta, San Juan Evangelista, Sayula de Alemán y Los Reyes.

### 2.5 Uniones

Todo se une por la clave INEGI de 5 dígitos (`cvegeo`), sin normalizar nombres salvo en eventos.

| Bloque | Fuente | Nivel | Columnas |
|---|---|---|---|
| Producción | SIAP | municipio-año | 21 |
| Clima y clima anterior | TerraClimate, SMN | municipio-año | 51 + 51 |
| Estructura productiva | Censo Agropecuario 2022 | municipio | 86 |
| Social | ITER 2020 y CONAPO 2010, 2015 y 2020 | municipio | 75 |
| Geografía | DEM, MapSPAM, ITER | municipio | 10 |
| Mercado | Banco Mundial, Banxico FIX, INEGI INPC | año (ciclo cafetalero) | 16 |
| Eventos | Sistema de Consulta de Declaratorias, CENAPRED, CNPC, DOF | municipio-año | 28 |

- **Mercado (E2):** precios por ciclo cafetalero, de octubre de t−1 a septiembre de t, en pesos de 2025 (`mer_*`). El año calendario queda como alternativa (`mer_cal_*`).
- **Declaratorias (C1 y C2):** la fuente principal es el Sistema de Consulta de Declaratorias de CENAPRED, 5,631 renglones municipio-declaratoria de 2000 a 2024 con clave INEGI. Columnas `decl_*` por tipo (desastre, emergencia, contingencia) y por fenómeno (lluvia, ciclón, frío, sequía, calor, otro), más `decl_ciclon_desastre`, `decl_ciclon_emergencia` y `decl_ciclon`. CNPC (`dec_*`) se queda solo para 2025 y como contraste.
- **Eventos de CENAPRED (impacto):** 426 eventos naturales de Veracruz asignados a 2,229 municipio-evento con alias y reglas de contexto (C3, C4, C5).

---

## 3. Cómo se reproduce

Desde la raíz del proyecto, con `PYTHONIOENCODING=utf-8` en Windows:

```powershell
$env:PYTHONIOENCODING = "utf-8"
python scripts/02_limpieza/01_panel_siap.py
python scripts/02_limpieza/02_clima_municipal.py
python scripts/02_limpieza/03_variables_clima.py
python scripts/02_limpieza/03b_altitud_cafe.py
python scripts/02_limpieza/04_uniones.py
python scripts/02_limpieza/05_eda.py
```

Solo necesita los crudos de la Fase 1 (`python scripts/01_recoleccion/00_ejecutar_fase1.py`). MapSPAM es la única descarga manual: Dataverse pide un guestbook (la liga y el nombre de los archivos están en el manifiesto).

---

## 4. Verificación

### 4.1 Calidad de las filas del SIAP

Sobre las 2,336 filas de café de Veracruz: 0 faltantes numéricos, 0 casos con cosechada > sembrada, 0 con cosechada + siniestrada > sembrada, 0 producción sin cosecha (o al revés), y el rendimiento y el precio reportados cuadran con producción/cosechada y valor/producción al 1% en todas. Las sumas de las filas y del panel son iguales.

### 4.2 Cuadre contra OBSERVACAFE (PRD, reglas 3 y 4)

La suma municipal del SIAP contra el total estatal del Observatorio de la Cafeticultura Veracruzana (UV), 2003-2021: **diferencia máxima 0.0%** en los 19 años ([tab_01](../../outputs/fase2/eda/tab_01_cuadre_totales.csv)). La regla pedía menos de 0.5%.

### 4.3 Clima: TerraClimate contra estaciones

Medianas por estación, meses comunes 1981-2025 ([clima_validacion_estaciones.csv](../../outputs/fase2/clima_validacion_estaciones.csv)):

| Variable | Estaciones | r | Sesgo TC − SMN | Error absoluto medio |
|---|---|---|---|---|
| Lluvia | 76 | 0.82 | +12 mm | 49 mm |
| Tmax | 76 | 0.93 | −1.3 °C | 1.6 °C |
| Tmin | 76 | 0.96 | +1.6 °C | 1.7 °C |

En las 29 estaciones de municipios cafetaleros las cifras son casi iguales. TerraClimate sigue bien el año a año; el sesgo de temperatura (más templado que la estación) es el esperado por la escala de 4 km y no afecta modelos con efectos de municipio.

### 4.4 Declaratorias contra el DOF y CNPC

- Contra tu captura del DOF (11 declaratorias de ciclones): en las 7 combinaciones evento-tipo, todos los municipios del DOF están en el Sistema de Consulta, salvo 4 de la declaratoria de desastre de Dean 2007, que se agregan desde el DOF.
- Contra CNPC: coincide en 99.9% de los municipio-año con desastre (2019-2024). En emergencia, el Sistema de Consulta trae 100 casos más, 90 de 2018, año que CNPC no tiene completo.

### 4.5 Altitud

La elevación media del municipio con el DEM correlaciona 0.987 con la mediana del ITER, y la altitud cafetalera 0.92. MapSPAM, en cambio, ubica mal el café de Veracruz: solo 47% de su área cae en los 99 cafetaleros y su superficie por municipio correlaciona 0.56 con la del SIAP. Por eso se usa solo para ponderar la altitud dentro de cada municipio, y `geo_cafe_mapspam_ha` queda como experimental.

---

## 5. Problemas encontrados y cómo se resolvieron

| Problema | Solución |
|---|---|
| Los encabezados del SIAP cambian entre años (mayúsculas, acentos, nombres) | Tabla de equivalencias en `01_panel_siap.py` |
| 26 filas con superficie sembrada pero sin cosecha ni siniestro | Vacío + marca `siap_sin_cosecha_nulo` (A4) |
| 42 huecos del SIAP en 20 cafetaleros (14 de ellos en 2003) | Se quedan vacíos para imputar en la Fase 3 (A5) |
| La situación de las estaciones del SMN no se leía (codificación) | Lectura con la codificación correcta: 126 operando, 253 suspendidas |
| Tres extremos de un día del SMN (−7 °C, −4 °C y 48 °C) | Contraste con ERA5 y Daymet; se conservan con `smn_extremo_dudoso` (B1) |
| CENAPRED no trae municipios de los huracanes grandes (Stan, Dean, Karl, Barry, Fernand) | Sistema de Consulta de Declaratorias, 2000-2024 por municipio (C1, C2) |
| Las páginas de declaratorias de datos.gob.mx no funcionan | Descarga por la app del Atlas Nacional de Riesgos con sesión y POST (`08_eventos.py`) |
| Nombres de municipios mal escritos en CENAPRED | Alias y reglas de contexto según el año y los municipios vecinos (C3, C4) |
| La altitud del ITER es la de las localidades, no la de los cafetales | DEM + MapSPAM en la franja 300-1,800 m (D3) |
| MapSPAM no se baja por script (guestbook y 403) | Descarga manual de Arturo, registrada en el manifiesto |
| En `tab_10b` el intervalo de confianza salía como texto de numpy | Columnas `ic95_inf` e `ic95_sup` (sesión 5) |

---

## 6. Decisiones de la revisión manual

Todas están documentadas con su evidencia en [REVISION_MANUAL_FASE_2.md](REVISION_MANUAL_FASE_2.md).

| # | Tema | Decisión |
|---|---|---|
| A1 | Unidad del café en el CA2022 | Cereza |
| A2 | CA2022 vs SIAP (zona Córdoba) | El SIAP manda en producción; el CA2022 solo como estructura productiva |
| A3 | Catemaco 2003-2012 | Se conserva; `atipico_revision = 1` en 2006-2008 |
| A4 | 26 filas sin cosecha | Faltantes, no ceros |
| A5 | 42 huecos del SIAP | Vacíos para imputar en la Fase 3; 2 ceros dudosos marcados |
| B1 | Extremos diarios del SMN | Se conservan y se marcan; San Juanillo 48 °C dudoso |
| B2 | Naranjos y Tamos | Fuera de la validación |
| C1-C2 | Ciclones y declaratorias 2003-2018 | Sistema de Consulta de Declaratorias + 4 municipios del DOF (Dean 2007) |
| C3-C4 | Nombres no reconocidos y alias | Alias aplicados y aprobados; 3 registros fuera por ambiguos |
| C5 | "Temperatura extrema" | Grupo `calor`; la fila 4403 pasa a `frio` |
| D1 | Base de los % del CA2022 | Cada % está sobre su subgrupo (bases anidadas) |
| D2 | CONAPO DP2 | Comparable entre 2010, 2015 y 2020 |
| D3 | Altitud | DEM GLO-90 + MapSPAM, franja 300-1,800 m |
| E1 | Clima del mismo año o del anterior | Ambos; se comparan en la Fase 3 |
| E2 | Mercado por año calendario o ciclo | Ciclo cafetalero como principal |

---

## 7. Hallazgos del análisis exploratorio

Universo: 99 municipios cafetaleros × 23 años = 2,277 municipio-año, 2,217 con rendimiento. Todas las cifras salen de [`eda_resumen.json`](../../outputs/fase2/eda/eda_resumen.json) y de las tablas `tab_*.csv` de la misma carpeta; los descriptivos básicos están en [tab_00](../../outputs/fase2/eda/tab_00_descriptivos.csv).

### 7.1 La producción cayó con la roya y no se recuperó

![Series estatales](../../outputs/fase2/eda/fig_01_series_estatales.png)

- Producción: 343,912 t en 2003, máximo de 396,692 t en 2004, mínimo de **192,341 t en 2016** y 267,792 t en 2025 (−22% en el periodo). La caída de 2014 a 2016 fue de 46%, la época de la roya.
- La superficie cosechada casi no cambió (142,844 ha en 2003 y 143,513 ha en 2025): **la caída es de rendimiento, no de superficie**.
- Rendimiento estatal (toneladas de café cereza entre hectáreas cosechadas): de 2.41 a 1.87 t/ha, con mínimo de 1.51 en 2016. Tendencia lineal de **−0.029 t/ha por año** (IC 95% −0.049 a −0.010; p = 0.005).
- Precio medio rural real: de 3,549 a 7,972 pesos de 2025 por tonelada de cereza.

Tabla: [tab_02](../../outputs/fase2/eda/tab_02_series_estatales.csv).

### 7.2 El rendimiento: forma de la distribución y atípicos

![Distribución del rendimiento](../../outputs/fase2/eda/fig_02_distribucion_rendimiento.png)

- Media 2.05 t/ha, mediana 1.95, rango de 0.24 a 6.0.
- Asimetría de 0.72 (cola a la derecha); en logaritmo pasa a −0.95 (cola a la izquierda, por los años de desplome). **Ninguna de las dos escalas es normal**; la decisión se toma con los residuales del modelo (Fases 3 y 4), no con la variable sola.
- **166 atípicos dentro del municipio** (z robusto con mediana y MAD de cada municipio, |z| > 3.5): 106 bajos y 60 altos. Los más extremos son desplomes reales de un año (Naolinco 2015, 0.24 t/ha; Miahuatlán 2015). Lista completa en [tab_03](../../outputs/fase2/eda/tab_03_atipicos_rendimiento.csv).

### 7.3 Dónde está el café y dónde rinde

![Tamaño contra rendimiento](../../outputs/fase2/eda/fig_03_tamano_vs_rendimiento.png)

![Mapas de producción y rendimiento](../../outputs/fase2/eda/fig_04_mapas_produccion_rendimiento.png)

- **Concentración:** los 10 municipios más grandes hacen el 47.5% de la producción. Los cinco primeros: Tezonapa, Atzalan, Coatepec, Huatusco e Ixhuatlán del Café.
- **Producir mucho no es producir bien:** Spearman entre tamaño y rendimiento de solo +0.23. Los de mayor rendimiento medio son municipios chicos (Catemaco, Ixhuatlancillo, Mariano Escobedo, Huiloapan, Atzacan); los de menor, el sur (Acayucan, Oluta, San Juan Evangelista, Sayula) y Apazapan.
- **La altitud sola no ordena el rendimiento:** Spearman −0.08 entre altitud cafetalera y rendimiento medio. Puede haber una relación no lineal o con interacción (posiblemente la altitud pesa más en la calidad que en las toneladas); se prueba en la Fase 4.
- 76 de los 99 municipios tienen tendencia negativa del rendimiento.

Tabla: [tab_04](../../outputs/fase2/eda/tab_04_ranking_municipal.csv).

### 7.4 Faltantes

![Faltantes](../../outputs/fase2/eda/fig_05_faltantes.png)

| Bloque | Faltante medio en cafetaleros |
|---|---|
| Mercado, social | 0.0% |
| Estructura productiva | 0.07% |
| Producción | 1.39% |
| Geografía | 1.72% |
| Eventos | 13.98% |
| Clima anterior | 16.93% |
| Clima | 17.06% |

El faltante de clima y eventos **no es de TerraClimate ni del Sistema de Consulta** (ambos completos): viene de 28 columnas con más de 20% vacío, que son las del SMN (solo hay estación en algunos municipios) y las `dec_*` de CNPC (solo 2018-2025). Lista en [tab_05b](../../outputs/fase2/eda/tab_05b_columnas_mas_20pct_faltante.csv). En producción, los 42 huecos del SIAP se concentran en 2003-2009.

### 7.5 El clima de la zona cafetalera ya cambió

![Tendencias del clima](../../outputs/fase2/eda/fig_06_clima_tendencias.png)

Promedio de los 99 cafetaleros, TerraClimate 1981-2025 ([tab_06](../../outputs/fase2/eda/tab_06_clima_anual_cafetaleros.csv)):

| Variable | Tendencia por década | IC 95% | 1981-2010 | 2011-2025 |
|---|---|---|---|---|
| Tmax media | **+0.33 °C** | 0.25 a 0.41 | 24.1 °C | 24.9 °C |
| Tmin media | **+0.18 °C** | 0.11 a 0.25 | 15.9 °C | 16.4 °C |
| Déficit hídrico | **+21 mm** | 9 a 33 | 136 mm | 171 mm |
| Lluvia anual | −37 mm (no significativa, p = 0.24) | −99 a +25 | 1,890 mm | 1,886 mm |

Llueve lo mismo, pero hace más calor y por eso falta más agua: el déficit hídrico de 2011-2025 es 25% mayor que el de 1981-2010.

### 7.6 El clima del año explica poco del rendimiento año a año

![Clima contra rendimiento](../../outputs/fase2/eda/fig_07_clima_vs_rendimiento.png)

Correlación de cada variable de clima con ln(rendimiento) después de quitar el promedio de cada municipio y de cada año (doble demeaning), para aislar la variación climática propia del municipio-año ([tab_07](../../outputs/fase2/eda/tab_07_clima_vs_rendimiento.csv)):

- De 68 variables, 14 tienen p < 0.01, pero la correlación más alta es de solo **|r| = 0.083** (Tmin de febrero-mayo del año anterior).
- Las más asociadas: Tmin del año anterior y del año (positivas: noches menos frías ayudan) y la lluvia de primavera (negativa).
- Implicación para los modelos (Fase 4): el clima por sí solo no va a explicar mucho del año a año; la roya y el manejo pesan más. Conviene modelar el clima junto con los años de la roya y probar no linealidades (umbrales de calor y de sequía).

### 7.7 Predictores municipales: mucha redundancia

![Correlaciones transversales](../../outputs/fase2/eda/fig_08_correlaciones_transversales.png)

Con el rendimiento medio de cada municipio (99 casos, correlaciones simples, no efectos):

| Variable | Spearman |
|---|---|
| % de unidades que hacen podas (CA2022) | +0.37 |
| Superficie media de café por unidad | +0.35 |
| % con problemas de intermediarios | +0.30 |
| % de productoras mujeres | +0.28 |
| Lluvia anual media | +0.27 |
| Índice de marginación 2020 (DP2) | +0.26 |
| % de pérdida por enfermedad | −0.25 |
| % de población rural | −0.25 |

- El manejo (podas) y la escala de la unidad son lo que más se asocia, y las pérdidas por enfermedad van en contra: es coherente con la roya.
- En el método DP2 de CONAPO un valor más alto del índice indica **menor** marginación, así que el signo es coherente con el de población rural. Se confirma con el grado de marginación en la Fase 3.
- **96 pares de predictores con |Spearman| > 0.9** entre 128 revisados (población total con PEA, unidades que piden crédito con las que lo obtienen, etc.; [tab_08b](../../outputs/fase2/eda/tab_08b_pares_muy_correlacionados.csv)). Se diagnostican en la Fase 3 (VIF, KMO y Bartlett) y se reducen con PCA o análisis de factores (etapa 1 del PRD) antes de cualquier regresión.

### 7.8 Precios: desde 2020 el productor recibe una parte menor del precio internacional

![Precios](../../outputs/fase2/eda/fig_09_precios.png)

- El precio medio rural sigue al arábica internacional: r = 0.65 en niveles y 0.35 en cambios anuales.
- En índice 2003 = 100, en 2025 el arábica está en 402, el robusta en 439 y el precio rural de Veracruz en **225**.
- La razón precio rural (cereza) entre arábica (verde) fue de 0.091 en 2003 y de 0.051 en 2025. No son el mismo producto (se necesitan varios kilos de cereza para un kilo de café verde), así que lo que importa es la tendencia, no el nivel.
- **La razón no bajó de forma continua:** subió y bajó sin tendencia hasta 2019 y cayó después. En equivalente de café verde, el productor recibió 41.8% del precio internacional en 2003-2012, 41.9% en 2013-2019 y 31.4% en 2020-2025 ([Fase 5](FASE_5_Resultados_Interpretacion.md), P6).

> Corregido el 6 de diciembre de 2026 (H7, Fase 5). El título decía "el productor gana una fracción cada vez menor", que solo comparaba 2003 con 2025.

Tabla: [tab_09](../../outputs/fase2/eda/tab_09_precios_reales.csv).

### 7.9 Malas cosechas y ciclones

![Malas cosechas y ciclones](../../outputs/fase2/eda/fig_10_malas_cosechas_ciclones.png)

**Mala cosecha** (PRD): rendimiento al menos 15% debajo del promedio de los 5 años anteriores del mismo municipio (desde 2006, por la ventana).

- Tasa global: **24.9%** de los municipio-año (29.7% con umbral de 10%, 20.6% con 20%).
- Peores años: **2016 (81% de los municipios)**, 2017 (63%), 2015 (58%) y 2006 (49%). Es la huella de la roya.
- Desde 2020 la tasa es casi cero, pero en parte es un artefacto: el promedio móvil de 5 años incluye los años de la roya y baja la vara. En las Fases 3 y 4 conviene probar también una base fija (por ejemplo, 2006-2013).

Mala cosecha según declaratoria por ciclón tropical ([tab_10b](../../outputs/fase2/eda/tab_10b_mala_cosecha_vs_ciclon.csv)):

| Declaratoria por ciclón | Con | Sin |
|---|---|---|
| El mismo año | 24.5% (IC 20.9-28.6; n = 477) | 26.9% (IC 24.6-29.3; n = 1,344) |
| El año anterior | **28.5%** (IC 24.9-32.4; n = 555) | 23.4% (IC 21.3-25.8; n = 1,365) |

El ciclón del mismo año no se nota (posiblemente porque el daño a la planta se refleja en la cosecha siguiente), pero **el del año anterior sube la tasa unos 5 puntos**. Los intervalos casi no se traslapan; es una señal que vale la pena modelar en la regresión logística (etapa 5 del PRD, Fase 4), controlando por el año.

---

## 8. Pendientes para la Fase 3

1. **Imputación** de los 42 huecos del SIAP (20 municipios, sobre todo 2003-2009) o decidir modelar sin ellos.
2. **Clima del mismo año contra el del anterior (E1):** compararlos con el mismo modelo.
3. **Multicolinealidad:** diagnosticar los 96 pares muy correlacionados (VIF, KMO y Bartlett) para preparar el PCA y los factores de la Fase 4.
4. **Atípicos:** decidir qué hacer con los 166 de rendimiento (son desplomes reales; la propuesta es conservarlos y usar métodos robustos o marcarlos).
5. **Columnas del SMN con más de 70% vacío:** dejarlas solo para validación y no usarlas como predictores.
6. **CA2022 contra SIAP en la zona Córdoba (A2):** documentar la diferencia en el reporte.
7. **Base de la mala cosecha:** probar promedio móvil contra base fija.
8. **Detalle de figuras:** en fig_03 se enciman las etiquetas de Atzalan, Huatusco e Ixhuatlán del Café, y fig_04 tiene mucho espacio en blanco abajo. Se corrige antes del reporte final.

### 8.1 Decisiones tomadas (sesión 5, 2026-12-04)

Arturo aprobó las recomendaciones en todos los puntos:

| # | Tema | Decisión |
|---|---|---|
| D1 | 42 huecos del SIAP | Imputar con efectos fijos de municipio y año, marcar cada valor imputado y correr los modelos con y sin imputados |
| D2 | Clima del mismo año contra el anterior | Mismo modelo con cada uno; se elige el de menor AIC |
| D3 | 166 atípicos de rendimiento | Se conservan; errores estándar robustos y contraste con regresión robusta |
| D4 | Columnas del SMN con más de 70% vacío | Solo para validar el clima, no como predictores |
| D5 | Base de la mala cosecha | Promedio móvil de 5 años (PRD) como principal; base fija 2006-2013 como sensibilidad |
| D6 | Crudos en git | Fuera del repositorio; se versionan el MANIFIESTO y los scripts que los vuelven a bajar |
| D7 | Figuras 3 y 4 | Se corrigen antes del reporte final (Fase 6) |

---

## 9. Qué sigue (Fase 3, Supuestos y calidad, cuando la apruebes)

1. Resolver los pendientes 1 a 7 de la sección 8 y dejar el panel de modelado final (variables elegidas, imputadas y marcadas).
2. Escala del rendimiento (nivel o logaritmo) y normalidad multivariada de los predictores que van al PCA.
3. Adecuación para PCA y factores: KMO, Bartlett y VIF sobre los predictores municipales.
4. Atípicos multivariados (Mahalanobis robusta) y su efecto en los métodos de la Fase 4.
5. Documentarlo en `docs/fases/FASE_3_Supuestos_Calidad.md` y pedir tu aprobación.

---

## 10. Aprobación

- [x] Revisé el panel, las decisiones y los hallazgos del EDA
- [x] Estoy de acuerdo con los pendientes de la sección 8
- [x] Apruebo pasar a la Fase 3

Comentarios o correcciones:

> Aprobada por Arturo en el chat, sesión 5 (2026-12-04), con las recomendaciones de la sección 8.1.
