"""Resumen ejecutivo de dos páginas para SADER y SEDARPA (PRD, entregable 6).

Escribe outputs/fase6/resumen/spec.json, sin portada ni índice, que se convierte en Word con
generar_docx.py. Todas las cifras son del reporte técnico y se cotejan contra los CSV y JSON
con 03_cotejo_cifras.py.

Uso (desde la raíz):
    python -X utf8 scripts/06_reporte/04_resumen_ejecutivo.py
    python scripts/06_reporte/generar_docx.py outputs/fase6/resumen/spec.json \
        -o outputs/fase6/resumen/Resumen_Ejecutivo_Cafe_Veracruz.docx --preview outputs/fase6/resumen/preview
"""
import json

from comun_reporte import RAIZ, fig, lista, numera, p, sec, tabla

SALIDA = RAIZ / "outputs" / "fase6" / "resumen"


def nota(etiqueta, texto):
    return {"tipo": "nota", "etiqueta": etiqueta, "texto": " ".join(texto.split())}


def problema():
    return sec(
        "El problema",
        p("""Veracruz es el segundo productor de café de México, con 25% del total nacional. En 2003 cosechó 343,912 toneladas de café cereza y en
        2025 fueron 267,792, con prácticamente la misma superficie. Es decir, el rendimiento, que son las toneladas que da cada hectárea cosechada,
        pasó de 2.41 a 1.87. Para saber en qué municipios rinde mejor y peor, cómo afecta el clima y en qué conviene invertir analizamos 99 municipios cafetaleros durante 23 años, con datos públicos de producción, clima, censos y
        precios."""))


def hallazgos():
    return sec(
        "Lo que dicen los datos",
        lista(
            """**La falta de rendimiento está concentrada.** 35 municipios grandes que rinden poco (1.58 t/ha en promedio) tienen 89% de la brecha, que es lo que
            falta para que cada municipio rinda como el mejor cuarto de los que se le parecen. Los de mayor brecha son Tezonapa, Coatepec, Emiliano Zapata, Atzalan y
            Cosautlán.""",
            """**El precio pesa más que el rendimiento.** Cerrar toda la brecha vale 293 millones de pesos al año, pero después de pagar la cosecha y el
            mantenimiento quedan 69. En cambio, si el productor recibiera la misma parte del precio internacional que en 2003-2007 (40.4% y no el 31.4% de
            2020-2025), ganaría unos 529 millones más al año. Una política estatal no alcanza esa meta, pero muestra dónde está el dinero.""",
            """**El calor es un riesgo, aunque su tamaño es incierto.** 86% del café se produce en municipios más cálidos que el óptimo estimado, 22.7 °C de máxima
            media (intervalo de confianza, IC, de 95%: 19.1 a 23.9). Con 1 °C más se perdería de 7.5% a 14.4% de la producción, de 144 a 277 millones de pesos al año, según el modelo y
            la fuente de temperatura. De esas cuatro estimaciones solo una es significativa.""",
            """**Las malas cosechas se pueden anticipar en parte.** Cuestan unos 181 millones de pesos al año. Un modelo con tres variables ordena bien a los municipios
            según su riesgo en años que no vio, con un AUC de 0.87 (IC 95% de 0.80 a 0.94), donde 0.5 es adivinar y 1 es no fallar. La regla de que un año malo se
            repite ya da 0.80.""",
            numerada=True))


