# Revisión manual de datos dudosos · Fase 2

Creado: 2026-12-02 (sesión 3). Se revisa antes del paso 6 (EDA).

**Cómo usarlo:** ve punto por punto, marca la casilla y anota lo que encontraste en **Resultado**. Al terminar me avisas y yo aplico las decisiones en los scripts. Los crudos no se tocan: las correcciones van en `scripts/02_limpieza/`.

Las ligas a archivos son relativas a este documento y se abren desde VS Code o el explorador. Las ligas `https://` son las fuentes originales (las mismas del [MANIFIESTO.csv](../../data/raw/MANIFIESTO.csv)).

## Resumen

| # | Tema | Prioridad | Qué decide |
|---|---|---|---|
| A1 | Unidad del café en el Censo Agropecuario 2022 | **Alta** | Si el CA2022 se puede comparar con el SIAP |
| A2 | CA2022 vs SIAP por municipio (zona Córdoba) | **Alta** | Qué fuente manda en esos municipios |
| A3 | Catemaco 2003-2012 | Media | Si se corrige o se marca como atípico |
| A4 | 26 filas del SIAP con superficie sembrada sin cosecha | Media | Cero o faltante |
| A5 | 42 huecos del SIAP en municipios cafetaleros | Media | Sin café o sin reporte |
| B1 | Extremos diarios del SMN (−7 °C, −4 °C, 48 °C) | Media | Si se anulan |
| B2 | Estaciones dudosas Naranjos y Tamos | Baja | Si se excluyen de la validación |
| C1 | Huracanes y lluvias grandes sin municipios en CENAPRED | **Alta** | Si se completan los municipios |
| C2 | Declaratorias: solo hay 2019-2024 | **Alta** | Si se buscan 2003-2018 en el DOF |
| C3 | Nombres de municipios que no se reconocieron | Baja | Asignar o dejar fuera |
| C4 | Alias que puse yo | Baja | Confirmar |
| C5 | "Temperatura extrema" en CENAPRED | Baja | Reclasificar |
| D1 | Base de los porcentajes del CA2022 | **Alta** | Cómo se interpreta cada % |
| D2 | CONAPO 2010 y 2015 ("DP2") | Media | Si el índice es comparable entre años |
| D3 | Altitud aproximada con el ITER | Baja | Si basta o se necesita un modelo de elevación |
| E1-E2 | Decisiones de modelado pendientes | Fase 3 | No requieren revisión de datos |

---

## A. Producción (variable respuesta)

### A1. ¿El café del CA2022 está en cereza o en pergamino? · Alta

- [x] Revisado

El CA2022 da **299,487 t** de café en Veracruz y el SIAP **242,805 t** en 2022 (23 % más). El SIAP reporta **café cereza**. Supuse que el censo también es cereza, pero ni el tabulado ni su diccionario dicen la unidad del café. Si fuera pergamino (aprox. 1 t pergamino ≈ 5 t cereza), la diferencia real sería enorme y no se podrían comparar.

- **Local:** [ca2022_rdVER.pdf](../../data/raw/inegi_ca2022/ca2022_rdVER.pdf), página 18 ("Producción y superficie sembrada de los principales cultivos perennes"): confirma 299,487 t, sin unidad del café.
- **Local:** tabulado `conjunto_datos/ca2022_agr05.csv` dentro de [ca_2022_upagro_csv.zip](../../data/raw/inegi_ca2022/ca_2022_upagro_csv.zip), columna `TON_AGCA`.
- **Fuente:** programa del Censo Agropecuario 2022 en INEGI, https://www.inegi.org.mx/programas/ca/2022/ → pestaña de documentación: buscar el **cuestionario** (pregunta de producción de café: qué presentación se captó) y el **marco conceptual** o la **síntesis metodológica**.

**Resultado:** Cereza (Arturo). Así queda en el diccionario.

### A2. CA2022 vs SIAP 2022 por municipio · Alta

- [x] Revisado

En total cuadran razonablemente (superficie cosechada 1.03 veces; razón mediana municipal 0.91; correlación 0.74), pero hay municipios muy desfasados. Ya verifiqué que los valores salen igual del crudo, así que no es un error de unión: es diferencia entre fuentes. Hipótesis: el censo asigna la producción al municipio donde se registró la unidad de producción y el SIAP al municipio donde está el cultivo.

