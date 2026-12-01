# Sistema de Generación Automática de Documentos e Informes con IA-NLP (Entregable 1)

Sistema backend desarrollado en **Python + FastAPI** que automatiza la creación de informes técnicos en formato Microsoft Word (`.docx`) a partir de metadatos almacenados en **PostgreSQL**, contenido textual alojado en archivos `.txt` y plantillas dinámicas basadas en **Jinja2 + docxtpl**.

---

## Estructura del Proyecto

```text
generador-informes/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # Endpoints REST de FastAPI
│   │   ├── database.py          # Conexión y consultas a PostgreSQL
│   │   ├── file_reader.py       # Lectura y validación de archivos .txt
│   │   └── doc_generator.py     # Renderizado de plantilla con docxtpl
│   ├── datos_txt/               # Archivos fuente por código (INF-2026-001.txt, etc.)
│   ├── plantillas/
│   │   └── plantilla_informe.docx
│   ├── salida/                  # Informes .docx generados
│   ├── crear_plantilla.py       # Script generador de la plantilla base
│   ├── requirements.txt         # Dependencias de Python
│   └── .env.example             # Plantilla de variables de entorno
├── sql/
│   └── init_db.sql              # Script de creación de tabla y registros de prueba
└── README.md
```

---

## Requisitos Previos

* **Python 3.10** o superior.
* **PostgreSQL 15** o superior (con `pgAdmin 4` o `psql`).
* **Microsoft Word** o LibreOffice Writer para visualizar los documentos `.docx` generados.

---

## Instrucciones de Instalación y Ejecución

### 1. Configuración de la Base de Datos (PostgreSQL)

1. Abra **pgAdmin 4** o su cliente SQL de preferencia.
2. Cree una base de datos llamada `informes_db`.
3. Ejecute el script ubicado en `sql/init_db.sql` sobre `informes_db` para crear la tabla `informes` e insertar los 5 registros de prueba (`INF-2026-001` hasta `INF-2026-005`).

### 2. Configuración del Entorno Backend

Abra una terminal en la carpeta `backend/` y ejecute los siguientes comandos:

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual en Windows:
venv\Scripts\activate

# Activar entorno virtual en Linux/macOS:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Variables de Entorno

Cree un archivo `.env` dentro de la carpeta `backend/` tomando como referencia `.env.example`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=informes_db
DB_USER=postgres
DB_PASSWORD=su_contraseña_postgres
```

### 4. Generación de la Plantilla Word

Ejecute el script auxiliar para construir `plantillas/plantilla_informe.docx` con los marcadores Jinja2 limpios:

```bash
python crear_plantilla.py
```

### 5. Ejecución del Servidor API

Inicie el servidor de desarrollo con Uvicorn:

```bash
uvicorn app.main:app --reload
```

El servicio estará disponible en `http://127.0.0.1:8000`.

---

## Uso y Pruebas

1. Ingrese a la documentación interactiva en su navegador: **`http://127.0.0.1:8000/docs`**.
2. Despliegue el endpoint **`GET /api/informes/{codigo}/generar`**.
3. Haga clic en **Try it out**, ingrese un código válido (por ejemplo, `INF-2026-001`) y presione **Execute**.
4. Haga clic en **Download file** para obtener el archivo `INF-2026-001_generado.docx`.

---

## Alcance de Entregas

* **Entregable 1 (Actual):** Conexión a PostgreSQL, validación de archivos `.txt` (existencia, codificación UTF-8 y contenido no vacío), renderizado en `docxtpl` y descarga mediante FastAPI.
* **Entregable 2 (Próximo):** Integración local del modelo `Qwen/Qwen3-1.7B` para redacción automática de *Conclusiones* y *Recomendaciones*, interfaz web en React + TypeScript y pruebas unitarias con `pytest`.