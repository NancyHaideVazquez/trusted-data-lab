# Relatoría E3 · Observatorio de Vivienda y Costos de Colima

**Equipo:** David Cuevas Farías y Nancy Haide Vázquez Ávalos · **Periodo registrado:** 28–30 de noviembre de 2026 · **Grupo:** LCNT

## 1. Qué nos propusimos

Optimizar y publicar un producto de datos trazable, analizar las diferencias territoriales de vivienda con PCA y MANOVA, mejorar el tablero, atender la auditoría cruzada y evaluar la calidad del proceso y los criterios del Sello TDL.

El objetivo territorial fue complementar las series económicas nacionales de INEGI y Banxico con información censal municipal y por localidad, sin confundir las características de las viviendas con sus precios. También buscamos consolidar las aportaciones de ambos integrantes en una versión reproducible del repositorio.

## 2. Qué hicimos (cronología, responsables y horas)

| Fecha | Responsable | Actividades | Tiempo efectivo |
|---|---|---|---:|
| 28/11 | Nancy | Optimización, publicación, Datasheet, tablero, pruebas, seguridad y reproducción limpia. | 3 h 20 min |
| 29/11 | Nancy | Auditoría, correcciones AC-01–AC-10, validación, integración y PCA. | 8 h 19 min |
| 29/11 | David | Preparación, PCA, mejoras del tablero, MANOVA, pruebas, modelos de calidad y PSP. | 3 h 38 min (estimado) |
| 30/11 | David | Validación integrada y cierre documental D04. | 1 h 55 min (estimado) |

**Subtotal registrado:** Nancy 11 h 34 min efectivos y 15 min de interrupciones; David 5 h 33 min efectivos estimados y 57 min de interrupciones. Se incluyen los tiempos D04 declarados y no se contabiliza automáticamente la espera desatendida de pruebas como trabajo efectivo. Fuentes: [PSP Nancy](../calidad/tiempo-nancy.csv) y [PSP David](../calidad/tiempo-david.csv).

### Resultados de las actividades

- **Ingeniería de Datos:** Nancy comparó el procesamiento CSV con y sin subproceso (0.963327 frente a 0.091014 s, diez réplicas por configuración). Posteriormente midió el pipeline completo, con cinco réplicas por configuración: 3.847556 frente a 2.133871 s y 192.710 frente a 123.163 MiB de RSS máximo muestreado promedio. Se documentó el dataset publicado de 564 registros y ocho columnas, sin faltantes ni duplicados en la versión evaluada.
- **Análisis Estadístico:** David construyó la matriz censal, realizó el diagnóstico de normalidad, estandarización y PCA, y desarrolló el MANOVA por localidades. Se incorporaron gráficas de sedimentación, biplot, tamaños de efecto y distribución de variables. Nancy integró la evaluación del PCA y del sello al tablero.
- **Visualización:** se mejoraron el mapa municipal, los indicadores económicos, las gráficas de calidad, la distribución de fuentes y la trazabilidad mediante un diagrama Sankey. Se distinguieron las superficies territoriales de los indicadores censales y económicos.
- **Calidad:** se documentaron evaluaciones internas de MoProSoft y CMMI, retrospectiva PSP, auditoría cruzada, revisión de secretos, pruebas automatizadas y cobertura. La integración de los trabajos quedó reflejada en los PR #21 y #22.

## 3. Qué decidimos y por qué

- Sustituir el escalamiento dependiente de scikit-learn por NumPy y medir antes/después: el pipeline local redujo 44.54 % el tiempo y 36.09 % el RSS máximo muestreado promedio, con 564 registros válidos y cero fallos en las corridas comparadas. Conservamos la validación y trazabilidad.
- Usar seis variables oficiales del Censo 2020: diez totales municipales para PCA y 284 localidades completas para MANOVA. Descartamos MANOVA sobre una fila por municipio y la imputación de valores censales reservados. PC1 y PC2 explicaron 92.09 % de la varianza; los contrastes MANOVA se interpretan como exploratorios por incumplimiento de supuestos y retención desigual.
- Mantener la publicación fechada y distinguirla del Oro actualizado; no equiparar indicadores nacionales con precios municipales ni certificar el Sello TDL sin evidencia suficiente.

### Fundamento estadístico y técnico

Las seis variables censales representan disponibilidad de agua, drenaje, electricidad, lavadora, internet y promedio de ocupantes por cuarto. En PCA se utilizaron diez municipios y variables estandarizadas: PC1 explicó 70.94 % y PC2 21.14 %. Los componentes resumen diferencias de equipamiento, servicios y ocupación; no constituyen una clasificación oficial de pobreza ni una medición de precios.

