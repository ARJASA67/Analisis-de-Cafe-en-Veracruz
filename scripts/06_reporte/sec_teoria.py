"""Secciones Marco Teórico y Herramientas Utilizadas del reporte técnico."""
from comun_reporte import cod, ec, lista, p, sec, tabla


def m_cafe():
    return sec(
        "El café y su clima",
        p("""El café arábica (*Coffea arabica*) es un arbusto perenne, es decir, se planta una vez y se cosecha durante años. La unidad con la que se
        mide en el campo es el café cereza, el fruto recién cortado, y el rendimiento se define como las toneladas de cereza que se obtienen por
        hectárea cosechada. Se diferencia del café verde, el grano seco que se comercia en el mercado internacional, porque al
        procesarlo pierde la pulpa y el agua. Aquí se supone que de cada kilo de cereza se obtienen 0.235 de verde."""),
        p("""La temperatura media anual óptima para el arábica va de 18 a 21 °C, con 1,200 a 1,800 mm de lluvia al año. Arriba de 23 °C el fruto madura
        demasiado rápido y pierde calidad, y el calor durante la floración puede provocar que las flores aborten, sobre todo si coincide con una
        temporada seca larga {c:damatta}. Por esa razón en este trabajo se presta atención a la temperatura máxima de la primavera."""),
        p("""El otro riesgo es la roya, una enfermedad causada por el hongo *Hemileia vastatrix*, que tira las hojas de la planta y reduce la cosecha. Existen
        variedades tolerantes, aunque no todas producen lo mismo {c:lopez}."""))


def m_factores():
    return sec(
        "Análisis de factores",
        p("""El análisis de factores busca explicar la correlación entre muchas variables observadas con pocas variables no observadas, llamadas factores
        comunes {c:johnson}. El modelo para *p* variables estandarizadas y *m* factores se escribe como:"""),
        ec(r"\mathbf{z} = \mathbf{L}\,\mathbf{f} + \boldsymbol{\varepsilon}"),
        p(r"""Donde $\mathbf{z}$ es el vector de variables, $\mathbf{L}$ la matriz de cargas de tamaño $p \times m$, $\mathbf{f}$ los factores y
        $\boldsymbol{\varepsilon}$ la parte propia de cada variable. Básicamente, lo que nos dice es que si el uso de fertilizantes, de herbicidas y
        de crédito suben y bajan juntos, quizá las tres miden una misma cosa. El análisis de componentes principales (PCA) es un método cercano, que busca las
        combinaciones lineales con mayor varianza sin separar la parte propia de cada variable."""),
        p("""Antes de aplicarlo se revisa si las variables comparten suficiente información. La medida de Kaiser-Meyer-Olkin (KMO) compara las correlaciones
        simples con las parciales {c:kaiser}:"""),
        ec(r"KMO = \frac{\sum_{i \neq j} r_{ij}^2}{\sum_{i \neq j} r_{ij}^2 + \sum_{i \neq j} u_{ij}^2}"),
        p(r"""Donde $r_{ij}$ es la correlación entre las variables $i$ y $j$, y $u_{ij}$ su correlación parcial una vez que se descuentan las demás. Es decir, entre
        más cerca de 1, más se explican las correlaciones por factores comunes. La prueba de esfericidad de Bartlett complementa la
        revisión con la hipótesis nula de que la matriz de correlaciones es la identidad {c:bartlett}."""),
        p("""Para elegir el número de factores, la regla de Kaiser conserva los que tienen un valor propio mayor que 1. El análisis paralelo de Horn los compara con los
        que se obtendrían de datos aleatorios del mismo tamaño {c:horn} y el criterio MAP de Velicer busca el número que minimiza las correlaciones parciales
        que quedan {c:velicer}. Después se rotan los factores para que sean más fáciles de leer. La rotación varimax los mantiene sin correlación y la promax permite
        que se correlacionen. Por último, los puntajes de cada observación se calculan con el método de ten Berge, que conserva las correlaciones entre los factores
        {c:tenberge}."""))


