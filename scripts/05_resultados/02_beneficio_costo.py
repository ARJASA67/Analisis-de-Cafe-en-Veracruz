"""
Fase 5. Beneficio/costo de las medidas del plan de acción (PRD, sección 7).

Lee las salidas de la Fase 4 y los costos de docs/referencias/COSTOS_FASE_5.md
(escritos abajo como parámetros, cada uno con su fuente) y escribe en
outputs/fase5/:
  - parametros_costos.csv          cada costo y efecto: valor original, año, pesos de 2025, fuente
  - bc_medidas.csv                 beneficio/costo por medida, tipología, escenario y horizonte
  - bc_sensibilidad.csv            precio, tasa, punto de partida y riesgo evitado
  - bc_equilibrio.csv              qué tendría que pasar para que cada medida llegue a 1
  - plan_accion.csv                cobertura, costo total y beneficio anual
  - municipios_prioritarios.csv    99 municipios con sus indicadores por medida
  - precios_brecha.csv             parte del precio internacional que llega al productor
  - beneficio_costo_resumen.json
  - figuras/fig_01_bc_medidas.png, fig_02_precio_productor.png

Convención (la misma para todas las medidas)
  Beneficio = valor presente del café cereza adicional (o del sobreprecio) a
              precio medio rural, menos su costo de cosecha.
  Costo     = valor presente de la inversión más el mantenimiento que exige la
              cosecha adicional (fertilizante, podas, limpias).
  Pesos de 2025, tasa real de 10% (G9), base 2019-2025 (G8). La inversión se
  paga en el año 0; los beneficios empiezan en el año 1. La mano de obra
  familiar se cuenta a su costo, igual que en las fuentes.
  Las dos líneas de pérdida (crónica y mala cosecha) no se suman (G12).
  La cosecha que salva la alerta también descuenta su costo de cosecha. El seguro
  no: paga sobre el valor asegurado.

Escenarios: bajo (costo alto y efecto bajo), medio, alto (costo bajo y efecto alto).

Uso: python scripts/05_resultados/02_beneficio_costo.py   (unos 5 s)
"""
import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import statsmodels.api as sm

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
PROC = RAIZ / "data/processed"
OUT4 = RAIZ / "outputs/fase4"
DASH = RAIZ / "outputs/dashboards"
SAL = RAIZ / "outputs/fase5"
FIG = SAL / "figuras"
FIG.mkdir(parents=True, exist_ok=True)

TASA = 0.10
HORIZONTES = (5, 10, 15)
ESC = ("bajo", "medio", "alto")
TIPS = {1: "Zona alta central", 2: "Tierra baja tecnificada", 3: "Sierra indígena de bajo manejo"}
OPTIMO_TMAX = 22.7          # FASE_4, sección 11
CEREZA_POR_QQ = 245.0       # kg de cereza por quintal de 57.5 kg de pergamino (FASE_4, 13.1)
CEREZA_A_VERDE = 0.235      # supuesto de FASE_4, 13.1

# ------------------------------------------------------------------ lecturas
mercado = pd.read_csv(PROC / "mercado_anio.csv").set_index("anio")
FACTOR = mercado["mer_factor_pesos_2025"]
base = pd.read_csv(OUT4 / "escenarios_base_municipio.csv", dtype={"cvegeo": str})
cons = pd.read_csv(OUT4 / "consultas_municipios.csv", dtype={"cvegeo": str})
era = pd.read_csv(OUT4 / "escenarios_era5_agregados.csv")
lin2 = pd.read_csv(OUT4 / "escenarios_linea2_mala_cosecha.csv")
dash = pd.read_csv(DASH / "municipios_dashboard.csv", dtype={"cvegeo": str})
panel = pd.read_csv(PROC / "panel_modelado_municipio_anio.csv", dtype={"cvegeo": str})
precios = pd.read_csv(RAIZ / "outputs/fase2/eda/tab_09_precios_reales.csv")


def a2025(valor, anio):
    """Pesos del año a pesos de 2025. Los de 2026 se dejan igual (no hay INPC anual de 2026)."""
    return valor if anio >= 2025 else valor * FACTOR.loc[anio]


# --------------------------------------------------------------- parámetros
PAR = []


def par(clave, valor, anio, unidad, fuente, nota=""):
    """Registra un parámetro. anio = None si no es dinero."""
    v = valor if anio is None else a2025(valor, anio)
    PAR.append(dict(clave=clave, valor_original=valor, anio_precios=anio, valor_usado=v,
                    unidad=unidad, fuente=fuente, nota=nota))
    return v


F_ROD = "Rodríguez-Padrón et al., 2026"
F_OIC = "OIC, Mexico's Coffee Value Chain, 2024"
F_SADER = "SADER, avance y resultados PSADER, jun. 2026, y reglas de Producción para el Bienestar 2026"
F_CONAFOR = "CONAFOR, reglas de operación 2026 (DOF 16/01/2026)"
F_UG = "Hoffmann et al., 2024 (IFPRI), experimento en Uganda"
F_PAA = "Programa de Aseguramiento Agropecuario, 2.º trimestre de 2020"

# costos de cada kilo adicional
cosecha = par("cosecha_kg", 2.50, 2020, "$/kg de cereza", F_ROD, "19,936/7,974 y 8,111/3,244")
mant = par("mantenimiento_kg", (23629 - 13740) / (7974 - 3244), 2020, "$/kg de cereza adicional", F_ROD,
           "pendiente del costo sin cosecha entre los dos sistemas")
# contraste con la OIC: del quintil 3 al 5 de eficiencia el rendimiento sube 102% y el costo por quintal baja 15%
marg_oic = par("costo_marginal_oic_kg", 1998 * (0.85 * 2.02 - 1) / 1.02 / CEREZA_POR_QQ, 2022,
               "$/kg de cereza adicional", F_OIC, "solo contraste de cosecha + mantenimiento")

