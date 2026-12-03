# Observatorio de Vivienda y Costos de Colima

**Proyecto Integrador · TRUSTED DATA LAB**
**Materias:** Ingeniería de Datos, Análisis Estadístico y Calidad en los Sistemas de Información.

## Descripción

Este proyecto desarrolla un observatorio de datos sobre la evolución de los costos asociados a la vivienda en Colima y Villa de Álvarez mediante la recopilación, procesamiento y análisis de información económica de fuentes oficiales.

**Pregunta central:** ¿Cómo evolucionan los costos económicos relacionados con la vivienda y las condiciones de financiamiento, y qué información pública permite describir las características y diferencias de vivienda entre Colima, Villa de Álvarez y otras zonas comparables?

El observatorio estudia series históricas e indicadores relacionados con la inflación, los servicios asociados a la vivienda y el costo del crédito. Los indicadores disponibles no sustituyen mediciones directas de rentas o precios inmobiliarios donde estas no existan en las fuentes consultadas.

## Objetivo general

Desarrollar un observatorio que integre información económica oficial, aplique técnicas estadísticas para identificar tendencias y producir pronósticos, y aporte trazabilidad y confiabilidad mediante validación y aseguramiento de calidad.

## Fuentes de datos

- **INEGI:** API de Indicadores; información histórica económica, incluida la serie de inflación analizada en E1.
- **Banco de México (Banxico):** API del Sistema de Información Económica (SIE); indicadores financieros, incluida la TIIE analizada en E1.
- **INEGI:** Marco Geoestadístico municipal 2026 y Censo de Población y Vivienda 2020 (ITER), para el análisis territorial de E2 y E3.

Las capturas originales se conservan en Bronce y se atribuyen a las instituciones de origen.

## Tecnologías

- Python, Requests y Pandas (validación local E3 con Python 3.12.13).
- GeoPandas, Streamlit y Plotly para análisis y visualización territorial.
- Scikit-learn, SciPy y Statsmodels para análisis multivariado y estadístico.
- Pandera para validación de estructuras y reglas de datos.
- Statsmodels para análisis de series temporales y pronósticos.
- Pytest y pytest-cov para pruebas y cobertura.
- Ruff para revisión estática de código.
- Git, GitHub y GitHub Actions para versionado y automatización.
- Gitleaks y pip-audit para revisiones de secretos y dependencias.

Las dependencias declaradas del proyecto están en [`requirements.txt`](requirements.txt).

## Arquitectura de datos

El proyecto utiliza un flujo de procesamiento **Bronce → Plata → Oro**, con una **Cuarentena** para los registros que incumplen reglas de calidad.

| Capa o componente | Función |
|---|---|
| **Bronce** | Conserva archivos originales y metadatos de las capturas para trazabilidad. |
| **Plata** | Contiene datos limpios, armonizados y validados procedentes de las fuentes oficiales. |
| **Oro** | Publica datos integrados y preparados para consumo analítico. |
| **Cuarentena** | Separa registros rechazados y registra sus motivos sin mezclarlos con los datos válidos. |
| **Reportes y pruebas** | Documentan diagnósticos, reglas de calidad, modelos y verificaciones reproducibles. |

### Estructura principal del repositorio

```text
trusted-data-lab/
├── .github/
│   └── workflows/
│       ├── captura.yml
│       └── calidad-e1.yml
├── calidad/
│   ├── tiempo-nancy.csv
│   ├── defectos-nancy.csv
│   ├── tiempo-david.csv
│   └── defectos-david.csv
├── data/
│   ├── bronce/
│   ├── plata/
│   ├── oro/
│   ├── cuarentena/
│   ├── reportes/
│   └── publicacion/
├── docs/
│   ├── E0/
│   ├── E1/
│   │   ├── estadistica/
│   │   ├── plan_sqa.md
│   │   ├── matriz_requerimientos.md
│   │   └── ENTREGA.md          # Documento de cierre E1
│   ├── E2/
│   ├── E3/
│   ├── relatoria-E1.md
│   └── relatoria-E2.md
├── extractores/
├── pipeline/
├── e3/
├── tablero/
├── src/
├── tests/
├── logs/
│   └── capturas.csv
├── requirements.txt
├── .env.example
└── README.md
```

