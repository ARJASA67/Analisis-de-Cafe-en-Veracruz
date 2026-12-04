# Investigación de Fuentes Públicas y Script de Auditoría — Proyecto Café de Veracruz (2003–2025)

Este documento consolida la búsqueda de fuentes de datos públicas descargables para el análisis municipal anual (2003–2025) del café en Veracruz, México, junto con el script en Python para validar los registros diarios extremos del Servicio Meteorológico Nacional (SMN).

---

## 1. Declaratorias de emergencia y desastre por municipio (1999–2018)

No se localizó ninguna copia verificada y descargable del conjunto antiguo de CENAPRED (`1992-2018`) en GitHub, Kaggle, Zenodo, Dataverse ni en Internet Archive, ni un anexo consolidado de la ASF que cubra todos los municipios de Veracruz en 1999–2018 (las auditorías verificadas de la ASF como [IR2014i](https://asf.gob.mx/Trans/Informes/IR2014i/Documentos/Auditorias/2014_1021_a.pdf), [IR2017c](https://asf.gob.mx/Trans/Informes/IR2017c/Documentos/Auditorias/2017_0042_d.pdf) e [IR2021b](https://asf.gob.mx/Trans/Informes/IR2021b/Documentos/Auditorias/2021_0344_a.pdf) cubren ejercicios aislados en PDF). La única base oficial activa y descargable encontrada para este bloque es la siguiente:

*   **Nombre e institución:** Sistema de Consulta de Declaratorias (2000–2024) — CENAPRED / Atlas Nacional de Riesgos.
*   **URL y registro:** `http://www.atlasnacionalderiesgos.gob.mx/apps/Declaratorias/` (sección **Descarga Base de Datos**; también referenciada en `http://www.atlasnacionalderiesgos.gob.mx/archivo/visualizacion-datos.html`). Sin registro.
*   **Formato y tamaño:** Archivo de Excel (`.xlsx`); tamaño no publicado en la ficha.
*   **Cobertura:** Nacional (incluye Veracruz de Ignacio de la Llave), periodo **2000–2024** con 2,449 declaratorias en tres tipos: Desastre, Emergencia y Contingencia Climatológica. **No cubre 1999.**
*   **Cómo verificar:** Confirmar en el encabezado del portal `Total declaratorias: 2,449` y rango `2000 - 2024`, y revisar la pestaña **Nota metodológica**. *Advertencia:* verifica si este archivo es distinto al Excel que ya tienes (CENAPRED publica tanto la base de Impacto Socioeconómico —con municipios en texto libre— como esta base específica del Sistema de Consulta de Declaratorias).
*   **Nivel de confianza:** **Medio.** La liga y el botón de descarga están verificados y activos, pero no fue posible inspeccionar el `.xlsx` interno para confirmar si viene normalizado a una fila por municipio o agrupado por declaratoria, y además omite 1999.

---

## 2. Municipios afectados por Stan (2005), Barry (2013) y Fernand (2013) en Veracruz

En los tres casos **sí existen declaratorias oficiales publicadas en el DOF para Veracruz**. Se verificaron las ligas directas al **PDF oficial de cada edición matutina del DOF** (`nota_to_pdf.php`), las páginas digitalizadas (`copias.php`) y los índices oficiales (`index_111.php`), sin inventar códigos individuales para `nota_detalle.php?codigo=...`.

| Campo | Huracán / T. T. Stan (oct. 2005) | T. T. Barry (jun. 2013) | T. T. Fernand (ago. 2013) — Desastre y Emergencia |
| :--- | :--- | :--- | :--- |
| **1. Fuente e institución** | Declaratoria de Desastre Natural por Ciclón Tropical "Stan" y Onda Tropical No. 40 (SEGOB / DOF). *(Complemento: dos Declaratorias de Emergencia por Stan en Veracruz el 14/10/2005)*. | Declaratoria de Desastre Natural por tormenta tropical del 19 al 22 de junio de 2013 (SEGOB / DOF). | Dos Declaratorias de **Desastre** Natural y una de **Emergencia** por lluvia severa del 25 al 27 de agosto de 2013 (SEGOB / DOF). |
| **2. URL directa y registro** | **Desastre (11/11/2005):** `https://dof.gob.mx/nota_to_pdf.php?fecha=11/11/2005&edicion=MAT` (pág. 6 en `https://dof.gob.mx/copias.php?acc=ajaxPaginas&paginas=6&seccion=PRIMERA&edicion=151588&ed=MATUTINO&fecha=11/11/2005`).<br>**Emergencia (14/10/2005):** `https://dof.gob.mx/nota_to_pdf.php?fecha=14/10/2005&edicion=MAT`. Sin registro. | **Desastre (03/07/2013):** `https://dof.gob.mx/nota_to_pdf.php?fecha=03/07/2013&edicion=MAT` (pág. 3 en `https://dof.gob.mx/copias.php?acc=ajaxPaginas&paginas=3&seccion=PRIMERA&edicion=252859&ed=MATUTINO&fecha=03/07/2013`). Sin registro. | **Desastre 1 (04/09/2013):** `https://dof.gob.mx/nota_to_pdf.php?fecha=04/09/2013&edicion=MAT`.<br>**Emergencia (05/09/2013):** `https://dof.gob.mx/index_111.php?year=2013&month=09&day=05`.<br>**Desastre 2 (09/09/2013):** `https://dof.gob.mx/nota_to_pdf.php?fecha=09/09/2013&edicion=MAT`. Sin registro. |
| **3. Formato y tamaño** | PDF oficial de la edición matutina completa del DOF (pocos MB). | PDF oficial de la edición matutina completa del DOF. | PDFs oficiales e índice web del DOF. |
| **4. Cobertura y municipios en Veracruz** | Publicación: **11/11/2005** (evento: 3 al 7 de oct. de 2005). En la pág. 6 inicia el listado alfabético desde *Acayucan* hasta *Poza Rica* y continúa en la página siguiente (conteo total exacto pendiente de lectura directa del PDF). | Publicación: **03/07/2013** (evento: 19 al 22 de jun. de 2013). Lista **76 municipios** de Veracruz. *(Una nota de prensa habló de 79, pero el texto del DOF marca 76)*. | **Desastre:** 04/09/2013 (**50 municipios**) + 09/09/2013 (**5 municipios**) = **55 municipios**.<br>**Emergencia:** 05/09/2013 (**37 municipios**). |
| **5. Cómo verificar** | Primera Sección, pág. 5–6 del PDF del 11/11/2005: oficio 656/2005 del Gobierno de Veracruz y **Artículo 1o.** iniciando en *Acayucan, Actopan, Acula...*. | Primera Sección, pág. 3 del PDF del 03/07/2013: encabezado con "76 municipios del Estado de Veracruz" y **Artículo 1o.**. | Sección SEGOB de las tres fechas: buscar "25, 26 y 27 de agosto de 2013" (04/09 y 05/09) y "25 al 27 de agosto de 2013" (09/09) y validar el Artículo 1o. |
| **6. Confianza** | **Alto** (texto literal del Artículo 1o. verificado en `dof.gob.mx`). | **Alto** (encabezado y fecha verificados en `dof.gob.mx`). | **Alto** (las tres declaratorias de Fernand están verificadas en `dof.gob.mx`). |

### Aclaración definitiva sobre Fernand y el DOF del 24/09/2013

*   **Edición del DOF del 24/09/2013 (`https://dof.gob.mx/nota_to_pdf.php?fecha=24/09/2013&edicion=MAT`):** No contiene ninguna declaratoria de desastre ni emergencia por Fernand en Veracruz.
*   **Origen de la fecha del 24/09/2013:** En el DOF del **26/09/2013** (`https://dof.gob.mx/nota_to_pdf.php?fecha=26/09/2013&edicion=MAT`; índice en `https://dof.gob.mx/index_111.php?year=2013&month=09&day=26`) se publicó una *Declaratoria de Desastre Natural para 8 municipios de Veracruz* (que cita el 24 de septiembre de 2013 en sus antecedentes), pero corresponde a lluvia severa del **13 al 16 de septiembre de 2013** (**Huracán Ingrid**, no Fernand).
*   **Reconciliación de los "87 municipios":** La cifra de 87 municipios citada en literatura secundaria (`https://aeclim.org/wp-content/uploads/2019/07/583-TEJEDA.pdf`) coincide con sumar los **50 municipios en Desastre** (04/09/2013) + los **37 municipios en Emergencia** (05/09/2013) sin separar tipo de declaratoria ni eliminar duplicados.

---

## 3. Ubicación de los cafetales en Veracruz y modelos digitales de elevación (DEM)

### A. Capas de café, cobertura y frontera agrícola

1.  **MapSPAM 2020 v2.0 / v2.2 (Café Arábica y Robusta) — IFPRI (vía Harvard Dataverse)**
    *   **URL directa y registro:**
        *   Harvard Dataverse (DOI directo): `https://doi.org/10.7910/DVN/SWPENT` (V4 = v2.0; V5 = v2.0 Release 2 / v2.2).
        *   Portal MapSPAM (descarga global o filtrada por país): `https://www.mapspam.info/data/`.
        *   Sin registro.
    *   **Formato y tamaño:** GeoTIFF (`.tif`) y CSV, separados por variable (*Harvested Area*, *Physical Area*, *Yield*, *Production*) y cultivo. Descargar desde *Country Data* para México reduce drásticamente el peso.
    *   **Cobertura y resolución:** Global (cubre México y Veracruz), año de referencia **2020**, resolución de **5 minutos de arco (~10 km × 10 km)**. *Limitación:* varios municipios cafetaleros pequeños de Veracruz equivalen a 1–3 píxeles.
    *   **Cómo verificar:** Abrir el `ReadMe` del depósito y localizar las capas de café arábica (`COFF`) y café robusta (`RCOF`) dentro de *Physical Area* o *Harvested Area*, comprobando concentración en la zona montañosa central de Veracruz (Coatepec, Huatusco, Córdoba, Zongolica).
    *   **Nivel de confianza:** **Alto.**

2.  **Uso del Suelo y Vegetación, Escala 1:250 000, Serie VII (Conjunto Nacional) — INEGI (vía Geoportal CONABIO e INEGI)**
    *   **URL directa y registro:** Ficha con descargas directas en CONABIO: `http://geoportal.conabio.gob.mx/metadatos/doc/html/usv250s7gw.html`; catálogo nacional en INEGI: `https://www.inegi.org.mx/app/mapas/default.html?t=204&ag=00`. Sin registro.
    *   **Formato y tamaño:** Shapefile (`.shp`, `.shx`, `.dbf`, `.prj`) y KML. Paquete nacional en INEGI: **293.55 MB**.
    *   **Cobertura y resolución:** Nacional (incluye Veracruz), escala **1:250 000**, año de referencia **2018** (publicación en CONABIO: dic. 2021).
    *   **Cómo verificar:** Revisar las columnas `Codigo` y `Descripcio` en el `.dbf`. *Limitación:* no trae una clase exclusiva de café; el cafetal bajo sombra en Veracruz suele quedar subsumido en agricultura de temporal/permanente, bosque mesófilo o vegetación secundaria.
    *   **Nivel de confianza:** **Alto** en disponibilidad; **Bajo** como máscara exclusiva de cafetales.

3.  **Frontera Agrícola (Escala 1:10 000) — SIAP / SADER**
    *   **URL y registro:** Portal oficial de Información Geoespacial: `https://www.gob.mx/agricultura/dgsiap/acciones-y-programas/informacion-geoespacial-32571`. Sin registro (no se verificó la URL directa del `.zip` estatal dentro del visor).
    *   **Formato y tamaño:** Vectorial, escala **1:10 000** (tamaño por entidad no publicado en la página índice).
    *   **Cobertura:** Nacional, delimita terrenos con actividad agrícola de riego y temporal en los últimos 5 años. *Limitación:* tampoco separa café (el módulo de cultivos del SIAP por percepción remota solo identifica maíz, sorgo, frijol, trigo y arroz).
    *   **Cómo verificar:** Entrar a la sección **Frontera Agrícola** dentro de la liga y validar que los polígonos cubran parcelas agrícolas de Veracruz a escala 1:10 000.
    *   **Nivel de confianza:** **Medio.**

*(Nota: No se localizó ninguna descarga abierta del Padrón Cafetalero georreferenciado de SADER/AMECAFÉ ni capas vectoriales públicas de cafetales de INECOL o la UV).*

### B. Modelos digitales de elevación (DEM)

1.  **Continuo de Elevaciones Mexicano 3.0 (CEM 3.0) — INEGI**
    *   **URL y registro:** Herramienta oficial de descarga: `https://www.inegi.org.mx/app/geo2/elevacionesmex/` (acceso alterno en el portal de topografía 1:50 000: `https://www.inegi.org.mx/programas/topografia/50000/cnit50k/`). Sin registro.
    *   **Formato y tamaño:** Ráster descargable por entidad federativa o recorte (los conjuntos 1:50 000 pesan ~455–469 MB; el peso exacto del recorte estatal depende del formato elegido).
    *   **Cobertura y resolución:** Todo México (incluye Veracruz), resolución espacial de **15 metros**, interpolado con ANUDEM sobre curvas de nivel y red hidrográfica 1:50 000.
    *   **Cómo verificar:** Comprobar tamaño de píxel de 15 m y rango altitudinal de Veracruz (0 m en costa hasta ~5,636 m en el Pico de Orizaba).
    *   **Nivel de confianza:** **Alto.** Mejor opción gratuita por resolución para zonas cafetaleras serranas.

2.  **Copernicus DEM GLO-30 — ESA / Airbus (vía OpenTopography y Google Earth Engine)**
    *   **URL directa y registro:**
        *   Portal OpenTopography (recorte por coordenadas sin registro para áreas de hasta 5,000 km²): `https://portal.opentopography.org/raster?opentopoID=OTSDEM.032021.4326.3`.
        *   Descarga masiva directa sin registro vía AWS S3 CLI: `aws s3 cp s3://raster/COP30/ . --recursive --endpoint-url https://opentopography.s3.sdsc.edu --no-sign-request` (filtrar solo los tiles de Veracruz, 17°N–23°N y 93°W–99°W).
        *   Google Earth Engine (requiere cuenta gratuita de GEE): `https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30_2024_1?hl=es-419` (colección `COPERNICUS/DEM/GLO30_2024_1`).
    *   **Formato y tamaño:** GeoTIFF (`.tif`) o `.img`; CRS horizontal WGS84 (`EPSG:4326`), vertical EGM2008 (`EPSG:3855`), unidades en metros. Decenas de MB por tile de 1°×1°.
    *   **Cobertura y resolución:** Global (cubre todo Veracruz), resolución de **30 metros**, datos base 2010–2020.
    *   **Cómo verificar:** Verificar metadatos `EPSG:4326` / `EPSG:3855` y valores en metros concordantes con cabeceras cafetaleras (ej. Coatepec ~1,200 m, Huatusco ~1,300 m).
    *   **Nivel de confianza:** **Alto.**

---

## 4. Temperatura diaria alternativa para validar extremos del SMN

### A. Bases grilladas descargables (verificadas)

1.  **CHIRTS-daily v1.0 — Climate Hazards Center (UC Santa Barbara)**
    *   **URL directa y registro:**
        *   Repositorio directo de archivos (sin registro): `http://data.chc.ucsb.edu/products/CHIRTSdaily/` (ficha metodológica en `https://www.chc.ucsb.edu/data/chirtsdaily`).
        *   Google Earth Engine (requiere cuenta gratuita de GEE): `https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRTS_DAILY` (colección `UCSB-CHG/CHIRTS/DAILY`).
    *   **Formato y tamaño:** GeoTIFF y NetCDF en el servidor de UCSB; imagen diaria en GEE. Usar GEE evita descargar archivos globales completos si solo extraes 3 coordenadas y 3 fechas.
    *   **Cobertura:** **1983–2016** (cubre las 3 fechas dudosas), cuasi-global (60°S–70°N, incluye todo Veracruz), resolución **0.05° (~5 km / 5,566 m)**.
    *   **Cómo verificar:** Revisar bandas `minimum_temperature` y `maximum_temperature` (°C). *Independencia:* combina temperatura infrarroja térmica satelital (GridSat) con estaciones a escala mensual y desagrega la evolución diaria con ERA5, por lo que no replica errores puntuales de captura diaria del SMN.
    *   **Nivel de confianza:** **Alto.**

2.  **Daymet Daily V4 R1 — ORNL DAAC / NASA**
    *   **URL directa y registro:**
        *   DOI oficial V4 R1: `https://doi.org/10.3334/ORNLDAAC/2129` (portal: `https://daymet.ornl.gov/getdata`; guía puntual: `https://daymet.ornl.gov/single-pixel-tool-guide`; REST: `https://daymet.ornl.gov/web_services`).
        *   Endpoint REST directo: `https://daymet.ornl.gov/single-pixel/api/data?lat=LAT&lon=LON&vars=tmax,tmin&years=2004,2010,2013`.
        *   **Registro:** Descargas en ORNL DAAC requieren **NASA Earthdata Login** (gratuito).
    *   **Formato y tamaño:** **CSV** con 8 líneas de encabezado para píxel único (pocos KB); **NetCDF** (`.nc`) para grillas completas (~90 GB descomprimido por variable/año para Norteamérica).
    *   **Cobertura:** **1980–presente**, Norteamérica continental (incluye todo Veracruz), resolución **1 km × 1 km**. *Calendario:* en años bisiestos (como **2004**) incluye el 29 de febrero y descarta el 31 de diciembre, así que el 28 y 29 de diciembre de 2004 sí existen (`yday` 363 y 364).
    *   **Cómo verificar:** Columnas `year`, `yday`, `tmax` (°C), `tmin` (°C) y el campo `Elevation` del encabezado. *Advertencia:* interpola GHCN-Daily (que integra estaciones del SMN), así que úsalo junto con CHIRTS-daily.
    *   **Nivel de confianza:** **Alto.**

### B. Fuentes solicitadas sin descarga histórica abierta verificada hoy

*   **CLICOM (CICESE):** La URL histórica `http://clicom-mex.cicese.mx/` devolvió cero páginas indexadas en búsqueda directa; además su cobertura documentada (`https://atlas.atmosfera.unam.mx/docs/documents/reporte_descriptivo_Atlas.pdf`) llegaba a **2012** (estaciones) y **2008** (malla), y proviene de la misma red SMN.
*   **EMAS de CONAGUA / SMN:** El portal (`https://smn.conagua.gob.mx/es/reporte-para-la-agricultura`) e instructivo oficial (`https://www.conanp.gob.mx/cambioclimatico/ManualPIC.pdf`) documentan descargas recientes de 7 o 30 días, sin archivo histórico abierto verificado para 2004–2013.
*   **Observatorios de la Universidad Veracruzana (UV):** No se localizó repositorio público con series diarias descargables propias de la UV.

### C. Evidencia documental, boletines SMN/CONAGUA y prensa para las 3 fechas extremas

| Evento SMN a validar | Evidencia oficial / hemerográfica verificada | URL directa (sin registro) | Qué indica para tu validación | Confianza |
| :--- | :--- | :--- | :--- | :--- |
| **Altotonga (30008)**<br>28–29 dic. 2004<br>*(−7 °C)* | **DOF (17/01/2005):** Declaratoria y Cierre de Emergencia por Frente Frío No. 23 (23–26 dic. 2004).<br>**Atlas de Riesgos de Coatepec 2011:** registra declaratoria de emergencia el **29 de dic. de 2004** por bajas temperaturas. | `https://dof.gob.mx/nota_to_pdf.php?fecha=17/01/2005&edicion=MAT`<br>`http://rmgir.proyectomesoamerica.org/PDFMunicipales/2011/vr_30038_AR_COATEPEC.pdf` | **Evento real confirmado:** irrupción polar severa (FF23) esa semana en la sierra central de Veracruz. Falta validar la magnitud (−7 °C) con CHIRTS-daily/Daymet. | **Medio** |
| **Atzalan (30012)**<br>6 nov. 2010<br>*(−4 °C)* | **CONAGUA/SMN (01/11/2010):** Comunicado 298-10 por **Frente Frío No. 7**.<br>**DOF (23/11/2010):** solicitud de declaratoria por FF7.<br>**Prensa (5–7 nov. 2010)** y **tesis CICESE**. | `https://www.cmic.org.mx/comisiones/Sectoriales/infraestructurahidraulica/normatividad/Boletines%20de%20CONAGUA/2010/Noviembre%202010/Comunicado%20de%20Prensa%20298-10.pdf`<br>`https://dof.gob.mx/nota_to_pdf.php?fecha=23/11/2010&edicion=MAT`<br>`https://www.informador.mx/Mexico/Bajas-temperaturas-seguiran-en-Puebla-20101106-0039.html`<br>`https://www.altonivel.com.mx/6852-frente-frio-azota-centro-de-mexico/`<br>`https://cicese.repositorioinstitucional.mx/jspui/bitstream/1007/1322/1/246381.pdf` | **Evento real confirmado:** masa polar del FF7 con heladas del 5 al 7 de nov. de 2010. Contrastar con CHIRTS-daily/Daymet si −4 °C es verosímil para la altitud de la estación 30012 o posible error de signo (+4 °C). | **Medio** |
| **San Juanillo, Acayucan (30148)**<br>19 abr. 2013<br>*(48 °C)* | **CONAGUA/SMN (16/04/2013):** pronostica **surada** en Veracruz ante el FF39.<br>**CONAGUA/SMN (19/04/2013):** el **FF39** se ubica en el norte de Veracruz desplazándose al sureste. | `https://www.gob.mx/conagua/prensa/el-frente-frio-numero-39-esta-en-el-noroeste-de-la-republica-mexicana-smn`<br>`https://www.gob.mx/conagua/prensa/lluvias-en-el-centro-el-oriente-y-el-sureste-de-mexico-por-frente-frio-no-39-smn` | **Alta sospecha de error de magnitud:** hubo surada pre-frontal, pero sin aviso de récord de 48 °C en Veracruz. Caso más probable de error de captura (p. ej. 38 °C vs. 48 °C). | **Alto** en contexto; **Bajo** en plausibilidad del 48 °C |

---

## 5. Resumen consolidado: Verificado vs. Solo sospecha / No localizado

### Sí encontrado con liga verificada y vigente
*   **CENAPRED — Sistema de Consulta de Declaratorias (2000–2024):** `http://www.atlasnacionalderiesgos.gob.mx/apps/Declaratorias/`
*   **DOF — Stan (Desastre 11/11/2005 y Emergencia 14/10/2005):** `https://dof.gob.mx/nota_to_pdf.php?fecha=11/11/2005&edicion=MAT` y `https://dof.gob.mx/nota_to_pdf.php?fecha=14/10/2005&edicion=MAT`
*   **DOF — Barry (Desastre 03/07/2013, 76 municipios):** `https://dof.gob.mx/nota_to_pdf.php?fecha=03/07/2013&edicion=MAT`
*   **DOF — Fernand (Desastre 04/09 y 09/09/2013, 50 + 5 municipios; Emergencia 05/09/2013, 37 municipios):** `https://dof.gob.mx/nota_to_pdf.php?fecha=04/09/2013&edicion=MAT`, `https://dof.gob.mx/nota_to_pdf.php?fecha=09/09/2013&edicion=MAT` y `https://dof.gob.mx/index_111.php?year=2013&month=09&day=05`
*   **DOF — 24/09/2013 (sin Fernand) y 26/09/2013 (Ingrid, 8 municipios):** `https://dof.gob.mx/nota_to_pdf.php?fecha=24/09/2013&edicion=MAT` y `https://dof.gob.mx/nota_to_pdf.php?fecha=26/09/2013&edicion=MAT`
*   **MapSPAM 2020 v2.0 / v2.2 (Harvard Dataverse):** `https://doi.org/10.7910/DVN/SWPENT` y `https://www.mapspam.info/data/`
*   **INEGI / CONABIO — Uso de Suelo y Vegetación Serie VII (1:250 000, 2018):** `http://geoportal.conabio.gob.mx/metadatos/doc/html/usv250s7gw.html` y `https://www.inegi.org.mx/app/mapas/default.html?t=204&ag=00`
*   **SIAP — Portal de Frontera Agrícola (1:10 000):** `https://www.gob.mx/agricultura/dgsiap/acciones-y-programas/informacion-geoespacial-32571`
*   **INEGI — CEM 3.0 (15 m):** `https://www.inegi.org.mx/app/geo2/elevacionesmex/`
*   **Copernicus DEM GLO-30 (30 m):** `https://portal.opentopography.org/raster?opentopoID=OTSDEM.032021.4326.3` y GEE `https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30_2024_1?hl=es-419`
*   **CHIRTS-daily v1.0 (1983–2016, ~5 km):** `http://data.chc.ucsb.edu/products/CHIRTSdaily/` y GEE `https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRTS_DAILY`
*   **Daymet Daily V4 R1 (1980–presente, 1 km):** `https://doi.org/10.3334/ORNLDAAC/2129`, `https://daymet.ornl.gov/getdata` y `https://daymet.ornl.gov/web_services`
*   **Boletines y contexto oficial/hemerográfico de los 3 eventos extremos:** ligas listadas en la tabla de la Sección 4.C.

### Solo sospecha de existencia / No verificado como descargable hoy
*   **Base municipal de declaratorias 1999–2018 (copia antigua de CENAPRED) / DesInventar / bases académicas:** No se verificó ningún CSV/XLSX abierto que cubra 1999–2018 normalizado por municipio.
*   **Padrón Cafetalero georreferenciado (SADER/AMECAFÉ) y mapas de cafetales (INECOL/UV):** Sin descarga abierta localizada.
*   **CLICOM (CICESE), históricos 2004–2013 de EMAS (CONAGUA) y series diarias de la UV:** Sin descarga histórica abierta verificada hoy.
*   **Reportes mensuales del SMN (*Reporte del Clima en México*) para dic. 2004, nov. 2010 y abr. 2013:** No se confirmó existencia de PDFs públicos para esos meses antiguos.

---

## 6. Script en Python para auditar los registros diarios extremos del SMN

El siguiente script descarga las series diarias de **Daymet V4** mediante su API REST de píxel único y extrae **CHIRTS-daily v1.0** mediante **Google Earth Engine** (o alternativamente desde NetCDF locales con `xarray`) en una ventana de $\pm 3$ días alrededor de cada fecha dudosa.

### Instalación de dependencias

```bash
pip install requests pandas earthengine-api xarray netCDF4
```

### Código (`auditoria_extremos_veracruz.py`)

```python
import io
from datetime import datetime, timedelta
import requests
import pandas as pd

# ==============================================================================
# 1. CONFIGURACIÓN DE ESTACIONES Y FECHAS EXTREMAS A AUDITAR
#    IMPORTANTE: Reemplaza lat/lon con las coordenadas exactas del encabezado
#    de tus archivos diarios del SMN (estaciones 30008, 30012 y 30148).
# ==============================================================================
EVENTOS = [
    {
        "estacion_id": "30008",
        "nombre": "Altotonga",
        "lat": 19.7667,          # <-- Sustituir por latitud exacta del SMN
        "lon": -97.2439,         # <-- Sustituir por longitud exacta del SMN
        "fecha_objetivo": "2004-12-28",
        "ventana_inicio": "2004-12-25",
        "ventana_fin": "2004-12-30",  # En años bisiestos Daymet omite el 31-dic
        "variable_smn": "tmin",
        "valor_smn": -7.0,
    },
    {
        "estacion_id": "30012",
        "nombre": "Atzalan",
        "lat": 19.7889,          # <-- Sustituir por latitud exacta del SMN
        "lon": -97.2431,         # <-- Sustituir por longitud exacta del SMN
        "fecha_objetivo": "2010-11-06",
        "ventana_inicio": "2010-11-03",
        "ventana_fin": "2010-11-09",
        "variable_smn": "tmin",
        "valor_smn": -4.0,
    },
    {
        "estacion_id": "30148",
        "nombre": "San Juanillo, Acayucan",
        "lat": 17.9500,          # <-- Sustituir por latitud exacta del SMN
        "lon": -94.9167,         # <-- Sustituir por longitud exacta del SMN
        "fecha_objetivo": "2013-04-19",
        "ventana_inicio": "2013-04-16",
        "ventana_fin": "2013-04-22",
        "variable_smn": "tmax",
        "valor_smn": 48.0,
    },
]

# ==============================================================================
# 2. EXTRACCIÓN DE DAYMET V4 (API REST - PÍXEL ÚNICO)
# ==============================================================================
def descargar_daymet(lat: float, lon: float, start: str, end: str) -> tuple[pd.DataFrame, float | None]:
    """
    Descarga tmin y tmax diarios desde la API REST de Daymet (resolución 1 km).
    Devuelve un DataFrame con fechas y la elevación (m) del píxel de Daymet.
    """
    url = "https://daymet.ornl.gov/single-pixel/api/data"
    params = {
        "lat": lat,
        "lon": lon,
        "vars": "tmax,tmin",
        "start": start,
        "end": end,
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()

    lineas = resp.text.splitlines()
    elevacion_m = None
    indice_header = None

    for i, linea in enumerate(lineas):
        if linea.lower().startswith("elevation:"):
            partes = linea.split(":")[1].strip().split()
            try:
                elevacion_m = float(partes[0])
            except ValueError:
                elevacion_m = None
        if linea.startswith("year,yday"):
            indice_header = i
            break

    if indice_header is None:
        raise ValueError("No se encontró el encabezado 'year,yday' en la respuesta de Daymet.")

    df = pd.read_csv(io.StringIO("\n".join(lineas[indice_header:])))

    col_map = {}
    for c in df.columns:
        c_low = c.strip().lower()
        if c_low.startswith("tmax"):
            col_map[c] = "daymet_tmax"
        elif c_low.startswith("tmin"):
            col_map[c] = "daymet_tmin"
    df = df.rename(columns=col_map)

    df["fecha"] = pd.to_datetime(
        df["year"].astype(int).astype(str) + df["yday"].astype(int).astype(str).str.zfill(3),
        format="%Y%j",
    ).dt.strftime("%Y-%m-%d")

    return df[["fecha", "daymet_tmin", "daymet_tmax"]], elevacion_m


# ==============================================================================
# 3A. EXTRACCIÓN DE CHIRTS-DAILY V1.0 VÍA GOOGLE EARTH ENGINE (RECOMENDADO)
# ==============================================================================
def extraer_chirts_gee(
    lat: float,
    lon: float,
    start: str,
    end: str,
    gee_project: str | None = None,
) -> pd.DataFrame:
    """
    Extrae tmin y tmax diarios de UCSB-CHG/CHIRTS/DAILY (resolución ~5.5 km) en GEE.
    La primera vez que lo ejecutes en tu entorno, corre ee.Authenticate().
    """
    import ee

    try:
        ee.Initialize(project=gee_project) if gee_project else ee.Initialize()
    except Exception:
        ee.Authenticate()
        ee.Initialize(project=gee_project) if gee_project else ee.Initialize()

    punto = ee.Geometry.Point([lon, lat])
    end_exclusivo = (datetime.strptime(end, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")

    coleccion = (
        ee.ImageCollection("UCSB-CHG/CHIRTS/DAILY")
        .filterDate(start, end_exclusivo)
        .select(["minimum_temperature", "maximum_temperature"])
    )

    def muestrear_imagen(img):
        vals = img.reduceRegion(
            reducer=ee.Reducer.first(),
            geometry=punto,
            scale=5566,
        )
        return ee.Feature(
            None,
            {
                "fecha": img.date().format("YYYY-MM-dd"),
                "chirts_tmin": vals.get("minimum_temperature"),
                "chirts_tmax": vals.get("maximum_temperature"),
            },
        )

    features = coleccion.map(muestrear_imagen).getInfo()["features"]
    registros = [f["properties"] for f in features]
    return pd.DataFrame(registros)


# ==============================================================================
# 3B. ALTERNATIVA LOCAL: EXTRAER CHIRTS-DAILY DESDE ARCHIVOS NETCDF DE UCSB
# ==============================================================================
def extraer_chirts_netcdf(
    ruta_tmin_nc: str,
    ruta_tmax_nc: str,
    lat: float,
    lon: float,
    start: str,
    end: str,
) -> pd.DataFrame:
    """
    Alternativa si descargaste Tmin.YYYY.nc y Tmax.YYYY.nc desde
    http://data.chc.ucsb.edu/products/CHIRTSdaily/
    """
    import xarray as xr

    def _leer_var(ruta: str, nombre_salida: str) -> pd.DataFrame:
        with xr.open_dataset(ruta) as ds:
            lat_dim = "latitude" if "latitude" in ds.coords else "lat"
            lon_dim = "longitude" if "longitude" in ds.coords else "lon"
            var_name = list(ds.data_vars)[0]

            serie = (
                ds[var_name]
                .sel({lat_dim: lat, lon_dim: lon}, method="nearest")
                .sel(time=slice(start, end))
                .to_dataframe()
                .reset_index()
            )
            serie["fecha"] = pd.to_datetime(serie["time"]).dt.strftime("%Y-%m-%d")
            return serie[["fecha", var_name]].rename(columns={var_name: nombre_salida})

    df_min = _leer_var(ruta_tmin_nc, "chirts_tmin")
    df_max = _leer_var(ruta_tmax_nc, "chirts_tmax")
    return pd.merge(df_min, df_max, on="fecha", how="outer")


# ==============================================================================
# 4. EJECUCIÓN PRINCIPAL Y TABLA COMPARATIVA
# ==============================================================================
def ejecutar_auditoria(usar_gee: bool = True, gee_project: str | None = None) -> pd.DataFrame:
    resultados = []

    for ev in EVENTOS:
        print(f"Consultando {ev['nombre']} ({ev['estacion_id']}) [{ev['ventana_inicio']} a {ev['ventana_fin']}]...")

        df_daymet, elev_daymet = descargar_daymet(
            lat=ev["lat"],
            lon=ev["lon"],
            start=ev["ventana_inicio"],
            end=ev["ventana_fin"],
        )

        if usar_gee:
            df_chirts = extraer_chirts_gee(
                lat=ev["lat"],
                lon=ev["lon"],
                start=ev["ventana_inicio"],
                end=ev["ventana_fin"],
                gee_project=gee_project,
            )
            df = pd.merge(df_daymet, df_chirts, on="fecha", how="outer")
        else:
            df = df_daymet.copy()
            df["chirts_tmin"] = pd.NA
            df["chirts_tmax"] = pd.NA

        df.insert(0, "estacion_id", ev["estacion_id"])
        df.insert(1, "nombre", ev["nombre"])
        df["elev_daymet_m"] = elev_daymet
        df["es_fecha_dudosa"] = df["fecha"] == ev["fecha_objetivo"]
        df["smn_var"] = ev["variable_smn"]
        df["smn_valor_reportado"] = df["fecha"].apply(
            lambda f: ev["valor_smn"] if f == ev["fecha_objetivo"] else pd.NA
        )

        resultados.append(df)

    tabla_final = pd.concat(resultados, ignore_index=True)
    tabla_final.to_csv("auditoria_extremos_veracruz.csv", index=False)
    return tabla_final


if __name__ == "__main__":
    # Sustituye con el ID de tu proyecto de Google Cloud (ej. "ee-tu-usuario").
    # Si solo quieres correr Daymet primero sin GEE, cambia a usar_gee=False.
    df_auditoria = ejecutar_auditoria(usar_gee=True, gee_project="TU-PROYECTO-GEE")
    print("\n--- RESULTADOS DE AUDITORÍA ---")
    print(df_auditoria.to_string(index=False))
```

### Cómo interpretar el CSV generado

1.  **Compara `elev_daymet_m` contra la altitud oficial de la estación SMN:** Si hay más de 200–300 metros de diferencia entre el píxel de 1 km de Daymet y la estación (frecuente en barrancas de Altotonga y Atzalan), aplica un ajuste aproximado por gradiente térmico vertical ($\approx -0.65\ ^\circ\text{C}$ por cada 100 m adicionales de altitud) antes de declarar un registro como error.
2.  **Evalúa convergencia vs. divergencia:**
    *   Si **CHIRTS-daily** (satelital + ERA5) y **Daymet** coinciden en un rango lejano al del SMN durante toda la ventana de $\pm 3$ días, tienes respaldo sólido para marcar el dato como *outlier* de captura.
    *   Si **Daymet** se acerca al extremo del SMN pero **CHIRTS-daily** no, es señal de que Daymet heredó la observación anómala vía GHCN-Daily.
3.  **Prueba rápida sin GEE:** Cambia `usar_gee=False` en la última sección para bajar primero únicamente las series de Daymet vía API REST.