"""ENDPOINTS DE PLANTILLAS  (/api/plantillas)"""
from fastapi import APIRouter

from app.documentos.catalogo_plantillas import categorias, listar_plantillas, obtener_plantilla

router = APIRouter(prefix="/api/plantillas", tags=["Plantillas"])


@router.get("", summary="Catálogo de plantillas agrupado por categoría")
def catalogo():
    plantillas = [p.resumen() for p in listar_plantillas()]
    return {"categorias": categorias(), "plantillas": plantillas, "total": len(plantillas)}


@router.get("/{plantilla_id}", summary="Detalle de una plantilla")
def detalle(plantilla_id: str):
    return obtener_plantilla(plantilla_id).resumen()
