"""Comparaciones municipales con la matriz censal que alimenta el PCA."""

from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

INDICADORES = {
    "internet_pct": "Viviendas con internet",
    "agua_pct": "Viviendas con agua entubada",
    "drenaje_pct": "Viviendas con drenaje",
    "electricidad_pct": "Viviendas con electricidad",
    "lavadora_pct": "Viviendas con lavadora",
    "ocupantes_por_cuarto": "Ocupantes por cuarto",
}
COLORES_MUNICIPIOS = px.colors.qualitative.Safe
FOCO = ("Colima", "Villa de Álvarez")


def valor_legible(valor, indicador):
    if pd.isna(valor):
        return "Sin dato"
    return f"{valor:.1f} %" if indicador.endswith("_pct") else f"{valor:.2f}"


def leer_matriz(ruta):
    datos = pd.read_csv(ruta, dtype={"cvegeo": str})
    requeridas = {"municipio", "cvegeo", "anio", *INDICADORES}
    if not requeridas.issubset(datos.columns) or not datos["cvegeo"].is_unique:
        raise ValueError("La matriz municipal tiene columnas faltantes o claves repetidas.")
    datos[list(INDICADORES)] = datos[list(INDICADORES)].apply(pd.to_numeric, errors="coerce")
    return datos


def ficha_html(comparacion, lectura):
    filas = "".join(
        "<tr>" + "".join(
            f"<td>{escape(texto)}</td>"
            for texto in [nombre, *(valor_legible(v, campo) for v in comparacion[campo])]
        ) + "</tr>"
        for campo, nombre in INDICADORES.items()
    )
    municipios = "".join(f"<th>{escape(nombre)}</th>" for nombre in comparacion["municipio"])
    return (
        '<!doctype html><html lang="es"><meta charset="utf-8">'
        '<title>Ficha municipal de vivienda</title>'
        '<style>body{font:16px Arial,sans-serif;line-height:1.5;max-width:1100px;margin:3rem auto;'
        'padding:0 1rem;color:#16283a}@media print{@page{size:landscape}}table{border-collapse:collapse;width:100%}'
        'th,td{padding:.65rem;border:1px solid #d4dce4;text-align:left}'
        'th{background:#eaf3f7}</style>'
        '<h1>Ficha municipal de vivienda</h1>'
        f'<p>{escape(lectura)}</p><table><thead><tr><th>Indicador</th>{municipios}'
        f'</tr></thead><tbody>{filas}</tbody></table>'
        '<p>Fuente: INEGI, Censo de Población y Vivienda 2020 (ITER). '
        'Producto: matriz municipal E3 de Trusted Data Lab.</p>'
        '<p>Las cifras describen los municipios en 2020. Para revisar una propiedad, '
        'confirma sus servicios y características directamente.</p></html>'
    )