# 1. renovación
REN_COSTO = dict(
    bajo=par("renovacion_costo_bajo", 74749, 2025, "$/ha", "FIRA 2025 en Robles Berlanga, 2025", "Córdoba"),
    medio=par("renovacion_costo_medio", 45660, 2019, "$/ha", "Ayala Montejo et al., 2021", "Huatusco, ciclo 2018-2019"),
    alto=par("renovacion_costo_alto", 33950, 2020, "$/ha", F_ROD, "Ixhuatlán del Café, convencional"))
VAR_GANANCIA = par("variedad_ganancia", np.mean([22.5, 23.2]) / np.mean([17.9, 20.1, 15.2]) - 1, None, "proporción",
                   "López-García et al., 2016, cuadro 2",
                   "kg por planta en 5 cosechas: Colombia Brote Verde y Café contra tres Typica")
VAR_OROAZTECA = par("variedad_oro_azteca", 17.1 / np.mean([17.9, 20.1, 15.2]) - 1, None, "proporción",
                    "López-García et al., 2016, cuadro 2", "Oro Azteca contra tres Typica; no se usa en el escenario medio")
REND_IXH = par("rend_renovado_sombra", 3.244, None, "t/ha", F_ROD, "orgánico bajo sombra; tres productores")
PARTIDA = par("partida_relativa", 3.5 / 7.56, None, "proporción", F_OIC,
              "percentil 25 entre mediana del rendimiento; es el cafetal que conviene renovar")
RAMPA = [0, 0, .60, .70, .80, .90] + [1.0] * 9      # años 1 a 15 (convencional, Rodríguez-Padrón et al.)

# 2. sombra
PFC2 = 15800 + 1500
ARBOL = PFC2 / 550
SOM_COSTO = dict(
    bajo=par("sombra_costo_bajo", PFC2 + 10000 / 5 + 5800 + 800, 2026, "$/ha", F_CONAFOR,
             "PFC.2 (550 árboles/ha) + constancia en 5 ha + cultivo PFC.3"),
    medio=par("sombra_costo_medio", PFC2 + 10000 / 10, 2026, "$/ha", F_CONAFOR, "PFC.2 + constancia en 10 ha"),
    alto=par("sombra_costo_alto", ARBOL * 208, 2026, "$/ha", F_CONAFOR,
             "costo por árbol de PFC.2 por 208 árboles/ha (Inga a 8 x 6 m, López-García et al., 2016)"))
SOM_F = dict(bajo=par("sombra_fraccion_bajo", .20, None, "proporción", "Metaanálisis Frontiers in Climate, 2025", "OR 0.80"),
             medio=par("sombra_fraccion_medio", .33, None, "proporción", "Metaanálisis Frontiers in Climate, 2025", "OR 0.67"),
             alto=par("sombra_fraccion_alto", 1.0, None, "proporción", "Cota superior",
                      "la sombra baja de 2 a 4 °C el dosel, más que el +1 °C del escenario"))
SOM_RAMPA = [0, 0, .5, .75] + [1.0] * 11            # supuesto: el dosel tarda 5 años
SIN_SOMBRA = par("sin_sombra_suficiente", .34, None, "proporción", F_OIC, "66% ya tiene más de 40% de sombra")

# 3. asistencia técnica
AST_ANUAL = par("asistencia_anual", 540e6 / 171116, 2026, "$/productor y año", F_SADER,
                "540 millones entre 171,116 productores")
AST_ANIOS = dict(bajo=3, medio=2, alto=1)
AST_EF = dict(bajo=par("asistencia_efecto_bajo", 0.0, None, "proporción", "Duflo et al. (NBER 31368), Ruanda", "sin efecto"),
              medio=par("asistencia_efecto_medio", .041, None, "proporción", F_UG, "HRNS"),
              alto=par("asistencia_efecto_alto", .105, None, "proporción", F_UG, "TechnoServe"))
AST_DEC = par("asistencia_decaimiento", .073, None, "por año", F_UG, "lineal, de Triple Line 2017")

# 4. alerta y seguro
TARIFA = par("seguro_tarifa", 764.1 / 14284.1, None, "prima/suma asegurada", F_PAA, "agrícola, 2.º trimestre de 2019")
PRIMA_PER = par("seguro_prima_perennes", 16742891.6 / 19171.8, 2020, "$/ha", F_PAA, "perennes y otros; sobre todo teca")
SUBS_MAX = par("seguro_subsidio_max", 450, 2020, "$/ha", "Reglas PAA 2020 (DOF)", "20% de la prima, región 1")
DEDUCIBLE = 0.15
TECNICO = par("tecnico_anio", 540e6 / 1216, 2026, "$/técnico y año", F_SADER, "540 millones entre 1,216 técnicos")
ALERTA_TEC = dict(bajo=4, medio=2, alto=1)
ALERTA_F = dict(bajo=.005, medio=.01, alto=.05)      # supuesto sin fuente (nivel C)

# 5. comercialización
COM_GRUPO = par("comercio_apoyo_grupo", 1.5e6, 2026, "$ por grupo", "Reglas de Comercio Justo 2026 (DOF)",
                "tope para café; mínimo 50 productores")
COM_N = dict(bajo=50, medio=100, alto=200)
COM_PREMIO = dict(bajo=par("comercio_premio_bajo", .10, None, "proporción", F_OIC, "cooperativa o exportador contra intermediario"),
                  medio=par("comercio_premio_medio", .11, None, "proporción", F_OIC, "punto medio"),
                  alto=par("comercio_premio_alto", .12, None, "proporción", F_OIC, ""))

# 6. focalización
PPB = par("ppb_apoyo", 7300, 2026, "$/productor y año", "Reglas de Producción para el Bienestar 2026, art. 10", "café, hasta 20 ha")
PRECIO_OIC = par("precio_encuesta_oic", 13.0, 2022, "$/kg de cereza", F_OIC, "promedio de la encuesta, ciclo 2021/22")

