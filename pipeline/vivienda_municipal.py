"""Genera indicadores municipales de vivienda del Censo 2020 de INEGI."""

import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import geopandas as gpd
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ORIGEN = RAIZ / "data/bronce/inegi/censo2020/iter_06_cpv2020_csv.zip"
MAPA = RAIZ / "data/plata/municipios_colima_2026.gpkg"
DESTINO = RAIZ / "data/plata/vivienda_municipal_censo2020.csv"

VARIABLES = [
    "VIVPAR_HAB",
    "TVIVHAB",
    "VPH_C_ELEC",
    "VPH_AGUADV",
    "VPH_DRENAJ",
]


def generar_vivienda_municipal():
    """Extrae y valida los totales municipales del Censo 2020."""

    with ZipFile(ORIGEN) as archivo:
        nombre = next(
            n for n in archivo.namelist()
            if "conjunto_de_datos/" in n and n.endswith(".csv")
        )

        datos = pd.read_csv(
            io.BytesIO(archivo.read(nombre)),
            dtype={"ENTIDAD": str, "MUN": str, "LOC": str},
            encoding="utf-8-sig",
            low_memory=False,
        )

    municipios = datos.loc[
        (datos["ENTIDAD"] == "06")
        & (datos["MUN"] != "000")
        & (datos["LOC"] == "0000")
    ].copy()

    municipios["cvegeo"] = municipios["ENTIDAD"] + municipios["MUN"]

    for columna in VARIABLES:
        municipios[columna] = pd.to_numeric(
            municipios[columna],
            errors="raise",
        ).astype("int64")

    resultado = municipios[
        ["cvegeo", "NOM_MUN"] + VARIABLES
    ].rename(columns={"NOM_MUN": "municipio"})

    resultado = resultado.sort_values("cvegeo").reset_index(drop=True)

    mapa = gpd.read_file(MAPA)

    if len(resultado) != 10:
        raise ValueError("Se esperaban exactamente 10 municipios.")

    if not resultado["cvegeo"].is_unique:
        raise ValueError("Se encontraron claves municipales duplicadas.")

    if set(resultado["cvegeo"]) != set(mapa["cvegeo"].astype(str)):
        raise ValueError("Las claves municipales no coinciden con el mapa.")

    if resultado[VARIABLES].isna().any().any():
        raise ValueError("Existen indicadores municipales sin datos.")

    if not resultado[VARIABLES].ge(0).all().all():
        raise ValueError("Existen valores municipales negativos.")

    resultado["anio_censo"] = 2020
    resultado["archivo_origen"] = ORIGEN.relative_to(RAIZ).as_posix()
    resultado["sha256_origen"] = hashlib.sha256(
        ORIGEN.read_bytes()
    ).hexdigest()

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    resultado.to_csv(DESTINO, index=False, encoding="utf-8")

    print("CSV municipal generado:", DESTINO)
    print("Municipios:", len(resultado))
    print("Indicadores:", len(VARIABLES))


if __name__ == "__main__":
    generar_vivienda_municipal()