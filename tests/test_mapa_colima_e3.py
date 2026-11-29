
import geopandas as gpd
import pytest
from shapely.geometry import MultiPolygon, Point, Polygon

import src.mapa_colima as mod


def crear_municipios():
    registros = []

    for i in range(10):
        x = -104.3 + (i % 5) * 0.12
        y = 19.0 + (i // 5) * 0.12

        geometria = Polygon([
            (x, y),
            (x + 0.08, y),
            (x + 0.08, y + 0.08),
            (x, y + 0.08),
        ])

        clave = f"06{i + 1:03d}"
        nombre = f"Municipio {i + 1}"

        if i == 0:
            clave = "06002"
            nombre = "Colima"
        elif i == 1:
            clave = "06010"
            nombre = "Villa de Álvarez"

        registros.append({
            "cvegeo": clave,
            "nomgeo": nombre,
            "geometry": geometria,
        })

    return gpd.GeoDataFrame(
        registros,
        geometry="geometry",
        crs="EPSG:4326",
    )


def test_mapa_rechaza_plata_inexistente(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        mod, "RUTA_PLATA",
        tmp_path / "inexistente.gpkg",
    )

    with pytest.raises(
        FileNotFoundError,
        match="No existe la capa Plata",
    ):
        mod.generar_mapa()


def test_mapa_rechaza_numero_incorrecto_municipios(
    tmp_path, monkeypatch
):
    datos = crear_municipios().iloc[:9].copy()

    ruta = tmp_path / "municipios.gpkg"
    datos.to_file(ruta, driver="GPKG")

    monkeypatch.setattr(mod, "RUTA_PLATA", ruta)

    with pytest.raises(
        ValueError,
        match="Se esperaban 10 municipios",
    ):
        mod.generar_mapa()


def test_mapa_rechaza_crs_ausente(
    tmp_path, monkeypatch
):
    datos = crear_municipios().set_crs(
        None,
        allow_override=True,
    )

    ruta = tmp_path / "municipios.gpkg"
    ruta.touch()

    monkeypatch.setattr(mod, "RUTA_PLATA", ruta)
    monkeypatch.setattr(
        mod.gpd,
        "read_file",
        lambda _: datos,
    )

    with pytest.raises(
        ValueError,
        match="La capa no tiene CRS definido",
    ):
        mod.generar_mapa()


def test_mapa_genera_imagen_y_destaca_municipios(
    tmp_path, monkeypatch
):
    datos = crear_municipios()

    ruta_plata = tmp_path / "municipios.gpkg"
    ruta_salida = tmp_path / "mapa_colima.png"

    datos.to_file(ruta_plata, driver="GPKG")

    monkeypatch.setattr(
        mod, "RUTA_PLATA", ruta_plata
    )
    monkeypatch.setattr(
        mod, "RUTA_SALIDA", ruta_salida
    )

    resultado = mod.generar_mapa()

    assert resultado == ruta_salida
    assert ruta_salida.is_file()
    assert ruta_salida.stat().st_size > 0


def test_mapa_rechaza_geometrias_fuera_de_colima(
    tmp_path, monkeypatch
):
    datos = crear_municipios()

    datos["geometry"] = [
        Point(-100 + i * 0.1, 25)
        for i in range(10)
    ]

    ruta = tmp_path / "puntos.gpkg"
    datos.to_file(ruta, driver="GPKG")

    monkeypatch.setattr(mod, "RUTA_PLATA", ruta)
    monkeypatch.setattr(
        mod, "RUTA_SALIDA",
        tmp_path / "sin_mapa.png",
    )

    with pytest.raises(
        ValueError,
        match="No se encontraron polígonos continentales",
    ):
        mod.generar_mapa()
