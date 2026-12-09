"""Piezas de la presentación: paleta, dibujos de café, gráficas en SVG, código con color y estilos.

Las usa `02_presentacion_cafe.py`. Todo se dibuja con SVG hecho a mano y sin texto dentro: las etiquetas son
párrafos encima, para que la presentación se pueda editar en línea y pasar a PowerPoint.
"""
import html
import math
import re
import sys
from pathlib import Path

import geopandas as gpd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "06_reporte"))
from comun_reporte import RAIZ  # noqa: E402

REPO = "https://github.com/ARJASA67/Analisis-de-Cafe-en-Veracruz"
FUENTES = ("https://fonts.googleapis.com/css2?family=Bitter:wght@500;600;700;800&family=Work+Sans:wght@400;500;600;700"
           "&family=JetBrains+Mono:wght@400;500;700&display=swap")

# ------------------------------------------------------------------ paleta
ESPRESSO, TOSTADO, CAFE, CARAMELO, CREMA, LECHE = "#1A110C", "#2E1C12", "#6B4226", "#B07A45", "#F1E5D3", "#FBF6EE"
HOJA, HOJA_OSC, HOJA_CLARA, CEREZA = "#2F7D4C", "#1F3D2B", "#8FAE7B", "#A63A2B"
TINTA, GRIS, EJE, RAYA, APAGADO = "#24170F", "#6A5646", "#9A8672", "#E6DAC8", "#CDBCA5"
# Las tres tipologías: validadas para daltonismo; siempre llevan además un marcador distinto
TIPO_COLOR = {1: "#2F7D4C", 2: "#C07F2F", 3: "#7E3557"}
TIPO_TEXTO = {1: "#256640", 2: "#8A5714", 3: "#7E3557"}
TIPO_FORMA = {1: "circulo", 2: "cuadro", 3: "triangulo"}
# Cada capítulo tiene el color de un grano en un punto del tueste, de verde a casi negro
TUESTE = ["#2F5D3A", "#59682F", "#7C6127", "#8B5528", "#6B4226", "#452A1A", "#1A110C"]
SURCO = ["#1D3D25", "#3B461D", "#574217", "#613818", "#472A16", "#27160C", "#5A3B26"]
BRILLO = ["#5C8A66", "#87964F", "#AB8C49", "#B77E4B", "#946644", "#6E4A33", "#3A271B"]


# ------------------------------------------------------------------ dibujos
def grano(cx, cy, r, ang=0, tono=4, color=None, surco=None, brillo=None):
    """Grano de café visto del lado plano. r es la mitad de su largo."""
    a, b = r, r * .68
    c, s, h = color or TUESTE[tono], surco or SURCO[tono], brillo or BRILLO[tono]
    luz = f'<path d="M{-a * .72:.1f},{-b * .38:.1f}C{-a * .4:.1f},{-b * .86:.1f} {a * .2:.1f},{-b * .92:.1f} {a * .5:.1f},{-b * .68:.1f}" fill="none" stroke="{h}" stroke-width="{r * .09:.1f}" stroke-linecap="round"/>' if r > 16 else ""
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang})"><ellipse cx="0" cy="0" rx="{a:.1f}" ry="{b:.1f}" fill="{c}"/>{luz}'
            f'<path d="M{-a * .93:.1f},{b * .08:.1f}C{-a * .45:.1f},{-b * .42:.1f} {-a * .1:.1f},{b * .5:.1f} {a * .93:.1f},{-b * .02:.1f}" fill="none" stroke="{s}" stroke-width="{max(r * .13, 1.6):.1f}" stroke-linecap="round"/></g>')


def hoja(x, y, largo, ang, ancho=.27, color="#3F7A4E", nervio="#8FB58F"):
    """Hoja de cafeto que sale de (x, y) hacia el ángulo dado; 0 es hacia arriba."""
    w, lg = largo * ancho, largo
    lado = (f"M0,0C{w * 1.1:.0f},{-lg * .16:.0f} {w * 1.25:.0f},{-lg * .62:.0f} {w * .12:.0f},{-lg * .9:.0f}L0,{-lg:.0f}"
            f"L{-w * .12:.0f},{-lg * .9:.0f}C{-w * 1.25:.0f},{-lg * .62:.0f} {-w * 1.1:.0f},{-lg * .16:.0f} 0,0Z")
    venas = "".join(f"M0,{-lg * k:.0f}q{s * w * .42:.0f},{-lg * .04:.0f} {s * w * .7 * math.sin(math.pi * (k * .82 + .12)):.0f},{-lg * .13:.0f}" for k in (.16, .3, .44, .58, .71) for s in (-1, 1))
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang})"><path d="{lado}" fill="{color}"/>'
            f'<path d="M0,0L0,{-lg * .95:.0f}" stroke="{nervio}" stroke-width="{largo * .014:.1f}" fill="none"/><path d="{venas}" stroke="{nervio}" stroke-width="{largo * .008:.1f}" fill="none" stroke-linecap="round"/></g>')


