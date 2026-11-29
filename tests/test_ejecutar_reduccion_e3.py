
import pandas as pd
import pytest

from src import reduccion
import src.ejecutar_reduccion as mod


def test_ejecutar_reduccion_genera_csv(tmp_path, monkeypatch):
    carpeta_src = tmp_path / "src"
    carpeta_src.mkdir()

    monkeypatch.setattr(
        mod,
        "__file__",
        str(carpeta_src / "ejecutar_reduccion.py"),
    )

    reportes = tmp_path / "data" / "reportes"
    reportes.mkdir(parents=True)

    datos = pd.DataFrame({
        "fecha": ["2026-01-02", "2026-01-05", "2026-02-02"],
        "valor": [8.0, 10.0, 9.0],
    })

    datos.to_csv(
        reportes / "limpieza_preliminar_banxico.csv",
        index=False,
    )

    def reduccion_controlada(datos_entrada):
        return pd.DataFrame({
            "periodo": ["2026-01", "2026-02"],
            "valor": [9.0, 9.0],
        })

    monkeypatch.setattr(
        mod,
        "reducir_datos",
        reduccion_controlada,
    )

    mod.main()

    salida = reportes / "reduccion_banxico.csv"

    assert salida.is_file()

    resultado = pd.read_csv(salida)

    assert len(resultado) == 2
    assert resultado["periodo"].tolist() == [
        "2026-01",
        "2026-02",
    ]
    assert resultado["valor"].tolist() == [
        9.0,
        9.0,
    ]
