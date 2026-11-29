# Evidencia AC-05 - Indicadores municipales de vivienda

## Fuente y alcance

Se incorporaron datos oficiales del Censo de Poblacion y Vivienda 2020
de INEGI para los 10 municipios del estado de Colima.

Fuente original:
https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/iter/iter_06_cpv2020_csv.zip

Archivo Bronce:
data/bronce/inegi/censo2020/iter_06_cpv2020_csv.zip

SHA-256 del ZIP:
d39e424002a10cc9495223d80d465137d6286a4bec08db9f3128d1644ca97d44

## Seleccion de registros

Se utilizaron exclusivamente los totales municipales:
- ENTIDAD = 06
- MUN distinto de 000
- LOC = 0000

La clave cvegeo se construyo concatenando ENTIDAD y MUN,
conservando los ceros iniciales.

Se verifico la correspondencia de las 10 claves municipales con:
data/plata/municipios_colima_2026.gpkg

## Variables oficiales

- VIVPAR_HAB: viviendas particulares habitadas.
- TVIVHAB: total de viviendas habitadas.
- VPH_C_ELEC: viviendas particulares habitadas con electricidad.
- VPH_AGUADV: viviendas particulares habitadas con agua entubada.
- VPH_DRENAJ: viviendas particulares habitadas con drenaje.

Las definiciones se verificaron contra el diccionario incluido
en el ZIP oficial de INEGI.

Los indicadores pueden utilizar universos de referencia diferentes.
Se presentan como cantidades absolutas y no se calculan porcentajes
con un denominador comun.

## Archivos y reproducibilidad

Script:
pipeline/vivienda_municipal.py

Salida:
data/plata/vivienda_municipal_censo2020.csv

Comando de generacion:
python -m pipeline.vivienda_municipal

El comando genera nuevamente el CSV a partir del ZIP original
y reemplaza la salida municipal existente.

SHA-256 del CSV validado:
a71b5985414cf77f50fcb802884dfaa0ae87ceba54352ab9ecbbb54ed5810af8

Se genero una copia temporal mediante el script y se comparo
contra el CSV existente. Ambos hashes SHA-256 fueron identicos.

## Integracion territorial

El tablero incorpora:
- Comparacion de los 10 municipios mediante grafica de barras.
- Tabla municipal con claves cvegeo.
- Mapa tematico coloreado por indicador seleccionado.

La union geoespacial utiliza cvegeo y validacion one_to_one.
El mapa territorial original y el analisis PCA se mantienen separados.

## Verificaciones

- 10 municipios identificados.
- 5 variables verificadas contra el diccionario oficial.
- Valores numericos, presentes y no negativos.
- Claves municipales coincidentes con el mapa.
- Reproduccion exacta del CSV mediante SHA-256.
- 208 pruebas automatizadas aprobadas tras la integracion.
- Ruff aprobado en tablero/app.py, tests/test_tablero.py
  y pipeline/vivienda_municipal.py.
- Visualizacion del mapa tematico revisada en Streamlit.

## Limitaciones

Los datos de vivienda corresponden al Censo 2020, mientras que
los poligonos usados corresponden al Marco Geoestadistico 2026.

Esta integracion no representa una estimacion de viviendas para 2026
ni demuestra que los limites territoriales permanezcan invariables.

Las series economicas nacionales de INEGI y Banxico no se
interpretan como observaciones municipales.

La reproducibilidad se comprobo mediante cuatro pruebas
automatizadas especificas para vivienda municipal.

La suite completa registro 212 pruebas aprobadas y Ruff
aprobo los cuatro archivos Python relacionados con AC-05.

Tambien se ejecuto el procesamiento desde una carpeta temporal
independiente, copiando unicamente el ZIP de INEGI, el archivo
geografico y el script. El CSV generado tuvo el mismo SHA-256
que el original:

a71b5985414cf77f50fcb802884dfaa0ae87ceba54352ab9ecbbb54ed5810af8

REPRODUCCION INDEPENDIENTE: EXITOSA.

Esta verificacion utilizo las dependencias ya instaladas en
el equipo. No equivale a una instalacion nueva de dependencias
ni a una ejecucion en CI.