| Censo trae mucho más que el SIAP | CA / SIAP |  | Censo trae mucho menos | CA / SIAP |
|---|---|---|---|---|
| Ixtaczoquitlán | 44.0 | | Mariano Escobedo | 0.00 |
| Córdoba | 16.4 | | Apazapan | 0.01 |
| Rafael Delgado | 16.3 | | Texcatepec | 0.02 |
| Fortín | 6.8 | | Huiloapan de Cuauhtémoc | 0.02 |
| Tlilapan | 6.5 | | Tlachichilco | 0.03 |
| Tonayán | 6.1 | | Río Blanco | 0.11 |
| Amatlán de los Reyes | 4.3 | | Coatzintla | 0.14 |

La lista completa (37 municipios fuera del rango 1/3 a 3) está en [uniones_resumen.json](../../outputs/fase2/uniones_resumen.json), clave `municipios_razon_fuera_de_1/3_a_3`.

- **Local:** columnas `produccion_t` y `ca22_cafe_produccion_t`, año 2022, en [panel_completo_municipio_anio.csv](../../data/processed/panel_completo_municipio_anio.csv).
- **Fuente SIAP 2022:** https://nube.agricultura.gob.mx/index.php?view=10AE434F-A2158368-A120BC5A-EDF4AFAA&ANIO=2022
- **Pregunta:** ¿el CA2022 se usa solo como estructura productiva (porcentajes, tamaño de unidad) y el SIAP manda en producción? Es lo que sugiero.

**Resultado:** SIAP manda en producción; el CA2022 se usa solo como estructura productiva. Anotado en el diccionario (`produccion_t`, `ca22_cafe_produccion_t`).

### A3. Catemaco 2003-2012 · Media

- [x] Revisado

Rinde 6 t/ha en 2006 y 2007 con 900 ha idénticas y 5,400 t idénticas. El estado rondaba 2.5 t/ha.

| Año | Sembrada ha | Cosechada ha | Producción t | Rend. t/ha | Precio $/t |
|---|---|---|---|---|---|
| 2004 | 1,520 | 600 | 1,800 | 3.0 | 2,000 |
| 2005 | 930 | 930 | 2,790 | 3.0 | 2,400 |
| **2006** | **900** | **900** | **5,400** | **6.0** | 2,400 |
| **2007** | **900** | **900** | **5,400** | **6.0** | 3,500 |
| **2008** | **900** | **900** | **5,310** | **5.9** | 3,000 |
| 2009 | 630 | 630 | 1,764 | 2.8 | 3,500 |

- **Local:** [panel_cafe_municipio_anio.csv](../../data/processed/panel_cafe_municipio_anio.csv) (cvegeo 30032).
- **Fuente SIAP:** https://nube.agricultura.gob.mx/index.php?view=10AE434F-A2158368-A120BC5A-EDF4AFAA&ANIO=2006 (cambiar `ANIO`). El Observatorio UV repite el mismo dato, así que no sirve para contrastar.
- **Opciones:** (a) dejarlo y marcarlo como atípico; (b) anular producción y rendimiento 2006-2008 y que se imputen en la Fase 3.

**Resultado:** Opción (a). OBSERVACAFE trae exactamente lo mismo que el SIAP (1,839 pares, 0 diferencias), así que no corrige. Datos conservados y marca `atipico_revision = 1` en 2006-2008 (`01_panel_siap.py`).

### A4. 26 filas con superficie sembrada pero sin cosecha ni siniestro · Media

- [x] Revisado

Superficie sembrada > 0 con cosecha, siniestro y producción en 0. Se ven tres patrones:

| Patrón | Municipios | Años |
|---|---|---|
| DDR Martínez de la Torre, mismos valores en 2003 y 2005 | Coahuitlán, Coxquihui, Coyutla, Chumatlán, Filomeno Mata, Mecatlán, Zozocolco de Hidalgo | 2003 y 2005 |
| DDR Jáltipan | Acayucan, San Juan Evangelista, Sayula de Alemán | 2003 |
| Un municipio varios años seguidos | Citlaltépetl | 2010-2015 |
| | Puente Nacional | 2020-2021 |
| | Apazapan | 2004 |

Los municipios de Martínez de la Torre son productores de la Sierra de Papantla: que no cosecharan nada dos años es poco creíble. Parece falta de captura, no cosecha cero.

