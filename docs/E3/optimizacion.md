# Optimizacion medida del procesamiento CSV (E3)

## Alcance y antecedentes
Este experimento compara exclusivamente el tramo de escritura, lectura y reensamblado CSV del experimento E2 X05. **No demuestra por si solo una mejora del extractor externo ni del pipeline completo**. No realiza llamadas a APIs y no modifica Bronce. La integracion y la trazabilidad se realizan con funciones existentes de E1/E2.

- Fecha de generacion UTC: 2026-11-28T23:38:02.141657+00:00
- Plataforma: Windows-11-10.0.26200-SP0; Python 3.14.3; pandas 2.3.3; psutil 7.2.2
- Semilla: 2027; replicas por configuracion: 10; orden aleatorizado dentro de cada par.
- Entrada: `data/reportes/limpieza_preliminar_inegi.csv` y `data/reportes/reduccion_banxico.csv`.
- Filas de entrada: 564; SHA-256 del CSV canonico de entrada: `0d521727ffc75e8555c2ac2f3ce32334dee13a779b1bc977134661a9ea6140d5`.

## Metodo
Antes: `ProcessPoolExecutor(max_workers=1)` de E2. Despues: llamada directa a `procesar_particion`, sin subproceso. Ambos usan exactamente la misma funcion de E2, escriben y releen CSV, conservan columnas, comparan todas las filas con `assert_frame_equal` y validan un checksum SHA-256.

Se ejecuta una corrida de calentamiento por configuracion, no incluida en la tabla. El tiempo se mide con `perf_counter_ns`; la memoria es un **maximo RSS muestreado** del proceso principal y descendientes observables, con muestreo de 5 ms: no es un pico exacto certificado del sistema operativo y puede depender de otros procesos existentes. No se desconecta Pandera ni se cambia la trazabilidad del pipeline real.

## Resultados medidos
| Configuracion | Tiempo promedio (s) | Pico RSS promedio muestreado (MiB) |
|---|---:|---:|
| Antes (pool de 1) | 0.963327 | 175.449 |
| Despues (directo) | 0.091014 | 90.563 |

- Errores registrados por configuracion: `{'antes_pool_1': 0, 'despues_directo': 0}`.
- Corridas y verificaciones de salida: `data/reportes/e3_comparacion.csv`.
- La variacion observada del tiempo promedio fue 90.55% (positivo = menor tiempo; negativo = empeoramiento). Es una medicion local, no una garantia de mejora general.

## Reproduccion
Desde la raiz del repositorio, con dependencias instaladas:

```powershell
python -m e3.optimizar
Import-Csv data/reportes/e3_comparacion.csv | Format-Table -AutoSize
```

## Limitaciones y siguiente decision
Para atribuir una optimizacion a la **obtencion de datos** exigida en E3, integrar la configuracion aprobada en el tramo equivalente del pipeline operativo y medir su ejecucion completa antes/despues, con los mismos datos y reglas de calidad. No afirmar mejora de produccion solo con este microbenchmark. Mantener la configuracion original si no hay ventaja reproducible o si falla la integridad.

## Evidencia grafica N01

Las siguientes figuras se generaron a partir de `data/reportes/e3_comparacion.csv` (10 replicas por configuracion). Representan el tramo de procesamiento CSV de E2, **no el pipeline completo**.

![Tiempo promedio antes y despues](evidencias/e3_tiempo_antes_despues.png)

![Memoria RSS muestreada antes y despues](evidencias/e3_memoria_antes_despues.png)

Las salidas de ambas configuraciones conservaron la integridad de los 564 registros y se registraron cero errores. Los valores de memoria son maximos RSS muestreados, no picos exactos de sistema operativo.

## Optimización adicional del pipeline completo

### Objetivo

Después de evaluar el procesamiento CSV del experimento E2, se realizó una segunda optimización directamente sobre el pipeline Bronce → Plata → Oro.

Mediante el perfilador `cProfile` se identificó que la carga de dependencias de `scikit-learn` contribuía considerablemente al tiempo de inicio. Por ello, se sustituyó el cálculo de parámetros de escalamiento por una implementación basada en NumPy, conservando las reglas de transformación y validación.

### Metodología

Se compararon la implementación original y la optimizada en la misma computadora, utilizando los mismos archivos históricos de INEGI y Banxico.

Se realizaron cinco ejecuciones por configuración, midiendo el tiempo total del proceso y el máximo RSS muestreado de memoria, incluyendo los procesos descendientes observables.

### Resultados medidos

| Métrica | Antes | Después | Reducción |
|---|---:|---:|---:|
| Tiempo promedio | 3.847556 s | 2.133871 s | 44.54 % |
| Memoria máxima RSS muestreada (promedio) | 192.710 MiB | 123.163 MiB | 36.09 % |
| Ejecuciones fallidas | 0/5 | 0/5 | Sin cambios |
| Registros válidos | 564 | 564 | Sin cambios |