# -------------------------------------------------------------- base de datos
m = base.merge(cons[["cvegeo", "nomddr", "tmax_media_anual", "rend_p75_tipologia", "brecha_t", "brecha_mxn",
                     "ca22_pct_asistencia_tecnica", "ca22_pct_fertilizantes", "ca22_pct_prod_indigena",
                     "ca22_pct_prob_intermediarios", "ca22_pct_perd_enfermedad", "tasa_mala_15"]], on="cvegeo")
m = m.merge(dash[["cvegeo", "ca22_cafe_up", "ca22_cafe_sup_media_up_ha"]], on="cvegeo")
assert len(m) == 99

# línea 2 por municipio con los tres periodos (mismo método que 06_escenarios.R) y con deducible
h = panel[(panel.anio >= 2006) & panel.mala_15.notna() & panel.rendimiento_t_ha.notna()].copy()
h["mala"] = h.mala_15.astype(float)
h["caida"] = (1 - h.rendimiento_t_ha / h.base_movil5).clip(lower=0)
h = h.merge(m[["cvegeo", "tipologia"]], on="cvegeo", suffixes=("_p", ""))
sev_tip = h[h.mala == 1].groupby("tipologia").caida.mean()
PERIODOS = {"medio": (2006, 2025), "alto": (2006, 2018), "bajo": (2019, 2025)}
for e, (a, b) in PERIODOS.items():
    k = h[h.anio.between(a, b)]
    pr = m.cvegeo.map(k.groupby("cvegeo").mala.mean()).fillna(0)
    sv = m.cvegeo.map(k[k.mala == 1].groupby("cvegeo").caida.mean()).fillna(m.tipologia.map(sev_tip))
    m[f"p_{e}"], m[f"sev_{e}"] = pr, sv
    m[f"perdida2_{e}"] = pr * sv * m.valor_mxn
    m[f"pago_{e}"] = pr * (sv - DEDUCIBLE).clip(lower=0) * m.valor_mxn
ref2 = lin2[(lin2.periodo_prob == "2006-2025 (principal)") & (lin2.unidad == "Veracruz")].perdida_actual_mxn.iloc[0]
assert abs(m.perdida2_medio.sum() / ref2 - 1) < 1e-6, "la línea 2 no reproduce la Fase 4"


def agrega(d):
    con = d[d.ca22_cafe_up.notna()]
    return pd.Series(dict(
        municipios=len(d), ha=d.cosechada_ha.sum(), prod_t=d.prod_t.sum(), valor=d.valor_mxn.sum(),
        precio=d.valor_mxn.sum() / d.prod_t.sum(), rend=d.prod_t.sum() / d.cosechada_ha.sum(),
        up=con.ca22_cafe_up.sum(), t_up=con.prod_t.sum() / con.ca22_cafe_up.sum(),
        brecha_t=d.brecha_t.sum(), brecha_mxn=d.brecha_mxn.sum()))


U = {t: agrega(m[m.tipologia == t]) for t in TIPS}
for t in TIPS:
    U[t]["p75"] = m.loc[m.tipologia == t, "rend_p75_tipologia"].iloc[0]
U[0] = agrega(m)
U[0]["p75"] = np.average([U[t]["p75"] for t in TIPS], weights=[U[t]["ha"] for t in TIPS])
NOMBRE = {0: "Veracruz", **TIPS}
SIN_COSECHA = 1 - 1000 * cosecha / U[0]["precio"]      # parte del precio que queda después de cosechar
CLAVE = {0: "Veracruz", 1: "tipologia_1", 2: "tipologia_2", 3: "tipologia_3"}


def vp(flujo, tasa=TASA):
    """Valor presente de una lista que empieza en el año 1."""
    return sum(x / (1 + tasa) ** (i + 1) for i, x in enumerate(flujo))


def anualidad(n, tasa=TASA):
    return vp([1.0] * n, tasa)


# ------------------------------------------------------------------- medidas
def renovacion(u, e, H, tasa=TASA, precio=None, partida=PARTIDA, final=None, costo=None, riesgo=0.0):
    """Por hectárea. Se arranca el cafetal (2 años sin cosecha) y sube según RAMPA."""
    p = (u["precio"] / 1000 if precio is None else precio)
    y0 = partida * u["rend"]
    yf = final if final is not None else dict(bajo=u["p75"], medio=u["rend"] * (1 + VAR_GANANCIA), alto=REND_IXH)[e]
    dif = [1000 * (yf * r - y0) for r in RAMPA[:H]]
    B = vp([d * (p - cosecha) for d in dif], tasa) + riesgo * anualidad(H, tasa)
    C = (REN_COSTO[e] if costo is None else costo) + vp([max(d, 0) * mant for d in dif], tasa)
    return B, C, dif[-1] / 1000 if H > 6 else dif[H - 1] / 1000


def perdida_ha(t, e):
    """Pérdida crónica anual por ha con +1 °C: A con ERA5-Land (bajo), B (medio) y A (alto) con TerraClimate."""
    f, v = dict(bajo=("ERA5-Land", "A"), medio=("TerraClimate", "B"), alto=("TerraClimate", "A"))[e]
    q = era[(era.fuente == f) & (era.variante == v) & (era.escenario == "+1 °C") & (era.unidad == CLAVE[t])].iloc[0]
    return -q.cambio_t / U[t]["ha"]          # toneladas por ha


def sombra(t, e, H, tasa=TASA, precio=None, f=None, costo=None):
    p = (U[t]["precio"] / 1000 if precio is None else precio)
    dt = [1000 * perdida_ha(t, e) * (SOM_F[e] if f is None else f) * r for r in SOM_RAMPA[:H]]
    return vp([d * (p - cosecha) for d in dt], tasa), (SOM_COSTO[e] if costo is None else costo), dt[-1] / 1000


