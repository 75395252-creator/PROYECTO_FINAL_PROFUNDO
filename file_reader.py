import os

class ErrorArchivoInforme(Exception):
    def __init__(self, mensaje: str, status_code: int = 400):
        self.mensaje = mensaje
        self.status_code = status_code
        super().__init__(mensaje)

def leer_cuerpo_txt(codigo: str, carpeta_txt: str = "datos_txt") -> str:
    nombre_archivo = f"{codigo.strip().upper()}.txt"
    ruta_archivo = os.path.join(carpeta_txt, nombre_archivo)

    # 1. Validar existencia
    if not os.path.isfile(ruta_archivo):
        raise ErrorArchivoInforme(
            f"No se encontró el archivo de contenido '{nombre_archivo}'.",
            status_code=404
        )

    # 2. Validar codificación UTF-8
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            contenido = f.read().strip()
    except UnicodeDecodeError:
        raise ErrorArchivoInforme(
            f"El archivo '{nombre_archivo}' tiene una codificación inválida (se requiere UTF-8).",
            status_code=422
        )

    # 3. Validar que no esté vacío
    if not contenido:
        raise ErrorArchivoInforme(
            f"El archivo '{nombre_archivo}' está vacío y no contiene información para el informe.",
            status_code=422
        )

    return contenido