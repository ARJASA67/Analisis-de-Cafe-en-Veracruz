# Fase 5. Resultados e interpretación

**Proyecto:** Café de Veracruz: productividad, clima y mercado ([PRD](../referencias/PRD_01_cafe_veracruz.md))
**Fecha de trabajo:** 6 de diciembre de 2026 (sesiones 9 a 11)
**Estado:** aprobada por Arturo el 6 de diciembre de 2026 (sesión 11); H1 a H8 decididas

---

## 1. Resumen de la fase

La fase responde las siete preguntas del PRD y calcula el costo y el beneficio de las medidas que propone su sección 7.

1. **El café de Veracruz tiene un problema de rendimiento y uno de precio, y el de precio pesa más.** Si los municipios rezagados alcanzaran la meta de su tipología se producirían 293 millones de pesos más al año, pero después de pagar la cosecha y el mantenimiento quedan 69. Si el productor recibiera la misma parte del precio internacional que en 2003-2007, ganaría unos 529 millones más al año.
2. **Con el precio del SIAP casi ninguna medida recupera su costo a 10 años.** La renovación recupera 22 centavos por peso, la asistencia técnica 28 y la sombra 6.
3. **Lo que sí se paga es vender en grupo, si el grupo es grande.** Con 200 socios da 1.89 pesos por peso a 10 años. Con 100 da 0.94.
4. **La alerta temprana cuesta poco y se paga si evita 0.84% de la pérdida por malas cosechas**, pero nadie ha medido ese efecto.
5. **El calor ya es un riesgo:** con +1 °C se perdería de 10% a 14% de la producción. Con la otra fuente de temperatura la estimación más baja es 7.5%. 86% del café está en municipios más cálidos que el óptimo.

Pesos de 2025, producción en café cereza y base 2019-2025 (G8), salvo donde se indique.

---

## 2. Qué se hizo y cómo se reproduce

| Paso | Script | Salidas |
|---|---|---|
| Insumos generales (sesión 8) | `01_insumos_dashboards.py` | `outputs/dashboards/` |
| Beneficio/costo de las medidas | `02_beneficio_costo.py` | `bc_medidas.csv`, `bc_sensibilidad.csv`, `bc_equilibrio.csv`, `plan_accion.csv`, `municipios_prioritarios.csv`, `precios_brecha.csv`, `parametros_costos.csv`, `beneficio_costo_resumen.json`, fig_01 y fig_02 |
| Tablas de P1 a P3 y P7 | `03_preguntas.py` | `preguntas_grupos.csv`, `preguntas_municipios.csv`, `preguntas_perfil.csv`, `preguntas_resumen.json`, fig_03 |

Los scripts están en `scripts/05_resultados/` y las salidas en `outputs/fase5/`. Los costos, con su fuente y si se leyeron en ella, están en [COSTOS_FASE_5.md](../referencias/COSTOS_FASE_5.md).

```powershell
python scripts/05_resultados/02_beneficio_costo.py
```

```powershell
python scripts/05_resultados/03_preguntas.py
```

Tardan unos 5 y 3 segundos. Necesitan las salidas de la Fase 4 y de `01_insumos_dashboards.py`.

---

## 3. Respuestas a las preguntas del PRD

Las siete preguntas del PRD se resumen en las tres que guían el reporte, la presentación y el video: ¿en qué municipios rinde mejor y peor el café, y por qué? (P1, P2 y P7); ¿cómo afecta el clima al rendimiento del café? (P4 y P5), y ¿en qué conviene invertir para producir y vender mejor el café? (P3 y P6).

**Rendimiento:** toneladas de café cereza que da cada hectárea cosechada.

### P1. ¿Qué zonas producen más café?

**Los municipios con más superficie, encabezados por Tezonapa.** Promedio anual 2019-2025:

| Municipio | Producción (t) | % del estado | Superficie (ha) | Rendimiento (t/ha) |
|---|---|---|---|---|
| Tezonapa | 21,283 | 8.8% | 15,043 | 1.41 |
| Atzalan | 14,926 | 6.1% | 8,188 | 1.82 |
| Zongolica | 12,495 | 5.1% | 6,142 | 2.03 |
| Huatusco | 12,173 | 5.0% | 6,503 | 1.87 |
| Coatepec | 11,669 | 4.8% | 7,290 | 1.60 |
| **Veracruz (99 municipios)** | **243,116** | **100%** | **131,889** | **1.84** |

- Diez municipios producen 49% del café y 28 producen 80%.
- La zona alta central (49 municipios) aporta 61%, la sierra indígena 21% y la tierra baja tecnificada 18%.
- El 99% de la diferencia de producción entre municipios viene de la superficie. Producir mucho no es producir bien: Tezonapa rinde 23% menos que el promedio.
- **Los que mejor rinden son otros.** Entre los de 100 ha o más: Catemaco (3.05 t/ha), Tenochtitlán (2.90), Yecuatla (2.82), Atzacan (2.71) y Juchique de Ferrer (2.65).

