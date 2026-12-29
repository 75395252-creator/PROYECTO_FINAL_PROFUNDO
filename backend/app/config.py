"""
CONFIGURACIÓN CENTRAL DEL BACKEND
---------------------------------
Todas las rutas y variables de entorno se leen aquí (un solo lugar).
Se editan en el archivo backend/.env  (ver .env.example).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent  # carpeta backend/
load_dotenv(BASE_DIR / ".env")

# ---------- Carpetas ----------
CARPETA_TXT = BASE_DIR / "datos_txt"                       # cuerpos .txt por código de informe
CARPETA_PLANTILLAS = BASE_DIR / "plantillas"               # plantillas .docx oficiales
CARPETA_PLANTILLAS_PERSONALIZADAS = CARPETA_PLANTILLAS / "personalizadas"
CARPETA_SALIDA = BASE_DIR / "salida"                       # documentos generados

# ---------- PostgreSQL ----------
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "informes_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# ---------- Modelo de IA (Qwen) ----------
MODELO_NOMBRE = "Qwen/Qwen3-1.7B"                           # nombre oficial (se muestra en la interfaz)
CARPETA_MODELOS = BASE_DIR / "modelos"                      # aquí vive el modelo en local
RUTA_MODELO_LOCAL = CARPETA_MODELOS / "Qwen3-1.7B"

# Prioridad: 1) QWEN_MODEL_ID del .env  2) carpeta local backend/modelos/Qwen3-1.7B  3) Hugging Face
_id_env = os.getenv("QWEN_MODEL_ID", "").strip()
if _id_env:
    MODELO_ID = _id_env
elif (RUTA_MODELO_LOCAL / "config.json").is_file():
    MODELO_ID = str(RUTA_MODELO_LOCAL)
else:
    MODELO_ID = MODELO_NOMBRE
MODELO_ES_LOCAL = Path(MODELO_ID).is_dir()
# Si el modelo está en una carpeta local, NUNCA se consulta internet
MODELO_SOLO_LOCAL = MODELO_ES_LOCAL or os.getenv("QWEN_SOLO_LOCAL", "0") == "1"
IA_PRECARGAR = os.getenv("IA_PRECARGAR", "1") == "1"          # cargar el modelo al iniciar el servidor
IA_MAX_TOKENS = int(os.getenv("IA_MAX_TOKENS", "220"))        # menos tokens = respuesta más rápida
IA_MAX_INTENTOS = int(os.getenv("IA_MAX_INTENTOS", "3"))
IA_MAX_CARACTERES_SECCION = int(os.getenv("IA_MAX_CARACTERES_SECCION", "900"))
IA_MAX_CARACTERES_ENTRADA = int(os.getenv("IA_MAX_CARACTERES_ENTRADA", "3500"))

# ---------- Datos institucionales que aparecen en los documentos ----------
INSTITUCION = os.getenv("INSTITUCION", "NOMBRE DE LA INSTITUCIÓN")
LUGAR = os.getenv("LUGAR", "Ciudad")
LEMA_ANIO = os.getenv("LEMA_ANIO", "")  # ej: “Año de ...”  (los oficios peruanos lo llevan)

# ---------- Servidor ----------
ORIGENES_PERMITIDOS = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if o.strip()
]
