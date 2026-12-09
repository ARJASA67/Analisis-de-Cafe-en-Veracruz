"""Contenido del reporte técnico (Fase 6). Una función por sección.

Aquí están de la Introducción a las Hipótesis y el Desarrollo. Las demás secciones viven en
sec_teoria.py, sec_resultados.py, sec_plan.py y sec_conclusiones.py.

Escribe outputs/fase6/reporte/spec.json, que se convierte en Word con generar_docx.py.
Las tablas de modelos se arman de los CSV de outputs/, no se transcriben. Las cifras que
van dentro de los párrafos se cotejan con 03_cotejo_cifras.py.

Uso (desde la raíz):
    python -X utf8 scripts/06_reporte/02_contenido_reporte.py
    python scripts/06_reporte/generar_docx.py outputs/fase6/reporte/spec.json \
        -o outputs/fase6/reporte/Reporte_Cafe_Veracruz.docx --preview outputs/fase6/reporte/preview
"""
import json

from comun_reporte import (F4, PORTADA, RAIZ, TIPOS, cod, ec, fig, ic, lee, lista, n, numera, p, pval, sec, sg, tabla)
from sec_conclusiones import conclusiones
from sec_plan import limitaciones, plan
from sec_resultados import resultados
from sec_teoria import herramientas, marco

SALIDA = RAIZ / "outputs" / "fase6" / "reporte"


def introduccion():
    return sec(
        "Introducción",
        p("""Una taza de café de Coatepec, de Huatusco o de Zongolica pasa por muchas manos antes de llegar a la mesa: quien
        poda la planta, quien corta la cereza, el intermediario que la compra, el beneficio que la seca y la tostadora que
        le pone la etiqueta. De todos ellos, el que más arriesga es el productor, porque depende de un clima que cambia, de
        una plaga que puede tirar la cosecha completa y de un precio que se decide en otro país."""),
        p("""Veracruz es el segundo productor de café de México. En 2025 cosechó 267,792 toneladas de café cereza, 25% del
        total nacional, solo debajo de Chiapas {c:siap}. Sin embargo, ese mismo estado producía 343,912 toneladas en 2003
        con prácticamente la misma superficie. Es decir, en poco más de veinte años cada hectárea pasó de dar 2.41 a dar
        1.87 toneladas. A esa medida, las toneladas de café cereza que da cada hectárea cosechada, le llamamos rendimiento, y es
        la que seguimos en todo el proyecto. ¿Qué pasó en medio y qué se puede hacer?"""),
        p("""En este proyecto construimos un diagnóstico del café de Veracruz únicamente con datos públicos. Trabajamos con
        99 municipios cafetaleros durante 23 años (2003 a 2025), lo que da 2,277 observaciones municipio-año, y unimos la
        producción del SIAP con el clima, el Censo Agropecuario 2022, la marginación, los precios internacionales y las
        declaratorias de desastre. Fueron 1,373 archivos de más de quince fuentes, cada uno registrado con su dirección, su
        fecha de descarga y su huella digital."""),
        p("""Sobre esa base encadenamos los métodos de la materia. Primero el análisis de factores resume decenas de
        variables en ocho factores, después el *clustering* agrupa a los municipios en tipologías y el análisis
        discriminante las valida. Luego la regresión lineal mide cuánto cambia el rendimiento con el clima y la regresión
        logística estima la probabilidad de una mala cosecha. Al final, todo eso se convierte en pesos: cuánto se pierde,
        cuánto cuesta evitarlo y en qué conviene invertir."""),
        p("""El reporte está pensado para quien tiene que decidir dónde poner el dinero, como la Secretaría de Agricultura y
        Desarrollo Rural (SADER), la secretaría estatal del ramo (SEDARPA), el INIFAP y los ayuntamientos cafetaleros. Por
        eso cada recomendación lleva su costo, su beneficio esperado y qué tan fuerte es la evidencia que la respalda,
        incluso cuando la respuesta es que todavía no conviene gastar."""),
        limite=550)


