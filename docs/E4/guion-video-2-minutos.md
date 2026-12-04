# Guion de video de portafolio · 2 minutos

Observatorio de Vivienda y Costos de Colima — Trusted Data Lab E4
David Cuevas Farías y Nancy Haide Vázquez Ávalos

**Formato:** horizontal 16:9, 1080p; grabación del tablero E4 y narración. Los tiempos son orientativos; ajustar al ensayar. No se necesita mostrar tokens ni archivos `.env`.

| Tiempo | Imagen o acción | Narración |
|---|---|---|
| 0:00–0:15 | Portada, título y mapa de Colima. | ¿Cómo puede una inmobiliaria explicar las diferencias entre municipios y el contexto económico con datos verificables? Nuestro Observatorio de Vivienda y Costos de Colima reúne información oficial para apoyar esa conversación. |
| 0:15–0:36 | Abrir Resumen, señalar periodo y TIIE. | En el resumen consultamos la TIIE nacional y la inflación de servicios subyacentes. La TIIE promedio pasó de 11.50 por ciento en enero de 2024 a 6.77 en octubre de 2026. Es contexto económico, no una cotización hipotecaria. |
| 0:36–0:59 | Mapa territorial, comparador, seleccionar internet y descargar ficha. | Podemos comparar los diez municipios. Por ejemplo, según el Censo 2020, el 69 por ciento de las viviendas consideradas en Colima tenía internet, frente al 75 por ciento en Villa de Álvarez. La ficha ayuda a preparar una visita; el servicio del domicilio debe comprobarse. |
| 0:59–1:19 | Pestaña PCA y diagrama de trazabilidad. | El análisis de componentes principales resume seis variables de vivienda. Sus dos primeros componentes explican el 92.09 por ciento de la variación observada. Cada cifra conserva su fuente, su periodo y su proceso de transformación. |
| 1:19–1:41 | Mostrar calidad, bitácora y GitHub Actions; no abrir credenciales. | Automatizamos la captura de INEGI y Banxico y procesamos los datos en Bronce, Plata y Oro, con una puerta de calidad. El corte de E4 registró 565 filas válidas y cero rechazos. La optimización redujo el tiempo de procesamiento un 44.54 por ciento en Windows y un 55.15 en Linux. |
| 1:41–2:00 | Volver a ficha, mostrar repositorio y enlace final. | Nuestra propuesta piloto ofrece fichas interpretadas a agencias locales. Los datos siguen siendo públicos y el precio está pendiente de validación. Somos David Cuevas Farías y Nancy Haide Vázquez Ávalos. Consulta el observatorio y su documentación para reproducir los resultados. |

## Antes de exportar

- Abrir la versión E4, no una copia anterior; comprobar comparador y siete pestañas.
- Grabar el recorrido con OBS Studio o la herramienta de captura de pantalla disponible. Si falla una API, usar el tablero local con Bronce versionado.
- Quitar notificaciones, silencios y datos privados. Añadir subtítulos legibles y créditos de las fuentes (INEGI, Banxico, Censo 2020).
- Ensayar con cronómetro; exportar MP4 H.264, 1920 × 1080, duración cercana a 2:00. Revisar audio, texto y enlaces.
- Entregar el video aparte, según el plan de trabajo. Este archivo es un guion; no es el video grabado.

Repositorio: https://github.com/NancyHaideVazquez/trusted-data-lab

Tablero: https://observatorio-vivienda-colima.streamlit.app/
