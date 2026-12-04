# Relatoría final de aprendizaje — E0 a E4

**Proyecto:** Observatorio de Vivienda y Costos de Colima · Trusted Data Lab
**Equipo:** David Cuevas Farías y Nancy Haide Vázquez Ávalos
**Fecha de cierre documental:** 4 de diciembre de 2026
**Corte técnico consultado:** `3342bcf04b97b055a35fde33004d6734d9472e43`

## Objetivo y evolución

El equipo buscó construir un observatorio reproducible que contextualice las condiciones económicas nacionales y compare características habitacionales de los diez municipios de Colima. El enfoque evolucionó de una idea centrada en costos de vivienda a un producto que distingue explícitamente los indicadores disponibles de precios, rentas y tasas hipotecarias reales.

| Etapa | Trabajo y resultados | Aprendizaje |
|---|---|---|
| E0 | Selección de series INEGI y Banxico, entrevista documentada con asesor, captura Bronce y GitHub Actions. David investigó y probó APIs; Nancy trabajó en extractores y tokens. | Validar cobertura y acceso antes de prometer resultados; conservar datos crudos y credenciales fuera de Git. |
| E1 | Lectura, limpieza, integración, Pandera y cuarentena; pronósticos con prueba cronológica. David amplió pruebas y Nancy implementó componentes del pipeline. | No convertir faltantes en ceros; comparar modelos mediante error fuera de muestra y supuestos. |
| E2 | Integración geoespacial, trazabilidad, experimentos factoriales, ética y auditoría. David realizó implementación técnica; Nancy coordinó validación y calidad según la relatoría. | Medir el costo de las validaciones sin confundirlo con desperdicio; documentar origen y límites del mapa. |
| E3 | Publicación de 564 filas, PCA, MANOVA, optimización y cierre de auditoría. David trabajó en análisis, tablero y pruebas; Nancy en optimización, ficha, auditoría e integración. | Comparar sobre entradas iguales, declarar supuestos y distinguir instantánea de datos operativos. |
| E4 | Resumen económico, comparador y ficha municipal descargable, lecturas del tablero y documentación de reproducción. Se preparó el reporte técnico de Nancy y los materiales de inteligencia y sostenibilidad. | Traducir la evidencia técnica a un caso de uso comprensible sin exagerar el alcance. |

## Dificultades, decisiones y evidencia

- E0: errores HTTP 400 y una serie de cobertura insuficiente; se ajustó la consulta y se seleccionó 910402. El equipo descartó depender de scraping inmobiliario sin histórico adecuado.
- E1: se documentó el tratamiento de entradas no numéricas, la normalización y la separación de registros rechazados.
- E2: la auditoría recibida identificó cinco hallazgos mayores, cinco menores y cero críticos; se atendieron actualidad, trazabilidad y acceso a Oro, conservando pendientes de verificación.
- E3: se optimizó el escalamiento con NumPy. El tiempo bajó 44.54 % en Windows y 55.15 % en la repetición Linux, con 564 filas válidas y cero fallos en cada grupo de cinco réplicas. La preauditoría express del 2 de diciembre originó los PR #26 y #27, con mejoras en ficha, contingencia y bitácora experimental.
- E4: el corte 3342bcf documenta 565 filas válidas, cero rechazos y reproducción técnica en copia limpia por el equipo. La validación externa, el despliegue público y las cuotas oficiales siguen pendientes de acreditación.

## Reflexiones de aprendizaje

**Síntesis del equipo (basada en las relatorías existentes):**
- Ingeniería de Datos: automatizar con trazabilidad, conservar Bronce y comprobar la calidad de cada transformación.
- Análisis Estadístico: interpretar datos y modelos según cobertura, frecuencia, error y supuestos. PCA es descriptivo; MANOVA permanece exploratorio.
- Calidad en los Sistemas de Información: pruebas, cobertura, seguridad y auditorías deben tener evidencia fechada. Un CI verde no sustituye la reproducción independiente.

### Reflexión individual — David Cuevas Farías

Durante el desarrollo de este proyecto aprendí cómo transformar datos de diferentes fuentes en información útil y confiable. En Ingeniería de Datos comprendí la importancia de automatizar la captura, limpieza y validación de los datos, así como mantener su trazabilidad.

En Análisis Estadístico aprendí a interpretar gráficas, pronósticos y resultados multivariados, comprendiendo que cada análisis tiene sus propias limitaciones.

En Calidad en los Sistemas de Información reforcé la importancia de realizar pruebas, documentar los procesos y corregir los problemas encontrados durante las auditorías.

Este proyecto también me permitió mejorar mis habilidades para trabajar en equipo, utilizar GitHub, resolver problemas técnicos y presentar los resultados de una manera comprensible para los usuarios finales.


**Nancy — reflexión individual:** En Ingeniería de Datos, al principio me preocupaba que las APIs de INEGI y Banxico respondieran y que la captura fuera automática. Después entendí la importancia de guardar los datos originales y explicar cómo llegan al tablero. Por ejemplo, el 6.77 % de la TIIE de octubre de 2026 salió de promediar las observaciones diarias de Banxico.
En Análisis Estadístico, me costó explicar las gráficas a alguien fuera de la clase. Con el PCA aprendí a decirlo de forma más sencilla: dos municipios cercanos en la gráfica tienen perfiles de vivienda parecidos. Para entender en qué se parecen, ayuda comparar los indicadores originales.
En Calidad, la auditoría me hizo notar detalles que daba por entendidos, como avisar cuando un promedio todavía es provisional. También aprendí a documentar los pasos para reproducir los resultados.

## Pendientes y referencias

No se acredita aún el Sello TDL ni una reproducción externa. Deben confirmarse las cuotas oficiales, las condiciones de redistribución de respuestas completas de Banxico, el despliegue público y la etiqueta final e4. La realización del pitch/demo y del video debe confirmarse por separado.

Fuentes: `docs/E0/relatoria-E0.md`, `docs/relatoria-E1.md`, `docs/relatoria-E2.md`, `docs/relatoria-E3.md`, `docs/E3/preauditoria_sesiones_54_55.md`, `docs/E3/optimizacion.md`, `docs/E4/guia-tablero.md`, reporte técnico ejecutivo de Nancy y plan de trabajo E4. Repositorio: https://github.com/NancyHaideVazquez/trusted-data-lab
