# E3 — Calidad del proceso y retrospectiva PSP

## 1. Información general

| Elemento | Descripción |
|---|---|
| Proyecto | Trusted Data Lab |
| Observatorio | Vivienda y Costos de Colima |
| Etapa | E3 |
| Actividad | D03 |
| Materia | Calidad en los Sistemas de Información |
| Integrantes | David Cuevas Farías y Nancy Haide Vázquez Ávalos |
| Fecha | 29 de noviembre de 2026 |
| Referencia técnica | Commit 301bb44 |

## 2. Objetivo

Evaluar las prácticas de desarrollo, gestión y aseguramiento
de calidad del observatorio mediante MoProSoft y CMMI,
comparar modelos de calidad y analizar la evolución del
proceso personal de los integrantes desde E0 hasta E3.

La evaluación tiene fines académicos y no constituye
una certificación ni una evaluación oficial de madurez.

## 3. Metodología de evaluación

Se utiliza una escala interna de tres estados:

| Valor | Estado | Criterio |
|---:|---|---|
| 0 | Sin evidencia | No se demuestra la práctica |
| 1 | Parcial | Existe evidencia insuficiente o incompleta |
| 2 | Evidenciado | Existe evidencia dentro del alcance evaluado |

Esta escala no equivale a los niveles oficiales de capacidad
de MoProSoft, CMMI o ISO/IEC 33020.

La evaluación considera documentos, código, pruebas,
registros PSP, resultados de auditorías y control de versiones.

## 4. Evaluación de MoProSoft

MoProSoft es un modelo mexicano orientado a la mejora
de los procesos de desarrollo y mantenimiento de software.

Organiza sus nueve procesos en tres categorías:
Alta Dirección, Gerencia y Operación.

### 4.1 Alta Dirección

| Proceso | Evidencia | Estado | Brecha |
|---|---|---|---|
| Gestión de Negocio | Propuesta E0 y objetivos del observatorio | Parcial | Formalizar objetivos medibles y seguimiento |

### 4.2 Gerencia

| Proceso | Evidencia | Estado | Brecha |
|---|---|---|---|
| Gestión de Procesos | Plan SQA | Parcial | Aprobación y actualización formal |
| Gestión de Proyectos | Entregas E0-E3 y relatorías | Parcial | Estimaciones previas y seguimiento de desviaciones |
| Gestión de Recursos | Dependencias, herramientas y PSP | Parcial | Planificación explícita de recursos |
| Recursos Humanos y Ambiente de Trabajo | Distribución de responsabilidades | Parcial | Documentar competencias y necesidades de formación |
| Bienes, Servicios e Infraestructura | GitHub, Python y automatización | Evidenciado | Formalizar mantenimiento y contingencias |
| Conocimiento de la Organización | Documentación técnica versionada | Evidenciado | Consolidar lecciones aprendidas |

### 4.3 Operación

| Proceso | Evidencia | Estado | Brecha |
|---|---|---|---|
| Administración de Proyectos Específicos | Ramas, commits, entregables y pruebas | Parcial | Cierre documentado de requisitos y revisiones |
| Desarrollo y Mantenimiento de Software | Pipeline, módulos estadísticos y tablero | Evidenciado | Ampliar pruebas de componentes críticos |

### 4.4 Resultado de la evaluación

| Estado | Procesos |
|---|---:|
| Evidenciados | 3 |
| Parciales | 6 |
| Sin evidencia | 0 |
| Total | 9 |

La puntuación interna obtenida es 12 de 18 puntos posibles.

Este resultado expresa únicamente el grado de evidencia
según la escala académica adoptada. No representa un
nivel oficial de capacidad o madurez.

## 5. Evaluación de CMMI

CMMI proporciona prácticas para mejorar la capacidad,
el desempeño y la madurez de los procesos.

Se seleccionaron áreas de evaluación pertinentes al
alcance académico del observatorio.

| Área evaluada | Evidencia | Estado | Mejora necesaria |
|---|---|---|---|
| Planeación | Propuesta E0 y plan SQA | Parcial | Estimaciones previas verificables |
| Gestión de requisitos | 14 requisitos funcionales y 9 no funcionales | Parcial | Actualizar estados de aceptación |
| Gestión de configuración | Git, ramas, commits y etiquetas | Evidenciado | Formalizar control de cambios |
| Verificación y validación | Pruebas automatizadas y diagnósticos | Evidenciado | Validación independiente |
| Medición del desempeño | PSP, cobertura y experimentos | Parcial | Mejorar completitud de mediciones |
| Aseguramiento de calidad | Ruff, SQA y workflows | Parcial | Confirmar ejecución y revisión cruzada |
| Análisis y resolución causal | Registros de defectos | Parcial | Documentar causas y prevención |
| Gestión de riesgos | Plan SQA y auditorías | Parcial | Seguimiento sistemático de riesgos |

