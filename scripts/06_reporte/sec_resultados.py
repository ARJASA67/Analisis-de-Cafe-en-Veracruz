"""Sección Resultados del reporte técnico: responde las preguntas P1 a P7 del proyecto.

La usa 02_contenido_reporte.py. Las tablas salen de los CSV de outputs/fase5.
"""
import json

from comun_reporte import F5, TIPOS, fig, lee, n, p, sec, tabla

TIPOS_CORTOS = ["Zona alta", "Tierra baja", "Sierra indígena"]


def tabla_productores():
    m = lee(F5 / "preguntas_municipios.csv")
    total, ha = m.prod_t.sum(), m.cosechada_ha.sum()
    filas = [[r.municipio, n(r.prod_t), f"{100 * r.prod_t / total:.1f}%", n(r.cosechada_ha), n(r.prod_t / r.cosechada_ha, 2)]
             for r in m.nlargest(5, "prod_t").itertuples()]
    filas.append(["Los 99 municipios", n(total), "100%", n(ha), n(total / ha, 2)])
    return tabla("productores", ["Municipio", "Producción (t)", "% del estado", "Superficie (ha)", "Rendimiento (t/ha)"], filas,
                 "Los cinco municipios que más café cereza producen, promedio anual 2019-2025.", anchos=[2.4, 1.6, 1.4, 1.6, 1.8])


def tabla_perfil():
    x = lee(F5 / "preguntas_perfil.csv").set_index("Unnamed: 0")
    up = json.loads((F5 / "beneficio_costo_resumen.json").read_text(encoding="utf-8"))["unidades"]
    cols = ["Veracruz", *TIPOS]
    filas = [["Unidades con café", *(n(up[c]["up"]) for c in cols)],
             ["Superficie de café por unidad (ha)", *(n(x.loc["ca22_cafe_sup_media_up_ha", c], 1) for c in cols)]]
    for k, et in [("ca22_pct_prod_65_mas", "Productores de 65 años o más"), ("ca22_pct_prod_indigena", "Productores indígenas"),
                  ("ca22_pct_fertilizantes", "Usan fertilizantes"), ("ca22_pct_asistencia_tecnica", "Recibieron asistencia técnica (a)"),
                  ("ca22_pct_obtuvo_credito", "Obtuvieron crédito"), ("ca22_pct_prob_costos", "Reportan costos altos (b)")]:
        filas.append([et, *(f"{x.loc[k, c]:.{1 if x.loc[k, 'Veracruz'] < 10 else 0}f}%" for c in cols)])
    return tabla("perfil", ["", "Veracruz", *TIPOS_CORTOS], filas,
                 "Perfil de los productores en el Censo Agropecuario 2022, ponderado por unidades con café. (a) De las unidades que usan alguna tecnología. (b) De las que reportan problemas.",
                 anchos=[3.4, 1.4, 1.4, 1.4, 1.6])


def tabla_bc():
    d = lee(F5 / "bc_medidas.csv")
    v = d[d.unidad_geo == "Veracruz"].set_index(["medida", "horizonte", "escenario"]).bc
    s = lee(F5 / "bc_sensibilidad.csv")
    g200 = s[(s.medida == "5. Venta organizada") & (s.caso == "grupos de 200")].set_index("horizonte").bc
    q = json.loads((F5 / "beneficio_costo_resumen.json").read_text(encoding="utf-8"))
    assert abs(v["1. Renovación", 10, "medio"] - q["bc_10"]["1. Renovación"]["medio"]) < 1e-9
    filas = []
    for k, et, ev in [("1. Renovación", "Renovación del cafetal", "B"), ("2. Sombra", "Sombra", "B"), ("3. Asistencia técnica", "Asistencia técnica", "B"),
                      ("4a. Alerta temprana", "Alerta temprana", "C"), ("4b. Seguro", "Seguro agrícola", "B"), ("5. Venta organizada", "Venta organizada, grupos de 100", "B")]:
        filas.append([et, *(n(v[k, h, "medio"], 2) for h in (5, 10, 15)), f"{n(v[k, 10, 'bajo'], 2)} a {n(v[k, 10, 'alto'], 2)}", ev])
    filas.append(["Venta organizada, grupos de 200", n(q["venta_grupos_200"]["Veracruz"]["5"], 2), n(g200[10], 2), n(g200[15], 2), "", "B"])
    return tabla("bc", ["Medida", "5 años", "10 años", "15 años", "De bajo a alto, 10 años", "Evidencia"], filas,
                 "Pesos que regresan por cada peso gastado en Veracruz, escenario medio. Evidencia B: solo literatura; C: supuesto razonado.",
                 anchos=[3.3, 1, 1.1, 1.1, 2, 1.2])


