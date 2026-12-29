"""
CONSTRUCTOR DE PLANTILLAS .DOCX (Jinja2 + python-docx)
------------------------------------------------------
Lee catalogo_plantillas.py y crea un .docx por plantilla en  backend/plantillas/
con marcadores Jinja2 ({{ codigo }}, {{ cuerpo }}, ...) que luego rellena docxtpl.

Ejecutar (desde la carpeta backend):
    python -m app.documentos.constructor_plantillas
"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from app import config
from app.documentos.catalogo_plantillas import PLANTILLAS, Plantilla

ANCHO_UTIL = 16.0  # cm (A4 con márgenes de 2.5 cm)


# ----------------------------------------------------------------- utilidades
def _rgb(hex_color: str) -> RGBColor:
    return RGBColor.from_string(hex_color.upper())


def _tinte(hex_color: str, factor: float = 0.88) -> str:
    """Mezcla el color con blanco (para fondos suaves de tablas)."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    mezcla = [int(c + (255 - c) * factor) for c in (r, g, b)]
    return "".join(f"{c:02X}" for c in mezcla)


def _sombrear(celda, hex_color: str) -> None:
    tc_pr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def _borde_inferior(parrafo, color: str = "000000", grosor: int = 8) -> None:
    """Debe llamarse justo después de crear el párrafo (antes de otros formatos)."""
    p_pr = parrafo._p.get_or_add_pPr()
    bordes = OxmlElement("w:pBdr")
    inferior = OxmlElement("w:bottom")
    inferior.set(qn("w:val"), "single")
    inferior.set(qn("w:sz"), str(grosor))
    inferior.set(qn("w:space"), "1")
    inferior.set(qn("w:color"), color)
    bordes.append(inferior)
    p_pr.append(bordes)


def _campo_word(parrafo, instruccion: str, tam: float = 8) -> None:
    """Inserta un campo de Word (PAGE, NUMPAGES)."""
    for tipo in ("begin", "instr", "end"):
        run = parrafo.add_run()
        run.font.size = Pt(tam)
        if tipo == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = f" {instruccion} "
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tipo)
        run._r.append(el)


def _fijar_anchos(tabla, anchos_cm: list[float]) -> None:
    tabla.autofit = False
    for fila in tabla.rows:
        for i, celda in enumerate(fila.cells):
            celda.width = Cm(anchos_cm[i])


def _quitar_tema_fuente(estilo, fuente: str) -> None:
    estilo.font.name = fuente
    r_fonts = estilo.element.get_or_add_rPr().get_or_add_rFonts()
    for atributo in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        r_fonts.attrib.pop(qn(atributo), None)
    r_fonts.set(qn("w:eastAsia"), fuente)


# ------------------------------------------------------------ configuración base
def _configurar_documento(doc: Document, p: Plantilla) -> None:
    seccion = doc.sections[0]
    seccion.page_width, seccion.page_height = Cm(21), Cm(29.7)
    seccion.left_margin = seccion.right_margin = Cm(2.5)
    seccion.top_margin, seccion.bottom_margin = Cm(2.5), Cm(2.2)

    normal = doc.styles["Normal"]
    _quitar_tema_fuente(normal, p.fuente)
    normal.font.size = Pt(p.tamano)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for nombre, tam in (("Title", p.tamano + 7), ("Heading 1", p.tamano + 1), ("Heading 2", p.tamano)):
        estilo = doc.styles[nombre]
        _quitar_tema_fuente(estilo, p.fuente)
        estilo.font.size = Pt(tam)
        estilo.font.bold = True
        estilo.font.color.rgb = _rgb(p.color)
        p_pr = estilo.element.get_or_add_pPr()
        for borde in p_pr.findall(qn("w:pBdr")):
            p_pr.remove(borde)  # el estilo Title trae una línea azul por defecto
    doc.styles["Heading 1"].paragraph_format.space_before = Pt(14)
    doc.styles["Heading 1"].paragraph_format.space_after = Pt(4)
    doc.styles["Title"].paragraph_format.space_after = Pt(10)

    doc.core_properties.author = "Generador de Informes IA"
    doc.core_properties.title = p.nombre

    # Encabezado de página
    cab = seccion.header.paragraphs[0]
    cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = cab.add_run("{{ institucion }}  ·  {{ codigo }}")
    r.font.size, r.font.color.rgb = Pt(8), RGBColor(0x6B, 0x72, 0x80)

    # Pie de página con numeración
    pie = seccion.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = pie.add_run("Documento generado con Generador de Informes IA  ·  Página ")
    r.font.size, r.font.color.rgb = Pt(8), RGBColor(0x6B, 0x72, 0x80)
    _campo_word(pie, "PAGE")
    r = pie.add_run(" de ")
    r.font.size, r.font.color.rgb = Pt(8), RGBColor(0x6B, 0x72, 0x80)
    _campo_word(pie, "NUMPAGES")


# ----------------------------------------------------------------- bloques
def _b_titulo(doc, p, texto):
    t = doc.add_heading(texto, level=0)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER


def _b_subtitulo(doc, p, texto):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = par.add_run(texto)
    r.italic = True
    r.font.size = Pt(p.tamano + 2)


