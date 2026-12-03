# Cierre de auditoría cruzada — Trusted Data Lab

**Fecha:** 29 de noviembre de 2026
**Rama de trabajo:** `fix/e3-cierre-auditoria`
**Referencia:** `docs/E3/auditoria-cruzada-observatorio-vivienda.md`

**Actualización del 30 de noviembre:** las secciones 1–5 conservan el corte histórico del 29 de noviembre. Para el estado posterior a la integración, consultar la sección 6, que actualiza las observaciones de Ruff y CI sin eliminar las limitaciones pendientes.

## 1. Objetivo

Documentar las acciones correctivas realizadas sobre los hallazgos
AC-01 a AC-10, distinguiendo entre soluciones verificadas y
actividades todavía pendientes.

## 2. Correcciones realizadas

### AC-01 — Actualidad y trazabilidad

**Estado: implementado y verificado localmente; pendiente de CI.**

- Se consolidan capturas históricas y oportunas de Bronce.
- Se incorporaron 2 archivos de INEGI y 12 de Banxico.
- La trazabilidad mensual conserva los archivos de origen y
  las fechas de ingesta.
- Se publicaron 564 registros en Plata y 564 en Oro.
- Se verificó la bitácora con 28 ejecuciones.
- Se normalizaron las rutas históricas, eliminando rutas
  absolutas de la bitácora.
- Se incorporó al workflow la ejecución del pipeline después
  de una captura exitosa.

**Pendiente:** comprobar el workflow mediante una ejecución
real en GitHub Actions.

### AC-02 — Promedios mensuales provisionales

**Estado: corrección funcional verificada.**

- Se incorporó `mes_calendario_cerrado`.
- El indicador señala exclusivamente el cierre calendario,
  sin certificar cobertura completa.
- El tablero advierte sobre los promedios provisionales.
- Banxico SF43783, noviembre de 2026:
  promedio provisional actualizado a 6.596211 aproximadamente,
  calculado con 18 observaciones válidas.
- Se agregó una prueba automatizada para la advertencia.

**Limitación:** no existe todavía una certificación automática
de cobertura completa para todos los meses cerrados.

### AC-03 — Disponibilidad del producto Oro

**Estado: implementado y verificado localmente; pendiente de CI.**

- El tablero utiliza `data/oro/indicadores_mensuales.csv`.
- La carga mantiene compatibilidad con el esquema anterior.
- El producto Oro oficial está versionado en Git.
- Las 10 pruebas del tablero pasaron con los datos publicados.
- Se configuró el workflow para guardar Oro cuando el pipeline
  termina correctamente.

**Pendiente:** verificar una ejecución real en GitHub Actions
y la reproducción desde una copia limpia.

### AC-04 — Fiabilidad de las capturas

**Estado: corrección de horario implementada; pendiente de validación en CI.**

Se revisaron los 134 registros de `logs/capturas.csv`
correspondientes al periodo del 7 al 28 de noviembre de 2026.

- Días calendario evaluados: 22.
- Días con al menos una captura: 21.
- Días sin captura registrada: 1 (9 de noviembre).
- Disponibilidad diaria observada: 95.45 %.
- Capturas individuales registradas como exitosas: 134.
- Capturas individuales registradas como fallidas: 0.

Esta disponibilidad no representa el cumplimiento del cron:
cada fila corresponde a una fuente y pueden existir ejecuciones
programadas que nunca llegaron a registrarse.

El workflow se ajustó de `*/5 * * * *` a `0 12 * * *`,
estableciendo una captura diaria a las 12:00 UTC.

**Pendiente:** contrastar las ejecuciones esperadas con el
historial de GitHub Actions, registrar fallos previos a la
captura y medir el cumplimiento del nuevo horario.
No se considera cerrado el hallazgo.

### AC-05 - Indicadores municipales reales de vivienda

**Estado: resuelto y verificado localmente; pendiente de validacion en CI.**

- Se incorporaron cinco indicadores municipales oficiales del Censo 2020 de INEGI.
- Se seleccionaron los totales de los diez municipios de Colima.
- Se verificaron las definiciones con el diccionario oficial.
- Las claves `cvegeo` coinciden con el Marco Geoestadistico 2026.
- El tablero presenta grafica, tabla y mapa tematico municipal.
- La union geoespacial utiliza `cvegeo` y validacion `one_to_one`.
- El script `pipeline/vivienda_municipal.py` reproduce el CSV municipal.
- Se verifico igualdad exacta mediante SHA-256.
- La suite general registro 208 pruebas aprobadas.
- Ruff aprobo los archivos modificados.