def mostrar_comparacion(matriz, municipios, ruta_matriz):
    st.subheader("Ficha comparativa de vivienda")
    st.caption("Puedes incluir los diez municipios. Colima y Villa de Álvarez vienen seleccionados.")
    opciones = sorted(matriz["municipio"].dropna().unique())
    defecto = [nombre for nombre in FOCO if nombre in opciones]
    seleccion = st.multiselect(
        "Municipios para la ficha",
        opciones,
        default=defecto,
        max_selections=len(opciones),
        key="ficha_municipios",
    )
    campo = st.selectbox(
        "Indicador de la ficha",
        list(INDICADORES),
        format_func=INDICADORES.__getitem__,
        key="ficha_indicador",
    )
    if not seleccion:
        st.info("Selecciona al menos un municipio.")
        return seleccion

    comparacion = matriz.set_index("municipio").loc[seleccion].reset_index()
    etiqueta = INDICADORES[campo]
    anios = ", ".join(str(anio) for anio in sorted(comparacion["anio"].dropna().unique()))
    valores = [valor_legible(v, campo) for v in comparacion[campo]]
    lectura = f"{etiqueta} · {anios}. "
    disponibles = comparacion.dropna(subset=[campo])
    if len(seleccion) <= 2:
        lectura += " frente a ".join(
            f"{valor} en {nombre}" for nombre, valor in zip(seleccion, valores)
        ) + "."
    elif not disponibles.empty:
        menor = disponibles.loc[disponibles[campo].idxmin()]
        mayor = disponibles.loc[disponibles[campo].idxmax()]
        lectura += (
            f"Entre los municipios seleccionados, el menor valor es {valor_legible(menor[campo], campo)} "
            f"en {menor['municipio']} y el mayor es {valor_legible(mayor[campo], campo)} en {mayor['municipio']}."
        )
    else:
        lectura += "No hay valores disponibles para esta selección."
    if len(seleccion) == 2 and comparacion[campo].notna().all():
        diferencia = abs(comparacion[campo].iloc[0] - comparacion[campo].iloc[1])
        unidad = "puntos porcentuales" if campo.endswith("_pct") else "ocupantes por cuarto"
        lectura += f" La diferencia es de {diferencia:.1f} {unidad}."

    col_mapa, col_ficha = st.columns([3, 2], gap="large")
    geometria = municipios[["cvegeo", "geometry"]].merge(
        comparacion[["cvegeo", "municipio", "anio", campo]], on="cvegeo", validate="one_to_one"
    )
    if not geometria.empty:
        mapa = px.choropleth_map(
            geometria,
            geojson=geometria.__geo_interface__,
            featureidkey="properties.cvegeo",
            locations="cvegeo",
            color="municipio",
            map_style="white-bg",
            center={"lat": 19.18, "lon": -103.87},
            zoom=7.3,
            hover_name="municipio",
            custom_data=[campo, "anio"],
            color_discrete_sequence=COLORES_MUNICIPIOS,
        )
        formato = "%{customdata[0]:.1f} %" if campo.endswith("_pct") else "%{customdata[0]:.2f}"
        mapa.update_traces(
            hovertemplate=f"%{{hovertext}}<br>{etiqueta}: {formato}<br>Año: %{{customdata[1]}}<extra></extra>"
        )
        mapa.update_layout(height=335, margin={"t": 6, "b": 6, "l": 0, "r": 0}, showlegend=False)
        col_mapa.plotly_chart(mapa, width="stretch", key="ficha_mapa")
    with col_ficha:
        st.markdown(f"**{etiqueta}**")
        if len(seleccion) <= 2:
            for columna, nombre, valor in zip(st.columns(len(seleccion)), seleccion, valores):
                columna.metric(nombre, valor)
        else:
            st.metric("Municipios en la ficha", len(seleccion))
        st.write(lectura)
        barras = px.bar(
            comparacion, x=campo, y="municipio", color="municipio", orientation="h",
            range_x=[0, 100] if campo.endswith("_pct") else None,
            labels={campo: "%" if campo.endswith("_pct") else "Ocupantes por cuarto", "municipio": ""},
            color_discrete_sequence=COLORES_MUNICIPIOS,
        )
        barras.update_layout(height=max(148, 31 * len(seleccion)), margin={"t": 0, "b": 0, "l": 0, "r": 0}, showlegend=False)
        st.plotly_chart(barras, width="stretch", key="ficha_barras")
        st.caption("Fuente: INEGI, Censo 2020 (ITER). Geometrías: Marco Geoestadístico 2026.")
        st.download_button(
            "Descargar ficha municipal",
            ficha_html(comparacion, lectura),
            "ficha-vivienda-colima.html",
            "text/html",
            key="ficha_descarga",
            help="Abre la ficha en un navegador para imprimirla o guardarla como PDF.",
        )
    st.caption(f"Datos utilizados: {ruta_matriz}.")
    return seleccion


def mostrar_variables_pca(matriz):
    st.subheader("¿En qué se parecen estos municipios?")
    opciones = sorted(matriz["municipio"].dropna().unique())
    seleccion = st.multiselect(
        "Elige hasta dos municipios",
        opciones,
        default=[nombre for nombre in FOCO if nombre in opciones],
        max_selections=2,
        key="municipios_perfil_pca",
        help="Cualquier municipio puede entrar en la comparación. El gráfico técnico conserva los diez.",
    )
    if not seleccion:
        st.info("Selecciona municipios para comparar sus características.")
        return
    st.caption(
        "Estas barras muestran las características originales. "
        "Consulta debajo el análisis estadístico que las resume."
    )
    campos = [campo for campo in INDICADORES if campo.endswith("_pct")]
    datos = matriz.loc[matriz["municipio"].isin(seleccion), ["municipio", *campos]]
    largos = datos.rename(columns=INDICADORES).melt(
        id_vars="municipio", var_name="Indicador", value_name="Porcentaje"
    )
    grafica = px.bar(
        largos, x="Porcentaje", y="Indicador", color="municipio", barmode="group",
        range_x=[0, 100], labels={"municipio": "Municipio", "Porcentaje": "Viviendas (%)"},
        color_discrete_sequence=COLORES_MUNICIPIOS,
        category_orders={"municipio": seleccion},
    )
    grafica.update_layout(height=340, margin={"t": 5, "b": 5, "l": 0, "r": 0})
    st.plotly_chart(grafica, width="stretch", key="variables_vivienda_pca")
    ocupacion = matriz.set_index("municipio")["ocupantes_por_cuarto"].reindex(seleccion)
    st.caption("Ocupantes por cuarto · " + " · ".join(
        f"{nombre}: {valor_legible(valor, ocupacion.name)}" for nombre, valor in ocupacion.items()
    ))
