"""PCA municipal exploratorio de vivienda, INEGI ITER 2020."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import matplotlib
import numpy as np
import pandas as pd
from scipy.stats import chi2, norm
from sklearn.decomposition import PCA

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
BRONCE = RAIZ / "data/bronce/inegi_iter/2020/iter_06csv20.zip"
ORO = RAIZ / "data/oro"
REPORTES = RAIZ / "data/reportes"
FIGURAS = RAIZ / "docs/E3/figuras"
PORCENTAJES = {
    "agua_pct": "VPH_AGUADV",
    "drenaje_pct": "VPH_DRENAJ",
    "electricidad_pct": "VPH_C_ELEC",
    "lavadora_pct": "VPH_LAVAD",
    "internet_pct": "VPH_INTER",
}
VARIABLES = [*PORCENTAJES, "ocupantes_por_cuarto"]


def construir_matriz(ruta):
    with ZipFile(ruta) as archivo, archivo.open("ITER_06CSV20.csv") as csv:
        bruto = pd.read_csv(csv, dtype=str, encoding="utf-8-sig")
    m = bruto.loc[
        (bruto["ENTIDAD"] == "06")
        & (bruto["MUN"] != "000")
        & (bruto["LOC"] == "0000")
    ].sort_values("MUN").copy()
    if (
        m["MUN"].tolist() != [f"{i:03d}" for i in range(1, 11)]
        or not m["NOM_LOC"].eq("Total del Municipio").all()
    ):
        raise ValueError("Se esperaban los diez totales municipales únicos.")
    campos = ["VIVPARH_CV", *PORCENTAJES.values(), "PRO_OCUP_C"]
    num = m[campos].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(num.to_numpy()).all():
        raise ValueError("Existen datos faltantes o no finitos.")
    base = num["VIVPARH_CV"]
    if (base <= 0).any() or (num < 0).any().any():
        raise ValueError("Denominador no positivo o valores negativos.")
    conteos = num[["VIVPARH_CV", *PORCENTAJES.values()]]
    if not np.equal(conteos, np.floor(conteos)).all().all():
        raise ValueError("Los conteos deben ser enteros.")
    if num[list(PORCENTAJES.values())].gt(base, axis=0).any().any():
        raise ValueError("Un numerador excede su denominador.")
    matriz = pd.DataFrame({
        "cvegeo": m["ENTIDAD"] + m["MUN"],
        "municipio": m["NOM_MUN"],
        "viviendas_con_caracteristicas": base,
    })
    for nombre, campo in PORCENTAJES.items():
        matriz[nombre] = 100 * num[campo] / base
    matriz["ocupantes_por_cuarto"] = num["PRO_OCUP_C"]
    matriz["anio"] = 2020
    matriz["fuente"] = "INEGI Censo 2020 ITER"
    matriz["archivo_origen"] = ruta.relative_to(RAIZ).as_posix()
    matriz["sha256_origen"] = hashlib.sha256(ruta.read_bytes()).hexdigest()
    matriz = matriz.reset_index(drop=True)
    print(f"Fuente: {bruto.shape[0]} filas, {bruto.shape[1]} columnas")
    return matriz


def analizar(matriz):
    x = matriz[VARIABLES]
    desviacion = x.std(ddof=1)
    if (desviacion <= 0).any():
        raise ValueError("Existe una variable constante.")
    z = (x - x.mean()) / desviacion
    n, p = z.shape
    rango = int(np.linalg.matrix_rank(z.to_numpy()))
    if rango != p or n <= p:
        raise ValueError("Matriz insuficiente para invertir la covarianza.")
    modelo = PCA(svd_solver="full")
    scores = modelo.fit_transform(z)
    vectores = modelo.components_.T.copy()
    # Orientación reproducible: la carga de mayor magnitud es positiva.
    signos = np.sign(vectores[np.abs(vectores).argmax(axis=0), range(p)])
    vectores *= signos
    scores *= signos
    nombres = [f"PC{i + 1}" for i in range(p)]
    cargas = vectores * np.sqrt(modelo.explained_variance_)
    puntuaciones = matriz[["cvegeo", "municipio"]].copy()
    puntuaciones[nombres] = scores
    tabla_cargas = pd.DataFrame(cargas, columns=nombres)
    tabla_cargas.insert(0, "variable", VARIABLES)
    varianza = pd.DataFrame({
        "componente": nombres,
        "autovalor": modelo.explained_variance_,
        "varianza_explicada": modelo.explained_variance_ratio_,
        "varianza_explicada_pct": modelo.explained_variance_ratio_ * 100,
        "varianza_acumulada_pct": np.cumsum(modelo.explained_variance_ratio_) * 100,
    })
    # Mardia usa covarianza con divisor n, no n-1.
    a = z.to_numpy()
    a = a - a.mean(axis=0)
    s = a.T @ a / n
    productos = a @ np.linalg.solve(s, a.T)
    d2 = np.diag(productos)
    b1 = float(np.mean(productos ** 3))
    b2 = float(np.mean(d2 ** 2))
    gl = p * (p + 1) * (p + 2) // 6
    asimetria = n * b1 / 6
    curtosis = (b2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    diagnostico = {
        "n": n, "p": p, "rango": rango,
        "faltantes": int(x.isna().sum().sum()),
        "mardia_b1": b1, "mardia_b2": b2,
        "asimetria_chi2": asimetria, "asimetria_gl": gl,
        "asimetria_p_asintotico": float(chi2.sf(asimetria, gl)),
        "curtosis_z": float(curtosis),
        "curtosis_p_asintotico": float(2 * norm.sf(abs(curtosis))),
        "advertencia": "n=10: aproximaciones asintóticas poco fiables; PCA exploratorio.",
    }
    return z, puntuaciones, tabla_cargas, varianza, diagnostico, d2, vectores


def graficar(scores, cargas, varianza, d2):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(varianza["componente"], varianza["varianza_explicada_pct"])
    ax.plot(varianza["componente"], varianza["varianza_acumulada_pct"], "o-", label="Acumulada")
    ax.set(ylabel="Varianza explicada (%)", title="Sedimentación PCA — Colima 2020", ylim=(0, 105))
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURAS / "pca_scree.png", dpi=180)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(scores["PC1"], scores["PC2"])
    for row in scores.itertuples():
        ax.annotate(row.municipio, (row.PC1, row.PC2), xytext=(4, 4), textcoords="offset points", fontsize=8)
    escala = 0.8 * max(scores[["PC1", "PC2"]].abs().max())
    for row in cargas.itertuples():
        xx, yy = row.PC1 * escala, row.PC2 * escala
        ax.annotate("", xy=(xx, yy), xytext=(0, 0), arrowprops={"arrowstyle": "->", "color": "tab:orange"})
        ax.annotate(row.variable, (xx, yy), fontsize=8, color="tab:orange")
    ax.axhline(0, color="gray", linewidth=0.6)
    ax.axvline(0, color="gray", linewidth=0.6)
    ax.set(xlabel=f"PC1 ({varianza.iloc[0]['varianza_explicada_pct']:.2f} %)",
           ylabel=f"PC2 ({varianza.iloc[1]['varianza_explicada_pct']:.2f} %)",
           title="Biplot exploratorio: puntuaciones y cargas reescaladas")
    ax.margins(0.18)
    fig.tight_layout()
    fig.savefig(FIGURAS / "pca_biplot.png", dpi=180)
    plt.close(fig)
    n = len(d2)
    teoricos = chi2.ppf((np.arange(1, n + 1) - 0.5) / n, df=len(VARIABLES))
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(teoricos, np.sort(d2))
    limite = max(teoricos.max(), d2.max())
    ax.plot([0, limite], [0, limite], "--", color="gray")
    ax.set(xlabel="Cuantiles teóricos chi-cuadrada", ylabel="Distancia Mahalanobis al cuadrado",
           title="Q-Q multivariado (diagnóstico exploratorio)")
    fig.tight_layout()
    fig.savefig(FIGURAS / "mahalanobis_qq.png", dpi=180)
    plt.close(fig)


def main():
    for carpeta in (ORO, REPORTES, FIGURAS):
        carpeta.mkdir(parents=True, exist_ok=True)
    matriz = construir_matriz(BRONCE)
    z, scores, cargas, varianza, diagnostico, d2, vectores = analizar(matriz)
    matriz.to_csv(ORO / "vivienda_municipal_2020.csv", index=False)
    matriz.to_csv(REPORTES / "e3_matriz.csv", index=False)
    z.to_csv(REPORTES / "e3_estandarizada.csv", index=False)
    matriz[VARIABLES].corr().to_csv(REPORTES / "e3_correlaciones.csv", index_label="variable")
    matriz[VARIABLES].cov().to_csv(REPORTES / "e3_covarianzas.csv", index_label="variable")
    pd.DataFrame(vectores, index=VARIABLES, columns=varianza["componente"]).to_csv(
        REPORTES / "e3_autovectores.csv", index_label="variable"
    )
    pd.DataFrame({"cvegeo": matriz["cvegeo"], "municipio": matriz["municipio"], "distancia_d2": d2}).to_csv(
        REPORTES / "e3_mahalanobis.csv", index=False
    )
    for nombre, tabla in [("scores", scores), ("cargas", cargas), ("varianza", varianza)]:
        archivo = "e3_varianza_pca.csv" if nombre == "varianza" else f"e3_pca_{nombre}.csv"
        tabla.to_csv(ORO / archivo, index=False)
        tabla.to_csv(REPORTES / archivo, index=False)
    (REPORTES / "e3_normalidad.json").write_text(
        json.dumps(diagnostico, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    graficar(scores, cargas, varianza, d2)
    print("\nMATRIZ MUNICIPAL")
    print(matriz[["municipio", *VARIABLES]].round(3).to_string(index=False))
    print("\nVARIANZA PCA")
    print(varianza.round(6).to_string(index=False))
    print("\nCARGAS PC1 Y PC2 (correlaciones variable-componente)")
    print(cargas[["variable", "PC1", "PC2"]].round(4).to_string(index=False))
    print("\nSCORES PC1 Y PC2")
    print(scores[["cvegeo", "municipio", "PC1", "PC2"]].round(4).to_string(index=False))
    print("\nNORMALIDAD MULTIVARIADA")
    print(json.dumps(diagnostico, ensure_ascii=False, indent=2))
    print("\nArchivos PCA y figuras generados correctamente.")


if __name__ == "__main__":
    main()
