# Relatoría E3 · Observatorio de Vivienda y Costos de Colima

**Equipo:** David Cuevas Farías y Nancy Haide Vázquez Ávalos

**Periodo:** 28–30 de noviembre de 2026 · **Grupo:** LCNT

## 1. Qué nos propusimos

Optimizar el pipeline, publicar un producto de datos trazable, analizar las diferencias territoriales de vivienda mediante PCA y MANOVA, mejorar el tablero, atender la auditoría cruzada y evaluar la calidad del proceso y los criterios del Sello TDL.

## 2. Qué hicimos

| Fecha | Responsable | Actividades | Tiempo efectivo |
|---|---|---|---:|
| 28/11 | Nancy | Optimización, Datasheet, publicación, pruebas, seguridad y reproducción limpia. | 3 h 15 min |
| 29/11 | Nancy | Auditoría, correcciones AC-01–AC-10, integración y PCA. | 8 h 19 min |
| 29/11 | David | PCA, MANOVA, tablero, pruebas, modelos de calidad y PSP. | 3 h 38 min |
| 30/11 | David | Validación integrada y cierre documental D04. | 1 h 55 min |

**Esfuerzo efectivo:** Nancy, 11 h 34 min y 15 min de descanso; David, 5 h 33 min estimados y 57 min de descanso. Los tiempos estimados son retrospectivos.

**Resultados principales:**

- Optimización del pipeline: reducción del tiempo promedio de 3.847556 a 2.133871 segundos (44.54 %) y de memoria RSS máxima muestreada promedio de 192.710 a 123.163 MiB (36.09 %), con cinco réplicas por configuración.
- Publicación de 564 registros y ocho columnas, sin faltantes ni duplicados en la versión evaluada.
- PCA municipal, MANOVA por localidades y mejoras de mapas, gráficas, filtros y trazabilidad del tablero.
- Evaluaciones internas de MoProSoft y CMMI, retrospectiva PSP, auditoría cruzada y validaciones automatizadas.

## 3. Qué decidimos y por qué

Sustituimos el escalamiento dependiente de scikit-learn por NumPy para reducir el costo de procesamiento, conservando la integridad de los resultados.

Utilizamos seis variables oficiales del Censo 2020. El PCA sobre diez municipios explicó 92.09 % de la varianza mediante los dos primeros componentes.

Para MANOVA conservamos 284 de 1,226 localidades candidatas (23.16 %), sin imputar valores reservados. La traza de Pillai fue 0.5072, con p nominal de 1.31 × 10⁻¹⁰. Los resultados son exploratorios debido al incumplimiento de supuestos y la posible dependencia espacial.

Distinguimos la instantánea publicada del Oro actualizado y evitamos interpretar indicadores nacionales o censales como precios municipales.

## 4. Qué salió mal y cómo lo corregimos

David registró los defectos 12–15: observaciones Ruff, tipos mixtos de `serie_id` y pérdida de precisión de valores p. Se corrigieron mediante ajustes de código, lectura como texto y `scipy.stats.f.sf`.

Nancy registró los defectos 24–35, relacionados con importación, estándares, trazabilidad, captura, cobertura, seguridad y documentación.

La auditoría recibida de E2 identificó cinco hallazgos mayores, cinco menores y cero críticos. Se documentaron las correcciones y los seguimientos pendientes.

La validación ordinaria obtuvo 269 pruebas aprobadas y Ruff sin errores. Con cobertura se obtuvo 65.03 %, con 267 pruebas aprobadas y dos timeouts que aprobaron posteriormente de forma aislada. No se confirmó su causa raíz.

El cierre se integró mediante el PR #23 y el CI #80 terminó satisfactoriamente. La etiqueta `e3` fue publicada sobre el commit `623c6f1`.

## 5. Qué aprendimos

**Ingeniería de Datos:** medir rendimiento sin sacrificar integridad, conservar el linaje y distinguir versiones publicadas de datos actualizados.

**Análisis Estadístico:** PCA sintetiza variabilidad y MANOVA contrasta respuestas conjuntas; los supuestos y exclusiones limitan las conclusiones.

**Calidad en los Sistemas de Información:** MoProSoft, CMMI y PSP permiten identificar brechas de proceso sin constituir certificaciones. La cobertura y seguridad no sustituyen la disponibilidad ni la reproducción independiente.

El Sello TDL permanece como solicitud pendiente: disponibilidad preliminar de 92.86 %, completitud de 100 % y cobertura de 65.03 %. Falta acreditar la reproducción independiente de E3 y los criterios pendientes.

## 6. Evidencias

- [Optimización](E3/optimizacion.md) y [Datasheet](E3/datasheet.md).
- [Análisis estadístico](E3/estadistica.md).
- [Calidad y PSP](E3/calidad_proceso.md).
- [Cierre de auditoría](E3/cierre_auditoria.md) y [Sello TDL](E3/sello_tdl.md).
- [Ficha de entrega](E3/ENTREGA.md).
- [Bitácora David](../calidad/tiempo-david.csv) y [bitácora Nancy](../calidad/tiempo-nancy.csv).
- [PR #23](https://github.com/NancyHaideVazquez/trusted-data-lab/pull/23) y [CI #80](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46502700508).
- [Etiqueta E3](https://github.com/NancyHaideVazquez/trusted-data-lab/tree/e3).

## Uso de IA generativa

ChatGPT se utilizó como apoyo en programación, diagnóstico, interpretación estadística y redacción. Los resultados y tiempos proceden de ejecuciones y registros del equipo.

Tablero publicado: https://observatorio-vivienda-colima.streamlit.app/

Quedan pendientes la reproducción independiente de E3 y el formulario oficial.

## 7. Consolidación — Sesiones 54 y 55

**Fecha:** 2 de diciembre de 2026.

Se complementó la documentación técnica del proyecto para preparar la demostración y consolidar las evidencias de E3.

Actividades realizadas:

- Ampliación de la fundamentación técnica de las fuentes.
- Documentación de limitaciones, ética y tratamiento de PII.
- Elaboración del plan de contingencia para el Demo Day.
- Revisión de las métricas de optimización existentes.
- Seguimiento documental de las observaciones de la auditoría anterior.
- Verificación de la captura automática #72, finalizada exitosamente.

### Evidencias adicionales

- [Ficha técnica actualizada](E3/datasheet.md).
- [Plan de contingencia](E3/plan_contingencia.md).
- [Seguimiento de pre-auditoría](E3/preauditoria_sesiones_54_55.md).
- [Captura automática del 2 de diciembre](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46863426317).

Se conservan los resultados originales de E3 y su etiqueta de entrega. La revisión externa recibida y la prueba de contingencia se documentan en sus apartados de seguimiento.

### Commits y verificación de la preauditoría express

- [Publicación del dataset, ficha y licencia](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/8146c1f5426f64457ff15a036a73b549120a5cab).
- [Optimización y mediciones originales](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/53ecdd4a1dbeaa25b76fc59cdad6132a8d751f72).
- [Cierre de E3](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/623c6f1).
- [Consolidación documental de las sesiones 54 y 55](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/1a759a2e6f28a754fffe1aa3532cda7579f41beb).
- [Publicación automática tras la captura #72](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/e6b71378663f15d852fcc9712609099d89d2110e).

Antojo Colima remitió la preauditoría express del 2 de diciembre sobre el corte
`e6b7137`. Sus observaciones y las acciones posteriores se registran en
[el seguimiento de la preauditoría](E3/preauditoria_sesiones_54_55.md).