### 5.1 Resultado interno

| Estado | Áreas |
|---|---:|
| Evidenciadas | 2 |
| Parciales | 6 |
| Sin evidencia | 0 |
| Total | 8 |

La puntuación interna es 10 de 16 puntos posibles.

No se asigna un nivel oficial de madurez CMMI.
La evaluación utiliza áreas seleccionadas y no todas
las prácticas exigidas por el modelo completo.

## 6. Comparación de modelos de calidad

| Modelo | Enfoque | Alcance | Aplicación en TDL |
|---|---|---|---|
| ISO 9001 | Sistema de gestión de calidad | Organización | SQA, riesgos y mejora continua |
| MoProSoft | Procesos de software | Organización y proyectos | Gestión, operación y documentación |
| SPICE / ISO/IEC 33000 | Evaluación de capacidad | Procesos | Identificación de evidencias y brechas |
| CMMI | Mejora de capacidad y desempeño | Organización y procesos | Planeación, configuración y calidad |
| PSP | Proceso personal | Individuo | Registro de tiempos y defectos |
| TSP | Proceso de equipo | Equipo de desarrollo | Coordinación, responsabilidades y calidad |

SPICE se relaciona históricamente con la familia ISO/IEC 15504.
La familia ISO/IEC 33000 proporciona referencias posteriores
para la evaluación de procesos.

ISO/IEC 33020:2019 establece un marco de medición para
evaluar la capacidad de los procesos.

PSP y TSP complementan las prácticas organizacionales
mediante la medición personal y el trabajo coordinado.

Las evaluaciones ISO/IEC 25010 y 25012 realizadas en E2
complementan estos modelos al considerar la calidad
del producto de software y la calidad de los datos.

## 7. Retrospectiva PSP E0-E3

### 7.1 Fuente de información

Se analizaron los registros personales del repositorio:

- [Tiempo David](../../calidad/tiempo-david.csv)
- [Tiempo Nancy](../../calidad/tiempo-nancy.csv)
- [Defectos David](../../calidad/defectos-david.csv)
- [Defectos Nancy](../../calidad/defectos-nancy.csv)

Se conservaron los registros históricos originales.

La clasificación por etapa utiliza identificadores explícitos
en las actividades y, cuando no existen, las fechas históricas
de trabajo del proyecto.

Los resultados corresponden al corte documental del 30 de noviembre de 2026.

### 7.2 Evolución de tiempos

| Etapa | David: minutos efectivos | Nancy: minutos efectivos |
|---|---:|---:|
| E0 | 750 | 782 |
| E1 | 270 | 720 |
| E2 | 657 | 385 |
| E3 | 333 | 694 |

![Evolución del esfuerzo PSP](figuras/psp_tiempos.png)

Los tiempos efectivos incluyen duraciones obtenidas de
horarios registrados y estimaciones retrospectivas.

En E0 se identificaron 250 minutos de superposición bruta
en los registros de Nancy.

El límite inferior del tiempo efectivo derivado de estos
horarios es 532 minutos. No se conoce el tiempo efectivo
exacto porque no se conoce la ubicación de las interrupciones
dentro de los intervalos superpuestos.

### 7.3 Tiempos estimados y horarios registrados

| Integrante | Etapa | Minutos por horario | Minutos estimados |
|---|---|---:|---:|
| David | E0 | 750 | 0 |
| David | E1 | 270 | 0 |
| David | E2 | 270 | 387 |
| David | E3 | 0 | 333 |
| Nancy | E0 | 782 | 0 |
| Nancy | E1 | 720 | 0 |
| Nancy | E2 | 5 | 380 |
| Nancy | E3 | 694 | 0 |

No se dispone de una serie histórica suficiente de
estimaciones realizadas antes de comenzar cada actividad
y sus correspondientes tiempos reales.

Por tanto, no puede calcularse válidamente el error de
estimación ni la desviación del esfuerzo planificado.