def objetivo():
    return sec(
        "Objetivo",
        p("""Diagnosticar la producción de café de los municipios de Veracruz de 2003 a 2025 mediante métodos multivariados y
        modelos lineales aplicados a datos públicos, con el fin de identificar en qué municipios rinde mejor y peor
        el café y por qué, cómo afecta el clima al rendimiento (las toneladas de café cereza que da cada hectárea cosechada) y en qué
        conviene invertir para producir y vender mejor."""),
        p("Dicho de otra forma, buscamos responder tres preguntas:"),
        lista("¿En qué municipios rinde mejor y peor el café, y por qué?", "¿Cómo afecta el clima al rendimiento del café?",
              "¿En qué conviene invertir para producir y vender mejor el café?", numerada=True),
        p("Los objetivos específicos son:"),
        lista(
            "Construir una base municipal y anual con la producción, el clima, la estructura productiva, el contexto social y los precios, verificada contra sus fuentes.",
            "Reducir las variables de cada municipio a factores interpretables y agrupar a los municipios en tipologías validadas con análisis discriminante.",
            "Estimar cuánto cambia el rendimiento por cada grado de temperatura y por cada 100 mm de lluvia, con la verificación de los supuestos del modelo.",
            "Estimar la probabilidad de una mala cosecha y evaluar si el modelo sirve como alerta temprana con años que no vio.",
            "Calcular la pérdida esperada en toneladas y pesos bajo escenarios de calentamiento y de menos lluvia.",
            "Comparar el costo y el beneficio de las medidas posibles y proponer un plan de acción con presupuesto.",
            numerada=True))


def hipotesis():
    return sec(
        "Hipótesis",
        p(r"""Planteamos seis hipótesis, una por cada parte del análisis. Las estadísticas se evalúan con $\alpha = 0.05$ y
        las demás con un umbral fijo. En las Conclusiones se retoma cada una."""),
        tabla("hipotesis", ["", "Tema", "Hipótesis nula", "Hipótesis alternativa"], [
            ["H1", "Tipologías", "Los grupos de municipios no son estables al remuestrear (Jaccard medio menor que 0.75 en algún grupo)", "Todos los grupos son estables (Jaccard medio de 0.75 o más)"],
            ["H2", "Calor", "La temperatura máxima de primavera no cambia el rendimiento", "El rendimiento cambia con la temperatura máxima de primavera; esperamos que baje"],
            ["H3", "Lluvia", "La lluvia del año no cambia el rendimiento", "El rendimiento cambia con la lluvia; esperamos que baje cuando llueve menos"],
            ["H4", "Factores no ambientales", "Ningún factor estructural o social se asocia con el rendimiento entre municipios", "Al menos uno se asocia con el rendimiento, en especial la asistencia técnica"],
            ["H5", "Alerta temprana", "El modelo logístico no distingue las malas cosechas fuera de muestra (AUC de 0.5)", "El modelo las distingue (AUC mayor que 0.5)"],
            ["H6", "Inversión", "Las medidas para producir más no recuperan su costo en 10 años (beneficio/costo menor que 1)", "Al menos una lo recupera en el escenario medio"],
        ], "Hipótesis del proyecto.", anchos=[0.6, 1.6, 4, 4], alineacion="izquierda"))


# ------------------------------------------------------------------ Desarrollo
def d_datos():
    return sec(
        "Recolección y verificación de los datos",
        p("""Primero descargamos las fuentes. La variable central es el rendimiento de café cereza por municipio y año del
        SIAP, y alrededor de ella reunimos todo lo que podría explicarla. Las fuentes quedaron de la siguiente manera:"""),
        tabla("fuentes", ["Bloque", "Fuente", "Periodo", "Para qué se usó"], [
            ["Producción", "SIAP, cierre agrícola municipal {c:siap}", "2003-2025", "Superficie, producción, rendimiento y precio medio rural"],
            ["Producción", "Observatorio de la Cafeticultura Veracruzana {c:observacafe}", "2003-2021", "Validar la lectura del SIAP"],
            ["Clima", "TerraClimate, malla mensual de 4 km {c:terraclimate}", "1981-2025", "Temperatura, lluvia y déficit hídrico por municipio"],
            ["Clima", "Estaciones del SMN {c:smn}", "Hasta 2026", "Validar a TerraClimate"],
            ["Clima", "ERA5-Land, por hora {c:era5land}", "2003-2025", "Segunda fuente de temperatura"],
            ["Clima futuro", "Escenarios de la UNAM {c:unam}", "2021-2100", "Ponerle fecha al calentamiento"],
            ["Estructura", "Censo Agropecuario 2022 {c:ca2022}", "2022", "Manejo, crédito, asistencia y problemas"],
            ["Social", "Censo 2020 {c:censo2020} y CONAPO {c:conapo}", "2020", "Escolaridad, lengua indígena y marginación"],
            ["Geografía", "Copernicus DEM {c:dem} y MapSPAM {c:mapspam}", "2020", "Altitud de la zona cafetalera"],
            ["Mercado", "Banco Mundial {c:bm}, Banxico {c:banxico} e INPC {c:inpc}", "2003-2025", "Precio internacional en pesos de 2025"],
            ["Eventos", "CENAPRED {c:cenapred}", "2000-2024", "Declaratorias por ciclones, lluvia, frío y sequía"],
        ], "Fuentes de datos.", anchos=[1.3, 3.6, 1.3, 3.4], alineacion="izquierda"),
        p("""El primer problema fue que varias ligas oficiales ya no existían. El SIAP cambió de dominio, el sitio de CONAPO
        también y el catálogo de estaciones del SMN devolvía error, por lo que hubo que encontrar las direcciones nuevas y
        documentarlas. Los archivos se guardan tal como se descargaron y toda la limpieza ocurre en scripts."""),
        p("""Después verificamos que los datos cuadraran. La suma municipal del SIAP coincide con el total estatal que
        publica el Observatorio, con una diferencia de 0.0% en los 19 años que comparten. Cabe aclarar que el Observatorio
        compila sus tablas a partir del SIAP, así que esto confirma que leímos bien los archivos, pero no es una fuente
        independiente."""),
        p("""El segundo problema fue el clima. De los 99 municipios cafetaleros solo 19 tienen una estación del SMN con al
        menos 70% de sus días completos, y municipios tan importantes como Zongolica o Atzalan no tienen ninguna que cumpla. Por eso
        usamos TerraClimate como fuente principal y dejamos las estaciones para validarla. En 76 estaciones la correlación
        mensual mediana fue de 0.82 en lluvia, 0.93 en temperatura máxima y 0.96 en temperatura mínima."""))


