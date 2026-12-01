import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

def obtener_encabezado_por_codigo(codigo: str) -> dict | None:
    conn = None
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "informes_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            cursor_factory=RealDictCursor
        )
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT codigo, titulo, TO_CHAR(fecha, 'DD/MM/YYYY') AS fecha,
                       area, solicitante, responsable
                FROM informes
                WHERE codigo = %s;
                """,
                (codigo.strip().upper(),)
            )
            resultado = cur.fetchone()
            return dict(resultado) if resultado else None
    finally:
        if conn:
            conn.close()