### P2. ¿Qué zonas producen menos café?

El PRD pide separar a los que producen poco por falta de superficie de los que rinden poco. Con 100 ha y el promedio estatal de 1.84 t/ha como cortes quedan cuatro grupos:

| Grupo | Municipios | % de la producción | Rendimiento (t/ha) | % de la brecha de rendimiento |
|---|---|---|---|---|
| Grande y rinde | 35 | 52.2% | 2.16 | 10.5% |
| **Grande y rinde poco** | **35** | **46.9%** | **1.58** | **89.0%** |
| Chico y rinde | 16 | 0.6% | 2.22 | 0.1% |
| Chico y rinde poco | 13 | 0.2% | 1.59 | 0.4% |

![Superficie contra rendimiento](../../outputs/fase5/figuras/fig_03_superficie_rendimiento.png)

- **Los que menos producen** son 29 municipios con menos de 100 ha y menos de 1% del café (Oluta, Apazapan, Acayucan, Papantla, Sayula de Alemán). Ahí el café es marginal y un programa no movería la producción del estado.
- **Los que peor rinden**, entre los de 100 ha o más, son Texcatepec, Ilamatlán, Zacualpan y Alto Lucero (de 1.26 a 1.30 t/ha). Los tres primeros están en la sierra de Huayacocotla.
- **El problema está en los 35 municipios grandes que rinden poco.** Tienen 89% de la brecha, es decir, de lo que falta para que cada municipio llegue al percentil 75 de su tipología (G13). Diez municipios concentran 64% de la brecha del estado; encabezan Tezonapa, Coatepec, Emiliano Zapata, Atzalan y Cosautlán de Carvajal.

### P3. ¿Cómo mejorar ambas?

**El margen de mejora existe, pero con el precio actual deja poco dinero.**

| Al año, si se cierra la brecha | Pesos por kg | Millones de pesos |
|---|---|---|
| Valor de 36,600 t más (+15%) | 7.89 (8.00 en los municipios con brecha) | 293 |
| Menos la cosecha | 3.27 | |
| Menos el mantenimiento que exige producir más | 2.74 | |
| **Queda al productor** | **1.89** | **69** |

(Los 69 millones usan el margen estatal de 1.89 pesos. Con los costos de la OIC, una fuente independiente, el costo de producir un kilo más es 6.58 pesos en lugar de 6.01, así que el margen sería menor.)

Qué se asocia con rendir más (asociación entre municipios, no prueba de causa):

- **Los 10 mejores contra los 10 peores:** usan fertilizante 51% contra 27% de las unidades (p = 0.04). La semilla mejorada también es más común (32% contra 16%), aunque no es concluyente (p = 0.08).
- **Las podas:** tienen la correlación más alta con el rendimiento entre las variables del censo (Spearman de 0.37, Fase 2). El factor de manejo solo sale significativo en la regresión robusta.
- **La OIC encuentra lo mismo** en su encuesta de México: pesan la fertilización, la poda, la densidad y la edad de las plantas, no la capacitación por sí sola.

**Para cada grupo:**

- **Grande y rinde poco:** manejo básico (poda, fertilización, reposición de plantas viejas), primero como piloto en los seis municipios de la medida 3.
- **Grande y rinde:** su ganancia está en el precio, es decir, en la venta organizada (medida 5).
- **Chicos:** no se justifica un programa propio. Pueden entrar a los grupos de venta de sus vecinos.

### P4. ¿Cómo está afectando el cambio climático la producción?

Reformulada como pide el PRD: cuánto rendimiento se pierde por cada grado y cómo han cambiado esas variables. **No se atribuye una pérdida al cambio climático de origen humano.**

**Qué ha cambiado** (zona cafetalera, 1981-2025):

| Variable | Tendencia por década | IC 95% |
|---|---|---|
| Temperatura máxima media | +0.33 °C | 0.25 a 0.41 |
| Temperatura mínima media | +0.18 °C | 0.11 a 0.25 |
| Déficit hídrico | +21 mm | 9 a 33 |
| Lluvia anual | −37 mm, no significativa (p = 0.24) | −99 a +25 |

**Cuánto cuesta:**

- **Cada grado más en el mes más caluroso de primavera se asocia con 8.6% menos rendimiento** (IC 95% de −13.7 a −3.2). Es evidencia de una sola fuente: con ERA5-Land el efecto es de −3.4% y no es significativo.
- **Arriba de 22.7 °C de máxima media anual el rendimiento baja** (IC 95% de 19.1 a 23.9; con ERA5-Land, 22.4 °C). Hay 69 municipios arriba, con 86% de la producción.
- **Menos lluvia en un año no baja el rendimiento**, pero las zonas con más agua disponible rinden 9.9% más por cada desviación estándar (IC 95% de 4.6 a 15.4).