### Evidencia gráfica del pipeline completo

**Figura 3. Comparación del tiempo promedio de ejecución.**

![Tiempo promedio del pipeline](evidencias/n01_tiempo_promedio.png)

**Figura 4. Comparación de memoria máxima RSS muestreada.**

![Memoria del pipeline](evidencias/n01_memoria_promedio.png)

**Figura 5. Tiempo registrado en cada réplica.**

![Tiempo por réplica](evidencias/n01_corridas_tiempo.png)

**Figura 6. Memoria registrada en cada réplica.**

![Memoria por réplica](evidencias/n01_corridas_memoria.png)

### Verificación funcional e integridad

La suite automatizada completó satisfactoriamente **163 pruebas**.

El pipeline procesó 183 registros de INEGI y 381 registros mensuales de Banxico, para un total de 564 registros integrados. Los 564 registros fueron válidos y no se reportaron rechazos.

El archivo `data/oro/indicadores_mensuales.csv` conservó el mismo SHA-256 después de la primera ejecución optimizada:

`C579C324ED9B4507CE6755A3B9DA5F1625A83566D8531C36C5561CE64F865103`

Se requiere confirmar nuevamente este valor al finalizar las mediciones.

### Reproducción

```powershell
python -m e3.medir_pipeline --configuracion antes --replicas 5
python -m e3.medir_pipeline --configuracion despues --replicas 5
python -m e3.graficas_n01
```

**Nota:** para reproducir correctamente la comparación es necesario utilizar la implementación original de `src/transformaciones.py` durante las corridas «antes» y la implementación optimizada durante las corridas «después». El argumento `--configuracion` solo identifica los resultados; no cambia automáticamente la implementación.

### Limitaciones

Las configuraciones se evaluaron por bloques, sin aleatorización del orden. La primera corrida de cada bloque presentó un tiempo mayor que las siguientes.

La memoria corresponde al máximo RSS observado mediante muestreo de 5 ms, no al pico absoluto de memoria del sistema.

La mejora observada corresponde a esta computadora y a la versión de los datos utilizada. No se afirma una reducción de errores, puesto que ambas configuraciones terminaron sin fallos.

### Conclusión de N01

La optimización del pipeline completo redujo el tiempo promedio de ejecución un **44.54 %** y la memoria máxima RSS muestreada promedio un **36.09 %**, conservando los resultados procesados y sin registrar fallos de ejecución.

El experimento CSV de E2 y esta comparación del pipeline completo constituyen evidencias complementarias. Para evaluar el impacto operativo, se considera principalmente la segunda comparación, porque incluye la ejecución completa del pipeline.
## 3. Repetición con control por réplica

Se repitió la comparación en Linux el 2 de diciembre de 2026 (hora de
Colima), con cinco corridas por versión en bloques consecutivos y el mismo
Bronce. Las versiones comparadas fueron
[06586af, implementación anterior](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/06586afa1402963779410720c1ce7f752c725741)
y [53ecdd4, implementación optimizada](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/53ecdd4a1dbeaa25b76fc59cdad6132a8d751f72).
Son las dos revisiones que delimitan el cambio en `src/transformaciones.py`.
La repetición es independiente de las cifras originales de Windows.

| Métrica | Antes | Después |
|---|---:|---:|
| Tiempo promedio | 2.480436 s | 1.112465 s |
| Memoria RSS máxima muestreada, promedio | 177.033 MiB | 123.878 MiB |
| Ejecuciones fallidas | 0 de 5 | 0 de 5 |
| Filas válidas por réplica | 564 | 564 |
| Rechazos, campos obligatorios vacíos o claves repetidas por réplica | 0 | 0 |

El tiempo disminuyó 55.15 % y la memoria muestreada 30.03 % en este
entorno. El SHA-256 de Oro coincidió en las diez ejecuciones. El
[CSV por réplica](../../data/reportes/e3_pipeline_replicas.csv) guarda
el commit, la huella del conjunto Bronce, la huella de Oro y los
resultados de la puerta de calidad. Las réplicas fallidas conservan
código de salida y diagnóstico sin registrar como suya una salida previa.

Para repetir desde una copia con el script actualizado y las dependencias
del proyecto, instalar `psutil` y usar copias de trabajo separadas:

```bash
python -m pip install psutil
git worktree add --detach ../tdl-antes 06586afa1402963779410720c1ce7f752c725741
git worktree add --detach ../tdl-despues 53ecdd4a1dbeaa25b76fc59cdad6132a8d751f72
python -m e3.medir_pipeline --configuracion antes --repositorio ../tdl-antes --replicas 5 --salida e3_repeticion.csv
python -m e3.medir_pipeline --configuracion despues --repositorio ../tdl-despues --replicas 5 --salida e3_repeticion.csv
```

Usar un archivo de salida nuevo por experimento. Las copias de trabajo
se usan porque el pipeline regenera las salidas y añade filas a su bitácora.
