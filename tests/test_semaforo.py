import pandas as pd
import pytest

from src.semaforo import (
    IND_INFLACION,
    IND_TIIE,
    Umbrales,
    calcular_situacion,
    cargar_pronosticos,
    error_tipico,
    inflacion_anual_acumulada,
    percentil_historico,
    preparar_pronostico,
    serie_mensual,
)


def construir_oro(tiie, inflacion, inicio="2020-01", abierto_ultimo=False):
    """Crea un DataFrame con la forma de la capa Oro."""
    filas = []

    for indicador, valores in [
        (IND_TIIE, tiie),
        (IND_INFLACION, inflacion),
    ]:
        periodos = pd.period_range(inicio, periods=len(valores), freq="M")

        for periodo, valor in zip(periodos, valores):
            filas.append(
                {
                    "periodo": periodo.strftime("%Y-%m"),
                    "indicador": indicador,
                    "valor": valor,
                    "mes_calendario_cerrado": True,
                }
            )

    oro = pd.DataFrame(filas)
    oro["periodo"] = pd.to_datetime(oro["periodo"])

    if abierto_ultimo:
        ultimo = oro[oro["indicador"] == IND_TIIE].index[-1]
        oro.loc[ultimo, "mes_calendario_cerrado"] = False

    return oro


def test_inflacion_anual_acumula_doce_meses():
    mensual = pd.Series(
        [1.0] * 12,
        index=pd.period_range("2024-01", periods=12, freq="M"),
    )

    anual = inflacion_anual_acumulada(mensual)

    assert anual.dropna().iloc[-1] == pytest.approx(
        (1.01**12 - 1) * 100
    )


def test_inflacion_anual_no_inventa_con_huecos():
    indice = pd.period_range("2024-01", periods=13, freq="M").delete(5)
    mensual = pd.Series([0.5] * 12, index=indice)

    assert inflacion_anual_acumulada(mensual).dropna().empty


def test_percentil_historico():
    serie = pd.Series([1.0, 2.0, 3.0, 4.0])

    assert percentil_historico(serie, 2.0) == pytest.approx(50.0)
    assert percentil_historico(serie, 4.0, meses=2) == pytest.approx(100.0)


def test_semaforo_verde_con_tasa_baja_y_a_la_baja():
    # TIIE cae de 8 a 3.5 con inflación anual cercana al 3 %
    tiie = [8.0] * 30 + [7.5, 7.0, 6.0, 5.0, 4.0, 3.5]
    inflacion = [0.25] * len(tiie)

    situacion = calcular_situacion(construir_oro(tiie, inflacion), 120)

    assert situacion.color == "verde"
    assert situacion.tendencia == "a la baja"
    assert situacion.puntaje >= 2


def test_semaforo_rojo_con_tasa_alta_y_al_alza():
    tiie = [4.0] * 30 + [5.0, 6.0, 7.0, 9.0, 10.0, 11.0]
    inflacion = [0.2] * len(tiie)

    situacion = calcular_situacion(construir_oro(tiie, inflacion), 120)

    assert situacion.color == "rojo"
    assert situacion.tendencia == "al alza"
    assert situacion.tasa_real > 4.0


def test_semaforo_amarillo_cuando_las_senales_se_cruzan():
    tiie = [6.0] * 36
    inflacion = [0.4] * 36

    situacion = calcular_situacion(construir_oro(tiie, inflacion), 120)

    assert situacion.color == "amarillo"
    assert situacion.tendencia == "estable"


def test_semaforo_gris_con_historial_corto():
    oro = construir_oro([6.0] * 14, [0.3] * 14)

    situacion = calcular_situacion(oro, 120)

    assert situacion.color == "gris"
    assert situacion.tiie is None


def test_semaforo_gris_sin_inflacion():
    oro = construir_oro([6.0] * 36, [0.3] * 36)
    oro = oro[oro["indicador"] == IND_TIIE]

    assert calcular_situacion(oro, 120).color == "gris"


def test_mes_abierto_no_entra_al_calculo():
    tiie = [6.0] * 35 + [20.0]
    inflacion = [0.3] * 36
    oro = construir_oro(tiie, inflacion, abierto_ultimo=True)

    situacion = calcular_situacion(oro, 120)

    assert situacion.tiie == pytest.approx(6.0)
    assert len(serie_mensual(oro, IND_TIIE)) == 35


def test_umbrales_son_ajustables():
    tiie = [6.0] * 36
    inflacion = [0.4] * 36
    oro = construir_oro(tiie, inflacion)

    base = calcular_situacion(oro, 120)
    estricto = calcular_situacion(
        oro, 120, Umbrales(tasa_real_baja=0.5)
    )

    # Con el umbral por defecto la tasa real (~1.1 %) cuenta como baja;
    # con uno más exigente deja de sumar.
    assert estricto.puntaje == base.puntaje - 1


def test_pronostico_recorta_limites_negativos_y_filtra_pasado():
    pronosticos = pd.DataFrame(
        {
            "fuente": ["banxico"] * 3,
            "modelo": ["ARIMA"] * 3,
            "periodo": pd.PeriodIndex(
                ["2026-11", "2026-12", "2027-01"], freq="M"
            ),
            "pronostico": [6.8, 6.9, 7.0],
            "limite_inferior_95": [3.0, 1.0, -0.5],
            "limite_superior_95": [10.0, 12.0, 14.0],
        }
    )

    tabla, ajustado = preparar_pronostico(
        pronosticos, "banxico", pd.Period("2026-11", freq="M")
    )

    assert list(tabla["periodo"].astype(str)) == ["2026-12", "2027-01"]
    assert tabla["limite_inferior_95"].min() == 0.0
    assert ajustado is True


def test_pronostico_ausente_devuelve_none(tmp_path):
    assert cargar_pronosticos(tmp_path / "no_existe.csv") is None
    assert preparar_pronostico(None, "banxico", pd.Period("2026-11")) == (
        None,
        False,
    )
    assert error_tipico(tmp_path / "no_existe.csv", "banxico_tiie") is None


def test_error_tipico_toma_el_mejor_modelo(tmp_path):
    ruta = tmp_path / "modelos.csv"
    pd.DataFrame(
        {
            "serie": ["banxico_tiie", "banxico_tiie", "inegi_inflacion"],
            "RMSE": [2.0, 1.5, 0.1],
        }
    ).to_csv(ruta, index=False)

    assert error_tipico(ruta, "banxico_tiie") == pytest.approx(1.5)
