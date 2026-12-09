"""Documento completo del proyecto: el reporte técnico más lo que no cabe en él.

Reutiliza las secciones del reporte (02_contenido_reporte.py y sec_*.py) sin reescribirlas y agrega resumen, alcance, análisis
complementarios, decisiones, errores, escalabilidad y anexos. No lleva rutas locales, tokens ni correos, porque es el que se publica.

Uso (desde la raíz):
    python -X utf8 scripts/06_reporte/08_cafe_por_estado.py
    python -X utf8 scripts/06_reporte/06_completo.py
    python scripts/06_reporte/generar_docx.py outputs/fase6/completo/spec.json \
        -o outputs/fase6/completo/Proyecto_Completo_Cafe_Veracruz.docx --preview outputs/fase6/completo/preview
"""
import importlib
import json

import sec_complementos as com
from comun_reporte import F3, F5, PORTADA, RAIZ, TIPOS, cod, lee, lista, n, numera, p, sec, tabla
from sec_proceso import COMPLETO, alcance, decisiones, errores, escalabilidad

rep = importlib.import_module("02_contenido_reporte")


def resumen():
    return sec(
        "Resumen",
        p("""El rendimiento del café, es decir, las toneladas de cereza que da cada hectárea cosechada, era de 2.41 en Veracruz en 2003 y de 1.87 en 2025. En este proyecto buscamos en qué municipios rinde mejor y peor y por qué, cómo afecta el clima y en qué conviene invertir para producir y vender mejor, con datos públicos de 99
        municipios durante 23 años y los métodos de Análisis Multivariado y Modelos Lineales."""),
        p("""Lo que encontramos cabe en cinco puntos:"""),
        lista("""Veracruz no perdió cafetales, perdió rendimiento, y el golpe más fuerte fue la roya. El 89% de lo que falta por producir está en 35 municipios grandes que rinden poco.""",
              """Los municipios se agrupan en tres tipologías: zona alta central, tierra baja tecnificada y sierra indígena de bajo manejo. Un análisis discriminante reconoce a 93.9% de ellos.""",
              """Con 1 °C más se perdería de 7.5% a 14.4% de la producción, según el modelo y la fuente de temperatura. De las cuatro estimaciones solo una es significativa, así que lo presentamos como un rango.""",
              """Las malas cosechas se pueden anticipar con tres datos del propio rendimiento (AUC de 0.87 en años que el modelo no vio). Agregar el clima empeora el resultado.""",
              """El precio pesa más que el rendimiento. Cerrar toda la brecha deja 69 millones de pesos netos al año, mientras que recibir la misma parte del precio internacional que en 2003-2007 valdría unos 529.""", numerada=True),
        p("""Por eso recomendamos financiar primero la venta en grupos de 200 socios, que a 10 años regresa 1.89 pesos por cada peso, y probar una alerta temprana, que cuesta menos de un millón al año. La renovación
        (0.22), la asistencia técnica (0.28) y la sombra (0.06) no recuperan su costo con la evidencia actual y las proponemos como pilotos con grupo de comparación."""),
        subs=[sec("Cómo leer este documento",
                  p("""Aquí está todo el proyecto, incluido lo que salió mal. No hace falta leerlo en orden:"""),
                  tabla("lectura", ["Si lo que interesa es", "Conviene ir a"], [
                      ["Decidir en qué gastar", "Plan de Acción y Limitaciones"],
                      ["Saber qué pasa en un municipio", "Resultados y el anexo con los 99 municipios"],
                      ["Revisar el método", "Marco Teórico, Desarrollo y Análisis Complementarios"],
                      ["Saber por qué se hizo así y no de otra forma", "Decisiones y Alternativas Descartadas"],
                      ["Ver qué falló", "Errores y Correcciones"],
                      ["Repetirlo o llevarlo a otro lugar", "Escalabilidad y el anexo de reproducción"]], "Guía de lectura.", anchos=[4, 5], alineacion="izquierda"),
                  p("""Las cantidades de dinero están en pesos de 2025 y el café en toneladas de cereza, salvo que se diga otra cosa. Las claves como G5 o H1 identifican cada decisión."""))])


