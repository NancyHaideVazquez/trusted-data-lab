"""Retrospectiva de tiempos y defectos PSP de E0 a E3."""

import csv
import re
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CALIDAD = RAIZ / "calidad"
REPORTES = RAIZ / "data/reportes"

ETAPAS = ["E0", "E1", "E2", "E3"]
INTEGRANTES = ["david", "nancy"]


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto)

    return "".join(
        c for c in texto
        if not unicodedata.combining(c)
    ).lower().strip()


def identificar_etapa(fecha, actividad=""):
    coincidencia = re.search(
        r"\bE[0-3]\b",
        actividad.upper(),
    )

    if coincidencia:
        return coincidencia.group()

    if not fecha:
        return "SIN_ETAPA"

    dia = datetime.fromisoformat(fecha).day

    if dia <= 8:
        return "E0"

    if dia <= 13:
        return "E1"

    if dia <= 24:
        return "E2"

    return "E3"


def leer_csv(ruta):
    with ruta.open(
        encoding="utf-8-sig",
        newline="",
    ) as archivo:
        return list(csv.DictReader(archivo))


def obtener_intervalo(fecha, inicio, fin):
    desde = datetime.fromisoformat(
        f"{fecha}T{inicio}"
    )

    hasta = datetime.fromisoformat(
        f"{fecha}T{fin}"
    )

    if hasta < desde:
        hasta += timedelta(days=1)

    return desde, hasta


def detectar_superposiciones(intervalos):
    ordenados = sorted(intervalos)

    total = 0

    if not ordenados:
        return total

    _, fin_actual = ordenados[0]

    for inicio, fin in ordenados[1:]:
        if inicio < fin_actual:
            total += (
                min(fin, fin_actual) - inicio
            ).total_seconds() / 60

        fin_actual = max(fin_actual, fin)

    return total


def resumir_tiempos(ruta, integrante):
    resumen = {
        etapa: {
            "integrante": integrante,
            "etapa": etapa,
            "registros": 0,
            "minutos_horario": 0.0,
            "minutos_estimados": 0.0,
            "minutos_descanso": 0.0,
            "minutos_apoyo_excluidos": 0.0,
            "registros_sin_duracion": 0,
            "superposicion_bruta_min": 0.0,
        }
        for etapa in ETAPAS
    }

    intervalos = {
        etapa: [] for etapa in ETAPAS
    }

    for fila in leer_csv(ruta):
        fecha = fila["fecha"].strip()
        actividad = fila["actividad"].strip()
        fase = normalizar(fila["fase"])

        etapa = identificar_etapa(
            fecha,
            actividad,
        )

        if etapa not in resumen:
            raise ValueError(
                f"Etapa desconocida: {actividad}"
            )

        registro = resumen[etapa]
        registro["registros"] += 1

        interrupcion = float(
            fila["interrupcion_min"] or 0
        )

        coincidencia = re.search(
            r"(\d+)\s*min\b",
            actividad,
        )

        duracion_estimada = (
            int(coincidencia.group(1))
            if coincidencia else None
        )

        if "ejecutada por david" in normalizar(actividad):
            registro["minutos_apoyo_excluidos"] += (
                duracion_estimada or 0
            )
            continue

        if fase == "descanso":
            registro["minutos_descanso"] += interrupcion
            continue

        inicio = fila["inicio"].strip()
        fin = fila["fin"].strip()

        if inicio and fin and fecha:
            desde, hasta = obtener_intervalo(
                fecha,
                inicio,
                fin,
            )

            minutos = (
                hasta - desde
            ).total_seconds() / 60

            if interrupcion < 0 or interrupcion > minutos:
                raise ValueError(
                    f"Interrupcion invalida: {actividad}"
                )

            registro["minutos_horario"] += (
                minutos - interrupcion
            )

            registro["minutos_descanso"] += interrupcion

            intervalos[etapa].append(
                (desde, hasta)
            )

        elif duracion_estimada is not None:
            registro["minutos_estimados"] += duracion_estimada
            registro["minutos_descanso"] += interrupcion

        else:
            registro["registros_sin_duracion"] += 1

    for etapa, registro in resumen.items():
        superposicion = detectar_superposiciones(
            intervalos[etapa]
        )

        registro["superposicion_bruta_min"] = superposicion

        acumulado = (
            registro["minutos_horario"]
            + registro["minutos_estimados"]
        )

        registro["minutos_efectivos_declarados"] = acumulado

        registro["limite_inferior_efectivo_min"] = max(
            0,
            acumulado - superposicion,
        )

        registro["comparacion_plan_real"] = "no_disponible"

    return pd.DataFrame(resumen.values())


