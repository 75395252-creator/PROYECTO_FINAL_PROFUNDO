"""
GENERACIÓN DEL DOCUMENTO WORD (docxtpl + Jinja2)
------------------------------------------------
Toma la plantilla .docx elegida, reemplaza los marcadores {{ ... }} con los
datos (BD + txt + IA) y guarda el resultado en backend/salida/.
"""
import re
from datetime import datetime
from pathlib import Path

from docxtpl import DocxTemplate, Listing

from app import config
from app.documentos.catalogo_plantillas import obtener_plantilla
from app.errores import ErrorPlantilla

_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
          "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_larga(fecha_iso: str) -> str:
    """'2026-03-10' -> '10 de marzo de 2026'"""
    try:
        d = datetime.strptime(fecha_iso, "%Y-%m-%d")
        return f"{d.day} de {_MESES[d.month - 1]} de {d.year}"
    except (ValueError, TypeError):
        return fecha_iso or ""


def _resumen(cuerpo: str, limite: int = 380) -> str:
    """Primeras oraciones del cuerpo (para plantillas con sección 'Resumen')."""
    plano = re.sub(r"\s+", " ", cuerpo).strip()
    if len(plano) <= limite:
        return plano
    corte = plano[:limite]
    punto = corte.rfind(". ")
    return corte[: punto + 1] if punto > limite * 0.4 else corte.rstrip() + "..."


def construir_contexto(encabezado: dict, cuerpo: str, conclusiones: str, recomendaciones: str) -> dict:
    iso = encabezado.get("fecha_iso", "")
    return {
        "codigo": encabezado["codigo"],
        "titulo": encabezado["titulo"],
        "fecha": encabezado["fecha"],
        "fecha_larga": fecha_larga(iso),
        "anio": iso[:4],
        "area": encabezado["area"],
        "solicitante": encabezado["solicitante"],
        "responsable": encabezado["responsable"],
        "institucion": config.INSTITUCION,
        "lugar": config.LUGAR,
        "lema_anio": config.LEMA_ANIO,
        # Listing conserva los saltos de línea (párrafos y numeración 1., 2., 3.)
        "cuerpo": Listing(cuerpo),
        "resumen": _resumen(cuerpo),
        "conclusiones": Listing(conclusiones),
        "recomendaciones": Listing(recomendaciones),
    }


def generar_documento_word(
    datos_encabezado: dict,
    cuerpo: str,
    conclusiones: str,
    recomendaciones: str,
    plantilla_id: str = "informe_tecnico",
    carpeta_salida: str | Path = config.CARPETA_SALIDA,
) -> Path:
    plantilla = obtener_plantilla(plantilla_id)
    if not plantilla.archivo.is_file():
        if plantilla.personalizada:
            raise ErrorPlantilla(f"No se encontró el archivo de plantilla '{plantilla.archivo.name}'.")
        from app.documentos.constructor_plantillas import construir_plantilla
        construir_plantilla(plantilla)  # se reconstruye si alguien la borró

    carpeta_salida = Path(carpeta_salida)
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    doc = DocxTemplate(str(plantilla.archivo))
    doc.render(construir_contexto(datos_encabezado, cuerpo, conclusiones, recomendaciones))

    ruta = carpeta_salida / f"{datos_encabezado['codigo']}_{plantilla.id}.docx"
    doc.save(str(ruta))
    return ruta