# ------------------------------------------------------------------ anexos
FASES = [
    ("01_recoleccion", "Descarga cada fuente, guarda su huella SHA-256 y verifica los archivos crudos"),
    ("02_limpieza", "Panel municipal del SIAP, clima por municipio, altitud, uniones y exploración"),
    ("03_supuestos", "Imputación, escala del rendimiento, diagnósticos, KMO, Bartlett y normalidad"),
    ("04_modelos", "Factores, clustering, discriminante, regresión, logística, escenarios, óptimos, 2027, GAEZ y clima diario"),
    ("05_resultados", "Beneficio y costo, respuestas a las siete preguntas y tablas para dashboards"),
    ("06_reporte", "Figuras, textos, cotejo de cifras y documentos en Word y PDF")]


NO_PUBLICOS = ("05_titulo", "07_materia", "09_panfleto")                         # de 06_reporte; están en .gitignore y no se cuentan


def a_reproduccion():
    filas = [[f"`scripts/{k}`", sum(1 for x in (RAIZ / "scripts" / k).iterdir() if x.suffix in (".py", ".R") and not x.name.startswith(NO_PUBLICOS)), t] for k, t in FASES]
    return sec(
        "Anexo A. Scripts y reproducción",
        p("El código está dividido en una carpeta por fase y las salidas siguen el mismo orden:"),
        tabla("a_scripts", ["Carpeta", "Archivos", "Qué hace"], filas, "Scripts del proyecto, en Python y R.", anchos=[2.8, 1.3, 5.3], alineacion="izquierda"),
        p("Con Python 3.14 y R 4.6 instalados, los paquetes se instalan una sola vez y después todo corre con un comando:"),
        cod("Reproducir el proyecto", """
python -m pip install -r requirements.txt
Rscript scripts/03_supuestos/instalar_paquetes.R
python scripts/00_ejecutar_todo.py                # con los crudos ya en data/raw
python scripts/00_ejecutar_todo.py --descargar    # baja antes los que falten""", "bash"),
        p("""Lo primero que hace es comparar los 1,373 archivos crudos con su huella, y se detiene si alguno cambió. La corrida tarda unos 10 minutos. Los crudos no están en el repositorio. Para bajarlos
        hacen falta una clave gratuita de INEGI, otra de Banxico y una cuenta de Copernicus, y algunos archivos se descargaron o capturaron a mano, como indica el documento de la Fase 1. Los documentos de Word
        necesitan además Microsoft Word y un generador que no está en el repositorio."""),
        p("""Para comprobarlo corrimos todo en una copia que solo tenía los scripts y los crudos. Las tablas y las 67 figuras salieron idénticas byte por byte, salvo una tabla que cambia en el séptimo decimal de
        unos valores p."""))


def a_variables():
    e = lee(RAIZ / "scripts/04_modelos/etiquetas_variables.csv").merge(lee(F3 / "corte_bloques.csv"), on="variable", validate="1:1")
    assert len(e) == 41

    def fuente(v):
        return ("Censo Agropecuario 2022" if v.startswith("ca22") else "CONAPO 2020" if v.startswith("imm") else "Censo 2020" if v.startswith("iter") else
                "CENAPRED" if v.startswith("frec") else "Copernicus DEM y MapSPAM" if v.startswith("geo") else "TerraClimate")
    filas = [[x.etiqueta, x.bloque.capitalize(), fuente(x.variable)] for x in e.itertuples()]
    return sec("Anexo B. Las 41 variables de los factores",
               p("Estas son las variables que entraron al análisis de factores, por bloque. Las que dicen (%) son porcentajes de las unidades o de la población del municipio:"),
               tabla("a_variables", ["Variable", "Bloque", "Fuente"], filas, "Variables del análisis de factores.", anchos=[4.8, 1.6, 3], alineacion="izquierda"))


