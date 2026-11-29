import numpy as np
import pandas as pd

import src.pronostico_final as mod


def construir_serie(
    n=72,
    base=10.0,
    tendencia=0.05,
    amplitud=0.8,
):
    fechas = pd.date_range(
        "2019-01-01",
        periods=n,
        freq="MS",
    )

    t = np.arange(n, dtype=float)

    valores = (
        base
        + tendencia * t
        + amplitud * np.sin(2 * np.pi * t / 12)
    )

    return pd.Series(valores, index=fechas)


def construir_dataset():
    fechas = pd.date_range(
        "2019-01-01",
        periods=72,
        freq="MS",
    )

    t = np.arange(72, dtype=float)

    banxico = (
        8
        + 0.01 * t
        + 0.25 * np.sin(2 * np.pi * t / 12)
    )

    inegi = (
        4
        + 0.02 * t
        + 0.60 * np.sin(2 * np.pi * t / 12)
    )

    df_banxico = pd.DataFrame(
        {
            "periodo": fechas.strftime("%Y-%m"),
            "fuente": "banxico",
            "serie_id": "SF43783",
            "indicador": "TIIE a 28 dias",
            "valor": banxico,
        }
    )

    df_inegi = pd.DataFrame(
        {
            "periodo": fechas.strftime("%Y-%m"),
            "fuente": "inegi",
            "serie_id": "910402",
            "indicador": "Inflacion mensual",
            "valor": inegi,
        }
    )

    return pd.concat(
        [df_banxico, df_inegi],
        ignore_index=True,
    )


def test_pronosticar_banxico_genera_tabla_y_diagnostico(
    monkeypatch,
):
    monkeypatch.setattr(mod, "HORIZONTE", 3)

    serie = construir_serie(
        base=8.0,
        tendencia=0.01,
        amplitud=0.25,
    )

    tabla, diagnostico = mod.pronosticar_banxico(
        serie
    )

    assert len(tabla) == 3
    assert list(tabla.columns) == [
        "periodo",
        "pronostico",
        "limite_inferior_95",
        "limite_superior_95",
    ]

    assert set(diagnostico.keys()) == {
        "lb_p12",
        "lb_p24",
    }

    assert tabla["limite_inferior_95"].le(
        tabla["limite_superior_95"]
    ).all()


def test_pronosticar_inegi_genera_tabla_y_diagnostico(
    monkeypatch,
):
    monkeypatch.setattr(mod, "HORIZONTE", 3)
    monkeypatch.setattr(mod, "N_SIMULACIONES", 100)

    serie = construir_serie(
        base=4.0,
        tendencia=0.02,
        amplitud=0.60,
    )

    tabla, diagnostico = mod.pronosticar_inegi(
        serie
    )

    assert len(tabla) == 3
    assert list(tabla.columns) == [
        "periodo",
        "pronostico",
        "limite_inferior_95",
        "limite_superior_95",
    ]

    assert set(diagnostico.keys()) == {
        "lb_p12",
        "lb_p24",
    }

    assert tabla["limite_inferior_95"].le(
        tabla["limite_superior_95"]
    ).all()


def test_guardar_grafica_crea_png(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(mod, "SALIDA", tmp_path)

    serie = construir_serie()

    tabla = pd.DataFrame(
        {
            "periodo": ["2025-01", "2025-02", "2025-03"],
            "pronostico": [10.2, 10.4, 10.6],
            "limite_inferior_95": [9.8, 10.0, 10.2],
            "limite_superior_95": [10.6, 10.8, 11.0],
        }
    )

    ruta = mod.guardar_grafica(
        serie,
        tabla,
        "Serie de prueba",
        "prueba",
    )

    assert ruta.is_file()
    assert ruta.name == "prueba_pronostico_final.png"


def test_ejecutar_serie_banxico_guarda_csv_y_png(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(mod, "SALIDA", tmp_path)

    datos = construir_dataset()

    base = pd.DataFrame(
        {
            "periodo": ["2025-01", "2025-02"],
            "pronostico": [8.1, 8.2],
            "limite_inferior_95": [7.9, 8.0],
            "limite_superior_95": [8.3, 8.4],
        }
    )

    def falso_pronostico(_serie):
        return base.copy(), {
            "lb_p12": 0.20,
            "lb_p24": 0.30,
        }

    def falsa_grafica(_serie, _tabla, _titulo, nombre):
        ruta = tmp_path / f"{nombre}_pronostico_final.png"
        ruta.write_bytes(b"png")
        return ruta

    monkeypatch.setattr(
        mod,
        "pronosticar_banxico",
        falso_pronostico,
    )
    monkeypatch.setattr(
        mod,
        "guardar_grafica",
        falsa_grafica,
    )

    tabla = mod.ejecutar_serie(
        datos,
        "banxico_tiie",
        "banxico",
        "TIIE a 28 dias",
    )

    csv_salida = (
        tmp_path / "banxico_tiie_pronostico_final.csv"
    )
    png_salida = (
        tmp_path / "banxico_tiie_pronostico_final.png"
    )

    assert csv_salida.is_file()
    assert png_salida.is_file()
    assert tabla["fuente"].eq("banxico").all()
    assert tabla["modelo"].eq("ARIMA(3,0,0)").all()


def test_ejecutar_serie_inegi_muestra_advertencia(
    tmp_path,
    monkeypatch,
    capsys,
):
    monkeypatch.setattr(mod, "SALIDA", tmp_path)

    datos = construir_dataset()

    base = pd.DataFrame(
        {
            "periodo": ["2025-01", "2025-02"],
            "pronostico": [4.1, 4.2],
            "limite_inferior_95": [3.9, 4.0],
            "limite_superior_95": [4.3, 4.4],
        }
    )

    def falso_pronostico(_serie):
        return base.copy(), {
            "lb_p12": 0.01,
            "lb_p24": 0.20,
        }

    def falsa_grafica(_serie, _tabla, _titulo, nombre):
        ruta = tmp_path / f"{nombre}_pronostico_final.png"
        ruta.write_bytes(b"png")
        return ruta

    monkeypatch.setattr(
        mod,
        "pronosticar_inegi",
        falso_pronostico,
    )
    monkeypatch.setattr(
        mod,
        "guardar_grafica",
        falsa_grafica,
    )

    tabla = mod.ejecutar_serie(
        datos,
        "inegi_inflacion",
        "inegi",
        "Inflacion mensual",
    )

    salida = capsys.readouterr()

    assert "ADVERTENCIA" in salida.out
    assert tabla["fuente"].eq("inegi").all()
    assert tabla["modelo"].eq(
        "Holt-Winters aditivo"
    ).all()