"""ERA5-Land por hora (0.1°, ~9 km), temperatura a 2 m, 2003-2025, y Tmax/Tmin diarias en UTC-6.

Fuente: Copernicus Climate Data Store (CDS), conjunto "reanalysis-era5-land". Sirve para G15:
días arriba de 30 °C y grados-día en la floración, que TerraClimate (mensual) no puede dar.

Se eligió ERA5-Land sobre NASA POWER (0.5°, ~55 km) porque en la sierra cafetalera una celda de
0.5° mezcla la costa con la montaña, y el sesgo de altitud distorsiona justo los extremos diarios
que se quieren medir.

Por qué por hora y no el producto diario ("derived-era5-land-daily-statistics"): el 2026-12-05
los pedidos del producto diario (un año completo cada uno) pasaron más de 3 horas en la fila del
CDS sin empezar, mientras que un mes por hora salió en 2.5 minutos con la misma malla. El producto
diario del CDS se calcula de esta misma t2m por hora, así que el resultado es equivalente: aquí
se saca la máxima y la mínima de las 24 horas de cada día local. Las dos variantes comparten el
límite de pedidos en fila (se rechazan con más de 3, "request data sequentially").

Requisitos (una sola vez): cuenta del CDS, licencia de ERA5-Land aceptada, ~/.cdsapirc con la url
y la clave, y `pip install cdsapi` (trae ecmwf-datastores).

Qué hace el script:
- Un pedido por mes (744 horas o menos), recortado al recuadro de Veracruz. Se guardan tal cual en
  data/raw/clima/era5land_horaria/ y se registran en MANIFIESTO.csv.
- El día local (UTC-6) va de las 06 UTC a las 05 UTC del día siguiente; por eso el último día del
  año necesita las primeras 6 horas de enero del año siguiente. Para 2025 se pide solo ese pedazo
  de enero de 2026.
- En cuanto un año tiene sus 12 meses y el enero siguiente, escribe
  data/raw/clima/era5land_diario/era5land_{tmax,tmin}_diaria_{año}.nc (en Kelvin, con
  valid_time = fecha local), que es lo que lee scripts/04_modelos/11_clima_diario.py. Son
  derivados de los archivos por hora, no descargas.
- Guarda el número de cada pedido en outputs/fase1/era5land_horaria_trabajos.json. Si se corta el
  internet o se cierra el script, al volver retoma los mismos pedidos. Al arrancar también adopta
  los pedidos de este conjunto y recuadro que ya estén en la fila del CDS.
- Nunca tiene más de MAX_EN_FILA pedidos en fila. Si el CDS rechaza uno por el límite, baja el
  límite y lo vuelve a intentar más tarde.
- Sin conexión, espera a que vuelva (revisa cada 30 s) y sigue.
- Cada archivo se baja a .part y solo se renombra cuando pasa la verificación (horas completas,
  malla de 55 x 52 y temperaturas en rango). Lo que ya está completo nunca se vuelve a pedir.
- Mientras corre, le pide a Windows que no entre en reposo; al terminar (bien o mal) quita la
  petición. No evita el reposo al cerrar la tapa de la laptop.
- Al final escribe outputs/fase1/era5land_verificacion.json y sale con código 1 si falta algo
  (basta volver a correrlo).
- Con --solo-diarias no se conecta al CDS: solo calcula las diarias que falten con los archivos por
  hora que ya están en disco.
"""
import ctypes
import json
import socket
import sys
import time
from calendar import isleap, monthrange
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from _descarga import RAIZ, RAW, registrar