def d_limpieza():
    return sec(
        "Limpieza, unión y exploración",
        p("""Continuamos con la limpieza. Sumamos el café de riego y el de temporal, homologamos los encabezados del SIAP, que
        cambian de un año a otro, y unimos todo por la clave municipal de INEGI y no por el nombre. Definimos como municipio
        cafetalero al que cosechó café en al menos 10 de los 23 años. Son 99 y producen 99.87% del café del estado. Con un
        umbral de 8 años serían 100 y con uno de 12 seguirían siendo 99, así que la definición casi no influye."""),
        p("""El rendimiento faltaba en 60 de los 2,277 municipio-año, casi todos de 2003 a 2009. Para rellenarlos probamos
        cuatro métodos ocultando datos que sí conocíamos, con 50 repeticiones de cada uno. Nos quedamos con los efectos fijos
        de municipio y año más la desviación propia del municipio interpolada entre sus años vecinos, porque fue el único con
        poco error y sin sesgo en los extremos de la serie. Los modelos principales usan solo los 2,217 datos observados y los
        imputados entran como prueba de sensibilidad."""),
        p("""Una vez que tuvimos la base, exploramos los datos. La {f:series} muestra lo que más nos llamó la atención:"""),
        fig("series", "Producción, superficie cosechada y rendimiento de café cereza en Veracruz, 2003-2025. La franja marca los años de la roya (2013-2017)."),
        p("""De 2014 a 2016 la producción cayó 46%, en plena epidemia de la roya, el hongo que tira las hojas del cafeto. La
        Organización Internacional del Café (OIC) describe el mismo golpe a nivel nacional {c:oic}. La superficie casi no se
        movió, así que la caída es de rendimiento. Para 2025 la producción apenas había regresado a 268 mil toneladas, 22%
        menos que en 2003."""),
        p("""Ahora vemos dónde está el café. En la {f:mapa_produccion_rendimiento} el mapa de la izquierda dice quién produce
        más y el de la derecha quién aprovecha mejor su tierra:"""),
        fig("mapa_produccion_rendimiento", "Producción media anual y rendimiento medio por municipio cafetalero, 2019-2025."),
        p("""Los dos mapas no se parecen. Tezonapa es el mayor productor y aparece entre los claros del segundo mapa, mientras
        que Catemaco, que produce mucho menos, tiene de los mejores rendimientos. Por último revisamos el clima de la zona
        cafetalera desde 1981, que se presenta en la {f:clima}:"""),
        fig("clima", "Clima medio de los 99 municipios cafetaleros, 1981-2025, con su tendencia lineal. La línea punteada indica una tendencia no significativa."),
        p("""La temperatura máxima sube 0.33 °C por década (IC 95% de 0.25 a 0.41) y la mínima 0.18 °C. La lluvia no tiene una
        tendencia significativa (p = 0.24), pero el déficit hídrico crece 21 mm por década. Es decir, llueve más o menos lo
        mismo, pero con más calor esa agua alcanza para menos."""))


