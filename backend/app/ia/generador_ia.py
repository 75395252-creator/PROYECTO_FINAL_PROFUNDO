"""
GENERACIÓN DE CONCLUSIONES Y RECOMENDACIONES CON QWEN3-1.7B
-----------------------------------------------------------
Mejoras de velocidad frente a la versión anterior:
  * Los DOS prompts (conclusiones y recomendaciones) se ejecutan en UN solo
    model.generate() por lotes -> casi la mitad del tiempo.
  * Se limitan los tokens nuevos (IA_MAX_TOKENS) y la entrada.
  * torch.inference_mode() y KV-cache activados.
  * Solo se reintenta la sección que falló.
Los dos prompts siguen siendo independientes (ver prompts_ia.py).
"""
import threading
import time

import torch

from app import config
from app.errores import ErrorGeneracionIA
from app.ia.cargar_modelo_qwen import cargar_modelo
from app.ia.control_calidad_ia import limpiar_y_validar_salida
from app.ia.prompts_ia import construir_prompt_conclusiones, construir_prompt_recomendaciones

_candado_inferencia = threading.Lock()  # el modelo atiende una generación a la vez


def _aplicar_plantilla_chat(tokenizador, sistema: str, usuario: str) -> str:
    mensajes = [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}]
    try:
        return tokenizador.apply_chat_template(
            mensajes, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
    except TypeError:
        return tokenizador.apply_chat_template(mensajes, tokenize=False, add_generation_prompt=True)


def _generar_lote(prompts: list[tuple[str, str]], temperatura: float) -> list[str]:
    """Genera varias respuestas en una sola llamada al modelo."""
    tokenizador, modelo = cargar_modelo()
    textos = [_aplicar_plantilla_chat(tokenizador, s, u) for s, u in prompts]
    entradas = tokenizador(textos, return_tensors="pt", padding=True).to(modelo.device)
    largo_entrada = entradas.input_ids.shape[1]

    with _candado_inferencia, torch.inference_mode():
        salida = modelo.generate(
            **entradas,
            max_new_tokens=config.IA_MAX_TOKENS,
            do_sample=True,
            temperature=temperatura,
            top_p=0.9,
            repetition_penalty=1.1,
            use_cache=True,
            pad_token_id=tokenizador.pad_token_id,
        )
    return [
        tokenizador.decode(salida[i][largo_entrada:], skip_special_tokens=True)
        for i in range(len(prompts))
    ]


def generar_conclusiones_y_recomendaciones(cuerpo: str) -> dict:
    """
    Devuelve {"conclusiones": str, "recomendaciones": str, "segundos": float}.
    Reintenta (con más temperatura) solo las secciones que no pasen el control de calidad.
    """
    inicio = time.perf_counter()
    prompts = {
        "conclusiones": construir_prompt_conclusiones(cuerpo),
        "recomendaciones": construir_prompt_recomendaciones(cuerpo),
    }
    resultados: dict[str, str] = {}
    ultimo_error = ""

    for intento in range(1, config.IA_MAX_INTENTOS + 1):
        pendientes = [k for k in prompts if k not in resultados]
        if not pendientes:
            break
        try:
            crudos = _generar_lote([prompts[k] for k in pendientes], 0.4 + (intento - 1) * 0.1)
        except ErrorGeneracionIA:
            raise
        except Exception as e:  # noqa: BLE001
            ultimo_error = str(e)
            continue
        for clave, crudo in zip(pendientes, crudos):
            try:
                resultados[clave] = limpiar_y_validar_salida(crudo)
            except ValueError as e:
                ultimo_error = f"{clave}: {e}"

    faltantes = [k for k in prompts if k not in resultados]
    if faltantes:
        raise ErrorGeneracionIA(
            f"El modelo no pudo generar {', '.join(faltantes)} tras {config.IA_MAX_INTENTOS} intentos. "
            f"Detalle: {ultimo_error}"
        )
    return {**resultados, "segundos": round(time.perf_counter() - inicio, 2)}


# Funciones individuales (un prompt cada una), útiles para pruebas y para explicar el diseño.
def generar_conclusiones(cuerpo: str) -> str:
    texto = _generar_lote([construir_prompt_conclusiones(cuerpo)], 0.4)[0]
    return limpiar_y_validar_salida(texto)


def generar_recomendaciones(cuerpo: str) -> str:
    texto = _generar_lote([construir_prompt_recomendaciones(cuerpo)], 0.4)[0]
    return limpiar_y_validar_salida(texto)
