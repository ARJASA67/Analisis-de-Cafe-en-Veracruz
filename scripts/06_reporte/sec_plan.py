"""Secciones Plan de Acción y Limitaciones del reporte técnico.

Las fichas siguen el formato de la sección 7.1 del PRD. Los costos totales y los beneficios
salen de outputs/fase5/plan_accion.csv; las relaciones beneficio/costo, de bc_medidas.csv y
beneficio_costo_resumen.json.
"""
import json

from comun_reporte import F5, lee, lista, n, p, sec, tabla

PLAN = lee(F5 / "plan_accion.csv").set_index("medida")
BC = lee(F5 / "bc_medidas.csv")
BC = BC[BC.unidad_geo == "Veracruz"].set_index(["medida", "horizonte", "escenario"]).bc
Q = json.loads((F5 / "beneficio_costo_resumen.json").read_text(encoding="utf-8"))


def costo(m, d=0):
    """Costo total en millones en los escenarios bajo, medio y alto de costo (de menor a mayor)."""
    r = PLAN.loc[m]
    v = sorted([r.costo_total_mill_bajo, r.costo_total_mill_medio, r.costo_total_mill_alto])
    return f"Bajo: {n(v[0], d)}; medio: {n(v[1], d)}; alto: {n(v[2], d)} millones de pesos"


def beneficio(m, dm=0):
    r = PLAN.loc[m]
    mm = lambda x: "0" if x == 0 else n(x, dm)
    red = lambda x: n(round(x, -2)) if x >= 1000 else n(round(x / 5) * 5)
    return (f"{red(r.beneficio_t_medio)} t y {n(r.beneficio_mill_medio, dm)} millones de pesos al año "
            f"({red(r.beneficio_t_bajo)} a {red(r.beneficio_t_alto)} t; {mm(r.beneficio_mill_bajo)} a {mm(r.beneficio_mill_alto)} millones)")


def bc(m):
    return f"{n(BC[m, 5, 'medio'], 2)} a 5 años y {n(BC[m, 10, 'medio'], 2)} a 10 años"


CAMPOS = ["Qué", "Dónde", "Por qué", "Evidencia", "Unidad de costo", "Costo unitario", "Cobertura", "Costo total", "Beneficio esperado",
          "Beneficio/costo", "Responsable", "Indicador"]


def ficha(clave, pie, *valores):
    assert len(valores) == len(CAMPOS), (clave, len(valores))
    return tabla(clave, ["Campo", "Contenido"], [[c, " ".join(v.split())] for c, v in zip(CAMPOS, valores)], pie, anchos=[1.7, 8], alineacion="izquierda")


def pl_venta():
    return sec(
        "Venta organizada y focalización de los apoyos",
        p("""Es la medida que proponemos financiar primero. Su ficha es la {t:f_venta}:"""),
        ficha("f_venta", "Ficha de la venta organizada.",
              "Formar o ampliar grupos de 200 socios o más para acopiar y vender a cooperativas, exportadores o procesadores, con infraestructura compartida",
              "50 municipios donde un grupo de 200 recupera su costo a 10 años con las dos formas de medir las toneladas por productor: 29 de la zona alta central, 11 de la tierra baja y 10 de la sierra indígena",
              "El productor recibe 31% del precio internacional (2020-2025) contra 42% antes, y el precio decide si las demás medidas convienen",
              "B. El sobreprecio de 10% a 12% viene de una encuesta en cuatro estados {c:oic}",
              "Grupo, que se reparte entre sus socios",
              "1.5 millones de pesos por grupo, tope de Comercio Justo 2026 {c:comercio}. Son 7,500 pesos por socio con 200, 15,000 con 100 y 30,000 con 50",
              "9,159 productores, 10% de los del estado (unos 46 grupos de 200)",
              costo("5. Venta organizada") + " (grupos de 200, 100 y 50)",
              f"{n(PLAN.loc['5. Venta organizada'].beneficio_mill_medio)} millones de pesos al año (19 a 23), unos 2,303 pesos por productor. No agrega toneladas",
              f"Con 200 socios: {n(Q['venta_grupos_200']['Veracruz']['5'], 2)} a 5 años y {n(Q['venta_grupos_200']['Veracruz']['10'], 2)} a 10 años. Con 100: {bc('5. Venta organizada')}",
              "SADER (Comercio Justo) y organizaciones de productores",
              "Diferencia entre el precio que cobra el socio y el del intermediario local en la misma semana; socios que siguen vendiendo con el grupo al año 3"),
        p("""El tamaño del grupo importa más que el número de grupos. Las reglas piden un mínimo de 50 productores y con ese tamaño la medida
        no se paga. También hay que decir lo que supone: que el socio vende toda su cosecha con el grupo, que el sobreprecio se mantiene
        10 años y que los organizados no vendían mejor desde antes."""),
        p("""El dinero para hacerlo ya existe. Producción para el Bienestar entrega 7,300 pesos al año por productor de café {c:ppb}. Si los
        recibieran los 91,593 productores del censo serían 669 millones al año, 35% del valor de toda la cosecha. La segunda parte de la
        propuesta es focalizar una fracción de ese apoyo:"""),
        ficha("f_focalizacion", "Ficha de la focalización de los apoyos existentes.",
              "Destinar una parte de lo que ya se entrega por productor a formar grupos de venta de 200 socios",
              "Los 50 municipios de la venta organizada",
              "El apoyo directo es el instrumento más grande que existe, 2.3 veces el valor de la brecha de rendimiento",
              "C. No tenemos el padrón de beneficiarios de café en Veracruz",
              "Productor",
              "7,500 pesos por socio, una sola vez; el apoyo actual es de 7,300 pesos al año {c:ppb}",
              "10% del monto de un año: 67 millones de pesos, que alcanzan para 8,915 productores",
              "Sin dinero adicional. Bajo, medio y alto son iguales porque el monto está fijo en 67 millones",
              "20.5 millones de pesos al año para esos productores. No agrega toneladas",
              "1.16 a 5 años y 1.89 a 10 años",
              "SADER",
              "Ingreso por café de los productores en grupos contra el de quienes solo reciben el apoyo"),
        p("""Esta parte tiene un riesgo social. En la sierra indígena el apoyo equivale a 40% de lo que el productor vende, y quitárselo para
        financiar grupos dañaría a los más pobres aunque el promedio mejore. Por eso proponemos usar un solo año de 10% del monto y no
        tocar el apoyo de la sierra."""))