def resumir_defectos(ruta, integrante):
    filas = leer_csv(ruta)

    resultados = []

    for fila in filas:
        fase_introducido = normalizar(
            fila["fase_introducido"]
        )

        fase_eliminado = normalizar(
            fila["fase_eliminado"]
        )

        fase_introducido = {
            "construccion": "codigo",
            "analisis estadistico": "analisis",
        }.get(
            fase_introducido,
            fase_introducido,
        )

        fase_eliminado = {
            "construccion": "codigo",
            "analisis estadistico": "analisis",
        }.get(
            fase_eliminado,
            fase_eliminado,
        )

        minutos = fila["minutos_correccion"].strip()

        resultados.append({
            "integrante": integrante,
            "numero": int(fila["numero"]),
            "etapa": identificar_etapa(fila["fecha"]),
            "fase_introducido": fase_introducido,
            "fase_eliminado": fase_eliminado,
            "corregido_registrado": bool(fase_eliminado),
            "minutos_correccion": (
                float(minutos) if minutos else None
            ),
            "descripcion": fila["descripcion"],
        })

    datos = pd.DataFrame(resultados)

    if datos["numero"].duplicated().any():
        raise ValueError(
            f"Defectos duplicados: {integrante}"
        )

    return datos


def resumir_revision(defectos):
    resultados = []

    for integrante in INTEGRANTES:
        for etapa in ETAPAS:
            grupo = defectos.loc[
                (defectos["integrante"] == integrante)
                & (defectos["etapa"] == etapa)
            ]

            total = len(grupo)

            corregidos = int(
                grupo["corregido_registrado"].sum()
            )

            revision = int(
                grupo["fase_eliminado"].eq("revision").sum()
            )

            pruebas = int(
                grupo["fase_eliminado"].eq("pruebas").sum()
            )

            tiempos = grupo.loc[
                grupo["corregido_registrado"],
                "minutos_correccion",
            ].dropna()

            resultados.append({
                "integrante": integrante,
                "etapa": etapa,
                "defectos_registrados": total,
                "corregidos_registrados": corregidos,
                "sin_eliminacion_registrada": total - corregidos,
                "eliminados_en_revision": revision,
                "eliminados_en_pruebas": pruebas,
                "proporcion_revision_pct": (
                    revision / corregidos * 100
                    if corregidos else None
                ),
                "correcciones_con_tiempo": len(tiempos),
                "minutos_correccion_conocidos": (
                    tiempos.sum() if len(tiempos) else None
                ),
                "media_correccion_min": (
                    tiempos.mean() if len(tiempos) else None
                ),
            })

    return pd.DataFrame(resultados)


def main():
    REPORTES.mkdir(
        parents=True,
        exist_ok=True,
    )

    tiempos = pd.concat(
        [
            resumir_tiempos(
                CALIDAD / f"tiempo-{persona}.csv",
                persona,
            )
            for persona in INTEGRANTES
        ],
        ignore_index=True,
    )

    defectos = pd.concat(
        [
            resumir_defectos(
                CALIDAD / f"defectos-{persona}.csv",
                persona,
            )
            for persona in INTEGRANTES
        ],
        ignore_index=True,
    )

    revision = resumir_revision(defectos)

    fases = (
        defectos.groupby([
            "integrante",
            "etapa",
            "fase_introducido",
            "fase_eliminado",
        ])
        .size()
        .rename("defectos")
        .reset_index()
    )

    reportes = {
        "e3_psp_tiempos.csv": tiempos,
        "e3_psp_defectos.csv": defectos,
        "e3_psp_revision.csv": revision,
        "e3_psp_fases.csv": fases,
    }

    for nombre, datos in reportes.items():
        datos.to_csv(
            REPORTES / nombre,
            index=False,
            encoding="utf-8",
        )

        print("GENERADO:", nombre)

    print("\nRESUMEN DE TIEMPOS:")
    print(tiempos.to_string(index=False))

    print("\nRESUMEN DE DEFECTOS Y REVISION:")
    print(revision.to_string(index=False))

    print("\nLIMITACIONES:")
    print("Los tiempos estimados son retrospectivos.")
    print("No equivalen a estimaciones previas.")
    print("Las superposiciones son intervalos brutos.")
    print("El limite inferior no es un tiempo exacto.")
    print("No se conocen los descansos dentro del solapamiento.")
    print("Los tiempos desconocidos no se convierten en cero.")


if __name__ == "__main__":
    main()