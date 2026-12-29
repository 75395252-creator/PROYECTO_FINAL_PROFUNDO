"""
SERVICIO DE INFORMES  (orquesta todo el flujo)
----------------------------------------------
BD (encabezado) + TXT (cuerpo) + Qwen (conclusiones/recomendaciones, con caché)
+ plantilla Word (docxtpl)  ->  documento .docx
"""
import re
import time
from datetime import date
from pathlib import Path

from app import config
from app.db import consultas_informes as bd
from app.documentos.catalogo_plantillas import obtener_plantilla
from app.documentos.generador_word_docxtpl import generar_documento_word
from app.errores import ErrorAplicacion, ErrorBaseDatos
from app.ia.generador_ia import generar_conclusiones_y_recomendaciones as _generar_ia
from app.servicios import cache_ia
from app.servicios.lector_archivos_txt import guardar_cuerpo_txt, leer_cuerpo_txt, normalizar_codigo


def generar_secciones_ia(cuerpo: str) -> dict:
    """Punto único de llamada a la IA (las pruebas lo reemplazan por un simulador)."""
    return _generar_ia(cuerpo)


# ------------------------------------------------------------------ datos base
def obtener_datos_base(codigo: str) -> dict:
    """Rápido (milisegundos): encabezado desde PostgreSQL + cuerpo desde el .txt."""
    codigo = normalizar_codigo(codigo)
    try:
        encabezado = bd.obtener_encabezado_por_codigo(codigo)
    except ErrorAplicacion:
        raise
    except Exception as e:  # noqa: BLE001
        raise ErrorBaseDatos(f"Error de conexión con PostgreSQL: {e}")
    if not encabezado:
        raise ErrorAplicacion(f"El código '{codigo}' no existe en la base de datos.", 404)
    cuerpo = leer_cuerpo_txt(codigo)
    return {"encabezado": encabezado, "cuerpo": cuerpo}


# ------------------------------------------------------------------ vista previa
def obtener_contenido_completo(codigo: str, plantilla_id: str | None = None, forzar: bool = False) -> dict:
    inicio = time.perf_counter()
    base = obtener_datos_base(codigo)
    plantilla = obtener_plantilla(plantilla_id or base["encabezado"]["plantilla_sugerida"])
    cod = base["encabezado"]["codigo"]

    conclusiones = recomendaciones = ""
    desde_cache, segundos_ia = False, 0.0

    if plantilla.usa_ia:
        resultado = None if forzar else cache_ia.obtener(cod, base["cuerpo"])
        if resultado:
            desde_cache = True
        else:
            resultado = generar_secciones_ia(base["cuerpo"])
            cache_ia.guardar(cod, base["cuerpo"], resultado)
        conclusiones, recomendaciones = resultado["conclusiones"], resultado["recomendaciones"]
        segundos_ia = resultado.get("segundos", 0.0)

    return {
        **base,
        "conclusiones": conclusiones,
        "recomendaciones": recomendaciones,
        "plantilla": plantilla.resumen(),
        "meta": {
            "desde_cache": desde_cache,
            "usa_ia": plantilla.usa_ia,
            "segundos_ia": segundos_ia,
            "segundos_total": round(time.perf_counter() - inicio, 2),
        },
    }


# ------------------------------------------------------------------ documento
def generar_documento(codigo: str, plantilla_id: str | None = None) -> Path:
    datos = obtener_contenido_completo(codigo, plantilla_id)
    try:
        return generar_documento_word(
            datos_encabezado=datos["encabezado"],
            cuerpo=datos["cuerpo"],
            conclusiones=datos["conclusiones"],
            recomendaciones=datos["recomendaciones"],
            plantilla_id=datos["plantilla"]["id"],
        )
    except ErrorAplicacion:
        raise
    except Exception as e:  # noqa: BLE001
        raise ErrorAplicacion(f"Error al generar el documento Word: {e}", 500)


# ------------------------------------------------------------------ nuevo informe
def crear_informe(datos: dict) -> dict:
    hoy = date.today()
    codigo = (datos.get("codigo") or "").strip().upper() or bd.siguiente_codigo(hoy.year)
    codigo = normalizar_codigo(codigo)
    campos = {
        "codigo": codigo,
        "titulo": datos["titulo"].strip(),
        "fecha": datos.get("fecha") or hoy.isoformat(),
        "area": datos["area"].strip(),
        "solicitante": datos["solicitante"].strip(),
        "responsable": datos["responsable"].strip(),
        "categoria": (datos.get("categoria") or "Técnico").strip(),
        "plantilla_sugerida": obtener_plantilla(datos.get("plantilla_sugerida") or "informe_tecnico").id,
    }
    if not re.search(r"\S", campos["titulo"]):
        raise ErrorAplicacion("El título es obligatorio.", 422)
    if bd.obtener_encabezado_por_codigo(codigo):
        raise ErrorAplicacion(f"Ya existe un informe con el código '{codigo}'.", 409)
    ruta_txt = guardar_cuerpo_txt(codigo, datos["cuerpo"])  # valida y guarda el cuerpo
    try:
        bd.insertar_informe(campos)
    except Exception:
        ruta_txt.unlink(missing_ok=True)  # no dejar un .txt huérfano
        raise
    return obtener_datos_base(codigo)["encabezado"]