HORARIA = RAW / "clima" / "era5land_horaria"
DIARIA = RAW / "clima" / "era5land_diario"
ESTADO = RAIZ / "outputs" / "fase1" / "era5land_horaria_trabajos.json"
REPORTE = RAIZ / "outputs" / "fase1" / "era5land_verificacion.json"
DATASET = "reanalysis-era5-land"
AREA = [22.5, -98.7, 17.1, -93.6]  # N, O, S, E (mismo recuadro que UNAM)
UTC_LOCAL = 6                      # horas que el centro de México va detrás de UTC
FORMA = (55, 52)                   # celdas de 0.1° en el recuadro
ANIOS = range(2003, 2026)
MAX_EN_FILA = 3                    # el CDS rechaza el 4.º pedido en fila (2026-12-05)
REVISION_S = 20                    # cada cuánto se pregunta el estado de los pedidos
MAX_FALLOS = 5                     # fallos del servidor por archivo antes de rendirse
ERRORES_FATALES = ("licen", "401", "403", "not valid", "invalid request")
LIMITE_FILA = ("maximum number queued", "configure your scripts to request data sequentially")


def log(msg):
    print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


# ---------------------------------------------------------------- reposo (Windows)
def evitar_reposo(activar: bool) -> None:
    if sys.platform != "win32":
        return
    ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
    ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if activar else 0))
    log("Reposo bloqueado mientras se descarga" if activar else "Reposo permitido de nuevo")


# ---------------------------------------------------------------- red
def hay_conexion() -> bool:
    try:
        socket.create_connection(("cds.climate.copernicus.eu", 443), timeout=10).close()
        return True
    except OSError:
        return False


def esperar_conexion() -> None:
    if hay_conexion():
        return
    log("Sin conexión a internet; esperando a que vuelva (los pedidos siguen en la fila del CDS)...")
    while not hay_conexion():
        time.sleep(30)
    log("Conexión recuperada")


def cliente():
    from ecmwf.datastores import Client
    cfg = dict(l.split(":", 1) for l in (Path.home() / ".cdsapirc").read_text().splitlines() if ":" in l)
    return Client(url=cfg["url"].strip(), key=cfg["key"].strip())


# ---------------------------------------------------------------- archivos por hora
def piezas() -> dict:
    """Archivo por hora -> (año, mes, horas esperadas). Enero de 2026 solo lleva las 6 primeras horas."""
    p = {f"era5land_t2m_horaria_{a}_{m:02d}.nc": (a, m, monthrange(a, m)[1] * 24)
         for a in ANIOS for m in range(1, 13)}
    p[f"era5land_t2m_horaria_{ANIOS[-1] + 1}_01_inicio.nc"] = (ANIOS[-1] + 1, 1, UTC_LOCAL)
    return p


def pedido(anio: int, mes: int, horas: int) -> dict:
    if horas == UTC_LOCAL:
        dias, tiempos = ["01"], [f"{h:02d}:00" for h in range(UTC_LOCAL)]
    else:
        dias, tiempos = [f"{d:02d}" for d in range(1, monthrange(anio, mes)[1] + 1)], [f"{h:02d}:00" for h in range(24)]
    return {"variable": ["2m_temperature"], "year": str(anio), "month": f"{mes:02d}", "day": dias,
            "time": tiempos, "area": AREA, "data_format": "netcdf", "download_format": "unarchived"}


def verificar_horaria(ruta: Path, horas: int) -> str | None:
    """None si el archivo está completo; si no, el motivo."""
    try:
        with xr.open_dataset(ruta) as d:
            v = d["t2m"]
            if v.sizes.get("valid_time", 0) != horas:
                return f"tiene {v.sizes.get('valid_time', 0)} horas de {horas}"
            if (v.sizes.get("latitude"), v.sizes.get("longitude")) != FORMA:
                return f"malla {v.sizes.get('latitude')}x{v.sizes.get('longitude')}"
            a = v.values
            if not np.isfinite(a).any():
                return "sin datos"
            lo, hi = np.nanmin(a), np.nanmax(a)
            if lo < 250 or hi > 330:  # Kelvin: de -23 °C a 57 °C
                return f"valores fuera de rango ({lo:.1f}-{hi:.1f} K)"
    except Exception as e:  # noqa: BLE001
        return f"no se puede abrir ({e.__class__.__name__})"
    return None


# ---------------------------------------------------------------- diarias (UTC-6)
def nombre_diario(anio: int, est: str) -> str:
    return f"era5land_{est}_diaria_{anio}.nc"