| Escenario | Cambio en la producción | Pérdida al año (millones $) | Con ERA5-Land |
|---|---|---|---|
| +1 °C | −9.9% (−28.7 a +9.0) a −14.4% (−25.7 a −3.2) | 189 a 277 | −7.5% a −9.6% (144 a 184) |
| +2 °C | −18.8% (−52.7 a +15.2) a −26.8% (−46.0 a −7.6) | 360 a 514 | −14.4% a −18.3% (277 a 351) |
| −10% de lluvia | +0.1% (−3.1 a +3.3) a +2.7% (−1.4 a +6.7) | sin pérdida | −0.7% a +2.8% (0 a 13) |

- Las cuatro estimaciones de +1 °C son pérdidas, pero solo una es significativa (modelo A con TerraClimate).
- **Cuándo:** +1 °C sobre la base 2019-2025 llegaría entre 2032 (si sigue la tendencia) y 2049 (RCP 8.5); +2 °C, entre 2041 y 2066 (G16).
- **Aparte del calentamiento, las malas cosechas ya cuestan 181 millones al año** en promedio con los años 2006-2025. El dato depende del periodo: 263 con los años de la roya y 31 desde 2019.
- **La roya pesó más que el clima de cada año.** La producción cayó 46% de 2014 a 2016 y en 2025 sigue 22% abajo de 2003 con la misma superficie. El clima del año explica solo 2.2% de la variación del rendimiento dentro del municipio.

### P5. ¿Cómo reducirlo o frenarlo?

Veracruz no puede frenar el calentamiento global. Se separa en dos:

**Adaptación (lo que reduce el daño):**

- **Sombra.** Es la respuesta directa al calor: un metaanálisis encuentra de 2 a 4 °C menos en el dosel y menos pérdidas por clima (razón de momios de 0.67, IC de 0.56 a 0.80), aunque sus autores dudan de su propia heterogeneidad. La mejor es de 30% a 60%; la densa baja el rendimiento.
- **66% de los productores ya tiene más de 40% de sombra**, así que la medida es para el otro tercio.
- **Variedades tolerantes a la roya.** Sirven si además producen: en Zentla, las Colombia dieron 29% más por planta que las Typica y la Oro Azteca 4% menos.
- **Agua y suelo.** La disponibilidad de agua es el único factor robusto del rendimiento entre municipios. No se costeó ninguna medida de conservación de agua porque no se buscó un costo con fuente.

