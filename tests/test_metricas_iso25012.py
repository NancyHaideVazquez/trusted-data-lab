
import hashlib
import runpy
from pathlib import Path

import pandas as pd

RUTA_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "metricas_iso25012.py"
)


def test_metricas_iso25012_con_datos_validos(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    oro = tmp_path / "data/oro"
    plata = tmp_path / "data/plata"
    bronce = tmp_path / "data/bronce"

    for carpeta in (oro, plata, bronce):
        carpeta.mkdir(parents=True)

    archivo_bronce = bronce / "captura.json"
    archivo_bronce.write_text(
        '{"origen": "prueba"}',
        encoding="utf-8",
    )

    datos = pd.DataFrame([
        {
            "periodo": "2026-01",
            "fuente": "banxico",
            "serie_id": "SF43783",
            "indicador": "TIIE a 28 dias",
            "valor": 8.5,
            "unidad": "porcentaje anual",
            "metodo": "promedio mensual",
            "cobertura": "nacional",
            "archivo_origen": str(archivo_bronce),
            "fecha_ingesta_utc": "2026-01-31T12:00:00Z",
        },
        {
            "periodo": "2026-02",
            "fuente": "inegi",
            "serie_id": "910402",
            "indicador": "Inflacion mensual",
            "valor": 0.4,
            "unidad": "porcentaje",
            "metodo": "valor mensual original",
            "cobertura": "nacional",
            "archivo_origen": str(archivo_bronce),
            "fecha_ingesta_utc": "2026-02-28T12:00:00Z",
        },
    ])

    datos.to_csv(
        oro / "indicadores_mensuales_e2.csv",
        index=False,
    )

    datos[["periodo", "fuente", "serie_id", "valor"]].to_csv(
        plata / "integracion_mensual_e2.csv",
        index=False,
    )

    runpy.run_path(str(RUTA_SCRIPT), run_name="__main__")

    reporte = pd.read_csv(
        tmp_path / "data/reportes/metricas_iso25012_e2.csv"
    )

    resultados = dict(
        zip(
            reporte["caracteristica"],
            reporte["resultado_porcentaje"],
        )
    )

    assert len(reporte) == 6
    assert resultados["Completitud"] == 100
    assert resultados["Consistencia"] == 100
    assert resultados["Trazabilidad"] == 100
    assert resultados["Precision - conservacion Plata/Oro"] == 100
    assert resultados["Credibilidad - identificacion"] == 100
    assert resultados["Disponibilidad local"] == 100

    hashes = pd.read_csv(
        tmp_path / "data/reportes/hashes_bronce_e2.csv"
    )

    esperado = hashlib.sha256(
        archivo_bronce.read_bytes()
    ).hexdigest()

    assert len(hashes) == 1
    assert hashes.iloc[0]["sha256"] == esperado
