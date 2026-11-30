import numpy as np
import pytest

from e3.manova import (
    CAMPOS,
    RUTA_CENSO,
    VARIABLES,
    calcular_anova,
    calcular_manova,
    construir_localidades,
    diagnosticar_supuestos,
)


@pytest.fixture(scope="module")
def localidades():
    return construir_localidades(RUTA_CENSO)


@pytest.fixture(scope="module")
def diagnostico(localidades):
    datos, _ = localidades
    return diagnosticar_supuestos(datos)


@pytest.fixture(scope="module")
def manova(localidades):
    datos, _ = localidades
    return calcular_manova(datos)


@pytest.fixture(scope="module")
def anova(localidades):
    datos, _ = localidades
    return calcular_anova(datos)


def test_cantidad_localidades(localidades):
    datos, resumen = localidades

    assert len(datos) == 284
    assert resumen["candidatas"].sum() == 1226
    assert resumen["excluidas"].sum() == 942


def test_grupos_territoriales(localidades):
    datos, _ = localidades

    assert datos["municipio"].nunique() == 10

    assert datos.groupby("municipio").size().min() == 17


def test_claves_unicas(localidades):
    datos, _ = localidades

    assert datos["cvegeo_localidad"].is_unique

    assert datos["cvegeo_localidad"].str.len().eq(9).all()

    assert datos["cvegeo_localidad"].str.startswith("06").all()


def test_variables_completas(localidades):
    datos, _ = localidades

    assert len(VARIABLES) == 6

    assert datos[VARIABLES].notna().all().all()

    assert np.isfinite(
        datos[VARIABLES].to_numpy(dtype=float)
    ).all()


def test_rangos_variables(localidades):
    datos, _ = localidades

    porcentajes = datos[list(CAMPOS)]

    assert porcentajes.ge(0).all().all()
    assert porcentajes.le(100).all().all()

    assert datos["ocupantes_por_cuarto"].gt(0).all()

    assert datos["VIVPARH_CV"].gt(0).all()


def test_exclusion_registros_agregados(localidades):
    datos, _ = localidades

    codigos = datos["cvegeo_localidad"].str[-4:]

    assert not codigos.isin(
        ["0000", "9998", "9999"]
    ).any()


def test_normalidad_mardia(diagnostico):
    mardia, _ = diagnostico

    assert len(mardia) == 10

    assert mardia["rango"].eq(6).all()

    rechazados = (
        (mardia["p_asimetria"] < 0.05)
        | (mardia["p_curtosis"] < 0.05)
    )

    assert rechazados.sum() == 9


def test_box_m(diagnostico):
    _, box = diagnostico

    resultado = box.iloc[0]

    assert resultado["box_m"] == pytest.approx(
        1267.989261,
        rel=1e-6,
    )

    assert resultado["gl"] == 189

    assert 0 < resultado["p"] < 0.05


def test_rango_residual(diagnostico):
    _, box = diagnostico

    assert box.iloc[0]["rango_residual"] == 6

    assert box.iloc[0]["gl_residuales"] == 274


def test_wilks_pillai(manova):
    resultados = manova.set_index("estadistico")

    assert len(resultados) == 4

    assert resultados.loc[
        "Wilks' lambda", "Value"
    ] == pytest.approx(
        0.5734834525,
        rel=1e-6,
    )

    assert resultados.loc[
        "Pillai's trace", "Value"
    ] == pytest.approx(
        0.5071622013,
        rel=1e-6,
    )

    assert resultados["Pr > F"].gt(0).all()

    assert resultados["Pr > F"].lt(0.05).all()

    assert resultados["interpretacion"].eq(
        "exploratoria"
    ).all()


def test_anova_holm(anova):
    assert len(anova) == 6

    nominales = set(
        anova.loc[
            anova["p_holm"] < 0.05,
            "variable",
        ]
    )

    assert nominales == {
        "lavadora_pct",
        "internet_pct",
        "ocupantes_por_cuarto",
    }

    assert anova["p_holm"].between(0, 1).all()

    assert (
        anova["p_holm"] >= anova["p_original"]
    ).all()

    assert anova["interpretacion"].eq(
        "exploratoria"
    ).all()


def test_tamano_efecto(anova):
    resultados = anova.set_index("variable")

    assert resultados["eta2"].between(0, 1).all()

    assert resultados["eta2"].idxmax() == (
        "ocupantes_por_cuarto"
    )

    assert resultados.loc[
        "internet_pct", "eta2"
    ] == pytest.approx(
        0.151537,
        rel=1e-5,
    )