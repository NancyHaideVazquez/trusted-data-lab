from pathlib import Path

import pandas as pd

import src.experimento_confirmacion_x05_e2 as mod


def test_normalizar_ordena_los_registros():
    datos = pd.DataFrame(
        [
            {"periodo": "2026-02", "fuente": "inegi", "serie_id": "910402", "valor": 2},
            {"periodo": "2026-01", "fuente": "banxico", "serie_id": "SF43783", "valor": 1},
            {"periodo": "2026-01", "fuente": "inegi", "serie_id": "910402", "valor": 3},
        ]
    )

    ordenado = mod.normalizar(datos)

    esperado = [
        ("2026-01", "banxico", "SF43783"),
        ("2026-01", "inegi", "910402"),
        ("2026-02", "inegi", "910402"),
    ]

    obtenido = list(
        ordenado[["periodo", "fuente", "serie_id"]].itertuples(index=False, name=None)
    )

    assert obtenido == esperado


def test_checksum_independiente_del_orden():
    datos_1 = pd.DataFrame(
        [
            {"periodo": "2026-01", "fuente": "inegi", "serie_id": "910402", "valor": 10},
            {"periodo": "2026-01", "fuente": "banxico", "serie_id": "SF43783", "valor": 11},
        ]
    )

    datos_2 = pd.DataFrame(
        [
            {"periodo": "2026-01", "fuente": "banxico", "serie_id": "SF43783", "valor": 11},
            {"periodo": "2026-01", "fuente": "inegi", "serie_id": "910402", "valor": 10},
        ]
    )

    assert mod.calcular_checksum(datos_1) == mod.calcular_checksum(datos_2)


def test_analizar_resultados_genera_reportes_y_figuras(tmp_path, monkeypatch):
    reportes = tmp_path / "reportes"
    figuras = tmp_path / "figuras"

    reportes.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(mod, "REPORTES", reportes)
    monkeypatch.setattr(mod, "FIGURAS", figuras)
    monkeypatch.setattr(mod, "REPLICAS", 3)

    resultados = [
        {
            "replica": 1,
            "configuracion": "baseline",
            "tiempo_ms": 100.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
        {
            "replica": 1,
            "configuracion": "candidata",
            "tiempo_ms": 80.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
        {
            "replica": 2,
            "configuracion": "baseline",
            "tiempo_ms": 110.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
        {
            "replica": 2,
            "configuracion": "candidata",
            "tiempo_ms": 85.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
        {
            "replica": 3,
            "configuracion": "baseline",
            "tiempo_ms": 120.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
        {
            "replica": 3,
            "configuracion": "candidata",
            "tiempo_ms": 90.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
    ]

    mod.analizar_resultados(resultados)

    assert (reportes / "resumen_confirmacion_x05.csv").is_file()
    assert (reportes / "comparacion_confirmacion_x05.csv").is_file()

    assert (figuras / "01_comparacion_promedios.png").is_file()
    assert (figuras / "02_comparacion_replicas.png").is_file()
    assert (figuras / "03_diferencias_pareadas.png").is_file()

    comparacion = pd.read_csv(reportes / "comparacion_confirmacion_x05.csv")

    assert comparacion.loc[0, "errores_totales"] == 0
    assert comparacion.loc[0, "checksums_distintos"] == 1
    assert comparacion.loc[0, "promedio_baseline_ms"] > comparacion.loc[0, "promedio_candidata_ms"]
    assert "Mejora" in comparacion.loc[0, "conclusion"]


def test_analizar_resultados_con_errores_no_genera_archivos(tmp_path, monkeypatch):
    reportes = tmp_path / "reportes"
    figuras = tmp_path / "figuras"

    monkeypatch.setattr(mod, "REPORTES", reportes)
    monkeypatch.setattr(mod, "FIGURAS", figuras)
    monkeypatch.setattr(mod, "REPLICAS", 2)

    resultados = [
        {
            "replica": 1,
            "configuracion": "baseline",
            "tiempo_ms": 100.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 1,
            "detalle_error": "fallo controlado",
        },
        {
            "replica": 1,
            "configuracion": "candidata",
            "tiempo_ms": 90.0,
            "registros_salida": 10,
            "tamano_bytes": 1000,
            "checksum_sha256": "abc",
            "salida_equivalente": True,
            "errores": 0,
            "detalle_error": "",
        },
    ]

    mod.analizar_resultados(resultados)

    assert not (reportes / "resumen_confirmacion_x05.csv").exists()
    assert not (reportes / "comparacion_confirmacion_x05.csv").exists()
    assert not figuras.exists()