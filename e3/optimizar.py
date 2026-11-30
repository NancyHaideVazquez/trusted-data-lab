"""N01 E3: prueba pareada de sobrecarga de ProcessPoolExecutor (sin APIs).

Uso desde la raiz: python -m e3.optimizar
No modifica Bronce, no sustituye las pruebas de calidad del pipeline.
"""
from __future__ import annotations

import hashlib
import platform
import random
import sys
import tempfile
import threading
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import psutil

from src.experimento_anova_3_2_e2 import procesar_particion
from src.integracion import integrar_datos

ROOT = Path(__file__).resolve().parents[1]
REPORTES = ROOT / 'data' / 'reportes'
DOCS = ROOT / 'docs' / 'E3'
REPLICAS = 10
SEMILLA = 2027
ORDER_COLS = ['periodo', 'fuente', 'serie_id']


def canonico(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values(ORDER_COLS, kind='stable').reset_index(drop=True)


def huella(df: pd.DataFrame) -> str:
    return hashlib.sha256(canonico(df).to_csv(index=False, lineterminator='\n').encode()).hexdigest()


def datos_reales() -> pd.DataFrame:
    inegi = pd.read_csv(REPORTES / 'limpieza_preliminar_inegi.csv', dtype={'serie_id': str})
    banxico = pd.read_csv(REPORTES / 'reduccion_banxico.csv', dtype={'serie_id': str})
    return integrar_datos(inegi, banxico, incluir_trazabilidad=True).astype(str)


def rss_arbol_bytes() -> int:
    """RSS del principal y descendientes observables; muestreo, no pico exacto del SO."""
    raiz = psutil.Process()
    total = 0
    for proceso in [raiz, *raiz.children(recursive=True)]:
        try:
            total += proceso.memory_info().rss
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return total


def medir(datos: pd.DataFrame, configuracion: str, esperado: str) -> dict:
    estado = {'pico': 0}
    detener = threading.Event()

    def observar():
        while not detener.is_set():
            estado['pico'] = max(estado['pico'], rss_arbol_bytes())
            detener.wait(0.005)
        estado['pico'] = max(estado['pico'], rss_arbol_bytes())

    observador = threading.Thread(target=observar, daemon=True)
    errores = 0
    detalle = ''
    salida = ''
    filas = 0
    valida = False
    inicio = time.perf_counter_ns()
    observador.start()
    try:
        with tempfile.TemporaryDirectory() as temporal:
            # Cada ruta crea UNA particion CSV y la vuelve a leer con la MISMA funcion E2.
            ruta = Path(temporal) / 'parte_0.csv'
            tarea = (datos.copy(), ruta, 'CSV')
            if configuracion == 'antes_pool_1':
                with ProcessPoolExecutor(max_workers=1) as executor:
                    partes = list(executor.map(procesar_particion, [tarea]))
            elif configuracion == 'despues_directo':
                partes = [procesar_particion(tarea)]
            else:
                raise ValueError(f'Configuracion desconocida: {configuracion}')
            resultado = pd.concat(partes, ignore_index=True)
            resultado = canonico(resultado)
            pd.testing.assert_frame_equal(resultado, canonico(datos))
            salida = huella(resultado)
            filas = len(resultado)
            valida = salida == esperado
            if not valida:
                raise ValueError('Checksum de salida diferente de entrada')
    except Exception as exc:  # noqa: BLE001 - registrar fallos del benchmark
        errores = 1
        detalle = f'{type(exc).__name__}: {exc}'
    finally:
        tiempo_s = (time.perf_counter_ns() - inicio) / 1e9
        detener.set()
        observador.join(timeout=2)
    return {'tiempo_s': round(tiempo_s, 6), 'memoria_pico_mib': round(estado['pico'] / 1024**2, 3),
            'errores': errores, 'filas_salida': filas, 'checksum_salida': salida,
            'calidad_conforme': valida, 'detalle_error': detalle}


def redactar(resultados: pd.DataFrame, entrada: str):
    DOCS.mkdir(parents=True, exist_ok=True)
    validos = resultados[(resultados.errores == 0) & resultados.calidad_conforme]
    tabla = validos.groupby('configuracion').agg(
        corridas=('tiempo_s', 'size'), tiempo_promedio_s=('tiempo_s', 'mean'),
        memoria_pico_promedio_mib=('memoria_pico_mib', 'mean'),
        memoria_pico_max_mib=('memoria_pico_mib', 'max'),
    )
    if set(tabla.index) == {'antes_pool_1', 'despues_directo'}:
        antes, despues = tabla.loc['antes_pool_1'], tabla.loc['despues_directo']
        variacion = (antes.tiempo_promedio_s - despues.tiempo_promedio_s) / antes.tiempo_promedio_s * 100
        conclusion = (f'La variacion observada del tiempo promedio fue {variacion:.2f}% '
                      '(positivo = menor tiempo; negativo = empeoramiento). '
                      'Es una medicion local, no una garantia de mejora general.')
        resumen = (f'| Antes (pool de 1) | {antes.tiempo_promedio_s:.6f} | {antes.memoria_pico_promedio_mib:.3f} |\n'
                   f'| Despues (directo) | {despues.tiempo_promedio_s:.6f} | {despues.memoria_pico_promedio_mib:.3f} |\n')
    else:
        conclusion = 'No fue posible comparar ambas configuraciones: hay errores de ejecucion.'
        resumen = '| Sin comparacion completa | - | - |\n'
    totales_error = resultados.groupby('configuracion')['errores'].sum().to_dict()
    texto = f'''# Optimizacion medida del procesamiento CSV (E3)

## Alcance y antecedentes
Este experimento compara exclusivamente el tramo de escritura, lectura y reensamblado CSV del experimento E2 X05. **No demuestra por si solo una mejora del extractor externo ni del pipeline completo**. No realiza llamadas a APIs y no modifica Bronce. La integracion y la trazabilidad se realizan con funciones existentes de E1/E2.

- Fecha de generacion UTC: {datetime.now(UTC).isoformat()}
- Plataforma: {platform.platform()}; Python {sys.version.split()[0]}; pandas {pd.__version__}; psutil {psutil.__version__}
- Semilla: {SEMILLA}; replicas por configuracion: {REPLICAS}; orden aleatorizado dentro de cada par.
- Entrada: `data/reportes/limpieza_preliminar_inegi.csv` y `data/reportes/reduccion_banxico.csv`.
- Filas de entrada: {resultados.registros_entrada.iloc[0]}; SHA-256 del CSV canonico de entrada: `{entrada}`.

## Metodo
Antes: `ProcessPoolExecutor(max_workers=1)` de E2. Despues: llamada directa a `procesar_particion`, sin subproceso. Ambos usan exactamente la misma funcion de E2, escriben y releen CSV, conservan columnas, comparan todas las filas con `assert_frame_equal` y validan un checksum SHA-256.

Se ejecuta una corrida de calentamiento por configuracion, no incluida en la tabla. El tiempo se mide con `perf_counter_ns`; la memoria es un **maximo RSS muestreado** del proceso principal y descendientes observables, con muestreo de 5 ms: no es un pico exacto certificado del sistema operativo y puede depender de otros procesos existentes. No se desconecta Pandera ni se cambia la trazabilidad del pipeline real.

## Resultados medidos
| Configuracion | Tiempo promedio (s) | Pico RSS promedio muestreado (MiB) |
|---|---:|---:|
{resumen}
- Errores registrados por configuracion: `{totales_error}`.
- Corridas y verificaciones de salida: `data/reportes/e3_comparacion.csv`.
- {conclusion}

## Reproduccion
Desde la raiz del repositorio, con dependencias instaladas:

```powershell
python -m e3.optimizar
Import-Csv data/reportes/e3_comparacion.csv | Format-Table -AutoSize
```

## Limitaciones y siguiente decision
Para atribuir una optimizacion a la **obtencion de datos** exigida en E3, integrar la configuracion aprobada en el tramo equivalente del pipeline operativo y medir su ejecucion completa antes/despues, con los mismos datos y reglas de calidad. No afirmar mejora de produccion solo con este microbenchmark. Mantener la configuracion original si no hay ventaja reproducible o si falla la integridad.
'''
    (DOCS / 'optimizacion.md').write_text(texto, encoding='utf-8')


def main():
    REPORTES.mkdir(parents=True, exist_ok=True)
    datos = datos_reales()
    esperado = huella(datos)
    print(f'Entrada: {len(datos)} registros | checksum: {esperado}')
    print('Calentamiento (no se guarda)...')
    for conf in ('antes_pool_1', 'despues_directo'):
        w = medir(datos, conf, esperado)
        if w['errores']:
            raise RuntimeError(f'Fallo el calentamiento {conf}: {w["detalle_error"]}')
    rng = random.Random(SEMILLA)
    resultados = []
    for replica in range(1, REPLICAS + 1):
        orden = ['antes_pool_1', 'despues_directo']
        rng.shuffle(orden)
        for config in orden:
            m = medir(datos, config, esperado)
            fila = {'fecha_utc': datetime.now(UTC).isoformat(), 'replica': replica,
                    'configuracion': config, 'registros_entrada': len(datos),
                    'checksum_entrada': esperado, **m}
            resultados.append(fila)
            print(f'Replica {replica:02} | {config:16} | {m["tiempo_s"]:.3f}s | '
                  f'{m["memoria_pico_mib"]:.1f} MiB | errores={m["errores"]}')
    df = pd.DataFrame(resultados)
    df.to_csv(REPORTES / 'e3_comparacion.csv', index=False)
    redactar(df, esperado)
    print('Generados: data/reportes/e3_comparacion.csv y docs/E3/optimizacion.md')
    if df.errores.sum() or not df.calidad_conforme.all():
        raise SystemExit('Se registraron errores: revisar CSV antes de considerar la optimizacion')

if __name__ == '__main__':
    main()