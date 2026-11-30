"""Evidencias graficas de la retrospectiva PSP."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
REPORTES = RAIZ / "data/reportes"
FIGURAS = RAIZ / "docs/E3/figuras"

ETAPAS = ["E0", "E1", "E2", "E3"]

COLORES = {
    "david": "#2563eb",
    "nancy": "#9333ea",
}


def guardar(fig, nombre):
    fig.savefig(
        FIGURAS / nombre,
        dpi=200,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(fig)

    print("GENERADO:", nombre)


def graficar_tiempos(tiempos):
    fig, ax = plt.subplots(figsize=(12, 7))

    x = np.arange(len(ETAPAS))

    for persona, desplazamiento in [
        ("david", -0.19),
        ("nancy", 0.19),
    ]:
        datos = (
            tiempos.loc[tiempos["integrante"] == persona]
            .set_index("etapa")
            .reindex(ETAPAS)
        )

        valores = datos["minutos_efectivos_declarados"]

        barras = ax.bar(
            x + desplazamiento,
            valores,
            width=0.36,
            label=persona.capitalize(),
            color=COLORES[persona],
        )

        ax.bar_label(barras, fmt="%.0f", padding=4)

        if persona == "nancy":
            barras[0].set_hatch("//")

            ax.plot(
                x[0] + desplazamiento,
                datos.iloc[0]["limite_inferior_efectivo_min"],
                marker="_",
                markersize=25,
                markeredgewidth=3,
                color="black",
            )

    ax.set_xticks(x, ETAPAS)
    ax.set_ylabel("Minutos efectivos declarados")

    ax.set_title(
        "Evolución del esfuerzo registrado E0-E3",
        fontsize=16,
        fontweight="bold",
    )

    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    ax.set_ylim(
        0,
        tiempos["minutos_efectivos_declarados"].max() * 1.2,
    )

    fig.text(
        0.5,
        0.02,
        "Nancy E0: horarios superpuestos; marca negra = límite inferior. "
        "E3: corte parcial.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=[0, 0.06, 1, 1])

    guardar(fig, "psp_tiempos.png")


def graficar_defectos(revision):
    datos = (
        revision.groupby("etapa")[
            [
                "defectos_registrados",
                "corregidos_registrados",
            ]
        ]
        .sum()
        .reindex(ETAPAS)
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    x = np.arange(len(ETAPAS))

    a = ax.bar(
        x - 0.18,
        datos["defectos_registrados"],
        width=0.34,
        label="Registrados",
        color="#64748b",
    )

    b = ax.bar(
        x + 0.18,
        datos["corregidos_registrados"],
        width=0.34,
        label="Eliminación registrada",
        color="#16a34a",
    )

    ax.bar_label(a, padding=4)
    ax.bar_label(b, padding=4)

    ax.set_xticks(x, ETAPAS)
    ax.set_ylabel("Número de defectos")

    ax.set_title(
        "Evolución de defectos registrados",
        fontsize=16,
        fontweight="bold",
    )

    ax.set_ylim(
        0,
        datos["defectos_registrados"].max() * 1.25,
    )

    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    fig.tight_layout()

    guardar(fig, "psp_defectos.png")


def graficar_indicador(revision, columna, titulo, unidad, nombre):
    fig, ax = plt.subplots(figsize=(11, 6))

    x = np.arange(len(ETAPAS))

    for persona in ["david", "nancy"]:
        datos = (
            revision.loc[revision["integrante"] == persona]
            .set_index("etapa")
            .reindex(ETAPAS)
        )

        ax.plot(
            x,
            datos[columna],
            marker="o",
            linewidth=2.5,
            color=COLORES[persona],
            label=persona.capitalize(),
        )

    ax.set_xticks(x, ETAPAS)
    ax.set_ylabel(unidad)

    ax.set_title(
        titulo,
        fontsize=16,
        fontweight="bold",
    )

    ax.legend()
    ax.grid(alpha=0.2)
    ax.set_ylim(bottom=0)

    fig.text(
        0.5,
        0.02,
        "Los puntos ausentes corresponden a datos no disponibles.",
        ha="center",
        fontsize=9,
    )

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    guardar(fig, nombre)


def main():
    FIGURAS.mkdir(parents=True, exist_ok=True)

    tiempos = pd.read_csv(
        REPORTES / "e3_psp_tiempos.csv"
    )

    revision = pd.read_csv(
        REPORTES / "e3_psp_revision.csv"
    )

    graficar_tiempos(tiempos)
    graficar_defectos(revision)

    graficar_indicador(
        revision,
        "proporcion_revision_pct",
        "Proporción de defectos eliminados en revisión",
        "Porcentaje (%)",
        "psp_revision.png",
    )

    graficar_indicador(
        revision,
        "media_correccion_min",
        "Tiempo promedio de corrección registrado",
        "Minutos",
        "psp_correccion.png",
    )


if __name__ == "__main__":
    main()