def pl_alerta():
    m, s = "4a. Alerta temprana", "4b. Seguro (toda la superficie)"
    return sec(
        "Alerta temprana y seguro",
        p("""La alerta cuesta muy poco y por eso vale la pena probarla, aunque su beneficio sea el más incierto:"""),
        ficha("f_alerta", "Ficha de la alerta temprana.",
              "Aviso anual de los municipios en riesgo de mala cosecha con los modelos L2 y L3, operado por dos técnicos",
              "Los 99 municipios, empezando por los 10 de mayor riesgo de cada año",
              "Las malas cosechas cuestan 181 millones de pesos al año y L3 las distingue en años que no vio (AUC de 0.87, IC 95% de 0.80 a 0.94)",
              "C. Que el aviso evite pérdidas es un supuesto: 0.5%, 1% y 5%",
              "Técnico y año",
              "444,079 pesos, presupuesto de acompañamiento técnico {c:ppb} entre los técnicos reportados {c:psader}. La división es nuestra",
              "Un sistema estatal",
              costo(m, 1) + " al año",
              beneficio(m, dm=1),
              f"{bc(m)} ({n(BC[m, 10, 'bajo'], 2)} a {n(BC[m, 10, 'alto'], 2)})",
              "SEDARPA con el SIAP",
              "Malas cosechas acertadas entre las avisadas; pérdida de los municipios avisados contra la de los no avisados"),
        p("""El cálculo no incluye lo que el productor gasta al reaccionar, como fungicida o jornales. El seguro, en cambio, no lo proponemos de
        forma masiva:"""),
        ficha("f_seguro", "Ficha del seguro agrícola.",
              "Póliza por rendimiento con deducible de 15%",
              "34 municipios donde el pago esperado supera la prima, 27 de ellos de la zona alta central",
              "El pago esperado con los años 2006-2025 es 5.42% del valor, casi igual a la tarifa de 5.35%",
              "B. La tarifa es del seguro agrícola en general y no de café {c:seguro}",
              "Hectárea y año",
              "778 pesos (5.35% del valor de la cosecha por hectárea)",
              "131,889 ha, toda la superficie, como referencia",
              f"{n(PLAN.loc[s].costo_total_mill_medio)} millones de pesos al año en los tres escenarios",
              f"{n(PLAN.loc[s].beneficio_mill_medio)} millones de pesos al año en pagos ({n(PLAN.loc[s].beneficio_mill_bajo)} a {n(PLAN.loc[s].beneficio_mill_alto)}). No agrega toneladas",
              f"{bc('4b. Seguro')} ({n(BC['4b. Seguro', 10, 'bajo'], 2)} a {n(BC['4b. Seguro', 10, 'alto'], 2)})",
              "SADER y aseguradoras",
              "Pagos entre primas por ciclo; productores asegurados"),
        p("""El siguiente paso sería pedir una cotización de una póliza específica de café. En la sierra indígena no conviene con esta tarifa
        (0.55)."""))