- **Local:** [siap_calidad_filas.csv](../../outputs/fase2/siap_calidad_filas.csv) (columna `sin_cosecha_ni_siniestro`).
- **Fuente SIAP:** misma consulta con `ANIO=2003` y `ANIO=2005`.
- **Opciones:** (a) tratarlas como **faltantes** (mi sugerencia para Martínez de la Torre); (b) como cosecha cero real.

**Resultado:** Opción (a), faltantes. Los 26 renglones quedan con cosechada, siniestrada, producción, valor, rendimiento y precio vacíos y `siap_sin_cosecha_nulo = 1`. En OBSERVACAFE son "S/D".

### A5. 42 huecos en 20 municipios cafetaleros · Media

- [x] Revisado

Años en que el SIAP no publica café para un municipio que sí es cafetalero. Hoy quedan vacíos con `reporta_siap = 0`.

| Municipio | Años sin reporte |
|---|---|
| Papantla | 2003-2007, 2009 |
| Espinal, San Andrés Tenejapan, Tehuipango | 2003-2007 |
| Coatzintla | 2003-2006 |
| Acatlán | 2003, 2009 |
| Apazapan | 2003, 2006 |
| Atzacan, Banderilla, Cuitláhuac, Huiloapan de Cuauhtémoc, Ixhuatlancillo, Mariano Escobedo, Río Blanco | 2003 |
| Altotonga, Jalacingo, Las Minas, Tatatila | 2009 |
| Tonayán | 2011 |
| Ixhuacán de los Reyes | 2014 |

- **Local:** [panel_cafe_municipio_anio.csv](../../data/processed/panel_cafe_municipio_anio.csv) (`reporta_siap = 0`).
- **Fuente SIAP:** consulta por año (cambiar `ANIO`). Vale la pena ver si en 2009 el DDR de esos municipios publicó todo junto en otro municipio.
- **Pregunta:** ¿se imputan en la Fase 3 (sugerencia) o algún caso es "sin café" real?

**Resultado:** Siguen vacíos para imputar en la Fase 3. En OBSERVACAFE 40 de 42 son "S/D"; Acatlán y Altotonga 2009 vienen en 0, que no es creíble (Altotonga produce ~5,000 t/año): marca `obs_cero_dudoso = 1`.

---

## B. Clima

### B1. Extremos de un día del SMN · Media

- [x] Revisado

> **Corrección a ESTADO.md:** los códigos 30010, 30023 y 30003 son **claves de municipio**, no de estación. Las estaciones son las de la tabla.
> La comparación con TerraClimate no es directa: TerraClimate da medias mensuales y el SMN un solo día, así que una Tmin de 9.7 °C mensual no contradice por sí sola una helada de un día.

| Municipio | Estación | Altitud | Día | Dato | Días alrededor | Mi lectura |
|---|---|---|---|---|---|---|
| Altotonga (30010) | 30008 Altotonga | 1,867 m | 28 y 29 dic 2004 | Tmin −7 °C | 1, −5, **−7, −7**, −2, 2 | Plausible: secuencia de frente frío en zona alta |
| Atzalan (30023) | 30012 Atzalan | 1,697 m | 6 nov 2010 | Tmin −4 °C | 5, −3, **−4**, −2, 0 | Plausible: secuencia, aunque fuerte para noviembre |
| Acayucan (30003) | 30148 San Juanillo | 39 m | 19 abr 2013 | Tmax 48 °C | 40, 41, 40, **48**, 25, 35 | **Dudoso:** salto de 8 °C en un día y caída a 25 al siguiente |

- **Local:** [dia30008.txt](../../data/raw/clima/smn_diarios/dia30008.txt), [dia30012.txt](../../data/raw/clima/smn_diarios/dia30012.txt), [dia30148.txt](../../data/raw/clima/smn_diarios/dia30148.txt). Para comparar con vecinas: [smn_estaciones.csv](../../data/processed/smn_estaciones.csv) (columnas `lat`, `lon`, `municipio`).
- **Fuente SMN:** https://smn.conagua.gob.mx/tools/RESOURCES/Normales_Climatologicas/Diarios/ver/dia30148.txt (cambiar el número de estación).
- **Contraste sugerido:** reportes de frentes fríos de diciembre de 2004 y noviembre de 2010, y estaciones vecinas de San Juanillo en abril de 2013.
- **Opciones:** anular solo el 48 °C de San Juanillo y dejar las dos heladas (mi sugerencia), o anular los tres.

