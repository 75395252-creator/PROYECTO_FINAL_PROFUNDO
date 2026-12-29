"""
CARGA DEL MODELO DE IA: Qwen/Qwen3-1.7B  (local, con transformers)
------------------------------------------------------------------
* El modelo se carga UNA sola vez y queda en memoria (_modelo / _tokenizador).
* main.py lo precarga en segundo plano al arrancar el servidor, así la primera
  petición del usuario ya no espera la carga (antes tardaba decenas de segundos).
* Usa GPU (CUDA) si existe; si no, CPU.
* El modelo se lee de backend/modelos/Qwen3-1.7B (ver config.py). Para dejarlo ahí:
      python scripts/descargar_modelo_qwen.py
"""
import threading

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from app import config
from app.errores import ErrorGeneracionIA

_tokenizador = None
_modelo = None
_candado = threading.Lock()


def dispositivo() -> str:
    return "cuda" if torch.cuda.is_available() else "cpu"


def modelo_listo() -> bool:
    return _modelo is not None and _tokenizador is not None


def cargar_modelo():
    """Devuelve (tokenizador, modelo). Carga la primera vez; luego reutiliza."""
    global _tokenizador, _modelo
    if modelo_listo():
        return _tokenizador, _modelo

    with _candado:
        if modelo_listo():
            return _tokenizador, _modelo
        if config.MODELO_SOLO_LOCAL and not config.MODELO_ES_LOCAL and not config.RUTA_MODELO_LOCAL.exists():
            print("[IA] Aviso: modo solo-local activo pero no existe backend/modelos/Qwen3-1.7B. "
                  "Ejecuta: python scripts/descargar_modelo_qwen.py")
        try:
            usar_gpu = torch.cuda.is_available()
            if not usar_gpu:
                torch.set_num_threads(max(1, torch.get_num_threads()))

            opciones = {"local_files_only": config.MODELO_SOLO_LOCAL}
            tokenizador = AutoTokenizer.from_pretrained(config.MODELO_ID, **opciones)
            tokenizador.padding_side = "left"  # necesario para generar varios prompts a la vez
            if tokenizador.pad_token is None:
                tokenizador.pad_token = tokenizador.eos_token

            modelo = AutoModelForCausalLM.from_pretrained(
                config.MODELO_ID,
                dtype=torch.float16 if usar_gpu else torch.float32,
                device_map="auto" if usar_gpu else None,
                low_cpu_mem_usage=True,
                **opciones,
            )
            if not usar_gpu:
                modelo = modelo.to("cpu")
            modelo.eval()
            _tokenizador, _modelo = tokenizador, modelo
        except Exception as e:  # noqa: BLE001
            raise ErrorGeneracionIA(f"No se pudo cargar el modelo local {config.MODELO_ID}: {e}")
    return _tokenizador, _modelo


def precargar_en_segundo_plano() -> None:
    """Se llama al iniciar el servidor: carga el modelo sin bloquear la API."""
    def _tarea():
        try:
            tok, mod = cargar_modelo()
            # Mini-generación de "calentamiento": compila kernels y reserva memoria.
            entrada = tok(["Hola"], return_tensors="pt").to(mod.device)
            with torch.inference_mode():
                mod.generate(**entrada, max_new_tokens=2, do_sample=False)
            print(f"[IA] Modelo {config.MODELO_ID} listo en {dispositivo()} "
                  f"({'local' if config.MODELO_ES_LOCAL else 'Hugging Face'}).")
        except Exception as e:  # noqa: BLE001
            print(f"[IA] No se pudo precargar el modelo: {e}")

    threading.Thread(target=_tarea, daemon=True, name="precarga-qwen").start()
