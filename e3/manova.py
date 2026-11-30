"""Analisis exploratorio MANOVA de localidades de Colima."""

from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import chi2, f, f_oneway, levene, norm
from statsmodels.multivariate.manova import MANOVA
from statsmodels.stats.multitest import multipletests

RAIZ = Path(__file__).resolve().parents[1]

RUTA_CENSO = (
    RAIZ / "data/bronce/inegi_iter/2020/iter_06csv20.zip"
)

RUTA_REPORTES = RAIZ / "data/reportes"

CAMPOS = {
    "agua_pct": "VPH_AGUADV",
    "drenaje_pct": "VPH_DRENAJ",
    "electricidad_pct": "VPH_C_ELEC",
    "lavadora_pct": "VPH_LAVAD",
    "internet_pct": "VPH_INTER",
}

VARIABLES = [
    *CAMPOS.keys(),
    "ocupantes_por_cuarto",
]


def construir_localidades(ruta):
    with ZipFile(ruta) as zip_file, zip_file.open("ITER_06CSV20.csv") as archivo:
        datos = pd.read_csv(
            archivo,
            dtype=str,
            encoding="utf-8-sig",
            low_memory=False,
        )

    localidades = datos.loc[
        (datos["ENTIDAD"] == "06")
        & (datos["MUN"] != "000")
        & (~datos["LOC"].isin(["0000", "9998", "9999"]))
    ].copy()

    columnas = [
        "VIVPARH_CV",
        "PRO_OCUP_C",
        "POBTOT",
        *CAMPOS.values(),
    ]

    for columna in columnas:
        localidades[columna] = pd.to_numeric(
            localidades[columna],
            errors="coerce",
        )

    denominador = localidades["VIVPARH_CV"]

    for variable, campo in CAMPOS.items():
        localidades[variable] = (
            localidades[campo]
            / denominador.where(denominador > 0)
            * 100
        )

    localidades["ocupantes_por_cuarto"] = (
        localidades["PRO_OCUP_C"]
    )

    localidades["municipio"] = localidades["NOM_MUN"]

    localidades["cvegeo_localidad"] = (
        localidades["ENTIDAD"]
        + localidades["MUN"]
        + localidades["LOC"]
    )

    if localidades["cvegeo_localidad"].duplicated().any():
        raise ValueError("Claves de localidad duplicadas")

    completas = (
        localidades[VARIABLES].notna().all(axis=1)
        & np.isfinite(localidades[VARIABLES]).all(axis=1)
    )

    rangos = (
        localidades[list(CAMPOS)].ge(0).all(axis=1)
        & localidades[list(CAMPOS)].le(100).all(axis=1)
        & localidades["ocupantes_por_cuarto"].gt(0)
        & denominador.gt(0)
    )

    validas = localidades.loc[completas & rangos].copy()

    resumen = (
        localidades.groupby("municipio")
        .size()
        .rename("candidatas")
        .to_frame()
    )

    resumen["validas"] = validas.groupby("municipio").size()

    resumen["validas"] = (
        resumen["validas"].fillna(0).astype(int)
    )

    resumen["excluidas"] = (
        resumen["candidatas"] - resumen["validas"]
    )

    resumen["retencion_pct"] = (
        resumen["validas"] / resumen["candidatas"] * 100
    )

    columnas_salida = [
        "cvegeo_localidad",
        "municipio",
        "NOM_LOC",
        "POBTOT",
        "VIVPARH_CV",
        *VARIABLES,
    ]

    return validas[columnas_salida], resumen.reset_index()


def calcular_mardia(matriz):
    n, p = matriz.shape

    centrada = matriz - matriz.mean(axis=0)

    covarianza = centrada.T @ centrada / n

    distancias = centrada @ np.linalg.solve(
        covarianza,
        centrada.T,
    )

    b1 = np.mean(distancias ** 3)
    b2 = np.mean(np.diag(distancias) ** 2)

    gl = p * (p + 1) * (p + 2) / 6

    z = (
        (b2 - p * (p + 2))
        / np.sqrt(8 * p * (p + 2) / n)
    )

    return {
        "n": n,
        "asimetria": b1,
        "p_asimetria": chi2.sf(n * b1 / 6, gl),
        "curtosis": b2,
        "p_curtosis": 2 * norm.sf(abs(z)),
    }


