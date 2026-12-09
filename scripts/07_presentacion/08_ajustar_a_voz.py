"""Ajusta el video a los audios ya grabados (outputs/fase7/video/voz/01.mp3 a 17.mp3).

La animación sigue dibujada en sus tiempos originales (src/tiempos.json). Aquí se calcula un reloj que dice qué segundo
original se ve en cada segundo del video nuevo, de modo que cada frase empiece con su animación. Donde la voz va mucho
más rápido que el dibujo se deja un respiro corto entre frases.

Escribe animacion/src/reloj.json (lo usan base.ts, 06_sonidos.py y 07_unir_voz.py) y los subtítulos con los tiempos nuevos.
Después hay que correr 06, volver a generar el video y correr 07.

Uso, desde la raíz: python -X utf8 scripts/07_presentacion/08_ajustar_a_voz.py
"""
import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("guion", Path(__file__).with_name("03_propuesta_video.py"))
guion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guion)

VOZ = guion.SALIDA / "voz"
R = 16000
RAPIDO = 1.25                              # arriba de esta velocidad se agrega un respiro
RESPIRO = 0.9                              # lo más que dura un respiro, en segundos (al final de la escena, casi el doble)
PAUSA = {(6, 0): 3.0}                      # los tres grupos se quedan quietos antes de volar al mapa (lo pidió Arturo)
NOMBRE = 0.7                               # de la última palabra a que sale el nombre en la escena 17

