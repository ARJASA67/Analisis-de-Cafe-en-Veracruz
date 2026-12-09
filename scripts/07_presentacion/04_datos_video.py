"""Mapa de Veracruz (contorno, municipios y puntos para el humo) y serie estatal para el video: animacion/src/datos.json.

Uso, desde la raíz: python -X utf8 scripts/07_presentacion/04_datos_video.py
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
VIDEO = RAIZ / "outputs" / "fase7" / "video"
ANIMA = VIDEO / "animacion"
ALTO = 1000                                # alto del mapa en unidades del dibujo


def mapa():
    g = gpd.read_file(RAIZ / "data/raw/inegi_mg/mgem_30_veracruz.geojson")[["cvegeo", "nomgeo", "geometry"]].to_crs(6372)
    g["cvegeo"] = g.cvegeo.astype(int)
    cafe = set(pd.read_csv(RAIZ / "outputs/fase5/preguntas_municipios.csv").cvegeo.astype(int))
    assert len(cafe) == 99 and cafe <= set(g.cvegeo)
    x0, y0, x1, y1 = g.total_bounds
    e = ALTO / (y1 - y0)
    px = lambda c: [(round((x - x0) * e, 1), round((y1 - y) * e, 1)) for x, y in c]      # noqa: E731
    trazo = lambda pol: "M" + "L".join(f"{a},{b}" for a, b in px(pol.exterior.coords)) + "Z"   # noqa: E731

    estado = g.geometry.buffer(60).union_all().buffer(-60)
    grande = max(getattr(estado, "geoms", [estado]), key=lambda p: p.area)
    liso = grande.simplify(500)

    munis = []
    for cve, nom, geo in zip(g.cvegeo, g.nomgeo, g.geometry.simplify(500)):
        pols = [p for p in getattr(geo, "geoms", [geo]) if p.area > 3e6]
        c = geo.representative_point()
        munis.append({"cve": cve, "nom": nom, "cafe": cve in cafe, "d": "".join(map(trazo, pols)), "c": px([(c.x, c.y)])[0]})

    rng = np.random.default_rng(7)
    borde = [grande.exterior.interpolate(t, normalized=True) for t in np.sort(rng.random(3200))]
    dentro, (a, b, c, d) = [], grande.bounds
    while len(dentro) < 2800:
        xy = rng.uniform((a, b), (c, d), (4000, 2))
        p = gpd.GeoSeries(gpd.points_from_xy(xy[:, 0], xy[:, 1]), crs=g.crs)
        dentro += [(q.x, q.y) for q in p[p.within(grande)]]
    return {"ancho": round((x1 - x0) * e), "alto": ALTO, "contorno": trazo(liso), "municipios": munis,
            "borde": px([(p.x, p.y) for p in borde]), "dentro": px(dentro[:2800])}


def serie():
    s = pd.read_csv(RAIZ / "outputs/dashboards/serie_estatal.csv")
    s = s[s.anio.between(2003, 2025)]
    return {"anio": s.anio.tolist(), "rend": s.rendimiento_t_ha.tolist(), "sup": s.cosechada_ha.tolist()}


def main():
    (ANIMA / "src" / "datos.json").write_text(json.dumps({"mapa": mapa(), "serie": serie()}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
