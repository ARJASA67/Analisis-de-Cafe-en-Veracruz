"""Guion del video (máximo 8 minutos): animación continua con temática de café, centrada en las gráficas.

Cada escena dice qué se ve, cómo se convierte en la siguiente y qué dice Arturo. El script comprueba que cada cifra
de la voz y de la pantalla aparezca en la presentación aprobada, calcula los tiempos y escribe
GUION_VIDEO.md, los subtítulos de ensayo (.srt) y los tiempos de la animación (src/tiempos.json).

Uso, desde la raíz: python -X utf8 scripts/07_presentacion/03_propuesta_video.py
"""
import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SLIDES = RAIZ / "outputs" / "fase7" / "deck" / "project" / "slides"
SALIDA = RAIZ / "outputs" / "fase7" / "video"
RITMO = 125                                # palabras habladas por minuto: sin prisa
AIRE = 2.0                                 # segundos sin voz por escena, para que la animación respire
ENTRADA = 0.6                              # lo que tarda en entrar la voz en cada escena
COLA = 5.0                                 # segundos al final, con el nombre en pantalla
APERTURA = 8.0                             # segundos de la taza y el humo antes de que entre la voz

# Segundos callados después de una frase, para ver la animación: {escena: (número de frase, segundos)}
PAUSAS = {"Las tres zonas": (1, 3.0)}

