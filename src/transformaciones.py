
"""T07 - Normalizacion y estandarizacion de datos."""

import pandas as pd
import numpy as np


def escalar_datos(df, columna="valor", parametros=None):
    """
    Aplica Min-Max y Z-score sin modificar los datos originales.

    Si parametros es None, calcula los parametros con los datos
    recibidos (ajuste descriptivo o entrenamiento).

    Si recibe parametros, reutiliza esos valores sin recalcularlos.
    """

    if columna not in df.columns:
        raise ValueError(f"No existe la columna: {columna}")

    resultado = df.copy(deep=True)

    if not pd.api.types.is_numeric_dtype(resultado[columna]):
        raise ValueError("La columna debe ser numerica")

    validos = resultado[columna].notna()

    if validos.sum() == 0 and parametros is None:
        raise ValueError("No existen valores numericos validos")

    resultado[columna + "_minmax"] = float("nan")
    resultado[columna + "_zscore"] = float("nan")

    if parametros is None:
        valores = resultado.loc[validos, columna].to_numpy(dtype=np.float64)
        minimo = float(np.min(valores))
        maximo = float(np.max(valores))
        media = float(np.mean(valores))
        # StandardScaler utiliza desviacion poblacional (ddof=0).
        desviacion = float(np.std(valores, ddof=0))
        # StandardScaler.scale_ vale 1.0 para una columna constante.
        if desviacion == 0.0:
            desviacion = 1.0

        parametros = {
            "columna": columna,
            "minmax": {"minimo": minimo, "maximo": maximo},
            "zscore": {
                "media": media,
                "desviacion_estandar": desviacion
            }
        }

    else:
        if parametros["columna"] != columna:
            raise ValueError("Los parametros pertenecen a otra columna")

    minimo = parametros["minmax"]["minimo"]
    maximo = parametros["minmax"]["maximo"]
    media = parametros["zscore"]["media"]
    desviacion = parametros["zscore"]["desviacion_estandar"]

    rango = maximo - minimo

    if validos.any():
        if rango == 0:
            resultado.loc[validos, columna + "_minmax"] = 0.0
        else:
            resultado.loc[validos, columna + "_minmax"] = (
                (resultado.loc[validos, columna] - minimo) / rango
            )

        if desviacion == 0:
            resultado.loc[validos, columna + "_zscore"] = 0.0
        else:
            resultado.loc[validos, columna + "_zscore"] = (
                (resultado.loc[validos, columna] - media) / desviacion
            )

    return resultado, parametros