def d_supuestos():
    return sec(
        "Verificación de supuestos",
        p("""Antes de ajustar los modelos revisamos si los datos cumplían lo que cada método pide. Para el análisis de factores
        separamos las variables en tres bloques (estructural, social y clima). Quitamos las que eran casi copias de otra y las
        que tenían una adecuación individual menor que 0.5, y el resultado fue el siguiente:"""),
        tabla_kmo(),
        p("""Los tres bloques superan el mínimo de 0.6 y en los tres la prueba de Bartlett es significativa. El de clima es el
        más justo. La normalidad multivariada, en cambio, se rechaza en todos los bloques con las pruebas de Mardia y de
        Henze-Zirkler. Esto no afecta a los factores ni al *clustering*, pero sí al análisis discriminante, por lo que ahí
        decidimos evaluar la exactitud con validación cruzada."""),
        p("""Para la regresión comparamos primero el rendimiento en toneladas con su logaritmo. En la {f:qq_residuos} se ven
        los residuos de las dos versiones:"""),
        fig("qq_residuos", "Gráficos Q-Q de los residuos del modelo base con el rendimiento en logaritmo y en toneladas por hectárea."),
        p("""En toneladas los residuos se acercan más a la normal. Aun así elegimos el logaritmo porque sale mejor en la forma
        funcional, en la varianza y en el número de observaciones influyentes (83 contra 120), y con 2,217 observaciones la
        normalidad es el supuesto que menos pesa. La versión en toneladas se quedó como sensibilidad. Los diagnósticos del
        modelo base quedaron así:"""),
        tabla("diagnosticos", ["Supuesto", "Prueba", "Resultado", "¿Se cumple?", "Qué hicimos"], [
            ["Linealidad", "RESET de Ramsey", "p = 0.005", "No", "Probar umbrales y términos cuadráticos"],
            ["Normalidad", "Shapiro-Wilk", "W = 0.907, p < 0.001", "No", "Contraste con regresión robusta"],
            ["Varianza constante", "Breusch-Pagan", "p < 0.001", "No", "Errores de Driscoll-Kraay"],
            ["Independencia", "Wooldridge", "p < 0.001", "No", "Errores de Driscoll-Kraay con 2 rezagos"],
            ["Multicolinealidad", "VIF", "Máximo de 1.8", "Sí", "Nada"],
            ["Influyentes", "Distancia de Cook", "Máximo de 0.017", "Sí", "Reportar con y sin los 83 casos mayores que 4/n"],
        ], "Diagnóstico de los supuestos de la regresión.", anchos=[2.1, 1.6, 2.2, 1.1, 2.9], alineacion="izquierda"),
        p("""Fallan cuatro de los seis. No es raro en un panel donde todos los municipios comparten la roya y el clima del mismo
        año, pero significa que los errores estándar comunes serían demasiado optimistas. Por eso usamos los de
        Driscoll-Kraay, que admiten varianza distinta, correlación en el tiempo y correlación entre municipios."""))


def tabla_kmo():
    c = lee(F4 / "pca_factores_criterios.csv")
    filas = [[r.bloque.capitalize(), r.variables, n(r.kmo, 2), n(r.bartlett_chi2), r.bartlett_gl, pval(r.bartlett_p)] for r in c.itertuples()]
    return tabla("kmo", ["Bloque", "Variables", "KMO", "Bartlett χ²", "gl", "p"], filas, "Adecuación de los datos para el análisis de factores.")


def d_factores():
    nom = lee(F4 / "pca_factores_nombres.csv")
    et = lee(RAIZ / "scripts/04_modelos/etiquetas_variables.csv").set_index("variable").etiqueta
    filas = []
    for r in nom.itertuples():
        vs = [x.rsplit(" (", 1) for x in r.cargas_salientes.split("; ")][:4]
        filas.append([r.bloque.capitalize(), r.nombre, "; ".join(f"{et[v].split(' (')[0]} ({float(c[:-1]):.2f})".replace("-", "−") for v, c in vs)])
    return sec(
        "Etapa 1: análisis de factores",
        p("""Para decidir cuántos factores conservar comparamos cuatro criterios: Kaiser, análisis paralelo de componentes,
        análisis paralelo de factores y el MAP de Velicer. Elegimos el número que dieran más criterios, como se observa en la
        {f:sedimentacion}:"""),
        fig("sedimentacion", "Gráficos de sedimentación y análisis paralelo por bloque. Los puntos grandes son los factores conservados."),
        p("""Quedaron 3 factores estructurales, 2 sociales y 3 de clima, que resumen 41 variables y explican 54%, 63% y 71% de la
        varianza de su bloque. Usamos rotación promax cuando los factores salían correlacionados (bloques estructural y social)
        y varimax cuando no (clima). Los nombres los pusimos según las cargas más altas:"""),
        tabla("factores", ["Bloque", "Factor", "Variables con mayor carga"], filas, "Los ocho factores y sus cargas principales.", anchos=[1.5, 2.6, 5.7], alineacion="izquierda"),
        p("""En el bloque social la rotación promax da tres cargas mayores que 1. Ocurre porque son coeficientes de regresión y no
        correlaciones, y los dos factores están muy relacionados entre sí (−0.66). Hay dos factores débiles, el de insumos
        químicos y crédito y el de variabilidad climática, porque cambian cuando se usan correlaciones de Spearman o se quitan
        los municipios atípicos."""))


