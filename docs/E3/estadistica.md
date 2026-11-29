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

### 9.1 Objetivo y viabilidad inicial

El análisis multivariado de varianza tiene como objetivo
explorar las diferencias conjuntas de los seis indicadores
de vivienda entre los diez municipios de Colima.

La matriz utilizada en el PCA contiene diez observaciones
municipales y diez grupos potenciales. Por tanto, sus grados
de libertad residuales son cero y no permite estimar un
MANOVA convencional por municipio.

Para superar esta limitación se utilizaron localidades
individuales del archivo ITER Colima del Censo 2020.

La unidad de análisis es la localidad, no la vivienda
individual ni el municipio agregado.

### 9.2 Fuente y preparación de datos

Se utilizó el archivo oficial:

- Fuente: INEGI, Censo de Población y Vivienda 2020.
- Archivo: ITER_06CSV20.csv.
- Registros originales: 1259.
- Columnas originales: 286.
- Archivo comprimido: iter_06csv20.zip.
- SHA-256: 6e025388cb7047a4ef487f28a4d4eeba843750b91861a8b5a69d8802028656c8.

Criterios de exclusión:

1. Totales estatales y municipales.
2. Registros agrupados de localidades de una o dos viviendas.
3. Valores faltantes o no numéricos.
4. Denominadores iguales o inferiores a cero.
5. Porcentajes fuera del intervalo de 0 a 100.
6. Valores no válidos del promedio de ocupantes por cuarto.

Los asteriscos del archivo original se trataron como
valores faltantes, nunca como ceros.

No se realizó imputación ni eliminación arbitraria de
observaciones atípicas.

### 9.3 Matriz de localidades

| Indicador | Resultado |
|---|---:|
| Registros originales | 1259 |
| Registros agregados excluidos | 33 |
| Localidades candidatas | 1226 |
| Localidades válidas | 284 |
| Localidades excluidas por falta de información | 942 |
| Retención | 23.16 % |
| Exclusión | 76.84 % |
| Claves duplicadas | 0 |
| Variables dependientes | 6 |
| Grupos municipales | 10 |
| Grados de libertad residuales | 274 |

Distribución territorial:

| Municipio | Candidatas | Válidas | Excluidas | Retención |
|---|---:|---:|---:|---:|
| Armería | 82 | 17 | 65 | 20.73 % |
| Colima | 171 | 39 | 132 | 22.81 % |
| Comala | 115 | 33 | 82 | 28.70 % |
| Coquimatlán | 101 | 17 | 84 | 16.83 % |
| Cuauhtémoc | 79 | 21 | 58 | 26.58 % |
| Ixtlahuacán | 40 | 21 | 19 | 52.50 % |
| Manzanillo | 151 | 59 | 92 | 39.07 % |
| Minatitlán | 38 | 22 | 16 | 57.89 % |
| Tecomán | 384 | 34 | 350 | 8.85 % |
| Villa de Álvarez | 65 | 21 | 44 | 32.31 % |
| Total | 1226 | 284 | 942 | 23.16 % |

![Retención de localidades](figuras/manova_retencion.png)

La exclusión de localidades es desigual entre municipios.
Esto limita la representatividad territorial y puede
introducir sesgo de selección.

### 9.4 Variables e hipótesis

Variables dependientes:

- Disponibilidad de agua.
- Disponibilidad de drenaje.
- Disponibilidad de electricidad.
- Disponibilidad de lavadora.
- Acceso a internet.
- Promedio de ocupantes por cuarto.

Factor categórico: municipio.

Hipótesis nula H0: los vectores de medias de las seis
variables son iguales entre los diez grupos municipales.

Hipótesis alternativa H1: al menos un vector de medias
municipal presenta diferencias.

Nivel de significancia nominal: 0.05.

### 9.5 Evaluación de supuestos

Todos los grupos contienen entre 17 y 59 observaciones.
Las matrices centradas de cada grupo tienen rango seis.

La matriz de covarianza residual también tiene rango seis
y existen 274 grados de libertad residuales.

#### Normalidad multivariada

Se aplicó el diagnóstico de Mardia por municipio.

| Municipio | p asimetría | p curtosis |
|---|---:|---:|
| Armería | 0.0722283 | 0.679490 |
| Colima | 2.96574e-13 | 6.80070e-05 |
| Comala | 1.76846e-28 | 7.78367e-16 |
| Coquimatlán | 0.000175748 | 0.183434 |
| Cuauhtémoc | 1.20735e-13 | 2.72281e-08 |
| Ixtlahuacán | 7.90101e-12 | 1.21773e-05 |
| Manzanillo | 1.03599e-75 | 1.60127e-142 |
| Minatitlán | 2.90366e-07 | 0.0130511 |
| Tecomán | 6.22995e-47 | 2.12504e-42 |
| Villa de Álvarez | 4.23537e-08 | 0.00330217 |

