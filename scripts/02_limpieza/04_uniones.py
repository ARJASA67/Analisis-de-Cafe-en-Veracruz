"""Uniones del panel municipio-año con clima, socioeconómicos, mercado y eventos (Fase 2, paso 5).

Regla de Arturo (sesión 2): los datos van tal cual. No se normaliza, estandariza ni se
calculan anomalías. Solo se agregan razones simples cuando el PRD las pide de forma
explícita (superficie media por unidad, % de unidades con crédito, % de población
indígena) o cuando la fuente trae conteos en vez de porcentajes; todas quedan en el
diccionario con su fórmula.

Fuentes y llave de unión:
- Clima (clima_municipio_anio.csv)                     -> (cvegeo, anio) y, con prefijo ant_,
  el del año anterior (cvegeo, anio - 1)
- Censo Agropecuario 2022 (INEGI, tabulados CSV)       -> cvegeo (fijo, corte oct-2021 a sep-2022)
- ITER 2020 (Censo de Población y Vivienda, INEGI)     -> cvegeo (fijo)
- Altitud (altitud_municipio.csv, de 03b_altitud_cafe.py: Copernicus GLO-90 ponderado
  por el café de MapSPAM 2020)                         -> cvegeo (fijo)
- CONAPO, índice de marginación 2010, 2015 y 2020      -> cvegeo, en ancho (imm2010_*, ...)
  y además la edición "vigente" por año (anio <= 2012 -> 2010; 2013-2017 -> 2015;
  >= 2018 -> 2020) para tener indicadores sociales que cambian en el tiempo.
- Mercado: Banco Mundial (café arábica y robusta, USD/kg), FIX Banxico SF17908 y
  INPC INEGI 910392                                     -> anio. Principal: ciclo cafetalero
  (octubre de t-1 a septiembre de t, mer_*); alternativa: año calendario (mer_cal_*)
- Eventos: CENAPRED 2000-2024 (impacto, texto libre), Sistema de Consulta de
  Declaratorias de CENAPRED 2000-2024 (ya trae la clave INEGI), declaratorias CNPC
  2018-2025 y la captura del DOF de los ciclones grandes 2007-2017, que valida el
  Sistema de Consulta y le agrega la declaratoria de desastre de Dean 2007
                                                        -> (cvegeo, anio) y estado-año

Los tabulados del Censo Agropecuario no traen la misma estructura: unos traen la clave
del municipio, otros la ponen como prefijo del nombre ("001 Acajete") y otros (crédito,
problemática, medio ambiente) solo traen el nombre. Esos se unen por nombre normalizado
contra el catálogo oficial del ITER y el script falla si alguno no cuadra.

Los municipios de los eventos vienen en texto libre ("Coyutla. Chumatlán y Espinal").
Se buscan los nombres oficiales dentro del texto (del más largo al más corto, quitando
cada coincidencia para no contarla dos veces), con formas cortas únicas ("Medellín" por
"Medellín de Bravo") y unos pocos alias revisados a mano. Lo que no se reconoce se guarda
en outputs/fase2/eventos_nombres_no_encontrados.csv. Un año sin cobertura de la fuente
queda vacío, no en cero.

Salidas:
- data/processed/municipio_estatico.csv           (212 municipios de Veracruz)
- data/processed/mercado_anio.csv
- data/processed/eventos_municipio_anio.csv       (212 x 2003-2025)
- data/processed/eventos_estado_anio.csv
- data/processed/panel_completo_municipio_anio.csv
- data/processed/diccionario_panel_completo.csv
- outputs/fase2/uniones_resumen.json, eventos_nombres_no_encontrados.csv,
  uniones_faltantes_por_columna.csv
"""
from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from _comun import ANIOS, PROCESSED, RAW, SALIDA, guardar_json, inpc_anual, norm  # noqa: E402

RES: dict = {}
DIC: list[dict] = []
ESTADO_NORM = norm("Veracruz de Ignacio de la Llave")


def dic(var, bloque, fuente, nivel, unidad, definicion, experimental=False):
    DIC.append({"variable": var, "bloque": bloque, "fuente": fuente, "nivel": nivel,
                "unidad": unidad, "definicion": definicion, "experimental": int(experimental)})