def a_costos():
    d = lee(F5 / "parametros_costos.csv")
    nombres = {
        "cosecha_kg": "Costo de cosechar", "mantenimiento_kg": "Mantenimiento por kilo adicional", "costo_marginal_oic_kg": "Costo por kilo adicional según la OIC (contraste)",
        "renovacion_costo_bajo": "Renovar, escenario bajo", "renovacion_costo_medio": "Renovar, escenario medio", "renovacion_costo_alto": "Renovar, escenario alto",
        "variedad_ganancia": "Ganancia de rendimiento por variedad", "variedad_oro_azteca": "Ganancia de la variedad Oro Azteca (no se usa en el medio)",
        "rend_renovado_sombra": "Rendimiento de un cafetal renovado bajo sombra", "partida_relativa": "Rendimiento de partida del cafetal que se renueva",
        "sombra_costo_bajo": "Sombra, escenario bajo", "sombra_costo_medio": "Sombra, escenario medio", "sombra_costo_alto": "Sombra, escenario alto",
        "sombra_fraccion_bajo": "Pérdida que evita la sombra, bajo", "sombra_fraccion_medio": "Pérdida que evita la sombra, medio", "sombra_fraccion_alto": "Pérdida que evita la sombra, alto",
        "sin_sombra_suficiente": "Productores sin sombra suficiente", "asistencia_anual": "Asistencia técnica", "asistencia_efecto_bajo": "Efecto de la asistencia, bajo",
        "asistencia_efecto_medio": "Efecto de la asistencia, medio", "asistencia_efecto_alto": "Efecto de la asistencia, alto", "asistencia_decaimiento": "Cuánto se pierde del efecto",
        "seguro_tarifa": "Prima del seguro", "seguro_prima_perennes": "Prima de cultivos perennes", "seguro_subsidio_max": "Subsidio máximo a la prima", "tecnico_anio": "Un técnico",
        "comercio_apoyo_grupo": "Apoyo a un grupo de venta", "comercio_premio_bajo": "Sobreprecio por vender en grupo, bajo", "comercio_premio_medio": "Sobreprecio por vender en grupo, medio",
        "comercio_premio_alto": "Sobreprecio por vender en grupo, alto", "ppb_apoyo": "Apoyo de Producción para el Bienestar", "precio_encuesta_oic": "Precio de la cereza según la OIC"}
    assert set(nombres) == set(d.clave)
    filas = []
    for x in d.itertuples():
        pct = x.unidad in ("proporción", "prima/suma asegurada", "por año")
        valor = f"{n(100 * x.valor_usado, 1)}%" if pct else n(x.valor_usado, 2 if x.valor_usado < 100 else 0)
        unidad = {"proporción": "", "prima/suma asegurada": " de la suma asegurada", "por año": " por año"}.get(x.unidad, " " + x.unidad.replace("$", "pesos"))
        filas.append([nombres[x.clave], (valor + unidad), x.fuente])
    return sec("Anexo C. Costos y efectos usados en el plan",
               p("""Todas las cuentas de beneficio y costo salen de estos parámetros. Los costos de 2018 a 2022 se llevaron a pesos de 2025 con el índice de precios al consumidor; los de 2026 se usaron como se publicaron.
               En cada medida el escenario bajo es el menos favorable, es decir, el de mayor costo:"""),
               tabla("a_costos", ["Parámetro", "Valor usado", "Fuente"], filas, "Parámetros del beneficio y el costo.", anchos=[3.5, 2.6, 3.9], alineacion="izquierda"))