def m_clusters():
    return sec(
        "Clustering y su validación",
        p(r"""El *clustering* agrupa observaciones parecidas sin una etiqueta previa. El método jerárquico de Ward empieza con cada observación en su propio grupo y en cada
        paso une los dos que menos aumentan la variación interna {c:ward}. El de *k*-medias parte de un número fijo $k$ de grupos y busca la partición que minimiza
        {c:hartigan}:"""),
        ec(r"W = \sum_{g=1}^{k} \sum_{i \in C_g} \lVert \mathbf{x}_i - \bar{\mathbf{x}}_g \rVert^2"),
        p(r"""Donde $\mathbf{x}_i$ es el vector de la observación $i$ y $\bar{\mathbf{x}}_g$ el centro del grupo $C_g$. Es decir, que cada municipio quede lo más cerca posible
        del centro de su grupo. Como $W$ siempre baja al aumentar $k$, se necesitan otros índices para elegirlo. Uno de ellos es la silueta {c:rousseeuw}:"""),
        ec(r"s_i = \frac{b_i - a_i}{\max(a_i, b_i)}"),
        p(r"""Donde $a_i$ es la distancia media de $i$ a los de su grupo y $b_i$ la distancia media al grupo vecino más cercano. Un valor cercano a 1 indica que está bien
        ubicado, cerca de 0 que está en la frontera y uno negativo que quizá pertenece a otro grupo. El índice de Calinski-Harabasz compara la variación entre grupos con la
        variación dentro de ellos {c:calinski}."""),
        p(r"""Un grupo también debe ser estable. Para medirlo se remuestrean los datos, se repite el *clustering* y se compara cada grupo original $A$ con el más parecido $B$ de
        la nueva solución mediante el coeficiente de Jaccard {c:hennig}:"""),
        ec(r"J(A, B) = \frac{|A \cap B|}{|A \cup B|}"),
        p("""Básicamente, es la proporción de elementos que los dos grupos tienen en común. Un promedio de 0.75 o más se considera un grupo estable."""))


def m_lda():
    return sec(
        "Análisis discriminante",
        p("""El análisis discriminante lineal (LDA), propuesto por Ronald Fisher, busca las combinaciones de variables que mejor separan grupos ya conocidos {c:fisher}. La
        primera función es el vector que maximiza:"""),
        ec(r"\frac{\mathbf{a}' \mathbf{B}\, \mathbf{a}}{\mathbf{a}' \mathbf{W}\, \mathbf{a}}"),
        p(r"""Donde $\mathbf{B}$ es la matriz de variación entre grupos y $\mathbf{W}$ la de variación dentro de los grupos. Es decir, busca el ángulo desde el cual los grupos se ven más
        separados y cada uno más compacto. El método supone normalidad multivariada y covarianzas iguales {c:johnson}. La normalidad se revisa con las pruebas de Mardia
        {c:mardia} y de Henze-Zirkler {c:henze}, y la igualdad de covarianzas con la prueba M de Box {c:box}. La versión cuadrática (QDA) no pide covarianzas iguales, a cambio de
        estimar muchos más parámetros."""),
        p("""Cuando los supuestos no se cumplen, la exactitud se puede evaluar con validación cruzada. En la variante que deja uno fuera, cada observación se clasifica con un modelo
        que no la incluyó."""))


def m_panel():
    return sec(
        "Regresión con datos de panel",
        p("""Un panel sigue a las mismas unidades durante varios periodos, en este caso 99 municipios durante 23 años. El modelo de efectos fijos agrega un intercepto
        por unidad y otro por periodo, con lo que se elimina todo lo que no cambia en el tiempo, como la altitud o el suelo, y todo lo que les ocurre a todos a la vez
        {c:wooldridge}. La ecuación que usamos se presenta en la etapa 4 del Desarrollo."""),
        p(r"""Cuando la variable dependiente está en logaritmo, un coeficiente $\beta$ se convierte en cambio porcentual de la siguiente manera:"""),
        ec(r"\Delta\% = 100\,(e^{\beta} - 1)"),
        p(r"""Por ejemplo, $\beta = -0.09$ equivale a $100\,(e^{-0.09} - 1) = -8.6\%$. Es decir, cada unidad más de la variable va con 8.6% menos rendimiento."""),
        p("""Los supuestos se revisan con pruebas específicas: la RESET de Ramsey para la forma funcional {c:ramsey}, la de Shapiro-Wilk para la normalidad de los residuos
        {c:shapiro}, la de Breusch-Pagan para la varianza constante {c:breusch}, la de Wooldridge para la autocorrelación {c:wooldridge} y la distancia de Cook para las
        observaciones influyentes {c:cook}. Si la varianza no es constante o los errores están correlacionados, los coeficientes se conservan, pero hay que corregir sus errores
        estándar. Los de Driscoll y Kraay admiten varianza distinta, autocorrelación y correlación entre unidades del mismo año {c:driscoll}. Como
        contraste, la regresión robusta MM le da menos peso a los residuos extremos {c:yohai}."""),
        p(r"""Para comparar modelos se usa el criterio de información de Akaike (AIC), que premia el ajuste y castiga el número de parámetros {c:akaike}. Cuando se hacen varias pruebas a la vez,
        la corrección de Holm ordena los valores p de menor a mayor y compara el primero con $\alpha/m$, el segundo con $\alpha/(m-1)$ y así sucesivamente {c:holm}. Con ocho
        factores, el más pequeño se tiene que comparar con 0.05 / 8 = 0.00625."""))