# Lo que dice cada audio, con el segundo aproximado en que empieza cada frase (de la transcripción).
# El tercer dato, si está, es a qué parte de la escena original corresponde; si no, es la frase del mismo número.
DICE = {
    1: [(0, "Veracruz tiene 99 municipios cafetaleros."), (3.8, "Esto es \"Se enfría la taza\", un proyecto sobre la caída de la producción de café en Veracruz.")],
    2: [(0, "En 2003, cada hectárea de café daba 2.41 toneladas."), (4.84, "En 2025 dio 1.87, que es 23% menos."),
        (10.74, "El punto más bajo fue en 2016, en plena crisis de la roya, un hongo que ataca la hoja del cafeto."),
        (17.84, "La superficie cosechada es casi la misma, así que lo que cayó es lo que da cada hectárea.")],
    3: [(0, "Nos hicimos tres preguntas.", 0), (1.9, "¿Dónde se produce bien o mal el café y por qué?", .16), (5.84, "¿Cuánto dinero se pierde por el clima y qué conviene financiar?", .52)],
    4: [(0, "Para responderlas se juntaron datos públicos de siete temas, desde la producción y el clima hasta los precios."),
        (6.86, "Con ellos se armó una base con un renglón por municipio y por año, para los 99 municipios cafetaleros, de 2003 a 2025.")],
    5: [(0, "Primero la parte multivariada."), (2.04, "De cada municipio se tenían 41 variables, y muchas dicen casi lo mismo."),
        (7.66, "Con componentes principales y análisis de factores se resumieron en 8.")],
    6: [(0, "Con esos factores se agruparon los municipios con k-medias, y salieron tres zonas."), (5.08, "La zona alta central es la que mejor rinde, con 2.23 toneladas por hectárea."),
        (10.94, "La tierra baja tecnificada da 2.01, y la sierra indígena de bajo manejo, 1.83."), (18.48, "El rendimiento no se usó para formar los grupos, y aun así las zonas rinden distinto.")],
    7: [(0, "Para comprobar que las zonas se distinguen se usó análisis discriminante lineal."),
        (4.86, "Sacamos un municipio a la vez, se armó la regla con los demás y le pedimos que adivinara su zona."), (10.94, "Acertó en 93 de 99.")],
    8: [(0, "Después se midió cómo se relaciona el clima con el rendimiento, con una regresión lineal con efectos fijos de municipio y de año."),
        (8.1, "En palabras sencillas, se comparó a cada municipio consigo mismo: si rinde menos en los años en que le toca más calor que de costumbre.")],
    9: [(0, "Antes de confiar en el resultado se revisaron los supuestos."), (3.46, "La varianza no es pareja, y lo que pasa en un año influye en el siguiente."),
        (8.48, "Por eso se usaron los errores estándar de Driscoll-Kraay, que toman en cuenta las dos cosas.")],
    10: [(0, "Solo dos variables tienen una relación clara."), (2.92, "Por cada grado más en el mes más caluroso de la primavera, el rendimiento baja 8.6%."),
         (9.54, "En cambio, las noches más templadas van con más rendimiento.")],
    11: [(0, "Se pasó a dinero."), (1.36, "Con un grado más se perderían de 144 a 277 millones de pesos al año."),
         (8.28, "Es un rango porque se usaron dos modelos y dos fuentes de temperatura, y solo la estimación más alta es estadísticamente significativa.")],
    12: [(0, "También quisimos anticipar las malas cosechas, que es cuando un municipio rinde al menos 15% menos que su promedio de los cinco años previos."),
         (9.12, "Entrenamos una regresión logística con datos hasta 2018 y se probó con los años siguientes, que no conocía el modelo."),
         (16.44, "El mejor modelo usa solo la historia del municipio y tiene un área bajo la curva de 0.87.")],
    13: [(0, "¿Y dónde está lo que falta por producir?"), (2.3, "Se comparó a cada municipio con los mejores de su propia zona."), (6.52, "El 89% está en 35 municipios grandes que rinden poco."),
         (11.6, "El primero es Tezonapa, y le sigue Coatepec.")],
    14: [(0, "Este es el resultado más importante."), (2.48, "Si se cerrara toda esa brecha, ya pagados los costos, a los productores les quedarían 69 millones de pesos al año."),
         (10.28, "Si recibieran la misma parte del precio internacional que entre 2003 y 2007, serían 529 millones."), (18.02, "Las dos cifras son topes, pero muestran que el precio pesa más que el rendimiento.")],
    15: [(0, "Con eso se compararon seis medidas a 10 años, en un escenario medio."), (4.58, "Vender en grupos de 200 productores regresa 1.89 pesos por cada peso gastado."),
         (11.02, "La alerta temprana regresa 1.20, si el aviso evita 1% de la pérdida."),
         (16.84, "El seguro apenas se recupera, y la asistencia técnica, la renovación y la sombra no recuperan su costo con la evidencia que hay hoy.")],
    16: [(0, "Por eso recomendamos tres cosas."), (2.24, "Primero, financiar la venta en grupos de 200 socios o más."), (6.94, "Segundo, probar la alerta temprana, que cuesta menos de un millón de pesos al año."),
         (12.26, "Y tercero, medir en pilotos la asistencia, la sombra y la renovación, y crecer solo si recuperan su costo.")],
    17: [(0, "Los modelos muestran relaciones, no prueban que una cosa cause la otra."), (4.7, "Lo que nos llevamos es que, para que la taza no se enfríe, no basta con producir más."),
         (10.4, "También hay que vender mejor.")],
}


def volumen(p):
    """Volumen del audio cada 10 ms, en dB respecto a su parte más fuerte."""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(R), "-"], capture_output=True, check=True).stdout, np.float32)
    n = R // 100
    v = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(v / np.percentile(v, 98))


def silencio(v, cerca):
    """El silencio más largo alrededor de un segundo: (empieza, termina)."""
    a, b = max(0, int((cerca - .8) * 100)), min(len(v), int((cerca + .8) * 100))
    mejor, ini = (0, 0), None
    for i in range(a, b + 1):
        callado = i < b and v[i] < -32
        if callado and ini is None:
            ini = i
        if not callado and ini is not None:
            mejor, ini = max(mejor, (ini, i), key=lambda q: q[1] - q[0]), None
    assert mejor[1] - mejor[0] >= 8, f"no hay silencio cerca de {cerca}"
    return mejor[0] / 100, mejor[1] / 100


