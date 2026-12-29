"""
CATÁLOGO DE PLANTILLAS (fuente única de verdad)
-----------------------------------------------
Aquí se DEFINE cada plantilla: nombre, categoría, descripción y estructura.
  * constructor_plantillas.py lee este catálogo y construye los .docx (Jinja2).
  * La API (/api/plantillas) lo expone al frontend.
Para añadir una plantilla: agrega un objeto Plantilla a PLANTILLAS y ejecuta
    python -m app.documentos.constructor_plantillas
También se detectan automáticamente los .docx puestos en plantillas/personalizadas/.

Variables Jinja2 disponibles dentro de las plantillas:
  codigo, titulo, fecha, fecha_larga, area, solicitante, responsable,
  institucion, lugar, lema_anio, anio, cuerpo, resumen, conclusiones, recomendaciones
Tipos de bloque (ver constructor_plantillas.py):
  titulo, subtitulo, tabla, campos, seccion, texto, derecha, centrado, espacio, firmas, tabla_vacia, salto
"""
from dataclasses import dataclass, field
from pathlib import Path

from app import config
from app.errores import ErrorPlantilla

CAT_TECNICO = "Informes técnicos"
CAT_ADMIN = "Documentos administrativos"
CAT_ACADEMICO = "Académicos"
CAT_EJECUTIVO = "Ejecutivos y comerciales"
CAT_PERSONALIZADO = "Personalizadas"

_TABLA_ESTANDAR = [
    ("Título del informe", "{{ titulo }}"),
    ("Fecha de emisión", "{{ fecha }}"),
    ("Área", "{{ area }}"),
    ("Solicitante", "{{ solicitante }}"),
    ("Responsable", "{{ responsable }}"),
]
_FIRMAS_TEC = [("{{ responsable }}", "Responsable"), ("{{ solicitante }}", "Solicitante")]
_FIRMA_UNICA = [("{{ responsable }}", "{{ area }}")]
_CAMPOS_OFICIALES = [
    ("A", "{{ solicitante }}"),
    ("DE", "{{ responsable }}"),
    ("ASUNTO", "{{ titulo }}"),
    ("FECHA", "{{ lugar }}, {{ fecha_larga }}"),
]
_ENCABEZADO_OFICIAL = [("centrado", "{{ institucion }}", 13, True, 0), ("centrado", "{{ lema_anio }}", 9, False, 0)]
_CARATULA = [
    ("espacio", 2),
    ("centrado", "{{ institucion }}", 16, True, 0),
    ("centrado", "{{ area }}", 13, False, 0),
    ("espacio", 5),
]
_PIE_CARATULA = [
    ("espacio", 3),
    ("centrado", "Presentado por: {{ responsable }}", 12, False, 0),
    ("centrado", "Docente / Solicitante: {{ solicitante }}", 12, False, 0),
    ("espacio", 3),
    ("centrado", "{{ lugar }}, {{ fecha_larga }}", 12, False, 0),
    ("salto",),
]


@dataclass(frozen=True)
class Plantilla:
    id: str
    nombre: str
    categoria: str
    descripcion: str
    bloques: tuple = ()
    icono: str = "📄"
    fuente: str = "Calibri"
    color: str = "1F3864"
    tamano: int = 11
    usa_ia: bool = True
    personalizada: bool = False
    ruta_docx: Path | None = field(default=None, compare=False)

    @property
    def archivo(self) -> Path:
        if self.ruta_docx:
            return self.ruta_docx
        return config.CARPETA_PLANTILLAS / f"{self.id}.docx"

    def secciones(self) -> list[str]:
        return [b[1] for b in self.bloques if b[0] == "seccion" and b[1]]

    def resumen(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "descripcion": self.descripcion,
            "icono": self.icono,
            "usa_ia": self.usa_ia,
            "personalizada": self.personalizada,
            "secciones": self.secciones(),
        }