def m_logistica():
    return sec(
        "Regresión logística y evaluación",
        p("""La regresión logística modela la probabilidad de que ocurra un evento, aquí una mala cosecha {c:hosmerlibro}:"""),
        ec(r"\ln\left(\frac{\pi_i}{1 - \pi_i}\right) = \beta_0 + \beta_1 x_{1i} + \dots + \beta_k x_{ki}"),
        p(r"""Donde $\pi_i$ es la probabilidad del evento y el cociente son los momios. El valor $e^{\beta}$ es la razón de momios. Si es mayor que 1, los momios del evento aumentan
        con la variable, y si es menor que 1, disminuyen."""),
        p("""La capacidad de distinguir se mide con la curva ROC y su área (AUC). El AUC es la probabilidad de que un caso con el evento, tomado al azar, reciba un riesgo mayor que
        un caso sin él {c:hanley}. Con 0.5 el modelo equivale a lanzar una moneda y con 1 los ordena perfectamente. Para comparar dos modelos en los mismos datos se usa
        la prueba de DeLong {c:delong}. La calibración es otra cosa: revisa si de los casos con 30% de riesgo ocurre cerca de 30%, y una de sus
        pruebas es la de Hosmer y Lemeshow {c:hosmer}. Un modelo puede ordenar bien y estar mal calibrado."""))


def marco():
    return sec(
        "Marco Teórico",
        p("""Esta sección resume lo necesario para seguir el análisis. Primero se describe el cultivo y después los métodos, en el orden en que se aplican."""),
        subs=[m_cafe(), m_factores(), m_clusters(), m_lda(), m_panel(), m_logistica()])


def herramientas():
    return sec(
        "Herramientas Utilizadas",
        p("""Repartimos el trabajo entre dos lenguajes. Python se encargó de descargar, limpiar, unir y dibujar, porque maneja con la misma facilidad archivos CSV, mallas de
        clima y mapas. R se encargó de los supuestos y los modelos, porque sus paquetes de diagnóstico son más completos. Todo es gratuito y *open source*, y
        las piezas principales se muestran en la {t:herramientas}:"""),
        tabla("herramientas", ["Herramienta", "Versión", "Para qué la usamos", "Por qué"], [
            ["Python {c:python}", "3.14.10", "Descarga, limpieza, uniones, beneficio/costo y figuras", "Un solo lenguaje para todos los formatos"],
            ["pandas {c:pandas}", "3.1.1", "Tablas del panel municipal", "Une por clave y año sin una base de datos"],
            ["GeoPandas {c:geopandas}", "1.2.0", "Mapas y cruce de municipios con mallas", "Trata un mapa como una tabla de pandas"],
            ["rasterio y xarray", "1.5.2 y 2026.9.0", "Altitud, TerraClimate y ERA5-Land", "Leen GeoTIFF y NetCDF por partes"],
            ["Matplotlib {c:matplotlib}", "3.11.2", "Figuras de este reporte", "Control del tamaño exacto en la página"],
            ["R {c:r}", "4.6.2", "Supuestos y modelos", "Pruebas de diagnóstico ya implementadas"],
            ["psych {c:psych}", "2.6.9", "KMO, Bartlett, análisis paralelo y factores", "Reúne todo el análisis de factores"],
            ["fpc {c:fpc}", "2.2.15", "Estabilidad de los grupos", "Remuestreo con Jaccard por grupo"],
            ["MASS", "7.3.66", "LDA y QDA", "Incluye la validación dejando uno fuera"],
            ["fixest {c:fixest}", "0.14.2", "Regresión con efectos fijos", "Incluye los errores de Driscoll-Kraay"],
            ["robustbase", "0.99.7", "Regresión robusta MM", "Contraste ante los atípicos"],
            ["pROC {c:proc}", "1.19.1", "Curvas ROC, AUC y prueba de DeLong", "Da los intervalos del AUC"],
        ], "Herramientas principales del proyecto.", anchos=[2.1, 1.6, 3.5, 3.2], alineacion="izquierda"),
        p("""También usamos lmtest, sandwich, car y plm para los diagnósticos de la regresión, MVN y biotools para la normalidad multivariada y la prueba M de Box, cluster para la silueta y
        ResourceSelection para la prueba de Hosmer y Lemeshow. Las bibliotecas de Python se instalan con el archivo de requisitos del proyecto y los paquetes de R con una
        línea:"""),
        cod("Instalación", """
pip install -r requirements.txt
Rscript -e 'install.packages(c("psych", "fpc", "fixest", "robustbase", "pROC"))'
""", "bash"),
        p("""El código está en una carpeta por fase y los archivos originales se guardan con su huella SHA-256, para comprobar que nadie los modificó."""))