def d_clusters():
    return sec(
        "Etapa 2: clustering",
        p("""Con los ocho puntajes factoriales de cada municipio probamos el método de Ward y *k*-medias, de 2 a 8 grupos. El
        rendimiento no entró a propósito: si las tipologías se formaran con él, después sería circular usarlas para
        explicarlo. Para medir la estabilidad remuestreamos 500 veces cada solución con el siguiente código:"""),
        cod("02_clustering.R", """
for (k in KS) {
  cb_km <- clusterboot(X, B = B_BOOT, bootmethod = "boot", clustermethod = kmeansCBI,
                       krange = k, runs = RUNS, criterion = "ch", count = FALSE,
                       showplots = FALSE, seed = 20261204 + k)
  cb_wd <- clusterboot(X, B = B_BOOT, bootmethod = "boot", clustermethod = hclustCBI,
                       method = "ward.D2", k = k, count = FALSE, showplots = FALSE,
                       seed = 20261204 + k)
}"""),
        p("""La regla la aplicamos a *k*-medias y fue elegir la mayor silueta entre las soluciones cuyos grupos tuvieran todos un
        Jaccard medio de 0.75 o más. En la {f:indices_k} se ve que solo una cumple:"""),
        fig("indices_k", "Índices de k-medias por número de grupos. El punto naranja es la solución elegida y la línea punteada el mínimo de estabilidad."),
        p("""Nos quedamos con tres grupos, que además tienen el mejor índice de Calinski-Harabasz. Con 2 el Jaccard mínimo es de
        0.74 y con 4 baja a 0.62. La silueta de 0.24 es baja, y eso hay que decirlo: los municipios no forman islas, sino que
        pasan poco a poco de un tipo a otro."""),
        p("""Cabe aclarar que Ward con 2 grupos también pasa el mínimo (Jaccard de 0.79 y silueta de 0.27), así que otra regla pudo
        dar dos tipologías. Esa solución separa a los 22 municipios de la sierra indígena, con 2 de la tierra baja, del resto
        del estado. Los tres grupos conservan casi la misma división y además parten ese resto en zona alta y tierra baja, que
        tienen climas muy distintos. Los perfiles se comparan en la {f:perfiles}:"""),
        fig("perfiles", "Puntaje medio de cada tipología en los ocho factores."),
        p("""El algoritmo solo entrega grupos numerados. El nombre se lo pusimos nosotros, con lo que más distingue a cada uno:"""),
        tabla("nombres_zonas", ["Zona", "Por qué se llama así"], [
            ["Zona alta central (49 municipios)", "*Alta* porque sus cafetales están a 1,126 m en promedio, la mayor altitud de las tres, y *central* porque casi todos sus municipios están en las montañas del centro del estado. Es fresca, con más agua y con un manejo arriba del promedio"],
            ["Tierra baja tecnificada (28 municipios)", "*Baja* porque sus cafetales están a 481 m, menos de la mitad, y es la más cálida y seca. *Tecnificada* porque es donde más unidades usan fertilizante químico (66%) y reciben asistencia técnica (8.2%)"],
            ["Sierra indígena de bajo manejo (22 municipios)", "*Sierra indígena* porque está en zonas serranas donde 66% de la población de cada municipio, en promedio, habla una lengua indígena. *De bajo manejo* porque es donde menos se poda (24% de las unidades) y se fertiliza (25%)"]],
            "Origen del nombre de cada tipología. Los porcentajes de manejo son promedios municipales de las unidades agrícolas que usan alguna tecnología (Censo Agropecuario 2022), no solo de las de café.",
            anchos=[2.6, 7], alineacion="izquierda"),
        p("""El *bajo manejo* describe las labores que registra el censo, no la capacidad de quienes producen, que son también los de
        mayor rezago. La ubicación de las tres aparece en la {f:mapa_tipologias}:"""),
        fig("mapa_tipologias", "Tipologías de los municipios cafetaleros de Veracruz."),
        p("""Aunque no le dimos coordenadas al algoritmo, los grupos salieron casi contiguos en el mapa. Sus rendimientos medios de
        2003 a 2025 son de 2.23, 2.01 y 1.83 toneladas por hectárea, respectivamente."""))