def asistencia(t_up, precio_kg, e, H, tasa=TASA, efecto=None, anios=None):
    """Por productor. El programa se paga al inicio de cada año; el efecto empieza al terminar y decae."""
    n = AST_ANIOS[e] if anios is None else anios
    ef = AST_EF[e] if efecto is None else efecto
    dt = [0.0 if i < n else 1000 * t_up * ef * max(0, 1 - AST_DEC * (i - n)) for i in range(1, H + 1)]
    B = vp([d * (precio_kg - cosecha) for d in dt], tasa)
    C = sum(AST_ANUAL / (1 + tasa) ** i for i in range(n)) + vp([d * mant for d in dt], tasa)
    return B, C, (dt[n - 1] / 1000 if H >= n else 0)


def seguro(d, e, H, tasa=TASA):
    """Por hectárea. Cada año: pago esperado contra prima. La razón no depende del horizonte."""
    ha = d.cosechada_ha.sum()
    return (d[f"pago_{e}"].sum() / ha * anualidad(H, tasa), TARIFA * d.valor_mxn.sum() / ha * anualidad(H, tasa), 0.0)


def alerta(e, H, tasa=TASA):
    """Para todo el estado. La cereza que se salva hay que cosecharla (SIN_COSECHA)."""
    return (ALERTA_F[e] * m.perdida2_medio.sum() * SIN_COSECHA * anualidad(H, tasa), ALERTA_TEC[e] * TECNICO * anualidad(H, tasa),
            ALERTA_F[e] * m.perdida2_medio.sum() / U[0]["precio"])


def comercio(t_up, precio_t, e, H, tasa=TASA, n=None):
    """Por productor. Sobreprecio sobre todo lo que vende; no hay cereza adicional."""
    n = COM_N[e] if n is None else n
    return COM_PREMIO[e] * precio_t * t_up * anualidad(H, tasa), COM_GRUPO / n, 0.0


filas = []


def anota(medida, t, e, H, res, unidad):
    B, C, dt = res
    filas.append(dict(medida=medida, unidad_geo=NOMBRE[t], escenario=e, horizonte=H, por=unidad, beneficio_vp=B,
                      costo_vp=C, bc=B / C, vpn=B - C, t_anual_pleno=dt))


for H in HORIZONTES:
    for e in ESC:
        for t in (0, 1, 2, 3):
            u, d = U[t], (m if t == 0 else m[m.tipologia == t])
            anota("1. Renovación", t, e, H, renovacion(u, e, H), "ha")
            anota("2. Sombra", t, e, H, sombra(t, e, H), "ha")
            anota("3. Asistencia técnica", t, e, H, asistencia(u["t_up"], u["precio"] / 1000, e, H), "productor")
            anota("4b. Seguro", t, e, H, seguro(d, e, H), "ha")
            anota("5. Venta organizada", t, e, H, comercio(u["t_up"], u["precio"], e, H), "productor")
        anota("4a. Alerta temprana", 0, e, H, alerta(e, H), "estado")
bc = pd.DataFrame(filas)
bc.to_csv(SAL / "bc_medidas.csv", index=False)

# -------------------------------------------------------------- sensibilidad
s = []


def sens(medida, caso, f):
    for H in (10, 15):
        B, C, _ = f(H)
        s.append(dict(medida=medida, caso=caso, horizonte=H, bc=B / C))


u0 = U[0]
p0 = u0["precio"] / 1000
riesgo_ha = m.perdida2_medio.sum() * SIN_COSECHA / u0["ha"]
sens("1. Renovación", "central (medio)", lambda H: renovacion(u0, "medio", H))
sens("1. Renovación", "tasa de 5%", lambda H: renovacion(u0, "medio", H, tasa=.05))
sens("1. Renovación", "precio de la encuesta OIC", lambda H: renovacion(u0, "medio", H, precio=PRECIO_OIC))
sens("1. Renovación", "parte del rendimiento medio", lambda H: renovacion(u0, "medio", H, partida=1.0))
sens("1. Renovación", "con Oro Azteca (sin ganancia)", lambda H: renovacion(u0, "medio", H, final=u0["rend"] * (1 + VAR_OROAZTECA)))
sens("1. Renovación", "evita toda la pérdida por mala cosecha", lambda H: renovacion(u0, "medio", H, riesgo=riesgo_ha))
sens("1. Renovación", "mejor caso con precio OIC", lambda H: renovacion(u0, "alto", H, precio=PRECIO_OIC))
sens("2. Sombra", "central (medio)", lambda H: sombra(0, "medio", H))
sens("2. Sombra", "tasa de 5%", lambda H: sombra(0, "medio", H, tasa=.05))
sens("2. Sombra", "precio de la encuesta OIC", lambda H: sombra(0, "medio", H, precio=PRECIO_OIC))
sens("2. Sombra", "208 árboles por ha", lambda H: sombra(0, "medio", H, costo=SOM_COSTO["alto"]))
sens("2. Sombra", "208 árboles y evita toda la pérdida", lambda H: sombra(0, "medio", H, costo=SOM_COSTO["alto"], f=1))
sens("3. Asistencia técnica", "central (medio)", lambda H: asistencia(u0["t_up"], p0, "medio", H))
sens("3. Asistencia técnica", "tasa de 5%", lambda H: asistencia(u0["t_up"], p0, "medio", H, tasa=.05))
sens("3. Asistencia técnica", "precio de la encuesta OIC", lambda H: asistencia(u0["t_up"], PRECIO_OIC, "medio", H))
sens("3. Asistencia técnica", "efecto conjunto de Uganda (7.3%)", lambda H: asistencia(u0["t_up"], p0, "medio", H, efecto=.073))
sens("3. Asistencia técnica", "un solo año de programa", lambda H: asistencia(u0["t_up"], p0, "medio", H, anios=1))
sens("5. Venta organizada", "central (medio)", lambda H: comercio(u0["t_up"], u0["precio"], "medio", H))
sens("5. Venta organizada", "tasa de 5%", lambda H: comercio(u0["t_up"], u0["precio"], "medio", H, tasa=.05))
sens("5. Venta organizada", "precio de la encuesta OIC", lambda H: comercio(u0["t_up"], PRECIO_OIC * 1000, "medio", H))
sens("5. Venta organizada", "grupos de 50", lambda H: comercio(u0["t_up"], u0["precio"], "medio", H, n=50))
sens("5. Venta organizada", "grupos de 200", lambda H: comercio(u0["t_up"], u0["precio"], "medio", H, n=200))
sens_df = pd.DataFrame(s)
sens_df.to_csv(SAL / "bc_sensibilidad.csv", index=False)