def cereza(cx, cy, r, color="#B5402F", luz="#DC7A66", punto="#6E2118"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/><path d="M{cx - r * .62:.1f},{cy - r * .12:.1f}A{r * .66:.1f},{r * .66:.1f} 0 0 1 {cx - r * .05:.1f},{cy - r * .63:.1f}" fill="none" stroke="{luz}" stroke-width="{r * .15:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{cx + r * .3:.1f}" cy="{cy + r * .5:.1f}" r="{r * .11:.1f}" fill="{punto}"/>')


def vapor(x, y, alto, color, grosor=10):
    """Un hilo de vapor que sube desde (x, y)."""
    k = alto / 4
    return f'<path d="M{x},{y}c{-k * .8:.0f},{-k * .7:.0f} {-k * .8:.0f},{-k * 1.1:.0f} 0,{-k * 1.8:.0f}s{k * .8:.0f},{-k * 1.2:.0f} 0,{-k * 2:.0f}" fill="none" stroke="{color}" stroke-width="{grosor}" stroke-linecap="round"/>'


def taza_arriba(cx, cy, r, plato="#E9DAC3", sombra="#D5C1A4", loza="#FBF6EE", cafe="#5A3319", crema_="#8C5A31", asa=-35):
    """Taza vista desde arriba; r es el radio de la boca."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.52:.0f}" fill="{plato}"/><circle cx="{cx}" cy="{cy}" r="{r * 1.24:.0f}" fill="{sombra}"/>'
            f'<g transform="translate({cx} {cy}) rotate({asa})"><rect x="{r * .9:.0f}" y="{-r * .12:.0f}" width="{r * .5:.0f}" height="{r * .24:.0f}" rx="{r * .12:.0f}" fill="{loza}"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 1.06:.0f}" fill="{loza}"/><circle cx="{cx}" cy="{cy}" r="{r * .95:.0f}" fill="{crema_}"/><circle cx="{cx}" cy="{cy}" r="{r * .9:.0f}" fill="{cafe}"/>')


def dib_cosecha():
    s = '<path d="M60,790C250,700 330,560 470,450S720,250 840,90" fill="none" stroke="#8A6A45" stroke-width="18" stroke-linecap="round"/>'
    for x, y, lg, a, c in ((250, 652, 350, -62, "#4E8A5C"), (262, 648, 330, 128, "#3C7349"), (470, 450, 360, -70, "#5B9868"), (478, 446, 350, 118, "#457F53"),
                           (662, 292, 300, -66, "#4E8A5C"), (668, 286, 280, 112, "#5B9868"), (838, 92, 190, 36, "#6BA677")):
        s += hoja(x, y, lg, a, color=c, nervio="#A9CBA6")
    for x, y, r, c, luz in ((232, 700, 50, "#B5402F", "#E08A76"), (318, 640, 46, "#C6523C", "#E99C87"), (266, 610, 40, "#8C9A3E", "#C0CB7C"), (446, 506, 50, "#B5402F", "#E08A76"),
                            (526, 452, 48, "#A5352A", "#D9796A"), (452, 416, 42, "#D0823C", "#EDB47E"), (640, 338, 46, "#C6523C", "#E99C87"), (706, 280, 42, "#8C9A3E", "#C0CB7C")):
        s += cereza(x, y, r, c, luz)
    return 940, 900, f'<g transform="translate(92 112) scale(.86)">{s}</g>'


def dib_beneficio():
    s = hoja(560, 180, 330, 62, color="#86975A", nervio="#C6D09F") + hoja(540, 170, 260, -20, color="#75874A", nervio="#C6D09F")
    s += '<path d="M470,210C500,150 520,110 560,40" fill="none" stroke="#3B461D" stroke-width="20" stroke-linecap="round"/>'
    s += '<circle cx="440" cy="500" r="320" fill="#A63A2B"/><circle cx="440" cy="500" r="282" fill="#E9B79A"/><circle cx="440" cy="500" r="262" fill="#F4DCC0"/>'
    for lado in (-1, 1):
        s += f'<g transform="translate({440 + lado * 104} 500)"><ellipse cx="0" cy="0" rx="92" ry="196" fill="#D9C08A"/><ellipse cx="0" cy="0" rx="78" ry="180" fill="#A9B07A"/>'
        s += f'<path d="M{lado * 4},-168C{lado * -34},-70 {lado * 40},50 {lado * 2},168" fill="none" stroke="#5F6A38" stroke-width="13" stroke-linecap="round"/></g>'
    s += '<path d="M172,420A290,290 0 0 1 300,238" fill="none" stroke="#D9796A" stroke-width="18" stroke-linecap="round"/>'
    s += grano(120, 800, 62, 20, color="#A9B07A", surco="#5F6A38", brillo="#D3D8AE") + grano(790, 780, 54, -35, color="#A9B07A", surco="#5F6A38", brillo="#D3D8AE")
    return 900, 900, f'<g transform="translate(20 70) scale(.93)">{s}</g>'


def dib_catacion():
    s = ""
    for x, y, c, k in ((250, 250, "#8A5A2C", "#B98A50"), (640, 250, "#5A3319", "#8C5A31"), (250, 640, "#3A2012", "#6B4226")):
        s += f'<circle cx="{x}" cy="{y}" r="176" fill="#5D4718"/><circle cx="{x - 6}" cy="{y - 8}" r="172" fill="#FBF6EE"/><circle cx="{x - 6}" cy="{y - 8}" r="152" fill="{k}"/><circle cx="{x - 6}" cy="{y - 8}" r="142" fill="{c}"/>'
        s += f'<path d="M{x - 110},{y - 40}A112,112 0 0 1 {x - 30},{y - 114}" fill="none" stroke="{k}" stroke-width="9" stroke-linecap="round"/>'
    s += '<g transform="translate(610 560) rotate(-38) scale(.82)"><rect x="-15" y="60" width="30" height="330" rx="15" fill="#E2CDA6"/><ellipse cx="0" cy="-10" rx="82" ry="104" fill="#F1E5D3"/><ellipse cx="0" cy="-14" rx="60" ry="80" fill="#6B4226"/><path d="M-34,-40A46,60 0 0 1 4,-74" fill="none" stroke="#B98A50" stroke-width="8" stroke-linecap="round"/></g>'
    return 900, 900, s


def dib_tueste():
    s = ""
    tonos = ["#6E8F5C", "#8F9A55", "#B99A4E", "#C98D4C", "#6B3F22", "#42271A", "#1F130D"]
    surcos = ["#42603A", "#5C6630", "#7C6127", "#8B5528", "#3F2413", "#22130B", "#4A3122"]
    luces = ["#A3BF93", "#BCC58A", "#DEC585", "#EBBC85", "#9A6A48", "#6E4A33", "#4A3122"]
    for i, (x, y, r, a) in enumerate(((120, 130, 92, -20), (330, 215, 102, 25), (560, 170, 108, -35), (770, 290, 112, 15), (590, 470, 120, -15), (330, 560, 128, 30), (620, 750, 138, -22))):
        s += grano(x, y, r, a, color=tonos[i], surco=surcos[i], brillo=luces[i])
    return 900, 900, s


def dib_extraccion():
    s = '<path d="M180,90L640,90L470,372L350,372Z" fill="#F1E5D3"/><path d="M150,70h520v34h-520z" fill="#FBF6EE"/><path d="M204,130L616,130L584,184L236,184Z" fill="#3A2012"/>'
    s += "".join(f'<path d="M{a},204L{b},360" stroke="#D5C1A4" stroke-width="9" stroke-linecap="round"/>' for a, b in ((276, 366), (342, 391), (410, 410), (478, 429), (544, 454)))
    s += '<path d="M648,128C760,120 770,270 590,262" fill="none" stroke="#FBF6EE" stroke-width="30" stroke-linecap="round"/>'
    s += '<rect x="270" y="372" width="280" height="30" rx="8" fill="#FBF6EE"/>'
    s += '<path d="M410,420C432,456 440,470 440,486A30,30 0 0 1 380,486C380,470 388,456 410,420Z" fill="#2A170D"/>'
    s += '<path d="M290,540L530,540L600,790Q612,846 560,850L260,850Q208,846 220,790Z" fill="#A98664"/><path d="M251,684L569,684L600,790Q612,846 560,850L260,850Q208,846 220,790Z" fill="#2A170D"/>'
    s += '<rect x="276" y="520" width="268" height="30" rx="10" fill="#F1E5D3"/><path d="M566,590C700,590 720,760 612,770" fill="none" stroke="#F1E5D3" stroke-width="24" stroke-linecap="round"/>'
    s += '<path d="M262,700L240,786" stroke="#7A5236" stroke-width="11" stroke-linecap="round"/><path d="M330,684a18,18 0 0 1 36,0M400,684a24,24 0 0 1 48,0" fill="#6B4226"/>'
    return 820, 870, s


def dib_taza():
    s = vapor(330, 300, 250, "#8C6D58", 15) + vapor(440, 280, 270, "#A88C78", 15) + vapor(550, 300, 250, "#8C6D58", 15)
    s += '<ellipse cx="440" cy="790" rx="390" ry="46" fill="#D5C1A4"/><ellipse cx="440" cy="776" rx="390" ry="44" fill="#F1E5D3"/><ellipse cx="440" cy="770" rx="230" ry="22" fill="#D5C1A4"/>'
    s += '<path d="M690,430C860,400 870,640 640,640" fill="none" stroke="#FBF6EE" stroke-width="40" stroke-linecap="round"/>'
    s += '<path d="M170,370L710,370C710,600 620,770 440,770S170,600 170,370Z" fill="#FBF6EE"/><path d="M640,370L710,370C710,600 620,770 440,770C570,740 640,580 640,370Z" fill="#E6D6BF"/>'
    s += '<ellipse cx="440" cy="372" rx="270" ry="52" fill="#FFFDF9"/><ellipse cx="440" cy="376" rx="244" ry="40" fill="#8C5A31"/><ellipse cx="440" cy="380" rx="226" ry="33" fill="#3A2012"/>'
    s += grano(100, 830, 40, 25, color="#7A4E30", surco="#3A2012", brillo="#B07A45") + grano(800, 836, 36, -30, color="#7A4E30", surco="#3A2012", brillo="#B07A45")
    return 880, 880, s


def dib_receta():
    s = '<path d="M190,170L640,170L680,800Q682,840 640,840L190,840Q148,840 150,800Z" fill="#8B5E38"/><path d="M640,170L680,800Q682,840 640,840L590,840L600,170Z" fill="#6E4728"/>'
    s += '<path d="M190,170L206,70L624,70L640,170Z" fill="#A3744A"/><path d="M206,70h418v30h-418z" fill="#5A3A20"/><path d="M190,170h450" stroke="#5A3A20" stroke-width="6"/>'
    s += '<rect x="224" y="300" width="350" height="400" rx="12" fill="#F4EBDD"/><rect x="242" y="318" width="314" height="364" rx="6" fill="none" stroke="#B07A45" stroke-width="4"/>'
    s += grano(399, 430, 78, -25, color="#6B4226", surco="#2E1C12", brillo="#B07A45")
    s += '<path d="M288,552h222M308,590h182" stroke="#2E1C12" stroke-width="12" stroke-linecap="round"/><path d="M330,632h138" stroke="#2F7D4C" stroke-width="12" stroke-linecap="round"/>'
    s += "".join(grano(x, y, r, a, color="#5A3A24", surco="#1A110C", brillo="#93694A") for x, y, r, a in ((90, 826, 44, 20), (740, 820, 50, -28), (800, 740, 36, 40), (40, 750, 32, -50)))
    return 860, 880, s


DIBUJOS = [dib_cosecha, dib_beneficio, dib_catacion, dib_tueste, dib_extraccion, dib_taza, dib_receta]


def svg(w, h, dentro, aria, estilo=""):
    s = f'<svg aria-label="{aria}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="width:{w}px;height:{h}px;{estilo}">{dentro}</svg>'
    assert len(s) < 52_000, (aria, len(s))
    return s


# ------------------------------------------------------------------ mapa
_geo = gpd.read_file(RAIZ / "data/raw/inegi_mg/mgem_30_veracruz.geojson")[["cvegeo", "geometry"]].to_crs(6372)
_geo["cvegeo"] = _geo.cvegeo.astype(int)


def mapa(alto, color_de, fondo, borde, tolerancia=900, grosor=1.4):
    """Dibuja los 212 municipios. color_de recibe la clave y devuelve un color, o None si no es cafetalero."""
    g = _geo.copy()
    g["geometry"] = g.geometry.simplify(tolerancia)
    x0, y0, x1, y1 = g.total_bounds
    e = alto / (y1 - y0)
    capas = {}
    for cve, geo in zip(g.cvegeo, g.geometry):
        d = ""
        for pol in getattr(geo, "geoms", [geo]):
            if pol.area > 4e6:
                pts = [(round((x - x0) * e), round((y1 - y) * e)) for x, y in pol.exterior.coords]
                d += f"M{pts[0][0]},{pts[0][1]}l" + " ".join(f"{b[0] - a[0]},{b[1] - a[1]}" for a, b in zip(pts, pts[1:])) + "z"
        capas.setdefault(color_de(cve) or fondo, []).append(d)
    orden = sorted(capas, key=lambda c: c != fondo)
    trazos = "".join(f'<path d="{"".join(capas[c])}" fill="{c}" stroke="{borde}" stroke-width="{grosor}" stroke-linejoin="round"/>' for c in orden)
    pos = {c: ((p.x - x0) * e, (y1 - p.y) * e) for c, p in zip(g.cvegeo, g.geometry.representative_point())}
    return round((x1 - x0) * e), trazos, pos


# ------------------------------------------------------------------ gráficas
def marca(x, y, r, forma="circulo"):
    """Contorno de un marcador, para juntar muchos en un solo trazo."""
    if forma == "circulo":
        return f"M{x - r:.1f},{y:.1f}a{r},{r} 0 1 0 {2 * r},0a{r},{r} 0 1 0 {-2 * r},0z"
    if forma == "cuadro":
        k = r * .9
        return f"M{x - k:.1f},{y - k:.1f}h{2 * k:.1f}v{2 * k:.1f}h{-2 * k:.1f}z"
    return f"M{x:.1f},{y - r * 1.2:.1f}l{r * 1.15:.1f},{r * 2.05:.1f}h{-2.3 * r:.1f}z"


class Grafica:
    """Lienzo con ejes. Lo que se dibuja va en un SVG; las etiquetas, en párrafos encima."""

    def __init__(self, w, h, xlim=(0, 1), ylim=(0, 1), izq=70, der=30, arr=30, aba=60, fondo=LECHE, tinta=TINTA, gris=GRIS, raya=RAYA, eje=EJE):
        self.w, self.h, self.xl, self.yl = w, h, xlim, ylim
        self.izq, self.der, self.arr, self.aba = izq, der, arr, aba
        self.fondo, self.tinta, self.gris, self.raya, self.eje = fondo, tinta, gris, raya, eje
        self.d, self.tx = "", []

    def x(self, v):
        return self.izq + (v - self.xl[0]) / (self.xl[1] - self.xl[0]) * (self.w - self.izq - self.der)

    def y(self, v):
        return self.h - self.aba - (v - self.yl[0]) / (self.yl[1] - self.yl[0]) * (self.h - self.arr - self.aba)

    def texto(self, px, py, s, clase="ej", alinea="left", ancho=400, color=None):
        """(px, py) es el punto de anclaje en pixeles; el texto queda centrado en lo vertical."""
        izq = px if alinea == "left" else px - ancho / 2 if alinea == "center" else px - ancho
        lineas, alto = s.count("<br>") + 1, {"ej": 32, "et": 38, "gran": 76, "mono": 34}[clase.split()[0]]
        c = f";color:{color}" if color else ""
        self.tx.append(f'<p class="l {clase}" style="left:{izq:.0f}px;top:{py - lineas * alto / 2:.0f}px;width:{ancho:.0f}px;text-align:{alinea}{c}">{s}</p>')
        return self

    def reja_y(self, vals, fmt="{:g}", base=None, ancho=160):
        for v in vals:
            c = self.eje if v == base else self.raya
            self.d += f'<line x1="{self.izq}" x2="{self.w - self.der}" y1="{self.y(v):.0f}" y2="{self.y(v):.0f}" stroke="{c}" stroke-width="2"/>'
            self.texto(self.izq - 14, self.y(v), fmt.format(v).replace("-", "−"), "ej", "right", ancho)
        return self

    def reja_x(self, vals, fmt="{:g}", base=None, linea=True, ancho=120):
        for v in vals:
            if linea:
                c = self.eje if v == base else self.raya
                self.d += f'<line y1="{self.arr}" y2="{self.h - self.aba}" x1="{self.x(v):.0f}" x2="{self.x(v):.0f}" stroke="{c}" stroke-width="2"/>'
            self.texto(self.x(v), self.h - self.aba + 26, fmt.format(v).replace("-", "−"), "ej", "center", ancho)
        return self

    def linea(self, xs, ys, color, grosor=5, raya=""):
        pts = " ".join(f"{self.x(a):.1f},{self.y(b):.1f}" for a, b in zip(xs, ys))
        guion = f' stroke-dasharray="{raya}"' if raya else ""
        self.d += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{grosor}" stroke-linejoin="round" stroke-linecap="round"{guion}/>'
        return self

    def puntos(self, xs, ys, color, r=9, forma="circulo", opacidad=1, borde=None):
        d = "".join(marca(self.x(a), self.y(b), r, forma) for a, b in zip(xs, ys))
        self.d += f'<path d="{d}" fill="{color}" fill-opacity="{opacidad}" stroke="{borde or self.fondo}" stroke-width="2"/>'
        return self

    def rect(self, x0, y0, x1, y1, color, rx=3, extra=""):
        """Rectángulo en pixeles."""
        self.d += f'<rect x="{min(x0, x1):.1f}" y="{min(y0, y1):.1f}" width="{abs(x1 - x0):.1f}" height="{abs(y1 - y0):.1f}" rx="{rx}" fill="{color}" {extra}/>'
        return self

    def vertical(self, v, color, raya="10 8", grosor=3):
        self.d += f'<line y1="{self.arr}" y2="{self.h - self.aba}" x1="{self.x(v):.0f}" x2="{self.x(v):.0f}" stroke="{color}" stroke-width="{grosor}" stroke-dasharray="{raya}"/>'
        return self

    def horizontal(self, v, color, raya="10 8", grosor=3):
        self.d += f'<line x1="{self.izq}" x2="{self.w - self.der}" y1="{self.y(v):.0f}" y2="{self.y(v):.0f}" stroke="{color}" stroke-width="{grosor}" stroke-dasharray="{raya}"/>'
        return self

    def html(self, aria):
        capas = [self.tx[i:i + 20] for i in range(0, len(self.tx), 20)]
        textos = "".join(f'<div class="capa" style="width:{self.w}px;height:{self.h}px">{"".join(c)}</div>' for c in capas)
        return f'<div class="g" style="width:{self.w}px;height:{self.h}px">{svg(self.w, self.h, self.d, aria, "position:absolute;left:0px;top:0px")}{textos}</div>'


def barras(filas, ancho, alto_fila, x0, escala, aria, grosor=40, vertical=None, tinta=TINTA, fondo=LECHE):
    """Barras horizontales: (etiqueta, valor, texto del valor, color)."""
    arr = 48 if vertical else 0
    g = Grafica(ancho, round(arr + len(filas) * alto_fila), izq=x0, der=0, arr=arr, aba=0, fondo=fondo, tinta=tinta)
    if vertical:
        v, rotulo = vertical
        g.d += f'<line x1="{x0 + v * escala:.0f}" x2="{x0 + v * escala:.0f}" y1="{arr - 8}" y2="{g.h}" stroke="{tinta}" stroke-width="3" stroke-dasharray="10 8"/>'
        g.texto(x0 + v * escala, 18, rotulo, "ej", "center", 420)
    for i, (et, v, val, col) in enumerate(filas):
        y = arr + (i + .5) * alto_fila
        g.rect(x0, y - grosor / 2, x0 + max(v * escala, 3), y + grosor / 2, col)
        g.texto(x0 - 20, y, et, "et", "right", x0 - 20, tinta)
        g.texto(x0 + v * escala + 16, y, val, "et fuerte", "left", 260, tinta)
    return g.html(aria)


# ------------------------------------------------------------------ código
PALABRAS = {"py": r"def|return|for|in|if|else|with|as|try|except|raise|and|not|or|assert|import|from|None|True|False|lambda",
            "R": r"function|if|else|for|in|return|TRUE|FALSE|NULL|NA"}


def colorea(linea, leng):
    """Colorea una línea de código. Solo usa color y negrita, que es lo que admite la presentación en línea."""
    comentario = ""
    m = re.search(r"(?:^|(?<=\s))#.*$", linea)
    if m:
        linea, comentario = linea[:m.start()], linea[m.start():]
    sangria = len(linea) - len(linea.lstrip(" "))
    patron = re.compile(rf'(?P<s>[frb]?"[^"]*"|\'[^\']*\')|(?P<k>\b(?:{PALABRAS[leng]})\b)|(?P<f>[A-Za-z_][\w.]*(?=\())|(?P<n>(?<![\w.])\d+(?:\.\d+)?\b)')
    sal, i, txt = "", 0, linea.lstrip(" ")
    esc = lambda s: re.sub(" {2,}", lambda q: "&nbsp;" * len(q.group()), html.escape(s, quote=False))      # noqa: E731
    for q in patron.finditer(txt):
        sal += esc(txt[i:q.start()]) + f'<span class="c{q.lastgroup}">{esc(q.group())}</span>'
        i = q.end()
    sal += esc(txt[i:])
    if comentario:
        sal += f'<span class="cc">{esc(comentario)}</span>'
    return "&nbsp;" * sangria + sal


def codigo(ruta, texto, clase=""):
    """Bloque de código. Comprueba que cada tramo exista de verdad en el script; un renglón con … marca lo que se omitió.
    Los renglones largos se parten para que quepan; no se cambia nada más."""
    fuente = re.sub(r"[\s#]", "", (RAIZ / "scripts" / ruta).read_text(encoding="utf-8"))
    texto = texto.strip("\n")
    for tramo in re.split(r"^\s*…\s*$", texto, flags=re.M):
        limpio = re.sub(r"[\s#]", "", tramo)
        assert limpio in fuente, (ruta, tramo[:300])
    leng = "R" if ruta.endswith(".R") else "py"
    lineas = texto.split("\n")
    largo = max(map(len, lineas))
    tope = ((1620 if "ancho" in clase else 1050) / (16.8 if "grande" in clase else 14.4))
    assert largo <= tope, (ruta, tope, largo, max(lineas, key=len))
    cuerpo = "".join(f"<p>{colorea(x, leng) if x.strip() else '&nbsp;'}</p>" for x in lineas)
    return f'<div class="cod {clase}"><div class="lineas">{cuerpo}</div></div>'


# ------------------------------------------------------------------ estilos
CSS = f"""
section {{ padding: 78px 110px 128px; background: {LECHE}; color: {TINTA}; font-family: 'Work Sans', Arial, sans-serif; display: flex; flex-direction: column; }}
h1, h2, h3, .cifra, .num {{ font-family: 'Bitter', Georgia, serif; }}
h1 {{ font-size: 168px; font-weight: 800; line-height: 0.98; }}
h2 {{ font-size: 58px; font-weight: 700; line-height: 1.14; color: {ESPRESSO}; }}
h3 {{ font-size: 38px; font-weight: 700; line-height: 1.2; }}
p {{ font-size: 30px; line-height: 1.4; }}
.tec {{ font-size: 28px; font-weight: 500; line-height: 1.3; color: {CAFE}; margin-top: 14px; }}
.cuerpo {{ display: flex; flex: 1; align-items: center; justify-content: space-between; gap: 64px; margin-top: 30px; }}
.abajo {{ display: flex; flex-direction: column; flex: 1; justify-content: space-evenly; align-items: center; margin-top: 24px; }}
.lado {{ display: flex; flex-direction: column; gap: 40px; width: 500px; }}
.texto {{ font-size: 32px; line-height: 1.42; color: {GRIS}; }}
.texto b {{ color: {TINTA}; font-weight: 600; }}
.cifra {{ font-size: 124px; font-weight: 800; line-height: 1; color: {CAFE}; white-space: nowrap; }}
.cifra.media {{ font-size: 84px; }}
.cifra.mala {{ color: {CEREZA}; }}
.cifra.buena {{ color: {HOJA}; }}
.pie {{ font-size: 28px; line-height: 1.35; color: {GRIS}; margin-top: 8px; }}
.tit {{ font-size: 28px; font-weight: 600; line-height: 1.3; margin-bottom: 18px; }}
.simple {{ background: {CREMA}; border-radius: 14px; padding: 32px 36px 36px; display: flex; flex-direction: column; gap: 14px; }}
.simple .cab {{ display: flex; align-items: center; gap: 14px; }}
.simple .cab p {{ font-family: 'Bitter', Georgia, serif; font-size: 32px; font-weight: 700; line-height: 1.2; color: {HOJA_OSC}; }}
.simple .dice {{ font-size: 30px; line-height: 1.42; color: {TINTA}; }}
.simple.ancha {{ flex-direction: row; align-items: center; gap: 44px; padding: 26px 40px; align-self: stretch; }}
.simple.ancha .cab {{ width: 220px; }}
.simple.ancha .dice {{ width: 1356px; }}
.pieza {{ position: absolute; left: 110px; bottom: 42px; width: 1700px; height: 40px; display: flex; align-items: center; justify-content: space-between; }}
.pieza p {{ font-size: 24px; line-height: 40px; color: {GRIS}; white-space: nowrap; }}
.pieza .izq {{ display: flex; align-items: center; gap: 22px; }}
.pieza a {{ color: {GRIS}; }}
.g {{ position: relative; }}
.capa {{ position: absolute; left: 0px; top: 0px; }}
.l {{ position: absolute; white-space: nowrap; color: {TINTA}; }}
.l.ej {{ font-size: 24px; line-height: 32px; color: {GRIS}; }}
.l.et {{ font-size: 28px; line-height: 38px; }}
.l.mono {{ font-family: 'JetBrains Mono', Consolas, monospace; font-size: 25px; line-height: 34px; }}
.l.gran {{ font-family: 'Bitter', Georgia, serif; font-size: 72px; line-height: 76px; font-weight: 800; }}
.l.fuerte {{ font-weight: 600; }}

.oscura {{ background: {ESPRESSO}; color: {CREMA}; }}
.oscura h2 {{ color: {LECHE}; }}
.oscura .tec {{ color: #D9A873; }}
.oscura .texto {{ color: #CDBCA5; }}
.oscura .texto b {{ color: {LECHE}; }}
.oscura .pieza p, .oscura .pieza a {{ color: #B5A28D; }}
.oscura .simple {{ background: {TOSTADO}; }}
.oscura .simple .cab p {{ color: #B4CDA1; }}
.oscura .simple .dice {{ color: {CREMA}; }}
.oscura .cifra {{ color: #E3B27E; }}
.oscura .pie {{ color: #CDBCA5; }}

.cod {{ background: #271810; border-radius: 14px; width: 1130px; display: flex; flex-direction: column; }}
.lineas {{ margin: 32px 40px; display: flex; flex-direction: column; }}
.cod p {{ font-family: 'JetBrains Mono', Consolas, monospace; font-size: 24px; line-height: 37px; color: {CREMA}; white-space: nowrap; }}
.cod.ancho {{ width: 1700px; }}
.cod.grande p {{ font-size: 28px; line-height: 46px; }}
.cs {{ color: #B4CDA1; }}
.ck {{ color: #E8AE6C; font-weight: 700; }}
.cf {{ color: #F3D9B1; font-weight: 500; }}
.cn {{ color: #F09E80; }}
.cc {{ color: #AD9782; }}

.portada h1 {{ margin-top: 70px; color: {LECHE}; }}
.portada .sub {{ font-family: 'Bitter', Georgia, serif; font-size: 50px; font-weight: 500; line-height: 1.25; width: 760px; margin-top: 36px; color: #E3B27E; }}
.portada .datos {{ margin-top: auto; }}
.portada .datos p {{ font-size: 28px; line-height: 1.5; color: #CDBCA5; }}
.portada .datos .autor {{ font-size: 36px; font-weight: 600; color: {LECHE}; }}

.capitulo h1 {{ font-size: 150px; color: {LECHE}; }}
.capitulo .num {{ font-size: 60px; font-weight: 700; line-height: 1; color: {LECHE}; margin-top: 170px; margin-bottom: 28px; }}
.capitulo .ciencia {{ font-family: 'Bitter', Georgia, serif; font-size: 50px; font-weight: 600; line-height: 1.2; color: {LECHE}; margin-top: 26px; width: 860px; }}
.capitulo .que {{ font-size: 34px; line-height: 1.45; color: {CREMA}; margin-top: 40px; width: 760px; }}
.capitulo .pieza p, .capitulo .pieza a {{ color: {CREMA}; }}

.pasos {{ display: flex; align-items: flex-start; justify-content: space-between; margin-top: 190px; }}
.paso {{ width: 226px; display: flex; flex-direction: column; gap: 14px; align-items: center; text-align: center; }}
.paso h3 {{ font-size: 34px; margin-top: 16px; }}
.paso p {{ font-size: 26px; line-height: 1.32; color: {GRIS}; }}
.ley {{ display: flex; align-items: center; gap: 14px; margin-bottom: 14px; }}
.ley p {{ font-size: 26px; line-height: 1.3; color: {GRIS}; margin-right: 30px; white-space: nowrap; }}
.ficha {{ width: 1120px; background: #271810; border-radius: 14px; display: flex; flex-direction: column; }}
.campo {{ display: flex; gap: 34px; margin: 16px 40px; }}
.campo .llave {{ font-family: 'JetBrains Mono', Consolas, monospace; font-size: 26px; width: 300px; color: #E8AE6C; }}
.campo .valor {{ font-family: 'JetBrains Mono', Consolas, monospace; font-size: 26px; width: 700px; color: {CREMA}; }}
.factores {{ display: flex; flex: 1; gap: 50px; align-items: center; justify-content: space-between; margin-top: 20px; }}
.bloque {{ width: 530px; display: flex; flex-direction: column; gap: 20px; align-self: center; }}
.bloque h3 {{ color: {CAFE}; }}
.factor {{ background: {CREMA}; border-radius: 12px; padding: 28px 30px; }}
.factor .nom {{ font-size: 32px; font-weight: 600; line-height: 1.25; }}
.factor .por {{ font-size: 25px; line-height: 1.35; color: {GRIS}; margin-top: 8px; }}
.ecuacion {{ display: flex; align-items: flex-start; justify-content: space-between; align-self: stretch; }}
.termino {{ display: flex; flex-direction: column; gap: 22px; width: 300px; }}
.termino .sim {{ font-family: 'Bitter', Georgia, serif; font-size: 54px; font-weight: 700; line-height: 1.2; white-space: nowrap; }}
.termino .por {{ font-size: 28px; line-height: 1.4; color: {GRIS}; }}
.signo {{ font-family: 'Bitter', Georgia, serif; font-size: 54px; font-weight: 500; line-height: 1.2; color: {CARAMELO}; }}
.ligas {{ display: flex; flex-direction: column; gap: 26px; margin-top: 56px; }}
.ligas p {{ font-size: 34px; line-height: 1.3; color: {CREMA}; }}
.ligas a {{ color: #E3B27E; }}
.dos {{ display: flex; gap: 90px; }}

table {{ font-size: 29px; color: {TINTA}; }}
th {{ color: {CAFE}; text-align: left; font-weight: 600; }}
td, th {{ padding: 17px 18px; }}

.renglones {{ display: flex; flex-direction: column; flex: 1; justify-content: space-evenly; margin-top: 30px; }}
.renglon {{ display: flex; align-items: center; gap: 48px; }}
.renglon .rot {{ width: 330px; font-family: 'Bitter', Georgia, serif; font-size: 40px; font-weight: 700; line-height: 1.2; color: {CAFE}; }}
.renglon .que {{ width: 1290px; font-size: 38px; line-height: 1.38; }}
.oscura .renglon .rot {{ color: #E3B27E; }}
.renglon .num {{ width: 110px; font-size: 120px; font-weight: 800; line-height: 1; color: {CARAMELO}; }}
.renglon .cont {{ width: 1480px; }}
.renglon .cont h3 {{ font-size: 50px; }}
.renglon .cont .texto {{ margin-top: 10px; }}
.rejilla {{ display: flex; flex-wrap: wrap; gap: 40px 60px; align-content: space-evenly; flex: 1; margin-top: 30px; }}
.celda {{ width: 506px; }}
.celda.mitad {{ width: 806px; }}
.celda h3 {{ color: {CAFE}; }}
.celda .texto {{ margin-top: 10px; font-size: 30px; }}
.oscura .celda h3 {{ color: #E3B27E; }}
.tipo {{ display: flex; align-items: center; gap: 28px; }}
.tipos {{ display: flex; flex-direction: column; gap: 46px; width: 760px; }}
.tipo .que {{ width: 660px; }}
"""

VISTA = """* { margin: 0 } @page { size: 1920px 1080px; margin: 0 } html { -webkit-print-color-adjust: exact } body { font: 32px/1.2 sans-serif }
body > section { width: 1920px; height: 1080px; overflow: hidden; box-sizing: border-box; position: relative; isolation: isolate; break-after: page } aside { display: none }
section > .fondo { z-index: -1 } .cuerpo, .abajo, .renglones, .rejilla { min-height: 0 } .cuerpo > *, .renglon > *, .cab > *, .tipo > * { flex-shrink: 0 }
svg { display: block } a { text-decoration: none }
table { width: 100%; border-spacing: 0; border: solid #24170F33; border-width: 2px 0 0 } td, th { border-bottom: 2px solid #24170F22 } * { animation: none !important }"""
