"""Mediciones de disponibilidad para el Sello TDL."""

import pandas as pd


def medir_disponibilidad(ruta, columna, dias=14):
    """Cuenta dias UTC completos con al menos una ejecucion exitosa."""
    fin = pd.Timestamp.now(tz="UTC").normalize()
    inicio = fin - pd.DateOffset(days=dias)

    if not ruta.is_file():
        return f"Sin bitacora (0/{dias} dias)"

    try:
        registros = pd.read_csv(ruta)
        if not {"fecha_utc", columna}.issubset(registros.columns):
            return "Bitacora con esquema incompleto"

        fechas = pd.to_datetime(
            registros["fecha_utc"],
            errors="coerce",
            utc=True,
        )

        if columna == "exito":
            exitos = pd.to_numeric(
                registros[columna],
                errors="coerce",
            ).eq(1)
        else:
            exitos = registros[columna].astype(str).str.upper().eq(
                "EXITOSO"
            )

        validos = fechas.notna() & exitos
        dias_exitosos = set(
            fechas.loc[validos].dt.normalize()
        )

        esperados = pd.date_range(
            start=inicio,
            periods=dias,
            freq="D",
        )

        cantidad = sum(dia in dias_exitosos for dia in esperados)
        porcentaje = cantidad / dias * 100

        return f"{cantidad}/{dias} dias ({porcentaje:.2f}%)"

    except (OSError, ValueError, pd.errors.ParserError):
        return "No fue posible leer la bitacora"
