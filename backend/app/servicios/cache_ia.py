"""
CACHÉ DE RESULTADOS DE IA  (el mayor acelerador del sistema)
------------------------------------------------------------
Generar con Qwen tarda segundos; leer de caché tarda milisegundos.
Nivel 1: memoria RAM (instantáneo).
Nivel 2: tabla PostgreSQL `informes_ia_cache` (sobrevive a reinicios).
La clave es (código, hash SHA-256 del cuerpo, modelo): si cambias el .txt,
el hash cambia y se regenera automáticamente.
"""
import hashlib
import threading
from collections import OrderedDict

from app import config
from app.db import consultas_informes as bd

_MAX_EN_MEMORIA = 256
_memoria: "OrderedDict[tuple, dict]" = OrderedDict()
_candado = threading.Lock()


def hash_cuerpo(cuerpo: str) -> str:
    return hashlib.sha256(cuerpo.encode("utf-8")).hexdigest()


def obtener(codigo: str, cuerpo: str) -> dict | None:
    clave = (codigo, hash_cuerpo(cuerpo), config.MODELO_NOMBRE)
    with _candado:
        if clave in _memoria:
            _memoria.move_to_end(clave)
            return _memoria[clave]
    try:
        fila = bd.leer_cache_ia(*clave)
    except Exception:  # noqa: BLE001  (la caché nunca debe romper el flujo)
        return None
    if fila:
        valor = {
            "conclusiones": fila["conclusiones"],
            "recomendaciones": fila["recomendaciones"],
            "segundos": float(fila["segundos_generacion"] or 0),
        }
        _guardar_memoria(clave, valor)
        return valor
    return None


def guardar(codigo: str, cuerpo: str, resultado: dict) -> None:
    clave = (codigo, hash_cuerpo(cuerpo), config.MODELO_NOMBRE)
    _guardar_memoria(clave, resultado)
    try:
        bd.guardar_cache_ia(*clave, resultado["conclusiones"], resultado["recomendaciones"], resultado["segundos"])
    except Exception:  # noqa: BLE001
        pass


def _guardar_memoria(clave: tuple, valor: dict) -> None:
    with _candado:
        _memoria[clave] = valor
        _memoria.move_to_end(clave)
        while len(_memoria) > _MAX_EN_MEMORIA:
            _memoria.popitem(last=False)


def entradas_en_memoria() -> int:
    return len(_memoria)