def a_municipios():
    d = lee(RAIZ / "outputs/dashboards/municipios_dashboard.csv").sort_values("prod_t_2019_2025", ascending=False)
    assert len(d) == 99
    corto = dict(zip(TIPOS, ("Alta", "Baja", "Sierra"), strict=True))
    filas = [[i, x.municipio, corto[x.nombre_tipologia], n(x.prod_t_2019_2025), n(x.cosechada_ha_2019_2025), n(x.rend_t_ha_2019_2025, 2),
              n(x.geo_alt_cafe_media_m) if x.geo_alt_cafe_media_m == x.geo_alt_cafe_media_m else "s/d", n(x.tmax_media_anual, 1), f"{n(100 * x.tasa_mala_15)}%", n(x.brecha_t)]
             for i, x in enumerate(d.itertuples(), 1)]
    return sec("Anexo D. Los 99 municipios cafetaleros",
               p("""Van de mayor a menor producción, con el promedio de 2019-2025. El tipo es la tipología (zona alta central, tierra baja tecnificada o sierra indígena de bajo manejo). Los años malos son el porcentaje de
               cosechas de 2006 a 2025 al menos 15% menores que los cinco años previos, y la brecha es lo que falta para llegar al percentil 75 de su tipología:"""),
               tabla("a_municipios", ["", "Municipio", "Tipo", "Café (t)", "Área (ha)", "t/ha", "Altitud (m)", "T. máx. (°C)", "Años malos", "Brecha (t)"], filas,
                     "Municipios cafetaleros de Veracruz.", anchos=[0.65, 2.55, 1.05, 1.1, 1.1, 0.8, 1.15, 0.9, 1.1, 1.15]))


def a_bitacora():
    return sec("Anexo E. Bitácora",
               p("El trabajo avanzó por fases y no pasamos a la siguiente sin revisar la anterior:"),
               tabla("a_bitacora", ["Fecha (2026)", "Qué se hizo"], [
                   ["1 de diciembre", "Plan de siete fases y recolección de las primeras 11 fuentes. El SIAP cuadra con el Observatorio y se ve que solo 19 de 99 municipios tienen una estación completa"],
                   ["2 de diciembre", "Se descubre que TerraClimate traía solo diciembre y se baja de nuevo. Panel municipal y clima por municipio"],
                   ["3 de diciembre", "Uniones, revisión manual de datos dudosos, declaratorias de 2000 a 2024, altitud del cafetal y exploración"],
                   ["4 de diciembre", "Supuestos, imputación y adecuación para los factores. Primera versión del repositorio"],
                   ["5 de diciembre", "Las seis etapas de modelos, los óptimos, la proyección de 2027, GAEZ y los escenarios de la UNAM"],
                   ["6 de diciembre", "ERA5-Land, costos, beneficio y costo, plan de acción, reporte, resumen ejecutivo, cotejo de cifras y corrida completa desde los crudos"],
                   ["7 de diciembre", "Título definitivo, este documento y cierre de la fase del reporte"],
               ], "Avance del proyecto por día.", anchos=[1.8, 7.6], alineacion="izquierda"))


def anexos():
    return sec("Anexos", p("Los anexos tienen lo necesario para repetir el trabajo o consultar un municipio en particular."),
               subs=[a_reproduccion(), a_variables(), a_costos(), a_municipios(), a_bitacora()])


SECCIONES = [resumen, rep.introduccion, rep.objetivo, alcance, rep.hipotesis, rep.marco, rep.herramientas, rep.desarrollo, rep.resultados, com.complementos,
             rep.plan, rep.limitaciones, decisiones, errores, escalabilidad, rep.conclusiones, anexos]


def main():
    com.figuras()
    secciones = [s() for s in SECCIONES]
    referencias = numera(secciones)
    spec = {"config": {"estilo_referencias": "IEEE", "secciones_en_pagina_nueva": True, "numerar_secciones": True},
            "portada": {**PORTADA, "subtitulo": "Documento completo del proyecto"}, "secciones": secciones, "referencias": referencias}
    COMPLETO.mkdir(parents=True, exist_ok=True)
    (COMPLETO / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("spec.json:", len(secciones), "secciones,", len(referencias), "referencias")


if __name__ == "__main__":
    main()
