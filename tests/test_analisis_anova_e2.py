
import pandas as pd
import pytest

import src.analisis_anova_3_2_e2 as mod


@pytest.fixture
def rutas_temporales(tmp_path, monkeypatch):
    reportes = tmp_path / "reportes"
    figuras = tmp_path / "figuras"

    reportes.mkdir(parents=True)

    monkeypatch.setattr(mod, "REPORTES", reportes)
    monkeypatch.setattr(mod, "FIGURAS", figuras)

    return reportes, figuras


def crear_datos_validos():
    registros = []
    orden = 1

    for procesos in (1, 2, 4):
        for formato in ("CSV", "Parquet"):
            for replica in (1, 2):
                # Valores sintéticos con diferencias controladas.
                tiempo = (
                    120
                    - procesos * 8
                    + (12 if formato == "CSV" else 0)
                    + replica * (2 + procesos)
                    + (replica * procesos % 3) * 0.7
                )

                registros.append({
                    "orden": orden,
                    "replica": replica,
                    "procesos": procesos,
                    "formato": formato,
                    "tiempo_ms": float(tiempo),
                })

                orden += 1

    return pd.DataFrame(registros)


def test_analisis_anova_genera_reportes(rutas_temporales):
    reportes, figuras = rutas_temporales

    datos = crear_datos_validos()

    datos.to_csv(
        reportes / "experimento_anova_3_2.csv",
        index=False,
    )

    mod.analizar_experimento()

    archivos_csv = [
        "anova_3_2.csv",
        "resumen_anova_3_2.csv",
        "diagnostico_anova_3_2.csv",
    ]

    for nombre in archivos_csv:
        assert (reportes / nombre).is_file()

    graficas = [
        "01_efecto_procesos.png",
        "02_efecto_formato.png",
        "03_interaccion.png",
        "04_residuos.png",
        "05_qqplot.png",
        "06_residuos_orden.png",
    ]

    for nombre in graficas:
        assert (figuras / nombre).is_file()

    resumen = pd.read_csv(
        reportes / "resumen_anova_3_2.csv"
    )

    diagnostico = pd.read_csv(
        reportes / "diagnostico_anova_3_2.csv"
    )

    assert len(resumen) == 6
    assert (resumen["count"] == 2).all()
    assert 0 <= diagnostico.loc[0, "r2"] <= 1
    assert 0 <= diagnostico.loc[0, "shapiro_p"] <= 1
    assert 0 <= diagnostico.loc[0, "levene_p"] <= 1


def test_analisis_anova_rechaza_corridas_incompletas(
    rutas_temporales,
):
    reportes, _figuras = rutas_temporales

    datos = crear_datos_validos().iloc[:10]

    datos.to_csv(
        reportes / "experimento_anova_3_2.csv",
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="Se esperaban 12 corridas",
    ):
        mod.analizar_experimento()


def test_analisis_anova_rechaza_diseno_incorrecto(
    rutas_temporales,
):
    reportes, _figuras = rutas_temporales

    datos = crear_datos_validos()

    # Conservamos 12 filas, pero duplicamos un tratamiento.
    datos.loc[0, "procesos"] = 2

    datos.to_csv(
        reportes / "experimento_anova_3_2.csv",
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="Diseno factorial incompleto",
    ):
        mod.analizar_experimento()
