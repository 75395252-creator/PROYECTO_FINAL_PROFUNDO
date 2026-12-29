# Generador Automático de Informes con IA

Genera documentos Word (`.docx`) combinando datos de **PostgreSQL**, el desarrollo escrito en un archivo **.txt** y conclusiones y recomendaciones redactadas por **Qwen3-1.7B** en local.

`Python` · `FastAPI` · `PostgreSQL` · `Transformers` · `docxtpl` · `React` · `TypeScript`

## Características

- IA local, sin APIs de pago; con el modelo descargado funciona sin internet.
- Dos prompts independientes (conclusiones y recomendaciones), procesados en un solo lote.
- Control de calidad de la salida y reintentos automáticos.
- Caché en memoria y en PostgreSQL para no repetir inferencias.
- 18 plantillas Word en 4 categorías, además de plantillas propias.
- Interfaz web para generar, previsualizar, descargar y crear informes.

## Arquitectura

```mermaid
flowchart TD
    UI[React + TypeScript] --> API[API FastAPI]
    API --> S[Servicio de informes]
    S --> DB[(PostgreSQL)]
    S --> TXT[Archivos .txt]
    S --> IA[Qwen3-1.7B]
    S --> W[docxtpl + Jinja2]
    W --> DOC[Documento .docx]
```

## Requisitos

- Python 3.10 o superior
- Node.js 20.19 o superior
- PostgreSQL 14 o superior
- Unos 3.5 GB libres para el modelo (GPU opcional)

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/75395252-creator/PROYECTO_FINAL_PROFUNDO.git
cd PROYECTO_FINAL_PROFUNDO
```

### 2. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Linux/Mac: cp .env.example .env
```

Edita `.env` con tu contraseña de PostgreSQL. Luego:

```bash
python scripts/inicializar_bd.py          # crea la base y los datos de prueba
python scripts/descargar_modelo_qwen.py   # descarga el modelo (una sola vez)
uvicorn app.main:app --port 8000
```

### 3. Frontend (en otra terminal)

```bash
cd frontend
npm install
npm run dev
```

| Servicio | URL |
| --- | --- |
| Aplicación web | http://localhost:5173 |
| Documentación de la API | http://127.0.0.1:8000/docs |

## Configuración (`backend/.env`)

| Variable | Descripción | Por defecto |
| --- | --- | --- |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Conexión a PostgreSQL | `localhost`, `5432`, `informes_db`, `postgres`, vacío |
| `QWEN_MODEL_ID` | Ruta o identificador del modelo | Carpeta local o Hugging Face |
| `QWEN_SOLO_LOCAL` | `1` para no consultar internet | `0` |
| `IA_PRECARGAR` | Cargar el modelo al iniciar | `1` |
| `IA_MAX_TOKENS` | Máximo de tokens por sección | `220` |
| `INSTITUCION`, `LUGAR`, `LEMA_ANIO` | Datos que aparecen en los documentos | Genéricos |

## API

| Método | Ruta | Función |
| --- | --- | --- |
| GET | `/api/informes` | Listar y buscar informes |
| POST | `/api/informes` | Crear un informe |
| GET | `/api/informes/{codigo}/datos` | Encabezado y desarrollo, sin IA |
| GET | `/api/informes/{codigo}/vista-previa` | Contenido completo con IA |
| GET | `/api/informes/{codigo}/generar` | Descargar el `.docx` |
| GET | `/api/plantillas` | Catálogo de plantillas |
| GET | `/api/sistema/estado` | Estado de la base, el modelo y la caché |

## Plantillas

| Categoría | Plantillas |
| --- | --- |
| Informes técnicos | Estándar, auditoría, incidente, avance, mantenimiento |
| Administrativos | Informe, memorando, oficio, carta, acta, constancia, comisión |
| Académicos | Informe con carátula, laboratorio, prácticas |
| Ejecutivos y comerciales | Ejecutivo, propuesta técnica, gestión |

Memorando, oficio, carta, acta y constancia no usan IA. Para añadir un formato propio, coloca un `.docx` con marcadores Jinja2 (`{{ titulo }}`, `{{ cuerpo }}`, `{{ conclusiones }}`, etc.) en `backend/plantillas/personalizadas/`.

## Estructura

```
├── sql/init_db.sql
├── backend/
│   ├── app/
│   │   ├── api/          # endpoints REST
│   │   ├── db/           # conexión y consultas
│   │   ├── ia/           # modelo, prompts y control de calidad
│   │   ├── documentos/   # plantillas y generación Word
│   │   └── servicios/    # lectura TXT, caché y orquestación
│   ├── datos_txt/        # desarrollo de cada informe
│   ├── plantillas/
│   ├── scripts/
│   └── tests/
└── frontend/src/         # interfaz React
```

## Pruebas

No necesitan PostgreSQL ni el modelo (se simulan).

```bash
cd backend
python -m pytest -v
```

## Limitaciones

- El texto generado por la IA debe revisarse antes de usarse.
- No hay autenticación de usuarios; está pensado para uso local.
- En CPU, la primera generación de cada informe puede tardar.

## Autores
-Flores Mamani Adams Freddy
-Gruber Coaquira Gian Carlos
-Grande Pacompia Efrain
-Mamaniancco Jack Anaderson 

- [Nombre del integrante]

Proyecto del curso de Aprendizaje Profundo, Ingeniería de Sistemas, Universidad Nacional del Altiplano – Puno, 2026-II.
