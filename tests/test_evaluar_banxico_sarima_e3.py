
from typing import ClassVar

import numpy as np
import pandas as pd

import src.evaluar_banxico_sarima as mod


def test_cargar_serie_filtra_banxico(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    carpeta = tmp_path / "data" / "oro"
    carpeta.mkdir(parents=True)

    periodos = pd.date_range(
        "2023-01-01", periods=36, freq="MS"
    ).strftime("%Y-%m")

    registros = [
        {
            "fuente": "banxico",
            "serie_id": "SF43783",
            "periodo": periodo,
            "valor": 8.0 + i * 0.1,
        }
        for i, periodo in enumerate(periodos)
    ]

    registros.extend([
        {
            "fuente": "banxico",
            "serie_id": "SF43783",
            "periodo": "2026-11",
            "valor": 99.0,
        },
        {
            "fuente": "inegi",
            "serie_id": "910402",
            "periodo": "2024-01",
            "valor": 5.0,
        },
        {
            "fuente": "banxico",
            "serie_id": "OTRA",
            "periodo": "2024-01",
            "valor": 6.0,
        },
    ])

    pd.DataFrame(registros).to_csv(
        carpeta / "indicadores_mensuales.csv",
        index=False,
    )

    serie = mod.cargar_serie_banxico()

    assert len(serie) == 36
    assert serie.index[0] == pd.Timestamp("2023-01-01")
    assert serie.index[-1] == pd.Timestamp("2025-12-01")
    assert serie.name == "banxico_tiie"
    assert serie.notna().all()
    assert 99.0 not in serie.to_numpy()


def test_evaluar_modelo_calcula_diagnosticos(
    monkeypatch
):
    fechas = pd.date_range(
        "2020-01-01", periods=60, freq="MS"
    )

    serie = pd.Series(
        8 + np.sin(np.arange(60)),
        index=fechas,
    )

    class AjusteSimulado:
        resid = pd.Series(
            np.sin(np.arange(60) * 1.7)
            + np.cos(np.arange(60) * 0.8),
            index=fechas,
        )
        mle_retvals: ClassVar[dict[str, bool]] = {"converged": True}
        aic = 120.5

    class ModeloSimulado:
        def __init__(
            self, datos, order, seasonal_order,
            enforce_stationarity,
            enforce_invertibility,
        ):
            assert len(datos) == 60
            assert order == (3, 0, 0)
            assert seasonal_order == (0, 0, 0, 0)
            assert enforce_stationarity is False
            assert enforce_invertibility is False

        def fit(self, disp=False):
            assert disp is False
            return AjusteSimulado()

    monkeypatch.setattr(
        mod, "SARIMAX", ModeloSimulado
    )

    resultado = mod.evaluar_modelo(
        serie,
        (3, 0, 0),
        (0, 0, 0, 0),
    )

    assert resultado["order"] == (3, 0, 0)
    assert resultado["convergencia"] is True
    assert resultado["aic"] == 120.5
    assert 0 <= resultado["lb_p12"] <= 1
    assert 0 <= resultado["lb_p24"] <= 1


def test_main_guarda_resultados_y_continua_si_falla_modelo(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)

    fechas = pd.date_range(
        "2020-01-01", periods=72, freq="MS"
    )

    serie = pd.Series(
        8 + np.sin(np.arange(72)),
        index=fechas,
    )

    monkeypatch.setattr(
        mod,
        "cargar_serie_banxico",
        lambda: serie,
    )

    llamadas = []

    def evaluar_controlado(
        entrenamiento, order, seasonal_order
    ):
        assert len(entrenamiento) == 48

        llamadas.append((order, seasonal_order))

        # Simular el fallo de un candidato.
        if len(llamadas) == 1:
            raise ValueError("Modelo no convergente")

        numero = len(llamadas)

        return {
            "order": order,
            "seasonal_order": seasonal_order,
            "convergencia": True,
            "aic": 150.0 - numero,
            "lb_p12": 0.05 + numero * 0.01,
            "lb_p24": 0.05 + numero * 0.02,
        }

    monkeypatch.setattr(
        mod, "evaluar_modelo", evaluar_controlado
    )

    mod.main()

    salida = (
        tmp_path
        / "docs/E1/estadistica/banxico_evaluacion_sarima.csv"
    )

    assert salida.is_file()

    tabla = pd.read_csv(salida)
    texto = capsys.readouterr().out

    assert len(llamadas) == 10
    assert len(tabla) == 9
    assert tabla["lb_p24"].is_monotonic_decreasing
    assert tabla["aic"].notna().all()

    assert "Modelo no convergente" in texto
    assert "Resumen guardado en:" in texto
    assert "Top 10 resultados:" in texto