**Mitigación local (solo con literatura, nivel B):** en Huatusco, Ixhuatlán del Café y Zentla se midió el carbono total por hectárea ([Valdés-Velarde et al., 2022](https://doi.org/10.29312/remexca.v13i28.3283)):

| Uso del suelo | Carbono total (Mg/ha) |
|---|---|
| Bosque mesófilo | 565 |
| Café con sombra especializada (tres sistemas) | 108 a 478 |
| Café a pleno sol (dos sistemas) | 147 a 203 |
| Potrero | 99 |

- **Lo que más ayuda es que el cafetal no se vuelva potrero y que el bosque no se vuelva cafetal.**
- Dentro del café, la sombra guarda más carbono en dos de los tres sistemas, no en todos.
- Es un solo sitio por sistema, así que no se calcula una captura para el estado.

### P6. ¿Qué estrategias mejoran la venta y la producción?

**La brecha de precio se abrió después de 2019.** Parte del precio internacional del arábica que recibe el productor:

| 2003-2012 | 2013-2019 | 2020-2025 | 2018 | 2025 |
|---|---|---|---|---|
| 41.8% | 41.9% | 31.4% | 47% | 22% |

![Parte del precio que recibe el productor](../../outputs/fase5/figuras/fig_02_precio_productor.png)

- **Cuando el precio internacional sube 10%, el rural sube 3% ese año** (elasticidad de 0.30, IC 95% de 0.09 a 0.51, 22 años). En 2025 el arábica subió 70% en pesos reales y el precio rural 4%.
- **Orden de magnitud:** si el productor recibiera la misma parte que en 2003-2007 (40.4%), en 2019-2025 habría cobrado 2,176 pesos más por tonelada, unos 529 millones al año. No es una meta alcanzable con una política estatal; sirve para comparar con los 69 millones netos de la brecha de rendimiento.
- El nivel de los porcentajes depende de un factor de conversión supuesto (0.235 de cereza a verde). La caída y los 529 millones no dependen de él.

**Estrategias de venta:**

| Estrategia | Evidencia | Se recomienda |
|---|---|---|
| Vender en cooperativa o directo al exportador | De 10% a 12% más que con el intermediario (OIC, 2024). Solo 17% está organizado | **Sí**, con grupos de 200 (medida 5) |
| Beneficiado húmedo propio | Cerca de 8% más (OIC) | Dentro del grupo; sin costeo propio |
| Certificación | De 6% a 7% más (OIC) | Después de organizarse |
| **Denominación de origen Café Veracruz** | Su consejo regulador está suspendido desde septiembre de 2011 ([Pérez-Akaki y Bautista, 2023](https://recyt.fecyt.es/index.php/encrucijadas/article/view/96429)). No hay sobreprecio medido | **Todavía no.** Sin consejo no hay quien certifique. En 2022 el estado empezó a reactivarla por regiones |

**Estrategias de producción:** medidas 1 a 3 de la sección 5.

### P7. ¿Qué factores no ambientales afectan la producción?

**Quién produce** (Censo Agropecuario 2022, ponderado por unidades de café):

| | Veracruz | Zona alta central | Tierra baja tecnificada | Sierra indígena |
|---|---|---|---|---|
| Unidades con café | 91,593 | 56,787 | 13,436 | 21,370 |
| Café por unidad (ha) | 1.6 | 1.6 | 1.6 | 1.4 |
| Productores de 65 años o más | 25% | 26% | 26% | 21% |
| Productores indígenas | 34% | 15% | 36% | 84% |
| Usa fertilizantes | 48% | 52% | 67% | 24% |
| Recibió asistencia técnica (de las unidades que usan tecnología) | 5.6% | 5.1% | 7.1% | 6.1% |
| Obtuvo crédito | 4.5% | 4.2% | 7.3% | 3.6% |
| Reporta costos altos (de las unidades con problemas) | 87% | 91% | 92% | 73% |

**Qué pesa en la producción:**

1. **La superficie,** que explica 99% de la diferencia de producción entre municipios.
2. **La roya de 2013-2017.** La zona alta perdió más: en esos años la tierra baja rindió 16% más que ella.
3. **El manejo:** fertilizante, podas y semilla mejorada (P3).
4. **El precio,** que determina si producir más conviene (P3 y P6).

**Qué no se pudo demostrar:**

- Ningún factor estructural o social (tecnificación, crédito, rezago, escolaridad) es significativo después de corregir por comparaciones múltiples. Los ocho factores explican 34% de la diferencia de rendimiento entre municipios, y 15 de esos 34 puntos son del agua.
- **La asistencia técnica no se asocia con el rendimiento** (+0.8%, IC 95% de −4.3 a 6.3). Con una cobertura de 5.6% casi no hay variación que medir, así que no prueba que no funcione.
- Los porcentajes del censo son de todas las unidades agrícolas del municipio, no solo de las de café.

**Dónde coinciden los factores: las tipologías.** Los ocho factores separan tres grupos que el análisis discriminante clasifica bien en 93.9% de los casos con validación cruzada. Son gradientes, no grupos cerrados (silueta de 0.24).

---

## 4. Cómo se calculó el beneficio y el costo

- **Beneficio:** valor presente del café adicional al precio medio rural, menos el costo de cosecharlo. En la venta organizada es el sobreprecio.
- **Costo:** la inversión más el mantenimiento que exige la cosecha adicional. La mano de obra familiar se cuenta a su costo.
- **Tasa** de 10% real (G9). La inversión se paga en el año 0 y los beneficios empiezan en el año 1.
- **Tres escenarios:** el bajo junta costo alto y efecto bajo; el alto, lo contrario. No son intervalos de confianza.
- **Las pérdidas crónica y por mala cosecha no se suman** (G12).
- **Nivel de evidencia (PRD 7.1):** A, datos propios y literatura coinciden; B, solo literatura; C, supuesto razonado.

**Dos correcciones de esta sesión:**

1. **La alerta temprana no descontaba la cosecha.** El café que se salva también hay que cosecharlo, como en las demás medidas. Su beneficio/costo medio baja de 2.04 a **1.20** y el punto de equilibrio sube de 0.49% a **0.84%** de la pérdida.
2. **Las toneladas por productor no son confiables en algunos municipios.** Dividen la producción del SIAP entre las unidades del censo, y en Texcatepec, Tlachichilco, Ixhuatlán de Madero y Coatepec el SIAP da de 3 a 10 veces más hectáreas por unidad que el propio censo. Afecta qué municipios se priorizan (H4); en el estado las dos medidas casi coinciden (2.65 contra 2.79 t).

---

## 5. Resultados: beneficio entre costo

![Beneficio entre costo de las medidas](../../outputs/fase5/figuras/fig_01_bc_medidas.png)

**Veracruz, pesos que regresan por cada peso (bajo / medio / alto):**

| Medida | 5 años | 10 años | 15 años | Evidencia |
|---|---|---|---|---|
| 1. Renovación del cafetal | −0.02 / 0.01 / 0.12 | 0.13 / **0.22** / 0.47 | 0.21 / 0.33 / 0.62 | B |
| 2. Sombra | 0.01 / 0.02 / 0.28 | 0.02 / **0.06** / 0.73 | 0.03 / 0.08 / 1.00 | B |
| 3. Asistencia técnica | 0 / 0.19 / 0.75 | 0 / **0.28** / 0.88 | 0 / 0.29 / 0.90 | B |
| 4a. Alerta temprana | 0.30 / 1.20 / 11.96 | 0.30 / **1.20** / 11.96 | igual | C |
| 4b. Seguro agrícola | 0.11 / 1.01 / 1.51 | 0.11 / **1.01** / 1.51 | igual | B |
| 5. Venta organizada | 0.26 / 0.58 / 1.27 | 0.43 / **0.94** / 2.06 | 0.53 / 1.17 / 2.55 | B |
| 5. Venta organizada, 200 socios y 11% | 1.16 | **1.89** | 2.34 | B |

**Por tipología, a 10 años, escenario medio:**

| Medida | Zona alta central | Tierra baja tecnificada | Sierra indígena |
|---|---|---|---|
| Renovación | 0.23 | 0.23 | 0.19 |
| Sombra | 0.06 | 0.06 | 0.05 |
| Asistencia técnica | 0.28 | 0.32 | 0.24 |
| Seguro agrícola | 1.17 | 0.98 | 0.55 |
| Venta organizada (100 socios) | 0.94 | 1.15 | 0.82 |
| Venta organizada (200 socios) | 1.88 | 2.30 | 1.65 |

**Qué cambia el resultado** (a 10 años, escenario medio salvo donde se indica):

| Cambio | Renovación | Sombra | Asistencia | Venta |
|---|---|---|---|---|
| Central | 0.22 | 0.06 | 0.28 | 0.94 |
| Tasa de 5% | 0.31 | 0.08 | 0.33 | 1.19 |
| Precio de la encuesta de la OIC (14.9 $/kg) | 0.55 | 0.15 | 0.69 | 1.78 |
| Escenario alto con ese precio | 1.18 | | | |

- **El precio es lo que más mueve los resultados.** Aun con el de la OIC, la renovación, la sombra y la asistencia quedan abajo de 1 en el escenario medio.
- La renovación necesitaría 24.3 pesos por kilo o 10.8 t/ha para recuperarse en 10 años. Hoy son 7.89 pesos y 1.84 t/ha.
- **Los estudios publicados son más optimistas** (TIR de 15% a 17% en Ixhuatlán del Café; beneficio/costo de 1.30 en Huatusco a 30 años). Sus productores rinden de 3.2 a 8 t/ha y el flujo se compara con no tener cafetal, no con el que ya existe.

---

## 6. Plan de acción

**Orden que se propone:**

| Prioridad | Medida | Decisión | Costo |
|---|---|---|---|
| 1 | Venta organizada en grupos de 200 | Financiar | 69 millones para 10% de los productores, una vez |
| 2 | Alerta temprana | Financiar como prueba, midiendo su efecto | 0.9 millones al año |
| 3 | Asistencia técnica en seis municipios | Piloto con grupo de comparación | 6,025 $ por productor (2 años) |
| 4 | Sombra en zona cálida | Piloto, junto con los apoyos de CONAFOR | 1.8 millones por cada 100 ha |
| 5 | Renovación | Piloto, solo cafetales de muy bajo rendimiento | 6.2 millones por cada 100 ha |
| 6 | Seguro agrícola | No masivo; cotizar una póliza de café | 778 $ por ha y año |
| Transversal | Focalización de apoyos | Usar parte del presupuesto existente en la medida 5 | Sin dinero adicional |

**Las fichas siguen el formato de la sección 7.1 del PRD.** Los costos totales van del escenario alto al bajo (de menor a mayor costo). La cobertura de las medidas 1 y 2 es la **potencial**; no se propone financiarla completa (H6).

### Medida 1. Renovación con variedades tolerantes y productivas

| Campo | Contenido |
|---|---|
| Qué | Sustituir cafetales viejos o de muy bajo rendimiento por variedades tolerantes a la roya que también produzcan (tipo Colombia), conservando la sombra |
| Dónde | El cuarto de la superficie que menos rinde en cada tipología (0.46 del promedio). Piloto en los municipios grandes que rinden poco |
| Por qué | 89% de la brecha está en 35 municipios grandes que rinden 1.58 t/ha. La caída desde 2003 es de rendimiento, no de superficie |
| Nivel de evidencia | B. La ganancia de la variedad viene de un ensayo en Zentla |
| Unidad de costo | Hectárea |
| Costo unitario | 61,762 $ (45,660 $ de 2018-2019, Ayala Montejo et al., 2021, Huatusco); de 44,414 a 74,749 $ (Rodríguez-Padrón et al., 2026; FIRA, 2025) |
| Cobertura | 32,972 ha (potencial) |
| Costo total | 1,464 / 2,036 / 2,465 millones |
| Beneficio esperado | Con el cafetal en plena producción: 50,200 t y 95 millones netos al año (39,300 a 78,800 t; 74 a 149 millones) |
| Beneficio/costo | 0.01 a 5 años y 0.22 a 10 (0.33 a 15) |
| Responsable sugerido | SADER e INIFAP |
| Indicador | Rendimiento por ha en los años 3, 5 y 7 contra parcelas sin renovar; plantas vivas al año 2 |

**Aviso:** si se renueva un cafetal de rendimiento promedio el beneficio es negativo (−0.18 a 10 años), porque se pierden dos cosechas.

### Medida 2. Sombra y sistemas agroforestales

| Campo | Contenido |
|---|---|
| Qué | Establecer árboles de sombra hasta 30% a 60% de cobertura en cafetales con poca sombra |
| Dónde | 69 municipios con máxima media mayor que 22.7 °C, solo en parcelas sin sombra suficiente (cerca de 34%) |
| Por qué | 86% de la producción está arriba del óptimo de temperatura y +1 °C costaría de 189 a 277 millones al año |
| Nivel de evidencia | B. El óptimo de temperatura es nuestro; cuánto protege la sombra viene de un metaanálisis débil |
| Unidad de costo | Hectárea |
| Costo unitario | 18,300 $ (6,543 a 25,900 $). CONAFOR, reglas 2026, concepto PFC.2. El apoyo cubre el costo "de manera parcial" |
| Cobertura | 38,638 ha (potencial) |
| Costo total | 253 / 707 / 1,001 millones |
| Beneficio esperado | Pérdida evitada con +1 °C: 2,300 t y 11 millones al año (1,100 a 10,300 t; 5 a 48 millones) |
| Beneficio/costo | 0.02 a 5 años y 0.06 a 10. A 15 años llega a 1.00 solo en el escenario alto |
| Responsable sugerido | CONAFOR y SEDARPA |
| Indicador | Cobertura de sombra y temperatura del dosel en primavera, con y sin sombra |

**Aviso:** el cálculo no incluye carbono, madera, leña, frutales ni conservación de suelo. Por el café solo, se paga si cuesta menos de 1,071 $ por ha.

### Medida 3. Asistencia técnica focalizada

| Campo | Contenido |
|---|---|
| Qué | Dos años de acompañamiento en poda, fertilización y manejo de plagas, con escuelas de campo |
| Dónde | **Piloto en seis municipios** (H4): Tezonapa, Emiliano Zapata, Alto Lucero, Xalapa, Actopan y Cuichapa. Ahí cerrar la brecha completa pagaría el programa con las dos formas de medir las toneladas por productor. Con una sola (SIAP entre censo) son 11: se agregan Coatepec, Xico, Tlachichilco, Ixhuatlán de Madero y Texcatepec |
| Por qué | Su brecha es de 35% de su producción (38% en los seis firmes) y en el estado solo 5.6% de las unidades que usan tecnología recibe asistencia |
| Nivel de evidencia | B, con resultados mixtos: +4.1% y +10.5% en Uganda, sin efecto en Ruanda y sin asociación en nuestros datos |
| Unidad de costo | Productor |
| Costo unitario | 6,025 $ por dos años (3,156 $ por un año y 8,633 $ por tres). SADER, reglas y avance de 2026; división nuestra |
| Cobertura | 15,950 productores en los 11; 12,181 en los seis firmes |
| Costo total | En los 11: 50 / 96 / 138 millones. En los seis: 38 / 73 / 105 millones |
| Beneficio esperado | En los 11: 2,200 t y 4.2 millones netos al año (0 a 5,700 t; 0 a 10.8 millones). En los seis: 1,300 t y 2.5 millones |
| Beneficio/costo | En los 11: 0.24 a 5 años y 0.34 a 10. En los seis: 0.18 y 0.26 |
| Responsable sugerido | SADER (Producción para el Bienestar) y SEDARPA |
| Indicador | Rendimiento de los atendidos contra un grupo de comparación, antes y después |

**Aviso:** el programa solo se pagaría si cerrara casi toda la brecha (1.16 en los 11 y 1.08 en los seis, a 10 años). Los estudios miden aumentos de 4% a 10%, no de 35%. Por eso se propone como piloto que mida su efecto.

### Medida 4. Alerta temprana y seguro

| Campo | 4a. Alerta temprana | 4b. Seguro agrícola |
|---|---|---|
| Qué | Aviso anual de municipios en riesgo con los modelos L2 y L3 (G7), con dos técnicos | Póliza por rendimiento con deducible de 15% |
| Dónde | 99 municipios; primero los 10 de mayor riesgo de cada año | 34 municipios donde el pago esperado supera la prima (27 de la zona alta central), con 48% de la producción |
| Por qué | Las malas cosechas cuestan 181 millones al año. L3 distingue bien fuera de muestra (AUC de 0.87, IC de 0.80 a 0.94) | El pago esperado con 2006-2025 es 5.42% del valor, casi igual a la tarifa (5.35%) |
| Nivel de evidencia | **C.** Que el aviso evite pérdidas es un supuesto (0.5%, 1% y 5%) | B. La tarifa es agrícola general, no de café |
| Unidad de costo | Técnico y año | Hectárea y año |
| Costo unitario | 444,079 $ (SADER, 2026) | 778 $ (5.35% del valor; Programa de Aseguramiento, 2019) |
| Cobertura | 1 sistema estatal | 131,889 ha como referencia |
| Costo total | 0.4 / 0.9 / 1.8 millones al año | 103 millones al año |
| Beneficio esperado | 230 t y 1.1 millones al año (115 a 1,150 t; 0.5 a 5.3 millones) | 104 millones al año en pagos (11 a 154) |
| Beneficio/costo | 1.20 a 5 y 10 años (0.30 a 11.96) | 1.01 a 5 y 10 años (0.11 a 1.51) |
| Responsable sugerido | SEDARPA con el SIAP | SADER y aseguradoras |
| Indicador | Malas cosechas acertadas entre las avisadas; pérdida de los avisados contra la de los no avisados | Pagos entre primas por ciclo; productores asegurados |

- **La alerta no incluye lo que el productor gasta al reaccionar** (fungicida, jornales). Las probabilidades de los modelos están infladas después de 2019: sirven para ordenar municipios, no para leer el riesgo exacto.
- **El seguro reparte el riesgo, no crea valor:** un resultado cercano a 1 es lo esperado de una prima justa. Con los años de la roya daría 1.51 y con 2019-2025, 0.11. En la sierra indígena no conviene (0.55).

### Medida 5. Venta organizada

| Campo | Contenido |
|---|---|
| Qué | Formar o ampliar grupos de **200 socios o más** para acopiar y vender a cooperativas, exportadores o procesadores, con infraestructura compartida |
| Dónde | 50 municipios donde un grupo de 200 se paga a 10 años con las dos formas de medir las toneladas por productor: 29 de la zona alta central, 11 de tierra baja y 10 de la sierra indígena. Suman 93% de la producción |
| Por qué | El productor recibe 31% del precio internacional (2020-2025) contra 42% antes, y el precio del kilo decide si todo lo demás conviene |
| Nivel de evidencia | B. El sobreprecio viene de una encuesta de la OIC en cuatro estados |
| Unidad de costo | Grupo (por productor según su tamaño) |
| Costo unitario | 1.5 millones $ por grupo (tope de Comercio Justo 2026, mínimo 50 productores): 7,500 $ por socio con 200, 15,000 $ con 100 y 30,000 $ con 50 |
| Cobertura | 9,159 productores (10% del estado), unos 46 grupos de 200 |
| Costo total | 69 / 137 / 275 millones (grupos de 200, 100 y 50) |
| Beneficio esperado | 21 millones al año (19 a 23); 2,303 $ al año por productor. No agrega toneladas |
| Beneficio/costo | Con 200 socios: 1.16 a 5 años y 1.89 a 10. Con 100: 0.58 y 0.94. Mínimo para recuperarse en 10 años: 107 socios |
| Responsable sugerido | SADER (Comercio Justo) y organizaciones de productores |
| Indicador | Diferencia entre el precio que cobra el socio y el del intermediario local en la misma semana; socios que siguen vendiendo al año 3 |

**Avisos:**

- El apoyo mínimo es para 50 productores, y con 50 la medida no se paga (0.47). **El tamaño del grupo importa más que el número de grupos.**
- Supone que el socio vende toda su cosecha con el grupo y que el sobreprecio se mantiene 10 años.
- La OIC compara productores organizados con no organizados; puede que los organizados ya vendieran mejor.
- Para la sociedad parte del beneficio es una transferencia del intermediario al productor, no valor nuevo.

### Medida 6. Focalización de los apoyos existentes

| Campo | Contenido |
|---|---|
| Qué | Destinar una parte de lo que ya se entrega por productor a formar grupos de venta de 200 |
| Dónde | Las tres tipologías; los 50 municipios de la medida 5 |
| Por qué | Si los 91,593 productores recibieran los 7,300 $ serían 669 millones al año, **35% del valor de toda la cosecha** y 2.3 veces la brecha de rendimiento. Es el instrumento más grande que existe |
| Nivel de evidencia | C. No se tiene el padrón de beneficiarios de café en Veracruz |
| Unidad de costo | Productor |
| Costo unitario | 7,300 $ al año (reglas de Producción para el Bienestar 2026); 7,500 $ por socio, una vez |
| Cobertura | 10% del monto: 67 millones, 8,915 productores en grupos de 200 |
| Costo total | Sin dinero adicional |
| Beneficio esperado | 20.5 millones al año para esos productores |
| Beneficio/costo | 1.16 a 5 años y 1.89 a 10 (2.30 en tierra baja, 1.88 en la zona alta y 1.65 en la sierra) |
| Responsable sugerido | SADER |
| Indicador | Ingreso por café de los productores en grupos contra los que solo reciben el apoyo |

**Aviso:** un peso de apoyo directo es un peso de ingreso para el productor, y en la sierra equivale a 40% de lo que vende. Quitarlo para financiar grupos puede dañar a los más pobres aunque el promedio mejore. Se propone usar **un solo año de 10% del monto**, sin quitar el apoyo a la sierra.

---

## 7. Limitaciones

1. **El precio decide todo y hay dos que no coinciden:** 7.56 $/kg (SIAP, 2022) contra 13 $ (OIC, ciclo 2021/22, cuatro estados). Se usa el SIAP porque es de Veracruz y por municipio (H1).
2. **No hay causalidad.** Los factores de P3 y P7 son asociaciones entre 99 municipios. Los efectos de las medidas vienen de otros lugares (Uganda, Ruanda, encuesta nacional).
3. **Ninguna medida llega al nivel A.** Cinco son B y dos son C (alerta y focalización).
4. **Los escenarios bajo, medio y alto no son probabilísticos.** Combinan costo y efecto extremos.
5. **Toneladas por productor:** el SIAP registra dónde está el cultivo y el censo dónde está la unidad. En 30 municipios (13% de la producción) las hectáreas por unidad de una fuente son más del doble que las de la otra.
6. **CA2022 en el DDR Fortín:** en las cabeceras urbanas los porcentajes pueden describir a productores que cultivan en otro municipio.
7. **El efecto del calor depende de la fuente de temperatura** (G20).
8. **Costos no buscados o no encontrados:** tarifa de seguro para café, costo de operar una alerta, conservación de agua y suelo, sobreprecio por denominación de origen.
9. **La tasa de 10% y algunos datos de contexto** solo se leyeron en el buscador. Están marcados en COSTOS_FASE_5.md.
10. **No se valoran los beneficios ambientales.** Eso castiga sobre todo a la sombra.

---

## 8. Decisiones que necesitan tu aprobación

| # | Tema | Opciones | Recomendación |
|---|---|---|---|
| H1 | Precio principal | a) SIAP (7.89 $/kg) con el de la OIC como sensibilidad; b) al revés | **a**: es oficial, de Veracruz y por municipio. Aun con el de la OIC la renovación, la sombra y la asistencia quedan abajo de 1 en el escenario medio |
| H2 | Horizonte de 15 años | a) Reportarlo además de 5 y 10; b) solo los del PRD | **a**: es la vida útil de un cafetal renovado y sin él se le juzga a la mitad |
| H3 | Efecto medio de la asistencia | a) 4.1% (HRNS, Uganda); b) 7.3% (los dos operadores juntos) | **a**: es prudente porque en Ruanda no hubo efecto. Con b sube de 0.28 a 0.44 y la conclusión no cambia |
| H4 | Municipios para la asistencia | a) Los 11 de la regla que pediste; b) los 6 que se sostienen con las dos medidas de toneladas por productor | **b** para el piloto, con los 11 en la tabla. Coatepec, Xico, Tlachichilco, Ixhuatlán de Madero y Texcatepec dependen de un dato que no cuadra con el censo |
| H5 | Alerta temprana | a) Descontar la cosecha, como en las demás medidas (1.20); b) dejar la pérdida bruta (2.04) | **a**: con b se compararía con otra regla. Ya está aplicada |
| H6 | Tamaño del plan | a) Financiar la venta y la alerta, y dejar renovación, sombra y asistencia como pilotos; b) proponer la cobertura potencial completa | **a**: b costaría unos 2,700 millones en renovación y sombra y regresaría mucho menos de lo que cuesta |
| H7 | Corregir dos textos anteriores | a) Corregir la sección 7.8 de FASE_2 ("una fracción cada vez menor": la parte no baja hasta después de 2019) y el cierre de INSUMOS_DASHBOARDS ("la brecha de manejo vale tanto como el daño del clima": es cierto en bruto, pero netos son 69 millones); b) aclararlo solo aquí | **a**: los dos textos alimentan el reporte final. La Fase 2 ya estaba aprobada, por eso se preguntó |
| H8 | Supuestos del cálculo | a) Aprobarlos en bloque: la renovación parte del cuarto de menor rendimiento (0.46 del promedio); la sombra evita la pérdida de +1 °C y tarda 5 años en formarse; la mano de obra familiar se cuenta a su costo; la venta cubre 10% de los productores; b) cambiar alguno | **a**: cada uno tiene su sensibilidad o su aviso en este documento |

**Respuesta de Arturo (sesión 11, 2026-12-06): H1 a H8 aprobadas como se recomendaron.** H4 es la única con la opción b: el piloto de asistencia va en los seis municipios. H7 ya se aplicó en la sección 7.8 de FASE_2 y en INSUMOS_DASHBOARDS. Ninguna decisión cambia el cálculo, así que no hizo falta volver a correr los scripts.

---

## 9. Qué sigue (Fase 6, Construcción del reporte, cuando la apruebes)

1. Reporte técnico con las seis etapas, el plan de acción y las limitaciones, y el resumen ejecutivo de dos páginas.
2. Etiquetas legibles en las figuras de la Fase 4 y correcciones de fig_03 y fig_04 de la Fase 2 (D7).
3. Leer en su fuente lo que sigue marcado como "buscador", sobre todo la tasa social de descuento.

---

## 10. Aprobación

- [x] Revisé las respuestas a P1 a P7
- [x] Revisé el plan de acción y las fichas
- [x] Decidí H1 a H8 (sección 8)
- [x] Apruebo pasar a la Fase 6 (sesión 11, 2026-12-06)

Comentarios o correcciones:

>