**Evidencia:** `docs/E3/evidencia_ac05_vivienda.md`.

**Limitaciones:** los datos censales corresponden a 2020 y los
poligonos a 2026. Las variables pueden tener distintos universos
de referencia. No se interpretan como estimaciones de 2026 ni
como porcentajes con denominador comun.

**Verificaciones adicionales completadas:**
- Se incorporaron cuatro pruebas automatizadas especificas.
- La suite completa registro 212 pruebas aprobadas.
- Ruff aprobo los cuatro archivos Python relacionados con AC-05.
- Se reprodujo el CSV desde una carpeta temporal independiente.
- El SHA-256 del CSV reproducido coincidio exactamente con el original.

**Pendiente externo:** verificar la ejecucion en CI y la instalacion
de dependencias desde cero. Estas comprobaciones no se han realizado.

### AC-06 - Cobertura automatizada

**Estado: implementado y aprobado localmente y en CI.**

- Se midio la cobertura conjunta de `pipeline` y `src`.
- Resultado local: 65.08 %.
- Se ejecutaron 212 pruebas, todas aprobadas.
- Se establecio un umbral minimo del 60 %.
- El workflow `calidad-e1.yml` utiliza `pytest-cov`
  y `--cov-fail-under=60`.
- Se verificaron la sintaxis YAML y las dependencias.

**Evidencia CI:** ejecución #66 de Calidad E1 exitosa en el commit `7d6d1dd`, con pytest y el umbral de cobertura del 60 % aprobados.

### AC-07 - Ruff y scripts duplicados

**Estado: aprobado en CI con exclusion temporal de `e3/`; parcialmente resuelto.**

- Ruff detecto inicialmente 20 errores.
- Se elimino la copia duplicada de `probar_inegi_mensual.py`
  ubicada en la raiz del proyecto.
- Se corrigieron observaciones en extractores
  y `verificar_fuentes.py`.
- Ruff pasa en todo el repositorio excepto `e3/`.
- Permanecen cinco errores dentro de `e3/`.
- El workflow de calidad ahora revisa el repositorio
  con `ruff check . --exclude e3`.
- No se modificaron los archivos de E3.

**Pendiente:** revisar con el equipo las cinco observaciones
de E3 y eliminar la exclusion temporal. Ruff aprobo el workflow de Calidad E1 #66 con dicha exclusion.

### AC-08 - Seguridad de dependencias y secretos

**Estado: implementado y aprobado localmente y en CI.**

- `pip-audit` no encontro vulnerabilidades conocidas en las
  dependencias resueltas desde `requirements.txt`.
- Gitleaks reviso 144 commits historicos sin detectar secretos.
- Gitleaks reviso los cambios preparados para commit sin hallazgos.
- La revision del directorio encontro 257 posibles secretos:
  255 en `.venv/` y 2 en `.env`.
- Se verifico que `.env` y `.venv/` estan excluidos mediante
  `.gitignore`, y que `.env` no esta versionado.
- Se incorporaron `pip-audit` y Gitleaks al workflow de calidad.
- El checkout utiliza `fetch-depth: 0`.
- La sintaxis YAML y los controles existentes fueron verificados.

**Limitaciones:** las revisiones no garantizan ausencia absoluta
de vulnerabilidades. Los hallazgos locales no fueron clasificados
individualmente como falsos positivos.

**Evidencia CI:** Gitleaks y pip-audit se ejecutaron correctamente en Calidad E1 #66 (commit `7d6d1dd`). La ejecucion termino sin advertencias visibles.

### AC-09 - Integridad y trazabilidad de Bronce

**Estado: implementado y verificado localmente; seguimiento pendiente.**

Se actualizo el inventario `data/reportes/inventario_bronce.csv`
mediante `src/lectura.py`, sin modificar las capturas originales.

**Resultados de la verificacion:**

- 143 archivos inventariados: 71 de INEGI, 71 de Banxico y
  un archivo de metadatos del marco geoestadistico.
- 143 archivos con huella SHA-256 calculada.
- Cero errores de lectura en el inventario actualizado.
- Los 30 hashes del inventario anterior coinciden con los
  correspondientes registros del inventario actualizado.
- El archivo geografico `2026_1_06_MUN.zip` coincide con el
  SHA-256 registrado en su ficha de metadatos.
- Se ajusto `src/lectura.py` para reconocer la ficha de
  metadatos sin interpretarla como observaciones estadisticas.