def tabla_sensibilidad():
    s = lee(F5 / "bc_sensibilidad.csv")
    s = s[s.horizonte == 10].set_index(["medida", "caso"]).bc
    ms = ["1. Renovación", "2. Sombra", "3. Asistencia técnica", "5. Venta organizada"]
    filas = [[et, *(n(s[m, c], 2) for m in ms)] for c, et in [
        ("central (medio)", "Resultado central"), ("tasa de 5%", "Tasa de descuento de 5%"), ("precio de la encuesta OIC", "Precio de la encuesta de la OIC (14.91 pesos por kilo)")]]
    return tabla("sensibilidad", ["Cambio", "Renovación", "Sombra", "Asistencia", "Venta (100)"], filas,
                 "Beneficio entre costo a 10 años, escenario medio, al cambiar un supuesto.", anchos=[4, 1.3, 1.1, 1.3, 1.4])


# ------------------------------------------------------------------ subsecciones
def r_donde():
    return sec(
        "¿Qué zonas producen más y cuáles menos?",
        p("""Los mayores productores son los municipios con más tierra sembrada. La {t:productores} muestra a los cinco
        primeros:"""),
        tabla_productores(),
        p("""Diez municipios producen 49% del café y 28 producen 80%. Por tipología, la zona alta central aporta 61%, la sierra
        indígena 21% y la tierra baja 18%. Al descomponer la diferencia de producción entre municipios, 99% viene de la superficie
        y solo 1% del rendimiento. Por eso Tezonapa es el primer lugar aunque cada hectárea le rinde 23% menos que el promedio."""),
        p("""Producir poco puede significar dos cosas distintas: tener poca tierra o aprovecharla mal. Para separarlas usamos dos
        cortes, 100 hectáreas y el rendimiento promedio del estado (1.84 t/ha), y quedaron los cuatro grupos de la
        {f:superficie_rendimiento}:"""),
        fig("superficie_rendimiento", "Superficie y rendimiento de cada municipio, 2019-2025. El tamaño del punto es la producción."),
        p("""Los 29 municipios chicos suman menos de 1% del café. Los que menos producen son Oluta, Apazapan, Acayucan, Papantla y
        Sayula de Alemán, donde el cultivo es marginal. El problema está en los 35 municipios grandes que rinden poco, con 1.58 t/ha
        en promedio: hacen 47% de la producción y concentran 89% de la brecha de rendimiento, es decir, de lo que falta para que
        cada municipio llegue al percentil 75 de su tipología. Entre los que tienen 100 hectáreas o más, los mejores rendimientos
        son los de Catemaco (3.05), Tenochtitlán (2.90) y Yecuatla (2.82), y los peores los de Texcatepec, Ilamatlán y Zacualpan,
        entre 1.26 y 1.27 t/ha, los tres en la sierra de Huayacocotla."""))


def r_factores():
    return sec(
        "¿Qué factores se asocian con el rendimiento?",
        p("""Para responder comparamos a los 99 municipios entre sí, con el rendimiento medio de 2003 a 2025 y los ocho factores de
        la etapa 1. El efecto de cada uno se ve en la {f:factores_rendimiento}:"""),
        fig("factores_rendimiento", "Cambio del rendimiento por una desviación estándar de cada factor, con intervalo de 95%."),
        p("""Los ocho factores explican 34% de la diferencia de rendimiento y el único significativo después de la corrección de Holm
        es la disponibilidad de agua: una desviación estándar más va con 9.9% más rendimiento (IC 95% de 4.6 a 15.4). De los
        factores no ambientales, ninguno pasa. La tecnificación y asistencia técnica da +0.8% (IC 95% de −4.3 a 6.3), pero en el
        estado solo 5.6% de las unidades que usan alguna tecnología recibe asistencia, así que casi no hay variación que medir. Este
        resultado no prueba que la asistencia no funcione."""),
        p("""También comparamos a los 10 municipios con mejor rendimiento contra los 10 peores, solo con los de 100 hectáreas o más.
        En los mejores usa fertilizante 51% de las unidades y en los peores 27% (p = 0.04). La semilla mejorada va de 32% a 16%, aunque
        no es concluyente (p = 0.08). Estas pruebas no están corregidas por el número de comparaciones, por lo que las tomamos como
        indicios. Además, los peores tienen más años malos, 33% contra 20%. Quiénes son los productores se resume en la
        {t:perfil}:"""),
        tabla_perfil(),
        p("""Son cafetales chicos, de 1.6 hectáreas en promedio, y uno de cada cuatro productores tiene 65 años o más. La diferencia más
        grande está en la sierra indígena, donde solo 24% de las unidades fertiliza, contra 67% en la tierra baja. El crédito llega a
        menos de una de cada veinte."""))


