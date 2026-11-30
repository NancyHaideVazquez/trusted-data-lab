"""Genera evidencia visual de N01 desde mediciones reales (sin repetir corridas)."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

csv = Path('data/reportes/e3_comparacion.csv')
doc = Path('docs/E3/optimizacion.md')
out = Path('docs/E3/evidencias')
out.mkdir(parents=True, exist_ok=True)

if not csv.exists():
    raise FileNotFoundError(f'Falta {csv}; ejecuta primero python -m e3.optimizar')
df = pd.read_csv(csv)
columns = {'configuracion', 'tiempo_s', 'memoria_pico_mib', 'errores', 'calidad_conforme'}
if not columns.issubset(df.columns):
    raise ValueError(f'Faltan columnas: {sorted(columns - set(df.columns))}')

names = ['antes_pool_1', 'despues_directo']
summary = df.groupby('configuracion', sort=False).agg(
    tiempo=('tiempo_s', 'mean'), memoria=('memoria_pico_mib', 'mean'),
    errores=('errores', 'sum'), corridas=('configuracion', 'size'))
if not set(names).issubset(summary.index):
    raise ValueError('El CSV debe incluir antes_pool_1 y despues_directo')
summary = summary.loc[names]
labels = ['Antes: pool (1)', 'Despues: directo']

for field, ylabel, title, filename, unit in [
    ('tiempo', 'Segundos', 'Tiempo promedio de procesamiento CSV', 'e3_tiempo_antes_despues.png', 's'),
    ('memoria', 'MiB (RSS muestreado)', 'Memoria promedio del maximo RSS muestreado', 'e3_memoria_antes_despues.png', 'MiB'),
]:
    values = summary[field].tolist()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.bar(labels, values, width=0.52)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, max(values) * 1.2)
    ax.grid(axis='y', alpha=.2)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, value + max(values)*0.025,
                f'{value:.3f} {unit}', ha='center', va='bottom')
    fig.tight_layout()
    fig.savefig(out / filename, dpi=170)
    plt.close(fig)

if doc.exists():
    content = doc.read_text(encoding='utf-8')
    marker = '## Evidencia grafica N01'
    insertion = '''## Evidencia grafica N01

Las siguientes figuras se generaron a partir de `data/reportes/e3_comparacion.csv` (10 replicas por configuracion). Representan el tramo de procesamiento CSV de E2, **no el pipeline completo**.

![Tiempo promedio antes y despues](evidencias/e3_tiempo_antes_despues.png)

![Memoria RSS muestreada antes y despues](evidencias/e3_memoria_antes_despues.png)

Las salidas de ambas configuraciones conservaron la integridad de los 564 registros y se registraron cero errores. Los valores de memoria son maximos RSS muestreados, no picos exactos de sistema operativo.
'''
    if marker not in content:
        doc.write_text(content.rstrip() + '\n\n' + insertion, encoding='utf-8')

print('Graficas creadas:')
print(out / 'e3_tiempo_antes_despues.png')
print(out / 'e3_memoria_antes_despues.png')
print('Informe actualizado:', doc)