Los documentos de cierre de E1 se encuentran enlazados a continuación. Su presencia y los enlaces relativos deben verificarse en la rama de trabajo antes del cierre.

## Requisitos e instalación

- Python 3.11 y Git.
- Acceso a Internet y tokens vigentes de las APIs para realizar nuevas capturas.
- No se requieren tokens para ejecutar las pruebas que usan datos de prueba y recursos locales.

Clonar el repositorio:

```bash
git clone https://github.com/NancyHaideVazquez/trusted-data-lab.git
cd trusted-data-lab
```

Crear el entorno virtual:

```bash
python -m venv .venv
```

Activarlo en **PowerShell**:

```powershell
.\.venv\Scripts\Activate.ps1
```

En **Linux o macOS**:

```bash
source .venv/bin/activate
```

Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

## Configuración y seguridad

Para realizar capturas locales, crear un archivo `.env` privado en la raíz, tomando `.env.example` como referencia:

```dotenv
INEGI_TOKEN=REEMPLAZAR_CON_TOKEN_REAL
BANXICO_TOKEN=REEMPLAZAR_CON_TOKEN_REAL
TDL_CONTACTO=correo-del-equipo@ejemplo.org
```

En GitHub, los tokens se almacenan como **Actions Secrets** (`INEGI_TOKEN` y `BANXICO_TOKEN`), y `TDL_CONTACTO` se configura como variable, según la configuración del workflow de captura.

**Nunca publicar** `.env`, tokens, credenciales o URLs que contengan secretos. Las revisiones con Gitleaks y pip-audit están documentadas en [Evidencia de seguridad E1](docs/E1/evidencia_seguridad.md).

## Captura y procesamiento

Ejecutar la captura con los extractores configurados:

```bash
python -m extractores.main
```

Solicitar descarga histórica disponible:

```bash
python -m extractores.main --historico
```

Las respuestas se almacenan bajo `data/bronce/`, y las ejecuciones se registran en [`logs/capturas.csv`](logs/capturas.csv). Una captura exitosa no significa que la fuente haya publicado un nuevo periodo.

El procesamiento posterior realiza diagnóstico, limpieza, integración, validación y publicación a Plata y Oro. La arquitectura y las etapas implementadas se explican en:

- [Análisis del pipeline E1](docs/E1/analisis_pipeline.md).
- [Integración de fuentes](docs/E1/analisis_integracion.md).
- [Validación de calidad](docs/E1/validacion_calidad.md).
- [Análisis de Cuarentena](docs/E1/analisis_cuarentena.md).

## Automatización con GitHub Actions

### Captura de fuentes

El workflow [`captura.yml`](.github/workflows/captura.yml) ejecuta las capturas y actualiza Plata y Oro cuando el pipeline termina correctamente. En E1 se utilizo inicialmente `*/5 * * * *` (cada cinco minutos). Para E3 se ajusto a `0 12 * * *` (diariamente a las 12:00 UTC). GitHub Actions puede retrasar u omitir ejecuciones programadas, por lo que su cumplimiento debe verificarse en el historial de Actions.

### Integración continua de calidad

El workflow [`calidad-e1.yml`](.github/workflows/calidad-e1.yml) se activa mediante `push`, `pull_request` o ejecución manual. Comprueba:

1. **Ruff** para revisión estática; el alcance exacto se define en el workflow.
2. **Pytest** y cobertura de `src` y `pipeline`, con umbral del 60 % en E3.
3. **Pruebas de la puerta de calidad**, incluidas validaciones de datos, Cuarentena y pipeline.
4. **Gitleaks y pip-audit** para revisión de secretos y dependencias, incorporados en E3.

La ejecución **Calidad E1 - Trusted Data Lab #1**, asociada al commit `02dc26e`, se observó completada satisfactoriamente en GitHub Actions. Esto demuestra la ejecución del workflow, sin implicar una auditoría exhaustiva de todas las capturas históricas.

Pruebas locales verificadas durante E1:

```bash
python -m ruff check src tests --output-format concise
python -m pytest tests/ -q
```

