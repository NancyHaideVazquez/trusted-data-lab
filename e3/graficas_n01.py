from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CSV = BASE / "data" / "reportes" / "e3_memoria_pipeline.csv"
SALIDA = BASE / "docs" / "E3" / "evidencias"

SALIDA.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV)

# Asegurar tipos
df["tiempo_s"] = pd.to_numeric(df["tiempo_s"], errors="coerce")
df["memoria_pico_mib"] = pd.to_numeric(df["memoria_pico_mib"], errors="coerce")
df["replica"] = pd.to_numeric(df["replica"], errors="coerce")

# Resumen
resumen = (
    df.groupby("configuracion", as_index=False)
      .agg(
          tiempo_promedio=("tiempo_s", "mean"),
          memoria_promedio=("memoria_pico_mib", "mean"),
          errores=("errores", "sum")
      )
)

# Etiquetas más entendibles
mapa = {
    "antes": "Antes",
    "despues": "Después"
}
resumen["configuracion"] = resumen["configuracion"].map(mapa)
df["configuracion"] = df["configuracion"].map(mapa)

# 1. Gráfica de tiempo promedio
plt.figure(figsize=(8, 5))
plt.bar(resumen["configuracion"], resumen["tiempo_promedio"])
plt.title("Tiempo promedio del pipeline")
plt.xlabel("Configuración")
plt.ylabel("Segundos")
for i, valor in enumerate(resumen["tiempo_promedio"]):
    plt.text(i, valor, f"{valor:.3f}", ha="center", va="bottom")
plt.tight_layout()
plt.savefig(SALIDA / "n01_tiempo_promedio.png", dpi=200)
plt.close()

# 2. Gráfica de memoria promedio
plt.figure(figsize=(8, 5))
plt.bar(resumen["configuracion"], resumen["memoria_promedio"])
plt.title("Memoria promedio del pipeline")
plt.xlabel("Configuración")
plt.ylabel("MiB")
for i, valor in enumerate(resumen["memoria_promedio"]):
    plt.text(i, valor, f"{valor:.3f}", ha="center", va="bottom")
plt.tight_layout()
plt.savefig(SALIDA / "n01_memoria_promedio.png", dpi=200)
plt.close()

# 3. Corridas individuales de tiempo
plt.figure(figsize=(9, 5))
for config in ["Antes", "Después"]:
    sub = df[df["configuracion"] == config]
    plt.plot(sub["replica"], sub["tiempo_s"], marker="o", label=config)
plt.title("Tiempo por réplica")
plt.xlabel("Réplica")
plt.ylabel("Segundos")
plt.xticks(sorted(df["replica"].dropna().astype(int).unique()))
plt.legend()
plt.tight_layout()
plt.savefig(SALIDA / "n01_corridas_tiempo.png", dpi=200)
plt.close()

# 4. Corridas individuales de memoria
plt.figure(figsize=(9, 5))
for config in ["Antes", "Después"]:
    sub = df[df["configuracion"] == config]
    plt.plot(sub["replica"], sub["memoria_pico_mib"], marker="o", label=config)
plt.title("Memoria por réplica")
plt.xlabel("Réplica")
plt.ylabel("MiB")
plt.xticks(sorted(df["replica"].dropna().astype(int).unique()))
plt.legend()
plt.tight_layout()
plt.savefig(SALIDA / "n01_corridas_memoria.png", dpi=200)
plt.close()

print("Gráficas generadas en:")
print(SALIDA)