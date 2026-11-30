import json
import sys
from datetime import timedelta
from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]

if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from tablero.sello_tdl import medir_disponibilidad

RUTA_MAPA = RAIZ / "data/plata/municipios_colima_2026.gpkg"

RUTA_VIVIENDA = RAIZ / "data/plata/vivienda_municipal_censo2020.csv"

RUTA_ORO = RAIZ / "data/oro/indicadores_mensuales.csv"

RUTA_PCA_SCORES = RAIZ / "data/oro/e3_pca_scores.csv"

RUTA_PCA_CARGAS = RAIZ / "data/oro/e3_pca_cargas.csv"

RUTA_PCA_VARIANZA = RAIZ / "data/oro/e3_varianza_pca.csv"

RUTA_UNION = (
    RAIZ / "data/reportes/union_espacial_municipios_e2.csv"
)

st.set_page_config(
    page_title="Observatorio de Vivienda y Costos de Colima",
    page_icon="📊",
    layout="wide",
)

st.title("Observatorio de Vivienda y Costos de Colima")

st.caption(
    "Trusted Data Lab | Entrega E3 | "
    "Ingeniería de Datos, Estadística y Calidad"
)

st.markdown(
    """
    Este observatorio integra información económica nacional,
    datos geoespaciales e indicadores censales de vivienda
    de los diez municipios del estado de Colima, con énfasis
    territorial en Colima y Villa de Álvarez.

    Explora indicadores territoriales, tendencias económicas,
    calidad de datos, trazabilidad y análisis multivariado.
    """
)


@st.cache_data
def cargar_datos(ruta_oro):
    municipios = gpd.read_file(RUTA_MAPA)

    municipios = municipios.to_crs(epsg=4326)

    municipios["cvegeo"] = municipios["cvegeo"].astype(str)

    union = pd.read_csv(
        RUTA_UNION,
        dtype={"cvegeo": str, "clave_esperada": str},
    )

    oro = None

    if ruta_oro.is_file():
        oro = pd.read_csv(
            ruta_oro,
            dtype={"serie_id": str},
        )

        oro["periodo"] = pd.to_datetime(
            oro["periodo"],
            errors="raise",
        )

        oro["valor"] = pd.to_numeric(
            oro["valor"],
            errors="raise",
        )

    return municipios, union, oro


try:
    municipios, union, oro = cargar_datos(RUTA_ORO)

except (OSError, ValueError) as error:
    st.error(f"No fue posible cargar los datos: {error}")
    st.stop()


# Superficies municipales en kilometros cuadrados

municipios["superficie_km2"] = (
    municipios.to_crs(epsg=6933).geometry.area
    / 1_000_000
)


st.info(
    "Alcance de los datos: vivienda del Censo 2020, "
    "Marco Geoestadístico 2026 e indicadores económicos "
    "de cobertura nacional. Los indicadores censales "
    "no representan mediciones actuales ni precios de vivienda."
)


# Indicadores generales

col1, col2, col3, col4 = st.columns(4)

col1.metric("Municipios", len(municipios))

col2.metric(
    "Registros económicos",
    len(oro) if oro is not None else "No disponible",
)

col3.metric(
    "Asignaciones espaciales",
    int(union["asignacion_correcta"].sum()),
)

col4.metric(
    "Asignaciones correctas",
    f"{union['asignacion_correcta'].mean():.0%}",
)

st.divider()


# Filtros territoriales

st.sidebar.header("Filtros del observatorio")

st.sidebar.caption(
    "Selecciona un municipio para explorar "
    "sus características territoriales."
)

st.sidebar.info(
    "El filtro municipal no modifica las "
    "series económicas nacionales."
)

opciones = ["Todos"] + sorted(
    municipios["nomgeo"].unique().tolist()
)

municipio = st.sidebar.selectbox(
    "Seleccionar municipio",
    opciones,
)

if municipio == "Todos":
    mapa_datos = municipios.copy()
    puntos = union.copy()

else:
    mapa_datos = municipios[
        municipios["nomgeo"] == municipio
    ].copy()

    puntos = union[
        union["nomgeo"] == municipio
    ].copy()


puntos["superficie_km2"] = puntos["cvegeo"].map(
    municipios.set_index("cvegeo")["superficie_km2"]
).round(2)


# Secciones del tablero

tab_mapa, tab_economia, tab_calidad, tab_linaje, tab_pca, tab_sello = st.tabs(
    [
        "Mapa territorial",
        "Indicadores económicos",
        "Calidad de datos",
        "Trazabilidad",
        "Análisis multivariado (PCA)",
        "Sello TDL",
    ]
)






# SELLO TDL - EVALUACION DE CRITERIOS

with tab_sello:

    capturas_14 = medir_disponibilidad(
        RAIZ / "logs/capturas.csv",
        "exito",
    )
    pipeline_14 = medir_disponibilidad(
        RAIZ / "logs/pipeline_ejecuciones.csv",
        "estado",
    )
    disponibilidad_texto = (
        f"Capturas: {capturas_14}; pipeline: {pipeline_14}"
    )

    st.subheader("Evaluaci\u00f3n del Sello TDL")
    st.warning("Solicitud pendiente")

    st.caption(
        "Evaluaci\u00f3n basada en evidencias disponibles. "
        "Los resultados de auditor\u00edas anteriores no "
        "constituyen verificaci\u00f3n continua."
    )

    campos_oro = [
        "periodo",
        "fuente",
        "serie_id",
        "indicador",
        "valor",
        "unidad",
        "archivo_origen",
    ]

    completitud_oro = "No disponible"

    if oro is not None and not oro.empty:
        if set(campos_oro).issubset(oro.columns):
            datos = oro[campos_oro].copy()

            for campo in datos.select_dtypes(include="object"):
                datos[campo] = datos[campo].replace(
                    r"^\\s*$", pd.NA, regex=True
                )

            completas = int(datos.notna().sum().sum())
            total = datos.size
            porcentaje = completas / total * 100

            completitud_oro = (
                f"{porcentaje:.2f}% "
                f"({completas}/{total} celdas)"
            )
        else:
            completitud_oro = "Esquema incompleto"


    # Cobertura obtenida del reporte estructurado.
    ruta_cobertura = (
        RAIZ / "data/reportes/cobertura_sello_tdl.json"
    )

    cobertura_texto = "Sin evidencia"
    cobertura_estado = "Pendiente"

    if ruta_cobertura.is_file():
        try:
            reporte = json.loads(
                ruta_cobertura.read_text(encoding="utf-8-sig")
            )

            porcentaje_cobertura = float(
                reporte["totals"]["percent_covered"]
            )
            fecha_cobertura = reporte.get(
                "meta", {}
            ).get("timestamp", "Fecha no disponible")

            cobertura_texto = (
                f"{porcentaje_cobertura:.2f}% "
                f"(minimo 60%; medicion {fecha_cobertura})"
            )

            cobertura_estado = (
                "Cumple en reporte disponible"
                if porcentaje_cobertura >= 60
                else "No cumple"
            )

        except (OSError, ValueError, KeyError, TypeError):
            cobertura_texto = "Reporte invalido"


    # Evidencia de seguridad registrada.
    ruta_seguridad = RAIZ / "data/reportes/seguridad_sello_tdl.json"

    secretos_texto = "Sin evidencia"
    secretos_estado = "Pendiente"
    vulnerabilidades_texto = "Sin evidencia"
    vulnerabilidades_estado = "Pendiente"

    if ruta_seguridad.is_file():
        try:
            seguridad = json.loads(
                ruta_seguridad.read_text(encoding="utf-8-sig")
            )

            hallazgos = int(seguridad["gitleaks"]["hallazgos"])
            vulnerabilidades = int(
                seguridad["pip_audit"][
                    "vulnerabilidades_conocidas_reportadas"
                ]
            )
            commit_seguridad = str(
                seguridad["commit_referencia"]
            )[:7]

            secretos_texto = (
                f"{hallazgos} hallazgos; "
                f"referencia {commit_seguridad}"
            )
            vulnerabilidades_texto = (
                f"{vulnerabilidades} vulnerabilidades conocidas; "
                f"referencia {commit_seguridad}"
            )

            secretos_estado = "Evidencia historica"
            vulnerabilidades_estado = "Evidencia historica"

        except (OSError, ValueError, KeyError, TypeError):
            secretos_texto = "Reporte invalido"
            vulnerabilidades_texto = "Reporte invalido"

    criterios = pd.DataFrame([
        {
            "Criterio": "Disponibilidad (14 d\u00edas)",
            "Medici\u00f3n": disponibilidad_texto,
            "Estado": "Pendiente",
        },
        {
            "Criterio": "Completitud Oro",
            "Medici\u00f3n": completitud_oro,
            "Estado": "Umbral pendiente de confirmar",
        },
        {
            "Criterio": "Cobertura de c\u00f3digo",
            "Medici\u00f3n": cobertura_texto,
            "Estado": cobertura_estado,
        },
        {
            "Criterio": "Secretos",
            "Medici\u00f3n": secretos_texto,
            "Estado": secretos_estado,
        },
        {
            "Criterio": "Hallazgos cr\u00edticos",
            "Medici\u00f3n": vulnerabilidades_texto,
            "Estado": vulnerabilidades_estado,
        },
        {
            "Criterio": "Reproducci\u00f3n por tercero",
            "Medici\u00f3n": "Sin validaci\u00f3n independiente",
            "Estado": "Pendiente",
        },
    ])

    st.dataframe(
        criterios,
        width="stretch",
        hide_index=True,
    )

    st.info(
        "El Sello TDL solo se mostrar\u00e1 como acreditado "
        "cuando los seis criterios cumplan sus umbrales "
        "y tengan evidencia verificable."
    )