def r_brecha():
    return sec(
        "¿Cuánto se ganaría con producir mejor?",
        p("""Si cada municipio llegara al percentil 75 de su tipología con la misma superficie, Veracruz produciría unas 36,600
        toneladas más al año, 15% más. Al precio medio rural son 293 millones de pesos. El problema es que producir más también cuesta.
        De los 7.89 pesos que se pagan por kilo de cereza, 3.27 se van en cosecharlo y 2.74 en el mantenimiento que exige un cafetal más
        productivo {c:padron}, por lo que al productor le quedan unos 1.89 pesos. Entonces, de los 293 millones quedarían 69."""),
        p("""Con los costos de la encuesta de la OIC {c:oic}, que es otra fuente, el kilo adicional cuesta 6.58 pesos en lugar de 6.01 y
        el margen sería todavía menor. Es decir, el margen de mejora existe en el campo, pero con el precio actual casi no llega al
        bolsillo. Casi dos tercios de la brecha (64%) están en diez municipios, encabezados por Tezonapa, Coatepec, Emiliano Zapata,
        Atzalan y Cosautlán de Carvajal."""))


def r_clima():
    return sec(
        "¿Cómo afecta el clima a la producción?",
        p("""En el Desarrollo vimos que la zona cafetalera se calienta 0.33 °C por década en sus temperaturas máximas y que 1 °C más en
        primavera se asocia con menos rendimiento, aunque el tamaño del efecto no es firme. Aquí medimos cuánto y cuándo.
        Cabe aclarar que no atribuimos la pérdida al cambio climático de origen humano, porque eso requiere otro tipo de estudio."""),
        p("""Primero buscamos si hay una temperatura ideal comparando municipios, con los factores estructurales y sociales como
        controles. La {f:optimo_tmax} muestra la curva:"""),
        fig("optimo_tmax", "Rendimiento ajustado de cada municipio según su temperatura máxima media anual y óptimo estimado."),
        p("""El rendimiento es mayor alrededor de 22.7 °C de máxima media anual (IC 95% de 19.1 a 23.9) y de ahí en adelante baja. Con
        ERA5-Land el óptimo sale en 22.4 °C, casi igual. Hoy 69 de los 99 municipios están arriba de 22.7 °C y hacen 86% de la producción. Con la
        temperatura media en lugar de la máxima el óptimo sería de 17.9 °C, cerca de los 18 a 21 °C que da la literatura {c:damatta}, aunque no es
        significativo. Tampoco es una regla sin excepciones, porque los 10 municipios que mejor rinden son más cálidos que los 10 peores (26.6 contra
        25.1 °C de máxima). La altitud por sí sola no tiene un óptimo, importa por la temperatura que trae. Con la lluvia ocurre algo parecido
        a lo del factor de agua: las zonas más lluviosas rinden más, pero un año seco no baja el rendimiento de un municipio."""),
        p("""Después le pusimos fecha al calentamiento con dos caminos, la tendencia de 2003 a 2025 y los escenarios de la UNAM
        {c:unam}, como se observa en la {f:calendario}:"""),
        fig("calendario", "Calentamiento de la máxima de primavera sobre la base 2019-2025 según la tendencia y los escenarios RCP 4.5 y RCP 8.5."),
        p("""El primer grado llegaría entre 2032, si sigue la tendencia, y 2049, en el escenario RCP 8.5. El segundo, entre 2041 y 2066.
        La pérdida por +1 °C es la de la {t:escenarios}: de 189 a 277 millones de pesos al año con TerraClimate y de 144 a 184
        con ERA5-Land. De esas cuatro estimaciones solo una es significativa."""),
        p("""También lo contrastamos con GAEZ, el modelo de aptitud agrícola de la FAO {c:gaez}, y no coincide del todo. Según ese modelo la aptitud de
        la zona cafetalera no baja, sube de 10% a 18% hacia mediados de siglo según el escenario y si se cuenta o no el efecto del CO₂. La mejora se concentra en los 30
        municipios más frescos. En los 69 que ya están arriba del óptimo, sin el efecto del CO₂, sube apenas de 1% a 5%. GAEZ no considera la roya ni el calor
        extremo de primavera, pero es una razón más para leer nuestros escenarios como un rango y no como un pronóstico."""),
        p("""Aparte de esa pérdida futura están las malas cosechas de hoy. La {f:mapa_riesgo} presenta su frecuencia y lo que cuestan:"""),
        fig("mapa_riesgo", "Frecuencia de mala cosecha en 2006-2025 y pérdida esperada por año con el clima actual."),
        p("""Los dos mapas señalan lugares distintos. Las malas cosechas son más frecuentes en Xalapa, Jalcomulco, Texcatepec y Zacualpan
        (45% de los años), pero el dinero se pierde sobre todo en Huatusco (13.9 millones al año), Coatepec (12.2), Atzalan (11.0) y
        Totutla (10.6). El total del estado es de 181 millones y depende mucho del periodo: con los años de la roya serían 263 y con
        2019-2025, apenas 31."""),
        p("""Por último, probamos si los ciclones del año anterior anuncian una mala cosecha. En la comparación simple parece que sí, porque
        después de una declaratoria 28.5% de las cosechas fue mala contra 23.4% sin ella. Sin embargo, al controlar por lo demás en el
        modelo L2 el resultado se invierte, con una razón de momios de 0.58 (IC 95% de 0.43 a 0.79). Como el signo depende de los
        controles, no lo reportamos como hallazgo."""))