# (nombre, qué se ve, cómo pasa a la siguiente, voz, láminas aprobadas de las que salen las cifras)
ESCENAS = [
    ("La taza y el humo",
     """Fondo oscuro. Cae un chorro de café y llena una taza blanca vista de lado. Empieza a salir humo, sube en hilos, se enreda y poco a poco **toma la forma del estado de Veracruz**.
     El contorno queda dibujado con humo, flotando sobre la taza. Se encienden en color crema los 99 municipios cafetaleros y aparece el título.""",
     "El contorno de Veracruz se deshace en un solo hilo de humo, que se estira hacia la derecha.",
     """Veracruz tiene 99 municipios cafetaleros. Esto es "Se enfría la taza", un proyecto sobre la caída de su producción de café.""", ["treinta-segundos"]),
    ("La caída",
     """El hilo de humo **se vuelve la línea del rendimiento** y avanza año por año, de 2003 a 2025, con un contador que cambia de 2.41 a 1.87 toneladas por hectárea.
     Al llegar a la roya aparecen manchas naranjas en una hoja de cafeto y la línea se desploma. Al lado, el café de una taza baja 23%. Al final se dibuja la línea de la superficie, casi plana.""",
     "La línea se enrolla y forma tres granos de café.",
     """En 2003, cada hectárea de café daba 2.41 toneladas. En 2025 dio 1.87, que es 23% menos.
     El punto más bajo fue en 2016, en plena crisis de la roya, un hongo que ataca la hoja del cafeto.
     La superficie cosechada es casi la misma, así que lo que cayó es lo que da cada hectárea.""", ["caida", "superficie"]),
    ("Tres preguntas",
     """Los tres granos giran y se abren uno por uno. Cada uno trae una pregunta y un dibujo: un mapa, un termómetro y una moneda. **Los granos regresan al final, ya con su respuesta.**""",
     "Los granos caen y, al tocar el suelo, crece una rama con cerezas.",
     """Me hice tres preguntas: dónde se produce bien o mal, y por qué; cuánto dinero se pierde por el clima; y qué conviene financiar.""", ["preguntas"]),
    ("La cosecha de datos",
     """De la rama cuelgan siete cerezas, una por tema: producción, clima, terreno, productores, población, mercado y eventos. Se cortan, caen y al romperse sueltan puntos,
     que se acomodan en una cuadrícula: cada renglón es un municipio y cada columna un año. La cuadrícula **se colorea como una ola**, de 2003 a 2025, con el rendimiento real.""",
     "La cuadrícula se desarma en 41 granos.",
     """Para responderlas junté datos públicos de siete temas, desde la producción y el clima hasta los precios.
     Con ellos armé una base con un renglón por municipio y por año, para los 99 municipios cafetaleros, de 2003 a 2025.""", ["treinta-segundos", "fuentes", "panel", "reduccion"]),
    ("El molino",
     """Los 41 granos, uno por variable, entran a un molino en tres grupos de color. Abajo salen **8 chorros de café que llenan 8 tazas**: 3 de los productores, 2 de la población y 3 del clima y el terreno.""",
     "De las tazas saltan 99 gotas, una por municipio.",
     """Primero la parte multivariada. De cada municipio tenía 41 variables, y muchas dicen casi lo mismo.
     Con componentes principales y análisis de factores las resumí en 8.""", ["reduccion", "treinta-segundos"]),
    ("Las tres zonas",
     """Las 99 gotas flotan revueltas y se van juntando en tres grupos, cada uno con su color y su figura. Después **cada gota vuela a su municipio en el mapa** y lo pinta.
     Junto al mapa crecen tres barras de rendimiento: 2.23, 2.01 y 1.83.""",
     "El mapa se inclina y las gotas se despegan otra vez.",
     """Con esos factores agrupé los municipios con k-medias, y salieron tres zonas.
     La zona alta central es la que mejor rinde, con 2.23 toneladas por hectárea. La tierra baja tecnificada da 2.01, y la sierra indígena de bajo manejo, 1.83.
     El rendimiento no lo usé para formar los grupos, y aun así las zonas rinden distinto.""", ["tipologias", "treinta-segundos"]),
    ("El mejor ángulo",
     """La nube de gotas parece revuelta. **La cámara gira hasta encontrar el ángulo en que las tres zonas se separan**: eso hace el discriminante. Luego cada gota se levanta, pierde su color
     y lo vuelve a recibir según la regla. Un contador sube hasta 93 de 99, y las 6 que fallan quedan marcadas.""",
     "Las gotas se estiran y se vuelven líneas, una por municipio.",
     """Para comprobar que las zonas se distinguen usé análisis discriminante lineal.
     Saqué un municipio a la vez, armé la regla con los demás y le pedí que adivinara su zona. Acertó en 93 de 99.""", ["confusion", "discriminante"]),
    ("Cada municipio contra sí mismo",
     """Muchas líneas de rendimiento, unas altas y otras bajas. **Todas se deslizan hasta quedar a la misma altura**: así se ve quitar lo propio de cada municipio y de cada año.
     Ya alineadas, sus puntos se acomodan según el calor de la primavera y aparece la recta que baja.""",
     "Los puntos se juntan en seis, uno por variable del clima.",
     """Después medí cómo se relaciona el clima con el rendimiento, con una regresión lineal con efectos fijos de municipio y de año.
     En palabras sencillas, comparo a cada municipio consigo mismo: si rinde menos en los años en que le toca más calor que de costumbre.""", ["ecuacion"]),
    ("La catación",
     """Los seis puntos caen en tazas de cata. Al probar los supuestos, la nube de errores se abre como abanico. De cada punto **salen sus intervalos y se ensanchan** al usar los errores robustos.""",
     "Las tazas se retiran y quedan los seis intervalos alrededor del cero.",
     """Antes de confiar en el resultado revisé los supuestos. La varianza no es pareja, y lo que pasa en un año influye en el siguiente.
     Por eso usé errores estándar de Driscoll-Kraay, que toman en cuenta las dos cosas.""", ["seis-pruebas", "ecuacion"]),
    ("El calor",
     """Los intervalos que cruzan el cero se apagan. Se quedan encendidos dos: el calor de la primavera, en rojo, y las noches más templadas, en verde.
     Un termómetro sube un grado y **el café de la taza baja 8.6%**.""",
     "El termómetro sigue subiendo y el café que se pierde cae en gotas que se vuelven monedas.",
     """Solo dos variables tienen una relación clara. Por cada grado más en el mes más caluroso de la primavera, el rendimiento baja 8.6%.
     En cambio, las noches más templadas van con más rendimiento.""", ["coeficientes"]),
    ("Lo que costaría un grado",
     """Las monedas caen sobre una escala de pesos y forman una barra de 144 a 277 millones. Encima aparecen los cuatro cálculos como círculos. **Solo el más alto se llena de color**; los otros quedan huecos.""",
     "Las monedas ruedan y forman una línea de tiempo.",
     """Lo pasé a dinero. Con un grado más se perderían de 144 a 277 millones de pesos al año.
     Es un rango porque usé dos modelos y dos fuentes de temperatura, y solo la estimación más alta es estadísticamente significativa.""", ["rangos"]),
    ("Anticipar una mala cosecha",
     """Una fila de granos, uno por año. Los granos hasta 2018 se tuestan mientras el modelo aprende; los siguientes siguen verdes porque no los conoce.
     Después **se dibuja la curva ROC**, el área de abajo se llena de café y el contador llega a 0.87.""",
     "El café del área se derrama y dibuja otra vez el mapa.",
     """También quise anticipar las malas cosechas, que es cuando un municipio rinde al menos 15% menos que su promedio de los cinco años previos.
     Entrené una regresión logística con datos hasta 2018 y la probé con los años siguientes, que no conocía.
     El mejor modelo usa solo la historia del municipio y tiene un área bajo la curva de 0.87.""", ["mala-cosecha", "tiempo", "roc"]),
    ("Dónde falta café",
     """El mapa completo. **35 municipios se encienden en rojo y se levantan**, y un medidor en forma de taza llega a 89%. Salen las barras de los cinco primeros, con Tezonapa y Coatepec adelante.""",
     "El café de esas barras se junta y se sirve en un frasco.",
     """¿Y dónde está lo que falta por producir? Comparé a cada municipio con los mejores de su propia zona.
     El 89% está en 35 municipios grandes que rinden poco. El primero es Tezonapa, y le sigue Coatepec.""", ["brecha"]),
    ("El precio pesa más",
     """Dos frascos iguales, con la misma escala. En el primero el café sube hasta 69 y se detiene. **En el segundo sigue subiendo hasta 529**, y la cámara tiene que alejarse para que quepa.""",
     "De los frascos salen seis monedas.",
     """Este es el resultado más importante. Si se cerrara toda esa brecha, ya pagados los costos, a los productores les quedarían 69 millones de pesos al año.
     Si recibieran la misma parte del precio internacional que entre 2003 y 2007, serían 529 millones.
     Las dos cifras son topes, pero muestran que el precio pesa más que el rendimiento.""", ["precio-rendimiento"]),
    ("Cuánto regresa cada peso",
     """Cada moneda entra a una medida distinta y **se ve cuánto regresa**: las barras compiten contra la raya de un peso. La venta en grupo (1.89) y la alerta (1.20) la pasan, el seguro (1.01) apenas la toca
     y la asistencia (0.28), la renovación (0.22) y la sombra (0.06) se quedan abajo.""",
     "Las barras se cierran y quedan los tres granos del principio.",
     """Con eso comparé seis medidas a 10 años, en un escenario medio. Vender en grupos de 200 productores regresa 1.89 pesos por cada peso gastado.
     La alerta temprana regresa 1.20, si el aviso evita 1% de la pérdida. El seguro apenas se recupera,
     y la asistencia técnica, la renovación y la sombra no recuperan su costo con la evidencia que hay hoy.""", ["medidas"]),
    ("Tres respuestas",
     """**Regresan los tres granos**, ya tostados. Se abren y ahora traen las recomendaciones: personas que juntan sus costales, una campana de alerta y una planta con su regla para medir.""",
     "Los granos caen en la taza de la apertura.",
     """Por eso recomiendo tres cosas. Primero, financiar la venta en grupos de 200 socios o más.
     Segundo, probar la alerta temprana, que cuesta menos de un millón de pesos al año.
     Y tercero, medir en pilotos la asistencia, la sombra y la renovación, y crecer solo si recuperan su costo.""", ["decisiones"]),
    ("La taza, otra vez caliente",
     """La misma taza del inicio. El café vuelve a subir y **el humo forma Veracruz una vez más**. Queda el título y, **hasta el final, tu nombre** con la dirección del repositorio.""",
     "Fin.",
     """Mis modelos muestran relaciones, no prueban que una cosa cause la otra.
     Lo que me llevo es que, para que la taza no se enfríe, no basta con producir más. También hay que vender mejor. Soy Arturo Jaramillo Salmerón. Gracias.""", ["cierre"]),
]


