# Costos y evidencia para el plan de acción (Fase 5)

**Fecha de consulta:** 6 de diciembre de 2026 (sesiones 9 a 11)
**Estado:** todas las medidas tienen costo con fuente leída, salvo la alerta temprana, que usa como aproximación el costo por técnico de la SADER. Los valores que entran al cálculo están en `outputs/fase5/parametros_costos.csv`.

**Cómo leer la columna "Verificación":**
- **Leído:** la cifra se leyó en el texto del documento.
- **Buscador:** solo apareció en el resumen de una búsqueda. No se usa en un cálculo hasta abrir la fuente.

---

## 1. Renovación o establecimiento del cafetal

| Costo por ha | Precios de | Lugar y sistema | Fuente | Verificación |
|---|---|---|---|---|
| **74,749 pesos** | 2025 | Córdoba, Veracruz (temporal). Preparación 11,655; siembra 40,222; fertilización 12,985; labores culturales 4,725; plagas y malezas 2,678; diversos 2,484. No incluye cosecha | FIRA, Agrocostos, citado en [Robles Berlanga, nov. 2025](https://lists.sfu.ca/REDERAM/cache/22836/3.pdf), p. 43 del PDF | Leído; los renglones suman el total. La tabla no escribe la unidad: se toma por hectárea porque así reporta Agrocostos |
| **45,660 pesos** | Ciclo 2018-2019 | Huatusco, cafetal renovado con variedades tolerantes a roya ("necesidad de inversión") | [Ayala Montejo et al., 2021](https://cienciasagricolas.inifap.gob.mx/index.php/agricolas/article/download/2377/3995), cuadro 2 | Leído. Un solo caso de estudio |
| **33,950 pesos** (24,628 a 38,675) | 2020 | Ixhuatlán del Café, convencional, 2,289 plantas/ha | [Rodríguez-Padrón et al., 2026](https://doi.org/10.30973/aap/2026.12.0121014), anexo 2 | Leído. Tres productores |
| **30,282 pesos** (22,905 a 43,950) | 2020 | Ixhuatlán del Café, orgánico bajo sombra, 2,133 plantas/ha. Incluye establecer la sombra | Misma fuente, anexo 2 | Leído. Tres productores |
| 4,360 dólares | Sin definir | Esquipulas, Guatemala, híbridos F1 (proyecto ESCALAR) | [CATIE, 2026](https://www.catie.ac.cr/en/2026/06/18/primeras-cosechas-de-hibridos-f1-de-cafe-abren-una-nueva-ruta-para-la-caficultura-resiliente-en-el-corredor-seco-de-centroamerica/) | Buscador |

Los costos de 2018 a 2020 hay que pasarlos a pesos de 2025 con el mismo deflactor que ya usa el proyecto para el precio medio rural.

**Parámetros para el flujo de la renovación (leídos):**

- **Curva de producción** (Rodríguez-Padrón et al., 2026): en orgánico, 50% del rendimiento pleno en el año 2, 60% en el 3, 70% en el 4, 80% en el 5, 90% en el 6 y 100% del 7 al 15. En convencional empieza con 60% en el año 3.
- **Vida útil supuesta:** 15 años (Rodríguez-Padrón et al.); 30 años en Ayala Montejo et al.
- **Rentabilidad publicada con tasa de 10%:** TIR de 17% en convencional y 15% en orgánico, con recuperación en unos 7 años (Rodríguez-Padrón et al., cuadro 1). Relación beneficio/costo de 1.30 para el cafetal renovado, 1.06 para el de podas y limpias severas y 0.96 para el abandonado, a 30 años (Ayala Montejo et al., cuadro 2).
- **Consecuencia para el plan:** la renovación se recupera hacia el año 7, así que a 5 años es probable que su beneficio/costo salga menor que 1. Además, durante los primeros 2 años no hay cosecha, y esa pérdida se tiene que restar.

## 2. Costo anual de producción (referencia)

| Costo por ha y ciclo | Precios de | Sistema | Fuente | Verificación |
|---|---|---|---|---|
| 43,565 pesos, con 7,974 kg/ha de cereza | 2020 | Convencional, Ixhuatlán del Café. Cosecha 19,936; fertilización 6,465; malezas 5,580; poda 1,993 | Rodríguez-Padrón et al., anexo 1 | Leído |
| 21,851 pesos, con 3,244 kg/ha de cereza | 2020 | Orgánico bajo sombra. Cosecha 8,111; poda de café y sombra 3,483; malezas 3,350; fertilización 3,090 | Misma fuente | Leído |

- De ahí sale un **costo de cosecha de 2.50 pesos por kg de cereza** en los dos sistemas (19,936/7,974 y 8,111/3,244), a precios de 2020. Hay que restarlo del valor de cada tonelada adicional.
- Los productores de ese estudio rinden mucho más que el promedio del estado (1.84 t/ha en 2019-2025), y los autores advierten que pueden ser sobresalientes.

## 3. Sombra y sistemas agroforestales

**Costo (leído).** [Reglas de operación 2026 de CONAFOR](https://sidof.segob.gob.mx/notas/docFuente/5778365), DOF del 16 de enero de 2026, leídas completas en la [copia del gobierno de Guerrero](https://www.guerrero.gob.mx/wp-content/uploads/2026/03/21.-Desarrollo-Forestal-Sustentable-para-el-Bienestar.pdf), anexo técnico del componente II:

| Concepto | Monto | Condiciones |
|---|---|---|
| PFC.2 Plantaciones agroforestales | 15,800 $/ha de actividades + 1,500 $/ha de asistencia técnica + 10,000 $ por la constancia | Mínimo 550 árboles/ha, de 5 a 20 ha |
| PFC.3 Cultivo de plantaciones | 5,800 $/ha + 800 $/ha de asistencia | Plantación ya establecida |

- Los montos cubren los costos "de manera parcial", así que el costo real es mayor.
- **Corrección a la sesión 9:** los 50,000 pesos por ha en 5 años son del concepto RF.1, Restauración Forestal, y no de los sistemas agroforestales. No se usan.
- PFC.2 sale en 31.5 $ por árbol. Con Inga a 8 x 6 m (208 árboles/ha, López-García et al., 2016) serían 6,543 $/ha.
- Las especies elegibles de las convocatorias son maderables. Otra especie necesita justificación técnica.

**Efecto (leído en la página del artículo).**

- [Metaanálisis de Frontiers in Climate, 2025](https://www.frontiersin.org/articles/10.3389/fclim.2025.1699037): la agroforestería reduce los momios de pérdida de rendimiento por clima (OR 0.67, IC 0.56 a 0.80) y baja de 2 a 4 °C la temperatura del dosel. La sombra de 30% a 60% es la mejor; la densa baja el rendimiento. Los propios autores llaman inverosímil a su heterogeneidad de 0%, así que es evidencia débil.
- [Koutouleas et al., 2022](https://link.springer.com/article/10.1007/s13593-022-00788-2): en 18 cultivares la respuesta a la sombra es neutra, de U invertida o decreciente (leído en el resumen).
- 66% de los productores encuestados por la OIC ya tiene más de 40% de sombra (leído; fuente en la sección 4).

## 4. Asistencia técnica

**Costo (leído).**

- **3,156 $ por productor y año:** 540 millones de acompañamiento técnico en las [reglas 2026 de Producción para el Bienestar](https://sidof.segob.gob.mx/notas/docFuente/5777639) (art. 10) entre 171,116 productores atendidos al 30 de junio de 2026, según el [avance del programa sectorial de la SADER](https://www.gob.mx/cms/uploads/attachment/file/1101282/08-PS-SADER.pdf). Es una división nuestra: el presupuesto es de 2026 y el conteo va desde la publicación del programa sectorial, así que es aproximada.
- Con los mismos datos, 1,216 técnicos: 444,000 $ por técnico y año, y 141 productores por técnico. En café se atendió a 23,485 productores en 607 escuelas de campo en todo el país.
- Referencia externa: 70.5 dólares por productor en Uganda.

**Efecto (leído).**

| Fuente | Resultado |
|---|---|
| [Hoffmann et al., 2024, IFPRI](https://cgspace.cgiar.org/server/api/core/bitstreams/0eff747f-5118-417a-b378-3fa53bb7d306/content), experimento en Uganda | Rendimiento +7.3% en conjunto: +4.1% con HRNS y +10.5% con TechnoServe. El efecto baja 7.3% al año. Sin efecto significativo en ingresos reportados |
| [Duflo et al., Ruanda](https://www.povertyactionlab.org/evaluation/technology-adoption-and-diffusion-through-social-networks-among-coffee-farmers-rwanda), experimento con 1,594 cafetaleros | No aumentó el rendimiento ni el ingreso neto |
| [OIC, México, 2024](https://ico.org/global-knowledge-hub/wp-content/uploads/2026/06/Mexico_Coffee-Value-Chain-Study_.pdf), encuesta de 4 estados (883 de muestra) | Sin efecto directo de la capacitación. Sí se asocian la fertilización, la poda, la densidad (1% más de plantas, 0.37% más de rendimiento) y las plantas en edad productiva (0.33%) |
| Nuestra Fase 4 | El factor de tecnificación y asistencia no se asocia con el rendimiento (+0.8%, p = 1) |

62% de las plantaciones del país no tiene asistencia técnica (Robles Berlanga, 2025; leído).

**Costo de producir más (leído, OIC).** Del quintil 3 al 5 de eficiencia el rendimiento sube 102% y el costo por quintal baja 15%. Equivale a 6.6 $ de 2025 por kg de cereza adicional. Con Rodríguez-Padrón et al. sale 6.0 (3.27 de cosecha y 2.74 de mantenimiento). Las dos fuentes coinciden: **de los 7.89 $ que paga el SIAP por kilo quedan unos 1.9 $**.

## 5. Alerta temprana y seguro

- **No se encontró una tarifa específica de café.** Se usa la del seguro agrícola en general.
- [Programa de Aseguramiento Agropecuario, 2.º trimestre de 2020](https://www.gob.mx/cms/uploads/attachment/file/565234/INFORME_PAA_2DO_TRIM_2020__1_.pdf) (leído): en el 2.º trimestre de 2019, 764.1 millones de primas sobre 14,284.1 millones asegurados, es decir **5.35%**. En 2020, 2.84% (año con la operación casi detenida). "Perennes y otros" en 2020: 873 $/ha, pero es sobre todo teca.
- [Reglas del programa, 2020](https://sidof.segob.gob.mx/notas/docFuente/5583072) (leído): subsidio de 20% de la prima con tope de 450 $/ha para cultivos no básicos en la región de Veracruz. No se verificó si el subsidio sigue vigente.
- **Contraste propio:** con nuestros datos de 2006-2025 y un deducible de 15%, el pago esperado es 5.42% del valor, casi igual a la tarifa. Depende del periodo: 8.05% con 2006-2018 (roya) y 0.56% con 2019-2025.
- **Alerta temprana:** sin costo publicado. Se aproxima con el costo por técnico de la SADER (444,000 $ al año). La parte de la pérdida que evitaría es supuesto, nivel C.

## 6. Comercialización

- **Sobreprecio por vender organizado (leído, OIC 2024):** las cooperativas, exportadores y procesadores pagan de 10% a 12% más que el intermediario local. El café certificado se paga de 6% a 7% más y el beneficiado húmedo cerca de 8% más. Solo 17% de los productores está organizado.
- **Costo (leído):** [reglas de Comercio Justo 2026](https://sidof.segob.gob.mx/notas/docFuente/5777819), art. 8: para café, hasta 1,500,000 $ para grupos de mínimo 50 productores, para infraestructura y vinculación comercial.
- **Premio orgánico en parcela:** 8.5 contra 7.0 pesos por kg de cereza, 21% más (2020; Rodríguez-Padrón et al.; leído). Va con rendimientos de menos de la mitad.
- **Aviso sobre el precio:** la encuesta de la OIC da 13 $ por kg de cereza en 2021/22 y el SIAP 7.56 $ en 2022 para Veracruz. La encuesta es de cuatro estados. Se usa el SIAP y el otro precio va como sensibilidad.
- **Premio por denominación de origen o especialidad:** sin estudio formal.
- **Denominación de origen Café Veracruz (leído):** declarada en 2000. La Entidad Mexicana de Acreditación suspendió a su Consejo Regulador desde el 26 de septiembre de 2011, según consulta de los autores en abril de 2023. En sus primeros años registró a 2,500 productores de más de 90 mil posibles. En 2022 el gobierno estatal empezó a reactivarla por regiones ([Pérez-Akaki y Bautista, 2023](https://recyt.fecyt.es/index.php/encrucijadas/article/view/96429)). No se encontró una fuente oficial del IMPI sobre su situación en 2026.
- **Barreras para usarla (leído en el resumen):** en 93 productores, falta de información (27.9%), dificultad para organizarse (25.8%) y costo (24.7%) ([Flores Báez et al., 2026](https://ciencialatina.org/index.php/cienciala/article/view/24210)).

## 7. Focalización de Producción para el Bienestar

- **7,300 pesos por productor de café** con hasta 20 ha de temporal en 2026 (leído, [reglas 2026](https://sidof.segob.gob.mx/notas/docFuente/5777639), art. 10). La [modificación de abril de 2026](https://sidof.segob.gob.mx/notas/docFuente/5786092) sube el mínimo general a 7,300 pesos.
- No se tiene el padrón de beneficiarios de café de Veracruz.

## 8. Tasa social de descuento

- **10% real.** Lo respaldan la [auditoría de la ASF, Cuenta Pública 2020](https://www.asf.gob.mx/Trans/Informes/IR2020c/Documentos/Auditorias/2020_0024_a.pdf), que habla de la tasa vigente de 10%, y el [estudio de estimación de mayo de 2022](https://www.gob.mx/cms/uploads/attachment/file/978693/Estimacion_de_la_TSD_Mexico_Mayo_2022.pdf), que recomienda mantenerla. La auditoría solo se vio en el buscador. **El estudio ya se leyó** (6 de diciembre de 2026, sesión 14): estima 10.9% y recomienda que la tasa "se mantenga" en 10%, en el resumen ejecutivo.
- No se encontró un documento posterior a 2022 que la cambie ni que la confirme. Los lineamientos del DOF de 2008 y 2009 decían 12%, así que no hay que citarlos para el 10%.

---

## 9. Rendimiento de las variedades tolerantes

[López-García et al., 2016](https://www.redalyc.org/pdf/610/61046936015.pdf), cuadro 2 (leído). Ensayo en Zentla, Veracruz, a 800 m, con sombra de Inga. Kilos de cereza por planta en cinco cosechas (1998 a 2003):

| Variedad | kg/planta |
|---|---|
| Colombia Brote Café y Brote Verde (tolerantes a roya) | 23.2 y 22.5 |
| Caturra Rojo | 22.6 |
| Typica (tres selecciones) | 17.9, 20.1 y 15.2 |
| Oro Azteca (tolerante) | 17.1 |

- Las Colombia rinden 29% más por planta que las Typica; la Oro Azteca, 4% menos. **La ganancia depende de la variedad, no de que sea tolerante.**
- Es una parcela experimental: no sirve para el nivel de t/ha.
- Según el buscador, Costa Rica 95 y Oro Azteca están perdiendo la resistencia a la roya. Falta leerlo en su fuente.

## 10. Carbono en los cafetales (mitigación, P5)

[Valdés-Velarde et al., 2022](https://doi.org/10.29312/remexca.v13i28.3283), cuadro 4 (leído). Huatusco, Ixhuatlán del Café y Zentla. Carbono total en Mg/ha (biomasa y suelo de 0 a 60 cm):

| Sistema | Carbono total | Suelo |
|---|---|---|
| Bosque mesófilo | 564.6 | 108.0 |
| Café con sombra especializada (tres sistemas) | 477.5, 293.7 y 108.0 | 103.8, 61.9 y 62.1 |
| Café a pleno sol (dos sistemas) | 203.1 y 146.7 | 79.1 y 85.6 |
| Potrero | 99.0 | 95.9 |

- Es un solo sitio por sistema, con cuatro unidades de muestreo de 100 m². Sirve para el orden de magnitud, no para un promedio del estado.
- El resumen del artículo dice que el menor total es de un cafetal (108), pero su propio cuadro 4 da 99 para el potrero. Se usa el cuadro.

---

## Lo que no se encontró

1. Tarifa del seguro específica de café.
2. Costo de operar una alerta temprana.
3. Rendimiento por ha de Marsellesa, Sarchimor o híbridos F1 en Veracruz. La Agenda Técnica del INIFAP pesa más de 10 MB y no se pudo abrir.
4. Sobreprecio por denominación de origen y su situación legal en 2026.
5. Resuelto: la tasa de 10% (sección 8) ya se leyó en el estudio de la SHCP.

Regla del PRD (sección 7.3): si un costo no tiene fuente, se marca como supuesto y la recomendación baja a nivel C.
