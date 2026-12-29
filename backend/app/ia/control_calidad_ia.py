"""
CONTROL DE CALIDAD DE LA SALIDA DEL MODELO
------------------------------------------
1. Quita bloques <think>...</think> y Markdown.
2. Quita títulos repetidos ("Conclusiones:").
3. Valida longitud mínima, idioma español y ausencia de caracteres chinos.
4. Recorta a la longitud máxima sin cortar una oración a la mitad.
Si algo falla lanza ValueError y generador_ia.py reintenta.
"""
import re

from app import config

_PALABRAS_ES = {"de", "la", "el", "en", "y", "que", "los", "las", "del", "para", "con", "se", "por", "un", "una"}


def limpiar_y_validar_salida(texto_crudo: str, max_caracteres: int | None = None) -> str:
    max_caracteres = max_caracteres or config.IA_MAX_CARACTERES_SECCION

    # 1. Bloques de pensamiento de Qwen3 (también un <think> sin cerrar)
    texto = re.sub(r"<think>.*?</think>", "", texto_crudo, flags=re.DOTALL)
    texto = re.sub(r"<think>.*", "", texto, flags=re.DOTALL).strip()

    # 2. Markdown y títulos redundantes
    texto = texto.replace("**", "").replace("###", "").replace("##", "").strip()
    texto = re.sub(
        r"^(Conclusiones|Recomendaciones|Conclusión|Recomendación)\s*:?\s*",
        "", texto, flags=re.IGNORECASE,
    ).strip()

    # 3. Longitud mínima
    if len(texto) < 40:
        raise ValueError("La respuesta generada es demasiado corta o vacía.")

    # 4. Caracteres asiáticos residuales
    if re.search(r"[\u4e00-\u9fff]", texto):
        raise ValueError("La salida contiene caracteres fuera del idioma español.")

    # 5. Idioma español
    tokens = set(re.findall(r"\b[a-záéíóúñ]+\b", texto.lower()))
    if len(tokens & _PALABRAS_ES) < 3:
        raise ValueError("La salida no parece estar redactada correctamente en español.")

    # 6. Longitud máxima respetando el cierre de oración
    if len(texto) > max_caracteres:
        recorte = texto[:max_caracteres]
        ultimo_punto = recorte.rfind(".")
        if ultimo_punto != -1 and ultimo_punto > max_caracteres * 0.5:
            texto = recorte[: ultimo_punto + 1]
        else:
            texto = recorte.rstrip() + "..."

    return texto