# ------------------------------------------------------- puntos de equilibrio
def raiz(f, a, b):
    """Bisección de f(x) = 0 con f creciente; None si no hay cambio de signo."""
    if f(a) > 0 or f(b) < 0:
        return None
    for _ in range(80):
        c = (a + b) / 2
        a, b = (c, b) if f(c) < 0 else (a, c)
    return (a + b) / 2


def ratio(r):
    return r[0] / r[1] - 1


eq = []
for H in (10, 15):
    for t in (0, 1, 2, 3):
        u, pk = U[t], U[t]["precio"] / 1000
        eq += [
            dict(medida="1. Renovación", variable="rendimiento pleno necesario (t/ha), costo medio", unidad_geo=NOMBRE[t], horizonte=H,
                 valor=raiz(lambda x: ratio(renovacion(u, "medio", H, final=x)), .5, 40)),
            dict(medida="1. Renovación", variable="precio necesario ($/kg de cereza), escenario medio", unidad_geo=NOMBRE[t], horizonte=H,
                 valor=raiz(lambda x: ratio(renovacion(u, "medio", H, precio=x)), 3.3, 200)),
            dict(medida="2. Sombra", variable="costo máximo por ha si evita toda la pérdida de +1 °C (modelo B)", unidad_geo=NOMBRE[t], horizonte=H,
                 valor=sombra(t, "medio", H, f=1)[0]),
            dict(medida="2. Sombra", variable="costo máximo por ha si evita 33% (modelo B)", unidad_geo=NOMBRE[t], horizonte=H,
                 valor=sombra(t, "medio", H)[0]),
            dict(medida="3. Asistencia técnica", variable="aumento de rendimiento necesario (%), programa de 2 años", unidad_geo=NOMBRE[t], horizonte=H,
                 valor=100 * (raiz(lambda x: ratio(asistencia(u["t_up"], pk, "medio", H, efecto=x)), 0, 5) or np.nan)),
            dict(medida="5. Venta organizada", variable="socios mínimos por grupo, sobreprecio de 11%", unidad_geo=NOMBRE[t], horizonte=H,
                 valor=COM_GRUPO / comercio(u["t_up"], u["precio"], "medio", H)[0]),
        ]
eq.append(dict(medida="4a. Alerta temprana", variable="% de la pérdida por mala cosecha que debe evitar (2 técnicos)", unidad_geo="Veracruz",
               horizonte=10, valor=100 * 2 * TECNICO / (m.perdida2_medio.sum() * SIN_COSECHA)))
eq = pd.DataFrame(eq)
eq.to_csv(SAL / "bc_equilibrio.csv", index=False)

# ----------------------------------------------------------- municipios
M = m.copy()
med_tup = M.tipologia.map({t: U[t]["t_up"] for t in TIPS})
M["t_up"] = (M.prod_t / M.ca22_cafe_up)
M["t_up_usado"] = M.t_up.fillna(med_tup)
M["brecha_t_up"] = M.brecha_t / M.ca22_cafe_up
M["brecha_pct"] = 100 * M.brecha_t / M.prod_t
M["bc_asistencia_medio_10"] = [asistencia(a, p / 1000, "medio", 10)[0] / asistencia(a, p / 1000, "medio", 10)[1]
                               for a, p in zip(M.t_up_usado, M.precio_t)]
M["bc_asistencia_alto_10"] = [asistencia(a, p / 1000, "alto", 10)[0] / asistencia(a, p / 1000, "alto", 10)[1]
                              for a, p in zip(M.t_up_usado, M.precio_t)]
# aumento de rendimiento que paga un programa de 2 años y qué parte de la brecha al p75 representa
M["aumento_necesario_pct"] = [100 * (raiz(lambda x: ratio(asistencia(a, p / 1000, "medio", 10, efecto=x)), 0, 50) or np.nan)
                              for a, p in zip(M.t_up_usado, M.precio_t)]
M["parte_brecha_necesaria_pct"] = 100 * M.aumento_necesario_pct / M.brecha_pct.where(M.brecha_pct > 0)
M["asistencia_prioritario"] = (M.parte_brecha_necesaria_pct <= 100) & M.ca22_cafe_up.notna() & (M.cosechada_ha >= 100)
# Las toneladas por productor dividen producción del SIAP entre unidades del Censo, que no siempre cuadran (en Texcatepec
# salen 10.8 ha por unidad y el Censo mide 1.1). Se repite con la superficie por unidad del Censo y se marca como firme
# el municipio que cumple con la menor de las dos.
M["t_up_censo"] = M.rend_t_ha * M.ca22_cafe_sup_media_up_ha
M["t_up_min"] = np.minimum(M.t_up_usado, M.t_up_censo)
M["razon_sup_siap_censo"] = M.cosechada_ha / (M.ca22_cafe_up * M.ca22_cafe_sup_media_up_ha)
nec_min = np.array([100 * (raiz(lambda x: ratio(asistencia(a, p / 1000, "medio", 10, efecto=x)), 0, 50) or np.nan)
                    for a, p in zip(M.t_up_min, M.precio_t)])
