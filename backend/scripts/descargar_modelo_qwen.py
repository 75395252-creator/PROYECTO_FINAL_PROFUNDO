"""
DESCARGA Qwen/Qwen3-1.7B A UNA CARPETA LOCAL DEL PROYECTO
---------------------------------------------------------
Uso (desde la carpeta backend, con el entorno activado):
    python scripts/descargar_modelo_qwen.py

Se guarda en backend/modelos/Qwen3-1.7B (~3.5 GB). Después el backend lo usa
desde ahí, sin internet y sin la caché oculta de Hugging Face.
"""
import sys
from pathlib import Path

from huggingface_hub import snapshot_download

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import config  # noqa: E402


def main() -> None:
    destino = config.RUTA_MODELO_LOCAL
    destino.mkdir(parents=True, exist_ok=True)
    print(f"Descargando {config.MODELO_NOMBRE} en:\n  {destino}\n(puede tardar según tu internet)...")
    snapshot_download(repo_id=config.MODELO_NOMBRE, local_dir=str(destino))
    if (destino / "config.json").is_file():
        print("\nListo. Reinicia el backend: ahora usará el modelo local.")
    else:
        print("\nLa descarga terminó pero falta config.json. Vuelve a ejecutar el script.")


if __name__ == "__main__":
    main()
