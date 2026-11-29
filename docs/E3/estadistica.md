# E3 — Análisis estadístico multivariado

## 1. Información general

- Proyecto: Observatorio de Vivienda y Costos de Colima.
- Etapa: E3 — Mapa multivariado y Sello TDL.
- Responsable del análisis: David Cuevas Farías.
- Equipo: David Cuevas Farías y Nancy Haide Vázquez Ávalos.
- Fecha de ejecución: 29 de noviembre de 2026.

## 2. Objetivo

Identificar perfiles municipales de vivienda mediante el análisis
simultáneo de indicadores de infraestructura, equipamiento doméstico
y ocupación habitacional, utilizando componentes principales.

## 3. Fuente de información

Se utilizaron los Principales Resultados por Localidad (ITER)
del Censo de Población y Vivienda 2020 del INEGI, correspondientes
al estado de Colima.

- Registros originales: 1259.
- Columnas originales: 286.
- Municipios seleccionados: 10.
- Variables numéricas: 6.
- Valores faltantes en la matriz: 0.
- Año de referencia: 2020.

Se seleccionaron exclusivamente los totales municipales,
identificados mediante ENTIDAD=06, MUN distinto de 000
y LOC=0000.

Esto evita duplicar los registros al combinar los totales
municipales con las localidades que los integran.

Fuente original:

[data Bronce](../../data/bronce/inegi_iter/2020/iter_06csv20.zip)

[Metadatos y procedencia](../../data/bronce/inegi_iter/2020/metadata.json)