def d_lda():
    c = lee(F4 / "discriminante_confusion.csv")
    c = c[c.modelo == "A factores, LDA LOO"].pivot(index="observada", columns="predicha", values="Freq")
    filas = [[TIPOS[i - 1], *(int(c.loc[i, j]) for j in (1, 2, 3)), f"{100 * c.loc[i, i] / c.loc[i].sum():.0f}%"] for i in (1, 2, 3)]
    aciertos = sum(c.loc[i, i] for i in (1, 2, 3))
    assert (aciertos, c.values.sum()) == (93, 99)
    return sec(
        "Etapa 3: análisis discriminante",
        p("""Después comprobamos si las tipologías se pueden reconocer. Ajustamos un análisis discriminante lineal (LDA) con los
        ocho factores y lo evaluamos dejando un municipio fuera a la vez:"""),
        tabla("confusion", ["Tipología real", "Zona alta", "Tierra baja", "Sierra indígena", "Aciertos"], filas, "Matriz de confusión del LDA con validación dejando uno fuera.", anchos=[3, 1.3, 1.3, 1.5, 1.2]),
        p("""Acierta en 93 de 99 municipios, 93 / 99 = 93.9%, contra 37.4% que se esperaría por azar. También probamos la versión
        cuadrática (QDA), que no supone covarianzas iguales, pero bajó a 87.9% porque con 22 municipios en un grupo le faltan
        datos para estimar su matriz. La prueba M de Box rechaza la igualdad de covarianzas (p < 0.001), así que el resultado
        se apoya en la validación cruzada y no en las pruebas que dependen de ese supuesto."""),
        p("""Los municipios se pueden ver en el plano de las dos funciones discriminantes, en la {f:discriminante}:"""),
        fig("discriminante", "Municipios en el plano de las dos funciones discriminantes. Los círculos marcan los seis mal clasificados."),
        p("""La primera función separa el rezago social de la urbanización, y la segunda, los insumos y el
        calor de la altitud. Los seis mal clasificados (Coahuitlán, Colipa, Coxquihui, Emiliano Zapata, Misantla y Tezonapa)
        están en las fronteras. Cabe mencionar que entre ellos está Tezonapa, el mayor productor del estado, por lo que su
        etiqueta se debe tomar con cuidado."""))


def d_regresion():
    r = lee(F4 / "regresion_salida_clave.csv")
    filas = [[x.etiqueta.replace("Tmax", "T. máxima").replace("Tmin", "T. mínima").replace("máxima máxima", "máxima más alta").replace("mínima mínima", "mínima más baja"),
              sg(x.efecto_pct), ic(x.efecto_ic_inf, x.efecto_ic_sup), pval(x.p), "Sí" if x.signo_estable else "No"] for x in r.itertuples()]
    return sec(
        "Etapa 4: regresión con efectos fijos",
        p("""Seguimos con la pregunta del clima. El modelo explica el logaritmo del rendimiento con seis variables del año, tres de
        ellas de primavera (21 de marzo a 20 de junio), que es cuando el café florece y empieza a formar el grano:"""),
        ec(r"\ln(y_{it}) = \sum_{k=1}^{6} \beta_k x_{kit} + \mu_i + \lambda_t + \varepsilon_{it}"),
        p(r"""Donde $y_{it}$ es el rendimiento del municipio $i$ en el año $t$, $x_{kit}$ son las variables de clima, $\mu_i$ es el
        efecto de cada municipio y $\lambda_t$ el de cada año. Básicamente, lo que nos dice es que cada municipio se compara
        consigo mismo y se descuenta lo que les pasó a todos ese año. En R se escribe así:"""),
        cod("04_regresion.R", """
VC <- DK(2) ~ anio                      # errores de Driscoll-Kraay con 2 rezagos
modelo <- feols(ln_rend ~ ppt_anual + tmax_media_anual + tmin_media_anual +
                  ppt_prim + tmax_max_prim + tmin_min_prim | cvegeo + anio,
                data = M, panel.id = ~cvegeo + anio, vcov = VC)"""),
        p("""Probamos el clima del mismo año contra el del año anterior y ganó el del mismo año, por 20 a 36 puntos de AIC. Los
        efectos quedaron de la siguiente manera:"""),
        tabla("regresion", ["Variable", "Efecto en el rendimiento", "IC 95%", "p", "¿Mismo signo siempre?"], filas,
              "Efecto de +1 °C o de +100 mm de lluvia en el rendimiento (%). n = 2,217.", anchos=[3.2, 1.8, 2, 1, 1.6]),
        p("""El resultado que más importa es el de la temperatura máxima del mes más caluroso de primavera: cada grado más se asocia
        con 8.6% menos rendimiento. La lluvia no es significativa en ninguna de sus dos medidas. El efecto de la temperatura
        mínima anual es enorme y no lo interpretamos por grado, porque una vez que se quitan los efectos de municipio y año esa
        variable se mueve apenas 0.1 °C y un grado completo sería extrapolar unas diez desviaciones estándar."""),
        p("""Como varios supuestos fallan, repetimos el modelo de varias formas. La {f:efecto_tmax} resume qué pasa con el efecto
        del calor:"""),
        fig("efecto_tmax", "Efecto de +1 °C en el mes más caluroso de primavera según la versión del modelo. En naranja, la segunda fuente de temperatura."),
        p("""El signo es negativo en las ocho versiones, pero el tamaño no es estable. Sin los 166 rendimientos atípicos el efecto
        baja a −3.0% y con las temperaturas de ERA5-Land a −3.4%, y en los dos casos el intervalo incluye el cero. También
        depende de cómo se mida el calor. Si en lugar del mes más caluroso se usa la media de la primavera, con TerraClimate el
        efecto se queda en −0.5%, y con ERA5-Land la media o el día más caluroso dan cambios de +0.2 a +8.7%, ninguno
        significativo."""),
        p("""Entonces, lo que encontramos es una asociación negativa con el mes más caluroso de la primavera y no una cifra exacta
        ni una regla para cualquier medida del calor. Además, el clima del año explica solo 2.2% de la variación del rendimiento
        dentro de cada municipio."""),
        p("""También buscamos un umbral de temperatura a partir del cual el daño se acelerara. Probamos cuatro variables mensuales y
        27 indicadores diarios. Si solo hubiéramos visto el AIC habríamos adoptado uno, pero estaba en el borde de la rejilla, no
        era significativo y empeoraba la prueba RESET. Al pedir también esas condiciones ninguno pasó, así que no agregamos
        ninguno. Por último, al cruzar la roya con las tipologías encontramos que en 2013-2017 la tierra baja rindió 16% más que
        la zona alta respecto a lo normal (IC 95% de 4 a 30). La epidemia le pegó más a la zona alta."""))


