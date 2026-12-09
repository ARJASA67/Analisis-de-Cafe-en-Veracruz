"""Láminas de los capítulos 4 y 5: tueste (factores, grupos y discriminante) y extracción (regresión lineal, logística y escenarios)."""
import numpy as np

from piezas_cafe import (APAGADO, CAFE, CARAMELO, CEREZA, CREMA, EJE, ESPRESSO, GRIS, HOJA, LECHE, RAYA, TIPO_COLOR, TIPO_FORMA, TIPO_TEXTO,
                         Grafica, barras, grano, mapa, marca, svg)
from armado_cafe import cifra, de_codigo, lamina, lee_json, leyenda, portadilla, simple, tabla, tecnica
from comun_reporte import F4, RAIZ, ic, lee, n
from laminas_datos import BLOQUES, DIVERGE, criterios, muni, serie

pca = lee_json(F4 / "pca_factores_resumen.json")
disc = lee(F4 / "discriminante_puntajes.csv")
ld = lee_json(F4 / "discriminante_resumen.json")
perfiles = lee(F4 / "clustering_perfiles.csv")
clave = lee(F4 / "regresion_salida_clave.csv").set_index("variable")
metricas = lee(F4 / "logistica_metricas.csv").set_index(["modelo", "muestra"])
pred = lee(F4 / "logistica_predicciones.csv")
esc = lee_json(F4 / "escenarios_era5_resumen.json")["veracruz"]
PRUEBA = "prueba (2019+)"
L1, L2, L3 = "L1 explicativo", "L2 alerta temprana", "L3 alerta solo dinámica"
NOMBRE_TIPO = {int(k): v for k, v in ld["nombres"].items()}


def signo(v, d=1):
    return f"{v:+.{d}f}".replace("-", "−")


def icono_tipo(t, lado=44):
    return svg(lado, lado, f'<path d="{marca(lado / 2, lado / 2, lado * .38, TIPO_FORMA[t])}" fill="{TIPO_COLOR[t]}"/>', NOMBRE_TIPO[t])


def bigotes(g, x0, x1, y, color, grosor=5):
    """Intervalo horizontal con topes; x en datos, y en pixeles."""
    a, b = g.x(x0), g.x(x1)
    g.d += f'<path d="M{a:.0f},{y:.0f}H{b:.0f}M{a:.0f},{y - 11:.0f}v22M{b:.0f},{y - 11:.0f}v22" fill="none" stroke="{color}" stroke-width="{grosor}" stroke-linecap="round"/>'