def r_adaptacion():
    return sec(
        "¿Cómo reducir el daño?",
        p("""Veracruz no puede frenar el calentamiento global, pero sí reducir lo que le cuesta. Esta respuesta se apoya en la
        literatura y no en nuestros modelos. La medida más directa contra el calor es la sombra. Un metaanálisis encuentra de 2 a 4 °C
        menos en el dosel y menores momios de perder la cosecha por el clima (razón de momios de 0.67, IC 95% de 0.56 a 0.80), con el mejor
        resultado entre 30% y 60% de cobertura {c:patil}. Los propios autores desconfían de su heterogeneidad de 0%, y otro estudio con
        18 cultivares encuentra respuestas que van de neutras a negativas {c:koutouleas}. Además, 66% de los productores encuestados
        por la OIC ya tiene más de 40% de sombra {c:oic}, así que la medida es para el otro tercio."""),
        p("""La segunda son las variedades tolerantes a la roya, siempre que también produzcan. En un ensayo en Zentla las variedades
        Colombia dieron 29% más cereza por planta que las Typica, mientras que la Oro Azteca dio 4% menos {c:lopez}. La
        ganancia depende de la variedad y no de que sea tolerante."""),
        p("""En cuanto a mitigación, en Huatusco, Ixhuatlán del Café y Zentla se midieron 565 toneladas de carbono por hectárea en el
        bosque mesófilo, de 108 a 478 en cafetales con sombra, de 147 a 203 en café a pleno sol y 99 en potrero {c:valdes}. Lo que más
        ayuda es que el cafetal no se convierta en potrero y que el bosque no se convierta en cafetal. Como solo hay un sitio por
        sistema, no calculamos una captura para todo el estado."""))


def r_venta():
    return sec(
        "¿Qué pasa con el precio?",
        p("""Hasta aquí el precio aparece en todas las cuentas, por lo que lo comparamos con el internacional. Los dos precios y la parte
        que recibe el productor se muestran en la {f:precios}:"""),
        fig("precios", "Precio internacional del arábica y precio medio rural de Veracruz en términos reales, y parte que recibe el productor."),
        p("""De 2003 a 2019 el productor recibía alrededor de 42% del precio internacional. De 2020 a 2025 recibió 31.4% y en 2025 solo
        22%. Ese año el arábica subió 70% en pesos reales y el precio rural 4%. En los 22 años de la serie, cuando el precio internacional
        sube 10% el rural sube 3% en el mismo año (elasticidad de 0.30, IC 95% de 0.09 a 0.51)."""),
        p("""Si el productor recibiera la misma parte que en 2003-2007 (40.4%), en 2019-2025 habría cobrado 2,176 pesos más por tonelada:
        243,116 × 2,176 = 529 millones de pesos al año. No es una meta que se alcance con una política estatal, pero sirve para comparar.
        Son casi ocho veces los 69 millones netos de cerrar la brecha de rendimiento."""),
        p("""Para mejorar el precio, la encuesta de la OIC encuentra que las cooperativas, los exportadores y los procesadores pagan de
        10% a 12% más que el intermediario local, y que solo 17% de los productores está organizado {c:oic}. El beneficiado húmedo se
        paga cerca de 8% más y la certificación de 6% a 7%. La denominación de origen Café Veracruz todavía no la recomendamos, porque
        su consejo regulador está suspendido desde 2011 y sin él no hay quien certifique {c:perez}."""))


