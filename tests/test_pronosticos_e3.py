
from typing import ClassVar

import numpy as np
import pandas as pd
import pytest

import src.modelos_pronostico as mod
from src.modelos_pronostico import (
    calcular_metricas,
    preparar_serie,
)


@pytest.fixture
def datos_mensuales():
    periodos = pd.date_range(
        "2020-01-01",
        periods=60,
        freq="MS",
    )

    return pd.DataFrame({
        "periodo": periodos.strftime("%Y-%m"),
        "fuente": ["inegi"] * 60,
        "valor": np.linspace(1.0, 5.0, 60),
    })


def test_preparar_serie_valida(datos_mensuales):
    serie = preparar_serie(
        datos_mensuales,
        "inegi",
        "Inflacion mensual",
    )

    assert len(serie) == 60
    assert serie.index[0] == pd.Timestamp("2020-01-01")
    assert serie.index[-1] == pd.Timestamp("2024-12-01")
    assert not serie.isna().any()


def test_preparar_serie_rechaza_duplicados(datos_mensuales):
    datos = pd.concat(
        [datos_mensuales, datos_mensuales.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="duplicados"):
        preparar_serie(datos, "inegi", "Inflacion mensual")


def test_preparar_serie_rechaza_meses_faltantes(datos_mensuales):
    datos = datos_mensuales.drop(index=10)

    with pytest.raises(ValueError, match="meses faltantes"):
        preparar_serie(datos, "inegi", "Inflacion mensual")


def test_preparar_serie_rechaza_datos_insuficientes(datos_mensuales):
    datos = datos_mensuales.iloc[:40]

    with pytest.raises(ValueError, match="insuficientes"):
        preparar_serie(datos, "inegi", "Inflacion mensual")


def test_preparar_serie_rechaza_infinito(datos_mensuales):
    datos = datos_mensuales.copy()
    datos.loc[5, "valor"] = np.inf

    with pytest.raises(ValueError, match="no finitos"):
        preparar_serie(datos, "inegi", "Inflacion mensual")


def test_metricas_pronostico_correctas():
    resultado = calcular_metricas(
        reales=[10, 20, 30],
        predichos=[12, 18, 33],
    )

    assert resultado["MAE"] == pytest.approx(7 / 3)
    assert resultado["RMSE"] == pytest.approx(np.sqrt(17 / 3))
    assert resultado["MAPE_pct"] == pytest.approx(13.3333333)
    assert resultado["MAPE_excluidos"] == 0
    assert resultado["MAPE_advertencia"] == ""


def test_metricas_con_valores_cero():
    resultado = calcular_metricas(
        reales=[0, 10],
        predichos=[1, 9],
    )

    assert resultado["MAE"] == pytest.approx(1.0)
    assert resultado["RMSE"] == pytest.approx(1.0)
    assert resultado["MAPE_pct"] == pytest.approx(10.0)
    assert resultado["MAPE_excluidos"] == 1
    assert resultado["MAPE_advertencia"] != ""


def test_metricas_rechaza_predicciones_invalidas():
    with pytest.raises(ValueError, match="Predicciones invalidas"):
        calcular_metricas(
            reales=[10, 20],
            predichos=[10, np.inf],
        )

    with pytest.raises(ValueError, match="Predicciones invalidas"):
        calcular_metricas(
            reales=[10, 20],
            predichos=[10],
        )


def test_metricas_mape_sin_denominadores_validos():
    resultado = calcular_metricas(
        reales=[0, 0],
        predichos=[1, 2],
    )

    assert np.isnan(resultado["MAPE_pct"])
    assert resultado["MAPE_excluidos"] == 2


def test_arima_selecciona_menor_aic(monkeypatch):
    class ResultadoSimulado:
        def __init__(self, aic, convergio):
            self.aic = aic
            self.mle_retvals = {"converged": convergio}

    class ModeloSimulado:
        def __init__(self, entrenamiento, order, **kwargs):
            self.orden = order

        def fit(self):
            resultados = {
                (1, 0, 0): (150.0, True),
                (2, 0, 0): (120.0, True),
                (3, 0, 0): (90.0, False),
            }

            aic, convergio = resultados[self.orden]
            return ResultadoSimulado(aic, convergio)

    monkeypatch.setattr(mod, "ARIMA", ModeloSimulado)

    mejor, orden, evaluados = mod.ajustar_arima(
        entrenamiento=[1, 2, 3, 4, 5],
        candidatos=[(1, 0, 0), (2, 0, 0), (3, 0, 0)],
    )

    assert orden == (2, 0, 0)
    assert mejor.aic == 120.0
    assert len(evaluados) == 3
    assert evaluados[2]["convergio"] is False


def test_arima_registra_error_y_continua(monkeypatch):
    class ResultadoSimulado:
        aic = 100.0
        mle_retvals: ClassVar[dict[str, bool]] = {
            "converged": True
        }

    class ModeloSimulado:
        def __init__(self, entrenamiento, order, **kwargs):
            self.orden = order

        def fit(self):
            if self.orden == (1, 0, 0):
                raise ValueError("Orden inválido")
            return ResultadoSimulado()

    monkeypatch.setattr(mod, "ARIMA", ModeloSimulado)

    _, orden, evaluados = mod.ajustar_arima(
        entrenamiento=[1, 2, 3, 4, 5],
        candidatos=[(1, 0, 0), (2, 0, 0)],
    )

    assert orden == (2, 0, 0)
    assert "Orden inválido" in evaluados[0]["error"]
    assert evaluados[1]["convergio"] is True


def test_arima_rechaza_modelos_sin_convergencia(monkeypatch):
    class ResultadoSimulado:
        aic = 80.0
        mle_retvals: ClassVar[dict[str, bool]] = {
            "converged": False
        }

    class ModeloSimulado:
        def __init__(self, entrenamiento, order, **kwargs):
            pass

        def fit(self):
            return ResultadoSimulado()

    monkeypatch.setattr(mod, "ARIMA", ModeloSimulado)

    with pytest.raises(
        RuntimeError,
        match="Ningun modelo ARIMA candidato convergio",
    ):
        mod.ajustar_arima(
            entrenamiento=[1, 2, 3, 4, 5],
            candidatos=[(1, 0, 0)],
        )


class ModeloSuavizadoFalso:
    def __init__(self, pronostico, params=None):
        self._pronostico = pronostico
        self.params = params or {"alpha": 0.5}

    def fit(self, optimized=True):
        return self

    def forecast(self, pasos):
        return pd.Series(self._pronostico[:pasos])


class ModeloARIMAFalso:
    def __init__(self, pronostico):
        self._pronostico = pronostico
        self.aic = 123.45
        self.params = pd.Series({
            "const": 1.0,
            "ar.L1": 0.25,
        })

    def forecast(self, steps):
        return pd.Series(self._pronostico[:steps])


def test_evaluar_serie_genera_archivos_y_elige_ganador(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(mod, "SALIDA", tmp_path)
    monkeypatch.setattr(mod, "MESES_PRUEBA", 4)
    monkeypatch.setattr(mod, "PERIODO_ESTACIONAL", 2)

    serie = pd.Series(
        [10, 11, 12, 13, 1, 2, 3, 4],
        index=pd.date_range(
            "2020-01-01",
            periods=8,
            freq="MS",
        ),
        name="Serie de prueba",
    )

    monkeypatch.setattr(
        mod,
        "preparar_serie",
        lambda datos, fuente, titulo: serie,
    )

    monkeypatch.setattr(
        mod,
        "SimpleExpSmoothing",
        lambda entrenamiento, initialization_method="estimated":
            ModeloSuavizadoFalso(
                [1, 2, 3, 4],
                {"alpha": 0.1},
            ),
    )

    monkeypatch.setattr(
        mod,
        "Holt",
        lambda entrenamiento, exponential=False, initialization_method="estimated":
            ModeloSuavizadoFalso(
                [2, 3, 4, 5],
                {"beta": 0.2},
            ),
    )

    monkeypatch.setattr(
        mod,
        "ExponentialSmoothing",
        lambda entrenamiento, trend, seasonal, seasonal_periods, initialization_method:
            ModeloSuavizadoFalso(
                [1, 1, 1, 1],
                {"gamma": 0.3},
            ),
    )

    monkeypatch.setattr(
        mod,
        "ajustar_arima",
        lambda entrenamiento, candidatos: (
            ModeloARIMAFalso([0, 0, 0, 0]),
            (1, 0, 0),
            [
                {
                    "orden": "(1, 0, 0)",
                    "AIC": 123.45,
                    "convergio": True,
                    "error": "",
                }
            ],
        ),
    )

    configuracion = {
        "titulo": "Serie de prueba",
        "fuente": "demo",
        "candidatos_arima": [(1, 0, 0)],
    }

    tabla = mod.evaluar_serie(
        "serie_demo",
        configuracion,
        pd.DataFrame(),
    )

    assert len(tabla) == 4
    assert tabla.iloc[0]["modelo"] == "Simple"

    assert (
        tmp_path / "serie_demo_candidatos_arima.csv"
    ).is_file()

    assert (
        tmp_path / "serie_demo_metricas.csv"
    ).is_file()

    assert (
        tmp_path / "serie_demo_predicciones_prueba.csv"
    ).is_file()

    assert (
        tmp_path / "serie_demo_parametros_modelos.txt"
    ).is_file()

    assert (
        tmp_path / "serie_demo_comparacion_modelos.png"
    ).is_file()

    contenido = (
        tmp_path / "serie_demo_parametros_modelos.txt"
    ).read_text(encoding="utf-8")

    assert "Mejor modelo: Simple" in contenido
