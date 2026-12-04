"""Mercado con token: INPC de INEGI y tipo de cambio FIX de Banxico.

Completa 07_mercado.py, cuyas series de FRED tienen dos límites:
- El INPC de la OCDE en FRED (MEXCPIALLMINMEI) se corta en julio de 2024.
- El tipo de cambio H.10 de la Reserva Federal no es el FIX oficial de Banxico.

1. INEGI, API de indicadores (BIE), serie 910392 "Índice general" del INPC,
   mensual, base 2a. quincena de julio 2018 = 100, desde 1969.
   La serie 628194 que se usaba antes es la misma (mismos valores) pero INEGI la
   dejó de actualizar en julio de 2024; la 910392 es su continuación.
   Documentación: https://www.inegi.org.mx/servicios/api_indicadores.html
2. Banxico, API del SIE:
   - SF43718: FIX diario (pesos por dólar, fecha de determinación), desde 1991.
   - SF17908: FIX, promedio mensual, desde 1991.
   Documentación: https://www.banxico.org.mx/SieAPIRest/service/v1/

Los tokens se leen de INEGI_TOKEN y BANXICO_TOKEN (variable de entorno o archivo
.env en la raíz, que está en .gitignore). Los JSON se guardan tal como los
devuelve la API; el nombre lleva el mes de corte para que cada corte sea un
crudo nuevo y no se sobrescriba. En el manifiesto la URL va sin token.
"""
from datetime import date

from _descarga import RAW, descargar, leer_token

CORTE = date.today().strftime("%Y-%m")
INEGI = ("https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/"
         "INDICATOR/{ind}/es/00/false/BIE-BISE/2.0/{token}?type=json")
BANXICO = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/{serie}/datos/{ini}/{fin}"

INEGI_SERIES = [
    ("910392", "inflacion/INEGI_INPC_910392_mensual_corte_{c}.json",
     "INPC índice general, mensual, base 2Q jul 2018=100"),
]
BANXICO_SERIES = [
    ("SF43718", "1991-11-01", "tipo_cambio/BANXICO_FIX_SF43718_diario_corte_{c}.json",
     "Tipo de cambio FIX, pesos por dólar, diario"),
    ("SF17908", "1991-01-01", "tipo_cambio/BANXICO_FIX_SF17908_mensual_corte_{c}.json",
     "Tipo de cambio FIX, pesos por dólar, promedio mensual"),
]


def main() -> None:
    token = leer_token("INEGI_TOKEN")
    if not token:
        print("INEGI: falta INEGI_TOKEN en .env; se omite el INPC.")
    else:
        for ind, rel, nota in INEGI_SERIES:
            print(f"INEGI: {ind}")
            descargar(INEGI.format(ind=ind, token=token), RAW / "mercado" / rel.format(c=CORTE),
                      "INEGI (BIE)", nota, timeout=120,
                      url_registro=INEGI.format(ind=ind, token="<INEGI_TOKEN>"))

    token = leer_token("BANXICO_TOKEN")
    if not token:
        print("Banxico: falta BANXICO_TOKEN en .env; se omite el FIX.")
    else:
        fin = date.today().isoformat()
        for serie, ini, rel, nota in BANXICO_SERIES:
            print(f"Banxico: {serie}")
            url = BANXICO.format(serie=serie, ini=ini, fin=fin)
            # El token va en el encabezado Bmx-Token, así que la URL ya está limpia
            descargar(url, RAW / "mercado" / rel.format(c=CORTE), "Banxico (SIE)", nota,
                      timeout=120, headers={"Bmx-Token": token, "Accept": "application/json"})


if __name__ == "__main__":
    main()
