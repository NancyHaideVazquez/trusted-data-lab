# Seguimiento de pre-auditoría — Sesiones 54 y 55

**Proyecto:** Observatorio de Vivienda y Costos de Colima.

**Equipo:** David Cuevas Farías y Nancy Haide Vázquez Ávalos.

**Fecha:** 2 de diciembre de 2026.

## 1. Antecedentes

El 29 de noviembre de 2026 se realizó una auditoría cruzada por parte del equipo Observatorio Antojo Colima, identificando cinco hallazgos mayores, cinco menores y cero críticos.

## 2. Seguimiento de los puntos de consolidación

| Criterio | Resultado |
|---|---|
| Ficha técnica y licencia | Documentadas, con fundamentación técnica complementada. |
| Optimización medida | Reducción del tiempo de ejecución del 44.54 % y del consumo de memoria del 36.09 %. |
| Pipeline funcional | Captura automática #72 exitosa el 2 de diciembre. |
| Relatoría E3 | Documentación de actividades, resultados, decisiones y evidencias disponible. |
| Seguridad y privacidad | Dataset sin campos PII y controles automatizados de seguridad. |
| Plan de contingencia | Procedimiento documentado para indisponibilidad de APIs. |

## 3. Observaciones atendidas

- Actualización automática de las capas de datos.
- Incorporación de indicadores municipales oficiales.
- Advertencias sobre promedios mensuales provisionales.
- Mejoras de trazabilidad y seguridad.
- Cobertura de pruebas superior al umbral del 60 %.
- Complementación de la ficha técnica y documentación de contingencia.

## 4. Evidencias

- [Auditoría cruzada original](auditoria-cruzada-observatorio-vivienda.md).
- [Cierre de auditoría](cierre_auditoria.md).
- [Ficha técnica](datasheet.md).
- [Optimización medida](optimizacion.md).
- [Plan de contingencia](plan_contingencia.md).
- [Captura automática #72](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46863426317).
- [CI #80](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46502700508).

## 5. Pendientes

Confirmar los límites de solicitudes de las APIs, verificar el despliegue público y acreditar la reproducción independiente de E3. La prueba local de contingencia está documentada.

Este documento constituye un seguimiento interno de la auditoría del 29 de noviembre. La revisión cruzada del 2 de diciembre se registra en el apartado siguiente.

## 6. Preauditoría express recibida el 2 de diciembre

Antojo Colima revisó el commit [e6b7137](https://github.com/NancyHaideVazquez/trusted-data-lab/commit/e6b71378663f15d852fcc9712609099d89d2110e).
Verificó 564 filas y ocho columnas en la publicación E3, sin vacíos ni
claves duplicadas, con el checksum documentado. Recalculó los promedios
de optimización y verificó las ejecuciones públicas de Actions.

| Observación | Atención y estado |
|---|---|
| Completar fuentes especializadas y aclarar límites y licencia | La [ficha técnica](datasheet.md#136-fuentes-especializadas-del-análisis-territorial) enlaza las fuentes territoriales y distingue las pausas internas de las cuotas oficiales aún sin confirmar. La redistribución de respuestas completas de SIE sigue en revisión. |
| Registrar versiones, fallos y calidad de la medición | La [metodología](optimizacion.md) vincula las versiones de código y explica el nuevo registro por réplica. El CSV histórico se conserva como evidencia del experimento original. |
| Verificar la salida y documentar contingencia | La [captura #72](https://github.com/NancyHaideVazquez/trusted-data-lab/actions/runs/46863426317) acredita el pipeline y su publicación. El [Plan B](plan_contingencia.md) documenta el procedimiento local. La actualización del despliegue público requiere evidencia directa. |
| Enlazar commits y actualizar el cierre | La [relatoría](../relatoria-E3.md) contiene enlaces directos y el [cierre](cierre_auditoria.md) registra la corrida posterior a la auditoría. |
