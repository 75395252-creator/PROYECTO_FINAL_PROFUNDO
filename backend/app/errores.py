"""Errores propios de la aplicación. Cada uno trae su código HTTP y un mensaje claro."""


class ErrorAplicacion(Exception):
    status_code = 400

    def __init__(self, mensaje: str, status_code: int | None = None):
        self.mensaje = mensaje
        if status_code is not None:
            self.status_code = status_code
        super().__init__(mensaje)


class ErrorArchivoInforme(ErrorAplicacion):
    """Archivo .txt inexistente, vacío o con codificación inválida."""


class ErrorGeneracionIA(ErrorAplicacion):
    """El modelo Qwen no pudo cargar o no produjo una respuesta válida."""
    status_code = 503


class ErrorBaseDatos(ErrorAplicacion):
    status_code = 500


class ErrorPlantilla(ErrorAplicacion):
    status_code = 404
