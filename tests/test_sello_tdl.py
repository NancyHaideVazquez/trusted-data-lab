from pathlib import Path

import pandas as pd
import pytest

from tablero.sello_tdl import medir_disponibilidad as funcion_disponibilidad

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture
def medir_disponibilidad():
    return funcion_disponibilidad

def fechas_prueba():
    hoy = pd.Timestamp.now(tz="UTC").normalize()
    return pd.date_range(
        end=hoy - pd.DateOffset(days=1),
        periods=14,
        freq="D",
    )


def guardar_bitacora(ruta, fechas, exitos):
    pd.DataFrame({
        "fecha_utc": [fecha.isoformat() for fecha in fechas],
        "exito": exitos,
    }).to_csv(ruta, index=False)


def test_bitacora_inexistente(medir_disponibilidad, tmp_path):
    resultado = medir_disponibilidad(
        tmp_path / "inexistente.csv", "exito"
    )
    assert "0/14" in resultado


def test_catorce_dias_exitosos(medir_disponibilidad, tmp_path):
    ruta = tmp_path / "capturas.csv"
    guardar_bitacora(ruta, fechas_prueba(), [1] * 14)

    resultado = medir_disponibilidad(ruta, "exito")

    assert "14/14" in resultado
    assert "100.00%" in resultado


def test_dia_sin_registros(medir_disponibilidad, tmp_path):
    ruta = tmp_path / "capturas.csv"
    guardar_bitacora(ruta, fechas_prueba()[:-1], [1] * 13)

    resultado = medir_disponibilidad(ruta, "exito")

    assert "13/14" in resultado


def test_ejecucion_fallida(medir_disponibilidad, tmp_path):
    ruta = tmp_path / "capturas.csv"
    guardar_bitacora(
        ruta,
        fechas_prueba(),
        [1] * 13 + [0],
    )

    resultado = medir_disponibilidad(ruta, "exito")

    assert "13/14" in resultado


def test_dia_actual_no_se_contabiliza(
    medir_disponibilidad, tmp_path
):
    ruta = tmp_path / "capturas.csv"
    hoy = pd.Timestamp.now(tz="UTC").normalize()

    guardar_bitacora(ruta, [hoy], [1])

    resultado = medir_disponibilidad(ruta, "exito")

    assert "0/14" in resultado
