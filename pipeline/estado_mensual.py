"""Indicadores de cierre calendario para series mensuales."""

import pandas as pd


def agregar_estado_mensual(datos, fecha_referencia):
    """Marca meses cerrados en calendario; no certifica cobertura total."""

    resultado = datos.copy()

    if "periodo" not in resultado.columns:
        raise ValueError("Falta la columna periodo")

    fecha = pd.Timestamp(fecha_referencia)

    if pd.isna(fecha):
        raise ValueError("Fecha de referencia invalida")

    periodos = pd.PeriodIndex(resultado["periodo"], freq="M")

    resultado["mes_calendario_cerrado"] = (
        periodos < fecha.tz_localize(None).to_period("M")
    )

    return resultado