def d_logistica():
    m = lee(F4 / "logistica_metricas.csv")
    q = m[m.muestra == "prueba (2019+)"].set_index("modelo")
    def f(clave, nombre, que):
        x = q.loc[[i for i in q.index if i.startswith(clave)][0]]
        return [nombre, que, n(x.auc, 2), ic(x.auc_inf, x.auc_sup, 2)]
    filas = [f("L3", "L3, solo dinámica", "Rendimiento del año anterior, nivel reciente y si fue mala la cosecha anterior"),
             f("referencia: persistencia", "Regla simple", "Si el año anterior fue malo, este también"),
             f("L1", "L1, explicativo", "Clima, eventos, roya, dinámica y los ocho factores"),
             f("L2", "L2, con clima", "Clima de primavera, eventos, dinámica y tipología"),
             f("referencia: tasa", "Tasa histórica", "Frecuencia pasada de malas cosechas del municipio")]
    return sec(
        "Etapa 5: regresión logística",
        p("""Definimos una mala cosecha como un rendimiento al menos 15% menor que el promedio de los cinco años previos del mismo
        municipio. Con esa regla, 24.9% de los municipio-año de 2006 a 2025 fueron malos. Entrenamos con 2006-2018 y probamos con
        2019-2025, años que los modelos no vieron. Las referencias de cada municipio se calcularon solo con los años de
        entrenamiento para que no se filtrara información del futuro."""),
        p("""Ajustamos tres modelos y los comparamos con dos reglas que no necesitan modelo. Los resultados en los años de prueba se
        presentan en la {t:logistica}:"""),
        tabla("logistica", ["Modelo", "Qué usa", "AUC", "IC 95%"], filas, "Capacidad de distinguir malas cosechas en 2019-2025. L1 se prueba hasta 2024, porque las declaratorias de desastre llegan a ese año.", anchos=[2, 5, 0.9, 1.6], alineacion="izquierda"),
        p("""El mejor es el más sencillo. L3 no usa clima y llega a 0.87, mientras que el modelo con clima se queda en 0.67, porque
        el clima de primavera mueve la probabilidad de años completos y se equivoca. Con una ventana que crece año con año desde
        2010, L3 da 0.84. Ahora bien, la regla de decir que el año malo se repite ya alcanza 0.80, así que el modelo mejora, pero
        no tanto como parecería si solo se viera el 0.87."""),
        fig("roc_calibracion", "Curvas ROC en los años de prueba y calibración del modelo L3 por deciles."),
        p("""La calibración, a la derecha de la {f:roc_calibracion}, tiene un problema: después de 2019 el modelo anuncia más riesgo
        del que hubo. La prueba solo tiene 32 malas cosechas en 693 casos (4.6%), contra 36.1% en el entrenamiento, que incluye la
        roya. Por eso proponemos usarlo para ordenar a los municipios de mayor a menor riesgo y no para leer la probabilidad
        exacta."""))