Nueve municipios presentan evidencia nominal contra la
normalidad multivariada en al menos uno de los diagnósticos.

En Armería no se rechaza la hipótesis de normalidad, lo
cual no demuestra que su distribución sea normal.

Los diagnósticos utilizan aproximaciones asintóticas y
no incluyen ajuste por comparaciones múltiples.

![Normalidad multivariada](figuras/manova_supuestos.png)

#### Homogeneidad de covarianzas

Resultados de la prueba Box M:

| Estadístico | Resultado |
|---|---:|
| Box M | 1267.989261 |
| Chi cuadrado aproximado | 1141.381253 |
| Grados de libertad | 189 |
| Valor p | 8.016340e-136 |
| Rango residual | 6 |
| Condición numérica | 8653.616332 |

Existe evidencia nominal contra la igualdad de las matrices
de covarianza. Box M es sensible a la falta de normalidad,
por lo que su resultado debe interpretarse con precaución.

La condición numérica también depende de las escalas
utilizadas por las variables.

#### Independencia y representatividad

Las claves de localidad son únicas, pero esto no demuestra
independencia estadística.

No se evaluó formalmente la autocorrelación espacial.
Las localidades cercanas pueden compartir características
territoriales, económicas y de infraestructura.

Además, el 76.84 % de las localidades candidatas fue
excluido debido a información faltante.

Por estas razones no se considera satisfecho el conjunto
de supuestos del MANOVA confirmatorio.

### 9.6 Resultados MANOVA exploratorio

Se utilizó statsmodels para estimar el modelo:

    agua_pct + drenaje_pct + electricidad_pct
    + lavadora_pct + internet_pct
    + ocupantes_por_cuarto ~ C(municipio)

| Estadístico | Valor | F | p nominal |
|---|---:|---:|---:|
| Lambda de Wilks | 0.573483 | 2.936298 | 2.191661e-11 |
| Traza de Pillai | 0.507162 | 2.810983 | 1.307830e-10 |
| Hotelling-Lawley | 0.613346 | 3.039240 | 9.959290e-12 |
| Raíz mayor de Roy | 0.324918 | 9.891947 | 3.941800e-13 |

Los valores p se calcularon mediante la función de
supervivencia de la distribución F para evitar pérdidas
de precisión al calcular probabilidades de cola.

Se presta especial atención a la traza de Pillai debido a
su relativa robustez ante ciertos incumplimientos de los
supuestos clásicos.

Sin embargo, dicha robustez no resuelve automáticamente
la heterogeneidad, la dependencia espacial ni el sesgo
de selección.

Los resultados sugieren diferenciación multivariada
entre las localidades observadas de distintos municipios.

No se presentan como evidencia inferencial confirmatoria
ni se generalizan a todas las localidades del estado.

### 9.7 Comparación con ANOVA individuales

Se calcularon seis ANOVA de un factor, pruebas de Levene
centradas en la mediana, corrección de Holm y tamaños
del efecto mediante eta cuadrado.

| Variable | F | p Holm | p Levene | Eta cuadrado |
|---|---:|---:|---:|---:|
| Agua | 1.484174 | 0.460310 | 0.142548 | 0.046484 |
| Drenaje | 1.178140 | 0.617824 | 0.253866 | 0.037256 |
| Electricidad | 1.130068 | 0.617824 | 0.357979 | 0.035791 |
| Lavadora | 3.822641 | 0.000574675 | 0.060209 | 0.111554 |
| Internet | 5.437445 | 3.58490e-06 | 0.000156 | 0.151537 |
| Ocupantes por cuarto | 5.602235 | 2.49770e-06 | 0.016846 | 0.155416 |

Lavadora, internet y ocupantes por cuarto presentan
valores p nominales ajustados inferiores a 0.05.

Internet y ocupantes por cuarto también presentan
evidencia nominal de heterogeneidad de varianzas
mediante Levene.

La corrección de Holm controla las comparaciones múltiples
bajo las condiciones correspondientes, pero no corrige
el incumplimiento de los supuestos estadísticos.

![Tamaño del efecto](figuras/manova_eta2.png)

Los mayores tamaños del efecto descriptivo corresponden a:

- Ocupantes por cuarto: 15.54 %.
- Internet: 15.15 %.
- Lavadora: 11.16 %.

MANOVA considera conjuntamente las variables y su estructura
de covarianzas. Los ANOVA individuales permiten examinar
cada indicador por separado, pero requieren controlar
el problema de las comparaciones múltiples.

### 9.8 Interpretación territorial

![Mapa de calor](figuras/manova_calor.png)

El mapa de calor compara los promedios de localidades
por municipio, estandarizados entre los diez grupos.

Los colores representan valores relativos y no una
clasificación automática de bienestar o pobreza.

