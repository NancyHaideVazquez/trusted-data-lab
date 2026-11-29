# E3 — Evidencia de reproducibilidad en entorno limpio

## 1. Objetivo

Verificar que los componentes principales de Trusted Data Lab puedan instalarse, probarse y ejecutarse desde una copia nueva del repositorio, sin depender del entorno virtual utilizado durante el desarrollo.

Esta verificación corresponde a una reproducción en entorno limpio realizada por la integrante responsable del desarrollo. No constituye una validación independiente por parte de otro integrante.

## 2. Entorno de reproducción

| Elemento | Configuración |
|---|---|
| Sistema operativo | Windows |
| Repositorio | `NancyHaideVazquez/trusted-data-lab` |
| Rama | `e3nancy` |
| Commit evaluado | `4833e29` |
| Python | 3.12.10 |
| Pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| Entorno virtual | `.venv` creado desde cero |
| Carpeta de reproducción | `Videos/Prueba_Reproducibilidad_TDL/trusted-data-lab` |

La reproducción se realizó en una carpeta separada del directorio original de desarrollo.

## 3. Instalación y dependencias

Se clonó el repositorio y se creó un nuevo entorno virtual con Python 3.12.

Las dependencias se instalaron mediante `requirements.txt` y posteriormente se ejecutó:

```powershell
.\.venv\Scripts\python.exe -m pip check
```

Resultado:

```text
No broken requirements found.
```

No se necesitaron tokens de INEGI ni Banxico para las verificaciones realizadas.

## 4. Pruebas automatizadas y cobertura

Comando utilizado:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ --cov=src --cov=pipeline --cov-report=term-missing
```

Resultados obtenidos:

| Indicador | Resultado |
|---|---:|
| Pruebas recolectadas | 207 |
| Pruebas aprobadas | 207 |
| Pruebas fallidas | 0 |
| Sentencias analizadas | 2472 |
| Sentencias cubiertas | 1611 |
| Sentencias sin cubrir | 861 |
| Cobertura global | **65 %** |
| Duración de las pruebas | 41.33 segundos |

Se reprodujo el mismo número de pruebas aprobadas y el mismo porcentaje de cobertura que en el entorno original de desarrollo, donde se utilizó Python 3.14.3.

El resultado supera el requisito mínimo del 60 % de cobertura establecido para el Sello TDL.

## 5. Reproducción del procesamiento

### 5.1. Integración E2

Comando:

```powershell
.\.venv\Scripts\python.exe -m src.ejecutar_integracion
```

Resultados:

| Indicador | Resultado |
|---|---:|
| Registros INEGI | 183 |
| Registros Banxico | 381 |
| Registros integrados | 564 |
| Columnas generadas | 11 |

Archivo generado: `data/plata/integracion_mensual_e2.csv`.

La ejecución finalizó correctamente y las comprobaciones internas de trazabilidad fueron satisfactorias.

### 5.2. Generación de Oro E2

Comando:

```powershell
.\.venv\Scripts\python.exe -m src.ejecutar_oro_e2
```

Resultados:

| Indicador | Resultado |
|---|---:|
| Registros Plata | 564 |
| Registros Oro | 564 |
| Valores conservados | 564 |
| Columnas Oro | 10 |

Archivo generado: `data/oro/indicadores_mensuales_e2.csv`.

La ejecución confirmó la conservación de registros y valores durante la preparación de la capa Oro.

### 5.3. Unión espacial

Comando:

```powershell
.\.venv\Scripts\python.exe -m src.union_espacial
```

Resultados:

| Indicador | Resultado |
|---|---:|
| Puntos procesados | 10 |
| Asignaciones correctas | 10 |
| Puntos sin municipio | 0 |

Archivo generado: `data/reportes/union_espacial_municipios_e2.csv`.

Se verificó la asignación correcta de los diez municipios de Colima, incluidos Colima y Villa de Álvarez.

## 6. Alcance y limitaciones

La verificación confirma la instalación, las pruebas automatizadas y la regeneración de los productos E2 seleccionados desde un clon limpio.

No se realizó una nueva extracción de las APIs, ni se reprodujeron todos los análisis estadísticos y productos multivariados E3.

La prueba fue efectuada por la misma integrante del proyecto, utilizando una carpeta y un entorno virtual independientes. Por tanto, una validación por otro integrante o evaluador permanece pendiente si se requiere independencia de la persona que ejecuta.

## 7. Conclusión

La reproducción en entorno limpio fue satisfactoria: se aprobaron las 207 pruebas automatizadas, se obtuvo un 65 % de cobertura global, se conservaron los 564 registros durante el procesamiento E2 y se completaron las diez asignaciones espaciales.

Los resultados aportan evidencia verificable de que los componentes examinados pueden ejecutarse desde una instalación nueva utilizando las dependencias declaradas.

**Estado:** reproducción en entorno limpio completada; validación independiente por otra persona pendiente.