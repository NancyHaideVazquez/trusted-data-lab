
import pandas as pd
import pytest

import src.experimento_anova_3_2_e2 as mod
from src.experimento_anova_3_2_e2 import procesar_particion


@pytest.fixture
def datos_prueba():
    return pd.DataFrame({
        "periodo": ["2026-01", "2026-02"],
        "fuente": ["banxico", "inegi"],
        "serie_id": ["SF43783", "910402"],
        "valor": ["8.5", "0.4"],
    })


def test_procesar_particion_csv(tmp_path, datos_prueba):
    ruta = tmp_path / "particion.csv"

    resultado = procesar_particion(
        (datos_prueba, ruta, "CSV")
    )

    assert ruta.is_file()

    pd.testing.assert_frame_equal(
        resultado,
        datos_prueba,
    )


def test_procesar_particion_parquet(tmp_path, datos_prueba):
    pytest.importorskip("pyarrow")

    ruta = tmp_path / "particion.parquet"

    resultado = procesar_particion(
        (datos_prueba, ruta, "Parquet")
    )

    assert ruta.is_file()

    pd.testing.assert_frame_equal(
        resultado,
        datos_prueba,
    )

def test_ejecutar_corrida_csv(tmp_path, monkeypatch):
    class EjecutorPrueba:
        def __init__(self, max_workers):
            self.max_workers = max_workers

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            return False

        def map(self, funcion, tareas):
            return map(funcion, tareas)

    monkeypatch.setattr(
        mod,
        "ProcessPoolExecutor",
        EjecutorPrueba,
    )

    datos = pd.DataFrame({
        "periodo": ["2026-01", "2026-02", "2026-03"],
        "fuente": ["banxico", "inegi", "banxico"],
        "serie_id": ["SF43783", "910402", "SF43783"],
        "valor": ["8.5", "0.4", "8.3"],
    })

    resultado = mod.ejecutar_corrida(
        datos,
        procesos=2,
        formato="CSV",
    )

    assert resultado["registros_salida"] == 3
    assert resultado["salida_equivalente"] is True
    assert resultado["tamano_bytes"] > 0
    assert resultado["tiempo_ms"] >= 0