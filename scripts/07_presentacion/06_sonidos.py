"""Música de fondo y efectos de sonido del video, hechos por completo con numpy (no hay grabaciones de nadie).

Escribe outputs/fase7/video/animacion/public/musica.mp3 y public/sfx/*.wav. La música dura lo que dura el video.
Uso, desde la raíz y después de 03_propuesta_video.py: python -X utf8 scripts/07_presentacion/06_sonidos.py
"""
import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
guion = importlib.import_module("03_propuesta_video")
PUB = guion.SALIDA / "animacion" / "public"
R = 44100
rng = np.random.default_rng(99)


def filtra(x, f, tipo="low", orden=2):
    return sosfilt(butter(orden, f, tipo, fs=R, output="sos"), x, axis=0)


def tiempo(s):
    return np.arange(int(s * R)) / R


def pon(mezcla, x, s, g=1.0):
    i = int(s * R)
    if i < len(mezcla):
        n = min(len(x), len(mezcla) - i)
        mezcla[i:i + n] += g * x[:n]


def cuarto(x, dura=2.2, humedo=.3, brillo=4500):
    """Reverberación: el sonido en un cuarto. Regresa estéreo."""
    x = np.column_stack([x, x]) if x.ndim == 1 else x
    t = tiempo(dura)
    ir = filtra(rng.standard_normal((len(t), 2)), brillo) * np.exp(-6.9 * t / dura)[:, None]
    ir /= np.sqrt((ir ** 2).sum(0))
    cola = np.column_stack([fftconvolve(x[:, c], ir[:, c]) for c in (0, 1)])
    cola[:len(x)] += x * (1 - humedo) / humedo
    return cola * humedo


def guarda(nombre, x, pico=.8):
    x = np.column_stack([x, x]) if x.ndim == 1 else x
    n = min(len(x), int(.02 * R))
    x = x.copy()
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    sf.write(PUB / "sfx" / f"{nombre}.wav", x / np.abs(x).max() * pico, R)


# ------------------------------------------------------------------ efectos
def burbuja(f, dura, sube=.15):
    """Una burbuja de aire en un líquido: un tono corto que se agudiza."""
    t = tiempo(dura * 5)
    return np.sin(2 * np.pi * f * (t + sube * t ** 2 / (2 * dura))) * np.exp(-t / dura) * np.minimum(t / .0015, 1)


def servir(dura=2.7):
    """Café que cae en una taza: muchas burbujas, y el tono sube conforme se llena."""
    out = np.zeros(int((dura + .7) * R))
    for s in np.sort(rng.uniform(.02, dura, int(330 * dura))):
        k = s / dura
        f = np.exp(rng.normal(np.log(520 + 650 * k), .42))
        pon(out, burbuja(f, rng.uniform(.005, .022) * (700 / f) ** .4, rng.uniform(.05, .4)), s, rng.exponential(.5) * min(1, s / .15) * (1 - .45 * k))
    t = tiempo(dura)
    agua = filtra(filtra(rng.standard_normal(len(t)), 500, "high"), 3800)
    vaiven = 1 + .35 * filtra(rng.standard_normal(len(t)), 9) / .012
    pon(out, agua * np.clip(vaiven, .3, 2) * np.minimum(t / .12, 1) * np.minimum((dura - t) / .25, 1), 0, .16)
    hueco = filtra(rng.standard_normal(len(t)), [230, 420], "band")
    pon(out, hueco * np.minimum(t / .1, 1) * np.linspace(1, .2, len(t)) * np.minimum((dura - t) / .2, 1), 0, .5)
    for s, f in ((dura + .12, 900), (dura + .33, 1180)):
        pon(out, burbuja(f, .03, .3), s, 1.1)
    return cuarto(out, .7, .16)


def soplo(dura=1.3, a=250, b=1700):
    """Transición: aire que pasa de un lado a otro."""
    n, t = int(dura * R), tiempo(dura)
    k = t / dura
    centro = a + (b - a) * np.sin(np.pi * k) ** 1.5
    x, y1, y2 = rng.standard_normal(n), 0.0, 0.0
    out = np.empty(n)
    g = 2 * np.sin(np.pi * centro / R)
    for i in range(n):                                              # filtro de estado variable, con el centro en movimiento
        y2 += g[i] * y1
        y1 += g[i] * (x[i] - y2 - .9 * y1)
        out[i] = y1
    out *= np.sin(np.pi * k ** .8) ** 2
    pan = k * np.pi / 2
    return cuarto(np.column_stack([out * np.cos(pan * .7 + .24), out * np.sin(pan * .7 + .24)]), 1.4, .3, 3000)


def madera(f=420, dura=.018):
    """Un grano que pega: golpe seco y corto."""
    t = tiempo(.12)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (dura / m ** .5)) for m, a in ((1, 1), (2.71, .6), (4.9, .3))) + .3 * filtra(rng.standard_normal(len(t)), 2500, "high") * np.exp(-t / .002)