M["parte_brecha_necesaria_firme_pct"] = 100 * nec_min / M.brecha_pct.where(M.brecha_pct > 0)
M["asistencia_firme"] = M.asistencia_prioritario & (M.parte_brecha_necesaria_firme_pct <= 100)
M["bc_venta_100_10"] = [comercio(a, p, "medio", 10)[0] / comercio(a, p, "medio", 10)[1] for a, p in zip(M.t_up_usado, M.precio_t)]
M["socios_minimos"] = np.ceil(100 / M.bc_venta_100_10)
M["socios_minimos_firme"] = np.ceil([COM_GRUPO / comercio(a, p, "medio", 10)[0] for a, p in zip(M.t_up_min, M.precio_t)])
M["venta_firme"] = (M.socios_minimos_firme <= 200) & (M.ca22_cafe_up >= 200) & (M.cosechada_ha >= 100)
M["arriba_optimo_tmax"] = M.tmax_media_anual > OPTIMO_TMAX
M["prima_mercado_ha"] = TARIFA * M.valor_mxn / M.cosechada_ha
M["pago_esperado_ha"] = M.pago_medio / M.cosechada_ha
M["perdida_mala_cosecha_ha"] = M.perdida2_medio / M.cosechada_ha
M["pago_entre_prima"] = M.pago_esperado_ha / M.prima_mercado_ha
cols = ["cvegeo", "municipio", "nomddr", "nombre_tipologia", "prod_t", "cosechada_ha", "rend_t_ha", "precio_t", "ca22_cafe_up", "t_up",
        "brecha_t", "brecha_mxn", "brecha_pct", "brecha_t_up", "aumento_necesario_pct", "parte_brecha_necesaria_pct",
        "asistencia_prioritario", "t_up_censo", "razon_sup_siap_censo", "parte_brecha_necesaria_firme_pct", "asistencia_firme",
        "bc_asistencia_medio_10", "bc_asistencia_alto_10", "bc_venta_100_10", "socios_minimos", "socios_minimos_firme", "venta_firme",
        "tmax_media_anual", "arriba_optimo_tmax", "p_medio", "sev_medio", "perdida_mala_cosecha_ha", "pago_esperado_ha",
        "prima_mercado_ha", "pago_entre_prima", "ca22_pct_asistencia_tecnica", "ca22_pct_fertilizantes", "ca22_pct_prod_indigena",
        "ca22_pct_prob_intermediarios"]
M[cols].sort_values("brecha_mxn", ascending=False).to_csv(SAL / "municipios_prioritarios.csv", index=False)

# ------------------------------------------------------------ plan de acción
pri, fir, ven = M[M.asistencia_prioritario], M[M.asistencia_firme], M[M.venta_firme]
cal = M[M.arriba_optimo_tmax]
ren_ha = {t: .25 * U[t]["ha"] for t in TIPS}
plan = []


def agrega_plan(medida, cobertura, unidad, unitario, ben_t, ben_mxn, donde):
    plan.append(dict(medida=medida, donde=donde, cobertura=cobertura, unidad=unidad,
                     **{f"costo_unitario_{e}": unitario[e] for e in ESC},
                     **{f"costo_total_mill_{e}": cobertura * unitario[e] / 1e6 for e in ESC},
                     **{f"beneficio_t_{e}": ben_t[e] for e in ESC}, **{f"beneficio_mill_{e}": ben_mxn[e] / 1e6 for e in ESC}))


NETO = 1000 * (p0 - cosecha - mant)       # pesos netos por tonelada adicional
NETO_COS = 1000 * (p0 - cosecha)
hr = sum(ren_ha.values())
t_ren = {e: sum(ren_ha[t] * renovacion(U[t], e, 10)[2] for t in TIPS) for e in ESC}
agrega_plan("1. Renovación (potencial)", hr, "ha", REN_COSTO, t_ren, {e: t_ren[e] * NETO for e in ESC},
            "25% de la superficie: el cuarto de menor rendimiento")
hs = SIN_SOMBRA * cal.cosechada_ha.sum()
t_som = {e: hs * perdida_ha(0, e) * SOM_F[e] for e in ESC}
agrega_plan("2. Sombra (potencial)", hs, "ha", SOM_COSTO, t_som, {e: t_som[e] * NETO_COS for e in ESC},
            "34% de la superficie de los municipios con Tmax media mayor de 22.7 °C")
ast_u = {e: sum(AST_ANUAL / (1 + TASA) ** i for i in range(AST_ANIOS[e])) for e in ESC}
for nom, d in (("3. Asistencia técnica focalizada", pri), ("3. Asistencia técnica (solo firmes)", fir)):
    t_ast = {e: d.prod_t.sum() * AST_EF[e] for e in ESC}
    agrega_plan(nom, d.ca22_cafe_up.sum(), "productores", ast_u, t_ast, {e: t_ast[e] * NETO for e in ESC},
                f"{len(d)} municipios donde cerrar la brecha completa paga el programa")
agrega_plan("4a. Alerta temprana", 1, "estado", {e: ALERTA_TEC[e] * TECNICO for e in ESC},
            {e: alerta(e, 10)[2] for e in ESC}, {e: ALERTA_F[e] * m.perdida2_medio.sum() * SIN_COSECHA for e in ESC}, "99 municipios (costo por año)")
prima = TARIFA * u0["valor"] / u0["ha"]
agrega_plan("4b. Seguro (toda la superficie)", u0["ha"], "ha", {e: prima for e in ESC}, {e: 0 for e in ESC},
            {e: m[f"pago_{e}"].sum() for e in ESC}, "99 municipios (costo por año)")
nv = .10 * u0["up"]
agrega_plan("5. Venta organizada", nv, "productores", {e: COM_GRUPO / COM_N[e] for e in ESC}, {e: 0 for e in ESC},
            {e: nv * u0["t_up"] * u0["precio"] * COM_PREMIO[e] for e in ESC}, "10% de los productores")
plan = pd.DataFrame(plan)
plan.to_csv(SAL / "plan_accion.csv", index=False)

# B/C de la asistencia en los municipios prioritarios, y qué pasa si cierra la mitad o toda la brecha


