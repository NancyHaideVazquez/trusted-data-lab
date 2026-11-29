from datetime import datetime

import pandas as pd
import pytest

from e3.retrospectiva_psp import (
    CALIDAD,
    detectar_superposiciones,
    identificar_etapa,
    normalizar,
    obtener_intervalo,
    resumir_defectos,
    resumir_revision,
    resumir_tiempos,
)


@pytest.fixture(scope="module")
def tiempos():
    return pd.concat(
        [
            resumir_tiempos(
                CALIDAD / f"tiempo-{persona}.csv",
                persona,
            )
            for persona in ["david", "nancy"]
        ],
        ignore_index=True,
    )


@pytest.fixture(scope="module")
def defectos():
    return pd.concat(
        [
            resumir_defectos(
                CALIDAD / f"defectos-{persona}.csv",
                persona,
            )
            for persona in ["david", "nancy"]
        ],
        ignore_index=True,
    )


def test_normalizar():
    assert normalizar("REVISI\u00d3N") == "revision"
    assert normalizar(" C\u00f3digo ") == "codigo"


def test_identificar_etapas():
    assert identificar_etapa("2026-11-07") == "E0"
    assert identificar_etapa("2026-11-13") == "E1"
    assert identificar_etapa("2026-11-23") == "E2"
    assert identificar_etapa("2026-11-29") == "E3"

    assert identificar_etapa(
        "", "E2 - Descansos"
    ) == "E2"


def test_intervalo_medianoche():
    inicio, fin = obtener_intervalo(
        "2026-11-11",
        "21:30",
        "00:30",
    )

    assert (
        fin - inicio
    ).total_seconds() / 60 == 180


def test_superposiciones():
    intervalos = [
        (
            datetime(2026, 11, 6, 16),
            datetime(2026, 11, 6, 17),
        ),
        (
            datetime(2026, 11, 6, 16, 30),
            datetime(2026, 11, 6, 18),
        ),
    ]

    assert detectar_superposiciones(intervalos) == 30

    assert detectar_superposiciones([]) == 0


def test_tiempos_david_e3(tiempos):
    fila = tiempos.loc[
        tiempos["integrante"].eq("david")
        & tiempos["etapa"].eq("E3")
    ].iloc[0]

    assert fila["minutos_estimados"] >= 172
    assert fila["minutos_descanso"] >= 15

    assert fila["minutos_horario"] == 0


def test_apoyo_no_duplicado(tiempos):
    fila = tiempos.loc[
        tiempos["integrante"].eq("nancy")
        & tiempos["etapa"].eq("E2")
    ].iloc[0]

    assert fila["minutos_apoyo_excluidos"] == 75


def test_solapamiento_nancy(tiempos):
    fila = tiempos.loc[
        tiempos["integrante"].eq("nancy")
        & tiempos["etapa"].eq("E0")
    ].iloc[0]

    assert fila["superposicion_bruta_min"] == 250

    assert fila["limite_inferior_efectivo_min"] == 532


def test_defectos_unicos(defectos):
    assert len(defectos) >= 40

    assert not defectos.duplicated(
        ["integrante", "numero"]
    ).any()


def test_tiempos_desconocidos(defectos):
    fila = defectos.loc[
        defectos["integrante"].eq("david")
        & defectos["numero"].eq(15)
    ].iloc[0]

    assert pd.isna(fila["minutos_correccion"])


def test_revision_defectos(defectos):
    resumen = resumir_revision(defectos)

    fila = resumen.loc[
        resumen["integrante"].eq("nancy")
        & resumen["etapa"].eq("E1")
    ].iloc[0]

    assert fila["defectos_registrados"] == 10
    assert fila["corregidos_registrados"] == 9
    assert fila["sin_eliminacion_registrada"] == 1

    assert fila["correcciones_con_tiempo"] == 9
    assert fila["minutos_correccion_conocidos"] == 103

    assert fila["media_correccion_min"] == pytest.approx(
        103 / 9
    )