Las estimaciones retrospectivas no se consideran
estimaciones previas de planificación.

Como acción de mejora se propone registrar:

- Tiempo previsto antes de comenzar.
- Hora de inicio y finalización.
- Interrupciones.
- Tiempo efectivo real.
- Diferencia entre tiempo previsto y real.
- Causa de la desviación.

### 7.4 Descansos y atribución del esfuerzo

| Etapa | David: descansos | Nancy: descansos |
|---|---:|---:|
| E0 | 0 | 155 |
| E1 | 0 | 50 |
| E2 | 105 | 60 |
| E3 | 57 | 15 |

Se excluyeron del esfuerzo personal de Nancy 75 minutos
de actividades E2 identificadas como realizadas por David
en apoyo a la integrante.

Estos minutos no se sumaron nuevamente al tiempo de David,
para evitar duplicar actividades ya consideradas.

La ausencia de descansos registrados no demuestra
que no hayan existido interrupciones.

### 7.5 Evolución de defectos

| Etapa | David | Nancy | Registrados | Eliminación registrada |
|---|---:|---:|---:|---:|
| E0 | 5 | 11 | 16 | 16 |
| E1 | 0 | 10 | 10 | 9 |
| E2 | 6 | 2 | 8 | 8 |
| E3 | 4 | 12 | 16 | 16 |
| Total | 15 | 35 | 50 | 49 |

![Evolución de defectos](figuras/psp_defectos.png)

De los 50 registros acumulados, 49 contienen una fase
de eliminación registrada, equivalente al 98 %.

La ausencia de defectos registrados por David en E1
no demuestra que no hayan existido problemas.

El defecto 21 de Nancy corresponde a una limitación
estadística de autocorrelación residual que permanece
documentada sin afirmar que fue solucionada.

El indicador de eliminación registrada no equivale
a una auditoría de todos los defectos del producto.

### 7.6 Defectos introducidos y eliminados por fase

Se normalizaron los nombres de las fases para comparar
los registros de ambos integrantes.

Las fases incluyen código, configuración, documentación,
integración, investigación, análisis, revisión y pruebas.

| Fase de eliminación | David | Nancy |
|---|---:|---:|
| Revisión | 6 | 1 |
| Pruebas | 8 | 24 |
| Otras fases con eliminación registrada | 1 | 9 |
| Sin eliminación registrada | 0 | 1 |

El detalle por integrante, etapa y combinación de fases
se conserva en el reporte:

[Defectos por fase](../../data/reportes/e3_psp_fases.csv).

La fase de introducción identifica el tipo de actividad
asociada al defecto y no demuestra necesariamente quién
introdujo originalmente el problema.

### 7.7 Proporción de eliminación durante revisión

Se utiliza el indicador descriptivo:

    Defectos eliminados en revisión
    / Defectos con eliminación registrada * 100

| Etapa | David | Nancy |
|---|---:|---:|
| E0 | 40.00 % | 9.09 % |
| E1 | No disponible | 0.00 % |
| E2 | 33.33 % | 0.00 % |
| E3 | 50.00 % | 0.00 % |

![Proporción de eliminación en revisión](figuras/psp_revision.png)

En E3, dos de los cuatro defectos registrados por David
fueron eliminados durante revisión.

Este indicador describe la distribución de las correcciones
registradas. No mide por sí solo el rendimiento completo
de una revisión ni todos los defectos que escaparon de ella.

Para una medición más completa se necesitarían registros
de defectos presentes antes de cada revisión, defectos
detectados posteriormente y tiempos exclusivos de revisión.

### 7.8 Tiempo de corrección

| Etapa | David: promedio | Nancy: promedio |
|---|---:|---:|
| E0 | 18.00 min | 28.18 min |
| E1 | No disponible | 11.44 min |
| E2 | 25.00 min | 20.00 min |
| E3 | No disponible | No disponible |

![Tiempo de corrección](figuras/psp_correccion.png)

Los promedios consideran únicamente defectos con
eliminación registrada y duración conocida.

En Nancy E1 se excluyeron del promedio cinco minutos
dedicados al defecto sin eliminación registrada.

No se imputaron tiempos desconocidos de corrección.

De los 49 defectos con eliminación registrada, 29 poseen
una duración conocida. Los veinte restantes no se utilizan
para calcular promedios de corrección.

### 7.9 Interpretación de la evolución