def verificar_diaria(ruta: Path, anio: int) -> str | None:
    try:
        with xr.open_dataset(ruta) as d:
            v = d[list(d.data_vars)[0]]
            dias = 366 if isleap(anio) else 365
            if v.sizes.get("valid_time", 0) != dias:
                return f"tiene {v.sizes.get('valid_time', 0)} días de {dias}"
            if (v.sizes.get("latitude"), v.sizes.get("longitude")) != FORMA:
                return "malla distinta"
            a = v.values  # se leen los valores: un archivo cortado puede abrir bien y fallar aquí
            if not np.isfinite(a).any():
                return "sin datos"
    except Exception as e:  # noqa: BLE001
        return f"no se puede abrir ({e.__class__.__name__})"
    return None


def archivos_del_anio(anio: int) -> list[Path]:
    sig = f"era5land_t2m_horaria_{anio + 1}_01" + ("_inicio" if anio == ANIOS[-1] else "") + ".nc"
    return [HORARIA / f"era5land_t2m_horaria_{anio}_{m:02d}.nc" for m in range(1, 13)] + [HORARIA / sig]


def armar_diarias(anio: int) -> bool:
    """Escribe Tmax y Tmin diarias del año si ya están todas sus horas. True si quedaron listas."""
    rutas = {e: DIARIA / nombre_diario(anio, e) for e in ("tmax", "tmin")}
    if all(r.exists() and verificar_diaria(r, anio) is None for r in rutas.values()):
        return True
    fuentes = archivos_del_anio(anio)
    if not all(f.exists() for f in fuentes):
        return False
    partes = []
    for f in fuentes:
        with xr.open_dataset(f) as d:
            partes.append(d["t2m"].drop_vars([c for c in ("expver", "number") if c in d["t2m"].coords]).load())
    t2m = xr.concat(partes, dim="valid_time").sortby("valid_time")
    local = pd.to_datetime(t2m["valid_time"].values) - pd.Timedelta(hours=UTC_LOCAL)
    t2m = t2m.assign_coords(dia=("valid_time", local.normalize()))
    t2m = t2m.where(t2m["dia"].dt.year == anio, drop=True)
    horas = t2m.groupby("dia").count("valid_time").isel(latitude=0, longitude=0)
    n_dias = 366 if isleap(anio) else 365
    if len(horas) != n_dias or int(t2m.sizes["valid_time"]) != n_dias * 24:
        log(f"{anio}: horas incompletas para las diarias ({int(t2m.sizes['valid_time'])} de {n_dias * 24})")
        return False
    DIARIA.mkdir(parents=True, exist_ok=True)
    for est, fn in (("tmax", "max"), ("tmin", "min")):
        v = getattr(t2m.groupby("dia"), fn)("valid_time", skipna=False).rename({"dia": "valid_time"})
        v.name = "t2m"
        v.attrs = {"units": "K", "long_name": f"Temperatura a 2 m, {'máxima' if est == 'tmax' else 'mínima'} diaria",
                   "nota": f"Calculada de ERA5-Land por hora; día local UTC-{UTC_LOCAL} (06 a 05 UTC)"}
        parte = rutas[est].with_suffix(".nc.part")
        v.to_dataset().to_netcdf(parte, encoding={"t2m": {"zlib": True, "complevel": 4, "dtype": "float32"}})
        parte.replace(rutas[est])
    log(f"{anio}: Tmax y Tmin diarias listas")
    return True


# ---------------------------------------------------------------- estado y mensajes
def leer_estado() -> dict:
    if not ESTADO.exists():
        return {}
    try:
        return json.loads(ESTADO.read_text(encoding="utf-8"))
    except ValueError:  # dañado por un apagón: los pedidos vivos se recuperan de la fila del CDS
        log("El archivo de estado está dañado; se empieza de nuevo con lo que haya en la fila del CDS")
        return {}


def guardar_estado(trabajos: dict) -> None:
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps(trabajos, indent=2), encoding="utf-8")


def mensaje(remoto) -> str:
    partes = [json.dumps(remoto.json, ensure_ascii=False)]
    try:
        remoto.get_results()
    except Exception as e:  # noqa: BLE001
        partes.append(str(e))
    return " ".join(partes).lower()


