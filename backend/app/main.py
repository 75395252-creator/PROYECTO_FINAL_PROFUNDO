"""
PUNTO DE ENTRADA DE LA API  (uvicorn app.main:app)
--------------------------------------------------
Mapa rápido del proyecto:
  app/config.py                      -> variables y rutas
  app/db/                            -> PostgreSQL (conexión y consultas SQL)
  app/servicios/lector_archivos_txt  -> lectura del cuerpo desde .txt
  app/ia/cargar_modelo_qwen.py       -> CARGA del modelo Qwen3-1.7B
  app/ia/prompts_ia.py               -> los 2 prompts (conclusiones / recomendaciones)
  app/ia/generador_ia.py             -> generación con Qwen + reintentos
  app/ia/control_calidad_ia.py       -> limpieza y validación de la salida
  app/documentos/                    -> catálogo de plantillas y generación .docx
  app/api/                           -> endpoints REST
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from app import config
from app.api import rutas_informes, rutas_plantillas, rutas_sistema
from app.db.consultas_informes import asegurar_estructura
from app.documentos.constructor_plantillas import asegurar_plantillas
from app.errores import ErrorAplicacion
from app.ia.cargar_modelo_qwen import precargar_en_segundo_plano


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    asegurar_plantillas()                      # crea plantillas .docx que falten
    try:
        asegurar_estructura()                  # tablas/columnas nuevas en PostgreSQL
    except Exception as e:  # noqa: BLE001
        print(f"[BD] No se pudo verificar la estructura: {e}")
    if config.IA_PRECARGAR:
        precargar_en_segundo_plano()           # el modelo se carga mientras el servidor ya responde
    yield


app = FastAPI(
    title="API Generador Automático de Informes con IA",
    description="PostgreSQL + TXT + Qwen/Qwen3-1.7B + docxtpl (Jinja2)",
    version="2.0.0",
    lifespan=ciclo_de_vida,
)

app.add_middleware(GZipMiddleware, minimum_size=800)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ORIGENES_PERMITIDOS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)


@app.exception_handler(ErrorAplicacion)
async def manejar_error_aplicacion(_: Request, e: ErrorAplicacion):
    return JSONResponse(status_code=e.status_code, content={"detail": e.mensaje})


app.include_router(rutas_informes.router)
app.include_router(rutas_plantillas.router)
app.include_router(rutas_sistema.router)