[Descarga oficial INEGI](https://www.inegi.org.mx/contenidos/programas/ccpv/iter/zip/iter2020/iter_06csv20.zip)

[Términos de uso](https://www.inegi.org.mx/inegi/terminos.html)

Los resultados son elaboraciones propias y no representan
conclusiones avaladas oficialmente por el INEGI.

## 4. Matriz multivariada

Cada fila representa un municipio y cada columna analítica
representa una característica de vivienda.

| Variable | Campo original | Unidad |
|---|---|---|
| agua_pct | VPH_AGUADV | Porcentaje |
| drenaje_pct | VPH_DRENAJ | Porcentaje |
| electricidad_pct | VPH_C_ELEC | Porcentaje |
| lavadora_pct | VPH_LAVAD | Porcentaje |
| internet_pct | VPH_INTER | Porcentaje |
| ocupantes_por_cuarto | PRO_OCUP_C | Personas por cuarto |

Los cinco porcentajes se calcularon dividiendo el conteo
correspondiente entre VIVPARH_CV y multiplicando por 100.

El denominador corresponde a viviendas particulares habitadas
con características captadas.

Se utilizaron porcentajes para reducir la influencia del tamaño
poblacional de cada municipio.

El promedio de ocupantes por cuarto se conservó en su unidad
original antes de la estandarización.

[Matriz municipal](../../data/reportes/e3_matriz.csv)

## 5. Correlaciones, covarianzas y estandarización

Se calcularon las matrices de correlación de Pearson y
covarianza muestral para las seis variables seleccionadas.

Posteriormente se aplicó una estandarización Z:

Z = (X - media) / desviación estándar muestral.

La desviación estándar se calculó con divisor n-1.

La estandarización evita que las diferencias de unidades
dominen la construcción de los componentes principales.

La matriz estandarizada presenta media aproximadamente cero
y desviación estándar muestral igual a uno.

Evidencias:

- [Correlaciones](../../data/reportes/e3_correlaciones.csv)
- [Covarianzas](../../data/reportes/e3_covarianzas.csv)
- [Matriz estandarizada](../../data/reportes/e3_estandarizada.csv)

## 6. Normalidad multivariada

Se aplicó el diagnóstico de Mardia mediante los estadísticos
de asimetría y curtosis multivariada.

| Indicador | Resultado |
|---|---:|
| Observaciones | 10 |
| Variables | 6 |
| Rango | 6 |
| Asimetría de Mardia | 24.690554 |
| Chi-cuadrada de asimetría | 41.150923 |
| Grados de libertad | 56 |
| Valor p de asimetría | 0.931385 |
| Curtosis de Mardia | 39.256975 |
| Estadístico Z de curtosis | -1.410900 |
| Valor p de curtosis | 0.158274 |

Con un nivel de significancia de 0.05, las aproximaciones
asintóticas no proporcionan evidencia suficiente para
rechazar la hipótesis de normalidad multivariada.

Sin embargo, diez observaciones para seis variables constituyen
una base pequeña para estas aproximaciones.

Por ello, estos resultados no demuestran normalidad y se
interpretan exclusivamente como diagnóstico exploratorio.

También se calcularon las distancias de Mahalanobis al cuadrado
y se compararon visualmente con cuantiles chi-cuadrada.

- [Resultados de normalidad](../../data/reportes/e3_normalidad.json)
- [Distancias de Mahalanobis](../../data/reportes/e3_mahalanobis.csv)

![Q-Q multivariado](figuras/mahalanobis_qq.png)

## 7. Análisis de Componentes Principales

Se aplicó PCA sobre la matriz estandarizada mediante
descomposición en valores singulares.

Para obtener una orientación reproducible, se ajustó el signo
de cada componente de forma que el elemento de mayor magnitud
de su autovector fuera positivo.

### 7.1 Varianza explicada

| Componente | Autovalor | Varianza explicada | Acumulada |
|---|---:|---:|---:|
| PC1 | 4.256678 | 70.944627 % | 70.944627 % |
| PC2 | 1.268652 | 21.144208 % | 92.088835 % |
| PC3 | 0.351467 | 5.857785 % | 97.946620 % |
| PC4 | 0.073139 | 1.218981 % | 99.165601 % |
| PC5 | 0.037544 | 0.625741 % | 99.791342 % |
| PC6 | 0.012519 | 0.208658 % | 100 % |

Se seleccionaron los primeros dos componentes porque ambos
presentan autovalores superiores a uno y conservan
aproximadamente el 92.09 % de la varianza observada.

![Sedimentación PCA](figuras/pca_scree.png)

### 7.2 Cargas de los componentes

Las cargas se expresan como correlaciones entre cada variable
estandarizada y el componente correspondiente.

| Variable | PC1 | PC2 |
|---|---:|---:|
| Agua | 0.9215 | -0.3035 |
| Drenaje | 0.8094 | -0.5694 |
| Electricidad | 0.8560 | -0.4036 |
| Lavadora | 0.7188 | 0.5738 |
| Internet | 0.9268 | 0.2572 |
| Ocupantes por cuarto | -0.8026 | -0.5423 |

PC1 se interpreta como un perfil combinado de disponibilidad
de servicios, equipamiento doméstico y menor ocupación
por cuarto.

PC2 representa un contraste entre equipamiento doméstico,
determinados servicios básicos y ocupación habitacional.

Los nombres de los componentes son interpretaciones
exploratorias basadas en sus cargas.

### 7.3 Puntuaciones municipales

| Municipio | PC1 | PC2 |
|---|---:|---:|
| Armería | -0.6574 | -0.6729 |
| Colima | 2.4471 | 0.9662 |
| Comala | -0.5470 | -0.3112 |
| Coquimatlán | -0.3582 | -0.5376 |
| Cuauhtémoc | 0.8677 | 0.5891 |
| Ixtlahuacán | -1.8810 | -0.4832 |
| Manzanillo | 1.6672 | -0.1482 |
| Minatitlán | -3.8553 | 2.0325 |
| Tecomán | -0.6915 | -2.1108 |
| Villa de Álvarez | 3.0083 | 0.6760 |

Colima y Villa de Álvarez presentan puntuaciones relativamente
cercanas y positivas en PC1.

Minatitlán presenta un perfil diferenciado respecto al conjunto
municipal, mientras que Tecomán destaca por su puntuación
negativa en PC2.

Estas diferencias son descriptivas. No constituyen pruebas de
diferencias estadísticamente significativas entre municipios.

### 7.4 Biplot

![Biplot PCA](figuras/pca_biplot.png)

El biplot representa las puntuaciones municipales y las
direcciones de las variables mediante cargas reescaladas
para facilitar su visualización.

La longitud gráfica de las flechas utiliza un factor de
visualización; los valores exactos se consultan en el CSV
de cargas.

No se realizó una clasificación formal de municipios
mediante algoritmos de agrupamiento.

## 8. Integración con el observatorio

Se generaron los siguientes archivos para la pestaña
de análisis multivariado en Streamlit:

- [Puntuaciones PCA](../../data/oro/e3_pca_scores.csv)
- [Cargas PCA](../../data/oro/e3_pca_cargas.csv)
- [Varianza explicada](../../data/oro/e3_varianza_pca.csv)

Se comprobó localmente que la pestaña preparada por Nancy
reconoce y muestra las tablas de resultados.

La integración visual definitiva del mapa multivariado
corresponde a la actividad N04.

Las claves geográficas deben leerse como cadenas de texto
para conservar sus cinco dígitos.

## 9. MANOVA

La evaluación formal de viabilidad se documentará durante D02.

La matriz municipal actual contiene una sola observación por
municipio, por lo que no permite comparar los diez municipios
como grupos mediante un MANOVA convencional.

No se han generado resultados de Wilks ni Pillai.

## 10. Reproducibilidad

Desde la raíz del repositorio:

    python -m e3.multivariado
    python -m pytest tests/test_multivariado_e3.py -q
    python -m ruff check src tests tablero e3
    python -m pytest -q

Resultados locales del 29 de noviembre de 2026:

- Python 3.12.13.
- 12 pruebas específicas del PCA aprobadas.
- 219 pruebas totales aprobadas.
- Tiempo de pruebas generales: 14.31 segundos.
- Ruff: sin errores.

Código:

- [Análisis multivariado](../../e3/multivariado.py)
- [Pruebas automatizadas](../../tests/test_multivariado_e3.py)
- [Autovectores](../../data/reportes/e3_autovectores.csv)

## 11. Limitaciones

- La información corresponde al Censo 2020, no a 2026.
- Solo se analizaron diez unidades municipales.
- Cada municipio tiene el mismo peso en el PCA.
- Los diagnósticos asintóticos de normalidad son limitados.
- Los componentes no representan precios de vivienda.
- No se deben interpretar como una clasificación de pobreza.
- No se demuestra causalidad ni significancia entre municipios.
- Los resultados pueden cambiar al incorporar otros indicadores.

## 12. Conclusión

Los dos primeros componentes principales permiten resumir
aproximadamente el 92.09 % de la variabilidad observada en los
seis indicadores municipales de vivienda.

Este análisis proporciona una base territorial para explorar
similitudes y diferencias entre los municipios de Colima y
enriquecer el contenido del observatorio.

## 13. Uso de inteligencia artificial

Se utilizó ChatGPT como apoyo para estructurar el código,
las pruebas automatizadas y la documentación técnica.

Los cálculos se ejecutaron con datos reales del INEGI
y se verificaron mediante pruebas locales.