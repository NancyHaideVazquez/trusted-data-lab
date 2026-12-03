# Plan de contingencia — Demo Day

**Proyecto:** Observatorio de Vivienda y Costos de Colima.

**Equipo:** David Cuevas Farías y Nancy Haide Vázquez Ávalos.

**Fecha:** 2 de diciembre de 2026.

## 1. Objetivo

Garantizar la continuidad de la demostración ante fallos de conexión, indisponibilidad de APIs o límites de solicitudes.

## 2. Escenarios y soluciones

| Incidente | Solución |
|---|---|
| API INEGI no disponible | Utilizar las capturas históricas de Bronce. |
| API Banxico no disponible | Utilizar los registros históricos almacenados. |
| Límite de solicitudes | Suspender temporalmente las consultas externas. |
| Fallo de conexión a Internet | Ejecutar el procesamiento y tablero localmente. |
| Fallo del pipeline | Utilizar la última versión validada del dataset E3. |

## 3. Procedimiento de recuperación

1. Conservar las capturas originales de la capa Bronce.
2. Ejecutar el pipeline localmente:

   `python -m pipeline.ejecutar_pipeline`

3. Comprobar los resultados de la puerta de calidad.
4. Iniciar el tablero local:

   `python -m streamlit run tablero/app.py`

5. Informar al jurado la fecha de actualización de los datos.

## 4. Evidencias

- [Captura automática #72 — 2 de diciembre de 2026](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46863426317).
- [Pruebas de calidad CI #80](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46502700508).
- Dataset publicado: `data/publicacion/observatorio_e3.csv`.

## 5. Integridad y ética

No se fabricarán observaciones ni se sustituirán datos faltantes por valores ficticios. Se conservará la trazabilidad y se informará sobre cualquier limitación durante la demostración.

El procedimiento de contingencia deberá comprobarse localmente antes del Demo Day.