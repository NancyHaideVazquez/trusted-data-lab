
from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]

RUTA_MAPA = RAIZ / "data/plata/municipios_colima_2026.gpkg"

RUTA_ORO = RAIZ / "data/oro/indicadores_mensuales_e2.csv"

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
    "Trusted Data Lab | Entrega E2 | "
    "Ingeniería de Datos, Estadística y Calidad"
)

st.markdown(
    """
    Este observatorio integra información económica nacional
    y datos geoespaciales del estado de Colima, con énfasis
    territorial en Colima y Villa de Álvarez.
    """
)


@st.cache_data
def cargar_datos():
    municipios = gpd.read_file(RUTA_MAPA)

    municipios = municipios.to_crs(epsg=4326)

    municipios["cvegeo"] = municipios["cvegeo"].astype(str)

    union = pd.read_csv(
        RUTA_UNION,
        dtype={"cvegeo": str, "clave_esperada": str},
    )

    oro = None

    if RUTA_ORO.is_file():
        oro = pd.read_csv(
            RUTA_ORO,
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
    municipios, union, oro = cargar_datos()

except (OSError, ValueError) as error:
    st.error(f"No fue posible cargar los datos: {error}")
    st.stop()


# Superficies municipales en kilometros cuadrados

municipios["superficie_km2"] = (
    municipios.to_crs(epsg=6933).geometry.area
    / 1_000_000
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

tab_mapa, tab_economia, tab_calidad, tab_linaje, tab_pca = st.tabs(
    [
        "Mapa territorial",
        "Indicadores económicos",
        "Calidad de datos",
        "Trazabilidad",
        "Análisis multivariado (PCA)",
    ]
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

        if datos.empty:

            st.warning(
                "No existen registros en el periodo seleccionado."
            )

        else:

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
                f"{datos.iloc[-1]['valor']:.2f} %",
            )

            grafica = px.line(
                datos,
                x="periodo",
                y="valor",
                color="fuente",
                title=indicador,
                labels={
                    "periodo": "Periodo",
                    "valor": "Porcentaje",
                    "fuente": "Fuente",
                },
            )

            st.plotly_chart(
                grafica,
                width="stretch",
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


# TRAZABILIDAD

with tab_linaje:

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

        st.dataframe(
            oro[
                [
                    "periodo",
                    "fuente",
                    "serie_id",
                    "archivo_origen",
                    "fecha_ingesta_utc",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

    else:

        st.warning("Capa Oro E2 no disponible.")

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

            st.subheader("Puntuaciones municipales")
            st.dataframe(scores, hide_index=True)

            st.subheader("Cargas de las variables")
            st.dataframe(cargas, hide_index=True)

            st.subheader("Varianza explicada")
            st.dataframe(varianza, hide_index=True)

st.divider()

st.caption(
    "Trusted Data Lab | Observatorio de Vivienda "
    "y Costos de Colima | E2"
)
