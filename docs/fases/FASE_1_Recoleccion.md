# Fase 1. Recolección de los datos

**Proyecto:** Café de Veracruz: productividad, clima y mercado ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 1 de diciembre de 2026
**Estado:** en revisión, esperando tu aprobación para pasar a la Fase 2

---

## 1. Objetivo de la fase

Reunir **todas** las fuentes del PRD (sección 5) en su forma cruda, sin modificarlas, con trazabilidad completa: de dónde vino cada archivo, cuándo se bajó y su huella SHA-256 (PRD, sección 8, reglas 1 y 2). La limpieza, las uniones y la construcción del panel municipio-año son trabajo de la Fase 2.

Decisiones que tomaste antes de empezar:

| Decisión | Elección |
|---|---|
| Alcance de la fase | Todas las fuentes (producción, clima, censos, marginación, mercado) |
| Clima | Las tres opciones: estaciones SMN, malla TerraClimate y repositorio UNAM |
| Descargas | Las hago yo por script; lo que no se pueda, te lo pido con la liga exacta |
| Entorno | Repositorio git, paquetes de Python y R 4.6 instalados |

---

## 2. Qué se descargó

| Bloque | Fuente | Archivos | Periodo | Carpeta en `data/raw/` |
|---|---|---|---|---|
| Producción | SIAP, cierre agrícola municipal | 24 | 2003-2025 | `siap/` |
| Producción (validación) | Observatorio del Café UV | 19 | 2003-2021 (municipal), 1980 en adelante (estatal) | `observatorio_uv/` |
| Clima | SMN, estaciones diarias | 379 | desde el inicio de cada estación hasta nov. 2026 | `clima/smn_diarios/` |
| Clima | TerraClimate, malla mensual | 360 | 1981-2025 | `clima/terraclimate/` |
| Clima | UNAM ICAyCC, normales y escenarios | 132 | normal 1981-2010 y cambio 2021-2040 | `clima/unam_uniatmos/` |
| Estructura | INEGI, Censo Agropecuario 2022 | 5 | 2022 | `inegi_ca2022/` |
| Social | INEGI, Censo 2020 (ITER) | 1 | 2020 | `inegi_censo2020/` |
| Social | CONAPO, marginación municipal | 3 | 2010, 2015, 2020 | `conapo/` |
| Geografía | INEGI, límites municipales | 1 | vigente | `inegi_mg/` |
| Mercado | Banco Mundial, tipo de cambio e inflación (FRED) | 5 | 1960-2026 | `mercado/` |
| Mercado | INEGI (INPC) y Banxico (FIX) por API | 3 | 1969-2026 | `mercado/` |
| Eventos | CENAPRED, impacto de desastres | 1 | 2000-2024 | `eventos/` |
| Eventos | CNPC, declaratorias (descarga manual) | 2 | 2018-2024 | `eventos/cnpc_datosgob/` |
| **Total** | | **935 archivos, 570 MB** | | |

Todo queda en `data/raw/` y cada archivo está registrado en [`data/raw/MANIFIESTO.csv`](../../data/raw/MANIFIESTO.csv) con fuente, URL, fecha de descarga (UTC), tamaño y SHA-256.

### 2.1 Producción (variable dependiente)

