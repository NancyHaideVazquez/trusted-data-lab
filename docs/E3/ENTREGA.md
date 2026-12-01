# Entrega E3 · Observatorio de Vivienda y Costos de Colima

**Proyecto:** TRUSTED DATA LAB · Grupo LCNT
**Equipo:** David Cuevas Farías y Nancy Haide Vázquez Ávalos
**Fecha:** 30 de noviembre de 2026
**Repositorio:** [trusted-data-lab](https://github.com/NancyHaideVazquez/trusted-data-lab)
**Etiqueta:** `e3` (publicada y verificada en GitHub; commit 623c6f1)
**Tablero público:** [Tablero en Streamlit](https://observatorio-vivienda-colima.streamlit.app/).
**Versión técnica evaluada:** [`295d57a`](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/295d57a5d5c24cdd9369b03c91284322f37ed207).

## Resumen en tres líneas

- Ingeniería de Datos: optimización medida del pipeline local, publicación de un dataset económico versionado y consolidación de la trazabilidad.
- Análisis Estadístico: PCA de seis variables en diez municipios y MANOVA exploratorio de 284 localidades del Censo 2020, con diagnóstico de supuestos y visualización territorial.
- Calidad: acciones correctivas de auditoría, retrospectiva PSP, evaluación de procesos, 269 pruebas ordinarias aprobadas y cobertura de 65.03 %; Sello TDL en solicitud pendiente.

## Ingeniería de Datos

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Optimización medida (50 pts) | [Informe y gráficas](optimizacion.md), [microbenchmark CSV](../../data/reportes/e3_comparacion.csv), [medición del pipeline](../../e3/medir_pipeline.py) | Nancy: reducción observada de 44.54 % en tiempo y 36.09 % en memoria RSS muestreada del pipeline local; cinco réplicas por configuración, 564 registros válidos, cero fallos en ambas. |
| Dataset publicado (40 pts) | [CSV](../../data/publicacion/observatorio_e3.csv), [Datasheet](datasheet.md), [Licencia y atribución](../../data/publicacion/README.md) | Nancy: 564 registros, ocho columnas, 100 % de completitud en la versión publicada del 28/11. La licencia CC BY 4.0 se limita a aportaciones propias; se conservan las condiciones de las fuentes. |

### Optimización e integridad

| Medición del pipeline Bronce → Plata → Oro | Antes | Después |
|---|---:|---:|
| Tiempo promedio | 3.847556 s | 2.133871 s |
| RSS máximo muestreado promedio | 192.710 MiB | 123.163 MiB |
| Fallos | 0/5 | 0/5 |
| Registros válidos | 564 | 564 |

Se sustituyó el cálculo de parámetros de escalamiento por NumPy. Las corridas se realizaron por bloques, sin aleatorización; no incluyen nuevas solicitudes a APIs. El microbenchmark complementario CSV (diez pares aleatorizados, semilla 2027) pasó de 0.963327 a 0.091014 s, reducción de 90.55 %. No se extrapola esta cifra al pipeline completo ni se afirma una reducción de errores.

La comparación del pipeline completo requiere usar la implementación original y la optimizada respectivamente; el argumento `--configuracion` solo etiqueta las mediciones. La igualdad SHA-256 de la primera ejecución optimizada está documentada; falta confirmación final de igualdad para todas las corridas.

### Publicación y trazabilidad

| Producto | SHA-256 verificado el 30/11/2026 |
|---|---|
| [Dataset publicado del 28/11](../../data/publicacion/observatorio_e3.csv) | `C579C324ED9B4507CE6755A3B9DA5F1625A83566D8531C36C5561CE64F865103` |
| [Oro de la versión integrada](../../data/oro/indicadores_mensuales.csv) | `E80EB2B8197FE33693F94AB767A6AD9ED0B47ABFBD738E33C5987A65BC77A150` |

El primer hash coincide con el Datasheet y el segundo con el cierre de auditoría. Son productos de versiones/esquemas distintos: no se afirma identidad binaria ni que la copia publicada contenga todas las actualizaciones posteriores de Oro. La publicación es una instantánea identificable. Antes de actualizarla deben revisarse el esquema, los valores provisionales, el checksum y la ficha técnica. Los 183 registros de INEGI y 381 de Banxico son indicadores nacionales, no precios municipales de vivienda. La revisión específica de condiciones de redistribución de la API SIE permanece como seguimiento.

## Análisis Estadístico

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Matriz y normalidad multivariada (15 pts) | [Informe](estadistica.md), [Matriz](../../data/reportes/e3_matriz.csv), [Correlaciones](../../data/reportes/e3_correlaciones.csv), [Covarianzas](../../data/reportes/e3_covarianzas.csv), [Mardia](../../data/reportes/e3_normalidad.json), [Q-Q](figuras/mahalanobis_qq.png) | David: diez municipios, seis variables, rango seis y cero faltantes en la matriz municipal. Normalidad evaluada con cautela por n=10. |
| Componentes principales (35 pts) | [Código PCA](../../e3/multivariado.py), [Varianza](../../data/reportes/e3_varianza_pca.csv), [Cargas](../../data/reportes/e3_pca_cargas.csv), [Sedimentación](figuras/pca_scree.png), [Biplot](figuras/pca_biplot.png) | David: estandarización, PC1 70.94 %, PC2 21.14 %, acumulado 92.09 %. |
| MANOVA (25 pts) | [Informe](estadistica.md), [Código](../../e3/manova.py), [Resultados](../../data/reportes/e3_manova_resultados.csv), [Supuestos](../../data/reportes/e3_manova_box_m.csv), [ANOVA](../../data/reportes/e3_manova_anova.csv), [Retención](../../data/reportes/e3_manova_retencion.csv) | David: 284 localidades completas, diez grupos, seis respuestas, 274 grados de libertad residuales. Interpretación exploratoria por incumplimiento de supuestos. |
| Mapa en el tablero (15 pts) | [Aplicación](../../tablero/app.py), [Puntuaciones PCA](../../data/reportes/e3_pca_scores.csv), [Indicadores municipales](evidencia_ac05_vivienda.md) | Ambos: David desarrolló el análisis y mejoras del tablero; Nancy integró PCA y Sello. [Tablero publicado](https://observatorio-vivienda-colima.streamlit.app/). |

### Interpretación de los resultados

Las seis variables censales corresponden a disponibilidad de agua, drenaje, electricidad, lavadora, internet y promedio de ocupantes por cuarto. La matriz municipal se construyó con los totales oficiales de INEGI 2020. Mardia produjo valores p asintóticos de 0.9314 (asimetría) y 0.1583 (curtosis); la muestra pequeña no permite acreditar normalidad.

PC1 resume disponibilidad de servicios y equipamiento en contraste con ocupación por cuarto; PC2 representa un contraste secundario entre características de vivienda. Villa de Álvarez y Colima presentan puntuaciones positivas altas en PC1, mientras Minatitlán presenta una puntuación negativa. Estas posiciones son relativas a las variables y municipios analizados, no una clasificación oficial de pobreza ni de precios inmobiliarios. Los polígonos corresponden a 2026 y los datos censales a 2020.

MANOVA no es estimable comparando diez municipios con una sola fila por grupo. Por ello se utilizaron localidades reales del Censo 2020: de 1,226 candidatas, 284 completas y 942 excluidas por datos faltantes o reservados. No se imputaron observaciones. Cada localidad tiene igual peso en el análisis.

| Estadístico | Valor | p nominal |
|---|---:|---:|
| Lambda de Wilks | 0.573483 | 2.19 × 10⁻¹¹ |
| Traza de Pillai | 0.507162 | 1.31 × 10⁻¹⁰ |

Los contrastes sugieren diferencias conjuntas entre grupos en la muestra analizada. Mardia rechaza normalidad en nueve de diez grupos y Box M rechaza homogeneidad de covarianzas (p ≈ 8.02 × 10⁻¹³⁶). La independencia espacial no está demostrada y la retención es desigual. Por tanto, no se presentan los valores p como evidencia confirmatoria generalizable. MANOVA contrasta el vector de respuestas conjuntamente; los ANOVA separados, con ajuste Holm, identifican diferencias nominales en lavadora, internet y ocupantes por cuarto.

## Calidad en los Sistemas de Información

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Cierre de auditoría (30 pts) | [Auditoría recibida](auditoria-cruzada-observatorio-vivienda.md), [Auditoría realizada](auditoria_cruzada_antojo_colima.md), [Cierre AC-01 a AC-10](cierre_auditoria.md) | Nancy lideró correcciones; ambos integraron y verificaron cambios. Auditoría recibida de E2: cero críticos, cinco mayores y cinco menores. Persisten seguimientos, sin afirmar cierre externo total. |
| Modelos de proceso (25 pts) | [Evaluación de calidad del proceso](calidad_proceso.md) | David: autoevaluación MoProSoft y CMMI, comparación ISO 9001, SPICE/ISO 33000 y PSP/TSP; brechas y acciones concretas. No constituye certificación. |
| Retrospectiva PSP (25 pts) | [Informe](calidad_proceso.md), [Tiempos](../../data/reportes/e3_psp_tiempos.csv), [Defectos](../../data/reportes/e3_psp_defectos.csv), [Revisiones](../../data/reportes/e3_psp_revision.csv), [Bitácoras](../../calidad/) | David: análisis E0–E3 actualizado al 30/11. David: 333 minutos efectivos estimados y 57 de descanso. Nancy: 694 minutos efectivos registrados y 15 de descanso. No se inventan tiempos ni errores de estimación sin pares plan-real. |
| Tendencias (10 pts) | [Calidad del proceso y plan de mejora](calidad_proceso.md) | David: propuesta aplicada de observabilidad de datos/DataOps, con controles y seguimiento del observatorio. |

### Validación técnica integrada

| Control | Resultado |
|---|---|
| Pruebas ordinarias locales | 269/269 aprobadas, Python 3.12.13 |
| Cobertura local de `src` y `pipeline` | 65.03 %, 1,698 de 2,611 sentencias; umbral 60 % alcanzado |
| Suite local instrumentada | 267 aprobadas y dos timeouts de Streamlit AppTest a 60 s |
| Repetición sin cobertura | Las dos pruebas afectadas aprobaron en 10.64 s |
| Ruff | `python -m ruff check .`: sin errores; CI sin exclusión de `e3/` |
| CI integrado | [Calidad #77](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46339706464), éxito en `295d57a` |
| CI integración David | [Calidad #72](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46327155342), éxito |
| CI correcciones de auditoría | [Calidad #69](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46322907189), éxito |

Los dos timeouts locales no se ocultan ni se presentan como una suite instrumentada completamente aprobada. La causa exacta de la demora no se determinó. La ejecución remota de calidad fue exitosa. El workflow incluye Gitleaks, pip-audit, Ruff, pytest con umbral de cobertura y puerta de calidad.

### Sello TDL

| Criterio | Umbral | Evidencia y estado |
|---|---|---|
| Captura automática | ≥95 % últimos 14 días | Medición preliminar 17–30/11: 13/14 días (92.86 %), pipeline 2/14. El día 30 estaba en curso. No acredita cumplimiento del cron; pendiente medición de ventana completa. |
| Completitud Oro | ≥95 % | 3,948/3,948 celdas obligatorias (100 %). |
| Cobertura | ≥60 % | 65.03 % en src y pipeline; umbral alcanzado. |
| Secretos expuestos | 0 | Gitleaks: cero detecciones en 165 commits del historial examinado; evidencia histórica y CI integrado exitoso. |
| Hallazgos críticos abiertos | 0 | Auditoría recibida de E2 sin críticos; pip-audit sin vulnerabilidades conocidas en dependencias examinadas. Son verificaciones distintas. |
| Reproducción por tercero | Clon y mismos resultados | Reproducción propia documentada en `4833e29`; validación independiente de E3 pendiente. |

**Estado: Solicitud pendiente.** Véanse [evaluación del Sello](sello_tdl.md), [reproducibilidad](reproducibilidad.md), [auditoría de secretos](auditoria_secretos.md) y [bitácora de capturas](../../logs/capturas.csv). El tablero calcula disponibilidad sobre días UTC completos; no se equipara a la ventana preliminar.

## Relatoría de etapa

[Relatoría E3](../relatoria-E3.md) — documento por incorporar antes de fusionar el cierre. Corresponde al criterio común de 10 puntos de las tres materias.

## Issues de la entrega anterior

La consulta previa de GitHub no devolvió issues no-PR. Debe reconfirmarse al cierre; no se inventan identificadores ni se equiparan los hallazgos de auditoría con issues de GitHub. Los hallazgos reales AC-01 a AC-10 se documentan en el [cierre de auditoría](cierre_auditoria.md).

| Trabajo de seguimiento | Evidencia de integración |
|---|---|
| Correcciones AC-01 a AC-10 | [PR #20](https://github.com/NancyHaideVazquez/trusted-data-lab/pull/20), merge `6493ad1` |
| PCA, MANOVA, PSP y correcciones de integración | [PR #21](https://github.com/NancyHaideVazquez/trusted-data-lab/pull/21), merge `9120e1e` |
| PCA y Sello en el tablero | [PR #22](https://github.com/NancyHaideVazquez/trusted-data-lab/pull/22), merge `295d57a` |

## Reproducción y pendientes de cierre

Desde la raíz de un clon del repositorio, instalar `requirements.txt` en un entorno virtual Python 3.11 o 3.12. Los análisis locales y las pruebas no requieren tokens para los datos versionados.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m ruff check .
python -m e3.multivariado
python -m e3.manova
python -m streamlit run tablero/app.py
```

Los comandos de generación pueden actualizar reportes locales; ejecutar en una copia de trabajo destinada a reproducción. Para capturas nuevas se requieren credenciales privadas. El tablero local abre en http://localhost:8501.

Pendientes: verificar cumplimiento de capturas programadas y publicación automática; obtener reproducción independiente E3; revisar correspondencia de la instantánea publicada con Oro actualizado y condiciones de redistribución; revisión conjunta y formulario oficial. La fusión del cierre y la publicación de la etiqueta e3 fueron completadas. No se declara completada la entrega ni acreditado el sello antes de estas comprobaciones.

## Uso de inteligencia artificial

Se utilizó ChatGPT para apoyo en programación, pruebas, interpretación estadística, organización de evidencias y redacción. Los resultados numéricos proceden de archivos y ejecuciones del equipo. La revisión y aprobación final corresponden a ambos integrantes.