def resumen_asistencia(d, col_t):
    """col_t: toneladas por productor (SIAP entre Censo, o la menor de las dos medidas)."""
    nup = d.ca22_cafe_up.sum()
    tp, pp, bp = np.average(d[col_t], weights=d.ca22_cafe_up), d.valor_mxn.sum() / d.prod_t.sum() / 1000, d.brecha_t.sum() / d.prod_t.sum()

    def f(e, H, ef=None):
        return float(np.divide(*asistencia(tp, pp, e, H, efecto=ef)[:2]))
    return dict(municipios=len(d), productores=float(nup), ha=d.cosechada_ha.sum(), prod_t=d.prod_t.sum(), brecha_pct=100 * bp,
                brecha_mill=d.brecha_mxn.sum() / 1e6, t_up=tp, bc={e: {H: f(e, H) for H in (5, 10)} for e in ESC},
                bc_mitad_brecha={H: f("medio", H, bp / 2) for H in (5, 10)}, bc_toda_brecha={H: f("medio", H, bp) for H in (5, 10)},
                costo_mill={e: nup * ast_u[e] / 1e6 for e in ESC}, lista=d.sort_values("brecha_mxn", ascending=False).municipio.tolist())


np_ = pri.ca22_cafe_up.sum()

# focalización: qué compra el mismo dinero
apoyo_total = u0["up"] * PPB
foco = dict(
    up_cafe=int(u0["up"]), apoyo_si_todos_mill=apoyo_total / 1e6, apoyo_por_ha=apoyo_total / m[m.ca22_cafe_up.notna()].cosechada_ha.sum(),
    apoyo_pct_valor=100 * apoyo_total / m[m.ca22_cafe_up.notna()].valor_mxn.sum(),
    asistencia_prioritaria_pct=100 * np_ * ast_u["medio"] / 2 / apoyo_total,
    venta_pct=100 * nv * COM_GRUPO / COM_N["alto"] / apoyo_total,
    # 10% del apoyo en grupos de 200 con 11% de sobreprecio
    diez_pct_mill=.10 * apoyo_total / 1e6, diez_pct_productores=.10 * apoyo_total / (COM_GRUPO / 200),
    diez_pct_bc10={NOMBRE[t]: float(np.divide(*comercio(U[t]["t_up"], U[t]["precio"], "medio", 10, n=200)[:2])) for t in U},
    apoyo_entre_ingreso_tipologia={NOMBRE[t]: 100 * PPB / (U[t]["t_up"] * U[t]["precio"]) for t in U},
    venta_firme=dict(municipios=len(ven), productores=float(ven.ca22_cafe_up.sum()), por_tipologia=ven.nombre_tipologia.value_counts().to_dict()),
    seguro_pago_mayor_prima=dict(municipios=int(((M.pago_entre_prima > 1) & (M.cosechada_ha >= 100)).sum()),
                                 pct_prod=100 * M[(M.pago_entre_prima > 1) & (M.cosechada_ha >= 100)].prod_t.sum() / M.prod_t.sum(),
                                 por_tipologia=M[(M.pago_entre_prima > 1) & (M.cosechada_ha >= 100)].nombre_tipologia.value_counts().to_dict()))

# -------------------------------------------------------------- precios (P6)
q = precios.copy()
q["rural_equiv_verde"] = q.medio_rural_veracruz / CEREZA_A_VERDE
q["parte_productor_pct"] = 100 * q.rural_equiv_verde / q.arabica_internacional
q.to_csv(SAL / "precios_brecha.csv", index=False)
dl = np.log(q[["medio_rural_veracruz", "arabica_internacional"]]).diff().dropna()
reg = sm.OLS(dl.medio_rural_veracruz, sm.add_constant(dl.arabica_internacional)).fit(cov_type="HAC", cov_kwds=dict(maxlags=2))
ci = reg.conf_int().loc["arabica_internacional"]
ult = q.tail(5).parte_productor_pct.mean()
ini = q.head(5).parte_productor_pct.mean()
q19 = q[q.anio.between(2019, 2025)]
# si el productor recibiera hoy la misma parte del precio internacional que en 2003-2007
contraf = float((q19.arabica_internacional * CEREZA_A_VERDE * ini / 100).mean() - q19.medio_rural_veracruz.mean())

# ------------------------------------------------------------------- figuras
TINTA, GRIS, AZUL, REJ = "#1f2328", "#6b7280", "#2a78d6", "#e5e7eb"
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.edgecolor": REJ, "text.color": TINTA,
                     "axes.labelcolor": TINTA, "xtick.color": GRIS, "ytick.color": TINTA})
v = bc[(bc.unidad_geo == "Veracruz") & (bc.horizonte == 10)].pivot(index="medida", columns="escenario", values="bc")
orden = ["1. Renovación", "2. Sombra", "3. Asistencia técnica", "4a. Alerta temprana", "4b. Seguro", "5. Venta organizada"]
etq = {"1. Renovación": "Renovación del cafetal", "2. Sombra": "Sombra", "3. Asistencia técnica": "Asistencia técnica",
       "4a. Alerta temprana": "Alerta temprana (supuesto)", "4b. Seguro": "Seguro agrícola", "5. Venta organizada": "Venta organizada"}
fig, ax = plt.subplots(figsize=(9, 4.4))
TOPE = 4.0
CAJA = dict(facecolor="white", edgecolor="none", pad=1)
for i, k in enumerate(orden[::-1]):
    lo, md, hi = v.loc[k, "bajo"], v.loc[k, "medio"], v.loc[k, "alto"]
    ax.plot([max(lo, 0), min(hi, TOPE)], [i, i], color="#9ec5f4", lw=6, solid_capstyle="round", zorder=2)
    ax.scatter([md], [i], s=85, color=AZUL, edgecolor="white", linewidth=1.5, zorder=3)
    ax.text(md, i + .24, f"{md:.2f}", ha="center", fontsize=9, bbox=CAJA, zorder=4)
    fin = f"hasta {hi:.0f}" if hi > TOPE else f"{hi:.2f}"
    ax.text(min(hi, TOPE) + .08, i, fin, va="center", fontsize=9, color=GRIS, bbox=CAJA, zorder=4)