# MAPA TERRITORIAL

with tab_mapa:

    st.subheader("Marco Geoestadístico de Colima")

    mapa_datos["clasificacion"] = "Otros municipios"

    mapa_datos.loc[
        mapa_datos["cvegeo"] == "06002",
        "clasificacion",
    ] = "Colima"

    mapa_datos.loc[
        mapa_datos["cvegeo"] == "06010",
        "clasificacion",
    ] = "Villa de Álvarez"

    indicadores_mapa = {
        "Distribución original": "clasificacion",
        "Superficie municipal (km²)": "superficie_km2",
    }

    ruta_vivienda = RAIZ / "data/reportes/e3_matriz.csv"

    if ruta_vivienda.is_file():
        try:
            vivienda = pd.read_csv(
                ruta_vivienda,
                dtype={"cvegeo": str},
            )

            variables_vivienda = {
                "Disponibilidad de agua (%)": "agua_pct",
                "Disponibilidad de drenaje (%)": "drenaje_pct",
                "Disponibilidad de electricidad (%)": "electricidad_pct",
                "Disponibilidad de lavadora (%)": "lavadora_pct",
                "Acceso a internet (%)": "internet_pct",
                "Ocupantes por cuarto": "ocupantes_por_cuarto",
            }

            columnas = ["cvegeo", *variables_vivienda.values()]

            if not set(columnas).issubset(vivienda.columns):
                raise ValueError("Faltan indicadores de vivienda.")

            if not vivienda["cvegeo"].is_unique:
                raise ValueError("Existen claves municipales duplicadas.")

            mapa_datos = mapa_datos.merge(
                vivienda[columnas],
                on="cvegeo",
                how="left",
                validate="one_to_one",
            )

            indicadores_mapa.update(variables_vivienda)

        except (OSError, ValueError, pd.errors.ParserError) as error:
            st.warning(
                f"No fue posible cargar los indicadores de vivienda: {error}"
            )

    indicador_mapa = st.selectbox(
        "Indicador territorial del mapa",
        list(indicadores_mapa),
        key="indicador_mapa",
    )

    columna_mapa = indicadores_mapa[indicador_mapa]

    # Excluir las islas lejanas solo de la visualizacion.
    mapa_visual = mapa_datos.explode(
        index_parts=False,
        ignore_index=True,
    )

    mapa_visual = mapa_visual.loc[
        mapa_visual.geometry.representative_point().x > -106
    ].copy()

    mapa_visual = mapa_visual.dissolve(
        by="cvegeo",
        as_index=False,
    )

    geojson = mapa_visual.__geo_interface__

    # Centrar la vista continental sin eliminar territorios insulares.
    if municipio == "Todos" or puntos.empty:
        centro_mapa = {
            "lat": 19.20,
            "lon": -103.85,
        }
    else:
        centro_mapa = {
            "lat": float(puntos["latitud"].mean()),
            "lon": float(puntos["longitud"].mean()),
        }

    opciones_mapa = {}

    if columna_mapa == "clasificacion":
        opciones_mapa["color_discrete_map"] = {
            "Colima": "#2563eb",
            "Villa de Álvarez": "#f59e0b",
            "Otros municipios": "#94a3b8",
        }
    else:
        opciones_mapa["color_continuous_scale"] = "Viridis"

        if columna_mapa.endswith("_pct"):
            opciones_mapa["range_color"] = (0, 100)
        elif columna_mapa == "superficie_km2":
            opciones_mapa["range_color"] = (
                0,
                float(municipios["superficie_km2"].max()),
            )
        else:
            opciones_mapa["range_color"] = (
                0,
                float(vivienda[columna_mapa].max()),
            )

    figura = px.choropleth_map(
        mapa_visual,
        geojson=geojson,
        locations="cvegeo",
        featureidkey="properties.cvegeo",
        color=columna_mapa,
        hover_name="nomgeo",
        hover_data={
            "cvegeo": True,
            "superficie_km2": ":.2f",
        },
        labels={columna_mapa: indicador_mapa},
        center=centro_mapa,
        zoom=8 if municipio == "Todos" else 9,
        map_style="carto-positron",
        opacity=0.75,
        height=600,
        **opciones_mapa,
    )

    if columna_mapa not in ("clasificacion", "superficie_km2"):
        st.caption(
            "Indicadores de vivienda: INEGI, Censo de Población "
            "y Vivienda 2020, ITER. No representan datos de 2026."
        )

    figura.add_trace(
        go.Scattermap(
            lat=puntos["latitud"],
            lon=puntos["longitud"],
            mode="markers",
            text=puntos["nomgeo"],
            name="Puntos representativos",
            marker={
                "size": 12,
                "color": "#172554",
            },
            hovertemplate=(
                "%{text}<br>"
                "Latitud: %{lat:.5f}<br>"
                "Longitud: %{lon:.5f}"
                "<extra></extra>"
            ),
        )
    )

    figura.update_layout(
        margin={
            "r": 0,
            "t": 0,
            "l": 0,
            "b": 0,
        },
        legend_title_text="Municipios",
    )

    st.plotly_chart(
        figura,
        width="stretch",
        key="mapa_territorial",
    )

    st.caption(
        "Fuente: INEGI, Marco Geoestadístico 2026. "
        "Los puntos se derivan de los polígonos municipales."
    )

    st.info(
        "Los puntos representan referencias cartográficas. "
        "No corresponden a viviendas, establecimientos "
        "ni observaciones económicas individuales."
    )

    st.caption(
        "El Marco Geoestadístico incluye geometrías insulares "
        "del archipiélago de Revillagigedo, asociadas "
        "geoestadísticamente a Manzanillo y Tecomán. "
        "Las islas lejanas se excluyen de esta visualización, no de los datos originales."
    )

    st.subheader("Municipios seleccionados")

    st.metric(
        "Superficie territorial seleccionada",
        f"{mapa_datos['superficie_km2'].sum():,.2f} km²",
    )

    st.caption(
        "Superficie cartográfica aproximada calculada "
        "a partir de las geometrías del Marco Geoestadístico "
        "del INEGI mediante una proyección de área equivalente. "
        "No representa una medición legal o catastral."
    )

    st.dataframe(
        puntos[
            [
                "cvegeo",
                "nomgeo",
                "longitud",
                "latitud",
                "superficie_km2",
                "asignacion_correcta",
            ]
        ],
        width="stretch",
        hide_index=True,
    )


