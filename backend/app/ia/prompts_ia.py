"""
PROMPTS DE LA IA  (dos prompts INDEPENDIENTES)
----------------------------------------------
Prompt 1 -> CONCLUSIONES      Prompt 2 -> RECOMENDACIONES
Ambos se basan solo en el cuerpo del informe (archivo .txt).
"""
from app import config

PROMPT_SISTEMA_CONCLUSIONES = (
    "Eres un analista técnico profesional que redacta informes institucionales en español formal. "
    "Tu única tarea es escribir la sección de CONCLUSIONES basándote exclusivamente en los hechos "
    "presentados en el texto. No inventes datos ni incluyas recomendaciones ni títulos."
)

PROMPT_USUARIO_CONCLUSIONES = (
    "A partir del siguiente desarrollo de informe, redacta exactamente 3 conclusiones claras, "
    "objetivas y breves (máximo 2 líneas cada una), numeradas (1., 2., 3.), en español, que "
    "sinteticen los hallazgos principales y sus causas directas:\n\n"
    "TEXTO DEL INFORME:\n{cuerpo}"
)

PROMPT_SISTEMA_RECOMENDACIONES = (
    "Eres un consultor técnico senior que redacta planes de mejora en español formal. "
    "Tu única tarea es escribir la sección de RECOMENDACIONES prácticas y accionables a futuro "
    "para resolver los problemas descritos en el texto. No repitas el diagnóstico ni incluyas títulos."
)

PROMPT_USUARIO_RECOMENDACIONES = (
    "A partir del siguiente desarrollo de informe, redacta exactamente 3 recomendaciones concretas, "
    "viables y breves (máximo 2 líneas cada una), numeradas (1., 2., 3.), en español, indicando qué "
    "acción tomar y con qué finalidad:\n\n"
    "TEXTO DEL INFORME:\n{cuerpo}"
)


def _recortar(cuerpo: str) -> str:
    """Un texto de entrada más corto = el modelo responde más rápido."""
    return cuerpo[: config.IA_MAX_CARACTERES_ENTRADA]


def construir_prompt_conclusiones(cuerpo: str) -> tuple[str, str]:
    return PROMPT_SISTEMA_CONCLUSIONES, PROMPT_USUARIO_CONCLUSIONES.format(cuerpo=_recortar(cuerpo))


def construir_prompt_recomendaciones(cuerpo: str) -> tuple[str, str]:
    return PROMPT_SISTEMA_RECOMENDACIONES, PROMPT_USUARIO_RECOMENDACIONES.format(cuerpo=_recortar(cuerpo))