Para MANOVA se conservaron 284 de 1,226 localidades candidatas (23.16 %), sin imputar los valores reservados. La traza de Pillai fue 0.5072 (p nominal aproximado de 1.31 × 10⁻¹⁰). La heterogeneidad de covarianzas, las desviaciones de normalidad y la posible dependencia espacial impiden tratar el resultado como confirmatorio. Las comparaciones univariadas con ajuste Holm señalaron diferencias exploratorias en lavadora, internet y ocupantes por cuarto.

En la optimización se distinguió el microbenchmark CSV del pipeline completo: las mediciones son locales, la memoria es muestreada y el orden por bloques del segundo experimento limita la interpretación causal. La copia publicada del 28 de noviembre conserva el SHA-256 del Datasheet, mientras que Oro actualizado tiene un hash diferente. Se mantienen identificadas ambas versiones.

## 4. Qué salió mal y cómo lo corregimos

En los registros de David, los defectos 12 y 15 corresponden a Ruff; el 13 a tipos mixtos de `serie_id`, corregidos al leer como texto; y el 14 a pérdida de precisión de valores p, corregida con `scipy.stats.f.sf`. Nancy registró los defectos 24–35: importación, Ruff, trazabilidad, horario de captura, variables municipales, umbral de cobertura, seguridad, inventario y documentación/CI. Se aplicaron correcciones y se integraron las ramas. La auditoría recibida de E2 identificó cinco hallazgos mayores y cinco menores, sin críticos; continúan seguimientos documentados.

La versión integrada registró 269 pruebas ordinarias aprobadas y Ruff sin errores. Con cobertura, 267 pruebas aprobaron y dos agotaron el tiempo de espera; ambas aprobaron al repetirse sin cobertura. La cobertura alcanzó 65.03 % y el CI #77 terminó correctamente. No se determinó la causa exacta de los timeouts.

### Seguimiento de auditoría y calidad

La auditoría externa de E2 señaló problemas de actualización de Oro, meses incompletos, reproducción, disponibilidad, representatividad territorial, cobertura, Ruff, seguridad, hashes y documentación. Se trabajó en las correcciones y se registraron las evidencias en el cierre de auditoría; la revisión externa posterior de E3 no está confirmada. No se confunde una corrección interna con una aceptación independiente.

El workflow de calidad incorpora Gitleaks, revisión de dependencias, Ruff general y un umbral de cobertura del 60 %. Las evaluaciones internas de MoProSoft y CMMI permiten identificar fortalezas y brechas, pero no equivalen a certificaciones ni niveles oficiales de madurez. El PSP conserva los defectos y tiempos conocidos, distinguiendo estimaciones de mediciones y dejando explícitos los datos faltantes.

## 5. Qué aprendimos

**Ingeniería de Datos:** medir rendimiento sin sacrificar integridad; diferenciar una instantánea publicada de Oro vigente y mantener linaje verificable.

**Análisis Estadístico:** PCA sintetiza variabilidad y MANOVA contrasta respuestas conjuntas; los supuestos, escala territorial y exclusiones limitan las conclusiones.

**Calidad en los Sistemas de Información:** MoProSoft, CMMI y PSP ayudan a detectar brechas de proceso; cobertura y seguridad no sustituyen la disponibilidad ni la reproducción independiente. El sello sigue como solicitud pendiente.

**Aprendizaje integrado:** la calidad del observatorio depende tanto de la procedencia y conservación de los datos como de la validez de las interpretaciones estadísticas y la posibilidad de reproducir los resultados. Una prueba aprobada o una gráfica correcta no garantiza por sí sola el cumplimiento de todos los requisitos.

**Sello TDL:** la medición preliminar de captura de 13/14 días (92.86 %) no alcanza el 95 %; la completitud evaluada es 100 % y la cobertura 65.03 %. Existen evidencias favorables de seguridad y ausencia de hallazgos críticos en la auditoría recibida, pero falta la reproducción independiente de E3. Se mantiene la solicitud pendiente y se distingue la ventana preliminar de las métricas dinámicas del tablero.

## 6. Evidencias

[Optimización](E3/optimizacion.md) · [Datasheet](E3/datasheet.md) · [Estadística](E3/estadistica.md) · [Calidad y PSP](E3/calidad_proceso.md) · [Auditoría y cierre](E3/cierre_auditoria.md) · [Sello TDL](E3/sello_tdl.md) · [Ficha E3](E3/ENTREGA.md) · [Defectos David](../calidad/defectos-david.csv) · [Defectos Nancy](../calidad/defectos-nancy.csv) · [CI #77](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46339706464) · [Integración PR #21](https://github.com/NancyHaideVazquez/trusted-data-lab/pull/21) · [Integración PR #22](https://github.com/NancyHaideVazquez/trusted-data-lab/pull/22).

## Uso de IA generativa

ChatGPT se utilizó como apoyo en programación, diagnóstico, interpretación estadística y redacción. Los resultados y tiempos proceden de ejecuciones y registros del equipo. Quedan pendientes la revisión conjunta, la URL pública, la reproducción independiente de E3 y el cierre de la entrega.