La evolución del proyecto muestra una ampliación de las
prácticas de validación, documentación y automatización.

E0 se concentró en preparación del repositorio, fuentes
de datos y captura automatizada.

E1 incorporó limpieza, integración, análisis estadístico,
puertas de calidad, pruebas y documentación SQA.

E2 amplió el procesamiento geoespacial, los experimentos
estadísticos y las evaluaciones ISO/IEC 25010 y 25012.

E3 incorporó optimización, publicación documentada,
PCA, MANOVA y mejoras del observatorio.

La variación del número de defectos registrados por etapa
no demuestra por sí sola una mejora o deterioro de la calidad.

En E3 se registraron 16 defectos, en un contexto de ampliación
de pruebas, auditoría cruzada e integración de correcciones.

Las etapas tienen diferentes alcances, esfuerzos y niveles
de completitud del registro PSP.

## 8. Evolución de las evidencias técnicas

| Indicador | Resultado documentado |
|---|---|
| E1: validación inicial | 85 pruebas aprobadas |
| E1: cobertura inicial | 54 % |
| E2: validación inicial de calidad | 145 pruebas aprobadas |
| E3: validación inicial de Nancy | 207 pruebas aprobadas |
| E3: cobertura comparable inicial | 65 % |
| E3: validación estadística y tablero | 249 pruebas aprobadas |
| E3: cobertura comparable con 249 pruebas | 65 % |
| E3: cobertura ampliada con 249 pruebas | 62 % |
| E3: cobertura del tablero | 92 % |
| E3: cobertura MANOVA | 79 % |
| E3: cobertura PCA | 53 % |
| E3: validación con retrospectiva PSP | 259 pruebas aprobadas |
| E3: revisión estática | Ruff sin errores |

Las mediciones históricas de cobertura no siempre tienen
el mismo alcance y no deben compararse directamente.

El 65 % comparable corresponde a src y pipeline.

El 62 % ampliado corresponde a src, pipeline, e3 y tablero.

Ambos porcentajes fueron obtenidos con 249 pruebas,
antes de incorporar las pruebas y programas PSP.

Las 259 pruebas aprobadas corresponden a una validación
posterior sin una nueva medición de cobertura.

### 8.1 Seguridad y reproducibilidad

La auditoría Gitleaks documentada por Nancy examinó
140 commits y no encontró posibles secretos.

Su alcance corresponde a la rama e3nancy y al
commit de referencia 6d6f386.

La reproducción en entorno limpio documentada en E3
obtuvo 207 pruebas aprobadas y conservó 564 registros
económicos durante el procesamiento E2.

También verificó diez asignaciones espaciales correctas.

Esta reproducción no constituye una validación independiente
por otro integrante o evaluador.

Las verificaciones deberán actualizarse sobre la versión
integrada de la entrega final.

## 9. Brechas y plan de mejora

| ID | Brecha | Acción propuesta | Responsable | Criterio de aceptación |
|---|---|---|---|---|
| M01 | Estimaciones previas insuficientes | Registrar esfuerzo previsto y real | Ambos | Actividades con mediciones emparejadas |
| M02 | Horarios superpuestos | Validar intervalos PSP | Ambos | Registros sin superposición injustificada |
| M03 | Duraciones desconocidas | Registrar tiempos exclusivos de corrección | Ambos | Nuevos defectos con duración o justificación |
| M04 | Revisión cruzada pendiente | Revisar los productos del otro integrante | Ambos | Evidencia fechada de revisión |
| M05 | Reproducibilidad independiente | Reproducir desde un clon limpio | Otro integrante o evaluador | Resultados comparables documentados |
| M06 | Cobertura desigual | Agregar pruebas de componentes críticos | Ambos | Reporte de cobertura actualizado |
| M07 | SQA pendiente de aprobación | Actualizar y aprobar el plan | Ambos | Aprobación documentada |
| M08 | Requisitos históricos pendientes | Revisar matriz y criterios de aceptación | Ambos | Estados respaldados por evidencias |
| M09 | Seguridad del historial integrado | Repetir auditoría sobre versión final | Ambos | Resultado y commit evaluado |
| M10 | Limitaciones estadísticas | Mantener diagnósticos y restricciones de interpretación | David | Documentación coherente con los resultados |

Las acciones anteriores son propuestas de mejora.
No se consideran ejecutadas hasta contar con evidencia.

## 10. Evidencias y reproducibilidad

