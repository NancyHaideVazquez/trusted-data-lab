# Datasheet for Datasets — TRUSTED DATA LAB

**Dataset:** Observatorio de indicadores económicos asociados al contexto de vivienda
**Versión:** E3 — 28 de noviembre de 2026
**Formato:** CSV (UTF-8)
**Archivo:** `data/publicacion/observatorio_e3.csv`
**Responsables:** Equipo TRUSTED DATA LAB — David Cuevas Farías y Nancy Haide Vázquez Ávalos

## 1. Motivación

El conjunto de datos se desarrolló como parte del proyecto integrador TRUSTED DATA LAB, orientado al análisis de indicadores económicos relevantes para comprender el contexto financiero y de precios asociado al sector vivienda.

Su propósito es facilitar la consulta, comparación temporal y análisis reproducible de dos indicadores oficiales publicados por INEGI y Banco de México.

El dataset no representa precios de viviendas, rentas ni mediciones municipales de Colima.

## 2. Composición del dataset

El archivo contiene **564 registros mensuales y ocho columnas**, distribuidos de la siguiente manera:

| Fuente | Serie | Observaciones | Periodo |
|---|---|---:|---|
| INEGI | 910402 | 183 | 2011-08 a 2026-10 |
| Banco de México | SF43783 | 381 | 1995-03 a 2026-11 |

### Diccionario de variables

| Columna | Descripción |
|---|---|
| `periodo` | Mes de referencia de la observación, en formato AAAA-MM |
| `fuente` | Institución de procedencia |
| `serie_id` | Identificador de la serie oficial |
| `indicador` | Denominación del indicador |
| `valor` | Valor numérico publicado o procesado |
| `unidad` | Unidad de medida del indicador |
| `metodo` | Tratamiento aplicado al valor |
| `cobertura` | Ámbito geográfico de referencia |

### Indicadores

**INEGI — Serie 910402:** inflación mensual, expresada en porcentaje; se conserva el valor mensual original.

**Banco de México — Serie SF43783:** TIIE a 28 días, expresada como porcentaje anual; las observaciones diarias válidas se agregan mediante promedio mensual.

Ambas series tienen cobertura nacional y representan conceptos económicos diferentes. No deben interpretarse como si midieran la misma variable.

## 3. Proceso de recolección

La información procede de fuentes institucionales oficiales:

- Instituto Nacional de Estadística y Geografía (INEGI): https://www.inegi.org.mx/
- Banco de México, Sistema de Información Económica: https://www.banxico.org.mx/Sie/

Los datos se obtuvieron mediante los extractores desarrollados durante las etapas anteriores del proyecto.

Las capturas originales se conservan en la capa Bronce, mientras que las versiones procesadas se almacenan en Plata y Oro.

El dataset E3 corresponde a una copia de la capa Oro verificada el 28 de noviembre de 2026.

## 4. Preprocesamiento y limpieza

El procesamiento incluye lectura de las capturas históricas, identificación de registros no numéricos, detección de valores atípicos, normalización de tipos, agregación temporal cuando corresponde y validación automática.

Para Banxico se identificaron 200 observaciones no numéricas en la entrada histórica. Estas no se interpretaron como tasas de interés iguales a cero.

La serie diaria de Banxico se redujo a promedios mensuales. Los valores atípicos se identificaron durante la limpieza sin eliminarlos automáticamente.

Las fuentes se incorporan a un esquema común, conservando sus identificadores, unidades, cobertura y métodos de procesamiento.

## 5. Calidad e integridad

La versión publicada presenta:

| Indicador de calidad | Resultado |
|---|---:|
| Registros totales | 564 |
| Columnas | 8 |
| Campos faltantes | 0 |
| Duplicados por periodo, fuente y serie | 0 |
| Completitud de campos | 100 % |
| Correos electrónicos detectados | 0 |
| Registros válidos en la ejecución verificada del pipeline | 564 |
| Registros rechazados en esa ejecución | 0 |