**Limitaciones:** los 113 archivos agregados cuentan ahora con
una huella de referencia, pero no se comprobo su integridad
contra un inventario historico anterior. El inventario de Bronce
no demuestra por si solo la correspondencia de cada archivo
con las transformaciones posteriores de Plata y Oro.

**Verificacion adicional de trazabilidad:** se revisaron los 564
registros de Plata y los 564 de Oro. Las 14 referencias unicas
de archivos Bronce existen; no se encontraron rutas vacias ni
referencias con formato invalido. Las listas JSON de Banxico
se interpretaron correctamente como multiples archivos de origen.

**Pendiente:** automatizar la verificacion de rutas y hashes,
y comprobar la reproducibilidad integral del pipeline en CI.

### AC-10 - Actualizacion documental y cierre de evidencias

**Estado: documentacion actualizada y controles de calidad
verificados localmente y en GitHub Actions.**

Se actualizaron las cifras, evidencias y estados de los
hallazgos AC-01 a AC-10, diferenciando las comprobaciones
realizadas de las actividades pendientes.

**Evidencias confirmadas:**

- 212 pruebas automatizadas aprobadas localmente.
- Cobertura global local de 65.03 %, superior al minimo de 60 %.
- Workflow Calidad E1 #66 aprobado en GitHub Actions,
  correspondiente al commit `7d6d1dd`.
- Gitleaks, pip-audit, Ruff, pytest y Pandera/Cuarentena
  ejecutados satisfactoriamente en CI.
- Sin advertencias visibles de Node.js 20 en la ejecucion #66.
- Inventario de Bronce con 143 archivos y hashes SHA-256.
- Los 30 hashes historicos coinciden con su referencia.
- Las 14 referencias unicas de Bronce utilizadas por Plata
  y Oro existen y tienen formato valido.
- Los archivos publicados contienen 564 registros en
  Plata y 564 en Oro.

**Pendientes externos:** verificar la captura diaria y la
publicacion automatizada, comprobar la reproducibilidad
integral del pipeline, automatizar la validacion de integridad
y resolver con el equipo los cinco hallazgos de Ruff en `e3/`.

## 3. Hallazgos pendientes

| ID | Situación pendiente |
|---|---|
| AC-04 | Horario diario configurado; pendiente medir cumplimiento real en GitHub Actions. |
| AC-05 | Pruebas aprobadas en CI; pendiente reproduccion integral desde una copia limpia. |
| AC-06 | Pruebas y umbral de cobertura del 60 % aprobados en CI #66. |
| AC-07 | Ruff aprobado en CI #66 excluyendo `e3/`; cinco hallazgos pendientes del equipo. |
| AC-08 | Gitleaks y pip-audit aprobados en CI #66. |
| AC-09 | Inventario SHA-256 y rutas Bronce-Plata-Oro verificados localmente; pendiente automatizacion y CI. |
| AC-10 | Cifras actualizadas y controles de calidad validados en CI #66; pendientes externos documentados. |

Estos hallazgos no se consideran cerrados sin comprobaciones adicionales.

## 4. Evidencias verificadas

### Pruebas y calidad del código

- Última ejecución registrada de pytest: 212 pruebas aprobadas en la verificación final local.
- Cobertura global registrada: 65.03 %, superior al mínimo de 60 %; verificado localmente.
- Ruff sin errores fuera de `e3/`; permanecen cinco hallazgos en `e3/` que requieren revisión del equipo.
- `git diff --cached --check`: sin errores en la última revisión local.
- Sintaxis YAML del workflow: validada localmente.

### Publicación

| Comprobación | Plata | Oro |
|---|---|---|
| Registros | 564 | 564 |
| Columnas | 12 | 11 |
| Rechazados | 0 | 0 |

Solo se modificó un valor mensual respecto de la publicación
anterior: Banxico SF43783, noviembre de 2026.

### Integridad SHA-256

- Plata: `3b7fe046bf220d7884c1b1dd767130752785dd8a062c54f7731f803a75825f65`
- Oro: `e80eb2b8197fe33693f94ab767a6ad9ed0b47abfbd738e33c5987a65bc77a150`

### Disponibilidad de Bronce

El inventario actual registra 71 capturas JSON de INEGI,
71 de Banxico y un archivo de metadatos geográficos:
143 archivos con SHA-256 y cero errores de lectura.
Los 30 hashes del inventario anterior siguen coincidiendo.

## 5. Limitaciones y siguientes verificaciones

