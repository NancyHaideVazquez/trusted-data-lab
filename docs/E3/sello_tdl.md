# E3 - Evaluación del Sello Trusted Data Lab

## 1. Objetivo

Evaluar seis criterios verificables para solicitar el Sello TDL.

**Estado general: Solicitud pendiente.**

## 2. Resultados preliminares

| Criterio | Resultado | Estado |
|---|---|---|
| Disponibilidad de 14 días | Capturas 13/14; pipeline 2/14 | Pendiente |
| Completitud Oro | 100 %; 3948/3948 celdas | Medido; umbral por confirmar |
| Cobertura de código | 65.03 %; mínimo 60 % | Cumple |
| Secretos | 0 detecciones en 165 commits | Cumple en historial examinado |
| Hallazgos críticos | Auditoría cruzada de E2: 0 críticos; pip-audit: 0 vulnerabilidades conocidas en dependencias examinadas | Evidencia favorable; seguimiento E3 pendiente |
| Reproducción por tercero | Reproducción en entorno limpio completada por la responsable del desarrollo en el commit `4833e29`. | Validación independiente pendiente |

## 3. Evidencias

### Disponibilidad
Fuentes: logs/capturas.csv y logs/pipeline_ejecuciones.csv.

Periodo evaluado: 17 al 30 de noviembre de 2026.
La medición cuenta días con ejecuciones exitosas registradas.
El día 30 estaba en curso al efectuar la consulta.
No acredita por sí sola el cumplimiento del cron.

### Completitud Oro
Fuente: data/oro/indicadores_mensuales.csv.

Se evaluaron siete campos obligatorios en 564 registros.
Resultado: 3948/3948 celdas completas.
La completitud no garantiza exactitud ni actualidad.

### Cobertura de código
Módulos: src y pipeline.
Resultado: 65.03 % y 264 pruebas aprobadas.
Umbral documentado: 60 %.

### Secretos
Gitleaks examinó 165 commits y no encontró secretos.
El resultado se limita al historial Git examinado.

### Hallazgos críticos
La auditoría cruzada recibida sobre E2 registró cinco hallazgos
mayores, cinco menores y cero críticos.

Por separado, pip-audit no encontró vulnerabilidades conocidas
en las dependencias evaluadas. Este resultado no sustituye
una auditoría integral del producto ni acredita por sí solo
la ausencia de hallazgos críticos en E3.

### Reproducción por tercero
La reproducción propia está documentada en
docs/E3/reproducibilidad.md.
Falta validación independiente por otra persona.

## 4. Regla de acreditación

El Sello TDL solo podrá considerarse acreditado cuando los
seis criterios cumplan sus condiciones de aceptación y
dispongan de evidencia verificable y vigente.

Mientras algún criterio permanezca pendiente, el tablero
mostrará: **Solicitud pendiente**.

## 5. Pendientes

- Confirmar el umbral formal de disponibilidad de 14 días.
- Verificar las ejecuciones programadas de GitHub Actions.
- Confirmar el umbral formal de completitud Oro.
- Obtener evidencia de reproducción por un tercero.
- Automatizar las mediciones todavía registradas manualmente.
- Verificar el enlace público real del tablero.

## 6. Conclusión

Los resultados de completitud, cobertura y seguridad son
favorables dentro de los alcances examinados. Sin embargo,
la disponibilidad y la reproducción independiente todavía
requieren evidencia adicional.

**Estado final de esta evaluación: Solicitud pendiente.**

## 7. Integración de evidencias en el tablero

La pestaña Sello TDL utiliza las siguientes fuentes:

| Criterio | Fuente | Tipo de verificación |
|---|---|---|
| Disponibilidad | logs/capturas.csv y logs/pipeline_ejecuciones.csv | Cálculo dinámico de 14 días UTC completos |
| Completitud Oro | data/oro/indicadores_mensuales.csv | Cálculo dinámico de campos obligatorios |
| Cobertura | data/reportes/cobertura_sello_tdl.json | Lectura de reporte fechado |
| Secretos | data/reportes/seguridad_sello_tdl.json | Evidencia histórica de Gitleaks |
| Hallazgos críticos | docs/E3/auditoria-cruzada-observatorio-vivienda.md y docs/E3/cierre_auditoria.md | Auditoría recibida y seguimiento de correcciones; pip-audit como evidencia complementaria |
| Reproducción por tercero | docs/E3/reproducibilidad.md | Validación independiente pendiente |

### Limitaciones

La disponibilidad mide días con ejecuciones exitosas registradas,
pero no certifica el cumplimiento de todas las ejecuciones programadas.

La cobertura corresponde a los módulos src y pipeline.
El reporte debe actualizarse cuando cambie la versión evaluada.

El reporte de seguridad contiene resultados de revisiones anteriores.
Su commit de referencia es 9120e1e y no acredita automáticamente
los cambios locales posteriores.

La reproducción independiente todavía no está acreditada.

Por estas razones, el estado general permanece como
**Solicitud pendiente**.

### Verificación local

En el commit 295d57a se ejecutaron 269 pruebas automatizadas
satisfactoriamente y Ruff finalizó sin errores.

La ejecución local con cobertura obtuvo 65.03 %, con 267 pruebas
aprobadas y dos fallos por tiempo de espera de Streamlit AppTest.
Las dos pruebas aprobaron posteriormente en una ejecución aislada
sin cobertura. No se confirmó la causa raíz de los tiempos de espera.

El workflow de calidad #77 terminó satisfactoriamente:
https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46339706464

La pestaña Sello TDL fue comprobada visualmente en Streamlit local.
La publicación y verificación del enlace público permanecen pendientes.
