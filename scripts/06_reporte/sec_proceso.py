"""Secciones del documento completo sobre el proceso: alcance, decisiones, errores y escalabilidad.

Las decisiones y los errores vienen de docs/fases. La clave de cada decisión es la misma que usan esos documentos.
"""
from comun_reporte import RAIZ, lee, lista, n, p, sec, sg, tabla

COMPLETO = RAIZ / "outputs" / "fase6" / "completo"


# ------------------------------------------------------------------ alcance
def alcance():
    return sec(
        "Alcance",
        p("""Antes de descargar el primer archivo escribimos un plan con siete preguntas y, junto a cada una, qué tanto la podían responder los datos públicos. Tres se
        responden directamente y cuatro necesitaron un ajuste, como se muestra en la {t:alcance}:"""),
        tabla("alcance", ["", "Pregunta", "¿Se puede?", "Cómo se responde"], [
            ["P1 y P2", "¿Qué zonas producen más café y cuáles menos?", "Sí", "Producción y rendimiento por municipio, porque producir mucho no es lo mismo que producir bien"],
            ["P3", "¿Cómo mejorar ambas?", "Con ajuste", "Los datos muestran asociaciones y no causas, así que cada recomendación lleva su nivel de evidencia"],
            ["P4", "¿Cómo afecta el cambio climático a la producción?", "Con ajuste", "Se mide cuánto cambia el rendimiento por grado o por milímetro. No se atribuye la pérdida al calentamiento de origen humano"],
            ["P5", "¿Cómo reducirlo o frenarlo?", "Reformulada", "Veracruz no puede frenar el calentamiento global. Se responde qué medidas de adaptación existen y cuánto cuestan"],
            ["P6", "¿Qué estrategias mejoran la venta y la producción?", "Con ajuste", "La brecha de precio se calcula con datos propios y el efecto de cada estrategia viene de estudios publicados"],
            ["P7", "¿Qué factores no ambientales afectan la producción?", "Sí", "Censos de 2020 y 2022 por municipio. Es una sola foto, así que compara municipios y no cambios en el tiempo"],
        ], "Las siete preguntas del proyecto y su viabilidad.", anchos=[0.9, 2.8, 1.6, 4.7], alineacion="izquierda"),
        subs=[
            sec("Lo que este proyecto no hace",
                lista("No afirma causalidad, porque no hay un experimento ni un diseño que la sostenga.",
                      "No mide emisiones ni captura de carbono con datos propios.",
                      "No hace su propio modelo de clima. Aplica cambios sencillos, como 1 °C más, a los coeficientes estimados, y usa los escenarios de la UNAM solo para ponerles fecha.",
                      "No trabaja por parcela. La unidad más pequeña es el municipio, y dentro de un municipio hay cafetales abandonados junto a otros muy productivos.",
                      "No vende ni cotiza un seguro. La cuenta del seguro usa una prima agrícola general porque no encontramos una de café.")),
            sec("Criterios de éxito y entregables",
                p("""El plan también decía cómo saber si el proyecto había salido bien. En la {t:criterios} está cada criterio con lo que logramos y lo que no:"""),
                tabla("criterios", ["Criterio", "Resultado", "Detalle"], [
                    ["Las siete preguntas tienen respuesta o una reformulación justificada", "Cumplido", "Sección Resultados, con una subsección por tema"],
                    ["Se aplican los seis métodos con sus supuestos documentados", "Cumplido", "Cuatro de los seis supuestos de la regresión fallan y se dice qué se hizo con cada uno"],
                    ["Cada recomendación tiene costo, beneficio y nivel de evidencia", "Cumplido", "Siete fichas de doce campos. Ninguna medida llegó al nivel A"],
                    ["Un tercero puede reproducir todas las cifras desde los datos crudos", "En parte", "Todo corre con un comando y dio lo mismo en una copia limpia, pero en la misma computadora. Nadie más lo ha corrido"],
                ], "Criterios de éxito del plan.", anchos=[3.6, 1.3, 4.6], alineacion="izquierda"),
                p("Los seis entregables del plan son los siguientes:"),
                tabla("entregables", ["Entregable", "Dónde está"], [
                    ["Base municipal limpia con diccionario de variables", "Se genera con los scripts de limpieza. No se sube al repositorio por su tamaño; se sube el manifiesto con la huella de cada archivo crudo"],
                    ["Repositorio con scripts reproducibles", "Una carpeta por fase y un script que corre todo"],
                    ["Reporte técnico con las seis etapas", "Documento aparte, incluido completo aquí"],
                    ["Plan de acción con presupuesto", "Sección Plan de Acción"],
                    ["Mapas de tipologías, rendimiento y riesgo", "{f:mapa_tipologias}, {f:mapa_produccion_rendimiento} y {f:mapa_riesgo}"],
                    ["Resumen ejecutivo de dos páginas", "Documento aparte, dirigido a SADER y SEDARPA"],
                ], "Entregables del proyecto.", anchos=[3.6, 5.6], alineacion="izquierda")),
        ])


