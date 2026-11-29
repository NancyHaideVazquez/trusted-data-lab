"""Pruebas de los indicadores municipales del Censo 2020."""

import hashlib
from pathlib import Path

import geopandas as gpd
import pandas as pd

from pipeline import vivienda_municipal as vm


def test_diez_municipios_y_claves_unicas():
    datos = pd.read_csv(vm.DESTINO, dtype={"cvegeo": str})

    assert len(datos) == 10
    assert datos["cvegeo"].is_unique
    assert datos["cvegeo"].str.len().eq(5).all()
    assert datos["anio_censo"].eq(2020).all()


def test_indicadores_numericos_validos():
    datos = pd.read_csv(vm.DESTINO, dtype={"cvegeo": str})

    for variable in vm.VARIABLES:
        valores = pd.to_numeric(datos[variable], errors="raise")

        assert valores.notna().all()
        assert valores.ge(0).all()


def test_claves_coinciden_con_mapa():
    datos = pd.read_csv(vm.DESTINO, dtype={"cvegeo": str})
    mapa = gpd.read_file(vm.MAPA)

    assert set(datos["cvegeo"]) == set(mapa["cvegeo"].astype(str))


def test_reproduccion_exacta_sin_sobrescribir(tmp_path, monkeypatch):
    destino_original = vm.DESTINO
    destino_temporal = tmp_path / "vivienda_municipal_censo2020.csv"

    monkeypatch.setattr(vm, "DESTINO", destino_temporal)

    vm.generar_vivienda_municipal()

    def sha256(ruta: Path) -> str:
        return hashlib.sha256(ruta.read_bytes()).hexdigest()

    assert destino_temporal.exists()
    assert sha256(destino_temporal) == sha256(destino_original)