**Resultado histórico local de E1 (13 de noviembre): 131 pruebas aprobadas y 65 % de cobertura de `src`**, superior a la meta del 60 %. Evidencia en [`docs/E1/evidencia_pruebas_cobertura.txt`](docs/E1/evidencia_pruebas_cobertura.txt), commit [`85d6cae`](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/85d6cae) de `e1parte1d`. Ruff sin observaciones corresponde a la verificación anterior; esa evidencia corresponde a la rama y fecha indicadas, no al cierre E3.

## Resultados de Ingeniería de Datos · E1

Se desarrollaron los siguientes trabajos:

- Diagnóstico de valores faltantes y decisiones de tratamiento.
- Identificación y evaluación de valores atípicos y ruido.
- Escalado, discretización y reducción de datos con análisis comparativos.
- Integración de datos de INEGI y Banxico, con armonización de esquemas y valores.
- Puerta de calidad automatizada con Cuarentena y motivos de rechazo.
- Trazabilidad de archivos originales mediante huellas SHA-256.

**Evidencias:** [Faltantes](docs/E1/analisis_faltantes.md) · [Atípicos](docs/E1/analisis_atipicos.md) · [Escalado](docs/E1/analisis_escalado.md) · [Discretización](docs/E1/analisis_discretizacion.md) · [Reducción](docs/E1/analisis_reduccion.md) · [Diccionario de datos](docs/E1/diccionario_datos.md).

## Resultados de Análisis Estadístico · E1

Se analizaron series mensuales de **TIIE de Banxico** e **inflación de INEGI**, con descomposición temporal, pruebas ADF, gráficas ACF/PACF y comparación de cuatro familias de pronóstico: suavizamiento exponencial simple, Holt, Holt-Winters y ARIMA. La selección se apoyó en MAE, RMSE y MAPE sobre datos de prueba, y se examinaron los residuos mediante Ljung-Box.

| Serie | Modelo con menor RMSE de prueba | RMSE aproximado | Diagnóstico de residuos |
|---|---|---:|---|
| Banxico, TIIE | ARIMA(3,0,0) | 1.7604 | Ljung-Box no superado; autocorrelación residual pendiente. |
| INEGI, inflación | Holt-Winters aditivo | 0.0986 | Sin evidencia significativa de autocorrelación en los rezagos examinados. |

Los pronósticos e intervalos expresan incertidumbre y no son garantías de evolución futura. En particular, los límites inferiores negativos del pronóstico ARIMA de Banxico son artefactos posibles del modelo y requieren cautela interpretativa.

**Evidencias:** [Análisis estadístico](docs/E1/estadistica/analisis_series_temporales.md) · [Comparación de modelos](docs/E1/estadistica/comparacion_general_modelos.csv) · [Pronósticos finales](docs/E1/estadistica/pronosticos_finales_e1.csv).

## Calidad y fiabilidad · E1

- [Matriz de requerimientos verificables](docs/E1/matriz_requerimientos.md).
- [Plan SQA adaptado a IEEE 730](docs/E1/plan_sqa.md).
- [Evidencia de pruebas y cobertura](docs/E1/evidencia_pruebas_cobertura.txt).
- [Evidencia de seguridad](docs/E1/evidencia_seguridad.md).
- [Análisis de fiabilidad](docs/E1/analisis_fiabilidad.md).
- Registros PSP de tiempo y defectos en [`calidad/`](calidad/), mantenidos por Nancy y David.

**Metas iniciales de calidad** (no todas acreditadas como resultados): disponibilidad de captura ≥ 95 %, completitud de datos ≥ 95 %, cobertura automatizada ≥ 60 % y ausencia de credenciales expuestas en el repositorio.

**Limitación de fiabilidad:** hasta la revisión de E1 se contaba con registros de capturas exitosas en **cinco días distintos**, no en los siete días exigidos por la rúbrica. Al no observarse fallas en esa ventana, no se presentan valores inventados de MTBF o MTTR.

## Extracción ética y trazabilidad

El módulo `extractores/base.py` contempla consultas HTTPS, identificación mediante User-Agent y contacto del equipo, pausas entre solicitudes, reintentos limitados ante errores transitorios y protección de tokens en URLs registradas. Las consultas se realizan a las APIs oficiales.

