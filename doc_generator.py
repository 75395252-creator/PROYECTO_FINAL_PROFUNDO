import os
from docxtpl import DocxTemplate

def generar_documento_word(
    datos_encabezado: dict,
    cuerpo: str,
    conclusiones: str,
    recomendaciones: str,
    ruta_plantilla: str = os.path.join("plantillas", "plantilla_informe.docx"),
    carpeta_salida: str = "salida"
) -> str:
    os.makedirs(carpeta_salida, exist_ok=True)
    doc = DocxTemplate(ruta_plantilla)

    contexto = {
        "codigo": datos_encabezado["codigo"],
        "titulo": datos_encabezado["titulo"],
        "fecha": datos_encabezado["fecha"],
        "area": datos_encabezado["area"],
        "solicitante": datos_encabezado["solicitante"],
        "responsable": datos_encabezado["responsable"],
        "cuerpo": cuerpo,
        "conclusiones": conclusiones,
        "recomendaciones": recomendaciones,
    }

    doc.render(contexto)
    nombre_salida = f"{datos_encabezado['codigo']}_generado.docx"
    ruta_salida = os.path.join(carpeta_salida, nombre_salida)
    doc.save(ruta_salida)
    return ruta_salida