Las verificaciones locales fueron satisfactorias: 212 pruebas
aprobadas, cobertura global de 65.03 %, Ruff sin errores fuera
de `e3/` y comprobaciones de integridad y trazabilidad de Bronce.
Se confirmó la existencia de las 14 referencias únicas
utilizadas por Plata y Oro.

El workflow de Calidad E1 se verificó satisfactoriamente en
GitHub Actions, ejecución #66, commit `7d6d1dd`, con Gitleaks,
pip-audit, Ruff, pruebas y puerta de calidad aprobados, sin
advertencias visibles de Node.js 20.

El cierre general conserva pendientes: verificar la ejecución
real de la captura y publicación automatizadas, medir el
cumplimiento del horario diario, comprobar la reproducibilidad
integral, automatizar las verificaciones de integridad y
trazabilidad, y resolver con el equipo los cinco hallazgos
de Ruff en `e3/`.

No se incluyeron en las correcciones los archivos de perfilado
ni los reportes locales de seguridad ajenos a esta intervención.

## 6. Actualización posterior a la integración E3 — 30 de noviembre de 2026

**Versión evaluada:** `295d57a5d5c24cdd9369b03c91284322f37ed207` (`main`).

Los PR #20, #21 y #22 integraron las correcciones de auditoría, el trabajo estadístico y la evaluación del sello. Las cifras anteriores se mantienen como evidencia histórica de la intervención inicial.

| Verificación | Resultado actualizado |
|---|---|
| Suite local ordinaria | 269 pruebas aprobadas en 97.94 s |
| Ruff local | `python -m ruff check .`: All checks passed! |
| Cobertura `src` y `pipeline` | 65.03 %, 1698 de 2611 sentencias |
| Suite con cobertura | 267 aprobadas y dos timeouts de AppTest |
| Repetición aislada | `test_filtro_todos_municipios` y `test_pestana_pca`: 2/2 en 10.64 s, sin cobertura |
| CI integrado | [Calidad #77](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46339706464), success |
| CI intermedio | [Calidad #72](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46327155342) y [#69](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46322907189), success |

### Seguimiento actualizado

| Hallazgo | Estado al 30 de noviembre |
|---|---|
| AC-01 | Consolidación y trazabilidad implementadas. CI general favorable; falta verificar captura y publicación automáticas posteriores al cambio mediante evidencia específica. |
| AC-02 | Advertencia de promedio provisional implementada; persiste la limitación de cobertura mensual. |
| AC-03 | Producto Oro oficial versionado; falta acreditar reproducción integral independiente y publicación automática posterior al cambio. |
| AC-04 | Cron diario configurado; cumplimiento real y disponibilidad de 14 días pendientes. |
| AC-05 | Variables censales municipales incorporadas; CI general favorable. Reproducción integral independiente pendiente. |
| AC-06 | Umbral del 60 % superado. Se documentan los dos timeouts locales con cobertura y la repetición aislada satisfactoria; CI #77 exitoso. |
| AC-07 | Los cinco errores históricos de `e3/` ya no aparecen en Ruff local. Falta confirmar el alcance exacto del workflow y la eliminación de cualquier exclusión temporal. |
| AC-08 | Controles incorporados y CI general favorable; resultados históricos de seguridad limitados al alcance revisado. |
| AC-09 | Inventario y referencias verificados en la intervención inicial; automatización integral de hashes y rutas pendiente de confirmación. |
| AC-10 | Actualización documental en curso; se conservan pendientes externos y limitaciones. |

La ejecución de captura #70 fue exitosa, pero su commit `8a89d91` precede a las correcciones de auditoría; no acredita por sí sola la publicación automática del pipeline corregido.

No se declara el cierre independiente de todos los hallazgos ni la acreditación del Sello TDL. El estado general permanece como **Solicitud pendiente**. La revisión del equipo auditor externo sobre E3 y el enlace público del tablero aún no se han confirmado.

## Seguimiento posterior a la captura #72

La [corrida #72](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46863426317)
del 2 de diciembre terminó correctamente y el
[commit e6b7137](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/e6b71378663f15d852fcc9712609099d89d2110e)
publicó el nuevo Oro. La [bitácora](../../logs/pipeline_ejecuciones.csv) registra
565 filas válidas y cero rechazos. Esto atiende la evidencia de publicación
automática pendiente en AC-01. Para AC-04, se acredita una ejecución posterior
exitosa. La disponibilidad de 14 días y la comprobación del despliegue público
requieren su propia evidencia.
