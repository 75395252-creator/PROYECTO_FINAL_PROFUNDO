"""
LECTURA DEL CUERPO DEL INFORME DESDE ARCHIVO .TXT
-------------------------------------------------
El archivo se llama igual que el código: INF-2026-001.txt
Maneja: archivo inexistente (404), vacío (422), codificación inválida (422)
y códigos peligrosos tipo "../" (400).
"""
import re
from pathlib import Path

from app import config
from app.errores import ErrorArchivoInforme

_PATRON_CODIGO = re.compile(r"^[A-Z0-9][A-Z0-9_\-]{2,29}$")


def normalizar_codigo(codigo: str) -> str:
    codigo = (codigo or "").strip().upper()
    if not _PATRON_CODIGO.match(codigo):
        raise ErrorArchivoInforme(
            "Código de informe inválido. Use letras, números y guiones (ej. INF-2026-001).", 400
        )
    return codigo


def leer_cuerpo_txt(codigo: str, carpeta_txt: str | Path = config.CARPETA_TXT) -> str:
    codigo = normalizar_codigo(codigo)
    nombre_archivo = f"{codigo}.txt"
    ruta = Path(carpeta_txt) / nombre_archivo

    # 1. Existencia
    if not ruta.is_file():
        raise ErrorArchivoInforme(f"No se encontró el archivo de contenido '{nombre_archivo}'.", 404)

    # 2. Codificación UTF-8
    try:
        contenido = ruta.read_text(encoding="utf-8").strip()
    except UnicodeDecodeError:
        raise ErrorArchivoInforme(
            f"El archivo '{nombre_archivo}' tiene una codificación inválida (se requiere UTF-8).", 422
        )

    # 3. No vacío
    if not contenido:
        raise ErrorArchivoInforme(
            f"El archivo '{nombre_archivo}' está vacío y no contiene información para el informe.", 422
        )
    return contenido


def guardar_cuerpo_txt(codigo: str, cuerpo: str, carpeta_txt: str | Path = config.CARPETA_TXT) -> Path:
    codigo = normalizar_codigo(codigo)
    cuerpo = (cuerpo or "").strip()
    if len(cuerpo) < 30:
        raise ErrorArchivoInforme("El desarrollo del informe es demasiado corto (mínimo 30 caracteres).", 422)
    Path(carpeta_txt).mkdir(parents=True, exist_ok=True)
    ruta = Path(carpeta_txt) / f"{codigo}.txt"
    ruta.write_text(cuerpo + "\n", encoding="utf-8")
    return ruta