def clave_de_pedido(r: dict, todas: dict) -> str | None:
    """Nombre del archivo que corresponde a un pedido que ya está en el CDS (o None si no es nuestro)."""
    if [float(x) for x in r.get("area", [])] != AREA or r.get("variable") not in (["2m_temperature"], "2m_temperature"):
        return None
    anio, mes = int(r["year"] if isinstance(r["year"], str) else r["year"][0]), int(
        r["month"] if isinstance(r["month"], str) else r["month"][0])
    horas = len(r.get("day", [])) * len(r.get("time", []))
    for k, (a, m, h) in todas.items():
        if (a, m, h) == (anio, mes, horas):
            return k
    return None


# ---------------------------------------------------------------- principal
def solo_diarias() -> int:
    faltan = [a for a in ANIOS if not armar_diarias(a)]
    log(f"Años con Tmax y Tmin diarias: {len(ANIOS) - len(faltan)} de {len(ANIOS)}")
    return 1 if faltan else 0


def main() -> int:
    if "--solo-diarias" in sys.argv:
        return solo_diarias()
    if not (Path.home() / ".cdsapirc").exists():
        sys.exit("Falta ~/.cdsapirc con la clave del CDS (ver el encabezado del script).")
    HORARIA.mkdir(parents=True, exist_ok=True)
    for p in list(HORARIA.glob("*.part")) + list(DIARIA.glob("*.part")):
        p.unlink()

    # 1. Qué falta (en orden cronológico, para que los años se completen uno tras otro)
    todas = piezas()
    pendientes = {}
    for k, (a, m, h) in todas.items():
        ruta = HORARIA / k
        if ruta.exists():
            motivo = verificar_horaria(ruta, h)
            if motivo is None:
                continue
            log(f"{k}: se borra y se vuelve a pedir ({motivo})")
            ruta.unlink()
        pendientes[k] = (a, m, h)
    total = len(todas)
    log(f"Archivos por hora completos: {total - len(pendientes)} de {total}. Por bajar: {len(pendientes)}")
    for a in ANIOS:
        armar_diarias(a)

    evitar_reposo(True)
    errores = {}
    try:
        esperar_conexion()
        c = cliente()

        # 2. Pedidos ya formados: los del archivo de estado y los que haya en la fila del CDS
        trabajos = {k: v for k, v in leer_estado().items() if k in pendientes}
        try:
            for j in c.get_jobs(limit=100).json.get("jobs", []):
                if j.get("processID") != DATASET or j.get("status") not in ("accepted", "running", "successful"):
                    continue
                k = clave_de_pedido(c.get_remote(j["jobID"]).request, todas)
                if k in pendientes and k not in trabajos:
                    trabajos[k] = j["jobID"]
                    log(f"{k}: se retoma el pedido {j['jobID'][:8]} ({j['status']})")
        except Exception as e:  # noqa: BLE001
            log(f"No se pudo leer la fila del CDS ({e.__class__.__name__}); se sigue con el archivo de estado")
        for k, jid in trabajos.items():
            log(f"{k}: pedido {jid[:8]} en curso")
        guardar_estado(trabajos)

        limite = MAX_EN_FILA
        fallos = {k: 0 for k in pendientes}
        espera_limite = 0.0
        while pendientes:
            try:
                # 3. Revisar los pedidos activos
                for k, jid in list(trabajos.items()):
                    remoto = c.get_remote(jid)
                    estado = remoto.status
                    anio, mes, horas = pendientes[k]
                    if estado == "successful":
                        ruta = HORARIA / k
                        parte = ruta.with_suffix(".nc.part")
                        try:
                            remoto.download(str(parte))
                        except Exception as e:  # noqa: BLE001
                            if not hay_conexion():
                                raise
                            log(f"{k}: el resultado ya no está disponible ({e.__class__.__name__}); se pide de nuevo")
                            parte.unlink(missing_ok=True)
                            del trabajos[k]
                            continue
                        motivo = verificar_horaria(parte, horas)
                        if motivo:
                            parte.unlink(missing_ok=True)
                            log(f"{k}: descarga incompleta ({motivo}); se baja otra vez")
                            continue
                        parte.replace(ruta)
                        registrar(ruta, "Copernicus CDS ERA5-Land", f"cds:{DATASET}",
                                  f"2m_temperature por hora, {anio}-{mes:02d} ({horas} h, UTC), recorte Veracruz")
                        del trabajos[k], pendientes[k]
                        limite = min(MAX_EN_FILA, limite + 1)  # tras un éxito se recupera el cupo
                        log(f"{k}: listo ({ruta.stat().st_size / 1e6:.1f} MB). Avance: {total - len(pendientes)} de {total}")
                        for a in (anio - 1, anio):          # enero cierra el año anterior
                            if a in ANIOS:
                                armar_diarias(a)
                    elif estado in ("rejected", "failed", "dismissed", "deleted"):
                        texto = mensaje(remoto)
                        del trabajos[k]
                        if any(t in texto for t in LIMITE_FILA):
                            limite = max(1, len(trabajos))
                            espera_limite = time.time() + 120
                            log(f"{k}: el CDS rechazó el pedido por el límite de la fila; límite ahora {limite}, se reintenta en 2 min")
                        elif any(t in texto for t in ERRORES_FATALES):
                            errores[k] = texto[:300]
                            del pendientes[k]
                            log(f"{k}: error que no se arregla reintentando: {texto[:200]}")
                        else:
                            fallos[k] += 1
                            if fallos[k] >= MAX_FALLOS:
                                errores[k] = texto[:300]
                                del pendientes[k]
                                log(f"{k}: falló {MAX_FALLOS} veces en el servidor; se deja para otra corrida")
                            else:
                                log(f"{k}: falló en el servidor ({estado}); se vuelve a pedir")
                guardar_estado(trabajos)

                # 4. Formar pedidos nuevos hasta llenar el cupo
                if time.time() >= espera_limite:
                    for k, (anio, mes, horas) in pendientes.items():
                        if len(trabajos) >= limite:
                            break
                        if k in trabajos:
                            continue
                        remoto = c.submit(DATASET, pedido(anio, mes, horas))
                        trabajos[k] = remoto.request_id
                        guardar_estado(trabajos)
                        log(f"{k}: pedido {remoto.request_id[:8]} formado en la fila del CDS")
                if not pendientes:
                    break
                time.sleep(REVISION_S)
            except KeyboardInterrupt:
                raise
            except Exception as e:  # noqa: BLE001
                log(f"Problema al hablar con el CDS ({e.__class__.__name__}: {str(e)[:150]})")
                esperar_conexion()
                time.sleep(REVISION_S)
    finally:
        evitar_reposo(False)

    # 5. Verificación final de todo lo que hay en disco
    faltan_h = [k for k, (_, _, h) in todas.items()
                if not (HORARIA / k).exists() or verificar_horaria(HORARIA / k, h) is not None]
    listos_d = [a for a in ANIOS if armar_diarias(a)]
    rep = {"fecha": datetime.now().isoformat(timespec="seconds"), "fuente": DATASET,
           "horarias_esperadas": total, "horarias_completas": total - len(faltan_h), "horarias_faltan": faltan_h,
           "anios_con_diarias": listos_d, "anios_sin_diarias": [a for a in ANIOS if a not in listos_d],
           "errores_de_esta_corrida": errores,
           "mb_horarias": round(sum(p.stat().st_size for p in HORARIA.glob("*.nc")) / 1e6, 1),
           "mb_diarias": round(sum(p.stat().st_size for p in DIARIA.glob("*.nc")) / 1e6, 1)}
    REPORTE.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"Verificación: {rep['horarias_completas']} de {total} archivos por hora; diarias de "
        f"{len(listos_d)} de {len(ANIOS)} años. Reporte en {REPORTE.relative_to(RAIZ)}")
    if faltan_h or len(listos_d) < len(ANIOS):
        log("Faltan archivos: vuelve a correr el script para completarlos.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
