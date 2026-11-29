
import pandas as pd

import src.ejecutar_integracion as mod


def test_ejecutar_integracion_conserva_registros(
    tmp_path, monkeypatch
):
    # Simular la ubicación del proyecto.
    carpeta_src = tmp_path / "src"
    carpeta_src.mkdir()

    monkeypatch.setattr(
        mod, "__file__",
        str(carpeta_src / "ejecutar_integracion.py")
    )

    reportes = tmp_path / "data" / "reportes"
    reportes.mkdir(parents=True)

    # Datos sintéticos, independientes de E2.
    inegi = pd.DataFrame([{
        "periodo": "2026-01",
        "fuente": "inegi",
        "serie_id": "910402",
        "valor": 0.4,
        "archivo_origen": "captura_inegi.json",
        "fecha_ingesta_utc": "2026-01-31T12:00:00Z",
    }])

    banxico = pd.DataFrame([{
        "periodo": "2026-01",
        "fuente": "banxico",
        "serie_id": "SF43783",
        "valor": 8.5,
        "archivo_origen": "captura_banxico.json",
        "fecha_ingesta_utc": "2026-01-31T12:00:00Z",
    }])

    inegi.to_csv(
        reportes / "limpieza_preliminar_inegi.csv",
        index=False,
    )

    banxico.to_csv(
        reportes / "reduccion_banxico.csv",
        index=False,
    )

    # Sustituir únicamente la función de integración.
    def integracion_controlada(
        datos_inegi,
        datos_banxico,
        incluir_trazabilidad=False,
    ):
        assert incluir_trazabilidad is True

        return pd.concat(
            [datos_inegi, datos_banxico],
            ignore_index=True,
        )

    monkeypatch.setattr(
        mod,
        "integrar_datos",
        integracion_controlada,
    )

    # Ejecutar el módulo usando rutas temporales.
    mod.main()

    salida = (
        tmp_path
        / "data/plata/integracion_mensual_e2.csv"
    )

    assert salida.is_file()

    resultado = pd.read_csv(
        salida,
        dtype={"serie_id": str},
    )

    assert len(resultado) == 2
    assert set(resultado["fuente"]) == {
        "inegi",
        "banxico",
    }

    assert resultado["archivo_origen"].notna().all()
    assert resultado["fecha_ingesta_utc"].notna().all()

    assert set(resultado["serie_id"]) == {
        "910402",
        "SF43783",
    }
