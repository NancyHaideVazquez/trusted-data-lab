"""Trazabilidad de observaciones utilizadas en promedios mensuales."""

import json

import pandas as pd


def agregar_trazabilidad_mensual(datos_diarios, datos_mensuales):
    """Asocia cada promedio con todos sus archivos de origen."""

    requeridas = {
        "fuente", "serie_id", "fecha", "valor",
        "archivo_origen", "fecha_ingesta_utc",
    }

    faltantes = requeridas - set(datos_diarios.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas: {sorted(faltantes)}")

    diarios = datos_diarios.copy()
    diarios["periodo"] = pd.to_datetime(
        diarios["fecha"], errors="raise"
    ).dt.strftime("%Y-%m")

    # El promedio utiliza solamente observaciones numericas.
    diarios = diarios[
        pd.to_numeric(diarios["valor"], errors="coerce").notna()
    ].copy()

    grupos = []

    for (fuente, serie, periodo), grupo in diarios.groupby(
        ["fuente", "serie_id", "periodo"]
    ):
        origenes = sorted(grupo["archivo_origen"].unique().tolist())

        grupos.append({
            "fuente": fuente,
            "serie_id": serie,
            "periodo": periodo,
            "archivo_origen": json.dumps(
                origenes, ensure_ascii=False
            ),
            "fecha_ingesta_utc": max(
                grupo["fecha_ingesta_utc"]
            ),
        })

    trazabilidad = pd.DataFrame(grupos)

    resultado = datos_mensuales.merge(
        trazabilidad,
        on=["fuente", "serie_id", "periodo"],
        how="left",
        validate="one_to_one",
    )

    if len(resultado) != len(datos_mensuales):
        raise RuntimeError("La trazabilidad altero el numero de meses")

    if resultado[
        ["archivo_origen", "fecha_ingesta_utc"]
    ].isna().any().any():
        raise ValueError("Hay meses sin trazabilidad")

    return resultado
