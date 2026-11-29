import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]
RUTA_APP = RAIZ / "tablero/app.py"


@pytest.fixture
def tablero():
    app = AppTest.from_file(
        str(RUTA_APP),
        default_timeout=90,
    ).run()

    assert len(app.exception) == 0

    return app


def obtener_metrica(app, nombre):
    return next(
        metrica.value
        for metrica in app.metric
        if metrica.label == nombre
    )


def obtener_grafica(app, clave):
    return next(
        grafica
        for grafica in app.get("plotly_chart")
        if grafica.key == clave
    )


def claves_graficas(app):
    return {
        grafica.key
        for grafica in app.get("plotly_chart")
    }


def test_superficie_total(tablero):
    municipios = gpd.read_file(
        RAIZ / "data/plata/municipios_colima_2026.gpkg"
    )

    superficie = (
        municipios.to_crs(epsg=6933).geometry.area.sum()
        / 1_000_000
    )

    assert obtener_metrica(
        tablero,
        "Superficie territorial seleccionada",
    ) == f"{superficie:,.2f} km²"

    assert superficie > 0


def test_superficie_colima(tablero):
    tablero.sidebar.selectbox[0].select("Colima").run()

    assert len(tablero.exception) == 0

    assert obtener_metrica(
        tablero,
        "Superficie territorial seleccionada",
    ) == "745.47 km²"


def test_superficie_villa_de_alvarez(tablero):
    tablero.sidebar.selectbox[0].select(
        "Villa de Álvarez"
    ).run()

    assert len(tablero.exception) == 0

    assert obtener_metrica(
        tablero,
        "Superficie territorial seleccionada",
    ) == "287.45 km²"


def test_indicadores_territoriales(tablero):
    selector = tablero.selectbox(key="indicador_mapa")

    esperados = {
        "Distribución original",
        "Superficie municipal (km²)",
        "Disponibilidad de agua (%)",
        "Disponibilidad de drenaje (%)",
        "Disponibilidad de electricidad (%)",
        "Disponibilidad de lavadora (%)",
        "Acceso a internet (%)",
        "Ocupantes por cuarto",
    }

    assert esperados.issubset(set(selector.options))


def test_mapa_tematico_internet(tablero):
    tablero.selectbox(
        key="indicador_mapa"
    ).select("Acceso a internet (%)").run()

    assert len(tablero.exception) == 0

    assert tablero.selectbox(
        key="indicador_mapa"
    ).value == "Acceso a internet (%)"

    grafica = obtener_grafica(
        tablero,
        "mapa_territorial",
    )

    figura = json.loads(grafica.proto.spec)

    assert any(
        traza["type"] == "choroplethmap"
        for traza in figura["data"]
    )

    assert figura["layout"]["coloraxis"]["cmin"] == 0
    assert figura["layout"]["coloraxis"]["cmax"] == 100


def test_exclusion_visual_islas(tablero):
    grafica = obtener_grafica(
        tablero,
        "mapa_territorial",
    )

    figura = json.loads(grafica.proto.spec)

    entidades = {}

    for traza in figura["data"]:
        if traza["type"] == "choroplethmap":
            for feature in traza["geojson"]["features"]:
                clave = feature["properties"]["cvegeo"]
                entidades[clave] = feature

    assert len(entidades) == 10

    visual = gpd.GeoDataFrame.from_features(
        list(entidades.values()),
        crs="EPSG:4326",
    ).explode(index_parts=False)

    assert (
        visual.geometry.representative_point().x > -106
    ).all()

    original = gpd.read_file(
        RAIZ / "data/plata/municipios_colima_2026.gpkg"
    ).to_crs(epsg=4326).explode(index_parts=False)

    assert int(
        (original.geometry.representative_point().x < -106).sum()
    ) == 4


def test_comparacion_superficies(tablero):
    grafica = obtener_grafica(
        tablero,
        "comparacion_superficies",
    )

    figura = json.loads(grafica.proto.spec)

    nombres = {
        nombre
        for traza in figura["data"]
        for nombre in traza["y"]
    }

    assert len(nombres) == 10
    assert "Colima" in nombres
    assert "Villa de Álvarez" in nombres


def test_graficas_calidad(tablero):
    esperadas = {
        "calidad_geoespacial",
        "calidad_iso25012",
        "validacion_integracion",
        "completitud_fuentes",
        "limpieza_fuentes",
    }

    assert esperadas.issubset(
        claves_graficas(tablero)
    )


def test_completitud_pca(tablero):
    assert obtener_metrica(
        tablero, "Municipios analizados"
    ) == "10"

    assert obtener_metrica(
        tablero, "Variables del PCA"
    ) == "6"

    assert obtener_metrica(
        tablero, "Valores faltantes"
    ) == "0"

    assert obtener_metrica(
        tablero, "Completitud PCA"
    ) == "100.00 %"

    assert "completitud_matriz_pca" in claves_graficas(tablero)


def test_distribucion_fuentes(tablero):
    ruta_oro = (
        RAIZ / "data/oro/indicadores_mensuales_e2.csv"
    )

    if not ruta_oro.is_file():
        assert any(
            "Oro" in aviso.value
            for aviso in tablero.warning
        )
        return

    grafica = obtener_grafica(
        tablero,
        "distribucion_fuentes_oro",
    )

    figura = json.loads(grafica.proto.spec)

    oro = pd.read_csv(ruta_oro)

    esperadas = set(
        oro["fuente"].str.upper().unique()
    )

    assert set(figura["data"][0]["labels"]) == esperadas

    assert obtener_metrica(
        tablero, "Registros económicos"
    ) == str(len(oro))


def test_diagrama_trazabilidad(tablero):
    grafica = obtener_grafica(
        tablero,
        "diagrama_trazabilidad",
    )

    figura = json.loads(grafica.proto.spec)

    traza = figura["data"][0]

    assert traza["type"] == "sankey"
    assert len(traza["node"]["label"]) == 13
    assert len(traza["link"]["source"]) == 12
    assert len(traza["link"]["target"]) == 12


def test_pestana_pca_conservada(tablero):
    esperadas = {
        "Mapa territorial",
        "Indicadores económicos",
        "Calidad de datos",
        "Trazabilidad",
        "Análisis multivariado (PCA)",
    }

    encontradas = {
        pestana.label for pestana in tablero.tabs
    }

    assert esperadas.issubset(encontradas)

    assert len(tablero.exception) == 0