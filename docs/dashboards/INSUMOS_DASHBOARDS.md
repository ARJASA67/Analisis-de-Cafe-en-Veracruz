# Insumos para dashboards y storytelling

Café de Veracruz, 2003-2025. Cifras generales sacadas de lo ya procesado en las Fases 1-4. No se descargó nada nuevo.

- Script: `scripts/05_resultados/01_insumos_dashboards.py` (tarda unos 20 s).
- Salidas: `outputs/dashboards/` (13 archivos y 8 mapas).
- Periodo base de las fotos: 2019-2025 (G8). Universo: 99 municipios cafetaleros. Las series estatales usan todos los municipios que reportan al SIAP.
- Pesos reales de 2025. Producción en café cereza.

## 1. Cifras de portada (KPIs)

| Indicador | Valor |
|---|---|
| Municipios cafetaleros | 99 |
| Producción 2025 | 267,792 t |
| Producción media 2019-2025 | 243,272 t/año |
| Superficie cosechada 2025 | 143,513 ha |
| Rendimiento 2025 | 1.87 t/ha |
| Valor de la producción 2025 | 2,135 millones de pesos |
| Precio medio rural 2025 | 7,972 $/t de cereza |
| Unidades de producción de café (CA2022) | 91,593 |
| Producción por unidad | 2.7 t/año |
| Superficie media de café por unidad | 1.55 ha |

## 2. La historia en cinco actos

### Acto 1. El café es de muchos y de poca tierra
- Hay 91,593 unidades de producción con 1.55 ha de café en promedio. Es un cultivo de pequeños productores.
- Uno de cada cuatro productores tiene 65 años o más (24.9%). También una de cada cuatro unidades está a cargo de una mujer (24.0%). Un tercio de los productores es indígena (34.5%).
- Casi no hay apoyo técnico ni financiero: 5.6% recibió asistencia técnica y 4.5% obtuvo crédito.
- El problema que más se reporta son los costos altos de los insumos (87% de las unidades con problemas).

### Acto 2. Pocos municipios cargan con la mitad
- Tezonapa produce más que nadie: 21,283 t/año, el 8.8% del estado.
- 11 municipios hacen la mitad de la producción y 28 hacen el 80%. Los 10 primeros suman 49.1%.
- El DDR Fortín produce la mitad del café del estado (50.1%), seguido de Martínez de la Torre (22.2%) y Coatepec (19.3%).
- La zona alta central (49 municipios) aporta 61% de la producción.
- La franja de 600 a 900 m es la que más produce (39%). Arriba de 1,500 m casi no hay café (0.8%).
- El 99% de la diferencia de producción entre municipios se explica por la superficie, no por el rendimiento.

### Acto 3. La caída: la roya y una década perdida
- El pico fue 2004, con 396,692 t. El mínimo fue 2016, con 192,341 t: la mitad.
- Entre 2010-2012 y 2016-2018 la producción cayó 44.7%. Es el periodo de la roya.
- La superficie casi no cambió (+0.5% de 2003 a 2025). Lo que cayó fue el rendimiento: de 2.27 t/ha (2003-2012) a 1.76 t/ha (2016-2025).
- En 2016, el 81% de los municipios tuvo mala cosecha (rendimiento al menos 15% abajo de su promedio de los 5 años previos).
- Desde 2016 hubo recuperación: +39% a 2025. Aun así, 2025 está 22% abajo de 2003.

### Acto 4. El clima ya cambió
- La temperatura máxima media de la zona cafetalera pasó de 24.1 °C (1981-2010) a 25.2 °C (2016-2025): +1 °C.
- Sube 0.33 °C por década desde 1981. La máxima de primavera, la que más daña, sube 1.0 °C por década desde 2003.
- 2024 fue el año más caluroso de la serie (+1.8 °C sobre 1981-2010). Los cinco años más calurosos son de 2019 en adelante.
- La lluvia no muestra una tendencia clara (1,890 mm en 1981-2010) y una baja de 10% no daña el rendimiento en los modelos.
- El óptimo de Tmax media anual es 22.7 °C. 69 municipios, con 86% de la producción, ya están arriba.

### Acto 5. Lo que viene y cuánto cuesta
- Con +1 °C la producción baja entre 9.9% y 14.4%: de 189 a 277 millones de pesos al año.
- Con +2 °C baja entre 18.8% y 26.8%: de 360 a 514 millones al año.
- Para 2027, siguiendo la tendencia, se esperan de 260,500 a 264,800 t (de 1% a 2.6% menos que en 2025).
- Si cada municipio llegara al rendimiento del p75 de su tipología se producirían 36,600 t más, con un valor de 293 millones al año. Después de pagar la cosecha y el mantenimiento quedan 69 millones.
- La parte del precio internacional que recibe el productor bajó de 42% (2013-2019) a 31% (2020-2025).
- Mensaje final: producir más deja poco con el precio actual. Lo que mejor se paga es vender en grupos de 200 socios (1.89 pesos por cada peso a 10 años). Detalle en `docs/fases/FASE_5_Resultados_Interpretacion.md`.

## 3. Dashboards propuestos

### Dashboard 1. Panorama
- Tarjetas: producción, superficie, rendimiento, valor y unidades de producción (`kpis.json`).
- Línea de producción 2003-2025 con el pico y el mínimo marcados (`serie_estatal.csv`).
- Mapa de producción (`mapas/mapa_01_produccion.png` o `municipios_dashboard.geojson`).
- Barras de los 10 que más producen (`rankings.csv`, "Más producción").