# ------------------------------------------------------------------ decisiones
ENC = ["", "Tema", "Qué decidimos", "Qué descartamos y por qué"]
ANCHOS = [0.85, 2, 3.1, 4]


def t_dec(clave, pie, *filas):
    return tabla(clave, ENC, filas, pie, anchos=ANCHOS, alineacion="izquierda")


def decisiones():
    return sec(
        "Decisiones y Alternativas Descartadas",
        p("""Un análisis como este está lleno de puntos donde se pudo tomar otro camino. Los fuimos anotando con una clave conforme aparecían, y aquí están todos con la alternativa que se
        quedó fuera. Lo hacemos por dos razones: para que quien no esté de acuerdo sepa exactamente qué cambiar, y porque un resultado se lee distinto cuando se conocen las
        opciones que había."""),
        subs=[
            sec("Datos y limpieza",
                p("Primero están las decisiones sobre datos dudosos, que revisamos uno por uno contra otras fuentes:"),
                t_dec("dec_datos", "Decisiones de la revisión de los datos (Fase 2).",
                      ["A1", "Unidad del café en el censo", "Cereza", "Pergamino. Una tonelada equivale a unas 5 de cereza y la diferencia con el SIAP sería enorme. El censo no dice la unidad"],
                      ["A2", "Censo contra SIAP", "El SIAP manda en producción y el censo solo describe la estructura", "Usar la producción del censo, que concentra el café en cabeceras urbanas como Córdoba"],
                      ["A3", "Rendimientos muy altos de Catemaco, 2006-2008", "Conservarlos y marcarlos", "Borrarlos e imputarlos. No hay otra fuente que los corrija, porque el Observatorio trae lo mismo que el SIAP"],
                      ["A4", "26 filas con siembra y sin cosecha", "Tratarlas como faltantes", "Tratarlas como cosecha cero, que bajaría el rendimiento sin evidencia de un siniestro"],
                      ["A5", "42 huecos del SIAP", "Dejarlos vacíos e imputarlos después", "Ponerlos en cero. Altotonga produce unas 5,000 toneladas al año y un cero no es creíble"],
                      ["B1", "Tres extremos diarios de las estaciones", "Conservarlos con una marca de duda", "Borrarlos. Dos heladas se confirman con otras fuentes; los 48 °C de San Juanillo probablemente son 38 mal capturados"],
                      ["B2", "Estaciones Naranjos y Tamos", "Fuera de la validación", "Usarlas. Naranjos tiene un salto de instrumento en 2012 y Tamos pocos datos"],
                      ["C1 y C2", "Ciclones y declaratorias por municipio", "Sistema de Consulta de Declaratorias de CENAPRED, de 2000 a 2024", "Capturar a mano solo ocho huracanes o quedarse con 2019-2024"],
                      ["C3 y C4", "Nombres de municipios mal escritos", "Tabla de equivalencias y contexto del registro", "Adivinar los ambiguos. Tres registros se quedaron fuera"],
                      ["C5", "Eventos de temperatura extrema", "Un grupo de calor y otro de frío", "Un solo grupo que mezclaba heladas con olas de calor"],
                      ["D1", "Base de los porcentajes del censo", "Cada porcentaje está sobre su subgrupo", "Suponer que todos son sobre el total de unidades, que es falso"],
                      ["D2", "Índice de marginación de 2010 y 2015", "Usar las versiones recalculadas con el método de 2020", "Las originales, que no son comparables entre años"],
                      ["D3", "Altitud del cafetal", "Modelo de elevación con el mapa de café, solo entre 300 y 1,800 m", "La altitud de las localidades, que mide dónde vive la gente y no dónde está el cafetal"],
                      ["E1", "Año del clima", "Armar el panel con el mismo año y el anterior", "Escoger uno sin probarlo"],
                      ["E2", "Precio internacional", "Promedio del ciclo cafetalero, de octubre a septiembre", "El año calendario, que mezcla dos cosechas. Quedó como alternativa"])),
            sec("Preparación de los modelos",
                p("""Después vienen las decisiones previas al modelado. En los documentos de trabajo la clave D se usó dos veces, por lo que aquí las de esta etapa llevan una M:"""),
                t_dec("dec_supuestos", "Decisiones antes de modelar (Fases 2 y 3).",
                      ["D1-M", "Huecos del rendimiento", "Imputar, marcar cada valor y correr los modelos con y sin ellos", "Modelar solo sin ellos. La prueba con imputados muestra que no cambian la conclusión"],
                      ["D2-M", "Clima del año o del anterior", "El del mismo año, por AIC", "El del año anterior, que es peor por 20 a 36 puntos"],
                      ["D3-M", "166 rendimientos atípicos", "Conservarlos y contrastar con regresión MM", "Borrarlos. Son desplomes que ocurrieron"],
                      ["D4-M", "Variables de las estaciones", "Solo para validar", "Usarlas como predictores con más de 70% de vacíos"],
                      ["D5-M", "Referencia de la mala cosecha", "Promedio móvil de cinco años", "Promedio fijo de 2006-2013, que mide lo que no se recuperó y no los golpes. Quedó como contexto"],
                      ["D6-M", "Datos crudos en el repositorio", "Fuera; se sube el manifiesto con sus huellas", "Subirlos. Pesan demasiado y se pueden volver a descargar"],
                      ["D7-M", "Figuras con etiquetas encimadas", "Corregirlas antes del reporte", "Dejarlas como estaban"],
                      ["F1", "Escala del rendimiento", "Logaritmo", "Toneladas, que tiene residuos más normales pero falla más en forma y varianza, y Box-Cox con 0.75, que es difícil de interpretar"],
                      ["F2", "Errores estándar", "Driscoll-Kraay", "Agrupados por municipio, que ignoran que todos comparten el clima del año. Quedaron como sensibilidad"],
                      ["F3", "Método de imputación", "Efectos fijos más residuo interpolado", "Solo efectos fijos, con 45% más error"],
                      ["F4", "Bloques para los factores", "Tres: estructural, social y clima", "Juntar lo estructural con lo social, que baja el KMO y es más difícil de nombrar"],
                      ["F5", "Atípicos multivariados", "Conservarlos y repetir sin ellos", "Excluirlos. Son municipios reales y distintos, no errores"])),
            sec("Modelos y escenarios",
                p("En los modelos es donde más opciones había:"),
                t_dec("dec_modelos", "Decisiones de los modelos (Fase 4).",
                      ["G1", "Factores del bloque social", "Dos", "Uno, como sugería el análisis paralelo de componentes"],
                      ["G2", "Nombres de factores y tipologías", "Nombres descriptivos según sus cargas", "No se evaluó otra opción"],
                      ["G3", "Número de tipologías", "Tres", "Dos, que solo separa la sierra indígena del resto"],
                      ["G4", "LDA o QDA", "LDA, aunque falla la prueba M de Box", "QDA, que clasifica peor con grupos de 22 municipios"],
                      ["G5", "Umbral de temperatura", "Ninguno; regla de cuatro condiciones", "La regla de solo AIC, que adoptaba un umbral en el borde de la rejilla y no significativo"],
                      ["G6", "Modelo de los escenarios", "Dos modelos, reportados como rango", "Uno solo, que daría una falsa sensación de precisión"],
                      ["G7", "Modelo de alerta", "Reportar el que usa clima y el que no, y compararlos", "Escoger uno y no mostrar el otro"],
                      ["G8", "Periodo base", "2019-2025", "Toda la serie o los últimos tres años. El elegido es el café de hoy, después de la roya"],
                      ["G9", "Tasa de descuento", "10% real", "Agregar 5%. Se dejó solo para una medida que quedara cerca de recuperar su costo"],
                      ["G10", "Techo de inversión", "Pérdida completa desde el primer año", "Pérdida que crece poco a poco. El elegido es más simple y es una cota superior"],
                      ["G11", "Efecto del clima por tipología", "Uno común", "Uno por tipología. La diferencia no es significativa (p = 0.47 y 0.65)"],
                      ["G12", "Pérdida por malas cosechas", "Segunda línea de presupuesto, que no se suma a la primera", "Dejarla solo como ilustración"],
                      ["G13", "Meta de rendimiento", "Percentil 75 de la tipología", "Percentil 90 o el mejor municipio, que inflan la meta con lugares de pocas hectáreas"],
                      ["G14", "Años para la probabilidad de mala cosecha", "2006-2025, con dos periodos como sensibilidad", "Solo 2019-2025, que tiene 32 eventos"],
                      ["G15", "Fuentes nuevas", "Clima diario, GAEZ y escenarios de la UNAM", "Dejarlas como recomendación para otro estudio"],
                      ["G16", "Fecha del calentamiento", "Rango entre la tendencia y los escenarios", "Una sola de las dos, cuando no coinciden"],
                      ["G17", "Papel de GAEZ", "Contraste externo", "Variable de los modelos. No explica el rendimiento"],
                      ["G18", "Capas de GAEZ sin CO₂", "Descargarlas para separar los dos efectos", "Reportar solo las que incluyen CO₂"],
                      ["G19", "Variables diarias en la regresión", "Ninguna; se reportan como prueba", "Cambiar el mes más caluroso por días arriba de 30 °C, que empeora el AIC"],
                      ["G20", "El −8.6% por grado", "Dejarlo como estimación principal y mostrar al lado la de ERA5-Land", "Decirlo solo en las limitaciones, o usar como principal la fuente con menos detalle"])),
            sec("Dinero, plan y documento",
                p("Por último están las decisiones que definieron las recomendaciones y la forma del reporte:"),
                t_dec("dec_plan", "Decisiones del plan y del reporte (Fases 5 y 6).",
                      ["H1", "Precio principal", "El del SIAP", "El de la encuesta de la OIC, que es de cuatro estados. Aun con él, la renovación, la sombra y la asistencia no recuperan su costo"],
                      ["H2", "Horizonte", "5, 10 y 15 años", "Solo 5 y 10, que juzgan a la mitad un cafetal renovado"],
                      ["H3", "Efecto de la asistencia técnica", "4.1%", "7.3%, el promedio de los dos operadores de Uganda. Con ese, el regreso sube de 0.28 a 0.44 por peso y la conclusión no cambia"],
                      ["H4", "Municipios del piloto de asistencia", "Seis", "Los 11 que daba la regla. En cinco, las toneladas por productor no cuadran con el censo"],
                      ["H5", "Beneficio de la alerta", "Descontar lo que cuesta cosechar", "La pérdida bruta, que la hacía ver mejor (2.04 en lugar de 1.20)"],
                      ["H6", "Tamaño del plan", "Financiar la venta y la alerta; lo demás, como pilotos", "Cubrir todo el potencial, unos 2,700 millones en renovación y sombra que regresarían mucho menos de lo que cuestan"],
                      ["H7", "Dos frases de documentos anteriores", "Corregirlas en su lugar", "Aclararlas solo en el documento nuevo"],
                      ["H8", "Supuestos del cálculo", "Dejarlos explícitos, con su sensibilidad o su aviso", "Cambiar alguno"],
                      ["I1", "Hipótesis", "Conservarlas y decir que se redactaron con parte de los resultados a la vista", "Cambiarlas"],
                      ["I2", "Reflexión personal", "Conservarla", "Reescribirla"],
                      ["I3", "Tres tipologías", "Conservarlas y reportar que con Ward dos grupos también eran estables", "Cambiar a dos y repetir las etapas 3 a 6"],
                      ["I4", "Socios para el equilibrio de la venta", "107", "106, que era un mal redondeo de 106.01"],
                      ["I5", "Prueba de reproducción", "Correr todo desde los crudos ya descargados en una copia limpia", "No hacerla, o volver a descargar todo, que tarda horas"],
                      ["I6", "Forma de correr el proyecto", "Un solo comando", "Los comandos de cada fase por separado"],
                      ["I7", "Repositorio", "Subir todas las fases con un README al día", "Hacer solo una de las dos cosas"]),
                p("""Si tuviéramos que señalar las que más pesan en el resultado, serían tres: el precio del SIAP (H1), porque decide qué medidas se pagan; la segunda fuente de temperatura (G20), porque
                le quitó firmeza al efecto del calor; y descontar la cosecha en la alerta (H5), porque nos obligó a medir todas las opciones con la misma regla.""")),
        ])


