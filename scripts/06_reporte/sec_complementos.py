"""Sección Análisis Complementarios del documento completo: lo que el reporte técnico solo resume.

Las tablas y casi todas las cifras de los párrafos salen de los CSV y JSON de outputs/fase3 y outputs/fase4.
"""
import json

import numpy as np

from comun_reporte import F3, F4, TIPOS, fig, ic, lee, lista, n, p, pval, sec, sg, tabla


def js(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def esc(x):
    return x.replace("-10 %", "−10%")


# ------------------------------------------------------------------ figuras
def figuras():
    import estilo_figuras as e
    from matplotlib.ticker import PercentFormatter

    # Mala cosecha con las dos bases
    d = lee(F3 / "mala_cosecha_movil_vs_fija.csv").dropna()
    f, ax = e.lienzo(alto=6.6)
    ax.axvspan(2012.5, 2017.5, color="#f1f2f4", zorder=0)
    ax.text(2015, 92, "Roya", ha="center", color=e.GRIS)
    for col, color, nombre in (("movil", e.AZUL, "Contra los 5 años previos"), ("fija", e.NARANJA, "Contra 2006-2013")):
        ax.plot(d.anio, d[col], color=color, marker="o", ms=3.5)
        ax.annotate(nombre, (2025, d[col].iloc[-1]), xytext=(6, 0), textcoords="offset points", color=color, va="center")
    ax.set(xlim=(2005.5, 2025.5), ylim=(0, 100), ylabel="Municipios con mala cosecha")
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_xticks(range(2006, 2026, 3))
    ax.grid(axis="x", visible=False)
    e.guarda(f, "com_mala_base")

    # Efecto de la temperatura máxima de cada mes
    m = lee(F4 / "optimos_meses_criticos.csv")
    m = m[m.clima.str.startswith("Tmax")].reset_index(drop=True)
    f, ax = e.lienzo(alto=7.4)
    ax.axhline(0, color=e.GRIS, lw=.8)
    ax.axvline(5.5, color=e.GRIS, lw=.8, ls=":")
    for i, x in m.iterrows():
        color = e.NARANJA if x.p_holm < .05 else e.AZUL if x.p < .05 else "#a3abb5"
        ax.plot([i, i], [x.efecto_inf, x.efecto_sup], color=color, lw=1.4)
        ax.plot(i, x.efecto_pct, "o", color=color, ms=4.5)
    for y, color, t in ((42, e.NARANJA, "Significativo con Holm"), (37, e.AZUL, "Solo sin corregir (p < 0.05)"), (32, "#7d8590", "No significativo")):
        ax.text(5.8, y, "● " + t, color=color, va="center", fontsize=8)
    ax.text(5.3, -22, "Año anterior", ha="right", color=e.GRIS)
    ax.text(5.8, -22, "Año de la cosecha", ha="left", color=e.GRIS)
    ax.set_xticks(range(len(m)), [x.split(" (")[0] for x in m.etiqueta])
    ax.set(ylim=(-25, 46), ylabel="Cambio del rendimiento por +1 °C")
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.grid(axis="x", visible=False)
    e.guarda(f, "com_meses")

    # GAEZ: aptitud y rendimiento observado
    g = lee(F4 / "g15_gaez_municipio.csv")
    f, (a, b) = e.lienzo(1, 2, alto=7.4)
    g["brecha_ha"] = g.brecha_t / g.cosechada_ha_2019_2025
    for t, color in e.TIP.items():
        q = g[g.nombre_tipologia == t]
        a.scatter(q.si_hist, q.rend_t_ha_2019_2025, s=16, color=color, marker=e.MARCA[t], alpha=.85, lw=0, label=t)
        b.scatter(q.pct_del_alcanzable, q.brecha_ha, s=16, color=color, marker=e.MARCA[t], alpha=.85, lw=0)
    a.set(title="La aptitud no explica el rendimiento", xlabel="Índice de aptitud de GAEZ (0 a 10,000)", ylabel="Rendimiento observado (t/ha)")
    b.set(title="El potencial sin usar sí coincide", xlabel="Rendimiento observado (% del alcanzable)", ylabel="Brecha contra la meta (t/ha)")
    a.xaxis.set_major_formatter(e.miles)
    b.set_xscale("log")
    b.set_xticks([10, 20, 50, 100, 400], ["10", "20", "50", "100", "400"])
    b.minorticks_off()
    f.legend(*a.get_legend_handles_labels(), loc="outside lower center", ncols=3)
    e.guarda(f, "com_gaez")


# ------------------------------------------------------------------ datos y supuestos
def c_imputacion():
    d = lee(F3 / "imputacion_validacion.csv").set_index(["metodo", "esquema"])
    nombres = [("efectos_fijos_mas_residuo_interpolado", "Efectos fijos más residuo interpolado (elegido)"), ("interpolacion_lineal", "Interpolación lineal"),
               ("efectos_fijos_mun_anio", "Solo efectos fijos de municipio y año"), ("media_del_municipio", "Media del municipio")]
    filas = []
    for k, nom in nombres:
        a, b = d.loc[(k, "aleatorio")], d.loc[(k, "borde")]
        filas.append([nom, f"{n(a.mae_t_ha, 2)} ({n(a.mediana_error_pct, 1)}%)", f"{n(b.mae_t_ha, 2)} ({n(b.mediana_error_pct, 1)}%)", sg(b.sesgo_t_ha, 2, "")])
    return sec(
        "Cómo se rellenaron los rendimientos faltantes",
        p("""Al panel le faltaban 60 rendimientos de 30 municipios: 42 que el SIAP no reportó y 18 con superficie sembrada pero sin
        cosecha ni siniestro, que tratamos como falta de captura y no como cosecha cero. De los 60, 42 son de 2003 a 2005, es decir, del
        borde de la serie, donde no hay un año anterior en el cual apoyarse. En el peor año, 2003, representan 3.5% de la
        producción."""),
        p("""Para escoger el método ocultamos rendimientos que sí conocíamos, los estimamos y medimos el error. Lo hicimos dos veces, una con huecos al
        azar dentro de la serie y otra con huecos en el borde, con 50 repeticiones de cada una. Los resultados están en la {t:com_imputacion}:"""),
        tabla("com_imputacion", ["Método", "Error, huecos interiores", "Error, huecos de borde", "Sesgo en el borde"], filas,
              "Validación de la imputación. Error absoluto medio en t/ha y, entre paréntesis, la mediana del error en porcentaje.", anchos=[3.6, 2, 2, 1.5]),
        p("""La idea inicial era usar solo los efectos fijos, pero su error es 45% mayor, porque cada municipio tiene su propia trayectoria. La
        interpolación lineal se equivoca un poco menos que el método elegido, pero en el borde infla el rendimiento 0.15 t/ha, justo donde está la
        mayoría de los huecos. Al final los modelos principales usan solo los 2,217 datos observados, y con los 60 imputados el efecto del calor pasa de
        −8.6% a −7.6%, así que la conclusión no depende de este paso."""))


def c_rezago():
    d = lee(F3 / "clima_t_vs_t1_aic.csv")
    d = d[d.escala == "ln_rend"].set_index(["ventana", "clima"])
    vent = [("prim", "Primavera, 21 de marzo a 20 de junio (elegida)"), ("mam", "Marzo a mayo"), ("fmam", "Febrero a mayo")]
    filas = [[nom, *(f"{n(d.loc[(v, c)].aic, 1)} ({n(100 * d.loc[(v, c)].r2_dentro, 1)}%)" for c in ("t", "t-1", "t y t-1"))] for v, nom in vent]
    return sec(
        "El clima del mismo año contra el del año anterior",
        p("""La cosecha de café en Veracruz va de otoño a inicios de la primavera siguiente, por lo que no era obvio con qué año de clima compararla. Ajustamos
        el mismo modelo con el clima del año, con el del año anterior y con los dos, en tres ventanas de floración y con las mismas 2,217
        observaciones. En la {t:com_rezago} un AIC más bajo es mejor:"""),
        tabla("com_rezago", ["Ventana de floración", "Mismo año", "Año anterior", "Los dos años"], filas,
              "AIC del modelo del logaritmo del rendimiento y, entre paréntesis, el R² dentro del municipio.", anchos=[3.6, 2, 2, 2]),
        p("""El clima del mismo año gana en las tres ventanas, por 20 a 36 puntos. Meter los dos años juntos mejora un poco el AIC, pero duplica el número de
        coeficientes y el R² dentro del municipio apenas pasa de 2.2% a 2.8% en la primavera. Nos quedamos con el modelo de un solo año porque es más fácil de
        leer y casi igual de bueno. Esta tabla también adelanta el resultado incómodo del proyecto: con cualquier ventana, el clima del año explica menos de 3%
        de lo que cambia el rendimiento de un municipio."""))


def c_sensibilidad():
    d = lee(F3 / "sensibilidad_coeficientes.csv").set_index(["variable", "especificacion"])
    nombres = [("tmax_max_prim", "T. máxima del mes más caluroso de primavera", 1), ("tmin_min_prim", "T. mínima del mes más frío de primavera", 1),
               ("ppt_prim", "Lluvia de primavera (100 mm)", 100), ("tmax_media_anual", "T. máxima media anual", 1), ("ppt_anual", "Lluvia anual (100 mm)", 100)]

    def ef(v, e, k, con_ic=False):
        x = d.loc[(v, e)]
        g = [100 * (np.exp(k * z) - 1) for z in (x.coef, x.ic_inf, x.ic_sup)]
        return sg(g[0]) + (f" ({ic(g[1], g[2])})" if con_ic else "")

    filas = [[nom, ef(v, "EE Driscoll-Kraay", k, True), ef(v, "con imputados (D1)", k), ef(v, "sin atipicos (D3)", k), ef(v, "robusta MM (D3)", k)]
             for v, nom, k in nombres]
    return sec(
        "Los coeficientes del clima con otras versiones del modelo",
        p("""El reporte muestra esta prueba solo para el calor de primavera. Aquí está para las demás variables. Cada celda es el cambio del rendimiento por
        un grado más o por 100 mm más de lluvia:"""),
        tabla("com_sensibilidad", ["Variable", "Modelo base (IC 95%)", "Con imputados", "Sin atípicos", "Regresión MM"], filas,
              "Efecto del clima en el rendimiento según la versión del modelo. Los intervalos usan la distribución normal.", anchos=[3.2, 2.9, 1.4, 1.4, 1.5]),
        p("""La regla del proyecto fue que un resultado que cambia de signo no se reporta como hallazgo firme. La temperatura máxima media anual pasa de positiva a
        negativa al quitar los atípicos y la lluvia anual se queda prácticamente en cero, por lo que ninguna de las dos se interpreta. Omitimos la temperatura mínima media
        anual porque un grado completo sería extrapolar unas diez desviaciones estándar. También se ve cuánto pesan los atípicos: sin ellos el efecto del calor baja a la tercera
        parte. Los conservamos porque son desplomes que sí ocurrieron, como el de la roya, y no errores de captura."""))


def c_mala_base():
    return sec(
        "Dos formas de definir una mala cosecha",
        p("""Una mala cosecha se puede medir contra los cinco años previos o contra un periodo fijo. Parece un detalle, pero cada definición cuenta una
        historia distinta, como se observa en la {f:com_mala_base}:"""),
        fig("com_mala_base", "Porcentaje de municipios cafetaleros con un rendimiento al menos 15% menor que su referencia, 2006-2025."),
        p("""Contra los cinco años previos, 24.9% de los municipio-año fueron malos, y de 2020 a 2025 apenas 2.4%. Contra el promedio de 2006-2013
        fueron 40.5%, y de 2020 a 2025, 49.3%. Las dos tienen razón. La primera detecta golpes, un año malo comparado con los recientes, y es la que sirve para una
        alerta. La segunda detecta lo que no se recuperó: la mitad de los municipios se acostumbró a un rendimiento menor, y como la referencia móvil también
        bajó, ya no aparecen como malos. Usamos la móvil en los modelos y dejamos la fija como contexto."""))


def c_censo():
    d = lee(F3 / "ca22_vs_siap_2022_por_ddr.csv").sort_values("produccion_t", ascending=False)
    filas = [[x.nomddr, n(x.produccion_t), n(x.ca22_cafe_produccion_t), n(x.razon_produccion, 2)] for x in d.itertuples()]
    return sec(
        "El censo y el SIAP no ponen el café en el mismo lugar",
        p("""El Censo Agropecuario 2022 y el SIAP miden el mismo año, así que los comparamos por distrito de desarrollo rural. La {t:com_censo} muestra la
        diferencia:"""),
        tabla("com_censo", ["Distrito", "SIAP (t)", "Censo (t)", "Censo entre SIAP"], filas, "Producción de café cereza de 2022 en los municipios cafetaleros según la fuente.",
              anchos=[3, 2, 2, 2]),
        p("""En Coatepec casi coinciden, pero en Fortín el censo registra 1.79 veces lo del SIAP y en Martínez de la Torre menos de la mitad. El exceso de Fortín está en
        cabeceras urbanas: en Córdoba y en Rafael Delgado el censo da 16 veces más café y en Ixtaczoquitlán 44. La explicación más probable es que el censo anota la producción donde vive el
        productor o está su unidad, y el SIAP donde está el cafetal. Por eso la producción siempre sale del SIAP y el censo solo describe cómo se trabaja."""))


# ------------------------------------------------------------------ alerta y presupuesto
def c_l2l3():
    r = js(F4 / "logistica_resumen.json")["comparacion_L2_L3"]
    nom = {"prueba 2019+": "Prueba, 2019-2025", "ventana creciente 2010+": "Ventana creciente, 2010-2025"}
    filas = [[nom[x["muestra"]], f"{x['eventos']} de {n(x['n'])}", n(x["auc_L2"], 3), n(x["auc_L3"], 3), "< 0.001" if x["delong_p"] < .001 else n(x["delong_p"], 3),
              f"{x['aciertos_top_L2']} y {x['aciertos_top_L3']}"] for x in r]
    return sec(
        "Alerta con clima (L2) contra alerta sin clima (L3)",
        p("""El mejor modelo para anticipar malas cosechas fue el que no usa clima. Antes de descartar el otro lo comparamos de la manera en que se
        usaría en la práctica: cada año, una dependencia con poco presupuesto visita los 10 municipios que el modelo pone arriba. ¿En cuántos acierta cada uno?"""),
        tabla("com_l2l3", ["Muestra", "Malas cosechas", "AUC de L2", "AUC de L3", "p de DeLong", "Aciertos en los 10 de mayor riesgo (L2 y L3)"], filas,
              "Comparación de los dos modelos de alerta.", anchos=[2.6, 1.7, 1.1, 1.1, 1.3, 2.6]),
        p("""L3 distingue mejor y la diferencia es significativa, pero para escoger a quién visitar dentro de un mismo año los dos empatan. Esto se debe a que el
        clima de L2 sube o baja la probabilidad de años completos y ahí es donde se equivoca, mientras que el orden de los municipios dentro del año casi no cambia.
        Recomendamos L3 porque necesita menos datos: con el rendimiento del año anterior, el nivel reciente y si la última cosecha fue mala es suficiente."""),
        p("""En L3, tener una mala cosecha el año anterior multiplica los momios por 2.49. Un rendimiento del año anterior 10% mayor, con el mismo nivel reciente, los multiplica por
        0.80. Y partir de un nivel reciente 10% más alto que lo normal los multiplica por 1.37, porque hay más de dónde caer."""))


def c_lineas():
    d = lee(F4 / "escenarios_linea2_mala_cosecha.csv")
    d = d[(d.unidad == "Veracruz") & d.periodo_prob.str.startswith("2006-2025")]
    filas = [["Clima actual", n(d.perdida_actual_mxn.iloc[0] / 1e6), "No aplica", n(d.techo_10_actual.iloc[0] / 1e6)]]
    for x in d.itertuples():
        a, b = sorted((x.perdida_escenario_L3_mxn / 1e6, x.perdida_escenario_L2_mxn / 1e6))
        filas.append([esc(x.escenario), f"{n(a)} a {n(b)}", ic(x.L2_inf / 1e6, x.L2_sup / 1e6, 0), n(x.techo_10_escenario_max / 1e6)])
    return sec(
        "Las dos líneas de presupuesto",
        p("""Cuando convertimos el clima en pesos aparecieron dos pérdidas distintas. La primera es la crónica, es decir, cuánto baja el rendimiento promedio si sube la
        temperatura, y justifica medidas de adaptación como la sombra o la renovación. La segunda es la de las malas cosechas, que ya ocurre hoy, y justifica medidas de riesgo
        como la alerta o el seguro. No se suman, porque parte de los años malos ya está dentro del promedio de la primera. La línea 1 está en la {t:escenarios} y la línea 2
        queda así:"""),
        tabla("com_linea2", ["Escenario", "Pérdida al año (de L3 a L2)", "IC 95% de L2", "Techo de inversión a 10 años"], filas,
              "Pérdida esperada por malas cosechas en Veracruz, en millones de pesos de 2025.", anchos=[2.8, 2.5, 2, 2.5]),
        p("""La cuenta de cada municipio es su frecuencia de malas cosechas de 2006 a 2025, por la caída media en esos años, por el valor de su producción. El techo es el valor
        presente de evitar toda la pérdida durante 10 años con una tasa de 10%, por lo que ninguna medida debería costar más que eso. El resultado depende mucho del periodo: con los
        años de la roya (2006-2018) la pérdida sería de 263 millones al año y con los años posteriores (2019-2025), de 31. Usamos todo el periodo porque la serie reciente solo tiene 32
        malas cosechas y fue especialmente tranquila."""))


# ------------------------------------------------------------------ segunda fuente de temperatura
def c_era5():
    d = lee(F4 / "g15_diario_contraste_tc.csv").set_index("variable_era5")
    f1 = [[nom, sg(d.loc[k].sesgo_era5_menos_tc, 1, " °C"), n(d.loc[k].r_niveles, 2), n(d.loc[k].r_dentro_mun_anio, 2)] for k, nom in (
        ("tmax_media_anual", "T. máxima media anual"), ("tmin_media_anual", "T. mínima media anual"),
        ("tmax_mesmax_prim", "T. máxima del mes más caluroso de primavera"), ("tmin_mesmin_prim", "T. mínima del mes más frío de primavera"))]
    r = lee(F4 / "g15_diario_replica_tmax.csv")
    nombres = {"Base: TerraClimate, mes más caluroso": "TerraClimate, mes más caluroso (modelo base)",
               "Solo se cambia la de primavera: ERA5-Land, mes más caluroso": "ERA5-Land, mes más caluroso, solo esa variable",
               "Todas las temperaturas de ERA5-Land, mes más caluroso (mismo modelo)": "ERA5-Land, mes más caluroso, todas las temperaturas",
               "TerraClimate, media de primavera": "TerraClimate, media de primavera",
               "Solo se cambia la de primavera: ERA5-Land, media": "ERA5-Land, media de primavera, solo esa variable",
               "Todas las temperaturas de ERA5-Land, media": "ERA5-Land, media de primavera, todas las temperaturas",
               "Solo se cambia la de primavera: ERA5-Land, día más caluroso": "ERA5-Land, día más caluroso, solo esa variable",
               "Todas las temperaturas de ERA5-Land, día más caluroso": "ERA5-Land, día más caluroso, todas las temperaturas"}
    r = r.set_index("version")
    f2 = [[nom, sg(r.loc[k].efecto_pct_1c), ic(r.loc[k].ic_inf, r.loc[k].ic_sup), pval(r.loc[k].p)] for k, nom in nombres.items()]
    u = lee(F4 / "g15_diario_umbrales.csv")
    cam = u[u.forma == "cambio"]
    e = lee(F4 / "escenarios_era5_agregados.csv")
    e = e[e.unidad == "Veracruz"].set_index(["escenario", "variante", "fuente"])
    f3 = []
    for s in dict.fromkeys(e.index.get_level_values(0)):
        for v in "AB":
            a, b = e.loc[(s, v, "TerraClimate")], e.loc[(s, v, "ERA5-Land")]
            f3.append([esc(s), v, *(f"{sg(x.cambio_pct)} ({ic(x.pct_inf, x.pct_sup)})" for x in (a, b)), *(n(x.techo_10_ha, 0) for x in (a, b))])
    assert not u.cumple_regla.any()
    return sec(
        "La prueba con una segunda fuente de temperatura",
        p("""El coeficiente de −8.6% por grado mueve buena parte de los escenarios, y salía de una sola base de datos. Para ponerlo a prueba descargamos ERA5-Land
        {c:era5land}, que da la temperatura de cada hora en una malla de unos 11 km. Son 277 archivos, uno por mes de 2003 a 2025 más el inicio de 2026, que
        hace falta para cerrar el último día en hora local. Con ellos calculamos la temperatura máxima y mínima de cada día y las promediamos en cada municipio según dónde está
        el café."""),
        p("Primero revisamos que las dos fuentes midieran lo mismo:"),
        tabla("com_era_contraste", ["Variable", "Diferencia media", "Correlación", "Correlación dentro de municipio y año"], f1,
              "ERA5-Land contra TerraClimate en 2,277 municipio-año. La diferencia es ERA5-Land menos TerraClimate.", anchos=[3.8, 1.7, 1.5, 2.4]),
        p("""En niveles se parecen mucho. La última columna es la que usa el modelo, porque los efectos fijos quitan lo que es propio de cada municipio y de cada año, y ahí el
        parecido es bueno pero no perfecto. Después repetimos el modelo con todas las formas de medir el calor de primavera, para no quedarnos con la que más nos gustara:"""),
        tabla("com_era_replica", ["Cómo se mide el calor", "Efecto de +1 °C", "IC 95%", "p"], f2, "Efecto del calor de primavera en el rendimiento según la fuente y la medida. n = 2,217.", anchos=[4.6, 1.6, 1.9, 1]),
        p("""Con el mismo cálculo, ERA5-Land da el mismo signo pero 40% del tamaño, y su intervalo incluye tanto el −8.6% como el cero. Es decir, no contradice a TerraClimate,
        pero tampoco lo confirma. Hay dos explicaciones posibles que estos datos no permiten separar. Una es que ERA5-Land, por ser una malla más gruesa, mezcla altitudes en la sierra y
        eso encoge el coeficiente. La otra es que el efecto de TerraClimate esté inflado."""),
        p(f"""Como ya teníamos datos diarios, buscamos también un umbral, por ejemplo, días arriba de 30 °C en la floración. Probamos 27 indicadores de dos maneras, en lugar de la
        variable mensual y además de ella, lo que da 27 × 2 = {len(u)} modelos. Ninguno cumplió la regla de adopción. Puestos en lugar de la variable mensual todos empeoran el AIC, de
        {n(cam.d_aic.min(), 1)} a {n(cam.d_aic.max(), 1)} puntos, y solo {(u.p < .05).sum()} de los {len(u)} tuvo p < 0.05, cuando por puro azar esperaríamos {len(u)} × 0.05 = {n(len(u) * .05, 1)}."""),
        p("""Por último repetimos los escenarios completos. No bastaba con cambiar −8.6 por −3.4, porque el modelo A también calienta la temperatura mínima, así que
        ajustamos de nuevo los dos modelos:"""),
        tabla("com_era_escenarios", ["Escenario", "Modelo", "TerraClimate: % (IC 95%)", "ERA5-Land: % (IC 95%)", "Techo con Terra-Climate", "Techo con ERA5-Land"], f3,
              "Cambio en la producción de Veracruz y techo de inversión a 10 años en pesos de 2025 por hectárea, según la fuente de temperatura.",
              anchos=[1.9, 1.1, 2.75, 2.75, 1.4, 1.4]),
        p("""El modelo A pierde cerca de la mitad de su efecto y deja de ser significativo, mientras que el B casi no cambia. Para decidir, lo que importa es el techo: con 1 °C más va de
        8,800 a 12,900 pesos por hectárea con la fuente principal y baja hasta 6,700 con la otra. Una medida que solo se paga por arriba de 6,700 pesos por hectárea depende de qué
        fuente de temperatura se use."""))


# ------------------------------------------------------------------ óptimos, 2027 y futuro
def c_optimos():
    d = lee(F4 / "optimos_corte.csv").set_index("variable")
    e5 = lee(F4 / "g15_diario_optimos.csv")
    e5 = e5[e5.enfoque.str.startswith("entre")].set_index("variable")
    filas = []
    for k, nom, dec in (("tmax_media_anual", "T. máxima media anual (°C)", 1), ("tmedia_anual", "Temperatura media anual (°C)", 1), ("tmin_media_anual", "T. mínima media anual (°C)", 1),
                        ("geo_alt_cafe_media_m", "Altitud de la zona cafetalera (m)", 0), ("ppt_anual", "Lluvia anual (mm)", 0)):
        x, hay = d.loc[k], d.loc[k].optimo == d.loc[k].optimo
        otra = e5.loc[k].optimo if k in e5.index else None
        filas.append([nom, n(x.optimo, dec) if hay else "No hay", ic(x.ic_inf, x.ic_sup, dec) if hay else "No aplica", pval(x.p_b2), f"{n(100 * x.frac_boot_maximo)}%",
                      "No se calculó" if otra is None else n(otra, dec) if otra == otra else "No hay"])
    a = lee(F4 / "optimos_franjas_altitud.csv")
    franja = ["300 a 600", "600 a 900", "900 a 1,200", "1,200 a 1,500", "1,500 a 1,800"]
    f2 = [[f, x.municipios, n(x.rend_ponderado, 2), n(x.tmedia, 1), f"{n(x.pct_produccion, 1)}%"] for f, x in zip(franja, a.itertuples(), strict=True)]
    return sec(
        "Puntos óptimos y meses críticos",
        p("""Otra pregunta era si existe una temperatura, una altitud o una lluvia ideal para el café. Para buscarla comparamos a los 99 municipios con una curva de segundo grado y
        los factores estructurales y sociales como controles. Si la curva tiene un máximo, ese es el óptimo, y repetimos la cuenta con 2,000 remuestras de municipios para ver qué tan
        seguido aparece:"""),
        tabla("com_optimos", ["Variable", "Óptimo", "IC 95%", "p de la curvatura", "Remuestras con máximo", "Óptimo con ERA5-Land"], filas,
              "Óptimos del rendimiento entre municipios.", anchos=[3, 1.1, 1.6, 1.3, 1.5, 1.5]),
        p("""Solo la temperatura máxima media tiene un óptimo claro, y sale casi igual con las dos fuentes. La altitud no tiene uno propio. Por franjas el rendimiento es parecido entre 300
        y 1,500 metros y solo baja más arriba, donde hay muy poca producción:"""),
        tabla("com_altitud", ["Altitud (m)", "Municipios", "Rendimiento (t/ha)", "Temperatura media (°C)", "Parte de la producción"], f2,
              "Rendimiento ponderado por superficie según la altitud de la zona cafetalera.", anchos=[2, 1.5, 2, 2.2, 2]),
        p("""Después buscamos si algún mes pesa más que los otros, con la temperatura máxima de cada mes desde julio del año anterior. La {f:com_meses} muestra los 18
        efectos:"""),
        fig("com_meses", "Cambio del rendimiento por 1 °C más en la temperatura máxima de cada mes, con su intervalo de 95%."),
        p("""Abril (−7.2%) y junio (−10.3%) bajan el rendimiento, pero mayo, que está en medio, lo sube 14.8% y es el único que pasa la corrección de Holm. Un
        efecto que cambia de signo entre meses vecinos no parece agronómico. Los meses están correlacionados y el modelo los compensa entre sí. Al sumarlos por fase del ciclo
        (floración, llenado del grano, maduración) ninguno es significativo, por lo que no recomendamos actuar en un mes en particular."""),
        p("""Lo que no se pudo estimar es la mejor época de siembra. El café es perenne y ninguna fuente pública registra cuándo se plantó cada cafetal, así que ese calendario
        tendría que venir de la literatura agronómica."""))


def c_2027():
    t = lee(F4 / "proyeccion_2027_tendencia_clima.csv").set_index("variable")
    l1 = lee(F4 / "proyeccion_2027_linea1.csv").set_index("variante")
    b = lee(F4 / "proyeccion_2027_banda.csv")
    l2 = lee(F4 / "proyeccion_2027_linea2.csv")
    l2 = l2[l2.unidad == "Veracruz"].set_index("periodo")
    filas = []
    for x in b[b.variante == "A"].itertuples():
        y = l2.loc[x.periodo]
        filas.append([x.periodo, n(round(x.prod_2027_p50, -2)), f"{n(round(x.prod_2027_p10, -2))} a {n(round(x.prod_2027_p90, -2))}",
                      f"{n(y.n_malas_esperadas_L3)} a {n(y.n_malas_esperadas_L2)}", f"{n(y.perdida_L3_mill)} a {n(y.perdida_L2_mill)}"])
    A, B, tx = l1.loc["A"], l1.loc["B"], t.loc["tmax_max_prim"]
    return sec(
        "Proyección para 2027",
        p(f"""También nos preguntamos qué pasaría en un año concreto. Esto no es un pronóstico del clima de 2027. Lo que hicimos fue extender la tendencia de 2003 a 2025 y aplicar los
        mismos modelos, con la superficie y el precio fijos en su promedio de 2019-2025. La temperatura máxima del mes más caluroso de primavera sube {n(tx.pendiente_anual, 3)} °C por año
        (p = {n(tx.p, 3)}), lo que da {sg(tx.delta_2027, 2, ' °C')} entre 2022, el centro de la base, y 2027. La lluvia no tiene tendencia (p = {n(t.loc['ppt_anual'].p, 2)})."""),
        p(f"""Con ese calentamiento el modelo A da un cambio de {sg(A.cambio_pct)} en la producción (IC 95% de {ic(A.pct_inf, A.pct_sup)}) y el B de {sg(B.cambio_pct)}
        (IC 95% de {ic(B.pct_inf, B.pct_sup)}). Ahora bien, un año cualquiera puede ser bueno o malo por razones que no son la tendencia. Para incluirlo usamos cuánto se ha desviado el
        rendimiento del estado respecto a sus cinco años anteriores, en tres periodos:"""),
        tabla("com_2027", ["Periodo de referencia", "Producción, mediana (t)", "Banda de 80% (t)", "Municipios con mala cosecha", "Pérdida por malas cosechas (millones)"], filas,
              "Escenario para 2027 con el modelo A. Los rangos de las últimas dos columnas van de L3 a L2.", anchos=[2.8, 1.8, 2.4, 1.8, 2]),
        p(f"""La variación de un año a otro pesa mucho más que la tendencia: el calentamiento resta de 2% a 6%, mientras que 2016, el peor año de la roya, quedó 38% abajo de los cinco
        anteriores. Hay otra advertencia. La producción venía subiendo, de 218 mil toneladas en 2019 a 267 mil en 2025 en los 99 municipios, y los modelos no proyectan esa recuperación. Si 2027 partiera
        del nivel de 2025 serían de {n(round(A.prod_2027_desde_2025_t, -2))} a {n(round(B.prod_2027_desde_2025_t, -2))} toneladas. Con el rendimiento de 2026 el modelo L3 podría dar una lista de municipios por
        vigilar en lugar de un promedio."""))


def c_gaez():
    g = lee(F4 / "g15_gaez_resumen.csv").set_index("grupo")
    v = g.loc["Veracruz"]
    q = js(F4 / "g15_resumen.json")["gaez"]
    s = q["spearman"]

    def par(a, b):
        return f"{sg(v[a], 0)} y {sg(v[b], 0)}"
    filas = [["Aptitud, década de 2020", par("cambio_si_45_2020_pct", "cambio_si_85_2020_pct"), par("cambio_si0_45_2020_pct", "cambio_si0_85_2020_pct")],
             ["Aptitud, década de 2050", par("cambio_si_45_2050_pct", "cambio_si_85_2050_pct"), par("cambio_si0_45_2050_pct", "cambio_si0_85_2050_pct")],
             ["Rendimiento alcanzable, década de 2020", par("cambio_y_45_2020_pct", "cambio_y_85_2020_pct"), par("cambio_y0_45_2020_pct", "cambio_y0_85_2020_pct")],
             ["Rendimiento alcanzable, década de 2050", "Sin capa disponible", par("cambio_y0_45_2050_pct", "cambio_y0_85_2050_pct")]]
    return sec(
        "El contraste con GAEZ",
        p(f"""GAEZ {{c:gaez}} es el modelo de la FAO que califica qué tan apto es cada lugar del mundo para un cultivo. Lo usamos como una opinión externa, no como insumo.
        Según ese modelo la zona cafetalera tiene un índice de aptitud de {n(v.aptitud_hist)} sobre 10,000 y podría dar {n(v.alcanzable_hist_kg_ha)} kg de café verde por hectárea con insumos altos. Hoy da
        {n(v.observado_verde_kg_ha)}, es decir, {n(v.pct_del_alcanzable)}% de lo alcanzable. Para comparar convertimos la cereza en café verde con un factor de 57.5 / 245 = 0.235, que es un supuesto. En la
        {{f:com_gaez}} están las dos comparaciones:"""),
        fig("com_gaez", "Aptitud según GAEZ y rendimiento observado (izquierda), y parte del rendimiento alcanzable que se usa contra la brecha del proyecto (derecha, en escala logarítmica), por municipio."),
        p(f"""La aptitud no dice nada del rendimiento observado (correlación de Spearman de {n(s['aptitud_vs_rendimiento_observado'], 2)}). Lo que separa a los municipios es el manejo y la historia,
        no un índice de 9 km de resolución. En cambio, los municipios que aprovechan menos su potencial son los mismos que quedan más lejos de nuestra meta (Spearman de
        {n(s['pct_del_alcanzable_vs_brecha_t_ha'], 2)}), por lo que una fuente independiente respalda cómo medimos la brecha."""),
        p("""Con el futuro no coincidimos. Nuestros escenarios dan pérdidas y GAEZ da mejoras, así que bajamos también las capas sin el efecto del CO₂ para ver de dónde venía la
        diferencia:"""),
        tabla("com_gaez_co2", ["Cambio contra 1981-2010", "Con CO₂ (RCP 4.5 y 8.5)", "Sin CO₂ (RCP 4.5 y 8.5)"], filas, "Cambio futuro de la aptitud y del rendimiento alcanzable del café en Veracruz según GAEZ.",
              anchos=[3.6, 2.6, 2.6]),
        p("""El CO₂ explica solo una parte. El resto viene de que GAEZ premia que las zonas altas dejen de ser frías, mientras que en los 69 municipios que ya están arriba del óptimo la
        aptitud casi no se mueve. Además, GAEZ no ve la roya ni el calor extremo de la primavera. Entonces, reportamos las dos respuestas: no tenemos cómo demostrar cuál se
        acerca más."""))


def c_unam():
    d = lee(F4 / "g15_unam_fechas_perdidas.csv")
    d = d[(d.grupo == "Veracruz") & (d.variable == "d_tmax_max_prim")].set_index("rcp")
    f1 = [[f"RCP {r}", *(sg(d.loc[r][f"delta_{h}"], 1, " °C") for h in ("2021-2040", "2041-2060", "2081-2100")),
           *(f"{n(d.loc[r][f'perdida_mill_{a}_B'])} a {n(d.loc[r][f'perdida_mill_{a}_A'])}" for a in (2030, 2040, 2050))] for r in (4.5, 8.5)]
    return sec(
        "Cuándo llegaría el calentamiento",
        p("""El reporte le pone fecha al primer y al segundo grado con la {f:calendario}. Aquí están los números que la sostienen. Tradujimos los escenarios de la UNAM {c:unam} a la variable del
        modelo, la temperatura máxima más alta de marzo a junio, y calculamos la pérdida de cada año con los modelos A y B:"""),
        tabla("com_unam", ["Escenario", "2021-2040", "2041-2060", "2081-2100", "Pérdida en 2030", "Pérdida en 2040", "Pérdida en 2050"], f1,
              "Calentamiento de la máxima de primavera contra 1981-2010 y pérdida anual contra la base 2019-2025, en millones de pesos de 2025.", anchos=[1.3, 1.2, 1.2, 1.2, 1.4, 1.4, 1.4]),
        p(f"""Lo que más nos llamó la atención es que lo observado ya va adelantado. En 2019-2025 la máxima de primavera estuvo {n(d.calentamiento_2019_2025_observado.iloc[0], 1)} °C arriba de 1981-2010,
        cuando los escenarios esperaban de {n(d.calentamiento_a_2022_proyectado.min(), 1)} a {n(d.calentamiento_a_2022_proyectado.max(), 1)} °C para estos años. Puede ser que los años recientes, con 2024 a la cabeza, hayan
        sido excepcionales, o que los modelos regionales se queden cortos en los extremos de primavera. Por eso las fechas van como un rango: de 2032, si sigue la tendencia, a 2049 con RCP 8.5 para el primer
        grado. Con RCP 4.5 llegaría hasta 2081."""))


def complementos():
    return sec(
        "Análisis Complementarios",
        p("""El reporte técnico resume en una o dos frases varios análisis que tomaron días. En esta sección están completos, porque son los que sostienen las decisiones y porque varios
        salieron distinto a lo que esperábamos. Se agrupan así:"""),
        lista("Datos y supuestos: imputación, rezago del clima, sensibilidad de los coeficientes, definición de mala cosecha y diferencias entre el censo y el SIAP.",
              "Riesgo y dinero: comparación de los modelos de alerta y las dos líneas de presupuesto.",
              "Clima: segunda fuente de temperatura, puntos óptimos, proyección para 2027, GAEZ y escenarios de la UNAM."),
        subs=[c_imputacion(), c_rezago(), c_sensibilidad(), c_mala_base(), c_censo(), c_l2l3(), c_lineas(), c_era5(), c_optimos(), c_2027(), c_gaez(), c_unam()])