def granos(dura=1.1, cuantos=70):
    out = np.zeros(int((dura + .2) * R))
    for s in dura * rng.beta(1.6, 2.6, cuantos):
        pon(out, madera(rng.uniform(700, 1900), .007), s, rng.uniform(.15, .8))
    return cuarto(out, .5, .18)


def tono(f, dura, parciales, ataque=.002):
    t = tiempo(dura)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (dura * d)) for m, a, d in parciales) * np.minimum(t / ataque, 1)


def moneda(f=2350):
    return tono(f, .9, [(1, 1, .16), (1.47, .7, .12), (2.09, .5, .1), (2.56, .4, .07), (3.4, .2, .04)])


def monedas(dura=1.8, cuantas=16):
    out = np.zeros(int((dura + .9) * R))
    for s in np.sort(rng.uniform(0, dura, cuantas)):
        pon(out, moneda(rng.uniform(1900, 3100)), s, rng.uniform(.2, .7))
    return cuarto(filtra(out, 6500), .9, .22)


def molino(dura=5.0):
    t = tiempo(dura)
    vuelta = 2.1 + .25 * np.sin(2 * np.pi * .4 * t)
    fase = np.cumsum(vuelta) / R
    base = filtra(filtra(rng.standard_normal(len(t)), 240, "high"), 1500) * (.5 + .5 * np.sin(2 * np.pi * fase) ** 2)
    cruje = np.zeros(len(t))
    for s in rng.uniform(0, dura - .2, int(95 * dura)):
        pon(cruje, madera(rng.uniform(500, 1500), .005), s, rng.exponential(.25))
    return cuarto((base * .5 + cruje) * np.minimum(t / .4, 1) * np.minimum((dura - t) / .7, 1), .5, .15)


def efectos():
    (PUB / "sfx").mkdir(parents=True, exist_ok=True)
    guarda("servir", servir())
    guarda("servir_corto", servir(1.5))
    guarda("soplo", soplo())
    guarda("soplo_corto", soplo(.75, 400, 2300))
    guarda("gota", cuarto(burbuja(760, .045, .9), 1.1, .3))
    g = np.zeros(int(1.6 * R))
    for s in np.sort(rng.uniform(0, 1.3, 26)):
        pon(g, burbuja(rng.uniform(650, 1700), .03, .7), s, rng.uniform(.2, .8))
    guarda("gotas", cuarto(g, 1.1, .3))
    guarda("granos", granos())
    guarda("abre", cuarto(np.r_[madera(380, .03), np.zeros(2000)] + np.r_[np.zeros(1500), madera(610, .02)[:-1500], np.zeros(2000)], .9, .25))
    guarda("moneda", cuarto(filtra(moneda(), 7000), .9, .22))
    guarda("monedas", monedas())
    guarda("molino", molino())
    guarda("campana", cuarto(tono(880, 2.4, [(1, 1, .28), (2, .5, .2), (2.76, .35, .12), (5.4, .12, .04)], .004), 1.6, .3))
    b = np.zeros(int(2 * R))
    for i, f in enumerate((698.46, 880, 1046.5, 1318.5)):            # arpegio en la tonalidad de la música
        pon(b, tono(f, 1.6, [(1, 1, .25), (3, .12, .08)], .006), i * .085, .7)
    guarda("brillo", cuarto(b, 2, .4))
    h = np.zeros(int(1.4 * R))
    for i, f in enumerate((349.2, 293.7)):
        pon(h, tono(f, 1.1, [(1, 1, .25), (2, .3, .15)], .01), i * .2, .7)
    guarda("baja", cuarto(h, 1.6, .35))
    guarda("tic", cuarto(madera(900, .008), .4, .15))