# ------------------------------------------------------------------ errores
def errores():
    return sec(
        "Errores y Correcciones",
        p("""No todo salió a la primera. En esta sección están los errores que encontramos, cómo los detectamos y qué cambió. Los dividimos en dos: los nuestros, que sí podían alterar las
        conclusiones, y los tropiezos con las fuentes, que costaron tiempo pero no resultados."""),
        subs=[
            sec("Errores propios",
                p("""En la {t:errores} van en el orden en que aparecieron:"""),
                tabla("errores", ["Qué estaba mal", "Cómo se detectó", "Qué cambió"], [
                    ["Los 360 archivos de TerraClimate traían solo diciembre", "Al empezar la limpieza, porque la verificación revisaba que el archivo existiera y no cuántos meses tenía",
                     "Se pidieron los 12 meses, se bajaron de nuevo y la verificación ahora los cuenta"],
                    ["La regla de escoger umbrales solo por AIC adoptaba uno falso", "El umbral elegido estaba en el borde de la rejilla, no era significativo y empeoraba la prueba RESET",
                     "Se agregaron esas condiciones y ninguno pasó. La regla se hizo más estricta después de ver el resultado, y así lo decimos"],
                    ["El −8.6% por grado se iba a reportar como un efecto firme", "Se repitió con ERA5-Land y salió −3.4%, sin significancia",
                     "Los escenarios se reportan con las dos fuentes: 1 °C más cuesta de 7.5% a 14.4% de la producción"],
                    ["La alerta temprana no descontaba el costo de cosechar el café que salva", "Al comparar su cálculo con el de las demás medidas", "Su regreso bajó de 2.04 a 1.20 por peso"],
                    ["Las toneladas por productor no son confiables en algunos municipios", "El SIAP daba de 3 a 10 veces más hectáreas por unidad que el propio censo", "El piloto de asistencia pasó de 11 a 6 municipios"],
                    ["Un AUC redondeado a 0.85", "Al revisar los valores con todos sus decimales", "Es 0.84"],
                    ["El reporte decía que el efecto del calor era negativo siempre", "El cotejo de cada frase contra las tablas",
                     "Solo es negativo con el mes más caluroso de la primavera. Con la media desaparece"],
                    ["No se mencionaba que Ward con dos grupos también era estable", "El mismo cotejo", "Se reporta junto a la elección de tres (Jaccard de 0.79 y silueta de 0.27)"],
                    ["106 socios para recuperar el costo de la venta", "El equilibrio exacto es 106.01", "Son 107"],
                    ["La mejora de aptitud de GAEZ en las zonas cálidas decía 6%", "Era la cifra de otro periodo", "Es de 1% a 5%"],
                ], "Errores propios y su corrección.", anchos=[3.2, 3.4, 3.4], alineacion="izquierda"),
                p("""El primero era el más grave. Con un solo mes por año el resto del proyecto habría corrido sin quejarse, con promedios anuales que en realidad eran de diciembre.
                Desde entonces ninguna descarga se da por buena solo porque el archivo abre."""),
                p("""Varios de los demás salieron del mismo lugar: un script que busca cada frase con cifras del reporte y la compara con la tabla de donde salió. Busca la frase completa y no el
                número suelto, para que un número correcto en la frase equivocada también falle. Al final quedaron 233 reglas en el reporte y 31 en el resumen, y todas cuadran.""")),
            sec("Tropiezos con las fuentes",
                tabla("tropiezos", ["Problema", "Solución"], [
                    ["Las direcciones del SIAP, de CONAPO y del repositorio de la UNAM que teníamos ya no existían", "Buscar los portales nuevos y anotar la dirección de cada archivo en el manifiesto"],
                    ["El SIAP cambia los encabezados de un año a otro", "Una tabla de equivalencias"],
                    ["El catálogo de estaciones del SMN devolvía error", "Recorrer todas las claves de Veracruz y leer las coordenadas de cada archivo"],
                    ["El servidor del SMN cortaba la conexión con seis descargas a la vez", "Bajar a tres y reintentar las que fallaron"],
                    ["INEGI y datos.gob.mx entregan una página de error como si fuera el archivo", "Rechazar cualquier descarga que en realidad sea una página web"],
                    ["La serie de inflación de INEGI que usábamos se dejó de actualizar en 2024", "Cambiar a la serie que la continúa, con los mismos valores en los años comunes"],
                    ["CENAPRED no traía los municipios de los huracanes grandes", "El Sistema de Consulta de Declaratorias, validado con 11 declaratorias del Diario Oficial"],
                    ["El mapa de café MapSPAM pone cafetales en llanuras sin café", "Usarlo solo entre 300 y 1,800 metros de altitud"],
                    ["El producto diario de ERA5-Land llevaba más de tres horas en la fila sin avanzar", "Bajar los datos por hora y calcular los extremos de cada día nosotros"],
                    ["Un apagón dañó los archivos de 2025 a media descarga", "Volver a armar ese año"],
                ], "Problemas con las fuentes de datos.", anchos=[4.6, 5], alineacion="izquierda")),
            sec("Lo que no se comprobó",
                lista("""La corrida completa se hizo en la misma computadora y con las mismas versiones. Demuestra que el resultado se repite, no que el método esté libre de errores.""",
                      """Para esa corrida no se volvieron a descargar los datos. Si una fuente publica una versión corregida, las cifras pueden cambiar.""",
                      """Algunas cifras de contexto sobre costos se leyeron solo en el resumen de un buscador. Están marcadas en el documento de costos del repositorio y ninguna entra en un cálculo.""",
                      """Las direcciones de INEGI no se pudieron comprobar de manera automática porque piden un captcha.""")),
        ])