# VIVIENDA MUNICIPAL - CENSO 2020

with tab_mapa:
    st.subheader("Vivienda por municipio - Censo 2020")

    st.caption(
        "Datos municipales oficiales del Censo de Poblacion "
        "y Vivienda 2020 de INEGI. No representan estimaciones de 2026."
    )

    if RUTA_VIVIENDA.is_file():
        vivienda = pd.read_csv(
            RUTA_VIVIENDA,
            dtype={"cvegeo": str},
        )

        indicadores_vivienda = {
            "Viviendas particulares habitadas": "VIVPAR_HAB",
            "Total de viviendas habitadas": "TVIVHAB",
            "Viviendas con electricidad": "VPH_C_ELEC",
            "Viviendas con agua entubada": "VPH_AGUADV",
            "Viviendas con drenaje": "VPH_DRENAJ",
        }

        indicador_vivienda = st.selectbox(
            "Indicador municipal de vivienda",
            list(indicadores_vivienda),
        )

        columna = indicadores_vivienda[indicador_vivienda]

        datos_vivienda = vivienda[
            ["cvegeo", "municipio", columna]
        ].sort_values(columna, ascending=False)

        st.bar_chart(
            datos_vivienda,
            x="municipio",
            y=columna,
        )

        st.dataframe(
            datos_vivienda,
            width="stretch",
            hide_index=True,
        )

        st.subheader("Distribucion geografica de vivienda")

        mapa_vivienda = mapa_datos.merge(
            vivienda[["cvegeo", "municipio", columna]],
            on="cvegeo",
            how="left",
            validate="one_to_one",
        )

        if mapa_vivienda[columna].isna().any():
            st.error(
                "Existen municipios sin datos censales. "
                "No se puede mostrar el mapa tematico."
            )
        else:
            figura_vivienda = px.choropleth_map(
                mapa_vivienda,
                geojson=mapa_vivienda.__geo_interface__,
                locations="cvegeo",
                featureidkey="properties.cvegeo",
                color=columna,
                hover_name="municipio",
                hover_data={
                    "cvegeo": True,
                    columna: ":,",
                },
                color_continuous_scale="Blues",
                center={
                    "lat": 19.20,
                    "lon": -103.85,
                },
                zoom=8,
                map_style="carto-positron",
                opacity=0.75,
                height=600,
            )

            figura_vivienda.update_layout(
                margin={"r": 0, "t": 0, "l": 0, "b": 0},
                coloraxis_colorbar_title=columna,
            )

            st.plotly_chart(
                figura_vivienda,
                width="stretch",
            )

            st.caption(
                "Fuente: INEGI, Censo 2020. "
                "Poligonos: Marco Geoestadistico 2026. "
                "La representacion utiliza valores absolutos, "
                "no tasas ni densidades."
            )

        st.caption(
            "Los valores son cantidades absolutas. "
            "Los indicadores pueden tener diferentes universos "
            "de referencia y no deben interpretarse como porcentajes."
        )
    else:
        st.warning(
            "No se encontro la tabla municipal del Censo 2020."
        )


with tab_mapa:
    st.subheader("Comparación de superficies municipales")

    superficies = mapa_datos[
        ["nomgeo", "superficie_km2", "clasificacion"]
    ].sort_values("superficie_km2", ascending=True).copy()

    superficies["superficie_km2"] = (
        superficies["superficie_km2"].round(2)
    )

    figura_superficies = px.bar(
        superficies,
        x="superficie_km2",
        y="nomgeo",
        orientation="h",
        color="clasificacion",
        text="superficie_km2",
        color_discrete_map={
            "Colima": "#2563eb",
            "Villa de Álvarez": "#f59e0b",
            "Otros municipios": "#94a3b8",
        },
        labels={
            "superficie_km2": "Superficie (km²)",
            "nomgeo": "Municipio",
            "clasificacion": "Municipios",
        },
        height=max(320, len(superficies) * 48 + 100),
    )

    figura_superficies.update_traces(
        texttemplate="%{x:,.2f} km²",
        textposition="outside",
        cliponaxis=False,
    )

    figura_superficies.update_layout(
        showlegend=False,
        yaxis={
            "categoryorder": "array",
            "categoryarray": superficies["nomgeo"].tolist(),
        },
        xaxis={
            "range": [
                0,
                float(superficies["superficie_km2"].max()) * 1.25,
            ],
        },
        margin={"l": 10, "r": 30, "t": 20, "b": 20},
    )

    st.plotly_chart(
        figura_superficies,
        width="stretch",
        key="comparacion_superficies",
    )

    st.caption(
        "Fuente: elaboración propia a partir del Marco "
        "Geoestadístico 2026 del INEGI."
    )



# INDICADORES ECONOMICOS