def pl_produccion():
    a, a6, r, s = "3. Asistencia técnica focalizada", "3. Asistencia técnica (solo firmes)", "1. Renovación (potencial)", "2. Sombra (potencial)"
    f = Q["asistencia_firme"]
    return sec(
        "Pilotos para producir más",
        p("""Las tres medidas de producción no recuperan su costo con la evidencia actual. Aun así proponemos probarlas en chico, porque lo que
        más falta es medir su efecto en Veracruz. La primera es la asistencia técnica:"""),
        ficha("f_asistencia", "Ficha de la asistencia técnica focalizada.",
              "Dos años de acompañamiento en poda, fertilización y manejo de plagas, con escuelas de campo",
              "Piloto en seis municipios: Tezonapa, Emiliano Zapata, Alto Lucero, Xalapa, Actopan y Cuichapa",
              "Su brecha de rendimiento es de 38% de su producción, y en el estado solo 5.6% de las unidades que usan tecnología recibe asistencia",
              "B, con resultados mixtos: +4.1% y +10.5% en Uganda {c:hoffmann}, sin efecto en Ruanda {c:duflo} y sin asociación en nuestros datos",
              "Productor",
              "6,025 pesos por dos años (3,156 por uno y 8,633 por tres), presupuesto {c:ppb} entre productores atendidos {c:psader}. La división es nuestra",
              f"{n(PLAN.loc[a6].cobertura)} productores si se atendiera a todos los de los seis municipios",
              costo(a6),
              beneficio(a6, dm=1),
              f"{n(f['bc']['medio']['5'], 2)} a 5 años y {n(f['bc']['medio']['10'], 2)} a 10 años",
              "SADER (Producción para el Bienestar) y SEDARPA",
              "Rendimiento de los atendidos contra un grupo de comparación, antes y después"),
        p(f"""El programa se pagaría solo si cerrara casi toda la brecha ({n(f['bc_toda_brecha']['10'], 2)} a 10 años), y los estudios miden aumentos de
        4% a 10%, no de 38%. Seguimos con la sombra:"""),
        ficha("f_sombra", "Ficha de la sombra y los sistemas agroforestales.",
              "Establecer árboles de sombra hasta llegar a 30% a 60% de cobertura en cafetales con poca sombra",
              "69 municipios con temperatura máxima media mayor que 22.7 °C, solo en parcelas sin sombra suficiente (cerca de 34%)",
              "86% de la producción está arriba del óptimo de temperatura y 1 °C más costaría de 189 a 277 millones de pesos al año",
              "B. El óptimo es nuestro, pero cuánto protege la sombra viene de un metaanálisis débil {c:patil}",
              "Hectárea",
              "18,300 pesos (6,543 a 25,900), reglas 2026 de CONAFOR {c:conafor}, que cubren el costo de manera parcial",
              f"{n(PLAN.loc[s].cobertura)} ha de cobertura potencial. El piloto se propone por bloques de 100 ha, 1.8 millones de pesos cada uno",
              costo(s) + " si se cubriera toda la superficie potencial",
              "Pérdida evitada con 1 °C más: " + beneficio(s),
              bc("2. Sombra"),
              "CONAFOR y SEDARPA",
              "Cobertura de sombra y temperatura del dosel en primavera, en parcelas con y sin sombra"),
        p("""El cálculo solo cuenta el café. No incluye carbono, madera, leña, frutales ni conservación del suelo, y eso castiga a esta medida más
        que a las otras. La última es la renovación:"""),
        ficha("f_renovacion", "Ficha de la renovación de cafetales.",
              "Sustituir cafetales viejos o de muy bajo rendimiento por variedades tolerantes a la roya que también produzcan, como las de tipo Colombia, conservando la sombra",
              "El cuarto de la superficie que menos rinde en cada tipología, con piloto en los municipios grandes que rinden poco",
              "89% de la brecha está en 35 municipios grandes que rinden 1.58 t/ha, y la caída desde 2003 es de rendimiento y no de superficie",
              "B. La ganancia de la variedad viene de un ensayo en Zentla {c:lopez}",
              "Hectárea",
              "61,762 pesos {c:ayala}, con un rango de 44,414 {c:padron} a 74,749 {c:robles}",
              f"{n(PLAN.loc[r].cobertura)} ha de cobertura potencial. El piloto se propone por bloques de 100 ha, 6.2 millones de pesos cada uno",
              costo(r) + " si se cubriera toda la superficie potencial",
              "Con el cafetal en plena producción: " + beneficio(r),
              bc("1. Renovación"),
              "SADER e INIFAP",
              "Rendimiento por hectárea en los años 3, 5 y 7 contra parcelas sin renovar; plantas vivas al año 2"),
        p("""Aquí la selección de la parcela lo es todo. Si se renueva un cafetal de rendimiento promedio el resultado es negativo (−0.18 a 10
        años), porque se pierden dos cosechas mientras la planta nueva crece."""))