def main():
    tiempos = json.loads((guion.SALIDA / "animacion/src/tiempos.json").read_text(encoding="utf-8"))
    nudos, cortes, srt, duran = [(0.0, 0.0)], [], [], {}
    viejo = 0.0                                                      # inicio original de la escena
    nuevo = guion.APERTURA - guion.ENTRADA                           # en el video nuevo, lo que va antes de la voz
    print("Escena  audio   entra  velocidad de la animación en cada frase")
    for e, t in enumerate(tiempos, 1):
        v = volumen(VOZ / f"{e:02d}.mp3")
        suena = np.flatnonzero(v > -32) / 100
        duran[f"{e:02d}.mp3"] = round(len(v) / 100, 2)
        frases = DICE[e]
        hueco = [silencio(v, f[0]) for f in frases[1:]]
        empieza = [max(0.0, suena[0] - .05)] + [b - .05 for _, b in hueco]          # donde empieza cada frase en el audio
        acaba = [a + .12 for a, _ in hueco] + [min(len(v) / 100, suena[-1] + .15)]
        voz = guion.APERTURA if e == 1 else viejo + guion.ENTRADA
        frac = [f[2] if len(f) > 2 else t["frases"][k] for k, f in enumerate(frases)]
        orig = [voz + p * t["voz"] for p in frac] + [voz + (t["frases"][3] if e == 17 else 1) * t["voz"]]
        real, vel = nuevo + guion.ENTRADA, []
        entra = real
        for k, f in enumerate(frases):
            nudos.append((real, orig[k]))
            ultima = k == len(frases) - 1
            habla = (acaba[k] if ultima else empieza[k + 1]) - empieza[k]
            dibujo = orig[k + 1] - orig[k]
            extra = PAUSA.get((e, k), min(max(dibujo / RAPIDO - habla, 0), RESPIRO * (1.8 if ultima else 1)))
            if e == 17 and ultima:
                extra = NOMBRE
            cortes.append({"archivo": f"{e:02d}.mp3", "de": round(empieza[k], 3), "a": round(acaba[k], 3), "entra": round(real, 3)})
            trozos = guion.corta(f[1])
            q, h = [guion.habladas(y) for y in trozos], acaba[k] - empieza[k]
            for m, y in enumerate(trozos):
                a, b = (real + h * sum(q[:z]) / sum(q) for z in (m, m + 1))
                srt.append(f"{len(srt) + 1}\n{guion.sello(a)} --> {guion.sello(b - .02)}\n{y}\n")
            real += habla + extra
            vel.append(dibujo / (habla + extra))
        nudos.append((real, orig[-1]))
        print(f"{e:>4}  {len(v) / 100:6.1f}s  {guion.reloj(entra):>5}  " + "  ".join(f"{x:.2f}" for x in vel))
        # De aquí a la voz de la escena siguiente todo va a velocidad normal
        viejo = (voz if e == 1 else viejo) + t["voz"] + guion.AIRE
        nuevo = real + (viejo - orig[-1])
    total = nuevo + guion.COLA
    nudos.append((total, viejo + guion.COLA))
    assert all(b[0] > a[0] and b[1] > a[1] for a, b in zip(nudos, nudos[1:])), "el reloj va hacia atrás"
    assert total < 480, "pasa de 8 minutos"
    sale = {"total": round(total, 3), "nudos": [[round(a, 4), round(b, 4)] for a, b in nudos], "cortes": cortes, "duran": duran}
    (guion.SALIDA / "animacion/src/reloj.json").write_text(json.dumps(sale, indent=1), encoding="utf-8")
    (guion.SALIDA / "Se_enfria_la_taza_con_voz.srt").write_text("\n".join(srt), encoding="utf-8", newline="\n")
    print(f"Video de {guion.reloj(total)} (antes {guion.reloj(viejo + guion.COLA)})")


if __name__ == "__main__":
    main()