**SHA-256 del archivo publicado:**

`C579C324ED9B4507CE6755A3B9DA5F1625A83566D8531C36C5561CE64F865103`

Este identificador permite comprobar que la copia publicada es idéntica al archivo Oro verificado.

La ausencia de valores faltantes no garantiza por sí sola la exactitud económica de todas las observaciones.

## 6. Usos recomendados

El conjunto puede utilizarse para el análisis histórico de indicadores económicos, visualización de tendencias nacionales, ejercicios de estadística descriptiva, análisis de series temporales y desarrollo de tableros educativos.

También puede servir como una fuente contextual para investigaciones económicas sobre vivienda, siempre que se incorporen otras variables específicas del mercado inmobiliario.

## 7. Usos no recomendados

No debe utilizarse para:

- Estimar directamente precios de viviendas o terrenos.
- Afirmar que la inflación o la TIIE representan valores específicos de Colima.
- Calcular rentas municipales sin incorporar información territorial adicional.
- Establecer relaciones causales entre ambas series únicamente por coincidencia temporal.
- Tomar decisiones de crédito o inversión sin análisis complementarios.

## 8. Sesgos y limitaciones

Las observaciones corresponden a dos series nacionales con periodos históricos diferentes.

La agregación mensual de Banxico simplifica la variabilidad diaria. La información puede ser revisada o actualizada posteriormente por las instituciones responsables.

Aunque el observatorio se orienta al sector vivienda de Colima, este dataset específico contiene indicadores económicos nacionales y no información directa de viviendas individuales.

## 9. Privacidad

El dataset contiene indicadores económicos agregados y no incluye columnas destinadas a almacenar nombres, domicilios, teléfonos, correos electrónicos ni identificadores personales.

La revisión automatizada identificó cero correos electrónicos y la estructura contiene únicamente ocho variables de indicadores económicos.

No se incorporaron respuestas de entrevistas ni datos de contacto de los extractores al archivo publicado.

## 10. Licencia y condiciones de reutilización

El conjunto de datos `observatorio_e3.csv` contiene información de dos instituciones públicas, procesada y organizada por el equipo TRUSTED DATA LAB.

**Licencia de las aportaciones originales del equipo:** Creative Commons Atribución 4.0 Internacional (CC BY 4.0).

https://creativecommons.org/licenses/by/4.0/

Esta licencia se aplica a la documentación original, al diccionario de datos y a las aportaciones propias de organización y transformación sobre las que el equipo posea derechos. No sustituye las condiciones de reutilización de la información original.

**Información del INEGI:** sujeta a los Términos de Libre Uso de la Información del INEGI, con reconocimiento de la institución como fuente.

https://www.inegi.org.mx/inegi/terminos.html

**Información del Banco de México:** reutilizada conforme a las políticas oficiales de reproducción y utilización de información, reconociendo al Banco de México y su dirección web.

https://www.banxico.org.mx/footer-es/salvedad-politicas-uso-banco-.html

**Atribución sugerida:**

Datos originales: Instituto Nacional de Estadística y Geografía (INEGI), serie 910402, y Banco de México (SIE), serie SF43783. Procesamiento y organización: TRUSTED DATA LAB, 2026.

El proyecto es académico e independiente. No cuenta con patrocinio, certificación ni respaldo institucional del INEGI o del Banco de México.

La licencia CC BY 4.0 del trabajo propio no implica que las instituciones de origen hayan adoptado dicha licencia.

## 11. Mantenimiento y reproducibilidad

El archivo publicado constituye una versión identificable de los resultados del pipeline.

Para generar nuevas versiones debe ejecutarse nuevamente el procesamiento Bronce → Plata → Oro, comprobar las reglas de calidad y actualizar la ficha técnica cuando cambien las observaciones.

Se recomienda identificar cada nueva publicación mediante fecha, versión y checksum.

## 12. Descargo de responsabilidad