**Resultado:** Datos oficiales conservados y marcados tras contrastar con ERA5 diario (Open-Meteo): heladas de Altotonga 2004 y Atzalan 2010 plausibles; 48 °C de San Juanillo 2013 dudoso (ERA5: 30.2 °C). Columna `smn_extremo_dudoso` y lista en `outputs/fase2/smn_extremos_revisados.csv`. **Sesión 4:** Daymet V4 (1 km) da 0.3 °C en Altotonga (28-dic-2004), -0.5 °C en Atzalan (6-nov-2010) y 37.8 °C en San Juanillo (19-abr-2013). Además el Sistema de Consulta de Declaratorias trae una emergencia por frente frío en Altotonga y Atzalan con fecha 29-dic-2004. Los veredictos se mantienen; San Juanillo probablemente es un 38 mal capturado. Columnas `daymet` y `contexto` en `smn_extremos_revisados.csv`; crudos en `data/raw/clima/daymet/`.

### B2. Estaciones dudosas 30340 Naranjos y 30166 Tamos · Baja

- [x] Revisado

- **Naranjos (30340, 60 m):** sí entra a la validación de 77 estaciones y es la que peor sale: frente a TerraClimate, Tmax con r = 0.70 y diferencia de 7.3 °C (la estación marca más calor), Tmin con r = 0.36. Parece un problema del instrumento o de la captura, no del clima.
- **Tamos (30166, Pánuco, 8 m):** solo tiene 68-76 % de días en 2003-2025, por eso no entra a la validación.

- **Local:** [clima_validacion_estaciones.csv](../../outputs/fase2/clima_validacion_estaciones.csv), [dia30340.txt](../../data/raw/clima/smn_diarios/dia30340.txt), [dia30166.txt](../../data/raw/clima/smn_diarios/dia30166.txt).
- **Ninguno de los dos municipios es cafetalero**, así que solo afectan la validación del clima, no el panel.
- **Pregunta:** ¿excluir Naranjos de la validación? (Sugerencia: sí, y reportarlo.)

**Resultado:** Naranjos excluida de la validación (ahora 76 estaciones). Frente a ERA5: Tmax +4 °C hasta 2011 y +10 °C desde 2012 (salto de instrumento). Naranjos Amatlán no es cafetalero. Tamos sigue fuera por cobertura.

---

## C. Eventos

### C1. Huracanes y lluvias grandes sin municipios en CENAPRED · Alta

- [x] Revisado

De 426 eventos naturales en Veracruz, **113 no nombran municipios** ("Varios municipios", "71 municipios"). Son justo los más grandes, así que hoy **no cuentan en el conteo municipal** (`ev_cenapred_*`); solo en el estatal (`est_cenapred_*`). Esto también explica el "hueco" de 2017: Katia aparece como "73 municipios afectados", sin nombres.

| Fila Excel | Año | Tipo | Texto en CENAPRED | Daños (mdp) | Probable evento |
|---|---|---|---|---|---|
| 2265 | 2010 | Ciclón tropical | 92 municipios por Karl y 48 por Matthew | 24,679.8 | Karl y Matthew |
| 4542 | 2012 | Ciclón tropical | 71 municipios | 5,832.6 | Ernesto |
| 5234 | 2013 | Ciclón tropical | 76 municipios | 4,530.6 | Barry (la descripción habla de 31 municipios) |
| 4053 | 2011 | Ciclón tropical | 62 municipios | 3,077.3 | Arlene |
| 2209 | 2007 | Ciclón tropical | Varios municipios | 3,036.2 | Dean |
| 1403 | 2005 | Ciclón tropical | Varios municipios | 2,535.7 | Stan |
| 8444 | 2020 | Lluvias | Varios municipios | 840.9 | |
| 2664 | 2008 | Lluvias | SD (25) | 691.6 | |
| 9329 | 2022 | Lluvias | Diversos municipios | 650.3 | |
| 5324 | 2013 | Ciclón tropical | 50 municipios | 528.0 | Fernand |
| 2570 | 2008 | Lluvias | varios municipios (20) | 508.6 | |
| 4413 | 2011 | Sequía | 35 municipios | 484.3 | |
| 5063 | 2013 | Bajas temperaturas | 38 | 432.6 | |
| 4389 | 2011 | Lluvias | 17 municipios | 415.0 | |
| 2640 | 2008 | Lluvias | varios municipios (13) | 346.6 | |
| 6649 | 2017 | Ciclón tropical | 73 municipios afectados | — | Katia |

