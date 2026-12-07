"""Sección Conclusiones del reporte técnico: responde H1 a H6 y cierra con la decisión."""
from comun_reporte import p, sec, tabla


def conclusiones():
    return sec(
        "Conclusiones",
        p("""De las seis hipótesis alternativas, dos se cumplieron, una a medias y tres no. En la {t:respuestas} está cada una con el dato que la decide:"""),
        tabla("respuestas", ["", "Tema", "¿Se cumplió?", "Dato"], [
            ["H1", "Tipologías", "Sí", "Los tres grupos son estables, con un Jaccard medio mínimo de 0.83, y el LDA reconoce 93.9% de los municipios"],
            ["H2", "Calor", "A medias", "−8.6% por grado (p = 0.006) en el modelo final, pero −3.0% sin atípicos y −3.4% con ERA5-Land, sin significancia"],
            ["H3", "Lluvia", "No", "p = 0.44 en la lluvia anual y p = 0.14 en la de primavera"],
            ["H4", "Factores no ambientales", "No", "Ninguno pasa la corrección de Holm; la asistencia técnica da +0.8% (IC 95% de −4.3 a 6.3)"],
            ["H5", "Alerta temprana", "Sí", "AUC de 0.87 (IC 95% de 0.80 a 0.94) en años que el modelo no vio; la regla simple da 0.80"],
            ["H6", "Inversión", "No", "A 10 años la renovación regresa 0.22, la sombra 0.06 y la asistencia 0.28 por cada peso"],
        ], "Respuesta a las hipótesis del proyecto.", anchos=[0.6, 2, 1.4, 6], alineacion="izquierda"),
        p("""El diagnóstico se puede contar en pocas líneas. Veracruz no perdió cafetales, perdió rendimiento, y el golpe más fuerte fue la roya. La mayor parte de lo que
        falta por producir está en 35 municipios grandes que rinden poco. El calor juega en contra, porque 86% de la producción está arriba de la temperatura
        óptima, y entre zonas lo que más distingue a las que rinden bien es el agua. Aun así, el clima de un año en particular explica solo 2.2% de lo que cambia el
        rendimiento de un municipio."""),
        p("""¿Por qué no se pagan las medidas para producir más? Por el precio. De cada kilo adicional al productor le quedan unos 1.89 pesos, y con ese margen
        cerrar toda la brecha deja 69 millones al año, mientras que la parte del precio internacional que se dejó de recibir vale unos 529. La única medida con más de un
        peso de regreso que no depende de un supuesto nuestro ni de una prima de seguro es vender en grupos de 200 socios o más (1.89 a 10 años). No cuenta para H6 porque no
        produce una tonelada más, solo hace que cada una se pague mejor."""),
        p("""Honestamente, cuando empecé pensaba que el reporte iba a terminar recomendando renovar cafetales y dar asistencia técnica, porque es lo que uno escucha
        siempre. Los números me llevaron a otro lado. También me costó aceptar el resultado del calor. Con la primera fuente de temperatura tenía un efecto claro y
        significativo, y habría sido muy fácil quedarme ahí. Al repetirlo con otra fuente bajó a menos de la mitad, y aprendí que un valor p pequeño no sirve de mucho si el
        resultado depende de qué archivo se descargó."""),
        p("""Algo parecido pasó con los modelos. El mejor para anticipar malas cosechas fue el más sencillo, con tres variables y sin clima, y buena parte de su
        mérito ya lo tenía la regla de que un año malo suele repetirse. Comparar contra algo tan simple fue lo que me permitió saber cuánto aportaba el modelo
        en realidad."""),
        p("""Para mejorar el trabajo, lo primero sería conseguir datos por parcela, porque el promedio municipal mezcla cafetales abandonados con otros muy productivos. Lo
        segundo, un precio pagado al productor más confiable, ya que el del SIAP y el de la OIC difieren casi al doble y de él dependen todas las cuentas. También
        agregaría el padrón de beneficiarios y el costo de conservar agua y suelo, que es justo el factor que más pesó y para el que no pude evaluar ninguna medida."""),
        p("""Si tuviera que decidir con lo que hay hoy, empezaría por los grupos de venta de 200 socios, con 69 millones para 10% de los productores, y pondría a prueba la alerta
        temprana, que cuesta menos de un millón al año. La asistencia, la sombra y la renovación las haría como pilotos con grupo de comparación, para que dentro
        de unos años esta misma cuenta se pueda hacer con datos de Veracruz y no de Uganda. Aplicar cualquiera de ellas a todo el estado sin medirla antes sería apostar cientos
        de millones a un efecto que no se ha medido aquí a esa escala."""),
        limite=1000)
