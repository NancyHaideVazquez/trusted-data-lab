"""Semáforo de condiciones de financiamiento para vivienda.

Convierte dos series oficiales (TIIE a 28 días de Banxico e inflación
mensual de INEGI) en una lectura sencilla: favorables, mixtas o
desfavorables.

Alcance: describe el COSTO DEL DINERO en México. No mide precios, rentas
ni plusvalía de ninguna vivienda y no es asesoría financiera. Las reglas
y los umbrales son decisiones del equipo, son visibles para el usuario y
se pueden ajustar mediante :class:`Umbrales`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

IND_TIIE = "TIIE a 28 dias"
IND_INFLACION = "Inflacion mensual"

VENTANAS_HISTORIAL = {
    "Últimos 5 años": 60,
    "Últimos 10 años": 120,
    "Todo el historial": None,
}

COLORES = {
    "verde": "#2E7D5B",
    "amarillo": "#B7791F",
    "rojo": "#B83A3A",
    "gris": "#64748B",
}

FONDOS = {
    "verde": "#E8F5EE",
    "amarillo": "#FDF3DC",
    "rojo": "#FBE9E9",
    "gris": "#EEF2F6",
}


@dataclass(frozen=True)
class Umbrales:
    """Umbrales de las reglas. Son criterios del equipo, no leyes."""

    tasa_real_baja: float = 2.0
    tasa_real_alta: float = 4.0
    percentil_bajo: float = 33.0
    percentil_alto: float = 66.0
    tendencia_pp: float = 0.30
    meses_tendencia: int = 6
    minimo_historial: int = 24


@dataclass
class Situacion:
    """Resultado del semáforo, listo para mostrarse."""

    color: str
    titulo: str
    resumen: str
    periodo: str | None = None
    tiie: float | None = None
    inflacion_anual: float | None = None
    tasa_real: float | None = None
    percentil: float | None = None
    cambio_tiie: float | None = None
    tendencia: str | None = None
    puntaje: int | None = None
    motivos: list[str] = field(default_factory=list)


def serie_mensual(oro, indicador, solo_cerrados=True):
    """Devuelve una serie con índice mensual para un indicador de Oro."""
    datos = oro[oro["indicador"] == indicador].copy()

    if solo_cerrados and "mes_calendario_cerrado" in datos.columns:
        cerrado = (
            datos["mes_calendario_cerrado"].astype(str).str.lower()
        )
        datos = datos[cerrado != "false"]

    if datos.empty:
        return pd.Series(dtype=float)

    indice = pd.PeriodIndex(
        pd.to_datetime(datos["periodo"]), freq="M"
    )
    serie = pd.Series(
        pd.to_numeric(datos["valor"]).to_numpy(), index=indice
    )
    serie = serie[~serie.index.duplicated(keep="last")]

    return serie.sort_index()


def inflacion_anual_acumulada(inflacion_mensual):
    """Acumula 12 meses consecutivos de inflación mensual (en %).

    Si falta algún mes dentro de la ventana, el resultado es NaN para no
    inventar un dato.
    """
    if inflacion_mensual.empty:
        return pd.Series(dtype=float)

    completo = pd.period_range(
        inflacion_mensual.index.min(),
        inflacion_mensual.index.max(),
        freq="M",
    )
    factores = 1 + inflacion_mensual.reindex(completo) / 100

    acumulado = factores.rolling(12, min_periods=12).apply(
        np.prod, raw=True
    )

    return (acumulado - 1) * 100


def percentil_historico(serie, valor, meses=None):
    """Porcentaje de meses del historial con valor menor o igual."""
    historial = serie if meses is None else serie.iloc[-meses:]

    if historial.empty:
        return None

    return float((historial <= valor).mean() * 100)


def _sin_datos(motivo):
    return Situacion(
        color="gris",
        titulo="Todavía no hay datos suficientes",
        resumen=motivo,
    )


def calcular_situacion(oro, meses_historial=120, umbrales=None):
    """Calcula el semáforo con los meses ya cerrados de Oro."""
    u = umbrales or Umbrales()

    tiie = serie_mensual(oro, IND_TIIE)
    inflacion = serie_mensual(oro, IND_INFLACION)

    if tiie.empty or inflacion.empty:
        return _sin_datos(
            "Falta la serie de TIIE o la de inflación en la capa Oro."
        )

    anual = inflacion_anual_acumulada(inflacion).dropna()
    comunes = tiie.index.intersection(anual.index)

    if len(comunes) == 0:
        return _sin_datos(
            "Se necesitan al menos 12 meses seguidos de inflación "
            "para calcular la inflación anual."
        )

    periodo = comunes.max()
    tiie_hist = tiie[tiie.index <= periodo]

    if len(tiie_hist) < u.minimo_historial:
        return _sin_datos(
            "El historial de TIIE es demasiado corto para "
            "compararlo con el pasado."
        )

    valor_tiie = float(tiie_hist.iloc[-1])
    valor_infl = float(anual.loc[periodo])
    tasa_real = valor_tiie - valor_infl
    percentil = percentil_historico(
        tiie_hist, valor_tiie, meses_historial
    )

    referencia = periodo - u.meses_tendencia
    cambio = None
    if referencia in tiie_hist.index:
        cambio = valor_tiie - float(tiie_hist.loc[referencia])

    puntaje = 0
    motivos = []

    if tasa_real < u.tasa_real_baja:
        puntaje += 1
        motivos.append(
            f"La tasa real aproximada es baja ({tasa_real:.1f} %): "
            "el crédito cuesta poco después de descontar la inflación."
        )
    elif tasa_real > u.tasa_real_alta:
        puntaje -= 1
        motivos.append(
            f"La tasa real aproximada es alta ({tasa_real:.1f} %): "
            "el crédito cuesta mucho después de descontar la inflación."
        )
    else:
        motivos.append(
            f"La tasa real aproximada es intermedia ({tasa_real:.1f} %)."
        )

    if percentil is not None and percentil < u.percentil_bajo:
        puntaje += 1
        motivos.append(
            "La TIIE está más baja que en la mayor parte del "
            "periodo comparado."
        )
    elif percentil is not None and percentil > u.percentil_alto:
        puntaje -= 1
        motivos.append(
            "La TIIE está más alta que en la mayor parte del "
            "periodo comparado."
        )
    else:
        motivos.append(
            "La TIIE está en una zona intermedia frente al "
            "periodo comparado."
        )

    if cambio is None:
        tendencia = "sin dato"
        motivos.append(
            "No hay suficientes meses para describir la tendencia."
        )
    elif cambio <= -u.tendencia_pp:
        tendencia = "a la baja"
        puntaje += 1
        motivos.append(
            f"En {u.meses_tendencia} meses la TIIE bajó "
            f"{abs(cambio):.2f} puntos."
        )
    elif cambio >= u.tendencia_pp:
        tendencia = "al alza"
        puntaje -= 1
        motivos.append(
            f"En {u.meses_tendencia} meses la TIIE subió "
            f"{cambio:.2f} puntos."
        )
    else:
        tendencia = "estable"
        motivos.append(
            f"En {u.meses_tendencia} meses la TIIE casi no cambió."
        )

    if puntaje >= 2:
        color = "verde"
        titulo = "Señales de tasas relativamente bajas"
        resumen = (
            "La lectura del equipo combina una tasa real relativamente baja "
            "con la posición histórica o la tendencia reciente."
        )
    elif puntaje <= -2:
        color = "rojo"
        titulo = "Señales de tasas relativamente altas"
        resumen = (
            "La lectura del equipo combina señales de tasas altas "
            "respecto a la inflación, su historial o su tendencia."
        )
    else:
        color = "amarillo"
        titulo = "Señales mixtas en el contexto nacional"
        resumen = (
            "La tasa real aproximada, la comparación histórica "
            "y la tendencia reciente arrojan señales distintas."
        )

    return Situacion(
        color=color,
        titulo=titulo,
        resumen=resumen,
        periodo=str(periodo),
        tiie=valor_tiie,
        inflacion_anual=valor_infl,
        tasa_real=tasa_real,
        percentil=percentil,
        cambio_tiie=cambio,
        tendencia=tendencia,
        puntaje=puntaje,
        motivos=motivos,
    )


def cargar_pronosticos(ruta):
    """Lee los pronósticos finales; devuelve None si no existen."""
    ruta = Path(ruta)

    if not ruta.is_file():
        return None

    datos = pd.read_csv(ruta)
    datos["periodo"] = pd.PeriodIndex(datos["periodo"], freq="M")

    return datos


def preparar_pronostico(pronosticos, fuente, ultimo_cerrado):
    """Filtra a meses futuros y recorta límites imposibles.

    Devuelve (tabla, ajustado). `ajustado` indica que algún límite
    inferior era negativo y se mostró como 0, porque una tasa de
    interés o una tasa de inflación mensual extrema negativa no es una
    lectura útil para el usuario.
    """
    if pronosticos is None:
        return None, False

    tabla = pronosticos[
        (pronosticos["fuente"] == fuente)
        & (pronosticos["periodo"] > ultimo_cerrado)
    ].copy()

    if tabla.empty:
        return None, False

    ajustado = False

    if fuente == "banxico":
        negativos = tabla["limite_inferior_95"] < 0
        ajustado = bool(negativos.any())
        tabla.loc[negativos, "limite_inferior_95"] = 0.0

    return tabla.sort_values("periodo").reset_index(drop=True), ajustado


def error_tipico(ruta, serie):
    """RMSE del mejor modelo de una serie (en las unidades de la serie)."""
    ruta = Path(ruta)

    if not ruta.is_file():
        return None

    datos = pd.read_csv(ruta)
    datos = datos[datos["serie"] == serie]

    if datos.empty:
        return None

    return float(datos["RMSE"].min())
