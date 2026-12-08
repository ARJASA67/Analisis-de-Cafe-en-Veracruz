"""Colores, letra y tamaño de las figuras de la Fase 6. Ancho de 16 cm, que es el de la página de Word."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

SAL = Path(__file__).resolve().parents[2] / "outputs/fase6/figuras"
SAL.mkdir(parents=True, exist_ok=True)

CM = 1 / 2.54
TINTA, GRIS, REJ = "#1f2328", "#5f6670", "#e3e6ea"
AZUL, NARANJA = "#2a78d6", "#d9622b"
TIP = {"Zona alta central": "#008a5e", "Tierra baja tecnificada": "#d98e00",
       "Sierra indígena de bajo manejo": "#8c4fa8"}
TIP_N = dict(zip((1, 2, 3), TIP))
MARCA = dict(zip(TIP, ("o", "^", "s")))
SEQ = LinearSegmentedColormap.from_list("azul", ["#dbe8f8", "#7fb0ea", "#2a78d6", "#123f7a"])
SEQ_R = LinearSegmentedColormap.from_list("naranja", ["#fbe6da", "#f0a883", "#d9622b", "#7d2f0d"])
plt.rcParams.update({
    "font.family": "Arial", "font.size": 8.5, "axes.titlesize": 9, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "legend.frameon": False, "axes.edgecolor": "#b8bec6", "axes.linewidth": .7,
    "text.color": TINTA, "axes.labelcolor": TINTA, "axes.titlecolor": TINTA, "xtick.color": GRIS,
    "ytick.color": GRIS, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": REJ, "grid.linewidth": .6, "axes.axisbelow": True, "lines.linewidth": 1.6,
    "axes.unicode_minus": True, "savefig.dpi": 300})
miles = FuncFormatter(lambda v, _: f"{v:,.0f}")


def lienzo(filas=1, cols=1, alto=7.0, **k):
    return plt.subplots(filas, cols, figsize=(16 * CM, alto * CM), layout="constrained", **k)


def guarda(fig, nombre):
    fig.savefig(SAL / f"rep_{nombre}.png")
    plt.close(fig)
    print("rep_" + nombre)
