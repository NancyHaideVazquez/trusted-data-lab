# Dataset público — TRUSTED DATA LAB

**Archivo:** `observatorio_e3.csv`
**Versión:** E3 — 28/11/2026
**Registros:** 564
**Formato:** CSV, ocho columnas
**Cobertura:** Nacional

## Contenido

El archivo contiene dos series económicas mensuales:

- INEGI 910402: inflación mensual, agosto de 2011 a octubre de 2026.
- Banxico SF43783: TIIE a 28 días, promedio mensual de observaciones diarias, marzo de 1995 a noviembre de 2026.

## Integridad

SHA-256:

`C579C324ED9B4507CE6755A3B9DA5F1625A83566D8531C36C5561CE64F865103`

## Cómo utilizarlo

```python
import pandas as pd

datos = pd.read_csv("observatorio_e3.csv")
print(datos.head())
```

## Licencia y atribución

**Licencia de las aportaciones originales de TRUSTED DATA LAB:** CC BY 4.0.

https://creativecommons.org/licenses/by/4.0/

Los datos de origen conservan sus condiciones institucionales de reutilización:

- INEGI: Términos de Libre Uso de la Información del INEGI.
- Banco de México: políticas oficiales de uso y reproducción de información.

**Cita recomendada:**

TRUSTED DATA LAB (2026). *Observatorio de indicadores económicos — Dataset E3*. Elaboración propia a partir de INEGI, serie 910402, y Banco de México (SIE), serie SF43783.

Este es un proyecto académico independiente y no implica respaldo de las instituciones mencionadas.

## Documentación completa

Consultar `docs/E3/datasheet.md` en el repositorio del proyecto.

Este conjunto contiene indicadores nacionales; no constituye una base de precios de viviendas de Colima.