TRUSTED DATA LAB es un proyecto académico independiente. No constituye una publicación oficial del INEGI ni del Banco de México, y ambas instituciones conservan los derechos y condiciones correspondientes a su información.

## 13. Fundamentación técnica de las fuentes

Actualización documental: 2 de diciembre de 2026.
Sesiones 54 y 55 de Ingeniería de Datos.

### 13.1. INEGI — Serie 910402

- Justificación: fuente oficial que permite analizar
  el comportamiento de la inflación mensual.
- Formato de respuesta: JSON.
- Frecuencia de actualización: mensual.
- Autenticación: token de acceso a la API.
- Cobertura: nacional.
- Transformaciones: normalización de fechas,
  conversión numérica y validación de registros.
- Limitaciones: posibles revisiones históricas,
  disponibilidad del servicio y ausencia de
  precios inmobiliarios municipales.

### 13.2. Banco de México — Serie SF43783

- Justificación: fuente oficial para analizar el
  contexto financiero mediante la TIIE a 28 días.
- Formato de respuesta: JSON.
- Frecuencia: diaria en días hábiles.
- Autenticación: token de acceso a la API SIE.
- Cobertura: nacional.
- Transformaciones: exclusión de observaciones
  no numéricas, normalización de fechas y
  cálculo de promedios mensuales.
- Limitaciones: pérdida de variabilidad diaria
  al realizar la agregación mensual y dependencia
  de la disponibilidad del servicio.

### 13.3. Límites de acceso y ética

La extracción se realiza mediante APIs oficiales,
sin utilizar técnicas de scraping para evadir
restricciones de acceso.

Se respetan los términos de reutilización de
cada institución, descritos en el apartado 10.

El archivo robots.txt se considera cuando
corresponde al acceso automatizado de páginas web.
Las consultas mediante APIs se rigen por sus
propias condiciones de servicio.

Los límites numéricos de solicitudes quedan
pendientes de confirmación documental.

Ante restricciones de acceso o indisponibilidad,
se utilizarán las capturas históricas de Bronce.

### 13.4. Seguridad y tratamiento de PII

El dataset publicado no contiene campos de
identificación personal.

No se requiere aplicar hashing o enmascaramiento
a los indicadores económicos publicados.

Las entrevistas, datos de contacto y credenciales
de acceso quedan excluidos del dataset.

### 13.5. Limitaciones territoriales

El análisis territorial complementario utiliza
información del Censo 2020, cuya antigüedad
limita la representación de las condiciones
actuales de vivienda.

Los indicadores económicos nacionales no
representan precios de viviendas ni rentas
específicas de Colima o Villa de Álvarez.
### 13.6. Fuentes especializadas del análisis territorial

| Fuente | Estructura y uso | Transformación y limitación |
|---|---|---|
| [Censo de Población y Vivienda 2020, ITER](https://www.inegi.org.mx/programas/ccpv/2020/#datos_abiertos) | Tabla por localidad con claves geográficas y variables de vivienda. Aporta seis indicadores para comparar los diez municipios de Colima. | Se usan totales municipales oficiales y se calculan las proporciones documentadas. El año de referencia es 2020. [Variables y procesamiento](evidencia_ac05_vivienda.md). |
| [Marco Geoestadístico de INEGI](https://www.inegi.org.mx/temas/mg/) | Polígonos y claves municipales del corte de 2026. Aporta la geometría del mapa y de la unión espacial. | Se valida la geometría y se trabaja con la clave municipal. Los puntos representativos se derivan de los polígonos. [Procedencia y trazabilidad](../E2/trazabilidad.md). |

Las dos fuentes territoriales se obtienen como archivos oficiales y se
atribuyen a INEGI bajo sus condiciones institucionales. Consultar la
[declaración de ética y reutilización](../etica-datos.md). Las pausas
internas del extractor son controles del proyecto. Las cuotas oficiales
de las API de INEGI y SIE siguen sin confirmación documental. Las
condiciones específicas de redistribución de respuestas completas de
SIE siguen en revisión.
