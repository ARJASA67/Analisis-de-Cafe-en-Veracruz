# Prompt de investigación para otro LLM

Copiar desde la línea de guiones hacia abajo y pegarlo en un LLM con búsqueda web (modo de investigación profunda si lo tiene). Las respuestas se revisan aquí antes de usarlas: nada entra al proyecto sin descargarse, registrarse en `data/raw/MANIFIESTO.csv` y verificarse.

Contexto de por qué se pide cada cosa: `docs/fases/REVISION_MANUAL_FASE_2.md` (puntos C1, C2, D3 y B1).

---

Necesito localizar fuentes de datos públicas para un proyecto escolar de estadística sobre el café de Veracruz, México. La unidad de análisis es el municipio por año, 2003-2025. Busca en la web y entrégame **solo fuentes que existan y se puedan descargar hoy**. No inventes enlaces: si no encuentras algo, dilo.

## Lo que ya tengo y no necesito

- Base histórica de CENAPRED 2000-2024 (Excel con municipios afectados en texto libre).
- Declaratorias de emergencia y desastre de la CNPC en datos.gob.mx, solo 2018-2025.
- Texto del DOF de las declaratorias en Veracruz de Dean 2007, Karl y Matthew 2010, Arlene 2011, Ernesto 2012 y Katia 2017.
- Clima mensual TerraClimate, estaciones diarias del SMN y ERA5 por la API de Open-Meteo.
- Ya probé y **no funcionan**: el conjunto "municipios con declaratoria de emergencia y/o desastre 1992-2018" de CENAPRED en historico.datos.gob.mx, el conjunto de FONDEN en datos.gob.mx y la Plataforma Estados y Municipios de cambioclimatico.gob.mx (solo trae montos de FONDEN por estado, sin municipios).

## Lo que busco

### 1. Declaratorias de emergencia y desastre por municipio, 1999-2018

Una base con una fila por declaratoria (o por municipio declarado) que cubra Veracruz entre 1999 y 2018: fecha, tipo (emergencia, desastre o contingencia climatológica), fenómeno y lista de municipios. Candidatos a revisar: copias del conjunto de CENAPRED en otros portales (Internet Archive / Wayback Machine, repositorios de universidades, GitHub, Kaggle, Zenodo), el Atlas Nacional de Riesgos, el SINAPROC, informes de la ASF sobre FONDEN que traigan anexos por municipio, y tesis o artículos que hayan armado la base y la publiquen.

### 2. Municipios afectados de tres huracanes en Veracruz

- **Stan, octubre de 2005.** El DOF publicó un decreto de beneficios fiscales el 2 de noviembre de 2005 "a los contribuyentes de las zonas afectadas" de Chiapas, Oaxaca, Puebla y Veracruz; busco la declaratoria de desastre (o el anexo del decreto) con la lista de municipios de Veracruz.
- **Barry, junio de 2013.**
- **Fernand, agosto de 2013.**

Para cada uno: la nota del DOF (fecha de publicación y liga a `dof.gob.mx/nota_detalle.php?codigo=...`) o el documento oficial que liste los municipios. Si no existe declaratoria para Veracruz, dilo con la evidencia.

### 3. Ubicación de los cafetales en Veracruz y modelo de elevación

Quiero calcular la altitud de la zona donde realmente hay café dentro de cada municipio (no la de la cabecera). Busco:

- Una capa de dónde está el café: polígonos o ráster (por ejemplo MapSPAM 2020 café arábica/robusta, uso de suelo y vegetación serie VII de INEGI, frontera agrícola del SIAP, padrón cafetalero georreferenciado de AMECAFÉ o de la Secretaría de Agricultura, mapas de cafetales de Veracruz de INECOL o de la Universidad Veracruzana).
- Un modelo digital de elevación que cubra Veracruz (INEGI Continuo de Elevaciones Mexicano 3.0, Copernicus GLO-30/GLO-90, SRTM).

Prioriza lo que se pueda bajar sin pedir acceso o con registro gratuito. Para el café, di la resolución espacial y el año de referencia.

### 4. Temperatura diaria alternativa para validar extremos del SMN

Necesito comprobar tres registros diarios dudosos de estaciones del SMN en Veracruz: Altotonga (estación 30008) del 28 y 29 de diciembre de 2004 con −7 °C; Atzalan (30012) del 6 de noviembre de 2010 con −4 °C; y San Juanillo, Acayucan (30148), del 19 de abril de 2013 con 48 °C de máxima. Busco fuentes diarias independientes del SMN que cubran esos días: CLICOM procesado por CICESE, Daymet (cubre México), CHIRTS-daily, observatorios meteorológicos de la UV, estaciones de la red de CONAGUA (EMAS) o notas periodísticas o boletines del SMN de esos días que mencionen heladas o calor extremo en esas zonas.

## Formato de la respuesta

Para cada fuente que encuentres, una tabla o lista con:

1. Nombre de la fuente e institución.
2. URL **directa** de descarga (no solo la página de inicio) y si pide registro.
3. Formato (CSV, XLSX, SHP, GeoTIFF, PDF…) y tamaño aproximado.
4. Cobertura temporal y espacial; para listas de municipios, cuántos municipios de Veracruz trae.
5. Cómo verificar que es la buena (qué columna, página o dato revisar).
6. Nivel de confianza (alto, medio, bajo) y por qué.

Al final, separa lo que **sí encontraste con liga verificada** de lo que **solo sospechas que existe**.

---

## Respuesta (sesión 4)

La respuesta del otro LLM está en [INVESTIGACION_FUENTES_LLM_sesion4.md](INVESTIGACION_FUENTES_LLM_sesion4.md). Lo que se usó:

1. **Declaratorias:** sirvió la app del Sistema de Consulta de Declaratorias (2000-2024), que se baja por municipio con `08_eventos.py`. No hay base de 1999, que de todos modos está fuera del periodo.
2. **Stan, Barry y Fernand:** sus cifras del DOF (76; 50 + 5; 37) coinciden con el Sistema de Consulta, así que no hizo falta capturar esos DOF a mano.
3. **Café y elevación:**
   - Se eligió MapSPAM 2020, pero Dataverse pide un guestbook, así que se baja a mano.
   - Para la elevación se usó Copernicus GLO-90 en vez de GLO-30 o el CEM, porque MapSPAM tiene celdas de ~9 km y 90 m sobra.
4. **Extremos SMN:**
   - Se usó Daymet (API de píxel único, sin registro); su script es la base.
   - CHIRTS (que requiere GEE o archivos globales) no se usó, porque ERA5 + Daymet + las declaratorias ya bastan.
   - Su "evidencia" de Altotonga (frente frío 23, DOF del 17-ene-2005) no se verificó; en su lugar se usó la declaratoria del Sistema de Consulta.
