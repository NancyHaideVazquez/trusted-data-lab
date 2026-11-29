import csv
import subprocess
import sys
import time
from pathlib import Path

import psutil

BASE = Path(__file__).resolve().parent.parent
SALIDA = BASE / "data/reportes/e3_memoria_pipeline.csv"


def medir(configuracion, replica):
    inicio = time.perf_counter()

    proceso = subprocess.Popen(
        [sys.executable, "-m", "src.main"],
        cwd=BASE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )

    principal = psutil.Process(proceso.pid)
    pico_bytes = 0

    while proceso.poll() is None:
        try:
            procesos = [principal] + principal.children(recursive=True)

            memoria = sum(
                p.memory_info().rss
                for p in procesos
                if p.is_running()
            )

            pico_bytes = max(pico_bytes, memoria)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

        time.sleep(0.005)

    errores = proceso.stderr.read().decode(
        "utf-8", errors="replace"
    )

    if proceso.returncode != 0:
        raise RuntimeError(errores)

    return {
        "configuracion": configuracion,
        "replica": replica,
        "tiempo_s": round(time.perf_counter() - inicio, 6),
        "memoria_pico_mib": round(pico_bytes / 1024**2, 3),
        "errores": 0,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--configuracion",
        required=True,
        choices=["antes", "despues"]
    )
    parser.add_argument("--replicas", type=int, default=5)
    args = parser.parse_args()

    SALIDA.parent.mkdir(parents=True, exist_ok=True)

    existe = SALIDA.exists()

    with SALIDA.open("a", newline="", encoding="utf-8") as archivo:
        writer = csv.DictWriter(
            archivo,
            fieldnames=[
                "configuracion",
                "replica",
                "tiempo_s",
                "memoria_pico_mib",
                "errores",
            ],
        )

        if not existe:
            writer.writeheader()

        for replica in range(1, args.replicas + 1):
            resultado = medir(args.configuracion, replica)
            writer.writerow(resultado)
            print(resultado)


if __name__ == "__main__":
    main()