def r_bc():
    return sec(
        "¿Qué medidas recuperan su costo?",
        p("""Con todo lo anterior evaluamos seis medidas. Antes de comparar sus costos conviene decir en qué consiste cada una:"""),
        tabla("que_es_medida", ["Medida", "En qué consiste"], [
            ["Venta en grupos de 200", "200 productores o más juntan su cosecha y la venden directo a cooperativas, exportadores o procesadores, sin pasar por el intermediario local, para recibir mejor precio"],
            ["Alerta temprana", "Un aviso anual: con la historia de cada municipio, el modelo señala cuáles tienen más riesgo de una mala cosecha, y dos técnicos les avisan para que se preparen a tiempo"],
            ["Seguro agrícola", "El productor paga una cuota (prima) y, si su cosecha cae más de 15%, el seguro cubre la parte de la pérdida que pasa de ese límite"],
            ["Asistencia técnica", "Dos años de acompañamiento en el campo para podar, fertilizar y controlar plagas"],
            ["Renovación del cafetal", "Cambiar cafetos viejos o que casi no producen por variedades que resisten la roya y producen más"],
            ["Sombra", "Sembrar árboles entre los cafetos hasta cubrir de 30% a 60% del terreno, para protegerlos del calor"]],
            "Las seis medidas en las que se puede invertir.", anchos=[2.4, 7.4], alineacion="izquierda"),
        p("""Los resultados para Veracruz quedaron de la siguiente manera:"""),
        tabla_bc(),
        p("""Ninguna de las tres medidas para producir más recupera su costo en 10 años. Por cada peso, la renovación regresa 22
        centavos, la asistencia 28 y la sombra 6. El seguro sale casi en 1, que es lo esperado de una prima justa, porque reparte el riesgo
        pero no crea valor. La alerta temprana da 1.20, aunque depende de un supuesto nuestro, que el aviso evite 1% de la pérdida. Se
        paga a partir de 0.84%. La {f:beneficio_costo} permite ver qué tan anchos son los rangos:"""),
        fig("beneficio_costo", "Beneficio entre costo de cada medida a 10 años. La línea une los escenarios bajo y alto, y el punto es el medio."),
        p("""La venta organizada es la que cambia más con el diseño. El apoyo público es por grupo y no por persona, de modo que con 50
        socios regresa 0.47, con 100 regresa 0.94 y con 200 regresa 1.89. Para recuperarse en 10 años se necesitan 107 socios. Con
        200, las tres tipologías superan 1: 2.30 en la tierra baja, 1.88 en la zona alta y 1.65 en la sierra indígena."""),
        p("""Para saber qué tanto dependen estos resultados de los supuestos, cambiamos la tasa y el precio:"""),
        tabla_sensibilidad(),
        p("""El precio es lo que más pesa. Aun con el de la encuesta de la OIC, que es casi el doble del que registra el SIAP, las tres
        medidas de producción siguen debajo de 1. La renovación necesitaría 24.3 pesos por kilo, o 10.8 toneladas por hectárea, para
        recuperarse en 10 años. Otros estudios son más optimistas, con una tasa interna de retorno de 15% a 17% en Ixhuatlán del Café
        {c:padron} y un beneficio entre costo de 1.30 en Huatusco a 30 años {c:ayala}. La diferencia es que sus productores rinden más que
        el promedio del estado y que comparan contra no tener cafetal, mientras que nosotros comparamos contra el cafetal que ya existe."""))


def resultados():
    return sec(
        "Resultados",
        p("""En esta sección respondemos las tres preguntas del proyecto: los municipios que rinden mejor y peor, el clima y las inversiones. Salvo que se indique otra cosa, la producción, la
        superficie y el rendimiento son promedios anuales de 2019 a 2025, los pesos son de 2025 y las toneladas son de café cereza. El rendimiento son las
        toneladas que da cada hectárea cosechada."""),
        subs=[r_donde(), r_factores(), r_brecha(), r_clima(), r_adaptacion(), r_venta(), r_bc()])