def diagnosticar_supuestos(datos):
    resultados = []
    covarianzas = []
    tamanos = []

    p = len(VARIABLES)

    for municipio, grupo in datos.groupby("municipio"):
        matriz = grupo[VARIABLES].to_numpy(dtype=float)

        centrada = matriz - matriz.mean(axis=0)

        rango = np.linalg.matrix_rank(centrada)

        if len(grupo) <= p or rango != p:
            raise ValueError(
                f"Covarianza no estimable: {municipio}"
            )

        resultado = calcular_mardia(matriz)

        resultado["municipio"] = municipio
        resultado["rango"] = rango

        resultados.append(resultado)

        covarianzas.append(
            np.cov(matriz, rowvar=False, ddof=1)
        )

        tamanos.append(len(grupo))

    total = sum(tamanos)
    g = len(tamanos)

    if g < 2:
        raise ValueError("Se requieren al menos dos grupos")

    pooled = sum(
        (n - 1) * cov
        for n, cov in zip(tamanos, covarianzas, strict=True)
    ) / (total - g)

    signo_pool, logdet_pool = np.linalg.slogdet(pooled)

    determinantes = [
        np.linalg.slogdet(cov)
        for cov in covarianzas
    ]

    if signo_pool <= 0 or any(
        signo <= 0 for signo, _ in determinantes
    ):
        raise ValueError("Covarianzas singulares")

    box_m = (
        (total - g) * logdet_pool
        - sum(
            (n - 1) * logdet
            for n, (_, logdet) in zip(
                tamanos,
                determinantes,
                strict=True,
            )
        )
    )

    correccion = (
        (
            sum(1 / (n - 1) for n in tamanos)
            - 1 / (total - g)
        )
        * (2 * p ** 2 + 3 * p - 1)
        / (6 * (p + 1) * (g - 1))
    )

    estadistico = box_m * (1 - correccion)

    gl = (g - 1) * p * (p + 1) / 2

    box = pd.DataFrame([{
        "box_m": box_m,
        "chi2": estadistico,
        "gl": gl,
        "p": chi2.sf(estadistico, gl),
        "rango_residual": np.linalg.matrix_rank(pooled),
        "condicion_numerica": np.linalg.cond(pooled),
        "gl_residuales": total - g,
    }])

    return pd.DataFrame(resultados), box


def calcular_manova(datos):
    formula = " + ".join(VARIABLES) + " ~ C(municipio)"

    modelo = MANOVA.from_formula(formula, data=datos)

    resultado = modelo.mv_test()

    tabla = resultado.results["C(municipio)"]["stat"].copy()

    tabla = tabla.astype(float)

    tabla["Pr > F"] = f.sf(
        tabla["F Value"],
        tabla["Num DF"],
        tabla["Den DF"],
    )

    tabla.index.name = "estadistico"

    tabla["interpretacion"] = "exploratoria"

    return tabla.reset_index()


def calcular_anova(datos):
    resultados = []

    for variable in VARIABLES:

        grupos = [
            grupo[variable].to_numpy(dtype=float)
            for _, grupo in datos.groupby("municipio")
        ]

        estadistico, valor_p = f_oneway(*grupos)

        estadistico_levene, p_levene = levene(
            *grupos,
            center="median",
        )

        media = datos[variable].mean()

        ss_entre = sum(
            len(grupo) * (grupo.mean() - media) ** 2
            for grupo in grupos
        )

        ss_total = (
            (datos[variable] - media) ** 2
        ).sum()

        resultados.append({
            "variable": variable,
            "F": estadistico,
            "p_original": valor_p,
            "levene": estadistico_levene,
            "p_levene": p_levene,
            "eta2": ss_entre / ss_total if ss_total > 0 else np.nan,
        })

    tabla = pd.DataFrame(resultados)

    tabla["p_holm"] = multipletests(
        tabla["p_original"],
        alpha=0.05,
        method="holm",
    )[1]

    tabla["interpretacion"] = "exploratoria"

    return tabla


def main():
    datos, resumen = construir_localidades(RUTA_CENSO)

    mardia, box = diagnosticar_supuestos(datos)

    manova = calcular_manova(datos)
    anova = calcular_anova(datos)

    medias = (
        datos.groupby("municipio")[VARIABLES]
        .mean()
        .reset_index()
    )

    reportes = {
        "e3_manova_localidades.csv": datos,
        "e3_manova_retencion.csv": resumen,
        "e3_manova_mardia.csv": mardia,
        "e3_manova_box_m.csv": box,
        "e3_manova_resultados.csv": manova,
        "e3_manova_anova.csv": anova,
        "e3_manova_medias.csv": medias,
    }

    RUTA_REPORTES.mkdir(parents=True, exist_ok=True)

    for nombre, tabla in reportes.items():
        tabla.to_csv(
            RUTA_REPORTES / nombre,
            index=False,
            encoding="utf-8",
        )

        print("GENERADO:", nombre)

    print("\nOBSERVACIONES:", len(datos))
    print("GRUPOS:", datos["municipio"].nunique())
    print("VARIABLES:", len(VARIABLES))

    print("\nMANOVA:")
    print(manova.to_string(index=False))

    print("\nANOVA:")
    print(anova.to_string(index=False))

    print("\nBOX M:")
    print(box.to_string(index=False))

    print("\nRESULTADOS EXPLORATORIOS.")
    print("Independencia espacial no demostrada.")
    print("No generalizar a todas las localidades.")


if __name__ == "__main__":
    main()