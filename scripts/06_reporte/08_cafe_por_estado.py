"""Café cereza por estado con los mismos archivos del SIAP, para la sección Escalabilidad del documento completo.

Aplica a todo el país la regla de municipio cafetalero del proyecto: cosecha en al menos 10 de los 23 años.
No ajusta ningún modelo fuera de Veracruz; solo cuenta qué tan lejos llegaría el mismo método.

También cuenta en cuántos municipios de Veracruz hay otros cultivos perennes en 2025.

Salidas: outputs/fase6/completo/cafe_por_estado.csv y perennes_veracruz.csv

Uso (desde la raíz):
    python -X utf8 scripts/06_reporte/08_cafe_por_estado.py
"""
import pandas as pd

from comun_reporte import RAIZ

SALIDA = RAIZ / "outputs" / "fase6" / "completo"
CAFE, MINIMO = "5710000", 10
PERENNES = ["Caña de azúcar", "Naranja", "Limón", "Mango", "Plátano", "Aguacate"]


def main():
    partes = []
    for f in sorted((RAIZ / "data/raw/siap").glob("Cierre_agricola_mun_*.csv")):
        d = pd.read_csv(f, encoding="latin-1", dtype=str)
        d.columns = [c.strip().lower() for c in d.columns]
        d0 = d                              # al salir del ciclo queda el último año, 2025
        d = d[d.idcultivo.str.strip() == CAFE]
        partes.append(pd.DataFrame({
            "anio": d.anio.astype(int), "idestado": d.idestado.astype(int), "estado": d.nomestado.str.strip(), "mun": d.idmunicipio.astype(int),
            **{v: pd.to_numeric(d[c].str.replace(",", ""), errors="coerce") for v, c in (("ha", "cosechada"), ("t", "volumenproduccion"))}}))
    c = pd.concat(partes, ignore_index=True)
    assert c.anio.nunique() == 23
    nombre = c.sort_values("anio").groupby("idestado").estado.last()
    m = c.groupby(["idestado", "mun", "anio"], as_index=False)[["ha", "t"]].sum()
    anios = m[m.ha > 0].groupby(["idestado", "mun"]).anio.nunique()
    e = m.groupby(["idestado", "anio"])[["ha", "t"]].sum()

    def rend(a, b):
        s = e[e.index.get_level_values("anio").isin(range(a, b + 1))].groupby("idestado").sum()
        return s.t / s.ha

    u = e.xs(2025, level="anio")
    r = pd.DataFrame({"estado": nombre, "municipios_cafetaleros": (anios >= MINIMO).groupby("idestado").sum(),
                      "produccion_2025_t": u.t, "cosechada_2025_ha": u.ha, "rend_2003_2007": rend(2003, 2007), "rend_2021_2025": rend(2021, 2025)})
    r["pct_nacional_2025"] = 100 * r.produccion_2025_t / r.produccion_2025_t.sum()
    r["cambio_rend_pct"] = 100 * (r.rend_2021_2025 / r.rend_2003_2007 - 1)
    r = r.sort_values("produccion_2025_t", ascending=False)
    SALIDA.mkdir(parents=True, exist_ok=True)
    r.round(3).to_csv(SALIDA / "cafe_por_estado.csv", encoding="utf-8", index_label="idestado")
    v = d0[(d0.idestado.astype(int) == 30) & d0.nomcultivo.isin(PERENNES)].groupby("nomcultivo").idmunicipio.nunique()
    v.rename("municipios_2025").sort_values(ascending=False).to_csv(SALIDA / "perennes_veracruz.csv", encoding="utf-8", index_label="cultivo")
    print(r.round(2).to_string())
    print(v.to_string())


if __name__ == "__main__":
    main()
