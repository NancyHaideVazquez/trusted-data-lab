"""Consolidacion conservadora de capturas historicas y oportunas."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from src.lectura import cargar_dataframe, convertir_fecha


def consolidar_capturas(fuente, indicador, raiz=None):
    raiz = Path(raiz) if raiz is not None else Path(__file__).resolve().parents[1]
    carpeta = raiz / "data" / "bronce" / fuente

    campos = {
        "inegi": ("TIME_PERIOD", "OBS_VALUE"),
        "banxico": ("fecha", "dato"),
    }
    if fuente not in campos:
        raise ValueError(f"Fuente no soportada: {fuente}")

    fecha_col, _ = campos[fuente]
    registros = []

    for ruta in sorted(carpeta.rglob(f"{indicador}_*.json")):
        if "_historico_" not in ruta.name and "_oportuno_" not in ruta.name:
            continue

        with ruta.open(encoding="utf-8-sig") as archivo:
            metadata = json.load(archivo).get("metadata", {})

        captura_texto = metadata.get("captured_at_utc")
        if not captura_texto:
            raise ValueError(f"Captura sin fecha UTC: {ruta}")

        captura = datetime.fromisoformat(
            captura_texto
        )
        if captura.tzinfo is None:
            raise ValueError(f"Captura sin zona horaria: {ruta}")

        captura = captura.astimezone(UTC)
        datos = cargar_dataframe(ruta)

        for _, fila in datos.iterrows():
            registro = fila.to_dict()
            fecha = convertir_fecha(
                pd.Series([registro[fecha_col]])
            ).iloc[0]

            if pd.isna(fecha):
                continue

            # Politica conservadora: no aceptar fechas posteriores
            # al dia de captura del archivo.
            if fecha.date() > captura.date():
                continue

            registro["archivo_origen"] = ruta.relative_to(raiz).as_posix()
            registro["fecha_ingesta_utc"] = captura.isoformat()
            registro["_fecha_normalizada"] = fecha
            registro["_captura"] = captura
            registro["_prioridad"] = int("_oportuno_" in ruta.name)
            registros.append(registro)

    if not registros:
        raise ValueError(f"No hay observaciones validas para {fuente}")

    resultado = pd.DataFrame(registros)

    # La captura mas reciente prevalece ante revisiones del mismo periodo.
    resultado = resultado.sort_values(
        ["_fecha_normalizada", "_captura", "_prioridad"],
        kind="stable",
    ).drop_duplicates(
        subset=["_fecha_normalizada"], keep="last"
    )

    resultado = resultado.drop(
        columns=["_fecha_normalizada", "_captura", "_prioridad"]
    ).reset_index(drop=True)

    return resultado
