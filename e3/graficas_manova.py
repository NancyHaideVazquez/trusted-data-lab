"""Generacion de evidencias graficas del MANOVA exploratorio E3."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]

REPORTES = RAIZ / "data/reportes"
FIGURAS = RAIZ / "docs/E3/figuras"

ETIQUETAS = {
    "agua_pct": "Agua",
    "drenaje_pct": "Drenaje",
    "electricidad_pct": "Electricidad",
    "lavadora_pct": "Lavadora",
    "internet_pct": "Internet",
    "ocupantes_por_cuarto": "Ocupantes por cuarto",
}

VARIABLES = list(ETIQUETAS)


def guardar(figura, nombre):
    figura.savefig(
        FIGURAS / nombre,
        dpi=200,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(figura)

    print("GENERADO:", nombre)


def graficar_retencion():
    datos = pd.read_csv(
        REPORTES / "e3_manova_retencion.csv"
    ).sort_values("retencion_pct")

    fig, ax = plt.subplots(figsize=(12, 7))

    ax.barh(
        datos["municipio"],
        datos["validas"],
        label="Localidades válidas",
        color="#2563eb",
    )

    ax.barh(
        datos["municipio"],
        datos["excluidas"],
        left=datos["validas"],
        label="Localidades excluidas",
        color="#cbd5e1",
    )

    for i, (_, fila) in enumerate(datos.iterrows()):
        ax.text(
            fila["candidatas"] + 4,
            i,
            f'{fila["retencion_pct"]:.2f}%',
            va="center",
            fontsize=10,
        )

    ax.set_xlim(
        0,
        datos["candidatas"].max() * 1.25,
    )

    ax.set_title(
        "Retención de localidades por municipio",
        fontsize=16,
        fontweight="bold",
    )

    ax.set_xlabel("Número de localidades")
    ax.legend(loc="lower right")
    ax.grid(axis="x", alpha=0.2)

    fig.tight_layout()

    guardar(fig, "manova_retencion.png")


def graficar_eta2():
    datos = pd.read_csv(
        REPORTES / "e3_manova_anova.csv"
    ).sort_values("eta2")

    etiquetas = datos["variable"].map(ETIQUETAS)
    porcentajes = datos["eta2"] * 100

    fig, ax = plt.subplots(figsize=(11, 6))

    colores = [
        "#2563eb" if p < 0.05 else "#94a3b8"
        for p in datos["p_holm"]
    ]

    barras = ax.barh(
        etiquetas,
        porcentajes,
        color=colores,
    )

    ax.bar_label(
        barras,
        fmt="%.2f%%",
        padding=5,
    )

    ax.set_xlim(
        0,
        porcentajes.max() * 1.25,
    )

    ax.set_title(
        "Tamaño del efecto por indicador",
        fontsize=16,
        fontweight="bold",
    )

    ax.set_xlabel(
        "Variabilidad asociada al municipio (%)"
    )

    ax.grid(axis="x", alpha=0.2)

    fig.text(
        0.5,
        0.01,
        "Eta cuadrado descriptivo. Azul: p nominal de Holm < 0.05.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=[0, 0.04, 1, 1])

    guardar(fig, "manova_eta2.png")


def graficar_calor():
    datos = pd.read_csv(
        REPORTES / "e3_manova_medias.csv"
    ).set_index("municipio")

    valores = datos[VARIABLES]

    z = (
        (valores - valores.mean())
        / valores.std(ddof=1)
    )

    fig, ax = plt.subplots(figsize=(12, 8))

    limite = np.abs(z.to_numpy()).max()

    imagen = ax.imshow(
        z.to_numpy(),
        cmap="RdBu_r",
        aspect="auto",
        vmin=-limite,
        vmax=limite,
    )

    ax.set_xticks(
        range(len(VARIABLES)),
        list(ETIQUETAS.values()),
        rotation=30,
        ha="right",
    )

    ax.set_yticks(
        range(len(z)),
        z.index,
    )

    for i in range(len(z)):
        for j in range(len(VARIABLES)):
            valor = z.iloc[i, j]

            ax.text(
                j,
                i,
                f"{valor:.2f}",
                ha="center",
                va="center",
                fontsize=9,
                color=(
                    "white"
                    if abs(valor) > limite * 0.6
                    else "black"
                ),
            )

    fig.colorbar(
        imagen,
        ax=ax,
        label="Media municipal estandarizada (Z)",
    )

    ax.set_title(
        "Comparación multivariada de localidades",
        fontsize=16,
        fontweight="bold",
    )

    fig.tight_layout()

    guardar(fig, "manova_calor.png")


def graficar_boxplot():
    datos = pd.read_csv(
        REPORTES / "e3_manova_localidades.csv"
    )

    municipios = sorted(
        datos["municipio"].unique()
    )

    fig, ejes = plt.subplots(
        3,
        2,
        figsize=(17, 15),
    )

    for ax, variable in zip(
        ejes.ravel(),
        VARIABLES,
        strict=True,
    ):
        grupos = [
            datos.loc[
                datos["municipio"] == municipio,
                variable,
            ].to_numpy()
            for municipio in municipios
        ]

        ax.boxplot(
            grupos,
            tick_labels=municipios,
            patch_artist=True,
            boxprops={
                "facecolor": "#93c5fd",
                "edgecolor": "#2563eb",
            },
            medianprops={
                "color": "#1e3a8a",
                "linewidth": 2,
            },
        )

        ax.set_title(
            ETIQUETAS[variable],
            fontweight="bold",
        )

        ax.set_ylabel(
            "%" if variable.endswith("_pct")
            else "Personas por cuarto"
        )

        ax.tick_params(
            axis="x",
            labelrotation=45,
        )

        ax.grid(axis="y", alpha=0.2)

    fig.suptitle(
        "Distribución de indicadores de vivienda por municipio",
        fontsize=18,
        fontweight="bold",
    )

    fig.tight_layout(rect=[0, 0, 1, 0.97])

    guardar(fig, "manova_boxplot.png")


def graficar_supuestos():
    datos = pd.read_csv(
        REPORTES / "e3_manova_mardia.csv"
    )

    valores = -np.log10(
        datos[["p_asimetria", "p_curtosis"]]
        .clip(lower=np.finfo(float).tiny)
    )

    fig, ax = plt.subplots(figsize=(13, 7))

    posiciones = np.arange(len(datos))

    ax.bar(
        posiciones - 0.2,
        valores["p_asimetria"],
        width=0.4,
        label="Asimetría",
        color="#2563eb",
    )

    ax.bar(
        posiciones + 0.2,
        valores["p_curtosis"],
        width=0.4,
        label="Curtosis",
        color="#f59e0b",
    )

    ax.axhline(
        -np.log10(0.05),
        color="#dc2626",
        linestyle="--",
        label="Umbral nominal p = 0.05",
    )

    ax.set_xticks(
        posiciones,
        datos["municipio"],
        rotation=35,
        ha="right",
    )

    ax.set_ylabel("-log10(p)")

    ax.set_title(
        "Diagnóstico de normalidad multivariada de Mardia",
        fontsize=16,
        fontweight="bold",
    )

    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    fig.tight_layout()

    guardar(fig, "manova_supuestos.png")


def main():
    FIGURAS.mkdir(
        parents=True,
        exist_ok=True,
    )

    graficar_retencion()
    graficar_eta2()
    graficar_calor()
    graficar_boxplot()
    graficar_supuestos()

    print("\nCinco evidencias graficas generadas.")


if __name__ == "__main__":
    main()