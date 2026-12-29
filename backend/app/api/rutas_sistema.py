"""ENDPOINT DE ESTADO DEL SISTEMA  (/api/sistema/estado)"""
from fastapi import APIRouter

from app import config
from app.db.conexion_postgresql import verificar_conexion
from app.db.consultas_informes import contar_cache_ia
from app.documentos.catalogo_plantillas import listar_plantillas
from app.ia.cargar_modelo_qwen import dispositivo, modelo_listo
from app.servicios.cache_ia import entradas_en_memoria

router = APIRouter(prefix="/api/sistema", tags=["Sistema"])


@router.get("/estado", summary="Estado de BD, modelo de IA y caché")
def estado():
    bd_ok = verificar_conexion()
    return {
        "bd_ok": bd_ok,
        "modelo": config.MODELO_NOMBRE,
        "modelo_local": config.MODELO_ES_LOCAL,
        "modelo_listo": modelo_listo(),
        "dispositivo": dispositivo(),
        "plantillas": len(listar_plantillas()),
        "cache_memoria": entradas_en_memoria(),
        "cache_bd": contar_cache_ia() if bd_ok else 0,
        "institucion": config.INSTITUCION,
    }