ax.axvline(1, color=TINTA, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(1.03, len(orden) - .42, "recupera lo invertido", fontsize=9, va="bottom")
ax.set_yticks(range(len(orden)), [etq[k] for k in orden[::-1]])
ax.set_xlim(0, TOPE + .7)
ax.set_ylim(-.5, len(orden) - .1)
ax.set_xlabel("Beneficio entre costo a 10 años (tasa real de 10%)")
ax.set_title("Con el precio del SIAP, casi ninguna medida general recupera su costo a 10 años", loc="left", fontsize=11, pad=14)
ax.grid(axis="x", color=REJ, lw=.8)
ax.set_axisbelow(True)
for l in ("top", "right", "left"):
    ax.spines[l].set_visible(False)
ax.tick_params(length=0)
fig.text(.01, .005, "Punto: escenario medio. Barra: de escenario bajo a alto. Veracruz, pesos de 2025.", fontsize=8, color=GRIS)
fig.tight_layout(rect=(0, .03, 1, 1))
fig.savefig(FIG / "fig_01_bc_medidas.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 3.8))
ax.plot(q.anio, q.parte_productor_pct, color=AZUL, lw=2)
for a in (2003, 2018, 2025):
    y = q.loc[q.anio == a, "parte_productor_pct"].iloc[0]
    ax.scatter([a], [y], s=60, color=AZUL, edgecolor="white", linewidth=1.5, zorder=3)
    ax.annotate(f"{y:.0f}%", (a, y), textcoords="offset points", xytext=(0, 9 if a < 2025 else -17), ha="center")
ax.set_ylim(0, 60)
ax.set_xlim(2002.3, 2025.7)
ax.set_ylabel("% del precio internacional")
ax.set_title("Desde 2018 el productor recibe una parte menor del precio internacional del arábica", loc="left", fontsize=11, pad=12)
ax.grid(axis="y", color=REJ, lw=.8)
ax.set_axisbelow(True)
for l in ("top", "right", "left"):
    ax.spines[l].set_visible(False)
ax.tick_params(length=0)
fig.text(.01, .005, "Precio medio rural de la cereza (SIAP) en equivalente de café verde (factor 0.235, supuesto) entre el arábica del Banco Mundial.",
         fontsize=8, color=GRIS)
fig.tight_layout(rect=(0, .04, 1, 1))
fig.savefig(FIG / "fig_02_precio_productor.png", dpi=180)
plt.close(fig)

# ------------------------------------------------------------------- resumen
pd.DataFrame(PAR).to_csv(SAL / "parametros_costos.csv", index=False)
res = dict(
    precio_kg=p0, cosecha_kg=cosecha, mantenimiento_kg=mant, margen_kg=p0 - cosecha - mant, costo_marginal_oic_kg=marg_oic,
    precio_oic_2025=PRECIO_OIC, precio_siap_2022_nominal=float(q.loc[q.anio == 2022, "medio_rural_veracruz"].iloc[0] / FACTOR[2022] / 1000),
    brecha_bruta_mill=u0["brecha_mxn"] / 1e6, brecha_neta_mill=u0["brecha_t"] * NETO / 1e6,
    unidades={NOMBRE[t]: {k: float(x) for k, x in U[t].items()} for t in U},
    bc_10={k: {e: float(v.loc[k, e]) for e in ESC} for k in orden},
    asistencia_prioritaria=resumen_asistencia(pri, "t_up"), asistencia_firme=resumen_asistencia(fir, "t_up_min"),
    sombra=dict(municipios=len(cal), ha=cal.cosechada_ha.sum(), costo_arbol=ARBOL),
    seguro=dict(tarifa=TARIFA, prima_ha=prima, pago_ha={e: m[f"pago_{e}"].sum() / u0["ha"] for e in ESC},
                prima_justa_pct={e: 100 * m[f"pago_{e}"].sum() / u0["valor"] for e in ESC}, prima_perennes_2020=PRIMA_PER,
                subsidio_max=SUBS_MAX),
    focalizacion=foco,
    venta_grupos_200={NOMBRE[t]: {H: float(np.divide(*comercio(U[t]["t_up"], U[t]["precio"], "medio", H, n=200)[:2])) for H in (5, 10)} for t in U},
    venta_por_productor=dict(ingreso_bruto=u0["t_up"] * u0["precio"], sobreprecio_11=.11 * u0["t_up"] * u0["precio"],
                             diez_pct_apoyo_mill_anio=foco["diez_pct_productores"] * .11 * u0["t_up"] * u0["precio"] / 1e6),
    precios=dict(parte_por_periodo={f"{a}-{b}": float(q[q.anio.between(a, b)].parte_productor_pct.mean())
                                    for a, b in ((2003, 2012), (2013, 2019), (2020, 2025))},
                 parte_2003_2007=ini, parte_2021_2025=ult, parte_2003=q.parte_productor_pct.iloc[0], parte_2025=q.parte_productor_pct.iloc[-1],
                 transmision=reg.params["arabica_internacional"], ic=[ci[0], ci[1]], p=reg.pvalues["arabica_internacional"],
                 n=int(reg.nobs), contrafactual_mxn_t=contraf, contrafactual_mill=contraf * u0["prod_t"] / 1e6))
(SAL / "beneficio_costo_resumen.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")

if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 30)
    print(json.dumps(res, ensure_ascii=False, indent=1, default=lambda x: round(float(x), 4)))
    print(bc.pivot_table(index=["medida", "unidad_geo"], columns=["horizonte", "escenario"], values="bc").round(2).to_string())
    print(sens_df.pivot(index=["medida", "caso"], columns="horizonte", values="bc").round(2).to_string())
    print(eq.pivot(index=["medida", "variable", "unidad_geo"], columns="horizonte", values="valor").round(2).to_string())
    print(plan.round(1).T.to_string())