La revisión de `robots.txt` y de términos de uso de las instituciones no constituye autorización general para realizar cualquier extracción. Se mantiene la atribución a INEGI y Banco de México.

## Documentación y entregas

### E0 · Arranque

- [Propuesta del observatorio](docs/E0/propuesta.md).
- [Relatoría E0](docs/E0/relatoria-E0.md).
- [Ficha de entrega E0](docs/E0/ENTREGA.md).

La entrevista de campo se realizó mediante WhatsApp con una persona del sector inmobiliario, según la documentación de E0.

### E1 · Datos de confianza y pronóstico

- [Ficha de entrega E1](docs/E1/ENTREGA.md) — documento actualizado para revisión del equipo.
- [Relatoría E1](docs/relatoria-E1.md) — documento actualizado para revisión del equipo.
- [Análisis del pipeline](docs/E1/analisis_pipeline.md).
- [Análisis de series temporales](docs/E1/estadistica/analisis_series_temporales.md).
- [Plan SQA](docs/E1/plan_sqa.md).

### Calendario académico

| Entrega | Fecha de referencia (2026) | Objetivo |
|---|---|---|
| **E0 — Arranque** | 6 de noviembre | Propuesta, entrevista, fuentes, histórico y automatización inicial. |
| **E1 — Datos de confianza y pronóstico** | 13 de noviembre | Limpieza, integración, capas Plata y Oro, pronósticos, seguridad y calidad. |
| **E2 — Experimento y auditoría** | 23 de noviembre | Fuente especializada, experimento factorial, ANOVA y auditoría cruzada. |
| **E3 — Mapa multivariado y sello** | 30 de noviembre | PCA, MANOVA, mapa multivariado, publicación y auditoría. |
| **E4 — Demo Day y cierre** | 2 y 4 de diciembre | Demostración, reportes finales, modelo de negocio y video. |

Cada entrega debe conservar evidencias de las tres materias. Las etiquetas Git identifican los cortes de entrega. La etiqueta `e3` fue publicada y verificada sobre el commit `623c6f1`.

## Integrantes

- **Nancy:** Data Engineer.
- **David:** Data Statistician.

Ambos integrantes participan en actividades de calidad, pruebas, documentación y revisión cruzada.

## Estado del proyecto

**Etapa actual: cierre técnico y documental de E3 (30 de noviembre de 2026).**

La integración técnica se encuentra en `main`, commit `295d57a`, tras los PR #20 (auditoría), #21 (integración de E3) y #22 (PCA y Sello TDL). La validación local obtuvo 269 pruebas aprobadas y Ruff sin errores. El workflow de calidad #77 termino satisfactoriamente. El cierre documental se integro mediante el PR #23 y el CI #80 finalizo correctamente sobre el commit `623c6f1`. El Sello TDL permanece como **Solicitud pendiente**; véanse los resultados y limitaciones de E3 al final de este documento.

---

**Proyecto académico — TRUSTED DATA LAB, noviembre-diciembre de 2026.**


## E2 - Experimento, auditoria y observatorio geoespacial

La etapa E2 incorpora una fuente especializada geoespacial,
trazabilidad economica, experimentacion estadistica y evaluacion
de calidad del sistema.

### Fuente especializada

- Marco Geoestadistico 2026 de INEGI.
- Diez municipios del estado de Colima.
- Procesamiento mediante GeoPandas.
- Visualizacion mediante Streamlit y Plotly.
- Union espacial mediante puntos representativos derivados
  de los poligonos municipales.

Los indicadores economicos mantienen su cobertura nacional.
Los puntos representativos no corresponden a viviendas ni
a observaciones economicas independientes.

### Reproduccion de los productos E2

Se recomienda utilizar Python 3.11 o 3.12.

Crear un entorno virtual e instalar las dependencias:

```bash
python -m venv .venv
```

Activar en Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activar en Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar dependencias:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

Los archivos intermedios economicos y el GeoPackage municipal
se encuentran versionados en el repositorio.

Para regenerar los productos de E2 desde estos archivos:

```bash
python -m src.ejecutar_integracion
python -m src.ejecutar_oro_e2
python -m src.union_espacial
```