- **Local:** [Basehistorica_2000_a_2024.xlsx](../../data/raw/eventos/cenapred/Basehistorica_2000_a_2024.xlsx) (fila de Excel = la de la tabla; la descripción de cada evento suele decir más).
- **Fuente CENAPRED:** http://www.atlasnacionalderiesgos.gob.mx/descargas/Basehistorica_2000_a_2024.xlsx
- **Para completar municipios:** las declaratorias de desastre o emergencia de cada huracán en el DOF (https://www.dof.gob.mx/, buscar "declaratoria de desastre Veracruz" con el mes del evento) traen la lista de municipios.
- **Opciones:** (a) completar a mano solo los huracanes de la tabla (unos 8 eventos; mi sugerencia); (b) dejar los eventos grandes solo a nivel estatal.

**Resultado:** Resuelto en la sesión 4 con el Sistema de Consulta de Declaratorias de CENAPRED (ver C2), que ya trae Stan 2005 (178 municipios en desastre), Barry 2013 (76 en desastre, 127 en emergencia) y Fernand 2013 (50 + 5 en desastre, 37 + 8 en emergencia). La captura del DOF de Arturo (Dean 2007, Karl y Matthew 2010, Arlene 2011, Ernesto 2012, Katia 2017; 11 declaratorias) sirvió para validarlo: en las 7 combinaciones evento-tipo, todos los municipios del DOF están en el Sistema de Consulta, salvo 4 de Dean (desastre de 66 municipios, que el sistema no trae; ahí solo aparecen en la emergencia). Esos 4 se agregan desde el DOF. Las columnas `dof_ciclon_*` se reemplazan por `decl_ciclon_desastre`, `decl_ciclon_emergencia` y `decl_ciclon`, sin años vacíos entre 2003 y 2024.

### C2. Declaratorias: solo hay 2019-2024 · Alta

- [x] Revisado

- Desastre: la primera publicación en el DOF del archivo es del 13 de junio de 2019 y la última del 4 de noviembre de 2024 (fila 123, lluvias del 19 al 21 de octubre de 2024, 44 municipios). No hay nada de 2025 aunque el archivo diga "4.º trimestre 2025".
- Emergencia: 2018-2024.
- El PRD pide "declaratorias de desastre por año" para 2003-2025. Hoy 2003-2018 y 2025 quedan **vacíos** (no en cero).

- **Local:** [declaratorias_desastre_4to_trim_2025.csv](../../data/raw/eventos/cnpc_datosgob/declaratorias_desastre_4to_trim_2025.csv), [declaratorias_emergencia_4to_trim_2025.csv](../../data/raw/eventos/cnpc_datosgob/declaratorias_emergencia_4to_trim_2025.csv).
- **Fuente CNPC:** https://repodatos.atdt.gob.mx/api_update/secretaria_seguridad/gestion_riesgos/declaratorias_desastre_4to_trim_2025.csv
- **Para años anteriores:** DOF (https://www.dof.gob.mx/) y, si existe, el histórico de declaratorias del FONDEN (ver si CENAPRED o datos.gob.mx tiene una base 2000-2018).
- **Opciones:** (a) buscar una base histórica de declaratorias; (b) usar solo 2018-2024 para declaratorias y CENAPRED para todo el periodo.

**Resultado:** Resuelto en la sesión 4. Las páginas de CENAPRED (historico.datos.gob.mx) y FONDEN (datos.gob.mx) no funcionan, y el archivo de respaldo de cambioclimatico.gob.mx solo trae metadatos por estado. La investigación del otro LLM (`docs/referencias/INVESTIGACION_FUENTES_LLM_sesion4.md`) apuntó a la app del Sistema de Consulta de Declaratorias (atlasnacionalderiesgos.gob.mx/apps/Declaratorias). Su consulta de Veracruz se baja como CSV con `08_eventos.py`: son 5,631 filas municipio-declaratoria de 2000 a 2024 con clave INEGI (desastre, emergencia y contingencia climatológica). Columnas nuevas `decl_*` (por tipo y por fenómeno). Frente a CNPC coincide en 99.9% de los municipio-año con desastre (2019-2024); en emergencia trae 100 casos más, 90 de ellos de 2018, que CNPC no tiene completo. CNPC (`dec_*`) se queda para 2025 y como contraste. No cubre 1999, que está fuera del periodo.

### C3. Nombres de municipios que no se reconocieron · Baja

- [x] Revisado

| Fuente | Año | Fragmento | Contexto | Mi sugerencia |
|---|---|---|---|---|
| CENAPRED | 2004 | ixhuatlan | Agua Dulce, Coatzacoalcos, **Ixhuatlán**, Nanchital, Moloacán | Ixhuatlán del Sureste (vecinos del sur) |
| CENAPRED | 2019 | ixhuatlan | Zaragoza, Las Choapas, Cosoleacaque, Uxpanapa, **Ixhuatlán** | Ixhuatlán del Sureste |
| CENAPRED | 2019 | ocampo | Santiago Tuxtla, Ángel R. Cabada, Catemaco y **Ocampo** | Hueyapan de Ocampo |
| CENAPRED | 2004 | ixhuatlan | Omealca, **Ixhuatlan** e Ixcatepec | Ambiguo: dejar fuera |
| CENAPRED | 2023 | ixhuatlan | Yecuatla, Tamiahua, Huayacocotla, Xalapa, … | Ambiguo: dejar fuera |
| CENAPRED | 2004 | de lor reyes | Coscomatepec, Los Reyes, … | Revisar texto completo |
| CENAPRED | 2021 | herrera | Álamo Temapache, Alto Lucero, Castillo de Teayo, Cerro Azul, … | Probable Cazones de Herrera |
| CENAPRED | 2021 | santiago | Ángel R. Cabada, San Andrés Tuxtla, Santiago Tuxtla, … | Ya está Santiago Tuxtla: ignorar |
| CENAPRED | 2024 | yaga | …Úrsulo Galván, Zontecomatlán, Ixcatepec, … | ¿Yanga? Revisar |
| CENAPRED | 2022 | coaxtla | Coaxtla | No existe; revisar descripción |
| CENAPRED | 2007 | progreso de zamora | Progreso de Zamora | No es de Veracruz; ¿Gutiérrez Zamora? |
| CENAPRED | 2000 | (varios) | Gómez Farías, Ocampo, Xicoténcatl, El Mante… | Son de Tamaulipas: ignorar |
| CENAPRED | 2008 | sd 25 | SD (25) | Sin dato: ignorar |

- **Local:** [eventos_nombres_no_encontrados.csv](../../outputs/fase2/eventos_nombres_no_encontrados.csv) (texto completo en la columna `texto`).

**Resultado:** Aplicado: alias de "Ixhuacán de lor Reyes", "Santiago Sochiapa", "Yaga" (Yanga), "Coaxtla" (Cotaxtla), "Progreso de Zamora" (Gutiérrez Zamora). Por contexto del registro: Ixhuatlán 2004 y 2019 → del Sureste, 2023 → de Madero, Ocampo 2019 → Hueyapan de Ocampo, "Herrera" 2021 → Cazones de Herrera. Fuera: 2004 "Omealca, Ixhuatlan e Ixcatepec" (sin mayoría), Tamaulipas 2000 y "SD (25)". Del DOF salieron dos más: "Tenochitlan" y "Tlaquilpan".

### C4. Alias que decidí yo · Baja

- [x] Revisado

La mayoría son errores de dedo obvios ("Jalapa" → Xalapa, "Tantoyucan" → Tantoyuca, "Cosamalopan" → Cosamaloapan de Carpio). Solo estos admiten duda:

| Texto en la fuente | Lo asigné a | Duda |
|---|---|---|
| Ixtlahuacan de Madero | Ixhuatlán de Madero | Mezcla de dos nombres |
| Ixhuatlán de los Reyes | Ixhuacán de los Reyes | Mezcla de dos nombres |
| Ignacio de Llave | Ignacio de la Llave (municipio) | Podría referirse al estado |
| Nachitan | Nanchital de Lázaro Cárdenas del Río | Error de dedo fuerte |
| Fortín de las Flores | Fortín | Nombre antiguo; correcto |

- **Local:** diccionario `ALIAS` en [04_uniones.py](../../scripts/02_limpieza/04_uniones.py).

**Resultado:** Aprobados tal cual.

### C5. "Temperatura extrema" en CENAPRED · Baja

- [x] Revisado

Revisé los 14 eventos: 13 son **calor** (resúmenes anuales de golpes de calor, "Varios municipios", y dos ondas cálidas de 2018 con texto "51"). Uno es **helada**: fila 4403, Atzalan, febrero de 2011 ("heladas severas"). Ninguno de calor tiene municipio, así que solo cuentan a nivel estatal.

- **Local:** [Basehistorica_2000_a_2024.xlsx](../../data/raw/eventos/cenapred/Basehistorica_2000_a_2024.xlsx), filas 4403, 5840, 5896, 6433, 6621, 7371, 7374, 7443, 8034, 8118, 8564, 9630, 9997, 10076.
- **Propuesta:** renombrar el grupo a `calor` y pasar la fila 4403 al grupo `frio`.

**Resultado:** Grupo renombrado a `calor`; la fila 4403 (Atzalan, feb-2011) pasa a `frio`.

---

## D. Socioeconómicos

### D1. ¿Sobre qué total está cada porcentaje del CA2022? · Alta

- [x] Revisado

El diccionario de INEGI no trae las tablas de crédito, problemas, perfil del productor (edad, escolaridad, indígena) ni medio ambiente. Deduje las bases de los títulos y los valores. Ejemplo que lo muestra: en Tezonapa, "apoyo del gobierno federal" = 31 % y "Producción para el Bienestar" = 78 %. Por eso supuse que el 78 % es **de las unidades con apoyo**, no del total. Si me equivoqué, la interpretación cambia.

| Columnas del panel | Tabulado | Base que supuse |
|---|---|---|
| `ca22_pct_apoyo_gob` / `ca22_pct_apoyo_*` (resto) | ca2022_06 | Total de UP / UP con apoyo |
| `ca22_pct_tecnologia` / resto de `ca22_pct_*` de agr11 | ca2022_agr11 | UP a cielo abierto / UP con tecnología |
| `ca22_pct_perdidas` / `ca22_pct_perd_clima` / `ca22_pct_perd_sequia` … | ca2022_prob01 | Total / UP con pérdidas / UP con pérdidas por clima |
| `ca22_pct_problemas` / `ca22_pct_prob_*` | ca2022_prob02 | Total / UP con problemas |
| `ca22_pct_protege_ambiente` / resto | ca2022_amb01 | Total / UP con acciones ambientales |
| `ca22_pct_prod_*` (edad, escolaridad, indígena) | soc01, soc03, soc04 | Productores persona física |

- **Local:** tabulados dentro de [ca_2022_upagro_csv.zip](../../data/raw/inegi_ca2022/ca_2022_upagro_csv.zip) y descripciones en [diccionario_panel_completo.csv](../../data/processed/diccionario_panel_completo.csv).
- **Fuente:** https://www.inegi.org.mx/programas/ca/2022/ → tabulados en Excel de esos mismos cuadros (las notas al pie dicen la base de cada porcentaje).
- **Con revisar un tabulado de cada tipo basta** (06, agr11, prob01, prob02, amb01).

**Resultado:** Resuelto: cada % está sobre su subgrupo (bases anidadas). Verificado con los 2,497 municipios del país y anotado en el diccionario.

### D2. CONAPO 2010 y 2015 ("DP2") · Media

- [x] Revisado

Las hojas de 2010 y 2015 solo dicen "Estimaciones del CONAPO con base en el Censo 2010 / Intercensal 2015". No dicen si se recalcularon con la metodología de 2020. Si sí, el índice (`IM`) es comparable entre años; si no, solo los porcentajes (analfabetismo, piso de tierra, etc.) lo son. Hoy el diccionario dice que **IM no es comparable** (postura conservadora).

- **Local:** [IMM_DP2_2010.xlsx](../../data/raw/conapo/IMM_DP2_2010.xlsx), [IMM_DP2_2015.xlsx](../../data/raw/conapo/IMM_DP2_2015.xlsx), [IMM_2020.xlsx](../../data/raw/conapo/IMM_2020.xlsx).
- **Fuente:** https://conapo.segob.gob.mx/work/models/CONAPO/Datos_Abiertos/Municipio/IMM_DP2_2010.xlsx — buscar en el sitio de CONAPO la nota metodológica del índice de marginación 2020 (sección de series comparables 2010-2020).

**Resultado:** Resuelto: DP2 es el método de CONAPO 2020, comparable en el tiempo; 2010 y 2015 están recalculados con él. Diccionario corregido.

### D3. Altitud con localidades del ITER · Baja

- [x] Revisado

El PRD pide "altitud media de la zona cafetalera". Hoy uso la altitud de las localidades ponderada por población (`iter_alt_pond_pob_m`): mide dónde vive la gente, no dónde está el cafetal. Da valores lógicos (Coatepec 1,160 m, Huatusco 1,270 m, Tezonapa 338 m, Veracruz 15 m).

- **Local:** [municipio_estatico.csv](../../data/processed/municipio_estatico.csv).
- **Alternativa:** el Continuo de Elevaciones Mexicano de INEGI cruzado con la superficie agrícola. Es más trabajo y requiere otra descarga.
- **Pregunta:** ¿basta el ITER para este proyecto?

**Resultado:** Sesión 4. Elevación: Copernicus DEM GLO-90 (17 mosaicos, 67 MB, sin registro). Ubicación del café: MapSPAM 2020 v2r2 (arábica + robusta); según la investigación, INEGI y SIAP no tienen una clase "café". Script `03b_altitud_cafe.py`: altitud media, p10, mediana y p90 ponderadas por el área de café (`geo_alt_cafe_*`), área de MapSPAM (`geo_cafe_mapspam_ha`) y elevación media del municipio (`geo_alt_media_mun_m`, correlación de 0.987 con la mediana del ITER). El ITER queda como alternativa. MapSPAM lo bajó Arturo a mano porque Dataverse pide un guestbook. **Resultado:** MapSPAM ubica mal el café de Veracruz:
- En total cuadra con el SIAP 2020: 132,002 ha contra 144,598 ha sembradas.
- Solo el 47% cae en los 99 cafetaleros. El resto lo reparte en 207 municipios y pone miles de ha en llanuras sin café (Pánuco, Tierra Blanca, Isla). Spearman con el SIAP: 0.56.
- Con celdas de ~9 km, en la montaña la altitud sube a zonas sin café: Xico da 2,192 m de media y 3,180 m en el p90, y 7 cafetaleros pasan de 1,800 m.
- La mediana de la diferencia contra la elevación media del municipio es -5 m: casi no agrega información.

**Decisión de Arturo:** la ponderación se limita a la franja agronómica de 300 a 1,800 m. Con ese límite:
- `geo_alt_cafe_*` (media, p10, mediana, p90) es la altitud principal de la zona cafetalera; en los cafetaleros va de 310 a 1,768 m (Coatepec 1,081, Huatusco 1,007, Ixhuatlán del Café 1,329) y correlaciona 0.92 con el ITER.
- `geo_cafe_franja_pct` dice qué parte del café de MapSPAM del municipio cae en la franja (mediana del 79% en los cafetaleros; 32 municipios quedan por debajo del 50%).
- Quedan vacíos 4 cafetaleros sin café de MapSPAM en la franja: Oluta, San Juan Evangelista y Sayula de Alemán, de llanura y con 5 a 15 ha, y Los Reyes, donde MapSPAM no pone café. Para esos está la alternativa `iter_alt_pond_pob_m`.
- `geo_cafe_mapspam_ha` sigue como experimental.

---

## E. Decisiones de modelado (no son revisión de datos; quedan para la Fase 3)

- **E1.** La cosecha de café va de octubre a marzo. ¿Cada cosecha del SIAP se explica con el clima del mismo año calendario o del anterior? (Se pueden probar ambos.)
- **E2.** El precio internacional está como promedio del año calendario. ¿Conviene el ciclo cafetalero (octubre a septiembre)?

**Resultado E1:** ambos. El panel trae el clima del mismo año y el del año anterior (prefijo `ant_`, 51 columnas); la comparación se hace en la Fase 3.
**Resultado E2:** ciclo cafetalero como principal (`mer_*`, octubre de t-1 a septiembre de t, deflactado con el factor del año t); el año calendario queda como alternativa (`mer_cal_*`).