def _b_tabla(doc, p, filas):
    tabla = doc.add_table(rows=len(filas), cols=2)
    tabla.style = "Table Grid"
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (etiqueta, variable) in enumerate(filas):
        izq, der = tabla.cell(i, 0), tabla.cell(i, 1)
        izq.paragraphs[0].add_run(etiqueta).bold = True
        der.paragraphs[0].add_run(variable)
        _sombrear(izq, _tinte(p.color))
        for celda in (izq, der):
            celda.paragraphs[0].paragraph_format.space_after = Pt(2)
    _fijar_anchos(tabla, [5.0, ANCHO_UTIL - 5.0])


def _b_campos(doc, p, filas):
    tabla = doc.add_table(rows=len(filas), cols=3)
    for i, (etiqueta, valor) in enumerate(filas):
        c0, c1, c2 = (tabla.cell(i, j) for j in range(3))
        c0.paragraphs[0].add_run(etiqueta).bold = True
        c1.paragraphs[0].add_run(":")
        c2.paragraphs[0].add_run(valor)
        for c in (c0, c1, c2):
            c.paragraphs[0].paragraph_format.space_after = Pt(3)
    _fijar_anchos(tabla, [3.2, 0.5, ANCHO_UTIL - 3.7])
    regla = doc.add_paragraph()
    _borde_inferior(regla)
    regla.paragraph_format.space_after = Pt(8)


def _b_seccion(doc, p, titulo, variable):
    if titulo:
        doc.add_heading(titulo, level=1)
    if variable:
        par = doc.add_paragraph(f"{{{{ {variable} }}}}")
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.paragraph_format.space_after = Pt(10)


def _b_texto(doc, p, texto):
    par = doc.add_paragraph(texto)
    par.paragraph_format.space_before = Pt(4)
    par.paragraph_format.space_after = Pt(8)


def _b_derecha(doc, p, texto):
    par = doc.add_paragraph(texto)
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def _b_centrado(doc, p, texto, tam=12, negrita=False, espacio_antes=0):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(espacio_antes * 12)
    r = par.add_run(texto)
    r.font.size, r.bold = Pt(tam), negrita
    if negrita:
        r.font.color.rgb = _rgb(p.color)


def _b_espacio(doc, p, n=1):
    for _ in range(n):
        doc.add_paragraph().paragraph_format.space_after = Pt(6)


def _b_firmas(doc, p, firmas):
    doc.add_paragraph().paragraph_format.space_after = Pt(18)
    tabla = doc.add_table(rows=1, cols=len(firmas))
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (nombre, cargo) in enumerate(firmas):
        celda = tabla.cell(0, i)
        linea = celda.paragraphs[0]
        linea.alignment = WD_ALIGN_PARAGRAPH.CENTER
        linea.add_run("______________________________")
        n = celda.add_paragraph()
        n.alignment = WD_ALIGN_PARAGRAPH.CENTER
        n.add_run(nombre).bold = True
        n.paragraph_format.space_after = Pt(0)
        c = celda.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.add_run(cargo)
        r.font.size = Pt(p.tamano - 1)
    _fijar_anchos(tabla, [ANCHO_UTIL / len(firmas)] * len(firmas))


def _b_tabla_vacia(doc, p, cabeceras, filas=3):
    tabla = doc.add_table(rows=filas + 1, cols=len(cabeceras))
    tabla.style = "Table Grid"
    for i, texto in enumerate(cabeceras):
        celda = tabla.cell(0, i)
        celda.paragraphs[0].add_run(texto).bold = True
        _sombrear(celda, _tinte(p.color))
    anchos = [1.2] + [(ANCHO_UTIL - 1.2 - 3.0) / max(1, len(cabeceras) - 2)] * (len(cabeceras) - 2) + [3.0]
    _fijar_anchos(tabla, anchos if len(cabeceras) > 2 else [ANCHO_UTIL / len(cabeceras)] * len(cabeceras))


def _b_salto(doc, p):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


_BLOQUES = {
    "titulo": _b_titulo, "subtitulo": _b_subtitulo, "tabla": _b_tabla, "campos": _b_campos,
    "seccion": _b_seccion, "texto": _b_texto, "derecha": _b_derecha, "centrado": _b_centrado,
    "espacio": _b_espacio, "firmas": _b_firmas, "tabla_vacia": _b_tabla_vacia, "salto": _b_salto,
}


# ------------------------------------------------------------------ API pública
def construir_plantilla(p: Plantilla, carpeta: Path | None = None) -> Path:
    carpeta = carpeta or config.CARPETA_PLANTILLAS
    carpeta.mkdir(parents=True, exist_ok=True)
    doc = Document()
    _configurar_documento(doc, p)
    for bloque in p.bloques:
        _BLOQUES[bloque[0]](doc, p, *bloque[1:])
    ruta = carpeta / f"{p.id}.docx"
    doc.save(ruta)
    return ruta


def construir_todas() -> list[Path]:
    return [construir_plantilla(p) for p in PLANTILLAS]


def asegurar_plantillas() -> None:
    """Crea las plantillas que falten (se llama al iniciar el servidor)."""
    for p in PLANTILLAS:
        if not p.archivo.is_file():
            construir_plantilla(p)


if __name__ == "__main__":
    for ruta in construir_todas():
        print(f"Plantilla creada: {ruta}")
