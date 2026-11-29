import pandas as pd
import pytest

import src.ejecutar_oro_e2 as mod


@pytest.fixture
def entorno_oro(tmp_path, monkeypatch):
    carpeta_src = tmp_path / "src"
    carpeta_src.mkdir()

    monkeypatch.setattr(
        mod,
        "__file__",
        str(carpeta_src / "ejecutar_oro_e2.py"),
    )

    plata = tmp_path / "data" / "plata"
    plata.mkdir(parents=True)

    datos = pd.DataFrame([
        {
            "periodo": "2026-01",
            "fuente": "inegi",
            "serie_id": "910402",
            "valor": 0.4,
            "archivo_origen": "captura_inegi.json",
            "fecha_ingesta_utc": "2026-01-31T12:00:00Z",
        },
        {
            "periodo": "2026-01",
            "fuente": "banxico",
            "serie_id": "SF43783",
            "valor": 8.5,
            "archivo_origen": "captura_banxico.json",
            "fecha_ingesta_utc": "2026-01-31T12:00:00Z",
        },
    ])

    entrada = plata / "integracion_mensual_e2.csv"
    datos.to_csv(entrada, index=False)

    return tmp_path, entrada, datos


def test_generar_oro_conserva_valores(
    entorno_oro, monkeypatch
):
    raiz, _entrada, datos = entorno_oro

    # Aislar el ejecutor; preparar_oro tiene pruebas propias.
    monkeypatch.setattr(
        mod,
        "preparar_oro",
        lambda plata: plata.copy(),
    )

    mod.main()

    salida = (
        raiz / "data/oro/indicadores_mensuales_e2.csv"
    )

    assert salida.is_file()

    oro = pd.read_csv(
        salida,
        dtype={"serie_id": str},
    )

    assert len(oro) == len(datos)
    assert oro["valor"].tolist() == datos["valor"].tolist()
    assert oro["archivo_origen"].notna().all()


def test_generar_oro_rechaza_falta_trazabilidad(
    entorno_oro,
):
    _, entrada, datos = entorno_oro

    datos = datos.drop(columns=["archivo_origen"])
    datos.to_csv(entrada, index=False)

    with pytest.raises(
        ValueError,
        match="Faltan columnas de trazabilidad",
    ):
        mod.main()


def test_generar_oro_rechaza_trazabilidad_nula(
    entorno_oro,
):
    _, entrada, datos = entorno_oro

    datos.loc[0, "archivo_origen"] = None
    datos.to_csv(entrada, index=False)

    with pytest.raises(
        ValueError,
        match="Existen registros sin trazabilidad",
    ):
        mod.main()


def test_generar_oro_rechaza_cambio_de_valor(
    entorno_oro, monkeypatch
):
    _, _entrada, _datos = entorno_oro

    def alterar_oro(plata):
        resultado = plata.copy()
        resultado.loc[0, "valor"] += 1
        return resultado

    monkeypatch.setattr(
        mod,
        "preparar_oro",
        alterar_oro,
    )

    with pytest.raises(
        RuntimeError,
        match="Se modificaron valores",
    ):
        mod.main()