- **SIAP, cierre de la producción agrícola municipal, 2003 a 2025.** Un CSV por año con todos los cultivos y estados (se conserva completo; el filtro a café de Veracruz ocurre en la Fase 2) y el diccionario oficial de variables.
  - **El SIAP cambió de dominio.** Las ligas del PRD (`nube.siap.gob.mx`, `infosiap.siap.gob.mx`) ya no existen en DNS. Los datos ahora están en [nube.agricultura.gob.mx/datosAbiertos](https://nube.agricultura.gob.mx/datosAbiertos/Agricola.php).
  - **Último año disponible: 2025**, publicado como cifras definitivas. Esto resuelve el primer pendiente del PRD (sección 14).
- **Observatorio de la Cafeticultura Veracruzana (UV).** Las 5 tablas municipales de café de Veracruz (producción, superficie sembrada, rendimiento, valor y precio medio rural, 2003 a 2021), las 6 tablas estatales de café 1980 en adelante, los precios internacionales de la OIC, beneficios de café, unidades de producción 2007 y 4 fichas técnicas de indicadores (incluido el índice de aridez). Sirven para la validación cruzada que pide el PRD (regla 4).
  - Los archivos viven en un OneDrive de la UV. Se bajan abriendo el visor público y tomando de ahí la liga de descarga.

### 2.2 Clima

- **SMN (CONAGUA), registro diario por estación.** Lluvia, evaporación, temperatura máxima y mínima diarias, con nombre, municipio, situación (operando o suspendida), latitud, longitud y altitud de cada estación. Se recorrieron las claves 30001 a 30999 de Veracruz.
  - El catálogo KMZ de estaciones del SMN devuelve error, así que las coordenadas se toman del encabezado de cada archivo.
- **TerraClimate**, malla mensual de ~4 km, 1981 a 2025, recortada a Veracruz: lluvia, Tmax, Tmin, evapotranspiración de referencia, déficit hídrico, PDSI (sequía), déficit de presión de vapor y humedad del suelo. Cubre los municipios sin estación y sirve para validar las estaciones (PRD 5.2).
- **UNAM, ICAyCC (UNIATMOS)**, ~926 m de resolución, recortado a Veracruz:
  - Normales mensuales 1981-2010 hechas con estaciones del SMN: lluvia, Tmax, Tmin, Tmax extrema y Tmin extrema.
  - Cambio proyectado al horizonte 2021-2040 (RCP 4.5 y 8.5) en lluvia, Tmax y Tmin. **Solo de referencia** para justificar los escenarios simples de la etapa 6 (+1 °C, +2 °C, −10 % de lluvia). El proyecto no proyecta clima propio.
  - El repositorio que cita el atlas de la UNAM (`ri.atmosfera.unam.mx`) no existe en DNS. Los datos se obtuvieron por el servicio WCS del portal actual.

### 2.3 Estructura productiva y contexto social

- **INEGI, Censo Agropecuario 2022, datos abiertos.** 78 tablas a **nivel municipal**, varias con **desglose por cultivo, incluido café**: unidades de producción, superficie y producción, tecnología usada, crédito y seguro, pérdidas por clima, problemas, edad, escolaridad, lengua indígena, mano de obra y acciones ambientales. También el PDF de resultados definitivos de Veracruz.
  - Esto resuelve el segundo pendiente del PRD: **sí hay tabulados de café por municipio**, así que el riesgo "Censo sin desglose por cultivo" de la sección 12 no se materializó.
- **INEGI, Censo de Población y Vivienda 2020 (ITER de Veracruz).** Incluye los renglones de total municipal.
- **CONAPO, índice de marginación municipal 2020**, más 2015 y 2010 como contexto. El dominio `conapo.gob.mx` ya no responde; los archivos están en `conapo.segob.gob.mx`.
- **INEGI, Marco Geoestadístico.** Límites de los 212 municipios de Veracruz en GeoJSON, necesarios para asignar estaciones y celdas de clima a cada municipio.

### 2.4 Mercado

- **Banco Mundial, Pink Sheet mensual** (desde 1960, edición de noviembre de 2026). Trae arábica y robusta en dólares por kilo. Sustituye a los PDF mensuales de la ICO que propone el PRD porque es una sola serie larga y descargable; la serie de la ICO 1990-2022 del Observatorio UV sirve para validarla.
- **Tipo de cambio peso-dólar**, mensual y diario (Reserva Federal, serie H.10, vía FRED).
- **Índice de precios al consumidor de México** (OCDE vía FRED), para deflactar precios y valores en pesos de 2003 a 2025. El PRD no lo pedía, pero sin él no se pueden comparar pesos de años distintos.

### 2.5 Eventos extremos

- **CENAPRED, base histórica de impacto de desastres 2000-2024** (tipo de fenómeno, estado, municipios afectados y daños).
- Las **declaratorias de desastre y emergencia 2018-2025** de datos.gob.mx no se pudieron bajar por script (el servidor responde "Access Denied"). Ver la sección 6.

---

## 3. Cómo se reproduce

```
python -m pip install -r requirements.txt
python scripts/01_recoleccion/00_ejecutar_fase1.py
```

| Script | Qué hace |
|---|---|
| [`_descarga.py`](../../scripts/01_recoleccion/_descarga.py) | Descarga con reintentos, no sobrescribe crudos existentes, rechaza páginas HTML de error y registra cada archivo en el manifiesto con su SHA-256 |
| [`01_siap.py`](../../scripts/01_recoleccion/01_siap.py) | SIAP 2003-2025 y diccionario |
| [`02_observatorio_uv.py`](../../scripts/01_recoleccion/02_observatorio_uv.py) | Tablas y fichas del Observatorio UV |
| [`03_clima_smn.py`](../../scripts/01_recoleccion/03_clima_smn.py) | Estaciones diarias del SMN de Veracruz |
| [`04_clima_terraclimate.py`](../../scripts/01_recoleccion/04_clima_terraclimate.py) | TerraClimate 1981-2025, 8 variables |
| [`05_clima_unam.py`](../../scripts/01_recoleccion/05_clima_unam.py) | Normales y cambios proyectados de la UNAM |
| [`06_socioeconomico.py`](../../scripts/01_recoleccion/06_socioeconomico.py) | Censo Agropecuario 2022, Censo 2020, CONAPO y límites municipales |
| [`07_mercado.py`](../../scripts/01_recoleccion/07_mercado.py) | Banco Mundial, tipo de cambio e inflación |
| [`08_eventos.py`](../../scripts/01_recoleccion/08_eventos.py) | CENAPRED y registro de las declaratorias manuales |
| [`09_mercado_api.py`](../../scripts/01_recoleccion/09_mercado_api.py) | INPC de INEGI y FIX de Banxico por API (tokens en `.env`, ver `.env.example`) |
| [`99_verificar_fase1.py`](../../scripts/01_recoleccion/99_verificar_fase1.py) | Integridad, cobertura y primeros cuadres; escribe `outputs/fase1/` |

---

## 4. Verificación

Todo lo de esta sección sale de [`99_verificar_fase1.py`](../../scripts/01_recoleccion/99_verificar_fase1.py). Las tablas completas están en [`outputs/fase1/`](../../outputs/fase1/) y el resumen en [`resumen_verificacion.json`](../../outputs/fase1/resumen_verificacion.json).

### 4.1 Integridad

**935 de 935 archivos coinciden con su huella SHA-256** del manifiesto, ninguno falta y ninguno es una página HTML de error ([`integridad_manifiesto.csv`](../../outputs/fase1/integridad_manifiesto.csv)).

### 4.2 Producción de café en Veracruz (SIAP)

| Año | Municipios | Superficie cosechada (ha) | Producción (t de cereza) | Rendimiento (t/ha) |
|---|---|---|---|---|
| 2003 | 87 | 142,844 | 343,912 | 2.41 |
| 2010 | 101 | 153,173 | 373,726 | 2.44 |
| 2016 | 99 | 127,259 | 192,341 | 1.51 |
| 2021 | 100 | 126,544 | 229,849 | 1.82 |
| 2025 | 100 | 143,513 | 267,792 | 1.87 |

Serie completa en [`siap_cafe_veracruz_por_anio.csv`](../../outputs/fase1/siap_cafe_veracruz_por_anio.csv). La caída de 2015-2016 coincide con la epidemia de roya, lo que hay que tener en cuenta al definir los años de mala cosecha (etapa 5).

- El cultivo aparece siempre como "Café cereza", ciclo perenne, en toneladas, con modalidades riego y temporal. En 71 combinaciones municipio-año hay dos filas (riego y temporal), que se suman en la Fase 2.
- **Municipios cafetaleros** (cosecha en al menos N años de 2003 a 2025): **99 con el umbral del PRD (10 años)**, 100 con 8 años y 99 con 12. El resultado casi no depende del umbral. En total, 106 municipios reportaron café alguna vez ([`siap_municipios_cafetaleros.csv`](../../outputs/fase1/siap_municipios_cafetaleros.csv)).

### 4.3 Cuadre de totales y validación cruzada (PRD, reglas 3 y 4)

- **SIAP contra Observatorio UV, 2003-2021:** las 1,839 parejas municipio-año que existen en ambas fuentes coinciden dentro del 0.5 %; de hecho son idénticas. Los totales de los 19 años coinciden con diferencia de 0.0 % ([`cuadre_siap_vs_uv.csv`](../../outputs/fase1/cuadre_siap_vs_uv.csv)).
- **Suma municipal del SIAP contra el total estatal de Veracruz** (tabla estatal del Observatorio): diferencia de 0.0 % en todos los años de 2003 a 2021.
- **Ojo:** el Observatorio compila sus tablas desde el SIAP, así que esto confirma que la descarga está completa y bien leída, pero no es una fuente independiente. Una comparación independiente es la del Censo Agropecuario 2022: reporta 299,487 t y 132,357 ha cosechadas para Veracruz, contra 242,805 t y 127,804 ha del SIAP para 2022. La diferencia en producción (23 %) se analiza en la Fase 3.
- Hay diferencias de nombres entre fuentes (por ejemplo, "Puente Nacional" solo aparece así en el SIAP). En la Fase 2 las uniones se hacen por clave municipal, no por nombre.

### 4.4 Cobertura del clima

- **SMN:** 379 estaciones de Veracruz. Solo **77 tienen al menos 70 % de días con lluvia y Tmax** entre 2003 y 2025.
- Al ubicarlas en los polígonos municipales: de los 99 municipios cafetaleros, **68 tienen alguna estación dentro, pero solo 19 tienen una estación con 70 % de datos completos** ([`smn_cobertura_municipios.csv`](../../outputs/fase1/smn_cobertura_municipios.csv)).
- Los municipios que el PRD pidió revisar:

| Municipio | Estaciones dentro | Con 70 % de datos 2003-2025 |
|---|---|---|
| Coatepec | 3 | 2 |
| Huatusco | 3 | 1 |
| Córdoba | 2 | 0 |
| Zongolica | 1 | 0 |
| Atzalan | 2 | 0 |

- **Conclusión:** el riesgo "pocas estaciones en la zona cafetalera" del PRD (sección 12) **sí se materializó**. La malla de TerraClimate pasa de ser opcional a ser la fuente principal del clima por municipio, y las estaciones del SMN quedan para validarla. Esto se reportará como limitación.
- **TerraClimate:** 8 variables completas de 1981 a 2025, malla de 163 × 154 celdas sobre Veracruz. El 47.6 % de las celdas no tiene dato porque son mar o quedan fuera de tierra firme, como era de esperar. Promedios de 2025 razonables: lluvia 91.5 mm/mes, Tmax 24.0 °C, Tmin 15.4 °C.
- **UNAM:** 11 capas, 12 meses cada una, todas completas.

### 4.5 Estructura productiva, social y mercado

- **Censo Agropecuario 2022, café en Veracruz:** 94,141 unidades de producción, 132,357 ha cosechadas y 299,487 t. Hay fila de café para 181 municipios y la suma municipal cuadra exactamente con el total estatal. 89 de los 99 municipios cafetaleros coinciden por nombre; los otros 10 se resuelven con la clave en la Fase 2.
- **CONAPO 2020** y **ITER 2020:** los 212 municipios de Veracruz en ambos.
- **Banco Mundial:** arábica y robusta mensuales de enero de 1960 a octubre de 2026 (último dato: 7.40 y 3.63 USD/kg).
- **Tipo de cambio:** mensual de noviembre de 1993 a noviembre de 2026.
- **Inflación:** la serie de la OCDE en FRED **termina en julio de 2024**; se completó con el INPC de INEGI hasta octubre de 2026 (sección 6.1).
- **CENAPRED:** 780 registros de eventos que mencionan Veracruz, de 2000 a 2024.

---

## 5. Problemas encontrados y cómo se resolvieron

| Problema | Solución |
|---|---|
| Los dominios del SIAP del PRD ya no existen | Se usó el portal nuevo `nube.agricultura.gob.mx` |
| Los CSV del SIAP cambian de encabezado entre años (`Nomcultivo Sin Um`, `Precio` / `Preciomediorural`, `Valor` / `Valorproduccion`) y vienen en Latin-1 | Se documenta aquí; la homologación de nombres es parte de la Fase 2 |
| El Observatorio UV guarda sus tablas en OneDrive | Se baja desde el visor público con la misma sesión anónima |
| El catálogo de estaciones del SMN da error 500 | Se recorrieron todas las claves de Veracruz y se leen las coordenadas del encabezado |
| El servidor del SMN cortó conexiones con 6 descargas simultáneas | Se bajó a 3 y se reintentaron las claves que fallaron |
| El archivo agregado de TerraClimate no responde | Se recorta cada archivo anual por separado |
| PDSI de TerraClimate se publica con otro nombre (mayúsculas) | Se corrigió el nombre en el script |
| **(Corrección, sesión 2)** Los 360 archivos de TerraClimate traían solo diciembre: el servidor devuelve un solo mes si no se le pide `temporal=all`. La verificación original no revisaba el número de meses | Se agregó `temporal=all`, se volvieron a bajar los 360 archivos (12 meses cada uno, diciembre idéntico al anterior) y la verificación ahora exige 12 meses por archivo. Los archivos viejos quedaron en `data/interim/terraclimate_solo_diciembre_fase1/` |
| **(Corrección, sesión 2)** La situación de las estaciones del SMN salía vacía | Los archivos son UTF-8; ya se leen así (126 operando, 253 suspendidas) |
| El repositorio de la UNAM del PRD no existe | Se usó el servicio WCS del portal actual UNIATMOS |
| FRED deja colgadas las peticiones de Python que se presentan como navegador | Se usa un cliente genérico solo para FRED |
| La API de Banxico exige token | Primero se usó la H.10; en la sesión 2 se sacó token y se bajó el FIX (sección 6.1) |
| La API de INEGI usa la fuente `BIE-BISE` y la serie vieja del INPC (628194) ya no se actualiza | Se usa la 910392 |
| INEGI y datos.gob.mx devuelven páginas HTML de error con código 200 | `descargar()` rechaza HTML y la verificación revisa que ningún crudo sea HTML |

---

## 6. Pendientes que necesitan una decisión tuya

1. **Declaratorias de desastre y emergencia 2018-2025 (descarga manual).** El servidor bloquea los scripts. Si las quieres, bájalas desde el navegador y ponlas en `data/raw/eventos/cnpc_datosgob/` sin cambiarles el nombre; `08_eventos.py` las registra solo. Son dos archivos de [datos.gob.mx, Gestión de Riesgos](https://www.datos.gob.mx/dataset/gestion_riesgos):
   - Declaratorias de Desastre (2019 a 2025): `declaratorias_desastre_4to_trim_2025.csv`
   - Declaratorias de Emergencia (2018 a 2025): `declaratorias_emergencia_4to_trim_2025.csv`

   Sin ellas, la base de CENAPRED cubre 2000-2024, así que solo faltaría 2025.
2. **Inflación de agosto de 2024 a 2025.** La serie de FRED se corta en julio de 2024. Opciones: bajar el INPC de INEGI a mano (sin token desde su sitio) o sacar un token gratuito de la API de INEGI. Tú decides; el token lo guardarías tú en una variable de entorno.
3. **Tipo de cambio FIX de Banxico.** Hoy se usa la serie H.10 de la Reserva Federal, que es casi igual. Si prefieres el FIX oficial para un reporte dirigido a gobierno, necesitas sacar un token gratuito en Banxico.
4. **Clima:** confirmar que TerraClimate sea la fuente principal y el SMN la validación (sección 4.4).
5. **Detalle conocido para la Fase 2:** la columna de situación de las estaciones (operando o suspendida) no se leyó bien por la codificación del encabezado del SMN; no afecta la completitud, que se calcula con los datos diarios.

### 6.1 Decisiones tomadas (sesión 2, 2026-12-01)

1. **Declaratorias: resuelto.** Arturo bajó los dos archivos y quedaron registrados en el manifiesto. Contenido real: desastre 122 filas, años 2019-2024 (solo 1 en 2024), 19 de Veracruz; emergencia 194 filas, años 2018-2023, 20 de Veracruz. A pesar del nombre "4to_trim_2025" **no traen eventos de 2025**, así que 2025 queda sin declaratorias en ambas fuentes. La de emergencia tiene al menos una fila desalineada (un nombre de municipio en la columna del año) y 3 años "sin dato": se limpia en Fase 2.
2. **INPC: resuelto con la API de INEGI.** Serie 910392 (índice general, base 2Q jul 2018 = 100), de enero de 1969 a **octubre de 2026**. Es la continuación de la 628194, que INEGI dejó de actualizar en julio de 2024 (mismos valores). Su inflación anual coincide con la de FRED en los 655 meses comunes (diferencia máxima 0.0 puntos).
3. **FIX: resuelto con la API de Banxico.** SF43718 (diario, 12-nov-1991 a 1-dic-2026, 8,810 días) y SF17908 (promedio mensual, ene-1991 a nov-2026). Contra la H.10 de FRED difiere 0.08 % en promedio (máximo 2.3 %) en 397 meses comunes. El FIX pasa a ser la serie principal y H.10 queda de respaldo.
4. **Clima: TerraClimate es la fuente principal** y el SMN la validación (aprobado por Arturo).

---

## 7. Qué sigue (Fase 2, cuando la apruebes)

1. Homologar los encabezados del SIAP y armar el panel de café de Veracruz municipio-año, sumando riego y temporal.
2. Definir los municipios cafetaleros con el umbral de 10 años y probar 8 y 12 (PRD 5.3).
3. Asignar clima a cada municipio: estaciones dentro del municipio o cercanas, promedio de celdas de TerraClimate dentro del polígono, y comparar ambas.
4. Construir las variables climáticas por año (lluvia anual y de floración, Tmax media, días con más de 30 °C, anomalías contra 1991-2020).
5. Unir Censo Agropecuario, Censo 2020 y CONAPO por clave municipal.
6. Análisis exploratorio: distribuciones, faltantes, atípicos y tendencias.

---

## 8. Aprobación

- [x] Revisé las fuentes y estoy de acuerdo con ellas
- [x] Resolví los pendientes de la sección 6
- [x] Apruebo pasar a la Fase 2

Comentarios o correcciones:

> Aprobada por Arturo en el chat, sesión 2 (2026-12-01).