def propuesta():
    return sec(
        "Lo que proponemos",
        p("""Evaluamos seis medidas con el precio que registra el SIAP, una tasa de 10% real y un horizonte de 10 años. El orden toma en cuenta cuánto
        regresa cada peso, cuánto cuesta equivocarse y qué tan fuerte es la evidencia:"""),
        tabla("plan", ["Medida", "Decisión", "Dónde", "Costo"], [
            ["1. Venta en grupos de 200", "Financiar", "50 municipios donde recupera su costo", "69 millones para 10% de los productores, una vez"],
            ["2. Alerta temprana", "Financiar a prueba", "Los 99, primero los 10 de mayor riesgo", "0.9 millones al año"],
            ["3. Asistencia técnica", "Piloto", "Tezonapa, Emiliano Zapata, Alto Lucero, Xalapa, Actopan y Cuichapa", "6,025 pesos por productor, dos años"],
            ["4. Sombra", "Piloto", "Parcelas con poca sombra en los 69 municipios más cálidos que el óptimo", "1.8 millones por 100 ha"],
            ["5. Renovación del cafetal", "Piloto", "Solo cafetales de muy bajo rendimiento", "6.2 millones por 100 ha"],
            ["6. Seguro agrícola", "No masivo", "Antes, cotizar una póliza de café", "778 pesos por ha y año"],
        ], "Medidas en orden de prioridad, en pesos de 2025.", anchos=[2.8, 2.05, 4.2, 2.85], alineacion="izquierda"),
        p("""En la **venta en grupos** los productores juntan su cosecha y la venden sin intermediario. La **alerta temprana** es un aviso anual a los municipios con más riesgo de
        mala cosecha. La **asistencia** son dos años de acompañamiento en poda, fertilización y plagas. La **sombra** son árboles que protegen del calor, la **renovación** cambia cafetos
        viejos por variedades que resisten la roya y el **seguro** cubre parte de la pérdida si la cosecha cae más de 15%."""),
        p("""En la {f:beneficio_costo} está lo que regresa cada una. Arriba de 1 se recupera el gasto:"""),
        fig("beneficio_costo", "Pesos que regresan por cada peso a 10 años. La línea va del escenario bajo al alto y el punto es el medio.", ancho=10.2),
        p("""**El tamaño del grupo decide.** El apoyo de Comercio Justo es por grupo, hasta 1.5 millones de pesos, y no por persona. Con 50 socios, el mínimo
        que piden las reglas, regresan 0.47 pesos por cada peso; con 200 regresan 1.89. El equilibrio está en 107 socios."""),
        p("""**El dinero ya existe.** Producción para el Bienestar entrega 7,300 pesos al año por productor de café. Si los recibieran todos los del censo, 10% de
        un solo año serían 67 millones, que alcanzan para organizar a 8,915 productores. Proponemos no tocar el apoyo de la sierra indígena, donde equivale a
        40% de lo que el productor vende."""),
        p("""**Los pilotos son para medir.** Casi toda la evidencia de su efecto viene de otros lugares o de una sola parcela, por lo que necesitan un grupo de comparación
        desde el primer día. Se amplían solo si recuperan su costo. Así se sabría si cada medida funcionó:"""),
        tabla("seguimiento", ["Medida", "Responsable", "Qué medir"], [
            ["Venta en grupos", "SADER y organizaciones de productores", "Precio que cobra el socio contra el del intermediario local en la misma semana; socios que siguen al año 3"],
            ["Alerta temprana", "SEDARPA con el SIAP", "Malas cosechas acertadas entre las avisadas; pérdida de los avisados contra la de los demás"],
            ["Asistencia técnica", "SADER y SEDARPA", "Rendimiento contra el grupo de comparación, antes y después"],
            ["Sombra", "CONAFOR y SEDARPA", "Temperatura del dosel en primavera, en parcelas con y sin sombra"],
            ["Renovación", "SADER e INIFAP", "Rendimiento en los años 3, 5 y 7 contra parcelas sin renovar"],
        ], "Responsable propuesto e indicador de cada medida.", anchos=[2, 3, 7.4], alineacion="izquierda"))


def avisos():
    return sec(
        "Antes de usar estas cifras",
        lista(
            """El precio decide casi todas las cuentas. En 2022 el SIAP registró 7.56 pesos por kilo en Veracruz y una encuesta de la Organización Internacional del Café
            (OIC) en cuatro estados, 13 pesos. Aun con el segundo, las medidas 3, 4 y 5 no recuperan su costo.""",
            """No demostramos causalidad. El sobreprecio por vender en grupo (10% a 12%) viene de esa encuesta, y los efectos de las medidas de producción, de
            estudios en otros lugares o en una sola parcela.""",
            """El beneficio de la alerta es un supuesto nuestro, que el aviso evite 1% de la pérdida. Se paga a partir de 0.84%.""",
            """El modelo de aptitud de la FAO no coincide con la pérdida por calor: según él, la zona cafetalera mejora de 10% a 18% hacia mediados de siglo."""),
        p("""*Pesos de 2025 y toneladas de café cereza; promedio de 2019 a 2025 salvo que se indique otro periodo. Fuentes principales: SIAP, INEGI, TerraClimate, ERA5-Land,
        UNAM, FAO, OIC, SADER y CONAFOR. Las 71 referencias, las fichas de cada medida y las limitaciones completas están en el reporte técnico.*"""))


def main():
    secciones = [sec(
        "Café de Veracruz: qué conviene financiar",
        p("""*Resumen ejecutivo para SADER y SEDARPA. Arturo Jaramillo Salmerón, Licenciatura en Ciencia de Datos, FES Acatlán, UNAM. 9 de diciembre de 2026.*"""),
        nota("La decisión:", """financiar grupos de venta de 200 socios o más (69 millones de pesos para 10% de los productores, una sola vez) y probar una alerta
        temprana de malas cosechas (0.9 millones al año). La asistencia técnica, la sombra y la renovación deben empezar como pilotos, porque con la
        evidencia de hoy no recuperan su costo en 10 años."""),
        subs=[problema(), hallazgos(), propuesta(), avisos()])]
    numera(secciones)
    spec = {
        "config": {"sin_portada": True, "indice": False, "tamano": 10, "interlineado": 1.0, "margen_cm": 1.8},
        "portada": {"titulo": "Café de Veracruz: qué conviene financiar", "autores": ["Arturo Jaramillo Salmerón"]},
        "secciones": secciones}
    SALIDA.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(spec, ensure_ascii=False, indent=1).replace(" °C", "\u00a0°C")      # que no se separe el grado de su número
    (SALIDA / "spec.json").write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