def d_escenarios():
    e = lee(F4 / "escenarios_agregados.csv")
    e = e[e.unidad == "Veracruz"].set_index(["escenario", "variante"])
    filas = []
    for esc in dict.fromkeys(e.index.get_level_values(0)):
        a, b = e.loc[(esc, "A")], e.loc[(esc, "B")]
        per = sorted(max(0, -x.cambio_mxn / 1e6) for x in (a, b))
        filas.append([esc.replace("-10 %", "−10%"), *(f"{sg(x.cambio_pct)} ({ic(x.pct_inf, x.pct_sup)})" for x in (a, b)),
                      f"{n(per[0])} a {n(per[1])}" if per[1] >= 1 else "Sin pérdida"])
    return sec(
        "Etapa 6: escenarios y presupuesto",
        p("""Para terminar, convertimos los coeficientes en toneladas y pesos. Los escenarios son sencillos: 1 °C o 2 °C más, 10%
        menos de lluvia y sus combinaciones, aplicados a la producción promedio de 2019-2025 (243,116 toneladas, con un valor de
        1,918.5 millones de pesos de 2025). Usamos dos modelos para no depender de uno solo. El modelo A es el de la etapa 4 y solo
        calienta los extremos de primavera. El modelo B cambia los efectos de año por la roya, el precio y una tendencia, y calienta
        las cuatro temperaturas:"""),
        tabla("escenarios", ["Escenario", "Modelo A: % (IC 95%)", "Modelo B: % (IC 95%)", "Pérdida al año (millones)"], filas,
              "Cambio en la producción de Veracruz por escenario y pérdida anual en millones de pesos de 2025.", anchos=[2.2, 3, 3, 1.9]),
        p("""Con 1 °C más se perdería de 9.9% a 14.4% de la producción. Con menos lluvia no encontramos pérdida. Como el efecto del
        calor dependía de la fuente de temperatura, repetimos los dos modelos completos con ERA5-Land, y las cuatro versiones se
        comparan en la {f:escenarios}:"""),
        fig("escenarios", "Cambio en la producción de Veracruz por escenario, modelo y fuente de temperatura."),
        p("""Las cuatro estimaciones de +1 °C son pérdidas, de 7.5% a 14.4%, pero solo la del modelo A con TerraClimate es
        significativa. Aparte de esa pérdida crónica calculamos la que causan las malas cosechas con el clima actual: la frecuencia
        de años malos por la caída media en esos años por el valor de la producción de cada municipio, que suma 181 millones de
        pesos al año. Las dos pérdidas se reportan separadas y no se suman, porque parte de los años malos ya está en la primera."""),
        p(r"""Con esas cifras evaluamos las medidas. El beneficio es el valor presente del café adicional, menos lo que cuesta
        cosecharlo, y se divide entre el valor presente del costo:"""),
        ec(r"\frac{B}{C} = \frac{\sum_{t=1}^{T} B_t (1+r)^{-t}}{C_0 + \sum_{t=1}^{T} C_t (1+r)^{-t}}"),
        p(r"""Es decir, cuántos pesos regresan por cada peso gastado. Usamos una tasa de descuento $r$ de 10% real, la que recomienda
        mantener el estudio de la Secretaría de Hacienda {c:tsd}, y horizontes $T$ de 5, 10 y 15 años. Cada medida tiene un
        escenario bajo, uno medio y uno alto. El bajo junta el costo más alto con el efecto más chico, y el alto, lo contrario."""))


def desarrollo():
    return sec(
        "Desarrollo",
        p("""El trabajo siguió el orden de los datos: primero los reunimos y verificamos, después revisamos los supuestos y al final
        encadenamos seis etapas, donde cada una usa la salida de la anterior."""),
        subs=[d_datos(), d_limpieza(), d_supuestos(), d_factores(), d_clusters(), d_lda(), d_regresion(), d_logistica(), d_escenarios()])


SECCIONES = [introduccion, objetivo, hipotesis, marco, herramientas, desarrollo, resultados, plan, limitaciones, conclusiones]


def main():
    secciones = [s() for s in SECCIONES]
    referencias = numera(secciones)
    spec = {
        "config": {"estilo_referencias": "IEEE", "secciones_en_pagina_nueva": True, "numerar_secciones": True},
        "portada": {**PORTADA, "subtitulo": "Reporte técnico del proyecto"},
        "secciones": secciones, "referencias": referencias}
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("spec.json:", len(secciones), "secciones,", len(referencias), "referencias")


if __name__ == "__main__":
    main()
