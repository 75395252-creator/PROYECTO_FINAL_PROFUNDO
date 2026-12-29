"""ENDPOINTS DE INFORMES  (/api/informes ...)"""
from datetime import date

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.db import consultas_informes as bd
from app.servicios import servicio_informes as servicio

router = APIRouter(prefix="/api/informes", tags=["Informes"])

MIME_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


class NuevoInforme(BaseModel):
    codigo: str | None = Field(None, description="Opcional. Si se omite se asigna INF-AAAA-NNN")
    titulo: str = Field(..., min_length=5, max_length=255)
    fecha: date | None = None
    area: str = Field(..., min_length=2, max_length=120)
    solicitante: str = Field(..., min_length=2, max_length=150)
    responsable: str = Field(..., min_length=2, max_length=150)
    categoria: str | None = "Técnico"
    plantilla_sugerida: str | None = "informe_tecnico"
    cuerpo: str = Field(..., min_length=30)


@router.get("", summary="Listar / buscar informes")
def listar(q: str = "", area: str = "", categoria: str = "", limite: int = Query(200, le=500)):
    return {"informes": bd.listar_informes(q, area, categoria, limite), **bd.listar_areas_y_categorias()}


@router.post("", status_code=201, summary="Crear un informe nuevo (BD + archivo .txt)")
def crear(datos: NuevoInforme):
    d = datos.model_dump()
    d["fecha"] = (datos.fecha or date.today()).isoformat()
    return servicio.crear_informe(d)


@router.get("/{codigo}/datos", summary="Encabezado + cuerpo (instantáneo, sin IA)")
def datos_base(codigo: str):
    return servicio.obtener_datos_base(codigo)


@router.get("/{codigo}/vista-previa", summary="Vista previa completa (con IA; usa caché)")
def vista_previa(codigo: str, plantilla: str | None = None, forzar: bool = False):
    return servicio.obtener_contenido_completo(codigo, plantilla, forzar)


@router.get("/{codigo}/generar", summary="Genera y descarga el .docx")
def generar(codigo: str, plantilla: str | None = None):
    ruta = servicio.generar_documento(codigo, plantilla)
    return FileResponse(path=ruta, media_type=MIME_DOCX, filename=ruta.name)


@router.get("/{codigo}", summary="(Compatibilidad) igual que vista-previa")
def compat(codigo: str, plantilla: str | None = None):
    return servicio.obtener_contenido_completo(codigo, plantilla)
