"""Mide el pipeline y guarda la evidencia de cada intento en un CSV separado."""

import argparse
import csv
import hashlib
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

import psutil

BASE = Path(__file__).resolve().parent.parent
SALIDA = BASE / "data/reportes/e3_pipeline_replicas.csv"
ORO = Path("data/oro/indicadores_mensuales.csv")
BITACORA = Path("logs/pipeline_ejecuciones.csv")
CLAVE = ("periodo", "fuente", "serie_id")
OBLIGATORIOS = (*CLAVE, "indicador", "valor", "unidad", "metodo", "cobertura")


def sha256_bronce(raiz):
    bronce = raiz / "data/bronce"
    firma = hashlib.sha256()
    for fuente in ("inegi", "banxico"):
        for archivo in sorted((bronce / fuente).rglob("*.json")):
            firma.update(archivo.relative_to(bronce).as_posix().encode("utf-8"))
            firma.update(b"\0")
            firma.update(hashlib.sha256(archivo.read_bytes()).digest())
    return firma.hexdigest()


def verificar_salida(raiz):
    with (raiz / BITACORA).open(encoding="utf-8", newline="") as archivo:
        ultima = list(csv.DictReader(archivo))[-1]
    with (raiz / ORO).open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    claves = {tuple(fila[campo] for campo in CLAVE) for fila in filas}
    return {
        "sha256_oro": hashlib.sha256((raiz / ORO).read_bytes()).hexdigest(),
        "filas_validas": len(filas),
        "filas_rechazadas": int(ultima["filas_invalidas"]),
        "campos_vacios": sum(not fila.get(campo) for fila in filas for campo in OBLIGATORIOS),
        "claves_duplicadas": len(filas) - len(claves),
    }


def medir(raiz, configuracion, replica, commit, sha_bronce):
    resultado = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "configuracion": configuracion,
        "commit": commit,
        "replica": replica,
        "sha256_bronce": sha_bronce,
        "tiempo_s": "",
        "memoria_pico_mib": "",
        "codigo_salida": "",
        "estado": "FALLIDO",
        "sha256_oro": "",
        "filas_validas": "",
        "filas_rechazadas": "",
        "campos_vacios": "",
        "claves_duplicadas": "",
        "detalle": "",
    }
    pico_bytes = 0
    inicio = time.perf_counter()
    try:
        with tempfile.TemporaryFile() as stderr:
            with subprocess.Popen(
                [sys.executable, "-m", "src.main"],
                cwd=raiz,
                stdout=subprocess.DEVNULL,
                stderr=stderr,
            ) as proceso:
                while proceso.poll() is None:
                    try:
                        principal = psutil.Process(proceso.pid)
                        procesos = [principal, *principal.children(recursive=True)]
                        pico_bytes = max(pico_bytes, sum(p.memory_info().rss for p in procesos))
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                    time.sleep(0.005)
                resultado["codigo_salida"] = proceso.returncode
            resultado["tiempo_s"] = round(time.perf_counter() - inicio, 6)
            if resultado["codigo_salida"] != 0:
                stderr.seek(0)
                resultado["detalle"] = stderr.read().decode("utf-8", errors="replace")[-1000:]
            else:
                resultado.update(verificar_salida(raiz))
                resultado["estado"] = "EXITOSO"
    except (OSError, KeyError, IndexError, ValueError, csv.Error) as error:
        resultado["detalle"] = str(error)
    if resultado["tiempo_s"] == "":
        resultado["tiempo_s"] = round(time.perf_counter() - inicio, 6)
    resultado["memoria_pico_mib"] = round(pico_bytes / 1024**2, 3)
    return resultado


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--configuracion", required=True, choices=["antes", "despues"])
    parser.add_argument("--replicas", type=int, default=5)
    parser.add_argument("--repositorio", type=Path, default=BASE)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    if args.replicas < 1:
        parser.error("--replicas debe ser mayor que cero")
    raiz = args.repositorio.resolve()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=raiz, text=True).strip()
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    fallos = 0
    with args.salida.open("a+", newline="", encoding="utf-8") as archivo:
        for replica in range(1, args.replicas + 1):
            resultado = medir(raiz, args.configuracion, replica, commit, sha256_bronce(raiz))
            if replica == 1:
                archivo.seek(0)
                encabezado = next(csv.reader(archivo), [])
                if encabezado and encabezado != list(resultado):
                    parser.error("El CSV de salida tiene otro esquema. Usa un archivo nuevo.")
                archivo.seek(0, 2)
                writer = csv.DictWriter(archivo, fieldnames=resultado, lineterminator="\n")
                if not encabezado:
                    writer.writeheader()
            writer.writerow(resultado)
            archivo.flush()
            fallos += resultado["estado"] != "EXITOSO"
            print(resultado)
    return int(fallos > 0)


if __name__ == "__main__":
    sys.exit(main())
