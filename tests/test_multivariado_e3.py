import numpy as np
import pandas as pd
import pytest

from e3.multivariado import BRONCE, VARIABLES, analizar, construir_matriz


@pytest.fixture(scope="module")
def matriz():
    return construir_matriz(BRONCE)


@pytest.fixture(scope="module")
def resultados(matriz):
    return analizar(matriz)


def test_matriz_municipal(matriz):
    assert matriz[VARIABLES].shape == (10, 6)


def test_claves_municipales(matriz):
    assert matriz["cvegeo"].is_unique
    assert matriz["cvegeo"].tolist() == [
        f"06{i:03d}" for i in range(1, 11)
    ]


def test_completitud(matriz):
    assert matriz[VARIABLES].notna().all().all()
    assert np.isfinite(matriz[VARIABLES].to_numpy()).all()


def test_porcentajes_validos(matriz):
    columnas = [v for v in VARIABLES if v.endswith("_pct")]
    assert matriz[columnas].ge(0).all().all()
    assert matriz[columnas].le(100).all().all()


def test_estandarizacion(resultados):
    z = resultados[0]

    np.testing.assert_allclose(
        z.mean(), 0, atol=1e-10
    )

    np.testing.assert_allclose(
        z.std(ddof=1), 1, atol=1e-10
    )


def test_varianza_total(resultados):
    varianza = resultados[3]

    assert varianza["varianza_explicada"].sum() == pytest.approx(1)
    assert varianza["varianza_acumulada_pct"].iloc[-1] == pytest.approx(100)


def test_autovalores(resultados):
    valores = resultados[3]["autovalor"].to_numpy()

    assert (valores > 0).all()
    assert (np.diff(valores) <= 0).all()
    assert valores.sum() == pytest.approx(6)


def test_cargas(resultados):
    cargas = resultados[2]

    assert cargas["variable"].tolist() == VARIABLES
    assert cargas.iloc[:, 1:].shape == (6, 6)
    assert cargas.iloc[:, 1:].abs().le(1 + 1e-10).all().all()


def test_puntuaciones(matriz, resultados):
    scores = resultados[1]

    assert scores.shape == (10, 8)

    pd.testing.assert_series_equal(
        scores["cvegeo"], matriz["cvegeo"]
    )

    assert np.isfinite(scores.iloc[:, 2:].to_numpy()).all()


def test_normalidad_multivariada(resultados):
    diagnostico = resultados[4]
    distancias = resultados[5]

    assert diagnostico["n"] == 10
    assert diagnostico["p"] == 6
    assert diagnostico["rango"] == 6
    assert diagnostico["faltantes"] == 0
    assert 0 <= diagnostico["asimetria_p_asintotico"] <= 1
    assert 0 <= diagnostico["curtosis_p_asintotico"] <= 1
    assert len(distancias) == 10
    assert (distancias >= 0).all()


def test_varianza_componentes_principales(resultados):
    acumulada = resultados[3]["varianza_acumulada_pct"]

    assert acumulada.iloc[1] == pytest.approx(
        92.088835, abs=0.0001
    )


def test_reproducibilidad(matriz, resultados):
    repeticion = analizar(matriz)

    for indice in range(4):
        pd.testing.assert_frame_equal(
            resultados[indice],
            repeticion[indice],
            check_exact=False,
            atol=1e-10,
            rtol=1e-10,
        )