# ------------------------------------------------------------------ 4. tueste
def reduccion():
    g = Grafica(1120, 620)
    for i, (b, et) in enumerate(BLOQUES):
        y, nv, k = 105 + i * 205, int(criterios.variables[b]), int(criterios.k_elegido[b])
        g.texto(0, y - 22, et.replace("El clima y", "El clima<br>y"), "et fuerte", "left", 250).texto(0, y + (38 if "clima" in b else 20), f"{nv} variables", "ej", "left", 250)
        g.d += "".join(grano(310 + (j % 8) * 56, y - 28 + (j // 8) * 56, 23, -28, (3, 1, 4)[i]) for j in range(nv))
        g.d += f'<path d="M770,{y}h52m-16,-14l16,14l-16,14" fill="none" stroke="{CARAMELO}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        for j in range(k):
            x = 862 + j * 88
            g.d += f'<path d="M{x},{y - 22}h56v18a28,26 0 0 1 -56,0z" fill="{CAFE}"/><path d="M{x + 56},{y - 16}c20,-5 20,22 -4,22" fill="none" stroke="{CAFE}" stroke-width="6"/>'
        g.texto(862, y + 52, f"{k} factores", "ej", "left", 200)
    v = [100 * pca[b]["var_explicada_fa"] for b, _ in BLOQUES]
    tecnica("reduccion", f"{criterios.variables.sum()} variables se resumen en {criterios.k_elegido.sum()} factores", "Componentes principales y análisis de factores, por bloques · R, paquete psych", g.html("Tres bloques de 16, 11 y 14 variables se resumen en 3, 2 y 3 factores"),
            f"Cada grano es una variable y cada taza, un factor. Si varias variables suben y bajan juntas, una sola medida puede contar lo que comparten. Los factores explican {v[0]:.0f}%, {v[1]:.0f}% y {v[2]:.0f}% de cada bloque.",
            4, "04_modelos/01_pca_factores.R")


def sedimentacion():
    d, c = lee(F4 / "pca_factores_autovalores.csv").query("bloque == 'estructural' and orden <= 10"), criterios.loc["estructural"]
    k = int(c.k_elegido)
    g = Grafica(1120, 620, (.7, 10.3), (0, 6.2), izq=60, der=30, arr=20, aba=90)
    g.reja_y(range(0, 7, 2), base=0).reja_x(range(1, 11), linea=False).rect(g.x(.7), g.arr, g.x(k + .5), g.h - g.aba, "#DCE7D3", 0, 'fill-opacity=".7"')
    g.linea(d.orden, d.paralelo_pc_p95, EJE, 4, "10 9").linea(d.orden, d.autovalor, CAFE, 6)
    g.puntos(d.orden[d.orden > k], d.autovalor[d.orden > k], APAGADO, 12, borde=CAFE).puntos(d.orden[d.orden <= k], d.autovalor[d.orden <= k], HOJA, 15)
    g.texto(g.x(1) + 34, g.y(d.autovalor.iloc[0]), "Datos reales", "et fuerte").texto(g.x(5.6), g.y(1.75), "Datos al azar (percentil 95)", "et", color=GRIS).texto((g.izq + g.w - g.der) / 2, 594, "Factor", "ej", "center")
    votos = "".join(f'<div class="renglon" style="gap:20px"><p style="width:400px;font-size:28px">{a}</p><p style="width:50px;font-size:32px"><b>{int(c[q])}</b></p></div>'
                    for a, q in (("Kaiser", "kaiser"), ("Paralelo de componentes", "paralelo_componentes"), ("Paralelo de factores", "paralelo_factores"), ("MAP de Velicer", "map_velicer")))
    tecnica("sedimentacion", "Cuatro criterios votan cuántos factores quedan", "Análisis paralelo de Horn con 1,000 matrices al azar, Kaiser y MAP · R, paquete psych", g.html("Valores propios del bloque de productores contra los de datos al azar; tres los superan"),
            "Un factor se queda si explica más que uno sacado de datos inventados al azar. Tres lo logran, y gana la mayoría.", 4, "04_modelos/01_pca_factores.R",
            f'<div><p class="tit">Voto de cada criterio</p>{votos}</div>', rotulo="Valor propio de cada factor, bloque de los productores")


def cod_votos():
    de_codigo("codigo-votos", "La votación, en código", "Cuatro criterios y la moda como regla de decisión · R, paquete psych", "04_modelos/01_pca_factores.R", '''
pa <- withCallingHandlers(
  fa.parallel(Z, fm = "minres", fa = "both", n.iter = N_ITER,
              quant = 0.95, plot = FALSE,
…
criterios <- c(kaiser = sum(ev > 1),
               paralelo_componentes = pa$ncomp,
               paralelo_factores = pa$nfact,
               map_velicer = which.min(map$map))
votos <- table(criterios)
moda <- as.integer(names(votos)[votos == max(votos)])
k_regla <- if (length(moda) == 1) moda else pa$ncomp
''', "Cada criterio propone un número de factores y el programa toma el más votado. Si hay empate, decide el análisis paralelo. La misma regla se usa en los tres bloques.", 4, "grande")


def cargas():
    et = lee(RAIZ / "scripts/04_modelos/etiquetas_variables.csv").set_index("variable").etiqueta
    d = lee(F4 / "pca_factores_cargas.csv").query("bloque == 'estructural' and metodo == 'promax'").pivot(index="variable", columns="factor", values="carga")
    d = d.assign(f=d.abs().values.argmax(1), m=-d.abs().max(axis=1)).sort_values(["f", "m"])[["F1", "F2", "F3"]]
    izq, an, al, arr = 440, 220, 36, 76
    g = Grafica(1120, arr + al * len(d))
    for j, t in enumerate(("Tecnificación<br>y asistencia", "Insumos<br>y crédito", "Manejo<br>y mercado")):
        g.texto(izq + (j + .5) * an, 34, t, "ej fuerte", "center", an)
    for i, (v, fila) in enumerate(d.iterrows()):
        y = arr + i * al
        g.texto(izq - 20, y + al / 2, et[v].replace(" (%)", "").replace(" (ha)", "").replace("Superficie de café por unidad", "Hectáreas por productor"), "ej", "right", 420, ESPRESSO)
        for j, x in enumerate(fila):
            q = int(np.digitize(x, (-.7, -.4, -.15, .15, .4, .7)))
            g.rect(izq + j * an, y, izq + (j + 1) * an - 4, y + al - 3, DIVERGE[q], 2)
            if abs(x) >= .4:
                g.texto(izq + (j + .5) * an, y + al / 2 - 1, f"{x:.2f}".replace("-", "−"), "ej fuerte", "center", 120, LECHE if abs(x) >= .7 else ESPRESSO)
    f = [pca[b]["phi_max_promax"] for b, _ in BLOQUES]
    tecnica("cargas", "Girar los factores para poder leerlos", f"Rotación promax si los factores se relacionan (|φ| de 0.32 o más) y varimax si no · φ máximo de {f[0]:.2f}, {f[1]:.2f} y {f[2]:.2f}", g.html("Cargas de 16 variables de los productores en tres factores"),
            "El color dice cuánto pesa cada variable en el factor; aquí se escriben los pesos de 0.40 o más. La rotación busca que cada variable pese sobre todo en un factor. Así se le puede poner nombre.", 4, "04_modelos/01_pca_factores.R")


def factores():
    nombres = lee(F4 / "pca_factores_nombres.csv").set_index("columna").nombre
    dice = {"est_F1": "Asistencia técnica, fungicida y control biológico", "est_F2": "Herbicida, crédito y fertilizante", "est_F3": "Podas, semilla mejorada y quejas por intermediarios y costos",
            "soc_F1": "Lengua indígena y viviendas con piso de tierra", "soc_F2": "Años de escuela, internet y menos población rural",
            "cli_F1": "Lluvia de febrero a mayo y humedad del suelo", "cli_F2": "Cafetales altos y tardes frescas", "cli_F3": "Temperatura que cambia mucho de un año a otro"}
    assert set(dice) == set(nombres.index)
    cols = "".join(f'<div class="bloque" style="align-self:flex-start"><h3>{et}</h3>' + "".join(f'<div class="factor"><p class="nom">{nombres[k]}</p><p class="por">{dice[k]}</p></div>' for k in dice if k[:3] == b[:3]) + "</div>" for b, et in BLOQUES)
    lamina("factores", f'<h2>Los ocho factores y su nombre</h2>\n<p class="tec">El nombre sale de las variables que más pesan en cada factor · R, paquete psych</p>\n<div class="factores" style="margin-top:60px">{cols}</div>', 4, "04_modelos/01_pca_factores.R")


def cuantos_grupos():
    d = lee(F4 / "clustering_indices.csv").pivot(index="k", columns="metodo", values="jaccard_min")
    g = Grafica(1120, 620, (1.7, 8.3), (.2, 1), izq=80, der=150, arr=20, aba=90)
    g.reja_y((.25, .5, .75, 1), "{:.2f}").reja_x(range(2, 9), linea=False).horizontal(.75, CEREZA)
    g.linea(d.index, d.ward, APAGADO, 4).puntos(d.index, d.ward, APAGADO, 8, "cuadro")
    g.linea(d.index, d.kmedias, CAFE, 6).puntos(d.index, d.kmedias, CAFE, 11).puntos([3], [d.kmedias[3]], HOJA, 17)
    g.texto(g.x(8) + 22, g.y(d.kmedias[8]) + 4, "k-medias", "et fuerte").texto(g.x(8) + 22, g.y(d.ward[8]), "Ward", "et")
    g.texto(g.x(3), g.y(d.kmedias[3]) - 42, f"k = 3: {d.kmedias[3]:.2f}", "et fuerte", "center", color=TIPO_TEXTO[1])
    g.texto(g.x(8) + 20, g.y(.75) - 22, "mínimo de 0.75", "ej", "right", color=CEREZA).texto((g.izq + g.w - g.der) / 2, 594, "Número de grupos (k)", "ej", "center")
    assert (d.kmedias >= .75).sum() == 1
    tecnica("cuantos-grupos", "Tres grupos son los que se repiten", "k-medias y Ward con 500 remuestras por k · R, paquete fpc", g.html("Jaccard mínimo de k-medias y Ward con 2 a 8 grupos"),
            "Si al cambiar un poco los datos aparecen los mismos grupos, se puede confiar en ellos. Se probó 500 veces con cada número de grupos. En k-medias, solo tres pasan la prueba.",
            4, "04_modelos/02_clustering.R", rotulo="Parecido de los grupos al repetir el análisis (Jaccard del grupo más débil)")


def tipologias():
    tip = disc.set_index("cvegeo").tipologia
    p = perfiles.set_index(["variable", "tipologia"]).media
    w, trazos, _ = mapa(700, lambda c: TIPO_COLOR[tip[c]] if c in tip.index else None, "#EADFCD", LECHE)
    extra = {1: "La más fresca y la que mejor rinde", 2: f"{p['ca22_pct_fertilizantes', 2]:.0f}% usa fertilizante, más que en las otras dos", 3: f"En promedio, {p['iter_pct_hli', 3]:.0f}% habla una lengua indígena"}
    filas = "".join(f'<div class="tipo">{icono_tipo(t, 56)}<div class="que"><h3 style="color:{TIPO_TEXTO[t]}">{NOMBRE_TIPO[t]}</h3><p class="texto"><b>{(tip == t).sum()} municipios</b> a {n(p["geo_alt_cafe_media_m", t])} m de altitud media. '
                    f'{extra[t]}. Rinde <b>{p["rend_periodo_t_ha", t]:.2f} t/ha</b>.</p></div></div>' for t in (1, 2, 3))
    lamina("tipologias", f"""<h2>Veracruz tiene tres zonas cafetaleras</h2>
<p class="tec">k-medias con k = 3 sobre los ocho factores · el rendimiento no se usó para formar los grupos · R, paquete fpc</p>
<div class="cuerpo">{svg(w, 700, trazos, "Mapa de Veracruz con los municipios de cada zona cafetalera")}<div class="tipos">{filas}</div></div>""", 4, "04_modelos/02_clustering.R")


def nombres_zonas():
    p = perfiles.set_index(["variable", "tipologia"]).media
    alt, fer, asi, hli, pod = ({t: p[v, t] for t in (1, 2, 3)} for v in ("geo_alt_cafe_media_m", "ca22_pct_fertilizantes", "ca22_pct_asistencia_tecnica", "iter_pct_hli", "ca22_pct_podas"))
    assert max(alt, key=alt.get) == 1 and alt[2] < alt[1] / 2 and max(fer, key=fer.get) == max(asi, key=asi.get) == 2 and min(pod, key=pod.get) == min(fer, key=fer.get) == 3
    tabla("nombres-zonas", "Por qué se llaman así las tres zonas", "El algoritmo solo numera los grupos; el nombre sale de lo que más distingue a cada uno", (("Zona", 24), ("La primera parte del nombre", 38), ("La segunda", 38)), [
        (NOMBRE_TIPO[1], f"<b>Alta:</b> sus cafetales están a unos 1,100 metros ({n(alt[1])} en promedio)", "<b>Central:</b> casi todos sus municipios están en las montañas del centro del estado"),
        (NOMBRE_TIPO[2], f"<b>Baja:</b> está a {n(alt[2])} metros, menos de la mitad, y es la más cálida", f"<b>Tecnificada:</b> es donde más se usa fertilizante ({fer[2]:.0f}%) y asistencia técnica ({asi[2]:.0f}%)"),
        (NOMBRE_TIPO[3], f"<b>Sierra indígena:</b> en promedio, {hli[3]:.0f}% de la población habla una lengua indígena", f"<b>De bajo manejo:</b> es donde menos se poda ({pod[3]:.0f}%) y se fertiliza ({fer[3]:.0f}%)")], 4, "04_modelos/02_clustering.R",
          "El manejo son las labores del campo, como podar y fertilizar. Sus porcentajes son de las unidades agrícolas que usan alguna tecnología, según el censo de 2022.")


def perfil():
    d = perfiles[perfiles.tipo == "factor (z)"].pivot(index="variable", columns="tipologia", values="media")
    nombres = perfiles.drop_duplicates("variable").set_index("variable").nombre
    orden = [f"{b[:3]}_F{i}" for b, _ in BLOQUES for i in range(1, 4) if f"{b[:3]}_F{i}" in d.index]
    g = Grafica(1120, 600, (-1.5, 1.7), (0, 8), izq=430, der=30, arr=6, aba=50)
    g.reja_x((-1, 1), "{:+d}").reja_x((0,), base=0)
    for i, v in enumerate(orden):
        y = 7.5 - i
        g.linea([d.loc[v].min(), d.loc[v].max()], [y, y], RAYA, 8).texto(g.izq - 14, g.y(y), nombres[v].replace("Manejo del cafetal y presión", "Manejo del cafetal<br>y presión"), "ej", "right", 420, ESPRESSO)
        for t in (1, 2, 3):
            g.puntos([d.loc[v, t]], [y], TIPO_COLOR[t], 14, TIPO_FORMA[t])
    ley = leyenda(*((icono_tipo(t, 34), NOMBRE_TIPO[t]) for t in (1, 2, 3)))
    sil = lee(F4 / "clustering_indices.csv").query("k == 3 and metodo == 'kmedias'").silueta.iloc[0]
    tecnica("perfil", "Qué distingue a cada zona", f"Media de cada factor por zona, en desviaciones estándar · silueta media de {sil:.2f} · R, paquete cluster", f"<div style=\"width:1120px\">{ley}{g.html('Media de los ocho factores en cada zona')}</div>",
            "El cero es el municipio promedio. La tierra baja sobresale en asistencia e insumos; la sierra, en población indígena y en poco manejo. Las zonas se tocan en sus orillas: son cambios graduales, no fronteras.", 4, "04_modelos/02_clustering.R")


def discriminante():
    g = Grafica(1120, 620, (-6.6, 4.2), (-5, 3.8), izq=30, der=20, arr=10, aba=60)
    g.d += f'<path d="M30,10V560H1100" fill="none" stroke="{EJE}" stroke-width="2"/>'
    for t in (1, 2, 3):
        q = disc[disc.tipologia == t]
        g.puntos(q.A_LD1, q.A_LD2, TIPO_COLOR[t], 12, TIPO_FORMA[t], .85)
    g.texto(g.x(4.1), g.y(3.55), NOMBRE_TIPO[1], "et fuerte", "right", color=TIPO_TEXTO[1]).texto(g.x(.4), g.y(-4.1), NOMBRE_TIPO[2], "et fuerte", "right", color=TIPO_TEXTO[2])
    g.texto(g.x(-6.4), g.y(2.5), NOMBRE_TIPO[3], "et fuerte", "left", 500, TIPO_TEXTO[3]).texto(565, 590, f"Primera función: {100 * ld['A_factores']['proporcion_traza'][0]:.0f}% de la separación", "ej", "center", 600)
    tecnica("discriminante", "Vistas desde el mejor ángulo, las zonas se separan", f"Análisis discriminante lineal sobre los ocho factores, λ de Wilks = {ld['A_factores']['wilks']['lambda']:.3f} · R, paquete MASS", g.html("Los 99 municipios en las dos funciones discriminantes, con las tres zonas separadas"),
            "El discriminante busca el ángulo desde el que los grupos se ven más lejos uno del otro. Cada punto es un municipio. La λ de Wilks va de 0 a 1, y cerca de 0 los grupos casi no se enciman.",
            4, "04_modelos/03_discriminante.R", rotulo=f"Segunda función: {100 * ld['A_factores']['proporcion_traza'][1]:.0f}% de la separación")


def confusion():
    c = lee(F4 / "discriminante_confusion.csv").query("modelo == 'A factores, LDA LOO'").set_index(["observada", "predicha"]).Freq
    izq, arr, an, al, m = 360, 110, 240, 160, ld["A_factores"]["lda_loo"]
    corto = {1: "Zona alta<br>central", 2: "Tierra baja<br>tecnificada", 3: "Sierra<br>indígena"}
    g = Grafica(1120, arr + 3 * al)
    for a in (1, 2, 3):
        g.texto(izq + (a - .5) * an, 62, corto[a], "et fuerte", "center", an, TIPO_TEXTO[a]).texto(izq - 26, arr + (a - .5) * al, corto[a], "et fuerte", "right", 300, TIPO_TEXTO[a])
        for b in (1, 2, 3):
            v = c[a, b]
            g.rect(izq + (b - 1) * an, arr + (a - 1) * al, izq + b * an - 8, arr + a * al - 8, TIPO_COLOR[a] if a == b else CREMA, 8)
            g.texto(izq + (b - .5) * an - 4, arr + (a - .5) * al - 4, str(v), "gran" if a == b else "et fuerte", "center", 200, LECHE if a == b else ESPRESSO if v else EJE)
    bien = int((disc.tipologia == disc.A_lda_loo).sum())
    tecnica("confusion", f"La regla acierta en {bien} de {len(disc)} municipios", f"Validación cruzada dejando uno fuera, κ = {m['kappa']:.2f} · R, paquete MASS", g.html("Matriz de confusión: 49, 24 y 20 aciertos y seis errores"),
            f"Se saca un municipio, se arma la regla con los demás y se le pide adivinar su zona. Mandar a todos a la zona más grande acertaría {100 * ld['azar']['maximo']:.1f}%.", 4, "04_modelos/03_discriminante.R",
            cifra(f"{100 * m['exactitud']:.1f}%", "de aciertos", "buena"), rotulo="Zona real (renglones) contra zona que dice la regla (columnas)")


def lda_qda():
    a, b = ld["A_factores"], ld["B_originales"]
    filas = [("Discriminante lineal,<br>8 factores", a["lda_loo"]["exactitud"], HOJA), ("Discriminante lineal,<br>variables originales", b["lda_loo_anidada"]["exactitud"], HOJA),
             ("Discriminante cuadrático,<br>8 factores", a["qda_loo"]["exactitud"], APAGADO), ("Todos a la zona<br>más grande", ld["azar"]["maximo"], APAGADO)]
    tecnica("lda-qda", "La regla más sencilla clasifica mejor", "Discriminante lineal contra cuadrático, dejando uno fuera; con las originales, validación anidada · R, MASS",
            barras([(e, 100 * v, f"{100 * v:.1f}%", c) for e, v, c in filas], 1120, 140, 400, 6, "Aciertos: 93.9, 93.9, 87.9 y 49.5 por ciento", 66),
            f"La regla cuadrática es más flexible, pero necesita estimar mucho más con solo {ld['n']} municipios, y falla más. Con {len(b['seleccionadas'])} variables originales en lugar de factores se acierta lo mismo.", 4, "04_modelos/03_discriminante.R", rotulo="Municipios bien clasificados")


def cod_anidada():
    de_codigo("codigo-anidada", "Elegir variables también se valida", "Validación cruzada anidada, con selección por Wilks dentro de cada vuelta · R, paquete MASS", "04_modelos/03_discriminante.R", '''
# validación cruzada anidada (dejando uno fuera,
# con selección dentro de cada pliegue)
pred_n <- factor(rep(NA, n), levels = levels(g));
…
for (i in seq_len(n)) {
  si <- seleccion_wilks(XB[-i, ], g[-i])$sel
  veces[si] <- veces[si] + 1
  pred_n[i] <- predict(
    lda(XB[-i, si, drop = FALSE], g[-i]),
    XB[i, si, drop = FALSE])$class
}
mB_anid <- metricas(g, pred_n)
''', f"Si las variables se eligen viendo todos los datos, el examen trae las respuestas. Aquí se eligen de nuevo en cada vuelta, sin ver al municipio que se va a clasificar. Así el acierto baja de {100 * ld['B_originales']['lda_loo_seleccion_con_todos']:.1f}% a {100 * ld['B_originales']['lda_loo_anidada']['exactitud']:.1f}%, que es el dato que se reporta.", 4, "grande")


# ------------------------------------------------------------------ 5. extracción
def ecuacion():
    s = lee(F4 / "regresion_sensibilidad.csv")
    nobs = int(s[s.modelo.str.contains("principal")].n.iloc[0])
    ter = [("ln(rend)", "Logaritmo del rendimiento: los efectos se leen en porcentaje", ESPRESSO), ("β · clima", "Seis variables de lluvia y temperatura, del año y de la primavera", CEREZA),
           ("municipio", "Quita lo que no cambia con el tiempo, como el suelo o la altitud", HOJA), ("año", "Quita lo que le pasa a todos a la vez, como la roya o el precio", HOJA), ("error", "Lo que el modelo no explica", GRIS)]
    cuerpo = "".join((f'<p class="signo">{"=" if i == 1 else "+"}</p>' if i else "") + f'<div class="termino"><p class="sim" style="color:{c}">{a}</p><p class="por">{b}</p></div>' for i, (a, b, c) in enumerate(ter))
    tecnica("ecuacion", "Comparar a cada municipio consigo mismo", f"Regresión lineal con efectos fijos de municipio y año, n = {n(nobs)} · R, paquete fixest", f'<div class="ecuacion">{cuerpo}</div>',
            "Un municipio alto rinde distinto que uno bajo por muchas razones. Por eso no se comparan entre sí. El modelo pregunta si un municipio rinde menos en los años en que le tocó más calor que de costumbre.",
            5, "04_modelos/04_regresion.R", abajo=True)


def cod_fe():
    de_codigo("codigo-regresion", "Una función para todas las regresiones", "Efectos fijos con errores de Driscoll-Kraay · R, paquete fixest", "04_modelos/04_regresion.R", '''
X <- c("ppt_anual", "tmax_media_anual", "tmin_media_anual",
       "ppt_prim", "tmax_max_prim", "tmin_min_prim")
…
VC <- DK(2) ~ anio
…
fe <- function(rhs, y = "ln_rend", d = M, vc = VC, ...) {
  feols(as.formula(paste(y, "~",
                         paste(rhs, collapse = " + "),
                         "| cvegeo + anio")),
        data = d, panel.id = ~cvegeo + anio,
        vcov = vc, ...)
}
''', "Después de la barra van los efectos de municipio y año. El error se calcula con Driscoll-Kraay porque los vecinos comparten el clima y un año malo arrastra al siguiente. Con el error común, el efecto del calor parecería más seguro de lo que es.", 5, "grande")


def coeficientes():
    sd = lee(F4 / "regresion_variacion_clima.csv").set_index("variable").sd_dentro_mun_anio
    et = {"tmax_max_prim": "Máxima del mes más<br>caluroso de primavera", "tmin_media_anual": "Mínima media del año", "tmin_min_prim": "Mínima del mes más<br>frío de primavera", "ppt_prim": "Lluvia de primavera",
          "ppt_anual": "Lluvia del año", "tmax_media_anual": "Máxima media del año"}
    g = Grafica(1120, 600, (-7, 9), (0, 6), izq=340, der=20, arr=6, aba=50)
    g.reja_x((-6, -3, 3, 6, 9), "{:+d}%").reja_x((0,), "{}%", base=0)
    claros = []
    for i, (v, e) in enumerate(et.items()):
        a, b, c = (100 * (np.exp((clave.coef[v] + z * clave.ee[v]) * sd[v]) - 1) for z in (-1.96, 0, 1.96))
        firme = a > 0 or c < 0
        claros.append(firme)
        col = (CEREZA if b < 0 else HOJA) if firme else EJE
        bigotes(g, a, c, g.y(5.5 - i), col)
        g.puntos([b], [5.5 - i], col, 14).texto(g.izq - 16, g.y(5.5 - i), e, "et" + (" fuerte" if firme else ""), "right", 330)
    assert claros == [True, True, False, False, False, False]
    k = clave.loc["tmax_max_prim"]
    tecnica("coeficientes", "El calor de la primavera va con menos café", f"Coeficientes con IC 95% de Driscoll-Kraay; por grado, IC de {signo(k.efecto_ic_inf)}% a {signo(k.efecto_ic_sup)}%, p = {k.p:.3f} · R, fixest",
            g.html("Efecto de seis variables de clima; solo dos se distinguen de cero"),
            "Si la raya cruza el cero, no se sabe si hay efecto. Solo dos son claros: el calor de primavera va con menos rendimiento, y las noches menos frías, con más.", 5, "04_modelos/04_regresion.R",
            cifra(f"{signo(k.efecto_pct)}%", "por cada grado más en el mes más caluroso de la primavera", "media mala"), rotulo="Cambio del rendimiento con una variación típica de cada variable")


def sensibilidad():
    s = lee(F4 / "regresion_sensibilidad.csv").query("variable == 'tmax_max_prim'").set_index("modelo")
    e5 = lee(F4 / "g15_diario_replica_tmax.csv").set_index("version").loc["Todas las temperaturas de ERA5-Land, mes más caluroso (mismo modelo)"]
    filas = [("Modelo principal", "Driscoll-Kraay (2) [principal]"), ("Errores por municipio", "agrupado por municipio"), ("En toneladas, sin logaritmo", "nivel (t/ha, F1)"), ("Con datos imputados", "con imputados (D1)"),
             ("Regresión robusta MM", "robusta MM (D3)"), ("Sin influyentes", "sin influyentes (Cook > 4/n)"), ("Sin atípicos", "sin atípicos (D3)")]
    d = [(a, *s.loc[b, ["efecto_pct", "efecto_ic_inf", "efecto_ic_sup"]]) for a, b in filas] + [("Temperatura de ERA5-Land", e5.efecto_pct_1c, e5.ic_inf, e5.ic_sup)]
    g = Grafica(1120, 620, (-15, 5), (0, len(d)), izq=410, der=110, arr=6, aba=50)
    g.reja_x((-15, -10, -5, 5), "{:+d}%").reja_x((0,), "{}%", base=0)
    firmes = 0
    for i, (et, b, a, c) in enumerate(d):
        y, firme = len(d) - .5 - i, c < 0
        firmes += firme
        bigotes(g, a, c, g.y(y), CEREZA if firme else EJE)
        g.puntos([b], [y], CEREZA if firme else EJE, 13).texto(g.izq - 18, g.y(y), et, "et" + (" fuerte" if i == 0 else ""), "right", 390).texto(g.w, g.y(y), f"{signo(b)}%", "et fuerte", "right", 110)
    assert firmes == 6 and all(x[1] < 0 for x in d)
    tecnica("sensibilidad", "Ocho formas de medirlo, siempre con el mismo signo", "Análisis de sensibilidad del efecto por grado, IC 95% · R, paquetes fixest y robustbase", g.html("Efecto por grado en ocho versiones del modelo, todas negativas"),
            "Se repitió el cálculo con otros errores, sin casos raros y con otra fuente de temperatura. El signo no cambia. El tamaño sí, y en las dos versiones en gris podría ser cero. Por eso el costo del calor se da como rango.",
            5, "04_modelos/04_regresion.R", rotulo="Cambio del rendimiento por grado más en el mes más caluroso de primavera")


def optimo():
    o = lee(F4 / "optimos_corte.csv").set_index("variable").loc["tmax_media_anual"]
    g = Grafica(1120, 620, (18, 31), (0, np.ceil(muni.rend_t_ha_2003_2025.max())), izq=50, der=30, arr=40, aba=90)
    g.rect(g.x(o.ic_inf), g.arr, g.x(o.ic_sup), g.h - g.aba, "#DCE7D3", 0).reja_y(range(int(g.yl[1]) + 1), base=0).reja_x(range(18, 32, 3), "{} °C", linea=False)
    x = np.linspace(muni.tmax_media_anual.min(), muni.tmax_media_anual.max(), 60)
    g.puntos(muni.tmax_media_anual, muni.rend_t_ha_2003_2025, CARAMELO, 10, opacidad=.75).linea(x, o.rend_en_optimo * np.exp(o.b2 * (x - o.optimo) ** 2), ESPRESSO, 6).vertical(o.optimo, HOJA)
    g.texto(g.x(o.optimo), 18, f"{o.optimo:.1f} °C", "et fuerte", "center", 160, TIPO_TEXTO[1]).texto((g.izq + g.w - g.der) / 2, 594, "Temperatura máxima media del año", "ej", "center", 500)
    arriba = muni.tmax_media_anual > o.optimo
    pct = 100 * muni.prod_t_2019_2025[arriba].sum() / muni.prod_t_2019_2025.sum()
    tecnica("optimo", f"El café rinde mejor cerca de {o.optimo:.1f} °C", f"Regresión cuadrática entre municipios, IC 95% de {ic(o.ic_inf, o.ic_sup)} °C con 2,000 remuestras · R", g.html("Rendimiento de cada municipio contra su temperatura máxima media, con una curva que llega a su punto más alto en 22.7 grados"),
            f"Cada punto es un municipio. La curva sube, llega a su mejor punto y baja. {arriba.sum()} de los {len(muni)} municipios ya están del lado caliente. La franja verde es el margen de error del óptimo.", 5, "04_modelos/08_optimos.R",
            cifra(f"{pct:.0f}%", "de la producción sale de municipios más cálidos que el óptimo", "media mala"), rotulo="Rendimiento medio de 2003 a 2025, toneladas por hectárea")


def mala_cosecha():
    s = serie.pct_mun_mala_cosecha.dropna()
    g = Grafica(1120, 600, (s.index[0] - .5, s.index[-1] + .5), (0, 90), izq=80, der=10, arr=30, aba=50)
    g.reja_y((0, 25, 50, 75), "{}%", base=0)
    for a, v in s.items():
        g.rect(g.x(a - .36), g.y(v), g.x(a + .36), g.y(0), CEREZA if 2015 <= a <= 2018 else APAGADO)
    for a in (2006, 2011, 2016, 2020, 2025):
        g.texto(g.x(a), g.h - 22, str(a), "ej", "center", 80)
    for a in (2006, 2016, 2020):
        g.texto(g.x(a), g.y(s[a]) - 24, f"{s[a]:.0f}%", "et fuerte", "center", 90)
    tecnica("mala-cosecha", f"En 2016 le fue mal a {s[2016]:.0f} de cada 100 municipios", "Variable de respuesta: 15% o más abajo del promedio de los cinco años previos del municipio · R", g.html("Porcentaje de municipios con mala cosecha de 2006 a 2025, con máximo en 2016"),
            "Una mala cosecha es rendir bastante menos que lo que el propio municipio venía dando. En rojo están los años de la crisis de la roya. Esto es lo que se quiere anticipar.", 5, "04_modelos/05_logistica.R", rotulo="Municipios con mala cosecha cada año")


def tiempo():
    d = pred[pred.modelo == L3]
    tr, te = (sorted(d[d.muestra == m].anio.unique()) for m in ("entrenamiento", "prueba"))
    v = sorted(pred[pred.modelo == "L3 ventana creciente"].anio.unique())
    g = Grafica(1120, 640, (tr[0] - .5, te[-1] + .5), izq=0, der=0)
    g.texto(0, 18, "Un solo corte", "et fuerte").texto(0, 178, "Ventana creciente: un año a la vez", "et fuerte", "left", 600)
    for a in tr + te:
        g.rect(g.x(a - .5) + 2, 44, g.x(a + .5) - 2, 104, CAFE if a in tr else HOJA, 5)
        if a in (tr[0], tr[-1], te[0], te[-1]):
            g.texto(g.x(a), 126, str(a), "ej", "center", 70)
    capas = {CAFE: "", HOJA: ""}
    for i, a in enumerate(v):
        for b in range(tr[0], a + 1):
            capas[HOJA if b == a else CAFE] += f"M{g.x(b - .5) + 2:.0f},{206 + i * 25}h{g.x(1) - g.x(0) - 4:.0f}v20h-{g.x(1) - g.x(0) - 4:.0f}z"
    g.d += "".join(f'<path d="{p}" fill="{c}"/>' for c, p in capas.items())
    for a in (tr[0], v[0], te[-1]):
        g.texto(g.x(a), 206 + 25 * len(v) + 16, str(a), "ej", "center", 70)
    ley = leyenda(*((svg(32, 28, f'<rect x="0" y="0" width="32" height="28" rx="5" fill="{c}"/>', t), t) for c, t in ((CAFE, "Con estos años aprende"), (HOJA, "Con estos se califica"))))
    tecnica("tiempo", "Entrenar con el pasado, probar con el futuro", "Validación temporal de la regresión logística: corte en 2018 y ventana creciente desde 2010 · R", f"<div>{ley}{g.html('Años de entrenamiento y de prueba en los dos esquemas')}</div>",
            "Un pronóstico se califica con años que el modelo no conoce. Revolver los años le daría pistas del futuro. Aquí siempre aprende con lo anterior, y los promedios de referencia también salen solo del pasado.", 5, "04_modelos/05_logistica.R")


def cod_ventana():
    de_codigo("codigo-ventana", "Cada año se predice sin haberlo visto", "Ventana creciente para la regresión logística · R, función glm", "04_modelos/05_logistica.R", '''
ventana <- function(X, nm) {
  d2 <- D[complete.cases(D[, c("mala_15", X)]), ]
  do.call(rbind, lapply(INICIO_VENTANA:max(d2$anio),
                        function(a) {
    tr <- d2[d2$anio < a, ]; te <- d2[d2$anio == a, ]
    if (!nrow(te)) return(NULL)
    data.frame(modelo = nm, anio = a, cvegeo = te$cvegeo,
               mala_15 = te$mala_15,
               prob = predict(ajusta("mala_15", X, tr), te,
                              type = "response"))
  }))
}
''', f"Para cada año se ajusta un modelo nuevo con todo lo anterior y se guarda su pronóstico. Al juntar los {metricas.n['L3 ventana creciente'].iloc[0]:,.0f} pronósticos, el modelo de historia obtiene un AUC de {metricas.auc['L3 ventana creciente'].iloc[0]:.2f}.", 5, "grande")


def curva_roc(m):
    d = pred[(pred.modelo == m) & (pred.muestra == "prueba")].sort_values("prob", ascending=False)
    q = d.groupby("prob", sort=False).mala_15.agg(["sum", "size"])
    tpr, fpr = np.r_[0, q["sum"].cumsum() / q["sum"].sum()], np.r_[0, (q["size"] - q["sum"]).cumsum() / (q["size"] - q["sum"]).sum()]
    assert abs(np.trapezoid(tpr, fpr) - metricas.auc[m, PRUEBA]) < .002, m
    giro = np.r_[True, (np.diff(tpr)[1:] > 0) != (np.diff(tpr)[:-1] > 0), True]     # solo las esquinas: la curva es idéntica con menos puntos
    return fpr[giro], tpr[giro]


def roc():
    g = Grafica(1120, 640, (0, 1), (0, 1), izq=100, der=390, arr=12, aba=88)
    for v in (0, .5, 1):
        g.texto(g.izq - 14, g.y(v), f"{100 * v:.0f}%", "ej", "right", 90).texto(g.x(v), g.h - g.aba + 24, f"{100 * v:.0f}%", "ej", "center", 90)
    g.d += f'<rect x="{g.izq}" y="{g.arr}" width="{g.w - g.izq - g.der}" height="{g.h - g.arr - g.aba}" fill="none" stroke="{RAYA}" stroke-width="2"/>'
    g.linea([0, 1], [0, 1], EJE, 3, "10 8")
    for m, c, gr in ((L2, EJE, 5), (L1, CARAMELO, 5), (L3, HOJA, 8)):
        g.linea(*curva_roc(m), c, gr)
    for i, (m, c, t, tx) in enumerate(((L3, HOJA, "Solo la historia<br>del municipio", TIPO_TEXTO[1]), (L1, CARAMELO, "Historia, clima del año<br>y factores", TIPO_TEXTO[2]), (L2, EJE, "Historia, clima de primavera<br>y zona", GRIS))):
        y = 90 + i * 175
        g.rect(g.w - 356, y - 38, g.w - 344, y + 92, c, 6).texto(g.w - 324, y, f"{metricas.auc[m, PRUEBA] + 1e-9:.2f}", "gran", "left", 200, tx).texto(g.w - 324, y + 70, t, "ej", "left", 340)
    g.texto((g.izq + g.w - g.der) / 2, 618, "Falsas alarmas", "ej", "center", 400)
    a = metricas.loc[(L3, PRUEBA)]
    tecnica("roc", "El modelo con menos datos es el que mejor avisa", f"Curva ROC en la prueba, {a.n:.0f} casos y {a.eventos:.0f} malas cosechas; IC 95% del mejor, {ic(a.auc_inf, a.auc_sup, 2)} · R, paquete pROC", g.html("Curvas ROC de los tres modelos, con AUC de 0.87, 0.75 y 0.67"),
            f"Al tomar un municipio con mala cosecha y otro sin ella, {100 * a.auc:.0f} de cada 100 veces el modelo le da más riesgo al primero. Adivinar daría 50. Agregar el clima no mejoró el aviso.",
            5, "04_modelos/05_logistica.R", rotulo="Malas cosechas detectadas, y a la derecha el AUC de cada modelo")


def momios():
    d = lee(F4 / "logistica_razones_momios.csv").query("modelo == @L3").set_index("variable")
    et = {"mala_ant": "Tuvo mala cosecha<br>el año anterior", "base_rel": "Sus cinco años previos<br>fueron 10% mejores<br>que su media", "rel_ant": "El año anterior rindió<br>10% más que su<br>promedio previo"}
    lg = np.log
    g = Grafica(1120, 560, (lg(.6), lg(4.2)), (0, 3), izq=370, der=30, arr=40, aba=90)
    for v in (.75, 1, 1.5, 2, 3, 4):
        g.d += f'<line y1="{g.arr}" y2="{g.h - g.aba}" x1="{g.x(lg(v)):.0f}" x2="{g.x(lg(v)):.0f}" stroke="{EJE if v == 1 else RAYA}" stroke-width="{3 if v == 1 else 2}"/>'
        g.texto(g.x(lg(v)), g.h - g.aba + 26, f"×{v:g}", "ej", "center", 90)
    for i, (v, e) in enumerate(et.items()):
        r, y = d.loc[v], g.y(2.5 - i)
        c = CEREZA if r["or"] > 1 else HOJA
        bigotes(g, lg(r.or_inf), lg(r.or_sup), y, c, 6)
        g.puntos([lg(r["or"])], [2.5 - i], c, 16).texto(g.izq - 24, y, e, "et", "right", 340).texto(g.x(lg(r["or"])), y - 42, f"{r['or']:.2f}", "et fuerte", "center", 110, c if c == CEREZA else TIPO_TEXTO[1])
    g.texto(g.x(0) - 14, 14, "menos riesgo", "ej", "right", 200).texto(g.x(0) + 14, 14, "más riesgo", "ej").texto((g.izq + g.w - g.der) / 2, 534, "Razón de momios (escala logarítmica)", "ej", "center", 500)
    r = d.loc["mala_ant"]
    tecnica("momios", "Una mala cosecha anuncia la siguiente", f"Razones de momios del modelo de historia; tras una mala cosecha, IC 95% de {ic(r.or_inf, r.or_sup, 2)} · R, función glm", g.html("Razones de momios: 2.49, 1.37 y 0.81"),
            f"Haber tenido mala cosecha multiplica por {r['or']:.1f} los momios de repetirla. También sube el riesgo si los cinco años previos fueron muy buenos, porque la vara queda más alta.", 5, "04_modelos/05_logistica.R", rotulo="Cuánto cambian los momios de una mala cosecha")


def cod_agrega():
    de_codigo("codigo-delta", "Del coeficiente a los pesos, con su margen de error", "Método delta sobre la suma de los municipios · R, álgebra de matrices", "04_modelos/06_escenarios.R", '''
agrega <- function(D, b, V, e, W) {   # cambio en el nivel sum W_i (exp(e_i) - 1)
  pto <- sum(W * (exp(e) - 1));
  g <- colSums(W * exp(e) * D);
  s <- sqrt(as.numeric(t(g) %*% V %*% g))
  c(pto = pto, inf = pto - Z * s, sup = pto + Z * s)
}
''', "El efecto de cada municipio (<b>e</b>) se pesa por su cosecha (<b>W</b>) y se suma. El método delta pasa la incertidumbre de los coeficientes (<b>V</b>) hasta la cifra final en pesos, para dar un intervalo y no solo un número.", 5, "ancho grande")


def rangos():
    g = Grafica(1120, 520, (0, 30), izq=10, der=40, arr=10, aba=60)
    g.reja_x((0, 10, 20, 30), "{}%", base=0)
    r, firmes = {}, 0
    for c, y in (("+1 °C", 150), ("+2 °C", 360)):
        v = esc[c]
        r[c] = [f(q["perdida_anual_mill"] for q in v.values()) for f in (min, max)]
        p = sorted((abs(q["pct"][0]), q["pct"][2] < 0) for q in v.values())
        a, b = p[0][0], p[-1][0]
        g.rect(g.x(a), y - 24, g.x(b), y + 24, "#E8C3B4", 24)
        for x, firme in p:
            firmes += firme
            g.d += f'<circle cx="{g.x(x):.0f}" cy="{y}" r="15" fill="{CEREZA if firme else LECHE}" stroke="{CEREZA}" stroke-width="5"/>'
        g.texto(g.x(a), y - 66, f"Con {c[1]} °C más", "et fuerte", "left", 300).texto(g.x(a) - 30, y, f"{a - .001:.1f}%", "et fuerte", "right", 110).texto(g.x(b) + 30, y, f"{b - .01:.1f}%", "et fuerte", "left", 110)
    assert firmes == 2
    ley = leyenda((svg(36, 36, f'<circle cx="18" cy="18" r="13" fill="{CEREZA}" stroke="{CEREZA}" stroke-width="5"/>', "Círculo lleno"), "Se distingue de cero"), (svg(36, 36, f'<circle cx="18" cy="18" r="13" fill="{LECHE}" stroke="{CEREZA}" stroke-width="5"/>', "Círculo vacío"), "Podría ser cero"))
    a, b = r["+1 °C"], r["+2 °C"]
    tecnica("rangos", "Un grado más costaría de 7.5% a 14.4% de la cosecha", "Escenarios con dos modelos y dos fuentes de temperatura, pesos de 2025 · R", f"<div>{ley}{g.html('Pérdida de 7.5 a 14.4 por ciento con un grado más y de 14.4 a 26.8 con dos')}</div>",
            f"Cada círculo es una forma de calcularlo. Se da el rango porque la cifra depende del modelo y de la fuente; solo la más alta es estadísticamente clara. Con dos grados serían de {b[0]:.0f} a {b[1]:.0f} millones.", 5, "04_modelos/11c_escenarios_era5.R",
            cifra(f"{a[0]:.0f} a {a[1]:.0f}", "millones de pesos al año con un grado más", "media mala"), rotulo="Producción estatal que se perdería")


ORDEN = [lambda: portadilla(4), reduccion, sedimentacion, cod_votos, cargas, factores, cuantos_grupos, tipologias, nombres_zonas, perfil, discriminante, confusion, lda_qda, cod_anidada,
         lambda: portadilla(5), ecuacion, cod_fe, coeficientes, sensibilidad, optimo, mala_cosecha, tiempo, cod_ventana, roc, momios, cod_agrega, rangos]