with tab_economia:

    st.subheader("Comportamiento histórico nacional")

    st.info(
        "Las series económicas tienen cobertura nacional. "
        "El filtro municipal no modifica sus valores "
        "ni representa estadísticas municipales."
    )

    if oro is None:

        st.warning(
            "La capa Oro E2 no está disponible localmente. "
            "Debe generarse mediante el pipeline del proyecto."
        )

    else:

        indicadores = sorted(
            oro["indicador"].unique().tolist()
        )

        indicador = st.selectbox(
            "Indicador económico",
            indicadores,
        )

        datos = oro[
            oro["indicador"] == indicador
        ].copy()

        fecha_min = datos["periodo"].min().date()
        fecha_max = datos["periodo"].max().date()

        periodo = st.date_input(
            "Periodo de análisis",
            value=(fecha_min, fecha_max),
            min_value=fecha_min,
            max_value=fecha_max,
        )

        if len(periodo) == 2:

            datos = datos[
                datos["periodo"].between(
                    pd.Timestamp(periodo[0]),
                    pd.Timestamp(periodo[1]),
                )
            ]

        datos = datos.sort_values("periodo")

        if "mes_calendario_cerrado" in datos.columns:
            abiertos = datos[
                datos["mes_calendario_cerrado"].astype(str).str.lower()
                == "false"
            ]

            if not abiertos.empty:
                st.warning(
                    "El periodo seleccionado incluye meses calendario "
                    "abiertos. Sus promedios son provisionales y "
                    "pueden cambiar al recibirse nuevas observaciones."
                )

            st.caption(
                "El cierre calendario no certifica que la cobertura "
                "de datos del mes est? completa."
            )
        else:
            st.info(
                "Esta versi?n de Oro todav?a no incluye el indicador "
                "de cierre calendario. No es posible identificar "
                "autom?ticamente los periodos provisionales."
            )

        if datos.empty:

            st.warning(
                "No existen registros en el periodo seleccionado."
            )

        else:

            ultimo = datos.iloc[-1]

            maximo = datos.loc[datos["valor"].idxmax()]
            minimo = datos.loc[datos["valor"].idxmin()]

            cambio = None

            if len(datos) >= 2:
                anterior = datos.iloc[-2]

                if (
                    ultimo["periodo"].to_period("M")
                    == anterior["periodo"].to_period("M") + 1
                ):
                    cambio = (
                        ultimo["valor"] - anterior["valor"]
                    )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Observaciones",
                len(datos),
            )

            c2.metric(
                "Promedio del periodo",
                f"{datos['valor'].mean():.2f} %",
            )

            c3.metric(
                "Último valor seleccionado",
                f"{ultimo['valor']:.2f} %",
            )

            c4, c5, c6 = st.columns(3)

            c4.metric(
                "Valor máximo",
                f"{maximo['valor']:.2f} %",
            )

            c4.caption(
                maximo["periodo"].strftime("%Y-%m")
            )

            c5.metric(
                "Valor mínimo",
                f"{minimo['valor']:.2f} %",
            )

            c5.caption(
                minimo["periodo"].strftime("%Y-%m")
            )

            c6.metric(
                "Cambio mensual",
                f"{cambio:+.2f} pp"
                if cambio is not None
                else "No disponible",
            )

            c6.caption(
                "Respecto al mes anterior seleccionado"
            )

            st.caption(
                f"Unidad: {ultimo['unidad']} | "
                f"Cobertura: {ultimo['cobertura']} | "
                "pp = puntos porcentuales."
            )


            st.subheader("Evolución histórica y tendencia")

            ventana = st.selectbox(
                "Periodo del promedio móvil",
                options=[3, 6, 12],
                index=2,
                format_func=lambda n: f"{n} meses",
                key="ventana_promedio_movil",
            )

            serie = (
                datos.set_index("periodo")["valor"]
                .sort_index()
                .asfreq("MS")
            )

            promedio_movil = serie.rolling(
                window=ventana,
                min_periods=ventana,
            ).mean()

            grafica = go.Figure()

            grafica.add_trace(
                go.Scatter(
                    x=serie.index,
                    y=serie,
                    mode="lines+markers"
                    if len(serie) <= 24
                    else "lines",
                    name="Valor mensual",
                    line={
                        "color": "#60a5fa",
                        "width": 1.8,
                    },
                    connectgaps=False,
                )
            )

            grafica.add_trace(
                go.Scatter(
                    x=promedio_movil.index,
                    y=promedio_movil,
                    mode="lines",
                    name=f"Promedio móvil ({ventana} meses)",
                    line={
                        "color": "#f59e0b",
                        "width": 3,
                    },
                    connectgaps=False,
                )
            )

            grafica.update_layout(
                title=indicador,
                xaxis_title="Periodo",
                xaxis_tickformat="%Y-%m",
                yaxis_title=ultimo["unidad"].capitalize(),
                hovermode="x unified",
                height=450,
                legend={
                    "orientation": "h",
                    "y": 1.12,
                },
            )

            if len(serie) == 1:
                grafica.update_xaxes(
                    range=[
                        pd.Timestamp(serie.index[0]).date() - timedelta(days=15),
                        pd.Timestamp(serie.index[0]).date() + timedelta(days=15),
                    ],
                    dtick="M1",
                )


            st.plotly_chart(
                grafica,
                width="stretch",
                key="evolucion_historica",
            )

            st.caption(
                "La línea azul muestra los valores originales. "
                "La línea naranja suaviza las fluctuaciones "
                "para facilitar la identificación de tendencias."
            )

            tendencias = promedio_movil.dropna()

            if len(tendencias) >= 2:
                diferencia = (
                    tendencias.iloc[-1]
                    - tendencias.iloc[0]
                )

                if diferencia > 0.005:
                    direccion = "ascendente"
                elif diferencia < -0.005:
                    direccion = "descendente"
                else:
                    direccion = "estable"

                st.info(
                    f"El promedio móvil presenta un cambio "
                    f"neto {direccion} de "
                    f"{diferencia:+.2f} puntos porcentuales "
                    "entre el primer y el último promedio "
                    "disponible del periodo seleccionado."
                )

            elif tendencias.empty:
                st.warning(
                    f"Se necesitan al menos {ventana} meses "
                    "consecutivos para calcular el promedio móvil."
                )


            st.divider()

            st.subheader("Comparación económica anual")

            anual = (
                datos.assign(
                    anio=datos["periodo"].dt.year
                )
                .groupby("anio", as_index=False)
                .agg(
                    promedio=("valor", "mean"),
                    minimo=("valor", "min"),
                    maximo=("valor", "max"),
                    meses=("periodo", "nunique"),
                )
            )

            anual["anio"] = anual["anio"].astype(str)

            anual["cobertura_anual"] = (
                anual["meses"]
                .map(
                    lambda n: "12 meses"
                    if n == 12
                    else "Año parcial"
                )
            )

            figura_anual = px.bar(
                anual,
                x="anio",
                y="promedio",
                color="cobertura_anual",
                text_auto=".2f",
                hover_data={
                    "meses": True,
                    "minimo": ":.2f",
                    "maximo": ":.2f",
                },
                color_discrete_map={
                    "12 meses": "#2563eb",
                    "Año parcial": "#f59e0b",
                },
                labels={
                    "anio": "Año",
                    "promedio": "Promedio mensual (%)",
                    "meses": "Meses disponibles",
                    "minimo": "Valor mínimo",
                    "maximo": "Valor máximo",
                    "cobertura_anual": "Cobertura",
                },
            )

            figura_anual.update_layout(
                height=450,
                xaxis_type="category",
                xaxis_categoryorder="array",
                xaxis_categoryarray=anual["anio"].tolist(),
                yaxis_title=ultimo["unidad"].capitalize(),
                legend_title_text="Cobertura anual",
            )

            st.plotly_chart(
                figura_anual,
                width="stretch",
                key="comparacion_anual",
            )

            mayor = anual.loc[
                anual["promedio"].idxmax()
            ]

            menor = anual.loc[
                anual["promedio"].idxmin()
            ]

            st.info(
                f"El año {mayor['anio']} presenta el mayor "
                f"promedio observado: "
                f"{mayor['promedio']:.2f} %, "
                f"con {mayor['meses']} meses disponibles. "
                f"El menor corresponde a {menor['anio']}, "
                f"con {menor['promedio']:.2f} % "
                f"y {menor['meses']} meses disponibles."
            )

            st.caption(
                "Las barras azules contienen 12 observaciones "
                "mensuales y las naranjas corresponden a años "
                "parciales. Los promedios no representan "
                "inflación anual acumulada. El último mes "
                "capturado también puede estar incompleto."
            )


            st.divider()

            st.subheader("Variaciones mensuales")

            variaciones = (
                serie.diff()
                .dropna()
                .rename("variacion")
                .reset_index()
            )

            if variaciones.empty:

                st.warning(
                    "Se necesitan al menos dos meses "
                    "consecutivos para calcular variaciones."
                )

            else:

                variaciones["direccion"] = (
                    variaciones["variacion"].map(
                        lambda v: "Aumento" if v > 0
                        else "Disminución" if v < 0
                        else "Sin cambio"
                    )
                )

                figura_variaciones = px.bar(
                    variaciones,
                    x="periodo",
                    y="variacion",
                    color="direccion",
                    color_discrete_map={
                        "Aumento": "#16a34a",
                        "Disminución": "#dc2626",
                        "Sin cambio": "#94a3b8",
                    },
                    labels={
                        "periodo": "Periodo",
                        "variacion": "Cambio mensual (pp)",
                        "direccion": "Dirección",
                    },
                    hover_data={
                        "variacion": ":.2f",
                    },
                )

                figura_variaciones.add_hline(
                    y=0,
                    line_color="#94a3b8",
                )

                figura_variaciones.update_layout(
                    height=450,
                    barmode="overlay",
                    hovermode="x unified",
                )

                st.plotly_chart(
                    figura_variaciones,
                    width="stretch",
                    key="variaciones_mensuales",
                )

                aumentos = int(
                    (variaciones["variacion"] > 0).sum()
                )

                disminuciones = int(
                    (variaciones["variacion"] < 0).sum()
                )

                sin_cambio = int(
                    (variaciones["variacion"] == 0).sum()
                )

                v1, v2, v3 = st.columns(3)

                v1.metric("Meses con aumento", aumentos)

                v2.metric(
                    "Meses con disminución",
                    disminuciones,
                )

                v3.metric(
                    "Meses sin cambio",
                    sin_cambio,
                )

                mayor_cambio = variaciones.loc[
                    variaciones["variacion"].abs().idxmax()
                ]

                st.info(
                    "El mayor cambio mensual en magnitud "
                    "se presentó en "
                    f"{mayor_cambio['periodo']:%Y-%m}, "
                    "con una variación de "
                    f"{mayor_cambio['variacion']:+.2f} "
                    "puntos porcentuales."
                )

                st.caption(
                    "Cada barra representa la diferencia "
                    "respecto al mes anterior. "
                    "Verde indica aumento y rojo disminución. "
                    "Los colores no implican que el cambio "
                    "sea favorable o desfavorable."
                )


            st.divider()

            st.subheader("Mapa de calor histórico")

            meses = [
                "Ene", "Feb", "Mar", "Abr",
                "May", "Jun", "Jul", "Ago",
                "Sep", "Oct", "Nov", "Dic",
            ]

            datos_calor = datos.assign(
                anio=datos["periodo"].dt.year,
                mes=datos["periodo"].dt.month,
            )

            matriz = datos_calor.pivot_table(
                index="anio",
                columns="mes",
                values="valor",
                aggfunc="mean",
            )

            matriz = matriz.reindex(
                columns=range(1, 13)
            ).sort_index()

            matriz.columns = meses

            figura_calor = go.Figure(
                data=go.Heatmap(
                    z=matriz.to_numpy(),
                    x=meses,
                    y=matriz.index.astype(str),
                    colorscale="Viridis",
                    texttemplate="%{z:.2f}",
                    hoverongaps=False,
                    colorbar={
                        "title": ultimo["unidad"],
                    },
                    hovertemplate=(
                        "Año: %{y}<br>"
                        "Mes: %{x}<br>"
                        "Valor: %{z:.2f} %"
                        "<extra></extra>"
                    ),
                )
            )

            figura_calor.update_layout(
                height=max(
                    450,
                    len(matriz) * 28 + 100,
                ),
                xaxis_title="Mes",
                yaxis_title="Año",
                yaxis={
                    "type": "category",
                    "autorange": "reversed",
                },
                margin={
                    "l": 50,
                    "r": 30,
                    "t": 30,
                    "b": 40,
                },
            )

            st.plotly_chart(
                figura_calor,
                width="stretch",
                key="mapa_calor_historico",
            )

            st.info(
                "El valor más alto del periodo corresponde a "
                f"{maximo['periodo']:%Y-%m}, "
                f"con {maximo['valor']:.2f} %. "
                "El valor más bajo corresponde a "
                f"{minimo['periodo']:%Y-%m}, "
                f"con {minimo['valor']:.2f} %."
            )

            st.caption(
                "Los colores oscuros representan valores "
                "más bajos y los claros valores más altos. "
                "Las celdas vacías indican meses sin datos "
                "dentro del periodo seleccionado. "
                "No representan valores iguales a cero."
            )


            st.divider()

            st.subheader("Relación entre inflación y TIIE")

            st.caption(
                "Comparación de los indicadores nacionales "
                "durante los meses coincidentes."
            )

            inflacion = oro.loc[
                oro["serie_id"] == "910402",
                ["periodo", "valor"],
            ].rename(
                columns={"valor": "inflacion"}
            )

            tiie = oro.loc[
                oro["serie_id"] == "SF43783",
                ["periodo", "valor"],
            ].rename(
                columns={"valor": "tiie"}
            )

            relacionados = inflacion.merge(
                tiie,
                on="periodo",
                how="inner",
                validate="one_to_one",
            )

            relacionados = relacionados.loc[
                relacionados["periodo"].between(
                    datos["periodo"].min(),
                    datos["periodo"].max(),
                )
            ].dropna(
                subset=["inflacion", "tiie"]
            ).sort_values("periodo").copy()

            if (
                len(relacionados) < 3
                or relacionados["inflacion"].nunique() < 2
                or relacionados["tiie"].nunique() < 2
            ):

                st.warning(
                    "No existen suficientes valores "
                    "coincidentes y distintos para "
                    "calcular la correlación."
                )

            else:

                correlacion = relacionados[
                    "inflacion"
                ].corr(
                    relacionados["tiie"]
                )

                magnitud = abs(correlacion)

                if magnitud >= 0.70:
                    intensidad = "fuerte"
                elif magnitud >= 0.30:
                    intensidad = "moderada"
                else:
                    intensidad = "débil"

                if magnitud < 0.005:
                    direccion_corr = "prácticamente nula"
                elif correlacion > 0:
                    direccion_corr = f"positiva {intensidad}"
                else:
                    direccion_corr = f"negativa {intensidad}"

                r1, r2, r3 = st.columns(3)

                r1.metric(
                    "Meses comparados",
                    len(relacionados),
                )

                r2.metric(
                    "Correlación de Pearson",
                    f"{correlacion:.3f}",
                )

                r3.metric(
                    "Tipo de relación",
                    direccion_corr.capitalize(),
                )

                relacionados["mes"] = (
                    relacionados["periodo"]
                    .dt.strftime("%Y-%m")
                )

                relacionados["anio"] = (
                    relacionados["periodo"].dt.year
                )

                figura_correlacion = px.scatter(
                    relacionados,
                    x="inflacion",
                    y="tiie",
                    color="anio",
                    color_continuous_scale="Viridis",
                    hover_name="mes",
                    hover_data={
                        "inflacion": ":.2f",
                        "tiie": ":.2f",
                    },
                    labels={
                        "inflacion": (
                            "Inflación mensual de servicios (%)"
                        ),
                        "tiie": (
                            "TIIE a 28 días (% anual)"
                        ),
                        "anio": "Año",
                    },
                )

                figura_correlacion.update_traces(
                    marker={
                        "size": 9,
                        "opacity": 0.75,
                    }
                )

                figura_correlacion.update_layout(
                    height=500,
                )

                st.plotly_chart(
                    figura_correlacion,
                    width="stretch",
                    key="correlacion_economica",
                )

                st.info(
                    f"Se observa una relación "
                    f"{direccion_corr}, con un coeficiente "
                    f"de Pearson de {correlacion:.3f}, "
                    f"a partir de {len(relacionados)} "
                    "meses coincidentes."
                )

                st.caption(
                    "Cada punto representa un mes. "
                    "La escala de colores identifica el año. "
                    "La clasificación de intensidad es "
                    "orientativa. Correlación no implica "
                    "causalidad. Las tendencias temporales "
                    "pueden influir en el resultado."
                )

                st.caption(
                    "Fuentes: INEGI, indicador 910402; "
                    "Banco de México, serie SF43783. "
                    "La inflación es una variación mensual "
                    "y la TIIE es una tasa anual promediada "
                    "por mes. Ambas tienen cobertura nacional."
                )


            st.dataframe(
                datos[
                    [
                        "periodo",
                        "fuente",
                        "indicador",
                        "valor",
                        "unidad",
                        "cobertura",
                    ]
                ],
                width="stretch",
                hide_index=True,
            )


