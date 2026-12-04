"""Mercado: precio internacional del café, tipo de cambio e inflación.

1. Banco Mundial, Commodity Markets "Pink Sheet", precios mensuales desde 1960
   (arábica y robusta en USD/kg). Sustituye a los PDF mensuales de la ICO del PRD
   porque es una serie larga en un solo archivo; la serie de la ICO 1990-2022 ya se
   bajó del Observatorio UV y sirve para validar.
   La URL cambia cada mes; la de abajo es la edición publicada en noviembre de 2026.
   Página: https://www.worldbank.org/en/research/commodity-markets
2. Tipo de cambio peso-dólar, promedio mensual (Reserva Federal, serie H.10,
   vía FRED, EXMXUS) y diario (DEXMXUS). La API de Banxico (SIE) exige token.
3. Índice Nacional de Precios al Consumidor de México (OCDE vía FRED,
   MEXCPIALLMINMEI), para deflactar precios y valores en pesos.
"""
from _descarga import RAW, descargar

WB = "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="

ARCHIVOS = [
    (WB + "CMO-Historical-Data-Monthly.xlsx", "banco_mundial/CMO-Historical-Data-Monthly_2026-11.xlsx",
     "Banco Mundial", "Pink Sheet, precios mensuales de materias primas, edición noviembre 2026"),
    (WB + "CMO-Pink-Sheet-November-2026.pdf", "banco_mundial/CMO-Pink-Sheet-November-2026.pdf",
     "Banco Mundial", "Pink Sheet noviembre 2026 (notas y definiciones de las series)"),
    (FRED + "EXMXUS", "tipo_cambio/FRED_EXMXUS_mensual.csv", "FRED (Fed H.10)",
     "Pesos por dólar, promedio mensual"),
    (FRED + "DEXMXUS", "tipo_cambio/FRED_DEXMXUS_diario.csv", "FRED (Fed H.10)",
     "Pesos por dólar, diario (mediodía, Nueva York)"),
    (FRED + "MEXCPIALLMINMEI", "inflacion/FRED_MEXCPIALLMINMEI_mensual.csv", "FRED (OCDE)",
     "Índice de precios al consumidor de México, mensual, 2015=100"),
]


def main() -> None:
    for url, rel, fuente, nota in ARCHIVOS:
        print(f"{fuente}: {rel}")
        # FRED deja colgadas las peticiones de Python con User-Agent de navegador
        # (verificado el 2026-12-01); con un cliente genérico responde de inmediato.
        extra = {"headers": {"User-Agent": "curl/8.0"}} if url.startswith(FRED) else {}
        descargar(url, RAW / "mercado" / rel, fuente, nota, timeout=60, **extra)


if __name__ == "__main__":
    main()