No se requieren tokens de las APIs para esta reproduccion
a partir de los archivos locales versionados.

### Ejecutar el tablero interactivo

```bash
python -m streamlit run tablero/app.py
```

Abrir en el navegador:

http://localhost:8501

El tablero incluye cuatro apartados:

1. Mapa territorial.
2. Indicadores economicos.
3. Calidad de datos.
4. Trazabilidad.

### Validacion tecnica de E2

```bash
python -m ruff check src tests tablero
python -m pytest -q
```

Validacion local realizada el 24 de noviembre de 2026:

| Indicador | Resultado |
|---|---|
| Python | 3.12.13 |
| Pandas | 2.3.3 |
| GeoPandas | 1.2.0 |
| Streamlit | 1.67.0 |
| Plotly | 6.9.0 |
| Registros INEGI | 183 |
| Registros Banxico | 381 |
| Registros Plata E2 | 564 |
| Registros Oro E2 | 564 |
| Valores conservados | 564 |
| Municipios | 10 |
| Asignaciones espaciales correctas | 10 |
| Puntos sin asignacion | 0 |
| Pruebas aprobadas | 163 |
| Tiempo de pruebas | 17.27 segundos |
| Errores Ruff | 0 |
| Conflictos de dependencias | 0 |

La comprobacion local se realizo en Windows mediante un
entorno virtual independiente y las dependencias declaradas
en requirements.txt.

Esta tabla conserva la validación histórica de E2. La validación remota de la versión integrada E3 se documenta más adelante.

### Experimentacion estadistica

- Disenos factoriales completos y fraccionados.
- Analisis de varianza ANOVA.
- Disenos experimentales con bloques.
- Experimento de confirmacion X05.
- Evaluacion del efecto de la trazabilidad y las validaciones
  sobre el tiempo de procesamiento.

### Calidad y etica

- Evaluacion de caracteristicas ISO 25010.
- Evaluacion de caracteristicas ISO 25012.
- Antecedentes normativos.
- Declaracion de etica y legalidad.
- Registros personales PSP.
- Pruebas automatizadas del tablero y la union espacial.

Las evaluaciones no constituyen una certificacion formal.

### Documentacion E2

- [Ficha de entrega E2](docs/E2/ENTREGA.md).
- [Relatoria completa E2](docs/relatoria-E2.md).
- [Etica y legalidad](docs/etica-datos.md).
- [Trazabilidad](docs/E2/trazabilidad.md).
- [Tablero geoespacial](docs/E2/tablero-geoespacial.md).
- [Experimentos estadisticos](docs/E2/analisis_estadistico/).
- [Evaluaciones de calidad](docs/E2/calidad/).
- [Registros PSP](calidad/).
- [Pruebas automatizadas](tests/).

### Pendientes y limitaciones

- La auditoría cruzada Q04 fue realizada posteriormente; sus correcciones y pendientes se documentan en E3.
- La integración E3 cuenta con CI satisfactorio; esto no sustituye las evidencias históricas de E2.
- Verificacion de las condiciones especificas de
  redistribucion de la API SIE de Banxico.
- La fecha exacta de ingesta geoespacial no pudo recuperarse;
  se conservan las evidencias disponibles.

## E3 — Mapa multivariado, publicación y sello

### Ingeniería de Datos

- Optimización y comparación experimental del procesamiento, dentro del alcance del benchmark documentado.
- Consolidación de capturas históricas y oportunas, trazabilidad y huellas SHA-256.
- Producto económico oficial versionado: `data/oro/indicadores_mensuales.csv` (564 registros en la revisión documentada).
- Publicación del dataset y datasheet; consultar las condiciones y limitaciones de redistribución antes de reutilizarlo.
- Variables municipales de vivienda del Censo 2020 y geometrías del Marco Geoestadístico 2026. No representan precios inmobiliarios municipales ni condiciones censales de 2026.

### Análisis Estadístico

| Análisis | Resultado documentado |
|---|---|
| PCA | 10 municipios, seis variables de vivienda; PC1 y PC2 explican aproximadamente 92.09 % de la varianza. |
| MANOVA | 284 localidades con datos completos, diez grupos municipales y seis variables; Pillai ≈ 0.5072, p nominal ≈ 1.31 × 10⁻¹⁰. |