# CALIDAD DE DATOS

with tab_calidad:

    st.subheader("Validación geoespacial")

    validas = int(
        municipios.geometry.is_valid.sum()
    )

    correctas = int(
        union["asignacion_correcta"].sum()
    )

    sin_asignar = int(
        union["cvegeo"].isna().sum()
    )

    duplicadas = int(
        municipios["cvegeo"].duplicated().sum()
    )

    porcentaje_correctas = (
        correctas / len(union) * 100
        if len(union) else 0
    )

    q1, q2, q3, q4 = st.columns(4)

    q1.metric(
        "Geometrías válidas",
        f"{validas}/{len(municipios)}",
    )

    q2.metric(
        "Porcentaje de asignaciones correctas",
        f"{porcentaje_correctas:.2f} %",
    )

    q3.metric(
        "Puntos sin municipio",
        sin_asignar,
    )

    q4.metric(
        "Claves duplicadas",
        duplicadas,
    )

    resumen_espacial = pd.DataFrame({
        "Validación": [
            "Geometrías",
            "Asignaciones espaciales",
        ],
        "Correctos": [
            validas,
            correctas,
        ],
        "Incorrectos": [
            len(municipios) - validas,
            len(union) - correctas,
        ],
    })

    figura_calidad_espacial = px.bar(
        resumen_espacial,
        x="Validación",
        y=["Correctos", "Incorrectos"],
        barmode="group",
        color_discrete_map={
            "Correctos": "#16a34a",
            "Incorrectos": "#dc2626",
        },
        labels={
            "value": "Cantidad",
            "variable": "Resultado",
        },
        height=350,
    )

    figura_calidad_espacial.update_layout(
        margin={"l": 10, "r": 10, "t": 20, "b": 20},
        yaxis={"dtick": 1},
        legend_title_text="Resultado",
    )

    st.plotly_chart(
        figura_calidad_espacial,
        width="stretch",
        key="calidad_geoespacial",
    )

    if (
        len(municipios) > 0
        and len(union) > 0
        and validas == len(municipios)
        and correctas == len(union)
        and sin_asignar == 0
        and duplicadas == 0
    ):
        st.success(
            "Todas las validaciones geoespaciales mostradas "
            "se cumplen correctamente."
        )
    else:
        st.warning(
            "Se detectaron incidencias en las validaciones "
            "geoespaciales."
        )

    calidad = pd.DataFrame(
        {
            "Indicador": [
                "Geometrías válidas",
                "Asignaciones correctas",
                "Puntos sin municipio",
                "Claves municipales duplicadas",
                "Sistema de coordenadas",
            ],
            "Resultado": [
                f"{validas}/{len(municipios)}",
                f"{correctas}/{len(union)}",
                str(sin_asignar),
                str(
                    municipios["cvegeo"]
                    .duplicated()
                    .sum()
                ),
                str(municipios.crs),
            ],
        }
    )

    st.dataframe(
        calidad,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Evidencia de unión espacial")

    st.dataframe(
        union,
        width="stretch",
        hide_index=True,
    )

    st.download_button(
        "Descargar evidencia geoespacial CSV",
        data=union.to_csv(index=False).encode("utf-8-sig"),
        file_name="union_espacial_municipios_e2.csv",
        mime="text/csv",
    )


    st.divider()

    st.subheader("Calidad de datos económicos — ISO 25012")

    ruta_metricas = RAIZ / "data/reportes/metricas_iso25012_e2.csv"

    if ruta_metricas.is_file():

        metricas_iso = pd.read_csv(ruta_metricas)

        figura_iso25012 = px.bar(
            metricas_iso,
            x="resultado_porcentaje",
            y="caracteristica",
            orientation="h",
            text="resultado_porcentaje",
            hover_data=[
                "numerador",
                "denominador",
                "formula",
                "limitacion",
            ],
            color_discrete_sequence=["#16a34a"],
            labels={
                "resultado_porcentaje": "Cumplimiento (%)",
                "caracteristica": "Característica evaluada",
            },
            height=420,
        )

        figura_iso25012.update_traces(
            texttemplate="%{x:.2f} %",
            textposition="inside",
        )

        figura_iso25012.update_layout(
            xaxis_range=[0, 105],
            yaxis_autorange="reversed",
            margin={"l": 10, "r": 20, "t": 20, "b": 20},
        )

        st.plotly_chart(
            figura_iso25012,
            width="stretch",
            key="calidad_iso25012",
        )

        st.caption(
            "Resultados documentados en E2. "
            "Estas métricas no constituyen una certificación "
            "integral de ISO 25012."
        )

        with st.expander("Consultar evidencia y limitaciones"):
            st.dataframe(
                metricas_iso,
                width="stretch",
                hide_index=True,
            )

    else:
        st.warning("Reporte ISO 25012 no disponible.")

    st.divider()

    st.subheader("Validación del proceso de integración")

    ruta_validacion = RAIZ / "data/reportes/validacion_calidad.csv"

    if ruta_validacion.is_file():

        validacion = pd.read_csv(ruta_validacion)

        total_registros = int(
            validacion["registros"].sum()
        )

        aprobados = int(
            validacion["registros_aprobados"].sum()
        )

        errores = int(
            validacion["errores_detectados"].sum()
        )

        rechazados = total_registros - aprobados

        a1, a2, a3, a4 = st.columns(4)

        a1.metric("Registros evaluados", total_registros)
        a2.metric("Registros aprobados", aprobados)
        a3.metric("Registros no aprobados", rechazados)
        a4.metric("Errores detectados", errores)

        if total_registros > 0:

            resumen_validacion = pd.DataFrame({
                "Estado": ["Aprobados", "No aprobados"],
                "Registros": [aprobados, rechazados],
            })

            figura_validacion = px.pie(
                resumen_validacion,
                names="Estado",
                values="Registros",
                hole=0.65,
                color="Estado",
                color_discrete_map={
                    "Aprobados": "#16a34a",
                    "No aprobados": "#dc2626",
                },
                height=350,
            )

            figura_validacion.update_traces(
                textinfo="label+percent",
            )

            figura_validacion.add_annotation(
                text=f"{aprobados / total_registros:.1%}",
                x=0.5,
                y=0.5,
                font={"size": 28},
                showarrow=False,
            )

            st.plotly_chart(
                figura_validacion,
                width="stretch",
                key="validacion_integracion",
            )

        st.caption(
            "Evidencia del reporte de validación de E2. "
            "No representa una auditoría continua."
        )

    else:
        st.warning("Reporte de validación no disponible.")

    st.divider()

    st.subheader("Completitud de las fuentes originales")

    ruta_diagnostico = RAIZ / "data/reportes/diagnostico_calidad.csv"

    if ruta_diagnostico.is_file():

        diagnostico_fuentes = pd.read_csv(ruta_diagnostico)

        diagnostico_fuentes["fuente"] = (
            diagnostico_fuentes["fuente"].str.upper()
        )

        figura_completitud = px.bar(
            diagnostico_fuentes,
            x="fuente",
            y="completitud_porcentaje",
            color="fuente",
            text="completitud_porcentaje",
            hover_data=[
                "registros",
                "faltantes",
                "duplicados_fecha",
                "valores_invalidos",
            ],
            color_discrete_map={
                "INEGI": "#2563eb",
                "BANXICO": "#f59e0b",
            },
            labels={
                "fuente": "Fuente",
                "completitud_porcentaje": "Completitud (%)",
            },
            height=380,
        )

        figura_completitud.update_traces(
            texttemplate="%{y:.2f} %",
            textposition="outside",
        )

        figura_completitud.update_layout(
            yaxis_range=[0, 110],
            showlegend=False,
        )

        st.plotly_chart(
            figura_completitud,
            width="stretch",
            key="completitud_fuentes",
        )

        st.caption(
            "Diagnóstico de los archivos originales evaluados en E2, "
            "antes de la integración mensual."
        )

    rutas_limpieza = [
        RAIZ / "data/reportes/resumen_limpieza_inegi.csv",
        RAIZ / "data/reportes/resumen_limpieza_banxico.csv",
    ]

    if all(ruta.is_file() for ruta in rutas_limpieza):

        limpieza = pd.concat(
            [
                pd.read_csv(ruta, dtype={"serie_id": str})
                for ruta in rutas_limpieza
            ],
            ignore_index=True,
        )

        limpieza["fuente"] = limpieza["fuente"].str.upper()

        st.subheader("Registros válidos y faltantes")

        figura_limpieza = px.bar(
            limpieza,
            x="fuente",
            y=[
                "numericos_validos",
                "faltantes_no_publicados",
            ],
            barmode="stack",
            color_discrete_map={
                "numericos_validos": "#16a34a",
                "faltantes_no_publicados": "#f59e0b",
            },
            labels={
                "fuente": "Fuente",
                "value": "Registros",
                "variable": "Resultado",
            },
            height=380,
        )

        figura_limpieza.for_each_trace(
            lambda traza: traza.update(
                name={
                    "numericos_validos": "Valores numéricos válidos",
                    "faltantes_no_publicados": "Faltantes no publicados",
                }.get(traza.name, traza.name)
            )
        )

        st.plotly_chart(
            figura_limpieza,
            width="stretch",
            key="limpieza_fuentes",
        )

        st.info(
            "Los registros faltantes no fueron imputados. "
            "Los valores atípicos se identificaron mediante "
            "IQR como alertas, no como errores automáticos."
        )

        with st.expander("Consultar resultados de limpieza"):
            st.dataframe(
                limpieza,
                width="stretch",
                hide_index=True,
            )

    st.divider()

    st.subheader("Calidad de la matriz multivariada de vivienda")

    ruta_matriz = RAIZ / "data/reportes/e3_matriz.csv"

    if ruta_matriz.is_file():

        matriz_vivienda = pd.read_csv(
            ruta_matriz,
            dtype={"cvegeo": str},
        )

        variables_calidad = [
            "agua_pct",
            "drenaje_pct",
            "electricidad_pct",
            "lavadora_pct",
            "internet_pct",
            "ocupantes_por_cuarto",
        ]

        if set(variables_calidad).issubset(matriz_vivienda.columns):

            valores = matriz_vivienda[variables_calidad]

            total_celdas = valores.size

            faltantes_pca = int(
                valores.isna().sum().sum()
            )

            completitud_pca = (
                (total_celdas - faltantes_pca) / total_celdas * 100
                if total_celdas else 0
            )

            p1, p2, p3, p4 = st.columns(4)

            p1.metric("Municipios analizados", len(matriz_vivienda))
            p2.metric("Variables del PCA", len(variables_calidad))
            p3.metric("Valores faltantes", faltantes_pca)
            p4.metric("Completitud PCA", f"{completitud_pca:.2f} %")

            resumen_pca = pd.DataFrame({
                "Variable": [
                    "Agua",
                    "Drenaje",
                    "Electricidad",
                    "Lavadora",
                    "Internet",
                    "Ocupantes por cuarto",
                ],
                "Presentes": valores.notna().sum().to_numpy(),
                "Faltantes": valores.isna().sum().to_numpy(),
            })

            figura_calidad_pca = px.bar(
                resumen_pca,
                x="Variable",
                y=["Presentes", "Faltantes"],
                barmode="stack",
                color_discrete_map={
                    "Presentes": "#16a34a",
                    "Faltantes": "#dc2626",
                },
                labels={
                    "value": "Observaciones",
                    "variable": "Estado",
                },
                height=380,
            )

            st.plotly_chart(
                figura_calidad_pca,
                width="stretch",
                key="completitud_matriz_pca",
            )

            st.caption(
                "Fuente: INEGI, Censo 2020, ITER Colima. "
                "La completitud mide presencia de valores, "
                "no demuestra su exactitud ni normalidad."
            )

        else:
            st.warning("La matriz no contiene todas las variables requeridas.")

    else:
        st.warning("Matriz multivariada no disponible.")


    st.divider()

    st.subheader("Distribución de registros económicos por fuente")

    if oro is not None and not oro.empty:

        distribucion = (
            oro.groupby("fuente", as_index=False)
            .agg(
                registros=("valor", "size"),
                inicio=("periodo", "min"),
                fin=("periodo", "max"),
            )
        )

        distribucion["fuente"] = (
            distribucion["fuente"].str.upper()
        )

        total_fuentes = int(
            distribucion["registros"].sum()
        )

        distribucion["porcentaje"] = (
            distribucion["registros"]
            / total_fuentes * 100
        )

        figura_distribucion_fuentes = px.pie(
            distribucion,
            names="fuente",
            values="registros",
            hole=0.65,
            color="fuente",
            color_discrete_map={
                "INEGI": "#2563eb",
                "BANXICO": "#f59e0b",
            },
            hover_data=[
                "inicio",
                "fin",
            ],
            height=400,
        )

        figura_distribucion_fuentes.update_traces(
            textinfo="label+percent",
        )

        figura_distribucion_fuentes.add_annotation(
            text=f"{total_fuentes:,}",
            x=0.5,
            y=0.5,
            font={"size": 30},
            showarrow=False,
        )

        d1, d2 = st.columns([1, 1])

        with d1:

            st.plotly_chart(
                figura_distribucion_fuentes,
                width="stretch",
                key="distribucion_fuentes_oro",
            )

        with d2:

            st.markdown("**Cobertura temporal por fuente**")

            tabla_fuentes = distribucion.copy()

            tabla_fuentes["inicio"] = (
                tabla_fuentes["inicio"].dt.strftime("%Y-%m")
            )

            tabla_fuentes["fin"] = (
                tabla_fuentes["fin"].dt.strftime("%Y-%m")
            )

            tabla_fuentes["porcentaje"] = (
                tabla_fuentes["porcentaje"].round(2)
            )

            tabla_fuentes = tabla_fuentes.rename(
                columns={
                    "fuente": "Fuente",
                    "registros": "Registros",
                    "inicio": "Primer periodo",
                    "fin": "Último periodo",
                    "porcentaje": "Participación (%)",
                }
            )

            st.dataframe(
                tabla_fuentes,
                width="stretch",
                hide_index=True,
            )

        st.caption(
            "Distribución calculada sobre la capa Oro económica. "
            "Cada registro corresponde a una observación mensual. "
            "La cantidad de registros no representa una medida "
            "de importancia o calidad de cada institución."
        )

        st.caption(
            "Las series tienen cobertura nacional y no se "
            "modifican mediante el filtro municipal."
        )

    else:

        st.warning(
            "La capa Oro económica no está disponible."
        )


# TRAZABILIDAD

with tab_linaje:

    st.subheader("Arquitectura y flujo de los datos")

    st.markdown(
        "El observatorio conserva la procedencia de los datos "
        "desde sus fuentes originales hasta los productos "
        "estadísticos y geoespaciales."
    )

    figura_linaje = go.Figure(
        go.Sankey(
            arrangement="fixed",
            node={
                "pad": 25,
                "thickness": 24,
                "line": {
                    "color": "#64748b",
                    "width": 0.5,
                },
                "label": [
                    "INEGI / Banxico",
                    "Marco Geoestadístico 2026",
                    "Censo INEGI 2020",
                    "Bronce: JSON",
                    "Geometrías originales",
                    "Bronce: ZIP censal",
                    "Plata: integración mensual",
                    "Plata: geometrías validadas",
                    "Matriz municipal y PCA",
                    "Oro: indicadores económicos",
                    "Producto: unión espacial",
                    "Oro: resultados PCA",
                    "Observatorio Streamlit",
                ],
                "color": [
                    "#2563eb",
                    "#2563eb",
                    "#2563eb",
                    "#b87333",
                    "#b87333",
                    "#b87333",
                    "#94a3b8",
                    "#94a3b8",
                    "#94a3b8",
                    "#eab308",
                    "#eab308",
                    "#eab308",
                    "#16a34a",
                ],
                "x": [
                    0.02, 0.02, 0.02,
                    0.24, 0.24, 0.24,
                    0.48, 0.48, 0.48,
                    0.72, 0.72, 0.72,
                    0.98,
                ],
                "y": [
                    0.15, 0.50, 0.85,
                    0.15, 0.50, 0.85,
                    0.15, 0.50, 0.85,
                    0.15, 0.50, 0.85,
                    0.50,
                ],
                "hovertemplate": "%{label}<extra></extra>",
            },
            link={
                "source": [
                    0, 1, 2,
                    3, 4, 5,
                    6, 7, 8,
                    9, 10, 11,
                ],
                "target": [
                    3, 4, 5,
                    6, 7, 8,
                    9, 10, 11,
                    12, 12, 12,
                ],
                "value": [1] * 12,
                "color": ["rgba(148,163,184,0.25)"] * 12,
                "hovertemplate": (
                    "%{source.label} a %{target.label}"
                    "<extra></extra>"
                ),
            },
        )
    )

    figura_linaje.update_layout(
        height=500,
        font={"size": 13},
        margin={
            "l": 20,
            "r": 20,
            "t": 30,
            "b": 30,
        },
    )

    st.plotly_chart(
        figura_linaje,
        width="stretch",
        key="diagrama_trazabilidad",
    )

    st.caption(
        "Diagrama conceptual de dependencias entre productos. "
        "El grosor de las conexiones no representa cantidades "
        "de registros ni volúmenes de datos."
    )

    st.info(
        "El procesamiento censal genera directamente la matriz "
        "municipal y los resultados PCA. No requiere una capa "
        "Plata censal persistida independiente."
    )

    st.divider()


    st.subheader("Procedencia geoespacial")

    st.dataframe(
        mapa_datos[
            [
                "cvegeo",
                "nomgeo",
                "fuente",
                "edicion",
                "archivo_origen",
                "sha256_origen",
                "procesado_utc",
            ]
        ],
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "La fecha de procesamiento no equivale "
        "a la fecha original de ingesta."
    )

    st.subheader("Linaje económico: Oro a Bronce")

    if oro is not None:

        columnas_linaje = [
            "periodo",
            "fuente",
            "serie_id",
            "archivo_origen",
            "fecha_ingesta_utc",
        ]

        if all(columna in oro.columns for columna in columnas_linaje):
            st.dataframe(
                oro[columnas_linaje],
                width="stretch",
                hide_index=True,
            )
        else:
            st.warning(
                "La version publicada de Oro todavia no incluye "
                "trazabilidad. Pendiente de actualizar el pipeline."
            )

    else:

        st.warning("Capa Oro no disponible.")

    st.divider()

    st.subheader("Linaje de vivienda y análisis multivariado")

    ruta_linaje_pca = RAIZ / "data/reportes/e3_matriz.csv"

    if ruta_linaje_pca.is_file():

        linaje_pca = pd.read_csv(
            ruta_linaje_pca,
            dtype={"cvegeo": str},
        )

        columnas_linaje = [
            "cvegeo",
            "municipio",
            "anio",
            "fuente",
            "archivo_origen",
            "sha256_origen",
        ]

        if set(columnas_linaje).issubset(linaje_pca.columns):

            st.dataframe(
                linaje_pca[columnas_linaje],
                width="stretch",
                hide_index=True,
            )

            st.download_button(
                "Descargar trazabilidad del PCA",
                data=linaje_pca[columnas_linaje]
                .to_csv(index=False)
                .encode("utf-8-sig"),
                file_name="linaje_pca_e3.csv",
                mime="text/csv",
                key="descargar_linaje_pca",
            )

        else:
            st.warning("El reporte no contiene el linaje completo.")

        st.caption(
            "Fuente: INEGI, Censo de Población y Vivienda 2020, "
            "ITER Colima. La huella SHA-256 permite comprobar "
            "la integridad del archivo original utilizado."
        )

    else:
        st.warning("La matriz de vivienda no está disponible.")


# ANÁLISIS MULTIVARIADO E3

with tab_pca:
    st.subheader("Análisis de Componentes Principales (PCA)")

    st.markdown(
        "Esta sección presentará los resultados del análisis "
        "multivariado de los municipios de Colima."
    )

    rutas_pca = {
        "Puntuaciones": RUTA_PCA_SCORES,
        "Cargas": RUTA_PCA_CARGAS,
        "Varianza explicada": RUTA_PCA_VARIANZA,
    }

    faltantes = [
        nombre
        for nombre, ruta in rutas_pca.items()
        if not ruta.is_file()
    ]

    if faltantes:
        st.info(
            "Los resultados del PCA aún no están disponibles. "
            "Esta sección se actualizará cuando se incorporen "
            "los archivos del análisis estadístico."
        )

    else:
        try:
            scores = pd.read_csv(RUTA_PCA_SCORES)
            cargas = pd.read_csv(RUTA_PCA_CARGAS)
            varianza = pd.read_csv(RUTA_PCA_VARIANZA)

        except (OSError, ValueError, pd.errors.ParserError) as error:
            st.error(f"No fue posible cargar los resultados PCA: {error}")

        else:
            st.success("Resultados PCA cargados correctamente.")


            # Visualizacion e interpretacion de PCA - E3
            columnas_scores = {"municipio", "PC1", "PC2"}
            columnas_varianza = {
                "componente",
                "varianza_explicada_pct",
                "varianza_acumulada_pct",
            }

            if (
                columnas_scores.issubset(scores.columns)
                and columnas_varianza.issubset(varianza.columns)
            ):
                componentes = varianza.set_index("componente")
                pc1_pct = float(
                    componentes.loc["PC1", "varianza_explicada_pct"]
                )
                pc2_pct = float(
                    componentes.loc["PC2", "varianza_explicada_pct"]
                )
                acumulada_pct = float(
                    componentes.loc["PC2", "varianza_acumulada_pct"]
                )

                c1, c2, c3 = st.columns(3)
                c1.metric("Varianza PC1", f"{pc1_pct:.2f} %")
                c2.metric("Varianza PC2", f"{pc2_pct:.2f} %")
                c3.metric(
                    "Varianza acumulada PC1 + PC2",
                    f"{acumulada_pct:.2f} %",
                )

                st.subheader("Distribuci\u00f3n municipal: PC1 y PC2")

                figura_scores = px.scatter(
                    scores,
                    x="PC1",
                    y="PC2",
                    text="municipio",
                    hover_name="municipio",
                    hover_data={"cvegeo": True},
                    labels={
                        "PC1": f"PC1 ({pc1_pct:.2f} %)",
                        "PC2": f"PC2 ({pc2_pct:.2f} %)",
                    },
                    title="Posici\u00f3n de los municipios en el PCA",
                )
                figura_scores.update_traces(
                    textposition="top center",
                    marker={"size": 12},
                )
                figura_scores.add_hline(
                    y=0,
                    line_dash="dash",
                    line_color="gray",
                )
                figura_scores.add_vline(
                    x=0,
                    line_dash="dash",
                    line_color="gray",
                )
                figura_scores.update_layout(
                    height=600,
                    margin={"l": 30, "r": 30, "t": 60, "b": 30},
                )

                st.plotly_chart(
                    figura_scores,
                    width="stretch",
                    key="pca_municipios_pc1_pc2",
                )

                st.caption(
                    "Cada punto representa un municipio de Colima. "
                    "La cercan\u00eda refleja similitud relativa en "
                    "los dos componentes representados; no implica "
                    "una agrupaci\u00f3n estad\u00edstica formal."
                )

                st.subheader("Interpretaci\u00f3n de componentes")

                st.markdown(
                    "**PC1 - Condiciones generales de vivienda:** "
                    "se relaciona positivamente con agua, drenaje, "
                    "electricidad, lavadora e internet, y "
                    "negativamente con ocupantes por cuarto. "
                    "Resume un contraste de condiciones de vivienda."
                )

                st.markdown(
                    "**PC2 - Diferencias entre perfiles de vivienda:** "
                    "contrasta principalmente lavadora e internet "
                    "con drenaje, electricidad, agua y ocupantes "
                    "por cuarto, de acuerdo con las cargas obtenidas."
                )

                st.info(
                    "Colima y Villa de \u00c1lvarez presentan "
                    "posiciones relativamente cercanas. "
                    "Minatitl\u00e1n y Tecom\u00e1n muestran "
                    "posiciones diferenciadas en el plano. "
                    "Son observaciones exploratorias, no grupos "
                    "confirmados mediante clustering."
                )

                st.caption(
                    "Interpretaciones basadas en las cargas PCA "
                    "del Censo 2020. El signo de los componentes "
                    "es convencional y no representa causalidad."
                )

                st.subheader("Varianza explicada por componente")

                figura_varianza = px.bar(
                    varianza,
                    x="componente",
                    y="varianza_explicada_pct",
                    text="varianza_explicada_pct",
                    labels={
                        "componente": "Componente",
                        "varianza_explicada_pct": "Varianza explicada (%)",
                    },
                )
                figura_varianza.update_traces(
                    texttemplate="%{y:.2f} %",
                    textposition="outside",
                )
                figura_varianza.update_layout(
                    yaxis_range=[0, 85],
                    height=400,
                )

                st.plotly_chart(
                    figura_varianza,
                    width="stretch",
                    key="pca_varianza_componentes",
                )

            else:
                st.warning(
                    "Las salidas PCA no contienen todas las "
                    "columnas necesarias para las visualizaciones."
                )

            st.subheader("Puntuaciones municipales")
            st.dataframe(scores, hide_index=True)

            st.subheader("Cargas de las variables")
            st.dataframe(cargas, hide_index=True)

            st.subheader("Varianza explicada")
            st.dataframe(varianza, hide_index=True)

st.divider()

st.caption(
    "Trusted Data Lab | Observatorio de Vivienda "
    "y Costos de Colima | E3"
)