PLANTILLAS: tuple[Plantilla, ...] = (
    # ============================ INFORMES TÉCNICOS ============================
    Plantilla(
        "informe_tecnico", "Informe técnico estándar", CAT_TECNICO,
        "Informe técnico clásico con encabezado, desarrollo, conclusiones y recomendaciones.", icono="🛠️",
        bloques=(
            ("titulo", "INFORME TÉCNICO N.° {{ codigo }}"),
            ("tabla", _TABLA_ESTANDAR),
            ("espacio", 1),
            ("seccion", "1. DESARROLLO Y HALLAZGOS", "cuerpo"),
            ("seccion", "2. CONCLUSIONES", "conclusiones"),
            ("seccion", "3. RECOMENDACIONES", "recomendaciones"),
            ("firmas", _FIRMAS_TEC),
        ),
    ),
    Plantilla(
        "informe_auditoria", "Informe de auditoría", CAT_TECNICO,
        "Auditoría de sistemas, seguridad o procesos: resumen, hallazgos, conclusiones y plan de acción.",
        icono="🔍", color="7B1E1E",
        bloques=(
            ("titulo", "INFORME DE AUDITORÍA N.° {{ codigo }}"),
            ("tabla", [("Objeto auditado", "{{ titulo }}"), ("Área auditada", "{{ area }}"),
                       ("Fecha del informe", "{{ fecha }}"), ("Solicitante", "{{ solicitante }}"),
                       ("Auditor responsable", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. RESUMEN DE LA AUDITORÍA", "resumen"),
            ("seccion", "2. HALLAZGOS Y EVIDENCIAS", "cuerpo"),
            ("seccion", "3. CONCLUSIONES DE AUDITORÍA", "conclusiones"),
            ("seccion", "4. RECOMENDACIONES Y PLAN DE ACCIÓN", "recomendaciones"),
            ("texto", "Nivel de confidencialidad: uso interno. Prohibida su difusión sin autorización."),
            ("firmas", [("{{ responsable }}", "Auditor responsable"), ("{{ solicitante }}", "Recibe conforme")]),
        ),
    ),
    Plantilla(
        "informe_incidente", "Reporte de incidente", CAT_TECNICO,
        "Registro formal de un incidente: descripción, causas y acciones correctivas y preventivas.",
        icono="🚨", color="B45309",
        bloques=(
            ("titulo", "REPORTE DE INCIDENTE N.° {{ codigo }}"),
            ("tabla", [("Incidente", "{{ titulo }}"), ("Fecha", "{{ fecha }}"), ("Área afectada", "{{ area }}"),
                       ("Reportado por", "{{ solicitante }}"), ("Atendido por", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. DESCRIPCIÓN DEL INCIDENTE", "cuerpo"),
            ("seccion", "2. CAUSAS Y CONCLUSIONES", "conclusiones"),
            ("seccion", "3. ACCIONES CORRECTIVAS Y PREVENTIVAS", "recomendaciones"),
            ("firmas", _FIRMAS_TEC),
        ),
    ),
    Plantilla(
        "informe_avance", "Informe de avance de proyecto", CAT_TECNICO,
        "Seguimiento periódico de un proyecto: resumen del periodo, avances y próximos pasos.",
        icono="📈", color="0F766E",
        bloques=(
            ("titulo", "INFORME DE AVANCE N.° {{ codigo }}"),
            ("tabla", [("Proyecto", "{{ titulo }}"), ("Fecha de corte", "{{ fecha }}"), ("Área", "{{ area }}"),
                       ("Patrocinador", "{{ solicitante }}"), ("Líder del proyecto", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. RESUMEN DEL PERIODO", "resumen"),
            ("seccion", "2. ACTIVIDADES Y AVANCES", "cuerpo"),
            ("seccion", "3. CONCLUSIONES DEL PERIODO", "conclusiones"),
            ("seccion", "4. PRÓXIMOS PASOS", "recomendaciones"),
            ("firmas", [("{{ responsable }}", "Líder del proyecto"), ("{{ solicitante }}", "Patrocinador")]),
        ),
    ),
    Plantilla(
        "informe_mantenimiento", "Informe de mantenimiento e inspección", CAT_TECNICO,
        "Estado encontrado, diagnóstico y trabajos recomendados tras una inspección o mantenimiento.",
        icono="🔧", color="374151",
        bloques=(
            ("titulo", "INFORME DE MANTENIMIENTO E INSPECCIÓN N.° {{ codigo }}"),
            ("tabla", [("Equipo / sistema", "{{ titulo }}"), ("Fecha de inspección", "{{ fecha }}"),
                       ("Área", "{{ area }}"), ("Solicitado por", "{{ solicitante }}"),
                       ("Técnico a cargo", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. ESTADO ENCONTRADO", "cuerpo"),
            ("seccion", "2. DIAGNÓSTICO", "conclusiones"),
            ("seccion", "3. TRABAJOS RECOMENDADOS", "recomendaciones"),
            ("firmas", [("{{ responsable }}", "Técnico a cargo"), ("{{ solicitante }}", "Supervisor")]),
        ),
    ),
    # ========================= DOCUMENTOS ADMINISTRATIVOS =========================
    Plantilla(
        "informe_administrativo", "Informe administrativo (formato oficial)", CAT_ADMIN,
        "Informe de uso institucional con A / DE / ASUNTO / FECHA, antecedentes, conclusiones y recomendaciones.",
        icono="🏛️", fuente="Arial", color="000000", tamano=11,
        bloques=(
            *_ENCABEZADO_OFICIAL,
            ("espacio", 1),
            ("titulo", "INFORME N.° {{ codigo }}"),
            ("campos", [*_CAMPOS_OFICIALES[:3], ("REFERENCIA", "Requerimiento del área {{ area }}"), _CAMPOS_OFICIALES[3]]),
            ("seccion", "I. ANTECEDENTES Y ANÁLISIS", "cuerpo"),
            ("seccion", "II. CONCLUSIONES", "conclusiones"),
            ("seccion", "III. RECOMENDACIONES", "recomendaciones"),
            ("texto", "Es todo cuanto informo a usted para su conocimiento y fines pertinentes."),
            ("texto", "Atentamente,"),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
    Plantilla(
        "memorando", "Memorando", CAT_ADMIN,
        "Comunicación interna breve entre áreas: A / DE / ASUNTO / FECHA y cuerpo.",
        icono="📝", fuente="Arial", color="000000", usa_ia=False,
        bloques=(
            *_ENCABEZADO_OFICIAL,
            ("espacio", 1),
            ("titulo", "MEMORANDO N.° {{ codigo }}"),
            ("campos", _CAMPOS_OFICIALES),
            ("seccion", None, "cuerpo"),
            ("texto", "Atentamente,"),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
    Plantilla(
        "oficio", "Oficio", CAT_ADMIN,
        "Comunicación formal hacia otra institución o dependencia, con fórmula de cortesía.",
        icono="✉️", fuente="Arial", color="000000", usa_ia=False,
        bloques=(
            *_ENCABEZADO_OFICIAL,
            ("espacio", 1),
            ("titulo", "OFICIO N.° {{ codigo }}"),
            ("derecha", "{{ lugar }}, {{ fecha_larga }}"),
            ("texto", "Señor(a):\n{{ solicitante }}\n{{ area }}\nPresente.-"),
            ("campos", [("ASUNTO", "{{ titulo }}"), ("REFERENCIA", "Requerimiento del área {{ area }}")]),
            ("seccion", None, "cuerpo"),
            ("texto", "Es propicia la oportunidad para expresarle las muestras de mi especial consideración y estima personal."),
            ("texto", "Atentamente,"),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
    Plantilla(
        "carta_formal", "Carta formal", CAT_ADMIN,
        "Carta institucional o personal con destinatario, asunto, cuerpo y despedida formal.",
        icono="📮", fuente="Times New Roman", color="000000", tamano=12, usa_ia=False,
        bloques=(
            ("derecha", "{{ lugar }}, {{ fecha_larga }}"),
            ("espacio", 1),
            ("texto", "Señor(a):\n{{ solicitante }}\n{{ area }}\nPresente.-"),
            ("campos", [("Asunto", "{{ titulo }}")]),
            ("texto", "De mi mayor consideración:"),
            ("seccion", None, "cuerpo"),
            ("texto", "Sin otro particular, me despido de usted reiterándole mi consideración."),
            ("texto", "Atentamente,"),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
    Plantilla(
        "acta_reunion", "Acta de reunión", CAT_ADMIN,
        "Registro de una reunión: datos generales, desarrollo, cuadro de acuerdos y firmas.",
        icono="🗒️", fuente="Arial", color="1F3864", usa_ia=False,
        bloques=(
            ("titulo", "ACTA DE REUNIÓN N.° {{ codigo }}"),
            ("tabla", [("Asunto", "{{ titulo }}"), ("Fecha", "{{ fecha }}"), ("Lugar", "{{ lugar }}"),
                       ("Área convocante", "{{ area }}"), ("Convoca", "{{ solicitante }}"),
                       ("Redacta el acta", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. DESARROLLO DE LA REUNIÓN", "cuerpo"),
            ("seccion", "2. ACUERDOS Y COMPROMISOS", None),
            ("tabla_vacia", ["N.°", "Acuerdo", "Responsable", "Plazo"], 4),
            ("espacio", 1),
            ("firmas", [("{{ solicitante }}", "Convocante"), ("{{ responsable }}", "Secretario(a) de actas")]),
        ),
    ),
    Plantilla(
        "constancia", "Constancia", CAT_ADMIN,
        "Documento que certifica un hecho o situación a solicitud del interesado.",
        icono="📜", fuente="Arial", color="000000", usa_ia=False,
        bloques=(
            *_ENCABEZADO_OFICIAL,
            ("espacio", 2),
            ("titulo", "CONSTANCIA N.° {{ codigo }}"),
            ("espacio", 1),
            ("texto", "{{ institucion }}, a través de {{ area }}, deja constancia de lo siguiente:"),
            ("seccion", None, "cuerpo"),
            ("texto", "Se expide la presente a solicitud del interesado, para los fines que estime conveniente."),
            ("derecha", "{{ lugar }}, {{ fecha_larga }}"),
            ("espacio", 2),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
    Plantilla(
        "informe_comision", "Informe de comisión de servicio", CAT_ADMIN,
        "Informe posterior a una comisión: objetivo, actividades, conclusiones y recomendaciones.",
        icono="🧳", fuente="Arial", color="000000",
        bloques=(
            *_ENCABEZADO_OFICIAL,
            ("espacio", 1),
            ("titulo", "INFORME DE COMISIÓN DE SERVICIO N.° {{ codigo }}"),
            ("campos", _CAMPOS_OFICIALES),
            ("seccion", "I. OBJETIVO DE LA COMISIÓN", "resumen"),
            ("seccion", "II. ACTIVIDADES REALIZADAS", "cuerpo"),
            ("seccion", "III. CONCLUSIONES", "conclusiones"),
            ("seccion", "IV. RECOMENDACIONES", "recomendaciones"),
            ("texto", "Atentamente,"),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
    # ================================ ACADÉMICOS ================================
    Plantilla(
        "informe_academico", "Informe académico con carátula", CAT_ACADEMICO,
        "Carátula institucional, resumen, desarrollo, conclusiones, recomendaciones y referencias.",
        icono="🎓", fuente="Times New Roman", color="1F2937", tamano=12,
        bloques=(
            *_CARATULA,
            ("centrado", "{{ titulo }}", 20, True, 0),
            ("centrado", "Informe N.° {{ codigo }}", 12, False, 1),
            *_PIE_CARATULA,
            ("seccion", "RESUMEN", "resumen"),
            ("seccion", "1. DESARROLLO", "cuerpo"),
            ("seccion", "2. CONCLUSIONES", "conclusiones"),
            ("seccion", "3. RECOMENDACIONES", "recomendaciones"),
            ("seccion", "REFERENCIAS", None),
            ("texto", "[Agregar las referencias bibliográficas en formato APA 7.ª edición]"),
        ),
    ),
    Plantilla(
        "informe_laboratorio", "Informe de laboratorio", CAT_ACADEMICO,
        "Objetivo, desarrollo experimental, resultados, conclusiones y bibliografía.",
        icono="🧪", fuente="Times New Roman", color="1F2937", tamano=12,
        bloques=(
            ("titulo", "INFORME DE LABORATORIO N.° {{ codigo }}"),
            ("tabla", [("Práctica", "{{ titulo }}"), ("Curso / Escuela", "{{ area }}"), ("Docente", "{{ solicitante }}"),
                       ("Estudiante(s)", "{{ responsable }}"), ("Fecha", "{{ fecha }}")]),
            ("espacio", 1),
            ("seccion", "1. OBJETIVO", "resumen"),
            ("seccion", "2. DESARROLLO EXPERIMENTAL", "cuerpo"),
            ("seccion", "3. RESULTADOS Y CONCLUSIONES", "conclusiones"),
            ("seccion", "4. RECOMENDACIONES", "recomendaciones"),
            ("seccion", "5. BIBLIOGRAFÍA", None),
            ("texto", "[Agregar las fuentes consultadas]"),
        ),
    ),
    Plantilla(
        "informe_practicas", "Informe de prácticas pre-profesionales", CAT_ACADEMICO,
        "Carátula, datos de la práctica, actividades realizadas, conclusiones, recomendaciones y anexos.",
        icono="👷", fuente="Times New Roman", color="1F2937", tamano=12,
        bloques=(
            *_CARATULA,
            ("centrado", "INFORME DE PRÁCTICAS PRE-PROFESIONALES", 18, True, 0),
            ("centrado", "{{ titulo }}", 14, False, 1),
            *_PIE_CARATULA,
            ("seccion", "1. DATOS DE LA PRÁCTICA", None),
            ("tabla", [("Practicante", "{{ responsable }}"), ("Supervisor", "{{ solicitante }}"),
                       ("Dependencia", "{{ area }}"), ("Fecha del informe", "{{ fecha }}"), ("Código", "{{ codigo }}")]),
            ("seccion", "2. ACTIVIDADES REALIZADAS", "cuerpo"),
            ("seccion", "3. CONCLUSIONES", "conclusiones"),
            ("seccion", "4. RECOMENDACIONES", "recomendaciones"),
            ("seccion", "5. ANEXOS", None),
            ("texto", "[Adjuntar constancias, evidencias fotográficas y registros de asistencia]"),
        ),
    ),
    # ========================== EJECUTIVOS Y COMERCIALES ==========================
    Plantilla(
        "informe_ejecutivo", "Informe ejecutivo", CAT_EJECUTIVO,
        "Documento corto para la alta dirección: resumen ejecutivo, situación, conclusiones clave y recomendaciones.",
        icono="💼", color="0E4A5C",
        bloques=(
            ("titulo", "INFORME EJECUTIVO N.° {{ codigo }}"),
            ("subtitulo", "{{ titulo }}"),
            ("tabla", [("Dirigido a", "{{ solicitante }}"), ("Elaborado por", "{{ responsable }}"),
                       ("Área", "{{ area }}"), ("Fecha", "{{ fecha }}")]),
            ("espacio", 1),
            ("seccion", "RESUMEN EJECUTIVO", "resumen"),
            ("seccion", "SITUACIÓN ACTUAL", "cuerpo"),
            ("seccion", "CONCLUSIONES CLAVE", "conclusiones"),
            ("seccion", "RECOMENDACIONES ESTRATÉGICAS", "recomendaciones"),
            ("firmas", [("{{ responsable }}", "Elaborado por")]),
        ),
    ),
    Plantilla(
        "propuesta_tecnica", "Propuesta técnica", CAT_EJECUTIVO,
        "Propuesta formal a un cliente o dirección: necesidad, alcance, solución propuesta y condiciones.",
        icono="🤝", color="4338CA",
        bloques=(
            ("titulo", "PROPUESTA TÉCNICA N.° {{ codigo }}"),
            ("tabla", [("Proyecto", "{{ titulo }}"), ("Cliente", "{{ solicitante }}"), ("Área", "{{ area }}"),
                       ("Fecha de emisión", "{{ fecha }}"), ("Elaborado por", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. ANTECEDENTES Y NECESIDAD", "cuerpo"),
            ("seccion", "2. ALCANCE Y JUSTIFICACIÓN", "conclusiones"),
            ("seccion", "3. SOLUCIÓN PROPUESTA", "recomendaciones"),
            ("seccion", "4. CONDICIONES", None),
            ("texto", "Vigencia de la propuesta: 30 días calendario desde la fecha de emisión."),
            ("firmas", [("{{ responsable }}", "Elaborado por"), ("{{ solicitante }}", "Conformidad del cliente")]),
        ),
    ),
    Plantilla(
        "informe_gestion", "Informe de gestión", CAT_EJECUTIVO,
        "Balance de gestión de un periodo: resumen, actividades y resultados, conclusiones y recomendaciones.",
        icono="📊", color="166534",
        bloques=(
            ("titulo", "INFORME DE GESTIÓN N.° {{ codigo }}"),
            ("tabla", [("Asunto", "{{ titulo }}"), ("Fecha", "{{ fecha }}"), ("Área", "{{ area }}"),
                       ("Dirigido a", "{{ solicitante }}"), ("Responsable", "{{ responsable }}")]),
            ("espacio", 1),
            ("seccion", "1. RESUMEN", "resumen"),
            ("seccion", "2. ACTIVIDADES Y RESULTADOS", "cuerpo"),
            ("seccion", "3. CONCLUSIONES", "conclusiones"),
            ("seccion", "4. RECOMENDACIONES", "recomendaciones"),
            ("firmas", _FIRMA_UNICA),
        ),
    ),
)

_POR_ID = {p.id: p for p in PLANTILLAS}
PLANTILLA_POR_DEFECTO = "informe_tecnico"


def _plantillas_personalizadas() -> list[Plantilla]:
    carpeta = config.CARPETA_PLANTILLAS_PERSONALIZADAS
    if not carpeta.is_dir():
        return []
    return [
        Plantilla(
            id=f"custom_{ruta.stem}", nombre=ruta.stem.replace("_", " ").replace("-", " ").title(),
            categoria=CAT_PERSONALIZADO,
            descripcion="Plantilla propia agregada en plantillas/personalizadas/.",
            icono="⭐", personalizada=True, ruta_docx=ruta,
        )
        for ruta in sorted(carpeta.glob("*.docx"))
        if not ruta.name.startswith("~$")
    ]


def listar_plantillas() -> list[Plantilla]:
    return [*PLANTILLAS, *_plantillas_personalizadas()]


def obtener_plantilla(plantilla_id: str | None) -> Plantilla:
    plantilla_id = plantilla_id or PLANTILLA_POR_DEFECTO
    if plantilla_id in _POR_ID:
        return _POR_ID[plantilla_id]
    for p in _plantillas_personalizadas():
        if p.id == plantilla_id:
            return p
    raise ErrorPlantilla(f"La plantilla '{plantilla_id}' no existe.")


def categorias() -> list[str]:
    vistas: list[str] = []
    for p in listar_plantillas():
        if p.categoria not in vistas:
            vistas.append(p.categoria)
    return vistas