# ------------------------------------------------------------------ escalabilidad
def escalabilidad():
    d = lee(COMPLETO / "cafe_por_estado.csv").set_index("estado")
    d = d[d.produccion_2025_t > 0]
    top = d.head(8)
    filas = [[k, x.municipios_cafetaleros.__int__(), n(x.produccion_2025_t), f"{n(x.pct_nacional_2025, 1)}%", n(x.rend_2003_2007, 2), n(x.rend_2021_2025, 2), sg(x.cambio_rend_pct, 0)]
             for k, x in top.iterrows()]
    c = lee(COMPLETO / "perennes_veracruz.csv").set_index("cultivo").municipios_2025
    tot, otros = int(d.municipios_cafetaleros.sum()), int(d.municipios_cafetaleros.sum() - d.loc["Veracruz"].municipios_cafetaleros)
    baja = [k for k in ("Chiapas", "Puebla", "Oaxaca")]
    assert all(d.loc[k].cambio_rend_pct < d.loc["Veracruz"].cambio_rend_pct for k in baja)
    return sec(
        "Escalabilidad",
        p("""¿Qué pasaría si este mismo trabajo se hiciera más grande? Lo que sigue es una propuesta y no un resultado. Lo único que calculamos es el tamaño que tendría, con los archivos que
        ya están descargados."""),
        subs=[
            sec("A los demás estados cafetaleros",
                p("""Es el paso más natural. El SIAP publica un solo archivo por año para todo el país y los dos censos, la marginación y TerraClimate también son nacionales. Aplicamos a todos los
                estados la regla que usamos en Veracruz, cosecha en al menos 10 de los 23 años, y esto es lo que hay:"""),
                tabla("estados", ["Estado", "Municipios cafetaleros", "Producción 2025 (t)", "Parte nacional", "t/ha 2003-2007", "t/ha 2021-2025", "Cambio"], filas,
                      "Los ocho estados con más producción de café cereza, con datos del SIAP {c:siap}.", anchos=[2, 1.7, 1.8, 1.3, 1.4, 1.4, 1.1]),
                p(f"""En el país hay {tot} municipios que cumplen la regla, así que faltarían {otros}. Además, la pregunta vale la pena fuera de Veracruz: en Chiapas, Puebla y Oaxaca el rendimiento cayó
                todavía más que aquí. Con {tot} municipios los factores del censo tendrían casi cinco veces más observaciones, que es justo lo que le faltó a nuestro análisis entre municipios. Cabe aclarar que
                estos cambios son de los datos tal como se publican. En los estados chicos un cambio enorme puede ser de captura, y no los revisamos como a los de Veracruz."""),
                p("""Lo que sí habría que rehacer es la revisión manual de datos dudosos, el mapa de altitud, las declaratorias de desastre por estado y las tipologías, porque nada garantiza que
                los tres grupos de Veracruz existan en la Sierra Madre de Chiapas.""")),
            sec("A otros cultivos perennes",
                p(f"""El método no depende del café, sino de tener un rendimiento anual por municipio y un cultivo que no cambia de lugar cada año. En Veracruz el SIAP de 2025 registra caña de azúcar en
                {c['Caña de azúcar']} municipios, naranja en {c['Naranja']} y limón en {c['Limón']}. Para ellos servirían casi sin cambios la descarga, la unión con el clima, la regresión con efectos fijos, la alerta y la cuenta de beneficio y costo.
                Cambiarían la ventana de primavera, el umbral de mala cosecha, los costos y los precios, y las variables del censo que son de café.""")),
            sec("A la parcela",
                p("""El límite más serio del proyecto es la unidad de análisis, y más municipios no lo resuelven. Con datos por parcela se podría medir el efecto de la variedad, la edad del cafetal o la sombra, que un
                promedio municipal esconde. Las fuentes existen, pero no se descargan de una página:"""),
                tabla("huecos", ["Qué falta", "Fuente candidata", "Cómo se consigue", "Qué resolvería"], [
                    ["Altitud, variedad, edad y densidad por predio", "Padrón Nacional Cafetalero y el padrón estatal", "Solicitud de transparencia o convenio", "El efecto de renovar y la altitud real del cafetal"],
                    ["Manejo y rendimiento por unidad", "Microdatos del Censo Agropecuario 2022", "Proyecto registrado en el laboratorio de microdatos de INEGI", "El efecto de la tecnificación con miles de unidades y no con 99 municipios"],
                    ["Roya por municipio", "Vigilancia epidemiológica de SENASICA, desde 2013", "Solicitud; lo público son informes en PDF", "Separar la roya del clima"],
                    ["Precio pagado al productor", "Encuesta propia o registros de cooperativas", "Convenio con organizaciones", "La mayor fuente de duda de todas las cuentas"],
                    ["Calendario de cosecha", "Avance mensual del SIAP", "Descarga libre, por estado", "Ubicar mejor la ventana del clima"],
                ], "Datos que faltan y dónde podrían estar.", anchos=[2.3, 2.6, 2.4, 2.8], alineacion="izquierda")),
            sec("A una alerta en operación",
                p("""El modelo L3 solo necesita el rendimiento del SIAP, por lo que se puede actualizar una vez al año con un archivo. Una versión en operación seguiría estos pasos:"""),
                lista("Descargar el cierre del SIAP cuando se publique y comprobar su huella y sus totales.",
                      "Volver a ajustar el modelo con el año nuevo y calcular la probabilidad de cada municipio para el siguiente.",
                      "Entregar una lista ordenada de 10 municipios y no las probabilidades, porque el modelo exagera el riesgo.",
                      "Anotar qué municipios se visitaron y qué pasó, para medir el efecto que hoy es un supuesto.",
                      "Revisar cada año el AUC. Si baja del de la regla simple (0.80), ya no vale la pena mantener el modelo.", numerada=True),
                p("""El cuello de botella no es la computadora, porque todo el proyecto corre en unos 10 minutos en una laptop, sino el calendario. El cierre del SIAP sale cuando ese año ya terminó, y entre ese momento y la siguiente
                cosecha hay poco margen para actuar.""")),
            sec("Orden recomendado",
                p("""Empezaríamos por la alerta anual, porque cuesta poco y produce los datos que hacen falta para saber si sirve. Después seguiríamos con Chiapas, Puebla y Oaxaca, que junto con Veracruz hacen
                """ + n(d.loc[["Veracruz", *baja]].pct_nacional_2025.sum()) + """% de la producción del país. Las solicitudes de datos por parcela las mandaríamos desde el primer día, ya que son las que más tardan. Los otros cultivos los
                dejaríamos para el final: ampliar el tema antes de mejorar los datos solo repetiría las mismas limitaciones en más lugares.""")),
        ])