# ------------------------------------------------------------------ música
NOTA = {n: i for i, n in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
hz = lambda n: 440 * 2 ** ((NOTA[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)      # noqa: E731
NEGRA = 60 / 70
COMPAS = 4 * NEGRA
ACORDES = [("F2", "A3 C4 E4 G4"), ("D2", "F3 A3 C4 E4"), ("Bb1", "F3 A3 C4 D4"), ("C2", "F3 G3 Bb3 D4"),
           ("A1", "G3 C4 E4 G4"), ("D2", "F3 A3 C4 E4"), ("G1", "F3 A3 Bb3 D4"), ("C2", "E3 G3 Bb3 D4")]
FRASES = [[(0, "C5"), (1.5, "A4"), (2.5, "G4")], [(.5, "A4"), (2, "C5")], [(0, "D5"), (1, "C5"), (2.5, "A4")], [(1, "G4")],
          [(0, "E5"), (1.5, "C5"), (3, "G4")], [(.5, "A4"), (1.5, "C5"), (2.5, "E5")], [(0, "D5"), (2, "Bb4")], [(1, "G4"), (3, "C5")],
          [(2, "F4"), (3, "A4")], [(0, "C5")], []]


def piano(f, dura, v=.6):
    """Piano eléctrico suave (síntesis FM)."""
    t = tiempo(dura + .5)
    m = v * (.9 * np.exp(-t / .5) * np.sin(2 * np.pi * f * t) + .10 * np.exp(-t / .09) * np.sin(2 * np.pi * 14 * f * t))
    suelta = np.clip((dura + .5 - t) / .5, 0, 1)
    return np.sin(2 * np.pi * f * t + m) * np.exp(-t / (1.9 * (261 / f) ** .4)) * np.minimum(t / .006, 1) * suelta


def colchon(f, dura):
    t = tiempo(dura + 1.6)
    env = np.minimum(t / 1.5, 1) * np.clip((dura + 1.6 - t) / 1.6, 0, 1)
    voces = [sum(np.sin(2 * np.pi * f * d * k * t + rng.uniform(0, 6.3)) / k ** 2.1 for k in range(1, 6)) for d in (.9975, 1.0025)]
    return np.column_stack(voces) * env[:, None]


def musica(total):
    n = int(total * R)
    pad, tec, baj, mel, per = (np.zeros((n, 2)) for _ in range(5))
    ciclos = int(np.ceil(total / (8 * COMPAS)))
    ultimo = int(total / COMPAS) - 2                                 # los dos últimos compases se quedan en el primer acorde
    for c in range(ciclos * 8):
        s = c * COMPAS
        if s >= total:
            break
        vuelta, i = divmod(c, 8)
        fin = c >= ultimo
        if c > ultimo:
            break
        bajo, notas = ACORDES[0 if fin else i]
        dura = COMPAS * (2.5 if fin else 1)
        for q in notas.split():
            pon(pad, colchon(hz(q), dura), s, .026)
        pon(pad, colchon(hz(bajo) * 2, dura), s, .026)
        calma = vuelta % 4 == 3                                      # cada cuarta vuelta descansa
        if c >= 2:
            golpes = [(0, 1)] if calma or fin else [(0, 1), (1.5, .55), (2.5, .7)] if vuelta % 2 else [(0, 1), (2.5, .6)]
            for g, v in golpes:
                for k, q in enumerate(notas.split()):
                    x = piano(hz(q), NEGRA * (3.4 if len(golpes) == 1 else 1.7), .5 * v)
                    p = .5 + .16 * (k - 1.5)
                    pon(tec, np.column_stack([x * (1 - p), x * p]), s + g * NEGRA + k * .014 + rng.uniform(0, .008), .17 * v)
        if c >= 4:
            for g, v in [(0, 1)] if calma or fin else [(0, 1), (2.5, .6)]:
                t = tiempo(NEGRA * 2.3)
                f = hz(bajo) * 2
                x = (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t / .9) * np.minimum(t / .02, 1) * np.clip((t[-1] - t) / .1, 0, 1)
                pon(baj, np.column_stack([x, x]), s + g * NEGRA, .16 * v)
        if vuelta >= 1 and not calma and not fin and (vuelta % 2 == 0 or i >= 4):
            for g, q in FRASES[rng.choice(len(FRASES)) if vuelta % 3 == 2 else i]:
                x = tono(hz(q), 1.8, [(1, 1, .3), (2, .18, .15), (3.9, .1, .04)], .005)
                p = rng.uniform(.3, .7)
                pon(mel, np.column_stack([x * (1 - p), x * p]), s + g * NEGRA + rng.uniform(0, .015), .10)
        if vuelta >= 2 and not calma and not fin:
            for g in np.arange(0, 4, .5):                            # escobillas muy suaves
                t = tiempo(.09)
                x = filtra(rng.standard_normal(len(t)), [3500, 9000], "band") * np.exp(-t / .022) * np.minimum(t / .006, 1)
                pon(per, np.column_stack([x, x]), s + g * NEGRA + (.05 if g % 1 else 0), .05 if g % 2 == 1 else .018)
    t = np.arange(n) / R
    trem = .12 * np.sin(2 * np.pi * 3.1 * t)
    tec *= np.column_stack([1 + trem, 1 - trem])
    seco = filtra(pad, 1500) + filtra(tec, 3600) + baj + per
    x = cuarto(seco, 2.6, .24, 3500)[:n] + cuarto(mel, 3.2, .45, 4000)[:n]
    x = filtra(x, 45, "high")
    x *= (np.minimum(t / 3, 1) * np.clip((total - t) / 5, 0, 1))[:, None]
    return x / np.abs(x).max() * .7


def main():
    efectos()
    total = json.loads((guion.SALIDA / "animacion/src/reloj.json").read_text(encoding="utf-8"))["total"]   # de 08_ajustar_a_voz.py
    wav = PUB / "musica.wav"
    sf.write(wav, musica(total), R)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-af", "loudnorm=I=-20:TP=-3:LRA=7", "-ar", "48000", "-b:a", "192k", str(PUB / "musica.mp3")], check=True)
    wav.unlink()
    print(f"música de {guion.reloj(total)} y {len(list((PUB / 'sfx').glob('*.wav')))} efectos")


if __name__ == "__main__":
    main()
