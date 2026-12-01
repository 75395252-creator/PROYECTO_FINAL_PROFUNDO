import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from app.database import obtener_encabezado_por_codigo
from app.file_reader import leer_cuerpo_txt, ErrorArchivoInforme
from app.doc_generator import generar_documento_word

app = FastAPI(
    title="API Generador Automático de Informes",
    description="Entregable 1: PostgreSQL + lectura TXT + docxtpl"
)

@app.get("/api/informes/{codigo}/generar")
def endpoint_generar_informe(codigo: str):
    # 1. Consultar encabezado en PostgreSQL
    try:
        encabezado = obtener_encabezado_por_codigo(codigo)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error de conexión con PostgreSQL: {str(e)}")

    if not encabezado:
        raise HTTPException(status_code=404, detail=f"El código '{codigo}' no existe en la base de datos.")

    # 2. Leer cuerpo desde archivo .txt
    try:
        cuerpo = leer_cuerpo_txt(codigo)
    except ErrorArchivoInforme as e:
        raise HTTPException(status_code=e.status_code, detail=e.mensaje)

    # 3. Textos temporales para Entregable 1 (serán reemplazados por Qwen3-1.7B en Entregable 2)
    conclusiones_temp = "[Pendiente de generación con Qwen/Qwen3-1.7B - Entregable 2]"
    recomendaciones_temp = "[Pendiente de generación con Qwen/Qwen3-1.7B - Entregable 2]"

    # 4. Renderizar y devolver archivo .docx
    try:
        ruta_docx = generar_documento_word(
            datos_encabezado=encabezado,
            cuerpo=cuerpo,
            conclusiones=conclusiones_temp,
            recomendaciones=recomendaciones_temp
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar el documento Word: {str(e)}")

    return FileResponse(
        path=ruta_docx,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=os.path.basename(ruta_docx)
    )