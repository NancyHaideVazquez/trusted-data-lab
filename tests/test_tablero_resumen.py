from pathlib import Path

from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]


def cargar_tablero():
    return AppTest.from_file(
        str(RAIZ / "tablero/app.py"),
        default_timeout=60,
    ).run()


def test_resumen_es_la_primera_pestana():
    app = cargar_tablero()

    assert len(app.exception) == 0
    assert app.tabs[0].label == "Resumen"


def test_resumen_muestra_metricas_en_lenguaje_comun():
    app = cargar_tablero()

    etiquetas = {metrica.label for metrica in app.metric}

    assert {
        "TIIE del mes de referencia",
        "Inflación de los últimos 12 meses",
        "Tasa real aproximada",
        "Posición frente al pasado",
    }.issubset(etiquetas)


def test_resumen_permite_cambiar_el_periodo_de_comparacion():
    app = cargar_tablero()

    app.radio[0].set_value("Todo el historial").run()

    assert len(app.exception) == 0


def test_filtro_territorial_conserva_panorama_nacional():
    app = cargar_tablero()
    selector = app.sidebar.selectbox[0]
    assert selector.options[:3] == ["Todos", "Colima", "Villa de Álvarez"]

    etiqueta = "TIIE del mes de referencia"
    tiie = next(m.value for m in app.metric if m.label == etiqueta)
    selector.select("Villa de Álvarez").run()

    assert not app.exception
    assert next(m.value for m in app.metric if m.label == etiqueta) == tiie
    assert any("Villa de Álvarez · Viviendas" in m.value for m in app.markdown)


def test_comparador_municipal_muestra_indicador_y_actualiza_ficha():
    app = cargar_tablero()
    selector = app.selectbox(key="ficha_indicador")
    valores = {m.label: m.value for m in app.metric}
    assert valores["Colima"] == "69.0 %"
    assert valores["Villa de Álvarez"] == "75.0 %"

    selector.select("drenaje_pct").run()
    assert not app.exception
    valores = {m.label: m.value for m in app.metric}
    assert valores["Colima"] == "99.3 %"
    assert valores["Villa de Álvarez"] == "99.5 %"
    assert app.get("download_button")


def test_ficha_admite_diez_y_pca_tiene_selector_independiente():
    app = cargar_tablero()
    ficha = app.multiselect(key="ficha_municipios")
    perfil = app.multiselect(key="municipios_perfil_pca")
    assert len(ficha.options) == len(perfil.options) == 10
    assert ficha.value == perfil.value == ["Colima", "Villa de Álvarez"]

    ficha.set_value(ficha.options).run()
    assert not app.exception
    assert any(m.label == "Municipios en la ficha" and m.value == "10" for m in app.metric)
    assert app.multiselect(key="municipios_perfil_pca").value == ["Colima", "Villa de Álvarez"]

    app.multiselect(key="municipios_perfil_pca").set_value(["Armería", "Comala"]).run()
    assert not app.exception
    assert len(app.multiselect(key="ficha_municipios").value) == 10