![Distribución de indicadores](figuras/manova_boxplot.png)

Los diagramas de caja muestran diferencias en dispersión,
asimetría y valores extremos entre municipios.

En acceso a internet destacan los siguientes promedios:

| Municipio | Media de localidades |
|---|---:|
| Villa de Álvarez | 43.15 % |
| Colima | 36.36 % |
| Minatitlán | 6.60 % |

En ocupantes por cuarto, Tecomán presenta un promedio
de 1.4841 y Colima de 0.9651.

Estos resultados son medias no ponderadas de las
localidades con información completa.

No equivalen a los porcentajes municipales calculados
mediante los totales censales utilizados en el PCA.

### 9.9 Decisión estadística final

El MANOVA es algebraicamente estimable con 284 localidades,
pero los supuestos clásicos no resultan satisfactorios.

Se conservaron Wilks, Pillai, Hotelling-Lawley y Roy
como resultados exclusivamente exploratorios.

No se afirma que existan diferencias poblacionales
confirmadas entre municipios.

Un análisis futuro deberá considerar dependencia espacial,
heterogeneidad de covarianzas, sensibilidad al tamaño de
las localidades y mecanismos de información faltante.

### 9.10 Evidencias reproducibles

Código:

- [Procesamiento MANOVA](../../e3/manova.py)
- [Generador de gráficas](../../e3/graficas_manova.py)
- [Pruebas MANOVA](../../tests/test_manova_e3.py)

Reportes:

- [Matriz de localidades](../../data/reportes/e3_manova_localidades.csv)
- [Retención territorial](../../data/reportes/e3_manova_retencion.csv)
- [Normalidad de Mardia](../../data/reportes/e3_manova_mardia.csv)
- [Prueba Box M](../../data/reportes/e3_manova_box_m.csv)
- [Resultados MANOVA](../../data/reportes/e3_manova_resultados.csv)
- [ANOVA individuales](../../data/reportes/e3_manova_anova.csv)
- [Medias territoriales](../../data/reportes/e3_manova_medias.csv)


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

Validación adicional de MANOVA del 29 de noviembre de 2026:

    python -m e3.manova
    python -m e3.graficas_manova
    python -m pytest tests/test_manova_e3.py -q
    python -m ruff check src tests tablero e3
    python -m pytest -q

Resultados locales:

- Python 3.12.13.
- SciPy 1.18.1.
- Statsmodels 0.15.0.
- 12 pruebas específicas de MANOVA aprobadas.
- 249 pruebas generales aprobadas.
- Tiempo de pruebas generales: 32.91 segundos.
- Ruff: sin errores.
- Siete reportes CSV generados.
- Cinco evidencias gráficas generadas.

Estos resultados corresponden a la validación local.
La ejecución en GitHub Actions deberá verificarse después
de publicar los cambios.


## 11. Limitaciones

- La información corresponde al Censo 2020, no a 2026.
- El PCA analiza diez unidades municipales.
- Cada municipio tiene el mismo peso en el PCA.
- Los diagnósticos asintóticos de normalidad son limitados.
- Los componentes no representan precios de vivienda.
- No se deben interpretar como una clasificación de pobreza.
- No se demuestra causalidad ni significancia entre municipios.
- Los resultados pueden cambiar al incorporar otros indicadores.

Limitaciones adicionales del MANOVA:

- Solo se conservaron 284 de 1226 localidades candidatas.
- La retención es desigual entre municipios.
- No se satisface la normalidad multivariada.
- Existe evidencia de heterogeneidad de covarianzas.
- No se ha demostrado independencia espacial.
- Las medias de localidades no están ponderadas por viviendas.
- Los valores p son nominales y exclusivamente exploratorios.
- No se demuestra causalidad ni se generalizan los resultados
  a todas las localidades de Colima.


## 12. Conclusión

Los dos primeros componentes principales permiten resumir
aproximadamente el 92.09 % de la variabilidad observada en los
seis indicadores municipales de vivienda.

Este análisis proporciona una base territorial para explorar
similitudes y diferencias entre los municipios de Colima y
enriquecer el contenido del observatorio.

El MANOVA complementó el PCA mediante una comparación
exploratoria de 284 localidades agrupadas en diez municipios.

Los resultados sugieren mayor diferenciación descriptiva
en ocupantes por cuarto, internet y lavadora.

La evaluación de supuestos permitió reconocer que no
resulta apropiado presentar el MANOVA como una prueba
confirmatoria de diferencias territoriales.

Este diagnóstico constituye un resultado metodológico
relevante para la calidad y transparencia del observatorio.


## 13. Uso de inteligencia artificial

Se utilizó ChatGPT como apoyo para estructurar el código,
las pruebas automatizadas y la documentación técnica.

Los cálculos se ejecutaron con datos reales del INEGI
y se verificaron mediante pruebas locales.