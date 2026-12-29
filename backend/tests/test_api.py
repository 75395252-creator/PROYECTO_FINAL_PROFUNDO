"""
PRUEBAS DEL BACKEND (pytest)  ->  python -m pytest -v
No necesitan PostgreSQL ni el modelo Qwen: la BD y la IA se simulan.
"""
import pytest
from fastapi.testclient import TestClient

from app.documentos.catalogo_plantillas import PLANTILLAS, listar_plantillas, obtener_plantilla
from app.errores import ErrorArchivoInforme, ErrorPlantilla
from app.ia.control_calidad_ia import limpiar_y_validar_salida
from app.servicios import servicio_informes
from app.servicios.lector_archivos_txt import leer_cuerpo_txt

ENCABEZADO = {
    "codigo": "INF-2026-001", "titulo": "Evaluación de Rendimiento de Servidores",
    "fecha": "10/03/2026", "fecha_iso": "2026-03-10", "area": "Infraestructura TI",
    "solicitante": "Ing. Carlos Mendoza", "responsable": "Ana Gómez",
    "categoria": "Técnico", "plantilla_sugerida": "informe_tecnico",
}


@pytest.fixture()
def cliente(monkeypatch, tmp_path):
    """Cliente de pruebas con BD, caché e IA simuladas."""
    from app.main import app

    monkeypatch.setattr(servicio_informes.bd, "obtener_encabezado_por_codigo",
                        lambda c: ENCABEZADO if c == "INF-2026-001" else None)
    monkeypatch.setattr(servicio_informes.cache_ia, "obtener", lambda c, b: None)
    monkeypatch.setattr(servicio_informes.cache_ia, "guardar", lambda c, b, r: None)
    monkeypatch.setattr(
        servicio_informes, "generar_secciones_ia",
        lambda cuerpo: {
            "conclusiones": "1. Se evidenció saturación de recursos.\n2. Los tiempos de respuesta superan el umbral.",
            "recomendaciones": "1. Ampliar la memoria RAM.\n2. Optimizar los índices de la base de datos.",
            "segundos": 0.1,
        },
    )
    # Evita cargar Qwen o consultar la BD al iniciar la app en las pruebas
    monkeypatch.setattr("app.main.precargar_en_segundo_plano", lambda: None)
    monkeypatch.setattr("app.main.asegurar_estructura", lambda: None)
    return TestClient(app)


# ----------------------------- lectura de archivos
def test_leer_txt_inexistente(tmp_path):
    with pytest.raises(ErrorArchivoInforme) as exc:
        leer_cuerpo_txt("INF-NO-EXISTE", carpeta_txt=tmp_path)
    assert exc.value.status_code == 404


def test_leer_txt_vacio(tmp_path):
    (tmp_path / "INF-VACIO.txt").write_text("   \n  ", encoding="utf-8")
    with pytest.raises(ErrorArchivoInforme) as exc:
        leer_cuerpo_txt("INF-VACIO", carpeta_txt=tmp_path)
    assert exc.value.status_code == 422 and "vacío" in exc.value.mensaje


def test_leer_txt_codificacion_invalida(tmp_path):
    (tmp_path / "INF-LATIN1.txt").write_bytes("Evaluación del año 2026".encode("cp1252"))
    with pytest.raises(ErrorArchivoInforme) as exc:
        leer_cuerpo_txt("INF-LATIN1", carpeta_txt=tmp_path)
    assert exc.value.status_code == 422 and "codificación inválida" in exc.value.mensaje


def test_codigo_con_ruta_peligrosa_se_rechaza(tmp_path):
    with pytest.raises(ErrorArchivoInforme) as exc:
        leer_cuerpo_txt("../../etc/passwd", carpeta_txt=tmp_path)
    assert exc.value.status_code == 400


# ----------------------------- control de calidad de la IA
def test_control_calidad_ia_limpia_think_y_markdown():
    crudo = (
        "<think>Analizando el problema de CPU y memoria...</think>\n"
        "**Conclusiones:**\n"
        "1. El servidor presenta saturación crítica de CPU durante el horario laboral.\n"
        "2. La memoria RAM disponible es insuficiente para las consultas concurrentes."
    )
    limpio = limpiar_y_validar_salida(crudo)
    assert "<think>" not in limpio and "**" not in limpio
    assert limpio.startswith("1. El servidor")


def test_control_calidad_ia_rechaza_texto_corto():
    with pytest.raises(ValueError):
        limpiar_y_validar_salida("Muy corto.")


def test_control_calidad_ia_rechaza_chino():
    with pytest.raises(ValueError):
        limpiar_y_validar_salida("这是一个中文回答，不是西班牙语的回答，应该被拒绝，因为它包含汉字。" * 3)


# ----------------------------- catálogo de plantillas
def test_catalogo_tiene_variedad_de_plantillas():
    assert len(PLANTILLAS) >= 15
    assert len({p.categoria for p in PLANTILLAS}) >= 4
    assert len({p.id for p in PLANTILLAS}) == len(PLANTILLAS)  # ids únicos


def test_plantilla_inexistente():
    with pytest.raises(ErrorPlantilla):
        obtener_plantilla("no_existe")


def test_todas_las_plantillas_se_construyen(tmp_path):
    from app.documentos.constructor_plantillas import construir_plantilla
    for p in listar_plantillas():
        if not p.personalizada:
            assert construir_plantilla(p, tmp_path).is_file()


# ----------------------------- endpoints
def test_endpoint_codigo_inexistente(cliente):
    assert cliente.get("/api/informes/INF-9999-999/datos").status_code == 404


def test_endpoint_plantillas(cliente):
    r = cliente.get("/api/plantillas")
    assert r.status_code == 200 and r.json()["total"] >= 15


def test_endpoint_plantilla_inexistente(cliente):
    assert cliente.get("/api/plantillas/xyz").status_code == 404


def test_vista_previa_con_ia_mockeada(cliente):
    r = cliente.get("/api/informes/INF-2026-001/vista-previa")
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["conclusiones"].startswith("1.") and cuerpo["meta"]["usa_ia"] is True


@pytest.mark.parametrize("plantilla", [p.id for p in PLANTILLAS])
def test_generar_docx_en_todas_las_plantillas(cliente, plantilla):
    r = cliente.get(f"/api/informes/INF-2026-001/generar?plantilla={plantilla}")
    assert r.status_code == 200
    assert r.headers["content-type"] == (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    assert r.content[:2] == b"PK"  # un .docx es un zip
