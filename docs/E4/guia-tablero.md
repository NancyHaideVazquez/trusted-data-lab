# Guía del tablero E4

Esta guía explica cómo leer el Observatorio de Vivienda y Costos de
Colima y cómo verificar la mejora de presentación en Streamlit.

## Cómo leer los resultados

| Sección | Qué significa el valor | Cómo usarlo |
|---|---|---|
| Resumen | La TIIE se expresa como porcentaje anual y la inflación acumulada encadena las tasas mensuales de doce meses completos. La diferencia entre ambas es una aproximación. El percentil ubica la TIIE dentro del periodo histórico elegido. | Describe el contexto económico nacional. Los colores son reglas del equipo, disponibles en el desplegable del resumen. |
| Mapa territorial | Los indicadores censales muestran conteos de viviendas por municipio en 2020. El mapa usa geometrías de 2026. | Elige un municipio y un indicador. Las barras permiten comparar conteos entre municipios y el mapa muestra la selección territorial. Para comparar cobertura entre poblaciones de diferente tamaño se necesitan proporciones con un denominador explícito. |
| Indicadores económicos | Los porcentajes son valores de la serie seleccionada. El cambio entre meses consecutivos se expresa en puntos porcentuales. El promedio móvil resume observaciones del pasado. | Selecciona la serie y el periodo. Usa el texto sobre la gráfica para ubicar el cambio observado. |
| Pronóstico del Resumen | La línea punteada muestra las estimaciones del modelo E1. La banda representa el intervalo del modelo y el RMSE mide el error en la prueba histórica. | Úsalo como contexto para un informe. El corte del modelo es octubre de 2026 y se reutiliza el archivo de E1. La gráfica recorta a cero los límites inferiores negativos de la TIIE y avisa cuando aplica el ajuste. |
| PCA | Cada punto representa un municipio. La varianza explicada indica qué proporción de las diferencias resume el gráfico. | Los puntos cercanos tienen perfiles parecidos en los indicadores resumidos. La tabla de cargas ayuda a interpretar cada componente. |
| Calidad, Trazabilidad y Sello TDL | Estas vistas muestran controles de calidad, procedencia de los datos y estado de la evaluación. | Consulta la fuente, el archivo y el alcance de la evidencia antes de usar una cifra. |

Las series de TIIE e inflación son nacionales y el filtro municipal solo
afecta las vistas territoriales que lo consumen. El observatorio describe
condiciones de vivienda y contexto económico con los indicadores disponibles.
El periodo del indicador y la última ingesta económica responden preguntas
distintas: el primero ubica la observación y la segunda indica cuándo se
incorporaron los datos.

## Prueba local

Desde la raíz del repositorio, con el entorno virtual activo:

```powershell
python -m pip install -r requirements.txt
python -m pytest -q tests/test_semaforo.py tests/test_tablero_resumen.py tests/test_tablero.py tests/test_tablero_e3.py tests/test_tablero_economia.py tests/test_sello_tdl.py
python -m streamlit run tablero/app.py
```

Abre la URL que muestre Streamlit. Comprueba estos recorridos:

1. **Resumen:** cambia de diez años a todo el historial. Revisa que se
   conserve el mes de referencia y que el percentil use la ventana elegida.
2. **Mapa:** selecciona Colima y después Villa de Álvarez. Comprueba
   que cambia la vista municipal y aparece el conteo del indicador elegido.
3. **Economía:** alterna la TIIE y la inflación. Cambia el periodo y
   verifica que el texto y la gráfica correspondan a la selección.
4. **Pronóstico:** confirma que se distingan valores observados,
   proyección e intervalo. Consulta el [archivo original de E1](../E1/estadistica/pronosticos_finales_e1.csv).
5. **PCA, Calidad, Trazabilidad y Sello:** abre las vistas y verifica
   que sigan disponibles las gráficas, tablas y evidencias.

La prueba visual usa la capa Oro y los productos versionados. La guía de
[contingencia](../E3/plan_contingencia.md) explica la reproducción local.

## Comparador y ficha para inmobiliarias

En **Mapa territorial**, selecciona hasta diez municipios en el comparador
y elige un indicador. De entrada aparecen Colima y Villa de Álvarez.
El mapa muestra el valor y el año al pasar el cursor. El bloque lateral
muestra los valores, las barras y la diferencia. La ficha descargable es
un HTML que puedes abrir en el navegador e imprimir o guardar como PDF.
Incluye los seis indicadores y la fuente censal.

El comparador utiliza `data/reportes/e3_matriz.csv`. Las proporciones
corresponden al universo de viviendas con características de la matriz.
La sección PCA comparte los municipios elegidos y muestra primero sus
variables originales. El gráfico de componentes y las cargas están en
**Ver análisis estadístico**. El selector territorial anterior sigue
sirviendo para explorar las demás gráficas del mapa.

En **Indicadores económicos**, la lectura al lado de la serie cambia con
el indicador y las fechas. En **Resumen**, la tarjeta histórica indica la
ventana seleccionada y el pronóstico se consulta en **Ver proyección y
cómo leerla**.

Para la comparación anual, usa los años con 12 meses para identificar
los extremos cuando estén disponibles. Variaciones mensuales muestra
cambios entre meses consecutivos. Lee el mapa de calor por fila para
recorrer un año y por columna para comparar el mismo mes. En la
correlación, cada punto corresponde a un mes con ambas series.