El MANOVA es exploratorio: existen incumplimientos de normalidad y homogeneidad de covarianzas, exclusión de localidades con datos faltantes y dependencia espacial no descartada. El PCA describe diferencias relativas, no clasifica pobreza ni mide precios de vivienda.

### Calidad en los Sistemas de Información

- Evaluación académica de procesos con MoProSoft y CMMI; retrospectiva PSP con tiempos y defectos registrados. No constituye certificación formal.
- Auditoría cruzada realizada y recibida, con seguimiento de AC-01 a AC-10.
- Controles de calidad y seguridad integrados en GitHub Actions.

### Validación técnica al 30 de noviembre

Versión evaluada: `295d57a`.

| Verificación | Resultado |
|---|---|
| Pytest ordinario | 269/269, 97.94 s |
| Ruff local (`python -m ruff check .`) | Sin errores |
| Cobertura de `src` y `pipeline` | 65.03 %, mínimo 60 % |
| Suite local con cobertura | 267/269; dos timeouts de AppTest |
| Repetición aislada sin cobertura | 2/2, 10.64 s |
| CI de calidad | [#77 satisfactorio](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46339706464) |

La repetición aislada no equivale a una nueva ejecución completa con cobertura. La cobertura y el éxito de CI no demuestran ausencia de todos los defectos.

### Tablero E3

```bash
python -m streamlit run tablero/app.py
```

Acceso local: http://localhost:8501. El tablero integra mapa territorial, indicadores económicos, calidad, trazabilidad, PCA y evaluación del Sello TDL. Acceso publico: [Observatorio de Vivienda y Costos de Colima](https://observatorio-vivienda-colima.streamlit.app/).

### Evaluación del Sello TDL

| Criterio | Resultado de referencia | Estado |
|---|---|---|
| Disponibilidad de 14 días ≥ 95 % | Capturas 13/14; pipeline 2/14; medición preliminar con el día 30 en curso | Pendiente |
| Completitud Oro ≥ 95 % | 3948/3948 celdas obligatorias (100 %) | Cumple en medición documentada |
| Cobertura ≥ 60 % | 65.03 % | Cumple el umbral |
| Secretos | 0 detecciones en 165 commits examinados | Evidencia favorable, limitada al historial revisado |
| Hallazgos críticos abiertos | Auditoría recibida sin críticos; pip-audit sin vulnerabilidades conocidas en revisión documentada | Evidencia favorable; seguimiento de hallazgos |
| Reproducción por tercero | Reproducción propia documentada; validación independiente E3 no confirmada | Pendiente |

**Estado: Solicitud pendiente.** La disponibilidad por días no equivale al cumplimiento de todas las ejecuciones programadas. Los resultados de seguridad históricos no acreditan automáticamente commits posteriores.

### Documentación E3

- [Optimización](docs/E3/optimizacion.md) · [Datasheet](docs/E3/datasheet.md) · [Publicación](data/publicacion/README.md).
- [PCA y MANOVA](docs/E3/estadistica.md) · [Calidad de procesos y PSP](docs/E3/calidad_proceso.md).
- [Auditoría recibida](docs/E3/auditoria-cruzada-observatorio-vivienda.md) · [Auditoría realizada](docs/E3/auditoria_cruzada_antojo_colima.md) · [Cierre de auditoría](docs/E3/cierre_auditoria.md).
- [Seguridad](docs/E3/auditoria_secretos.md) · [Reproducibilidad](docs/E3/reproducibilidad.md) · [Sello TDL](docs/E3/sello_tdl.md).

Pendientes de cierre: revision conjunta, reproduccion independiente de E3 y formulario oficial. El tablero y la etiqueta `e3` ya fueron publicados. No se declara acreditado el sello.

### Lectura del tablero E4

La pestaña Resumen presenta el contexto económico nacional y los
pronósticos documentados de E1. En las pestañas del tablero se incluyen
lecturas breves de las gráficas y sus valores. Consulta la
[guía de lectura y prueba local](docs/E4/guia-tablero.md).