### Dashboard 2. ¿En qué municipios rinde mejor y peor el café?
- Mapa de rendimiento y mapa de tipologías (`mapa_02`, `mapa_03`).
- Curva de Pareto: cuántos municipios hacen el 50% y el 80% (`concentracion_pareto.csv`).
- Barras por DDR, tipología y franja de altitud (`resumen_ddr.csv`, `resumen_tipologias.csv`, `resumen_franjas_altitud.csv`).
- Top y bottom de rendimiento, con 100 ha o más (`rankings.csv`).

### Dashboard 3. La caída y el clima
- Producción y rendimiento contra el porcentaje de municipios con mala cosecha (`serie_estatal.csv`).
- Franjas de anomalía de temperatura 1981-2025, estilo "warming stripes" (`clima_historico.csv`, columna `anom_tmax_media_anual`).
- Mapa del cambio de producción 2003-07 contra 2021-25 (`mapa_04`).
- Los que más crecieron y los que más cayeron (`rankings.csv`).
- Precio rural contra precio internacional del arábica (`serie_estatal.csv`; correlación 0.65).

### Dashboard 4. Quién produce
- Indicadores del productor con su rango municipal (`perfil_productor.csv`).
- Mapa de marginación (`mapa_06`).
- Comparación de las tres tipologías: altitud, % indígena, asistencia técnica, marginación y parcela media (`resumen_tipologias.csv`).

### Dashboard 5. Escenarios y presupuesto
- Barras con rango A-B para +1 °C, +2 °C, −10% de lluvia y 2027 (`escenarios_resumen.csv`).
- Mapa de pérdida con +1 °C y mapa de la brecha (`mapa_05`, `mapa_08`).
- Comparación final: pérdida por +1 °C (189-277 millones) contra la brecha de manejo (293 millones). Las dos son valor bruto; hay que poner junto a la brecha los 69 millones netos.

## 4. Tops y bottoms (2019-2025)

| Ranking | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Más producción (t/año) | Tezonapa 21,283 | Atzalan 14,926 | Zongolica 12,495 | Huatusco 12,173 | Coatepec 11,669 |
| Menos producción (t/año) | Oluta 6.6 | Apazapan 13.0 | Acayucan 16.3 | Papantla 17.1 | Sayula de Alemán 18.0 |
| Mejor rendimiento, ≥100 ha (t/ha) | Catemaco 3.06 | Tenochtitlán 2.90 | Yecuatla 2.82 | Atzacan 2.71 | Juchique de Ferrer 2.66 |
| Peor rendimiento, ≥100 ha (t/ha) | Texcatepec 1.26 | Ilamatlán 1.26 | Zacualpan 1.27 | Alto Lucero 1.30 | Zontecomatlán 1.30 |
| Más valor (millones $/año) | Tezonapa 166 | Atzalan 118 | Zongolica 98 | Huatusco 98 | Coatepec 96 |
| Más crecieron (%) | Hueyapan de Ocampo +108 | Tenochtitlán +75 | Soteapan +55 | Atzalan +54 | Filomeno Mata +31 |
| Más cayeron (%) | Ixtaczoquitlán −81 | Fortín −80 | Córdoba −77 | Jalcomulco −77 | Amatlán de los Reyes −76 |
| Más unidades de café (CA2022) | Zongolica 7,789 | Tezonapa 7,165 | Ixhuatlán del Café 4,170 | Atzalan 3,737 | Huatusco 3,647 |
| Más pérdida con +1 °C (millones $) | Tezonapa 24 | Atzalan 17 | Zongolica 14 | Huatusco 14 | Coatepec 14 |

`rankings.csv` trae el top 10 de cada uno y además "Más brecha" y "Rendimiento más inestable".

## 5. Promedios por grupo

| Grupo | Municipios | % de la producción | Rendimiento (t/ha) | Cambio 2003-07 a 2021-25 |
|---|---|---|---|---|
| Zona alta central | 49 | 61.0 | 1.88 | −31% |
| Sierra indígena de bajo manejo | 22 | 20.8 | 1.62 | −16% |
| Tierra baja tecnificada | 28 | 18.2 | 2.05 | −21% |
| < 600 m | 32 | 17.2 | 2.17 | −14% |
| 600-900 m | 18 | 39.3 | 1.77 | −18% |
| 900-1,200 m | 17 | 29.0 | 1.77 | −39% |
| 1,200-1,500 m | 23 | 13.7 | 1.89 | −31% |
| > 1,500 m | 9 | 0.8 | 1.65 | −26% |

Por DDR: Fortín 50.1% (1.78 t/ha, −31%), Martínez de la Torre 22.2% (2.23 t/ha, +14%), Coatepec 19.3% (1.67 t/ha, −42%), Jáltipan 3.4% (2.50 t/ha, +55%).

## 6. Mapas listos

En `outputs/dashboards/mapas/`: producción, rendimiento, tipologías, cambio de producción, pérdida con +1 °C, marginación, altitud y brecha. Para un mapa interactivo (Power BI, Tableau, Flourish o Plotly) usar `municipios_dashboard.geojson`, que trae todas las columnas de `municipios_dashboard.csv`.

## 7. Cuidados al presentar

- Los porcentajes del Censo Agropecuario 2022 son de todas las unidades agrícolas del municipio, no solo de las de café. Cada uno tiene su propia base (por ejemplo, asistencia técnica se mide sobre las unidades con tecnología).
- El precio del SIAP es de café cereza y el internacional es de café verde. No se comparan directo; se muestra su tendencia.
- La mala cosecha usa como base los 5 años previos. Después de 2019 casi no hay malas cosechas porque la base son los años de la roya.
- Los escenarios son de sensibilidad (superficie y precio fijos), no pronósticos. La proyección 2027 es una tendencia lineal.
- El rendimiento del DDR Fortín puede estar subestimado (diferencias con el CA2022; cinco de los diez municipios con peor rendimiento están ahí).