### 10.1 Documentación histórica

- [Propuesta E0](../E0/propuesta.md)
- [Relatoría E0](../E0/relatoria-E0.md)
- [Plan SQA](../E1/plan_sqa.md)
- [Matriz de requisitos](../E1/matriz_requerimientos.md)
- [Relatoría E1](../relatoria-E1.md)
- [Entrega E2](../E2/ENTREGA.md)
- [Relatoría E2](../relatoria-E2.md)
- [Antecedentes normativos](../E2/calidad/antecedentes_normativos.md)
- [Evaluación ISO 25010](../E2/calidad/iso25010.md)
- [Evaluación ISO 25012](../E2/calidad/iso25012.md)

### 10.2 Evidencias E3

- [Estadística multivariada](estadistica.md)
- [Optimización](optimizacion.md)
- [Datasheet](datasheet.md)
- [Auditoría de secretos](auditoria_secretos.md)
- [Reproducibilidad](reproducibilidad.md)
- [Cobertura comparable](evidencia_cobertura_base.txt)
- [Cobertura ampliada](evidencia_cobertura_ampliada.txt)

### 10.3 Reportes PSP

- [Resumen de tiempos](../../data/reportes/e3_psp_tiempos.csv)
- [Registro consolidado de defectos](../../data/reportes/e3_psp_defectos.csv)
- [Resumen de revisión](../../data/reportes/e3_psp_revision.csv)
- [Defectos por fase](../../data/reportes/e3_psp_fases.csv)

### 10.4 Código y ejecución

- [Retrospectiva PSP](../../e3/retrospectiva_psp.py)
- [Generador de gráficas PSP](../../e3/graficas_psp.py)
- [Pruebas PSP](../../tests/test_psp_e3.py)

Comandos de reproducción:

    python -m e3.retrospectiva_psp
    python -m e3.graficas_psp
    python -m pytest tests/test_psp_e3.py -q
    python -m ruff check src tests tablero e3
    python -m pytest -q

Validación local del 29 de noviembre de 2026:

- Diez pruebas PSP aprobadas.
- 259 pruebas generales aprobadas.
- Ruff sin errores.
- Cuatro reportes CSV generados.
- Cuatro evidencias gráficas generadas.

## 11. Conclusión

Trusted Data Lab presenta evidencias de prácticas de gestión
de configuración, desarrollo, validación automatizada,
documentación y medición del proceso.

MoProSoft y CMMI permitieron identificar fortalezas y brechas
sin atribuir al proyecto niveles oficiales de madurez.

La retrospectiva PSP permitió reconocer la importancia
de registrar tiempos y defectos de forma consistente.

También permitió identificar limitaciones en la planificación,
las superposiciones de horarios, la atribución del esfuerzo
y los tiempos de corrección desconocidos.

Se propone fortalecer las estimaciones previas, las
revisiones cruzadas y la reproducibilidad independiente
como acciones prioritarias para futuras etapas.

## 12. Referencias

1. UNAM. Aportes de México a la Ingeniería de Software.
   https://ciencia.unam.mx/leer/147/Aportes_de_Mexico_a_la_Ingenieria_de_Software

2. ISACA. CMMI Model Quick Reference Guide.
   https://www.isaca.org/resources/reference-guide/cmmi-model-quick-reference-guide

3. ISO/IEC 33020:2019. Process measurement framework
   for assessment of process capability.
   https://www.iso.org/standard/78526.html

4. Humphrey, W. S. (2000). The Personal Software Process (PSP).
   Software Engineering Institute, Carnegie Mellon University.
   https://www.sei.cmu.edu/library/the-personal-software-process-psp/

5. Humphrey, W. S. (2000). The Team Software Process (TSP).
   Software Engineering Institute, Carnegie Mellon University.
   https://www.sei.cmu.edu/library/the-team-software-process-tsp/

6. Trusted Data Lab. Antecedentes normativos E2.
   ../E2/calidad/antecedentes_normativos.md

## 13. Uso de inteligencia artificial

Se utilizó ChatGPT como apoyo para estructurar la evaluación,
programar el procesamiento PSP, elaborar pruebas y organizar
la documentación.

Las mediciones proceden de registros del proyecto y
ejecuciones locales de los integrantes.

No se inventaron tiempos de corrección ni estimaciones
previas de planificación.

Las evaluaciones y conclusiones requieren revisión
y aprobación final del equipo.