def plan():
    return sec(
        "Plan de Acción",
        p("""Hasta aquí presentamos lo que dicen los datos. Esta sección es lo que proponemos hacer con ellos. El orden de prioridad toma en
        cuenta tres cosas, cuánto regresa cada peso, cuánto cuesta equivocarse y qué tan fuerte es la evidencia, y se resume en la
        {t:plan}:"""),
        tabla("plan", ["", "Medida", "Decisión", "Costo"], [
            ["1", "Venta organizada en grupos de 200", "Financiar", "69 millones para 10% de los productores, una vez"],
            ["2", "Alerta temprana", "Financiar como prueba y medir su efecto", "0.9 millones al año"],
            ["3", "Asistencia técnica en seis municipios", "Piloto con grupo de comparación", "6,025 pesos por productor, dos años"],
            ["4", "Sombra en la zona cálida", "Piloto junto con los apoyos de CONAFOR", "1.8 millones por cada 100 ha"],
            ["5", "Renovación de cafetales", "Piloto solo en cafetales de muy bajo rendimiento", "6.2 millones por cada 100 ha"],
            ["6", "Seguro agrícola", "No masivo; cotizar una póliza de café", "778 pesos por hectárea y año"],
            ["", "Focalización de los apoyos", "Usar 10% de un año para la medida 1", "Sin dinero adicional"],
        ], "Medidas propuestas en orden de prioridad, en pesos de 2025.", anchos=[0.4, 3, 3.4, 3.2], alineacion="izquierda"),
        p("""Cada medida lleva una ficha con los mismos doce campos. El nivel de evidencia A significa que nuestros datos y la literatura coinciden,
        B que solo hay literatura y C que es un supuesto razonado. Ninguna medida llegó a A. Los escenarios de costo van de menor a mayor."""),
        subs=[pl_venta(), pl_alerta(), pl_produccion()])


def limitaciones():
    return sec(
        "Limitaciones",
        p("""Los resultados se deben leer con las siguientes limitaciones, empezando por las que más pueden cambiar las conclusiones:"""),
        lista(
            """El precio decide casi todas las cuentas y hay dos que no coinciden. En 2022 el SIAP registró 7.56 pesos por kilo en Veracruz y la encuesta de la OIC,
            en cuatro estados, 13 pesos. Usamos el del SIAP porque es de Veracruz y por municipio, y el otro quedó como sensibilidad.""",
            """No demostramos causalidad. Los factores del rendimiento son asociaciones entre 99 municipios, y los efectos de las medidas se midieron en otros lugares,
            como Uganda, Ruanda o una parcela experimental en Zentla.""",
            """El efecto del calor depende de la fuente de temperatura, de los atípicos y de medirlo con el mes más caluroso. Con TerraClimate es de −8.6% por grado, con ERA5-Land de −3.4% y sin
            atípicos de −3.0%, y los dos últimos no son significativos. Con la media de la primavera desaparece.""",
            """Los escenarios suponen que un año 1 °C más cálido se parece a un clima 1 °C más cálido, sin que los productores se adapten. Por eso los
            presentamos como un rango y no como un pronóstico.""",
            """El clima del año explica solo 2.2% de la variación del rendimiento dentro del municipio y la prueba RESET falla, de modo que hay una forma no
            lineal que no capturamos.""",
            """Las tipologías son gradientes (silueta de 0.24) y dos de ellas dependen de municipios atípicos. Los factores de insumos químicos y de variabilidad
            climática son débiles.""",
            """El modelo de alerta se probó con solo 32 malas cosechas y exagera el riesgo después de 2019, así que sirve para ordenar municipios y no para leer
            probabilidades.""",
            """El Censo Agropecuario registra dónde está la unidad y el SIAP dónde está el cultivo. En 30 municipios, con 13% de la producción, la
            superficie por unidad de una fuente es más del doble que la de la otra. Además, en las cabeceras urbanas del distrito de desarrollo rural de
            Fortín, como Córdoba, los porcentajes del censo pueden describir a productores que cultivan en otro municipio.""",
            """Los porcentajes del censo son de todas las unidades agrícolas del municipio y no solo de las de café.""",
            """Los escenarios bajo, medio y alto de las medidas combinan costos y efectos extremos. No son intervalos de confianza.""",
            """Faltaron costos que no encontramos con fuente: un seguro específico de café, la operación de una alerta, la conservación de agua y suelo y el
            sobreprecio por denominación de origen. Tampoco valoramos los beneficios ambientales.""",
            """Las hipótesis se redactaron cuando ya conocíamos parte de los resultados, a partir de las preguntas y los umbrales del plan del proyecto. Se
            deben leer como una forma de ordenar las respuestas y no como una prueba registrada de antemano.""",
            numerada=True))