def texto(clave):
    t = (SLIDES / f"{clave}.html").read_text(encoding="utf-8")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def cifras(s):
    return set(re.findall(r"\d+(?:[.,]\d+)*", s))


def habladas(s):
    """Palabras al leer en voz alta. Una cifra se dice con varias: 2.41 son cinco (dos punto cuarenta y uno)."""
    total = 0
    for p in s.split():
        c = re.search(r"\d+(?:[.,]\d+)*", p)
        if not c:
            total += 1
            continue
        for parte in c.group().replace(",", "").split("."):
            v = int(parte)
            total += 1 if v <= 30 or v == 100 else 5 if 1000 <= v < 2000 else 3
        total += ("." in c.group()) + 2 * ("%" in p)
    return total


def reloj(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def sello(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def corta(x, largo=84):
    """Parte una frase larga en renglones de subtítulo."""
    n = -(-len(x) // largo)
    trozos, meta = [""], len(x) / n
    for p in x.split():
        if len(trozos) < n and len(trozos[-1]) + len(p) / 2 > meta:
            trozos.append("")
        trozos[-1] = f"{trozos[-1]} {p}".strip()
    return trozos


def main():
    # 6 = los municipios que falla la regla (99 - 93); no está escrito como tal en las láminas
    mal = {}
    for nombre, ve, pasa, voz, de in ESCENAS:
        falta = cifras(f"{ve} {pasa} {voz}") - cifras(" ".join(map(texto, de)))
        if nombre == "El mejor ángulo":
            falta -= {"6"}
        if nombre == "El molino":                                   # 8 tazas: 3 + 2 + 3
            assert {"3", "2", "8"} <= cifras(texto("reduccion"))
        if falta:
            mal[nombre] = falta
    assert not mal, f"cifras que no están en la presentación: {mal}"

    # Los mismos tiempos que calcula src/base.ts: el video manda y la voz se acomoda a cada escena.
    partes, srt, tiempos, t, palabras = [], [], [], 0.0, 0
    for i, (nombre, ve, _, voz, _) in enumerate(ESCENAS, 1):
        ve, voz = " ".join(ve.split()), " ".join(voz.split())
        f = re.split(r"(?<=[.?!])\s+(?=[A-ZÁÉÍÓÚ¿])", voz)
        w = [habladas(x) for x in f]
        palabras += sum(w)
        tras, pausa = PAUSAS.get(nombre, (0, 0.0))
        s = [sum(w[:k]) / RITMO * 60 + (pausa if tras and k >= tras else 0) for k in range(len(w) + 1)]   # cuándo empieza cada frase
        dura = round(s[-1], 2)
        empieza = APERTURA if i == 1 else t + ENTRADA
        fin = (empieza if i == 1 else t) + dura + AIRE
        tiempos.append({"nombre": nombre, "voz": dura, "frases": [round(x / s[-1], 4) for x in s[:-1]]})
        ini = [empieza + x for x in s]
        aviso = f" Después de la frase {tras} calla {pausa:.0f} segundos: se ven los grupos antes de volar al mapa." if tras else ""
        filas = "\n".join(f"| {reloj(a)} | {x} |" for a, x in zip(ini, f))
        partes.append(f"### {i}. {nombre} · {reloj(t)} a {reloj(fin)}\n\n**Tienes {dura:.0f} segundos para hablar** (de {reloj(empieza)} a {reloj(empieza + dura)}).{aviso}\n\n"
                      f"**Se ve:** {ve}\n\n| Empieza en | Dices |\n|---|---|\n{filas}\n")
        for k, x in enumerate(f):
            trozos = corta(x)
            q = [habladas(y) for y in trozos]
            for m, y in enumerate(trozos):
                a, b = (ini[k] + w[k] / RITMO * 60 * sum(q[:z]) / sum(q) for z in (m, m + 1))
                srt.append(f"{len(srt) + 1}\n{sello(a)} --> {sello(b - .05)}\n{y}\n")
        t = fin
    total = t + COLA
    cabeza = f"""# Guion del video: "Se enfría la taza"

Duración: **{reloj(total)}** (el máximo son 8:00). Son {len(ESCENAS)} escenas de corrido, sin voz, con música suave y efectos de sonido. Tú grabas encima.

## Cómo grabar

1. Abre `Se_enfria_la_taza.mp4` en VLC, en la misma carpeta que `Se_enfria_la_taza.srt`: el guion sale como subtítulo en el momento en que toca decirlo. **Los subtítulos son para ensayar; no están dentro del video.**
2. Los tiempos están calculados a {RITMO} palabras por minuto, un ritmo tranquilo. Si terminas antes, espera a la siguiente escena; la música sigue.
3. Los primeros {APERTURA:.0f} segundos van sin voz: se sirve el café y el humo forma Veracruz.
4. Tu nombre se dice y se ve hasta la última escena.
5. Cambia las palabras que no dirías tú, pero deja las cifras.

## Cómo meter tu voz

1. Graba una escena por archivo y ponle su número: `01.m4a`, `02.m4a`, ... `17.m4a`. Sirve cualquier formato (m4a, mp3, wav, ogg, opus).
2. Si prefieres grabar frase por frase, agrega el número de la frase: `06-1.m4a`, `06-2.m4a`, ... En esa escena no pongas también `06.m4a`.
3. Guárdalos en la carpeta `voz`, que está junto al video.
4. Da doble clic en `UNIR_VOZ.bat`. Sale `Se_enfria_la_taza_con_voz.mp4`, y en la ventana se ve si algún audio quedó largo.

No tienen que estar todos: puedes probar con uno. Para corregir una escena, reemplaza su archivo y vuelve a dar doble clic.

## Escenas

"""
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "GUION_VIDEO.md").write_text(cabeza + "\n".join(partes), encoding="utf-8", newline="\n")
    (SALIDA / "Se_enfria_la_taza.srt").write_text("\n".join(srt), encoding="utf-8", newline="\n")
    (SALIDA / "animacion/src/tiempos.json").write_text(json.dumps(tiempos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(ESCENAS)} escenas, {palabras} palabras habladas, video de {reloj(total)}")
    assert total < 480, "pasa de 8 minutos"


if __name__ == "__main__":
    main()