def num(s: pd.Series) -> pd.Series:
    """Convierte a número; '*', 'sin dato', 'N/E' y vacíos quedan como NaN."""
    return pd.to_numeric(s.astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")


# ---------------------------------------------------------------- catálogo de municipios
def catalogo_iter() -> tuple[pd.DataFrame, pd.DataFrame]:
    """ITER 2020: totales municipales y localidades de Veracruz (texto en UTF-8)."""
    z = zipfile.ZipFile(RAW / "inegi_censo2020/iter_30_cpv2020_csv.zip")
    d = pd.read_csv(io.BytesIO(z.read("iter_30_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_30CSV20.csv")),
                    dtype=str, encoding="utf-8")
    d["cvegeo"] = d.ENTIDAD.str.zfill(2) + d.MUN.str.zfill(3)
    mun = d[(d.LOC == "0000") & (d.MUN != "000")].copy()
    loc = d[~d.LOC.isin(["0000", "9998", "9999"]) & (d.MUN != "000")].copy()
    assert len(mun) == 212 and mun.cvegeo.is_unique
    return mun, loc


ALIAS = {  # forma escrita en las fuentes de eventos -> nombre oficial INEGI (ambos normalizados)
    "filomena mata": "filomeno mata",
    "medelllin de bravo": "medellin de bravo",
    "alamo": "alamo temapache",
    "temapache": "alamo temapache",
    "tuxpam": "tuxpan",
    "camerino z mendoza": "camerino z mendoza",
    "cd mendoza": "camerino z mendoza",
    "ciudad mendoza": "camerino z mendoza",
    "nanchital": "nanchital de lazaro cardenas del rio",
    "tlalnelhuayocan": "tlalnelhuayocan",
    "jose azueta": "jose azueta",
    "angel r cabada": "angel r cabada",
    "boca del rio": "boca del rio",
    "martinez de la torre": "martinez de la torre",
    "cosamaloapan": "cosamaloapan de carpio",
    # Errores de escritura vistos en CENAPRED y CNPC (revisados con su contexto en la sesión 3).
    # Los nombres incompletos ("Ixhuatlán" solo, "Ocampo", "Herrera") van en REGLAS_CONTEXTO.
    "naranjos": "naranjos amatlan",
    "jalapa": "xalapa",
    "vega de la torre": "vega de alatorre",
    "tantoyucan": "tantoyuca",
    "tampico el alto": "tampico alto",
    "cazones herrera": "cazones de herrera",
    "tlalnehuayocan": "tlalnelhuayocan",
    "san andres tlalnelhuayocan": "tlalnelhuayocan",
    "san andres tlalnehuayocan": "tlalnelhuayocan",
    "ursula galvan": "ursulo galvan",
    "ixtlahuacan de madero": "ixhuatlan de madero",
    "azalan": "atzalan",
    "tonochtitlan": "tenochtitlan",
    "ixtaczocuitlan": "ixtaczoquitlan",
    "ixtacxoquitlan": "ixtaczoquitlan",
    "jose azuela": "jose azueta",
    "cosamalopan": "cosamaloapan de carpio",
    "casamaloapan de carpio": "cosamaloapan de carpio",
    "antigua": "la antigua",
    "mosantla": "misantla",
    "yecuautla": "yecuatla",
    "cacahualco": "calcahualco",
    "alcahualco": "calcahualco",
    "calcahualaco": "calcahualco",
    "coyutlan": "coyutla",
    "cyutla": "coyutla",
    "manlio f altamirano": "manlio fabio altamirano",
    "chinampa de gorastiza": "chinampa de gorostiza",
    "chinampa de gorotiza": "chinampa de gorostiza",
    "tempache": "alamo temapache",
    "jacomulco": "jalcomulco",
    "tlalcojalpan": "tlacojalpan",
    "san andrestenejapan": "san andres tenejapan",
    "huilopan de cuauhtemoc": "huiloapan de cuauhtemoc",
    "meacatlan": "mecatlan",
    "tlatetela": "tlaltetela",
    "otatiltan": "otatitlan",
    "banderrilla": "banderilla",
    "chiconteopec": "chicontepec",
    "huatacocotla": "huayacocotla",
    "huyacocotla": "huayacocotla",
    "zacualpa": "zacualpan",
    "angel r carbajal": "angel r cabada",
    "nachitan": "nanchital de lazaro cardenas del rio",
    "nanchital lazaro cardenas": "nanchital de lazaro cardenas del rio",
    "nanchital de lazaro submenu cardenas del rio": "nanchital de lazaro cardenas del rio",
    "santabarranca": "saltabarranca",
    "coacoanzintla": "coacoatzintla",
    "ignacio de llave": "ignacio de la llave",
    "coatzacoalco": "coatzacoalcos",
    "citlaltepec": "citlaltepetl",
    "paseo de ovejas": "paso de ovejas",
    "tlilapany": "tlilapan",
    "jaltpan": "jaltipan",
    "ixhutlan del sureste": "ixhuatlan del sureste",
    "hidalgo titlan": "hidalgotitlan",
    "magdale na": "magdalena",
    "tlalix coyan": "tlalixcoyan",
    "tlaco talpan": "tlacotalpan",
    "las chopas": "las choapas",
    "fortin de las flores": "fortin",
    "ixhuatlan de los reyes": "ixhuacan de los reyes",
    "lerdo de tejeda": "lerdo de tejada",
    # Revisión manual C3 (sesión 3), con el texto completo de cada registro
    "ixhuacan de lor reyes": "ixhuacan de los reyes",   # CENAPRED 2004
    "santiago sochiapa": "santiago sochiapan",           # CENAPRED 2021
    "yaga": "yanga",                                     # CENAPRED 2024
    "coaxtla": "cotaxtla",                               # CENAPRED 2022
    "progreso de zamora": "gutierrez zamora",            # CENAPRED 2007
    "tenochitlan": "tenochtitlan",                       # DOF, Dean 2007
    "tlaquilpan": "tlaquilpa",                           # DOF, Karl 2010
}
# Nombres incompletos que solo se resuelven con el resto de la lista del mismo registro
# (revisión manual C3): (año, vecino que debe aparecer en el texto, patrón, municipio).
# Sin regla y fuera del conteo: CENAPRED 2004 "Omealca, Ixhuatlan e Ixcatepec" (un vecino
# del centro y uno del norte; no hay mayoría).
REGLAS_CONTEXTO = [
    (2004, "nanchital", r"\bixhuatlan\b(?! (de|del) )", "ixhuatlan del sureste"),
    (2019, "uxpanapa", r"\bixhuatlan\b(?! (de|del) )", "ixhuatlan del sureste"),
    (2023, "tamiahua", r"\bixhuatlan\b(?! (de|del) )", "ixhuatlan de madero"),
    (2019, "catemaco", r"(?<!hueyapan de )\bocampo\b", "hueyapan de ocampo"),
    (2021, "poza rica", r"(?<!cazones de )\bherrera\b", "cazones de herrera"),
]
CORTOS_PROHIBIDOS = {"ignacio", "soledad", "rafael", "san andres", "santiago", "san juan", "juan",
                     "jose", "carlos", "benito", "emiliano", "angel", "martinez", "paso", "boca",
                     "la", "las", "los", "el"}


class Buscador:
    """Encuentra municipios oficiales de Veracruz dentro de un texto libre."""

    def __init__(self, mun: pd.DataFrame):
        oficial = {norm(n): c for c, n in zip(mun.cvegeo, mun.NOM_MUN)}
        claves = dict(oficial)
        cortos: dict[str, list[str]] = {}
        for n, c in oficial.items():
            m = re.match(r"^(.+?) (de|del) .+$", n)
            if m:
                cortos.setdefault(m.group(1), []).append(c)
        for k, v in cortos.items():
            if len(v) == 1 and k not in claves and len(k) >= 5 and k not in CORTOS_PROHIBIDOS:
                claves[k] = v[0]
        for a, o in ALIAS.items():
            claves[a] = oficial[o]
        self.oficial = oficial
        self.claves = sorted(claves.items(), key=lambda kv: -len(kv[0]))
        self.patrones = [(re.compile(rf"\b{re.escape(k)}\b"), c) for k, c in self.claves]

    def exacto(self, nombre: str) -> str | None:
        return self.oficial.get(norm(nombre))

    def buscar(self, texto, anio=None) -> tuple[list[str], list[str]]:
        """Devuelve (claves encontradas, fragmentos no reconocidos)."""
        if not isinstance(texto, str) or not texto.strip():
            return [], []
        t = " " + norm(texto) + " "
        t = t.replace(ESTADO_NORM, " ").replace(" estado de veracruz ", " ")
        for a, vecino, patron, destino in REGLAS_CONTEXTO:
            if anio == a and re.search(rf"\b{vecino}\b", t):
                t = re.sub(patron, destino, t)
        hallados: list[str] = []
        for p, c in self.patrones:
            if p.search(t):
                hallados.append(c)
                t = p.sub(" | ", t)
        resto = []
        for frag in re.split(r"\||\by\b|\be\b", t):
            f = frag.strip()
            if len(f) > 3 and not re.fullmatch(r"(varios|diversos|todos los|los)? ?municipios?.*|todo el estado.*", f):
                resto.append(f)
        return list(dict.fromkeys(hallados)), resto


# ---------------------------------------------------------------- Censo Agropecuario 2022
def ca_tabla(z: zipfile.ZipFile, t: str) -> pd.DataFrame:
    raw = z.read(f"conjunto_datos/{t}.csv")
    try:  # los tabulados mezclan UTF-8 y latin1
        texto = raw.decode("utf-8")
    except UnicodeDecodeError:
        texto = raw.decode("latin1")
    d = pd.read_csv(io.StringIO(texto), dtype=str)
    d.columns = [c.strip().upper().replace("ï»¿", "").lstrip("﻿") for c in d.columns]
    return d


def ca_veracruz(d: pd.DataFrame, bus: Buscador, t: str) -> pd.DataFrame:
    """Renglones municipales de Veracruz con columna cvegeo, sin importar el formato del tabulado."""
    ent = next(c for c in ("CVE_ENT", "ENT_FED", "NOMBRE", "ENT_ABR") if c in d.columns)
    d = d[d[ent].fillna("").str.strip().str.startswith("30")].copy()
    if "ESTRATO" in d.columns:  # tabulados por sexo: el total del municipio tiene ESTRATO vacío
        d["_sexo"] = d.ESTRATO.fillna("Total").str.strip()
    if "CVE_MUN" in d.columns:
        d["cvegeo"] = "30" + d.CVE_MUN.str.strip().str.zfill(3)
        d = d[d.CVE_MUN.str.strip().str.lstrip("0") != ""]
    elif "NOM_MUN" in d.columns and d.NOM_MUN.dropna().str.match(r"^\d{3} ").all():
        d = d[d.NOM_MUN.notna()]
        d["cvegeo"] = "30" + d.NOM_MUN.str[:3]
    else:  # solo nombre
        col = "NOM_MUN" if "NOM_MUN" in d.columns else "MUNICIPIO"
        d = d[d[col].notna()]
        d["cvegeo"] = d[col].map(bus.exacto)
        malos = d.loc[d.cvegeo.isna(), col].unique().tolist()
        assert not malos, f"{t}: nombres sin clave {malos}"
    return d


def censo_agropecuario(bus: Buscador) -> pd.DataFrame:
    z = zipfile.ZipFile(RAW / "inegi_ca2022/ca_2022_upagro_csv.zip")
    F, N = "INEGI, Censo Agropecuario 2022", "municipio"
    partes = []

    def tomar(t, cols: dict, sexo="Total", filtro=None, prefijo="ca22_"):
        d = ca_veracruz(ca_tabla(z, t), bus, t)
        if "_sexo" in d.columns:
            d = d[d._sexo == sexo]
        if filtro is not None:
            d = filtro(d)
        assert d.cvegeo.is_unique, t
        out = d[["cvegeo"]].copy()
        for orig, (nuevo, unidad, definicion) in cols.items():
            out[prefijo + nuevo] = num(d[orig]).values
            dic(prefijo + nuevo, "estructura_productiva", F, N, unidad, f"{definicion} [{t}: {orig}]")
        partes.append(out.set_index("cvegeo"))
        return out

    tomar("ca2022_04", {
        "UP_TOTAL": ("up_total", "unidades", "Unidades de producción (UP) agropecuarias activas"),
        "SUP_TOTAL": ("sup_total_ha", "ha", "Superficie total de las UP activas")})
    tomar("ca2022_11", {
        "UP_AGRIC": ("up_agricolas", "unidades", "UP agrícolas"),
        "SUP_AGRIC": ("sup_agricola_ha", "ha", "Superficie agrícola de las UP activas"),
        "SUP_RIEGO": ("sup_riego_ha", "ha", "Superficie agrícola de riego"),
        "SUP_TEMP": ("sup_temporal_ha", "ha", "Superficie agrícola de temporal")})
    tomar("ca2022_agr05", {
        "UP_TOTAL": ("cafe_up", "unidades", "UP con café a cielo abierto"),
        "SUPSEM_AGCA_PER": ("cafe_sup_plantada_ha", "ha", "Superficie plantada de café"),
        "SUPCOS_AGCA_PER": ("cafe_sup_cosechada_ha", "ha", "Superficie cosechada de café"),
        "TON_AGCA": ("cafe_produccion_t", "t", "Producción de café cereza. Solo como estructura productiva: la producción del panel es la del SIAP (revisión A2)"),
        "UP_AGCA_PER_R": ("cafe_up_riego", "unidades", "UP con café de riego")},
        filtro=lambda d: d[d.CULTIVO.fillna("").map(norm) == "cafe"])
    tomar("ca2022_06", {
        "UP_PREG_APOY": ("up_preg_apoyo", "unidades", "UP a las que se preguntó por programas de apoyo"),
        "PR_UP_AP_GOB": ("pct_apoyo_gob", "%", "% de UP con apoyo económico del gobierno federal"),
        "PR_UP_PROD_BSTAR": ("pct_apoyo_prod_bienestar", "%", "% de UP con apoyo de Producción para el Bienestar (base INEGI: UP con apoyo)"),
        "PR_UP_FERT_BSTAR": ("pct_apoyo_fertilizantes", "%", "% de UP con apoyo de Fertilizantes para el Bienestar (base: UP con apoyo)"),
        "PR_UP_SEMBR_VIDA": ("pct_apoyo_sembrando_vida", "%", "% de UP con apoyo de Sembrando Vida (base: UP con apoyo)"),
        "PR_UP_PREC_GARANT": ("pct_apoyo_precios_garantia", "%", "% de UP con apoyo de Precios de Garantía (base: UP con apoyo)"),
        "PR_UP_OTR_PROG": ("pct_apoyo_otro", "%", "% de UP con apoyo de otro programa (base: UP con apoyo)")})
    tomar("ca2022_agr11", {
        "UP_AGCA": ("up_cielo_abierto", "unidades", "UP con agricultura a cielo abierto"),
        "P_UP_AGCA_TECN": ("pct_tecnologia", "%", "% de UP a cielo abierto que usan alguna tecnología agrícola"),
        "P_UP_SEMMEJ": ("pct_semilla_mejorada", "%", "% de UP que usaron semilla mejorada (base: UP con tecnología)"),
        "P_UP_SEMCERT": ("pct_semilla_certificada", "%", "% de UP que usaron semilla certificada (base: UP con tecnología)"),
        "P_UP_FERTQ": ("pct_fertilizantes", "%", "% de UP que usaron fertilizantes químicos (base: UP con tecnología)"),
        "P_UP_ABONAT": ("pct_abonos", "%", "% de UP que usaron abonos naturales (base: UP con tecnología)"),
        "P_UP_USHERQUI": ("pct_herbicida_quim", "%", "% de UP con herbicidas químicos (base: UP con tecnología)"),
        "P_UP_USINSQUI": ("pct_insecticida_quim", "%", "% de UP con insecticidas químicos (base: UP con tecnología)"),
        "P_UP_USFUNQUI": ("pct_fungicida_quim", "%", "% de UP con fungicidas químicos (base: UP con tecnología)"),
        "P_UP_USFUNORG": ("pct_fungicida_org", "%", "% de UP con fungicidas orgánicos (base: UP con tecnología)"),
        "P_UP_REAINJAR": ("pct_injertos", "%", "% de UP que hicieron injertos (base: UP con tecnología)"),
        "P_UP_REAPODAS": ("pct_podas", "%", "% de UP que hicieron podas (base: UP con tecnología)"),
        "P_UP_RECOBIPL": ("pct_control_biologico", "%", "% de UP con control biológico de plagas (base: UP con tecnología)"),
        "P_UP_LABR_CONS": ("pct_labranza_conserv", "%", "% de UP con labranza de conservación (base: UP con tecnología)"),
        "P_UP_ASISTEC": ("pct_asistencia_tecnica", "%", "% de UP que recibieron asistencia técnica (base: UP con tecnología)")})
    tomar("ca2022_cred01", {
        "UP_SOLIC_CRED": ("up_solicito_credito", "unidades", "UP que solicitaron crédito"),
        "UP_OBTEN_CRED": ("up_obtuvo_credito", "unidades", "UP que obtuvieron crédito"),
        "UP_SOLIC_SEG": ("up_solicito_seguro", "unidades", "UP que solicitaron seguro"),
        "UP_OBTEN_SEG": ("up_obtuvo_seguro", "unidades", "UP que obtuvieron seguro")})
    tomar("ca2022_prob01", {
        "P_UP_PROB_MBIN": ("pct_perdidas", "%", "% de UP con pérdidas en la producción"),
        "P_UP_FEN_METEOR": ("pct_perd_clima", "%", "% de UP con pérdidas por fenómenos meteorológicos (base: UP con pérdidas)"),
        "P_UP_SEQUIA": ("pct_perd_sequia", "%", "% por sequía (base INEGI: UP con pérdidas por clima)"),
        "P_UP_INUND": ("pct_perd_inundacion", "%", "% por inundación (base: UP con pérdidas por clima)"),
        "P_UP_HELAD": ("pct_perd_helada", "%", "% por helada (base: UP con pérdidas por clima)"),
        "P_UP_VIENT": ("pct_perd_viento", "%", "% por vientos (base: UP con pérdidas por clima)"),
        "P_UP_GRANIZ": ("pct_perd_granizo", "%", "% por granizo (base: UP con pérdidas por clima)"),
        "P_UP_HURAC": ("pct_perd_huracan", "%", "% por huracán (base: UP con pérdidas por clima)"),
        "P_UP_FEN_BIOL": ("pct_perd_biologico", "%", "% de UP con pérdidas por fenómenos biológicos (base: UP con pérdidas)"),
        "P_UP_PLAGA": ("pct_perd_plaga", "%", "% por plagas (base: UP con pérdidas biológicas)"),
        "P_UP_ENFERM": ("pct_perd_enfermedad", "%", "% por enfermedades (base: UP con pérdidas biológicas)")})
    tomar("ca2022_prob02", {
        "P_UP_PROB_GRAL": ("pct_problemas", "%", "% de UP con algún problema para la actividad"),
        "P_UP_ALT_COST": ("pct_prob_costos", "%", "% con altos costos de insumos y servicios (base: UP con problemas)"),
        "P_UP_PERD_FERT": ("pct_prob_fertilidad", "%", "% con pérdida de fertilidad del suelo (base: UP con problemas)"),
        "P_UP_INTERM_EXC": ("pct_prob_intermediarios", "%", "% con exceso de intermediarios (base: UP con problemas)"),
        "P_UP_VEJEZ": ("pct_prob_vejez", "%", "% con vejez, enfermedad o invalidez del productor (base: UP con problemas)"),
        "P_UP_INSEGUR": ("pct_prob_inseguridad", "%", "% con inseguridad (base: UP con problemas)"),
        "P_UP_DIF_TRANSP": ("pct_prob_transporte", "%", "% con dificultad de transporte (base: UP con problemas)"),
        "P_UP_PROB_MO": ("pct_prob_mano_obra", "%", "% con problemas de mano de obra (base: UP con problemas)")})
    tomar("ca2022_soc01", {
        "P_PROD_18_30": ("pct_prod_18_30", "%", "% de productores(as) de 18 a 30 años"),
        "P_PROD_30_45": ("pct_prod_30_45", "%", "% de productores(as) de 30 a 45 años"),
        "P_PROD_46_65": ("pct_prod_46_65", "%", "% de productores(as) de 46 a 65 años"),
        "P_PROD_65_80": ("pct_prod_65_80", "%", "% de productores(as) de 65 a 80 años"),
        "P_PROD_MAS80": ("pct_prod_mas80", "%", "% de productores(as) de más de 80 años"),
        "P_PROD_PENS": ("pct_prod_pension", "%", "% de productores(as) con Pensión para Adultos Mayores")})
    tomar("ca2022_soc01", {
        "P_PFISIC_PROD": ("pct_productoras_mujeres", "%", "% de productores(as) persona física que son mujeres (renglón Mujeres)")},
        sexo="Mujeres")
    tomar("ca2022_soc03", {
        "P_SI_INDIG": ("pct_prod_indigena", "%", "% de productores(as) que se consideran indígenas"),
        "P_INDIG_DIAL": ("pct_prod_indigena_habla", "%", "% de productores(as) indígenas que hablan lengua indígena"),
        "P_PROD_AFRO": ("pct_prod_afro", "%", "% de productores(as) afromexicanos(as)")})
    tomar("ca2022_soc04", {
        "P_PROD_SINEST": ("pct_prod_sin_estudios", "%", "% de productores(as) sin estudios"),
        "P_PROD_PRIM": ("pct_prod_primaria", "%", "% de productores(as) con primaria"),
        "P_PROD_SEC": ("pct_prod_secundaria", "%", "% de productores(as) con secundaria"),
        "P_PROD_BACH": ("pct_prod_bachillerato", "%", "% de productores(as) con bachillerato"),
        "P_PROD_LIC": ("pct_prod_licenciatura", "%", "% de productores(as) con licenciatura")})
    tomar("ca2022_amb01", {
        "P_UP_PROT_MA": ("pct_protege_ambiente", "%", "% de UP con alguna acción para proteger el medio ambiente"),
        "P_UP_CONS_AGUA": ("pct_conserva_agua", "%", "% que conserva agua (base: UP con acciones ambientales)"),
        "P_UP_PREV_INCEN": ("pct_previene_incendios", "%", "% que previene incendios (base: UP con acciones ambientales)"),
        "P_UP_MON_PLAG": ("pct_monitorea_plagas", "%", "% que monitorea plagas (base: UP con acciones ambientales)")})
    tomar("ca2022_mo02", {
        "MO_TOTAL": ("mano_obra_total", "personas", "Mano de obra participante en actividades agropecuarias"),
        "MO_FAM_NOREM": ("mano_obra_familiar_no_rem", "personas", "Familiares sin remuneración"),
        "MO_REMUN": ("mano_obra_remunerada", "personas", "Personal remunerado"),
        "MO_JORNAL": ("jornaleros", "personas", "Jornaleros(as) contratados(as)")})

    ca = pd.concat(partes, axis=1).reset_index()
    # Razones que pide el PRD (estructura productiva)
    ca["ca22_sup_media_up_ha"] = ca.ca22_sup_total_ha / ca.ca22_up_total
    ca["ca22_cafe_sup_media_up_ha"] = ca.ca22_cafe_sup_plantada_ha / ca.ca22_cafe_up
    ca["ca22_cafe_rend_t_ha"] = ca.ca22_cafe_produccion_t / ca.ca22_cafe_sup_cosechada_ha
    ca["ca22_pct_obtuvo_credito"] = 100 * ca.ca22_up_obtuvo_credito / ca.ca22_up_total
    ca["ca22_pct_obtuvo_seguro"] = 100 * ca.ca22_up_obtuvo_seguro / ca.ca22_up_total
    cafe_cols = [c for c in ca.columns if c.startswith("ca22_cafe_")]
    ca["ca22_reporta_cafe"] = ca[cafe_cols].notna().any(axis=1).astype(int)
    ca["ca22_cafe_up_confidencial"] = (ca.ca22_reporta_cafe.eq(1) & ca.ca22_cafe_up.isna()).astype(int)
    for v, u, d in [
        ("ca22_sup_media_up_ha", "ha/UP", "Superficie media por UP = sup_total_ha / up_total"),
        ("ca22_cafe_sup_media_up_ha", "ha/UP", "Superficie media de café por UP = cafe_sup_plantada_ha / cafe_up"),
        ("ca22_cafe_rend_t_ha", "t/ha", "Rendimiento de café del censo = cafe_produccion_t / cafe_sup_cosechada_ha"),
        ("ca22_pct_obtuvo_credito", "%", "100 * up_obtuvo_credito / up_total"),
        ("ca22_pct_obtuvo_seguro", "%", "100 * up_obtuvo_seguro / up_total"),
        ("ca22_reporta_cafe", "0/1", "1 si el municipio aparece con café en el tabulado agr05; 0 si no aparece (sus columnas de café quedan vacías)"),
        ("ca22_cafe_up_confidencial", "0/1", "1 si INEGI publica superficie y producción de café pero oculta el número de UP (confidencialidad)")]:
        dic(v, "estructura_productiva", F + " (calculada)", N, u, d)
    RES["ca2022"] = {"municipios": int(len(ca)), "con_cafe": int(ca.ca22_reporta_cafe.sum()),
                     "cafe_up_confidencial": int(ca.ca22_cafe_up_confidencial.sum()),
                     "cafe_produccion_t_estatal_munis": round(float(ca.ca22_cafe_produccion_t.sum()), 1),
                     "columnas": int(ca.shape[1] - 1)}
    return ca


# ---------------------------------------------------------------- ITER 2020
def iter2020(mun: pd.DataFrame, loc: pd.DataFrame) -> pd.DataFrame:
    F, N = "INEGI, Censo de Población y Vivienda 2020 (ITER)", "municipio"
    cols = {
        "POBTOT": ("pobtot", "personas", "Población total"),
        "P_3YMAS": ("p_3ymas", "personas", "Población de 3 años y más"),
        "P3YM_HLI": ("p3ym_hli", "personas", "Población de 3 años y más que habla lengua indígena"),
        "PHOG_IND": ("phog_ind", "personas", "Población en hogares censales indígenas"),
        "POB_AFRO": ("pob_afro", "personas", "Población afromexicana o afrodescendiente"),
        "P_60YMAS": ("p_60ymas", "personas", "Población de 60 años y más"),
        "P15YM_AN": ("p15ym_an", "personas", "Población de 15 años y más analfabeta"),
        "GRAPROES": ("graproes", "años", "Grado promedio de escolaridad"),
        "PEA": ("pea", "personas", "Población económicamente activa"),
        "POCUPADA": ("pocupada", "personas", "Población ocupada"),
        "PSINDER": ("psinder", "personas", "Población sin afiliación a servicios de salud"),
        "VIVPAR_HAB": ("vivpar_hab", "viviendas", "Viviendas particulares habitadas"),
        "VPH_PISOTI": ("vph_pisoti", "viviendas", "Viviendas con piso de tierra"),
        "VPH_S_ELEC": ("vph_s_elec", "viviendas", "Viviendas sin electricidad"),
        "VPH_AGUAFV": ("vph_aguafv", "viviendas", "Viviendas sin agua entubada dentro de la vivienda"),
        "VPH_INTER": ("vph_inter", "viviendas", "Viviendas con internet"),
    }
    it = mun[["cvegeo"]].copy()
    for o, (n, u, d) in cols.items():
        it["iter_" + n] = num(mun[o]).values
        dic("iter_" + n, "social", F, N, u, f"{d} [{o}]")
    deriv = [
        ("iter_pct_hli", "%", "100 * p3ym_hli / p_3ymas", 100 * it.iter_p3ym_hli / it.iter_p_3ymas),
        ("iter_pct_hog_ind", "%", "100 * phog_ind / pobtot", 100 * it.iter_phog_ind / it.iter_pobtot),
        ("iter_pct_sinder", "%", "100 * psinder / pobtot", 100 * it.iter_psinder / it.iter_pobtot),
        ("iter_pct_piso_tierra", "%", "100 * vph_pisoti / vivpar_hab", 100 * it.iter_vph_pisoti / it.iter_vivpar_hab),
        ("iter_pct_internet", "%", "100 * vph_inter / vivpar_hab", 100 * it.iter_vph_inter / it.iter_vivpar_hab),
    ]
    for v, u, d, s in deriv:
        it[v] = s
        dic(v, "social", F + " (calculada)", N, u, d)
    # Localidades: ruralidad y altitud (aproximación a la altitud de la zona habitada)
    loc = loc.assign(pob=num(loc.POBTOT), alt=num(loc.ALTITUD))
    g = loc.groupby("cvegeo")
    extra = pd.DataFrame({
        "iter_n_localidades": g.size(),
        "iter_pct_pob_rural": 100 * g.apply(lambda x: x.loc[x.pob < 2500, "pob"].sum() / x.pob.sum(), include_groups=False),
        "iter_alt_pond_pob_m": g.apply(lambda x: np.average(x.alt[x.alt.notna() & x.pob.notna()],
                                                            weights=x.pob[x.alt.notna() & x.pob.notna()])
                                       if x.pob[x.alt.notna()].sum() > 0 else np.nan, include_groups=False),
        "iter_alt_mediana_loc_m": g.alt.median(),
    }).reset_index()
    it = it.merge(extra, on="cvegeo", how="left")
    dic("iter_n_localidades", "geografia", F, N, "localidades", "Localidades del municipio (sin agrupar las de 1 y 2 viviendas)")
    dic("iter_pct_pob_rural", "social", F + " (calculada)", N, "%", "% de la población en localidades de menos de 2,500 habitantes (con población publicada)")
    dic("iter_alt_pond_pob_m", "geografia", F + " (calculada)", N, "m", "Altitud media de las localidades ponderada por población; aproxima la altitud de la zona habitada, no la cafetalera")
    dic("iter_alt_mediana_loc_m", "geografia", F + " (calculada)", N, "m", "Mediana de la altitud de las localidades del municipio")
    RES["iter2020"] = {"municipios": int(len(it)), "localidades": int(len(loc)),
                       "localidades_sin_poblacion": int(loc.pob.isna().sum())}
    return it


# ---------------------------------------------------------------- CONAPO
def altitud() -> pd.DataFrame:
    """D3 (revisión manual): altitud de la zona cafetalera, calculada en 03b_altitud_cafe.py."""
    a = pd.read_csv(PROCESSED / "altitud_municipio.csv", dtype={"cvegeo": str})
    FD, FC = "Copernicus DEM GLO-90 (ESA)", "Copernicus DEM GLO-90 ponderado por MapSPAM 2020 v2r2 (IFPRI)"
    N = "municipio"
    pend = " Vacía mientras falte el zip de MapSPAM (descarga manual)" if a.geo_cafe_mapspam_ha.isna().all() else ""
    dic("geo_alt_media_mun_m", "geografia", FD, N, "m", "Elevación media de todo el municipio (píxeles de ~90 m)")
    dic("geo_cafe_franja_pct", "geografia", FC, N, "%",
        "Parte del área de café de MapSPAM del municipio que cae entre 300 y 1,800 m (la que pondera geo_alt_cafe_*)" + pend)
    dic("geo_cafe_mapspam_ha", "geografia", "MapSPAM 2020 v2r2 (IFPRI)", N, "ha",
        "Área física de café (arábica + robusta) que MapSPAM ubica en el municipio. Modelada en celdas de ~9 km; "
        "sirve para ponderar, no sustituye la superficie del SIAP. Solo ~47% cae en los cafetaleros "
        "(pone miles de ha en municipios de llanura sin café)" + pend, experimental=True)
    for c, t in [("media", "Altitud media"), ("p10", "Percentil 10 de la altitud"),
                 ("mediana", "Mediana de la altitud"), ("p90", "Percentil 90 de la altitud")]:
        dic(f"geo_alt_cafe_{c}_m", "geografia", FC, N, "m",
            f"{t} de la zona cafetalera: píxeles de ~90 m entre 300 y 1,800 m (franja agronómica, supuesto de "
            "Arturo) ponderados por el área de café de MapSPAM. Vacía si MapSPAM no pone café en esa franja del "
            "municipio; alternativa: iter_alt_pond_pob_m o geo_alt_media_mun_m." + pend)
    return a


CONAPO_COLS = {
    "POB_TOT": ("pob_tot", "personas", "Población total"),
    "ANALF": ("analf", "%", "% de población de 15 años o más analfabeta"),
    "SBASC": ("sbasc", "%", "% de población de 15 años o más sin educación básica"),
    "OVSDE": ("ovsde", "%", "% de ocupantes en viviendas sin drenaje ni excusado"),
    "OVSEE": ("ovsee", "%", "% de ocupantes en viviendas sin energía eléctrica"),
    "OVSAE": ("ovsae", "%", "% de ocupantes en viviendas sin agua entubada"),
    "OVPT": ("ovpt", "%", "% de ocupantes en viviendas con piso de tierra"),
    "VHAC": ("vhac", "%", "% de viviendas con hacinamiento"),
    "PL.5000": ("pl5000", "%", "% de población en localidades de menos de 5,000 habitantes"),
    "PO2SM": ("po2sm", "%", "% de población ocupada con ingresos de hasta 2 salarios mínimos"),
    "IM": ("im", "índice", "Índice de marginación, método DP2 (Distancias Ponderadas al cuadrado), comparable entre ediciones"),
    "GM": ("gm", "categoría", "Grado de marginación"),
    "IMN": ("imn", "índice 0-1", "Índice de marginación normalizado publicado por CONAPO"),
}
EDICIONES = (2010, 2015, 2020)


def conapo() -> pd.DataFrame:
    tablas = []
    for ed in EDICIONES:
        arch = RAW / "conapo" / (f"IMM_{ed}.xlsx" if ed == 2020 else f"IMM_DP2_{ed}.xlsx")
        d = pd.read_excel(arch, sheet_name=f"IMM_{ed}", dtype=str)
        d = d[d.CVE_ENT.str.zfill(2) == "30"].copy()
        d.columns = [re.sub(rf"_{ed}$", "", c) for c in d.columns]
        t = pd.DataFrame({"cvegeo": d.CVE_MUN.str.zfill(5).values, "edicion": ed})
        for o, (n, _, _) in CONAPO_COLS.items():
            t[n] = d[o].values if o == "GM" else num(d[o]).values
        tablas.append(t)
    largo = pd.concat(tablas, ignore_index=True)
    RES["conapo"] = largo.groupby("edicion").size().to_dict()
    return largo


def conapo_ancho(largo: pd.DataFrame) -> pd.DataFrame:
    w = []
    for ed in EDICIONES:
        t = largo[largo.edicion == ed].drop(columns="edicion").set_index("cvegeo")
        t.columns = [f"imm{ed}_{c}" for c in t.columns]
        for c in CONAPO_COLS.values():
            dic(f"imm{ed}_{c[0]}", "social", f"CONAPO, índice de marginación municipal {ed}", "municipio", c[1], c[2])
        w.append(t)
    return pd.concat(w, axis=1).reset_index()


def edicion_vigente(anio: int) -> int:
    return 2010 if anio <= 2012 else (2015 if anio <= 2017 else 2020)


# ---------------------------------------------------------------- mercado
def mercado() -> pd.DataFrame:
    F_BM = "Banco Mundial, Pink Sheet (CMO mensual)"
    arch = sorted((RAW / "mercado/banco_mundial").glob("CMO-Historical-Data-Monthly_*.xlsx"))[-1]
    bm = pd.read_excel(arch, sheet_name="Monthly Prices", header=None, dtype=str)
    nombres = bm.iloc[4].astype(str).str.strip()
    ca, cr = nombres[nombres == "Coffee, Arabica"].index[0], nombres[nombres == "Coffee, Robusta"].index[0]
    assert str(bm.iloc[5, ca]).strip() == "($/kg)"
    bm = bm.iloc[6:][[0, ca, cr]]
    bm.columns = ["periodo", "arabica", "robusta"]
    bm = bm[bm.periodo.str.fullmatch(r"\d{4}M\d{2}", na=False)]
    bm["fecha"] = pd.to_datetime(bm.periodo.str.replace("M", "-") + "-01")
    bm[["arabica", "robusta"]] = bm[["arabica", "robusta"]].apply(num)

    arch = sorted((RAW / "mercado/tipo_cambio").glob("BANXICO_FIX_SF17908_mensual_corte_*.json"))[-1]
    datos = json.loads(arch.read_text(encoding="utf-8"))["bmx"]["series"][0]["datos"]
    fx = pd.DataFrame(datos)
    fx["fecha"] = pd.to_datetime(fx.fecha, format="%d/%m/%Y")
    fx["fix"] = num(fx.dato).where(lambda s: s > 0)

    m = bm.merge(fx[["fecha", "fix"]], on="fecha", how="inner")
    m["arabica_mxn_t"] = m.arabica * 1000 * m.fix
    m["robusta_mxn_t"] = m.robusta * 1000 * m.fix
    # E2 (revisión manual): el ciclo cafetalero va de octubre de t-1 a septiembre de t y es
    # la versión principal (mer_*). La del año calendario queda como alternativa (mer_cal_*).
    m["anio_cal"] = m.fecha.dt.year
    m["anio_ciclo"] = m.fecha.dt.year + (m.fecha.dt.month >= 10).astype(int)
    inpc = inpc_anual()
    tablas = []
    for clave, pre, desc in [("anio_ciclo", "mer_", "ciclo cafetalero (octubre del año anterior a septiembre)"),
                             ("anio_cal", "mer_cal_", "año calendario")]:
        g = m.groupby(clave)
        a = pd.DataFrame({
            "meses": g.size(),
            "arabica_usd_kg": g.arabica.mean(),
            "robusta_usd_kg": g.robusta.mean(),
            "fix_mxn_usd": g.fix.mean(),
            "arabica_mxn_t": g.arabica_mxn_t.mean(),
            "robusta_mxn_t": g.robusta_mxn_t.mean(),
        })
        a = a[a.meses == 12].drop(columns="meses")
        a["arabica_real2025_mxn_t"] = a.arabica_mxn_t * (inpc.loc[2025] / inpc).reindex(a.index)
        a["robusta_real2025_mxn_t"] = a.robusta_mxn_t * (inpc.loc[2025] / inpc).reindex(a.index)
        a.columns = [pre + c for c in a.columns]
        a.index.name = "anio"
        tablas.append(a)
        dic(f"{pre}arabica_usd_kg", "mercado", F_BM, "año", "USD/kg", f"Precio internacional del café arábica (Other Milds, ICO), promedio del {desc}")
        dic(f"{pre}robusta_usd_kg", "mercado", F_BM, "año", "USD/kg", f"Precio internacional del café robusta, promedio del {desc}")
        dic(f"{pre}fix_mxn_usd", "mercado", "Banxico SIE, FIX SF17908", "año", "MXN/USD", f"Tipo de cambio FIX, promedio de los meses del {desc}")
        dic(f"{pre}arabica_mxn_t", "mercado", "Banco Mundial y Banxico (calculada)", "año", "pesos/t", f"Promedio del {desc} de (arábica USD/kg x 1000 x FIX del mes). Café verde: no es comparable directo con el precio rural del SIAP (cereza)")
        dic(f"{pre}robusta_mxn_t", "mercado", "Banco Mundial y Banxico (calculada)", "año", "pesos/t", f"Promedio del {desc} de (robusta USD/kg x 1000 x FIX del mes)")
        dic(f"{pre}arabica_real2025_mxn_t", "mercado", "calculada", "año", "pesos 2025/t", f"{pre}arabica_mxn_t x mer_factor_pesos_2025 (factor del año t)")
        dic(f"{pre}robusta_real2025_mxn_t", "mercado", "calculada", "año", "pesos 2025/t", f"{pre}robusta_mxn_t x mer_factor_pesos_2025 (factor del año t)")
    a = pd.concat(tablas, axis=1)
    a["mer_inpc"] = inpc.reindex(a.index)
    a["mer_factor_pesos_2025"] = inpc.loc[2025] / a.mer_inpc
    a = a.reset_index()
    dic("mer_inpc", "mercado", "INEGI, INPC 910392", "año", "índice", "INPC general, promedio anual del año calendario t (solo años con 12 meses)")
    dic("mer_factor_pesos_2025", "mercado", "INEGI, INPC 910392 (calculada)", "año", "factor", "INPC 2025 / INPC del año t; con él se deflactan las dos versiones (ciclo y calendario)")
    RES["mercado"] = {"anios": [int(a.anio.min()), int(a.anio.max())], "renglones": int(len(a)),
                      "anios_con_ciclo_completo": [int(a.loc[a.mer_arabica_usd_kg.notna(), "anio"].min()),
                                                   int(a.loc[a.mer_arabica_usd_kg.notna(), "anio"].max())],
                      "ultimo_mes_bm": str(bm.fecha.max().date()), "ultimo_mes_fix": str(fx.dropna().fecha.max().date())}
    return a


# ---------------------------------------------------------------- eventos
GRUPOS_CENAPRED = {
    "lluvia": {"lluvias", "lluvia", "inundacion", "tormenta severa", "tormenta electrica"},
    "ciclon": {"ciclon tropical", "tormenta tropical"},
    "sequia": {"sequia"},
    "frio": {"helada", "bajas temperaturas", "granizada"},
    "calor": {"temperatura extrema"},  # 13 de 14 son calor; la helada se pasa a "frio" (C5)
    "viento": {"fuertes vientos"},
    "remocion": {"proceso de remocion en masa", "deslizamiento", "derrumbe", "agrietamiento"},
    "incendio_forestal": {"incendio forestal"},
}
IGNORAR_FRAGMENTOS = {"sd 25"}
TIPO_A_GRUPO = {t: g for g, ts in GRUPOS_CENAPRED.items() for t in ts}


def cenapred(bus: Buscador, no_encontrados: list) -> tuple[pd.DataFrame, pd.DataFrame, tuple[int, int]]:
    c = pd.read_excel(RAW / "eventos/cenapred/Basehistorica_2000_a_2024.xlsx", dtype=str)
    c.columns = [x.strip() for x in c.columns]
    cob = (int(num(c["Año"]).min()), int(num(c["Año"]).max()))
    v = c[c["Estado"].fillna("").map(norm).str.contains(r"\bveracruz\b")].copy()
    v["anio"] = num(v["Año"]).astype("Int64")
    v["grupo"] = v["Tipo de fenómeno"].fillna("").map(norm).map(TIPO_A_GRUPO)
    # C5: fila 4403 del Excel (índice 4401), Atzalan, febrero de 2011, "heladas severas"
    assert v.loc[4401, "anio"] == 2011 and "atzalan" in norm(v.loc[4401, "Municipios Afectados"])
    v.loc[4401, "grupo"] = "frio"
    v["multiestado"] = v["Estado"].map(lambda s: len([x for x in re.split(r",| y ", s) if x.strip()]) > 1)
    v["danos_mdp"] = num(v["Total de daños (millones de pesos)"])
    v["cultivo_ha"] = num(v["Area de cultivo dañada / pastizales (h)"])
    RES["cenapred"] = {"cobertura": cob, "eventos_veracruz": int(len(v)),
                       "eventos_naturales": int(v.grupo.notna().sum()),
                       "naturales_multiestado": int((v.grupo.notna() & v.multiestado).sum()),
                       "tipos_excluidos": v.loc[v.grupo.isna(), "Tipo de fenómeno"].str.strip().value_counts().to_dict()}
    v = v[v.grupo.notna()]
    filas, n_munis = [], []
    for anio, grupo, texto in zip(v.anio, v.grupo, v["Municipios Afectados"]):
        munis, resto = bus.buscar(texto, anio)
        for f in resto:
            if f in IGNORAR_FRAGMENTOS or "xicotencatl" in f:  # C3: "SD (25)" y la lista de Tamaulipas (2000)
                continue
            no_encontrados.append({"fuente": "CENAPRED", "anio": anio, "fragmento": f, "texto": texto})
        n_munis.append(len(munis))
        for m in munis:
            filas.append({"cvegeo": m, "anio": anio, "grupo": grupo})
    v["n_munis"] = n_munis
    em = pd.DataFrame(filas)
    mun = em.pivot_table(index=["cvegeo", "anio"], columns="grupo", aggfunc="size", fill_value=0)
    mun.columns = [f"ev_cenapred_{g}_n" for g in mun.columns]
    for g in GRUPOS_CENAPRED:
        mun[f"ev_cenapred_{g}_n"] = mun.get(f"ev_cenapred_{g}_n", 0)
    mun = mun[[f"ev_cenapred_{g}_n" for g in GRUPOS_CENAPRED]]
    mun["ev_cenapred_total_n"] = mun.sum(axis=1)
    g = v.groupby("anio")
    est = pd.DataFrame({
        "est_cenapred_n": g.size(),
        "est_cenapred_sin_municipio_n": g.n_munis.apply(lambda s: int((s == 0).sum())),
        "est_cenapred_danos_mdp": g.danos_mdp.sum(min_count=1),
        "est_cenapred_cultivo_ha": g.cultivo_ha.sum(min_count=1),
    })
    RES["cenapred"]["eventos_sin_municipio_reconocido"] = int((v.n_munis == 0).sum())
    RES["cenapred"]["asignaciones_municipio_evento"] = int(len(em))
    return mun.reset_index(), est.reset_index(), cob


def declaratorias(bus: Buscador, no_encontrados: list) -> tuple[pd.DataFrame, dict]:
    base = RAW / "eventos/cnpc_datosgob"
    salida, cobertura = [], {}
    for tipo, arch, col_anio in [("desastre", "declaratorias_desastre_4to_trim_2025.csv", "anio"),
                                 ("emergencia", "declaratorias_emergencia_4to_trim_2025.csv", "anio_ocurrencia_evento")]:
        d = pd.read_csv(base / arch, dtype=str, encoding="utf-8").replace("sin dato", np.nan)
        anio = num(d[col_anio]).where(lambda s: s.between(1990, 2100))
        # Fila desalineada / año faltante: se toma del boletín (BDE-006-2022) o de su fecha
        if "boletin_prensa" in d.columns:
            del_boletin = num(d.boletin_prensa.str.extract(r"(\d{4})\s*$", expand=False))
            arreglados = int((anio.isna() & del_boletin.notna()).sum())
            anio = anio.fillna(del_boletin)
        else:
            arreglados = 0
        d["anio"] = anio.astype("Int64")
        cobertura[tipo] = (int(d.anio.min()), int(d.anio.max()))
        RES.setdefault("declaratorias", {})[tipo] = {
            "nacional": int(len(d)), "anio_reparado": arreglados, "sin_anio": int(d.anio.isna().sum()),
            "cobertura": cobertura[tipo]}
        v = d[d.entidad_federativa.fillna("").map(norm).str.contains(r"\bveracruz\b")]
        RES["declaratorias"][tipo]["veracruz"] = int(len(v))
        for r in v.itertuples():
            munis, resto = bus.buscar(r.nombre_municipios_corroborados, r.anio)
            for f in resto:
                no_encontrados.append({"fuente": f"CNPC {tipo}", "anio": r.anio, "fragmento": f,
                                       "texto": r.nombre_municipios_corroborados})
            declarados = num(pd.Series([r.numero_municipios_corroborados])).iloc[0]
            if pd.notna(declarados) and declarados != len(munis):
                no_encontrados.append({"fuente": f"CNPC {tipo}", "anio": r.anio,
                                       "fragmento": f"conteo: declarados {int(declarados)}, reconocidos {len(munis)}",
                                       "texto": r.nombre_municipios_corroborados})
            hidro = norm(r.tipo_fenomeno or "") == "hidrometeorologico"
            for m in munis:
                salida.append({"cvegeo": m, "anio": r.anio, "tipo": tipo, "hidro": int(hidro)})
    e = pd.DataFrame(salida)
    t = e.groupby(["cvegeo", "anio", "tipo"]).agg(n=("hidro", "size"), h=("hidro", "sum")).unstack("tipo", fill_value=0)
    out = pd.DataFrame(index=t.index)
    for tipo in ("desastre", "emergencia"):
        out[f"dec_{tipo}_n"] = t[("n", tipo)] if ("n", tipo) in t.columns else 0
        out[f"dec_{tipo}_hidro_n"] = t[("h", tipo)] if ("h", tipo) in t.columns else 0
    return out.reset_index(), cobertura


CICLONES_DOF = ("dean", "karl", "matthew", "arlene", "ernesto", "katia")


def ciclones_dof(bus: Buscador, no_encontrados: list) -> pd.DataFrame:
    """C1: municipios de las declaratorias del DOF de los ciclones grandes (captura manual de Arturo).

    Cada entrada del archivo va separada por una línea de guiones. Solo cuentan las
    DECLARATORIAS (los avisos de término repiten la misma lista) y se toma la lista del
    Artículo 1o, que es la que se declaró (no la que pidió el gobierno del estado).
    Desde la sesión 4 sirve para validar el Sistema de Consulta de Declaratorias y para
    agregarle la declaratoria de desastre de Dean 2007 (66 municipios), que no trae.
    """
    texto = (RAW / "eventos/dof/dof_huracanes_veracruz_captura_manual.txt").read_text(encoding="utf-8")
    entradas = [e.strip() for e in re.split(r"^-{5,}.*$", texto, flags=re.M) if e.strip()]
    filas, revisadas = [], []
    for e in entradas:
        titulo = e.splitlines()[0].strip()
        tn = norm(titulo)
        if not tn.startswith("declaratoria de"):
            continue
        tipo = "desastre" if tn.startswith("declaratoria de desastre") else "emergencia"
        evento = next(c for c in CICLONES_DOF if re.search(rf"\b{c}\b", tn))
        anio = int(re.search(r"\b(20\d\d)\b", titulo).group(1))
        n_tit = re.search(r"\ben (\d+) municipios\b", tn)
        n_tit = int(n_tit.group(1)) if n_tit else 1
        art = next(l for l in e.splitlines() if re.match(r"\s*Art[ií]culo 1o", l))
        lista = re.search(r"[Mm]unicipios? de (.+?),? del Estado de Veracruz", art).group(1)
        munis, resto = bus.buscar(lista, anio)
        for f in resto:
            no_encontrados.append({"fuente": f"DOF {evento} {tipo}", "anio": anio, "fragmento": f, "texto": lista})
        if len(munis) != n_tit:
            no_encontrados.append({"fuente": f"DOF {evento} {tipo}", "anio": anio,
                                   "fragmento": f"conteo: título {n_tit}, reconocidos {len(munis)}", "texto": lista})
        revisadas.append({"evento": evento, "anio": anio, "tipo": tipo, "municipios_titulo": n_tit,
                          "reconocidos": len(munis)})
        filas += [{"evento": evento, "anio": anio, "tipo": tipo, "cvegeo": m} for m in munis]
    largo = pd.DataFrame(filas).drop_duplicates()
    largo.to_csv(PROCESSED / "ciclones_dof_municipio.csv", index=False, encoding="utf-8")
    RES["ciclones_dof"] = {"declaratorias": revisadas, "municipio_evento_tipo": int(len(largo))}
    return largo


# Sistema de Consulta de Declaratorias (CENAPRED), una fila por municipio-declaratoria
ATLAS_COLS = ["id", "estado", "cve_ent", "municipio", "cvegeo", "tipo", "clasificacion", "fenomeno",
              "f_pub", "f_ini", "f_fin", "obs"]
TIPOS_DECL = {"desastre": "desastre", "emergencia": "emergencia", "contingencia climatologica": "contingencia"}
FEN_A_GRUPO = {norm(k): v for k, v in {
    "Ciclón Tropical": "ciclon", "Lluvias": "lluvia", "Inundación": "lluvia",
    "Bajas Temperaturas": "frio", "Nevadas, Heladas, Granizadas": "frio", "Heladas": "frio",
    "Granizadas": "frio", "Sequía": "sequia"}.items()}
GRUPOS_DECL = ("ciclon", "lluvia", "frio", "sequia", "otro")
# Fernand e Ingrid vienen como "Lluvias"; la observación dice que fue un ciclón ("C.T. Ingrid")
RE_CICLON = r"\b(huracan|tormenta tropical|ciclon|depresion tropical|c t)\b"


def declaratorias_atlas(dof: pd.DataFrame) -> tuple[pd.DataFrame, tuple[int, int]]:
    """Declaratorias 2000-2024 del Sistema de Consulta de CENAPRED (C1 y C2, sesión 4).

    - Año: el de la fecha de inicio del fenómeno; si el inicio es posterior a la
      publicación (error de captura), el de la publicación.
    - Grupo: ciclón si el tipo es "Ciclón Tropical" o la observación nombra huracán,
      tormenta o depresión tropical; si no, según el tipo de fenómeno.
    - Ciclones: se suma la captura del DOF de Arturo (agrega Dean 2007, desastre).
    """
    d = pd.read_csv(RAW / "eventos/cenapred/declaratorias_atlas_veracruz_2000_2024.csv",
                    encoding="latin-1", names=ATLAS_COLS, header=0)
    d["cvegeo"] = d.cvegeo.astype(int).astype(str).str.zfill(5)
    for c in ("f_pub", "f_ini", "f_fin"):
        d[c] = pd.to_datetime(d[c], format="%d/%m/%Y")
    invertidas = d.f_ini > d.f_pub
    d["anio"] = d.f_ini.dt.year.where(~invertidas, d.f_pub.dt.year).astype(int)
    d["tipo"] = d.tipo.map(norm).map(TIPOS_DECL)
    assert d.tipo.notna().all()
    d["grupo"] = d.fenomeno.map(norm).map(FEN_A_GRUPO).fillna("otro")
    d.loc[d.obs.fillna("").map(norm).str.contains(RE_CICLON), "grupo"] = "ciclon"
    dup = d.duplicated(["cvegeo", "tipo", "fenomeno", "obs", "f_pub", "f_ini"])
    d = d[~dup]
    cob = (int(d.anio.min()), int(d.anio.max()))

    llave = ["cvegeo", "anio"]
    por_tipo = d.pivot_table(index=llave, columns="tipo", values="id", aggfunc="size", fill_value=0)
    por_grupo = d.pivot_table(index=llave, columns="grupo", values="id", aggfunc="size", fill_value=0)
    out = pd.DataFrame(index=por_tipo.index)
    for t in TIPOS_DECL.values():
        out[f"decl_{t}_n"] = por_tipo.get(t, 0)
    for g in GRUPOS_DECL:
        out[f"decl_{g}_n"] = por_grupo.get(g, 0)

    # Ciclón por tipo de declaratoria (0/1), con la captura del DOF
    cic = d.loc[(d.grupo == "ciclon") & d.tipo.isin(["desastre", "emergencia"]), llave + ["tipo"]].drop_duplicates()
    dof_l = dof[llave + ["tipo"]].drop_duplicates()
    solo_dof = dof_l.merge(cic, how="left", indicator=True).query("_merge == 'left_only'").drop(columns="_merge")
    cic = pd.concat([cic, dof_l]).drop_duplicates()
    w = (cic.assign(v=1).pivot_table(index=llave, columns="tipo", values="v", aggfunc="max")
         .rename(columns=lambda t: f"decl_ciclon_{t}"))
    out = out.join(w, how="outer")

    # Validación contra el DOF: misma declaratoria = mismo año, tipo y nombre del ciclón
    obs = d.obs.fillna("").map(norm)
    val = []
    for (ev, anio, tipo), g in dof.groupby(["evento", "anio", "tipo"]):
        nombre = "mathew" if ev == "matthew" else ev  # así viene escrito en el Sistema de Consulta
        a = set(d.loc[(d.anio == anio) & (d.tipo == tipo) & obs.str.contains(nombre), "cvegeo"])
        val.append({"evento": ev, "anio": int(anio), "tipo": tipo, "dof": int(g.cvegeo.nunique()),
                    "sistema_consulta": len(a), "en_ambos": len(a & set(g.cvegeo))})
    RES["declaratorias_atlas"] = {
        "cobertura": cob, "filas": int(len(d) + dup.sum()), "duplicadas_quitadas": int(dup.sum()),
        "inicio_despues_de_publicacion": int(invertidas.sum()),
        "por_tipo": d.tipo.value_counts().to_dict(), "por_grupo": d.grupo.value_counts().to_dict(),
        "validacion_dof": val,
        "ciclon_agregado_por_dof": solo_dof.assign(anio=solo_dof.anio.astype(int)).to_dict("records"),
    }
    return out.reset_index(), cob


def eventos(mun_cat: pd.DataFrame, bus: Buscador) -> tuple[pd.DataFrame, pd.DataFrame]:
    no_enc: list = []
    cen_m, cen_e, cob_cen = cenapred(bus, no_enc)
    dec_m, cob_dec = declaratorias(bus, no_enc)
    dof = ciclones_dof(bus, no_enc)
    atl, cob_atl = declaratorias_atlas(dof)
    assert set(atl.cvegeo) <= set(mun_cat.cvegeo)
    rejilla = pd.MultiIndex.from_product([mun_cat.cvegeo, list(ANIOS)], names=["cvegeo", "anio"]).to_frame(index=False)
    ev = (rejilla.merge(cen_m, on=["cvegeo", "anio"], how="left").merge(dec_m, on=["cvegeo", "anio"], how="left")
          .merge(atl, on=["cvegeo", "anio"], how="left"))
    cols_cic = [c for c in ev.columns if c.startswith("decl_")]
    dentro = ev.anio.between(*cob_atl)
    ev.loc[dentro, cols_cic] = ev.loc[dentro, cols_cic].fillna(0)
    ev.loc[~dentro, cols_cic] = np.nan
    ev["decl_ciclon"] = ev[["decl_ciclon_desastre", "decl_ciclon_emergencia"]].max(axis=1, skipna=False)
    cols_cic.append("decl_ciclon")
    cols_cen = [c for c in ev.columns if c.startswith("ev_cenapred_")]
    dentro = ev.anio.between(*cob_cen)
    ev.loc[dentro, cols_cen] = ev.loc[dentro, cols_cen].fillna(0)
    for tipo, (a0, a1) in cob_dec.items():
        cs = [f"dec_{tipo}_n", f"dec_{tipo}_hidro_n"]
        dentro = ev.anio.between(a0, a1)
        ev.loc[dentro, cs] = ev.loc[dentro, cs].fillna(0)
        ev.loc[~dentro, cs] = np.nan
    cnum = cols_cen + [c for c in ev.columns if c.startswith("dec_")] + cols_cic
    ev[cnum] = ev[cnum].astype("Float64")
    # Acuerdo con CNPC en los años que cubren las dos fuentes (¿el municipio tuvo declaratoria?)
    acuerdo = {}
    for tipo, (a0, a1) in cob_dec.items():
        m = ev.anio.between(max(a0, cob_atl[0]), min(a1, cob_atl[1]))
        a, b = ev.loc[m, f"dec_{tipo}_n"] > 0, ev.loc[m, f"decl_{tipo}_n"] > 0
        acuerdo[tipo] = {"anios": [max(a0, cob_atl[0]), min(a1, cob_atl[1])], "municipio_anio": int(m.sum()),
                         "coinciden": round(float((a == b).mean()), 4), "con_declaratoria_cnpc": int(a.sum()),
                         "con_declaratoria_atlas": int(b.sum()), "solo_cnpc": int((a & ~b).sum()),
                         "solo_atlas": int((~a & b).sum())}
    RES["declaratorias_atlas"]["acuerdo_cnpc"] = acuerdo

    est = pd.DataFrame({"anio": list(ANIOS)}).merge(cen_e, on="anio", how="left")
    dentro = est.anio.between(*cob_cen)
    est.loc[dentro, ["est_cenapred_n", "est_cenapred_sin_municipio_n"]] = est.loc[dentro, ["est_cenapred_n", "est_cenapred_sin_municipio_n"]].fillna(0)

    F = f"CENAPRED, base histórica {cob_cen[0]}-{cob_cen[1]}"
    for g, ts in GRUPOS_CENAPRED.items():
        dic(f"ev_cenapred_{g}_n", "eventos", F, "municipio-año", "eventos",
            f"Eventos que nombran al municipio, tipo: {', '.join(sorted(ts))}. Vacío fuera de {cob_cen[0]}-{cob_cen[1]}"
            + {"frio": ". Incluye la fila 4403 (Atzalan, feb-2011, heladas), registrada como temperatura extrema",
               "calor": ". Sin la fila 4403, que es helada y va en frio"}.get(g, ""))
    dic("ev_cenapred_total_n", "eventos", F, "municipio-año", "eventos", "Suma de los grupos anteriores")
    FA = (f"CENAPRED, Sistema de Consulta de Declaratorias {cob_atl[0]}-{cob_atl[1]} "
          "(atlasnacionalderiesgos.gob.mx/apps/Declaratorias)")
    fuera = f"Año = inicio del fenómeno. Vacío fuera de {cob_atl[0]}-{cob_atl[1]}"
    dic("decl_desastre_n", "eventos", FA, "municipio-año", "declaratorias",
        f"Declaratorias de desastre que incluyen al municipio (cualquier fenómeno). {fuera}")
    dic("decl_emergencia_n", "eventos", FA, "municipio-año", "declaratorias",
        f"Declaratorias de emergencia que incluyen al municipio (cualquier fenómeno). {fuera}")
    dic("decl_contingencia_n", "eventos", FA, "municipio-año", "declaratorias",
        "Declaratorias de contingencia climatológica (apoyo agropecuario de SAGARPA; la fuente solo las trae "
        f"de 2004 a 2013, después el programa cambió). {fuera}")
    textos = {"ciclon": "por ciclón tropical: tipo \"Ciclón Tropical\" u observación que nombra huracán, tormenta o "
                        "depresión tropical (Fernand 2013 e Ingrid 2013 vienen como \"Lluvias\")",
              "lluvia": "por lluvias o inundación que no son de un ciclón",
              "frio": "por bajas temperaturas, heladas, nevadas o granizadas",
              "sequia": "por sequía",
              "otro": "por otros fenómenos (vientos, temperatura extrema, deslaves, sismos, marea roja)"}
    for g in GRUPOS_DECL:
        dic(f"decl_{g}_n", "eventos", FA, "municipio-año", "declaratorias",
            f"Declaratorias de cualquier tipo (desastre, emergencia o contingencia) {textos[g]}. {fuera}")
    FC = FA + " y captura del DOF de Arturo (data/processed/ciclones_dof_municipio.csv)"
    for t in ("desastre", "emergencia"):
        dic(f"decl_ciclon_{t}", "eventos", FC, "municipio-año", "0/1",
            f"1 si el municipio está en una declaratoria de {t} por ciclón tropical (misma regla que decl_ciclon_n). "
            "Incluye Stan 2005 y Barry y Fernand 2013. El DOF agrega la declaratoria de desastre de Dean 2007 "
            f"(66 municipios), que el Sistema de Consulta no trae. {fuera}")
    dic("decl_ciclon", "eventos", FC, "municipio-año", "0/1", "Máximo de decl_ciclon_desastre y decl_ciclon_emergencia")
    for tipo, (a0, a1) in cob_dec.items():
        dic(f"dec_{tipo}_n", "eventos", f"CNPC, declaratorias de {tipo} (datos.gob.mx)", "municipio-año", "declaratorias",
            f"Declaratorias de {tipo} que incluyen al municipio (cualquier fenómeno). Vacío fuera de {a0}-{a1}. "
            f"Para 2003-2024 la principal es decl_{tipo}_n; esta sirve para 2025 y como contraste")
        dic(f"dec_{tipo}_hidro_n", "eventos", f"CNPC, declaratorias de {tipo}", "municipio-año", "declaratorias",
            f"Declaratorias de {tipo} por fenómeno hidrometeorológico. Vacío fuera de {a0}-{a1}")
    dic("est_cenapred_n", "eventos", F, "estado-año", "eventos", "Eventos naturales (grupos de ev_cenapred) registrados en Veracruz en el año")
    dic("est_cenapred_sin_municipio_n", "eventos", F, "estado-año", "eventos", "De ellos, sin municipio reconocible (\"Varios municipios\")")
    dic("est_cenapred_danos_mdp", "eventos", F, "estado-año", "millones de pesos nominales", "Suma del total de daños de esos eventos (no se reparte entre municipios)")
    dic("est_cenapred_cultivo_ha", "eventos", F, "estado-año", "ha", "Suma del área de cultivo o pastizal dañada de esos eventos")

    ne = pd.DataFrame(no_enc)
    ne.to_csv(SALIDA / "eventos_nombres_no_encontrados.csv", index=False, encoding="utf-8")
    RES["eventos"] = {"cobertura_cenapred": cob_cen, "cobertura_declaratorias": cob_dec,
                      "fragmentos_no_encontrados": int(len(ne))}
    return ev, est


# ---------------------------------------------------------------- diccionario del panel SIAP
def dic_panel_siap(cols: list[str]) -> None:
    F, N = "SIAP (cierre agrícola)", "municipio-año"
    defs = {
        "cvegeo": ("INEGI", "", "Clave geoestadística municipal"),
        "cve_mun": ("INEGI", "", "Clave del municipio dentro del estado"),
        "municipio": ("INEGI", "", "Nombre oficial"),
        "nomddr": (F, "", "Distrito de Desarrollo Rural (SIAP)"),
        "anio": ("", "año", "Año agrícola del SIAP"),
        "reporta_siap": (F, "0/1", "1 si el SIAP publica café para el municipio en el año; 0 = sin reporte (variables vacías, no cero)"),
        "siap_sin_cosecha_nulo": (F, "0/1", "1 si el SIAP traía sembrada > 0 con cosecha y siniestro en 0; se tomó como falta de captura y cosechada, siniestrada, producción, valor, rendimiento y precio quedan vacíos (revisión A4)"),
        "atipico_revision": (F, "0/1", "1 en Catemaco 2006-2008: 6 t/ha con cifras repetidas; OBSERVACAFE trae lo mismo. Dato conservado (revisión A3)"),
        "obs_cero_dudoso": ("SIAP y OBSERVACAFE", "0/1", "1 en Acatlán y Altotonga 2009: el SIAP no publica y OBSERVACAFE trae 0, que no es creíble. Sigue vacío (revisión A5)"),
        "sembrada_ha": (F, "ha", "Superficie sembrada (riego + temporal)"),
        "sembrada_riego_ha": (F, "ha", "Superficie sembrada de riego"),
        "pct_riego": (F, "%", "100 * sembrada_riego_ha / sembrada_ha"),
        "cosechada_ha": (F, "ha", "Superficie cosechada"),
        "siniestrada_ha": (F, "ha", "Superficie siniestrada"),
        "pct_siniestrada": (F, "%", "100 * siniestrada_ha / sembrada_ha"),
        "produccion_t": (F, "t", "Producción de café cereza. Fuente principal de producción (revisión A2); el CA2022 solo describe la estructura productiva"),
        "rendimiento_t_ha": (F, "t/ha", "produccion_t / cosechada_ha"),
        "precio_pesos_t": (F, "pesos/t", "Precio medio rural = valor_pesos / produccion_t"),
        "valor_pesos": (F, "pesos", "Valor de la producción"),
        "factor_pesos_2025": ("INEGI, INPC 910392", "factor", "INPC 2025 / INPC del año"),
        "precio_real_2025_t": (F, "pesos 2025/t", "precio_pesos_t x factor_pesos_2025"),
        "valor_real_2025": (F, "pesos 2025", "valor_pesos x factor_pesos_2025"),
        "anios_con_cosecha": (F, "años", "Años de 2003-2025 con superficie cosechada > 0"),
        "cafetalero_8": (F, "0/1", "Cosecha en >= 8 años"),
        "cafetalero_10": (F, "0/1", "Cosecha en >= 10 años (definición principal del PRD)"),
        "cafetalero_12": (F, "0/1", "Cosecha en >= 12 años"),
    }
    for c in cols:
        f, u, d = defs.get(c, (F, "", ""))
        dic(c, "produccion" if c not in ("cvegeo", "cve_mun", "municipio", "nomddr", "anio") else "llave", f,
            "municipio" if c in ("cvegeo", "cve_mun", "municipio", "nomddr", "anios_con_cosecha") or c.startswith("cafetalero") else N,
            u, d)


# ---------------------------------------------------------------- principal
def main() -> None:
    panel = pd.read_csv(PROCESSED / "panel_cafe_municipio_anio.csv", dtype={"cvegeo": str})
    clima = pd.read_csv(PROCESSED / "clima_municipio_anio.csv", dtype={"cvegeo": str})
    dclima = pd.read_csv(PROCESSED / "diccionario_clima_municipio_anio.csv")
    n0 = len(panel)
    dic_panel_siap(list(panel.columns))

    mun, loc = catalogo_iter()
    bus = Buscador(mun)

    ca = censo_agropecuario(bus)
    it = iter2020(mun, loc)
    cl = conapo()
    estatico = (mun[["cvegeo", "NOM_MUN"]].rename(columns={"NOM_MUN": "municipio"})
                .merge(it, on="cvegeo", how="left").merge(ca, on="cvegeo", how="left")
                .merge(conapo_ancho(cl), on="cvegeo", how="left")
                .merge(altitud(), on="cvegeo", how="left", validate="1:1"))
    assert len(estatico) == 212 and estatico.cvegeo.is_unique
    estatico.to_csv(PROCESSED / "municipio_estatico.csv", index=False, encoding="utf-8")

    mer = mercado()
    mer.to_csv(PROCESSED / "mercado_anio.csv", index=False, encoding="utf-8")

    ev, est = eventos(mun, bus)
    ev.to_csv(PROCESSED / "eventos_municipio_anio.csv", index=False, encoding="utf-8")
    est.to_csv(PROCESSED / "eventos_estado_anio.csv", index=False, encoding="utf-8")

    # CONAPO vigente por año
    vig = panel[["cvegeo", "anio"]].copy()
    vig["imm_vig_edicion"] = vig.anio.map(edicion_vigente)
    vig = vig.merge(cl.rename(columns={"edicion": "imm_vig_edicion"}), on=["cvegeo", "imm_vig_edicion"], how="left")
    vig = vig.rename(columns={c[0]: f"imm_vig_{c[0]}" for c in CONAPO_COLS.values()})
    dic("imm_vig_edicion", "social", "CONAPO", "municipio-año", "año", "Edición de CONAPO asignada al año: <= 2012 -> 2010, 2013-2017 -> 2015, >= 2018 -> 2020")
    for c in CONAPO_COLS.values():
        dic(f"imm_vig_{c[0]}", "social", "CONAPO, edición vigente", "municipio-año", c[1], c[2] + " de la edición vigente. Comparable entre ediciones: 2010 y 2015 están recalculados con el método DP2 de CONAPO 2020")

    # Unión
    clima_cols = [c for c in clima.columns if c not in ("municipio", "cafetalero_10")]
    # E1 (revisión manual): además del clima del mismo año va el del año anterior (prefijo ant_)
    ant = clima[clima_cols].copy()
    ant["anio"] = ant.anio + 1
    ant = ant.rename(columns={c: f"ant_{c}" for c in clima_cols if c not in ("cvegeo", "anio")})
    p = (panel
         .merge(clima[clima_cols], on=["cvegeo", "anio"], how="left", validate="1:1")
         .merge(ant, on=["cvegeo", "anio"], how="left", validate="1:1")
         .merge(vig, on=["cvegeo", "anio"], how="left", validate="1:1")
         .merge(mer, on="anio", how="left", validate="m:1")
         .merge(ev, on=["cvegeo", "anio"], how="left", validate="1:1")
         .merge(est, on="anio", how="left", validate="m:1")
         .merge(estatico.drop(columns="municipio"), on="cvegeo", how="left", validate="m:1"))
    assert len(p) == n0 and not p.duplicated(["cvegeo", "anio"]).any()
    p.to_csv(PROCESSED / "panel_completo_municipio_anio.csv", index=False, encoding="utf-8")

    # Diccionario completo, en el orden de las columnas del panel
    dc = dclima[~dclima.variable.isin(["cvegeo", "municipio", "cafetalero_10", "anio"])].assign(
        bloque="clima", nivel="municipio-año")
    da = dc.assign(variable="ant_" + dc.variable, bloque="clima_anterior",
                   definicion="Año anterior (t-1): " + dc.definicion.astype(str))
    d = pd.concat([pd.DataFrame(DIC), dc, da], ignore_index=True).drop_duplicates("variable")
    # D1 (revisión manual): cada % del CA2022 está sobre su subgrupo (bases anidadas). Se
    # comprobó con los 2,497 municipios del país: los subporcentajes superan al padre en
    # cientos de municipios y la suma de programas pasa de 100 en 1,715.
    anidado = d.variable.str.startswith("ca22_") & d.definicion.str.contains(r"\(base", na=False)
    d.loc[anidado, "definicion"] += ". Base anidada verificada con los 2,497 municipios del país"
    faltan = [c for c in p.columns if c not in set(d.variable)]
    assert not faltan, f"Columnas sin diccionario: {faltan}"
    d = d.set_index("variable").loc[list(p.columns)].reset_index()
    d = d[["variable", "bloque", "nivel", "fuente", "unidad", "definicion", "experimental"]]
    d.to_csv(PROCESSED / "diccionario_panel_completo.csv", index=False, encoding="utf-8")

    # Calidad: faltantes en los cafetaleros 2003-2025
    caf = p[p.cafetalero_10 == 1]
    falt = pd.DataFrame({"variable": p.columns, "bloque": d.bloque.values,
                         "pct_faltante_cafetaleros": (100 * caf.isna().mean()).round(2).values,
                         "pct_faltante_cafetaleros_con_reporte": (100 * caf[caf.reporta_siap == 1].isna().mean()).round(2).values})
    falt.to_csv(SALIDA / "uniones_faltantes_por_columna.csv", index=False, encoding="utf-8")

    sin_cafe_ca = caf.loc[caf.ca22_reporta_cafe == 0, "municipio"].unique().tolist()
    s22 = p[(p.anio == 2022) & (p.cafetalero_10 == 1)].copy()
    s22["razon"] = s22.ca22_cafe_produccion_t / s22.produccion_t
    fuera = s22[(s22.razon > 3) | (s22.razon < 1 / 3)].sort_values("razon")
    RES["panel_completo"] = {
        "renglones": int(len(p)), "columnas": int(p.shape[1]),
        "por_bloque": d.bloque.value_counts().to_dict(),
        "cafetaleros_10": int(caf.cvegeo.nunique()),
        "cafetaleros_sin_cafe_en_ca2022": sin_cafe_ca,
        "ca2022_vs_siap_2022_cafetaleros_t": {
            "ca2022": round(float(s22.ca22_cafe_produccion_t.sum()), 1),
            "siap": round(float(s22.produccion_t.sum()), 1),
            "correlacion_municipal": round(float(s22[["ca22_cafe_produccion_t", "produccion_t"]].corr().iloc[0, 1]), 3),
            "razon_mediana_ca_siap": round(float(s22.razon.median()), 3),
            "sup_cosechada_ca_entre_siap": round(float(s22.ca22_cafe_sup_cosechada_ha.sum() / s22.cosechada_ha.sum()), 3),
            "municipios_razon_fuera_de_1/3_a_3": dict(zip(fuera.municipio, fuera.razon.round(2)))},
        "cafetaleros_up_cafe_confidencial_ca2022": caf.loc[caf.ca22_cafe_up_confidencial == 1, "municipio"].unique().tolist(),
        "columnas_con_mas_de_20pct_faltante_cafetaleros": falt.loc[falt.pct_faltante_cafetaleros > 20, "variable"].tolist(),
    }
    guardar_json(RES, "uniones_resumen.json")
    print(json.dumps(RES, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
