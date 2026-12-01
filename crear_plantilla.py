import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

os.makedirs("plantillas", exist_ok=True)
doc = Document()

# Título principal
titulo = doc.add_heading("INFORME TÉCNICO N.° {{ codigo }}", level=0)
titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Tabla de encabezado (datos provenientes de PostgreSQL)
tabla = doc.add_table(rows=5, cols=2)
tabla.style = "Table Grid"

campos_encabezado = [
    ("Título del Informe:", "{{ titulo }}"),
    ("Fecha de Emisión:", "{{ fecha }}"),
    ("Área Solicitante:", "{{ area }}"),
    ("Solicitante:", "{{ solicitante }}"),
    ("Responsable Técnico:", "{{ responsable }}"),
]

for idx, (etiqueta, marcador) in enumerate(campos_encabezado):
    celda_izq = tabla.cell(idx, 0)
    celda_der = tabla.cell(idx, 1)
    celda_izq.text = etiqueta
    celda_izq.paragraphs[0].runs[0].bold = True
    celda_der.text = marcador

doc.add_paragraph()  # Espacio

# Sección 1: Cuerpo del informe (proveniente del archivo .txt)
doc.add_heading("1. DESARROLLO Y HALLAZGOS", level=1)
p_cuerpo = doc.add_paragraph("{{ cuerpo }}")
p_cuerpo.paragraph_format.space_after = Pt(12)

# Sección 2: Conclusiones (placeholder en Entregable 1; IA en Entregable 2)
doc.add_heading("2. CONCLUSIONES", level=1)
p_conc = doc.add_paragraph("{{ conclusiones }}")
p_conc.paragraph_format.space_after = Pt(12)

# Sección 3: Recomendaciones (placeholder en Entregable 1; IA en Entregable 2)
doc.add_heading("3. RECOMENDACIONES", level=1)
p_rec = doc.add_paragraph("{{ recomendaciones }}")

ruta_salida = os.path.join("plantillas", "plantilla_informe.docx")
doc.save(ruta_salida)
print(f"Plantilla creada exitosamente en: {ruta_salida}")