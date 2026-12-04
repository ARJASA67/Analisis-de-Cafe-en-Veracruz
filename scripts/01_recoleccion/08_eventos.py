"""Eventos extremos: declaratorias e impactos de desastres (variable "Eventos" del PRD).

1. CENAPRED, Atlas Nacional de Riesgos: base histórica de impacto socioeconómico de
   desastres 2000-2024 (fecha, clasificación y tipo de fenómeno, estado, municipios
   afectados en texto libre, daños). Página: http://www.atlasnacionalderiesgos.gob.mx/archivo/descargas.html
2. Secretaría de Seguridad (CNPC), datos.gob.mx, conjunto "Gestión de Riesgos":
   declaratorias de desastre 2019-2025 y de emergencia 2018-2025 por municipio.
   Página: https://www.datos.gob.mx/dataset/gestion_riesgos
   El servidor (repodatos.atdt.gob.mx, detrás de Akamai) responde 403 a cualquier
   descarga por script (verificado el 2026-12-01). Se bajan a mano desde el navegador
   y se colocan en data/raw/eventos/cnpc_datosgob/ con el nombre original; este
   script solo los registra en el manifiesto si ya están ahí.
3. CENAPRED, Sistema de Consulta de Declaratorias 2000-2024: una fila por
   municipio-declaratoria con clave INEGI (desastre, emergencia, contingencia
   climatológica). App: http://www.atlasnacionalderiesgos.gob.mx/apps/Declaratorias/
   La app guarda el filtro en la sesión PHP: se manda la consulta de Veracruz
   (POST con estadosList=[30], sin otros filtros) y luego se baja el CSV
   (consulta=csvConsulta) con la misma cookie. Fuente encontrada con la
   investigación de docs/referencias/ (sesión 4).
"""
import json

import requests

from _descarga import RAW, UA, descargar, registrar

ATDT = "https://repodatos.atdt.gob.mx/api_update/secretaria_seguridad/gestion_riesgos/"
AUTOMATICOS = [
    ("http://www.atlasnacionalderiesgos.gob.mx/descargas/Basehistorica_2000_a_2024.xlsx",
     "cenapred/Basehistorica_2000_a_2024.xlsx", "CENAPRED",
     "Base histórica de impacto socioeconómico de desastres 2000-2024"),
]
MANUALES = [
    ("declaratorias_desastre_4to_trim_2025.csv", "Declaratorias de desastre 2019-2025 (descarga manual)"),
    ("declaratorias_emergencia_4to_trim_2025.csv", "Declaratorias de emergencia 2018-2025 (descarga manual)"),
]


DECL_APP = "http://www.atlasnacionalderiesgos.gob.mx/apps/Declaratorias/declaratoria_fns.php"
DECL_DESTINO = RAW / "eventos" / "cenapred" / "declaratorias_atlas_veracruz_2000_2024.csv"


def declaratorias_atlas() -> None:
    """Baja el CSV de la consulta de Veracruz del Sistema de Consulta de Declaratorias."""
    print("CENAPRED declaratorias: " + DECL_DESTINO.name)
    if DECL_DESTINO.exists() and DECL_DESTINO.stat().st_size > 0:
        print("  ya existe")
        return
    filtro = {"estadosList": ["30"], "municipiosList": [], "clasificacionList": [],
              "tipoFenomenosList": [], "tipoDeclaratoriaList": [],
              "fechaInicio": "", "fechaFin": "", "fechaPublicacion": ""}
    with requests.Session() as s:
        s.headers.update(UA)
        r = s.post(DECL_APP + "?consulta=declaratorias", data=json.dumps(filtro),
                   headers={"Content-Type": "application/json"}, timeout=120)
        r.raise_for_status()
        n = int(r.text.strip().strip('"'))
        r = s.get(DECL_APP + "?consulta=csvConsulta", timeout=300)
        r.raise_for_status()
    DECL_DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DECL_DESTINO.write_bytes(r.content)
    fila = registrar(DECL_DESTINO, "CENAPRED", DECL_APP + "?consulta=csvConsulta",
                     f"Sistema de Consulta de Declaratorias 2000-2024, consulta estado 30 "
                     f"({n} municipio-declaratoria según la app)")
    print(f"  ok ({int(fila['bytes']):,} bytes, {n} filas según la app)")


def main() -> None:
    for url, rel, fuente, nota in AUTOMATICOS:
        print(f"{fuente}: {rel}")
        descargar(url, RAW / "eventos" / rel, fuente, nota)
    for nombre, nota in MANUALES:
        ruta = RAW / "eventos" / "cnpc_datosgob" / nombre
        if ruta.exists():
            registrar(ruta, "CNPC datos.gob.mx", ATDT + nombre, nota)
            print(f"  registrado (manual): {nombre}")
        else:
            print(f"  PENDIENTE descarga manual: {ATDT + nombre}")
    declaratorias_atlas()


if __name__ == "__main__":
    main()
