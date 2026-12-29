"""
Ejecuta sql/init_db.sql en PostgreSQL (alternativa a psql, útil en Windows).
Uso (desde la carpeta backend):   python scripts/inicializar_bd.py
Crea la base de datos si no existe.
"""
import sys
from pathlib import Path

import psycopg2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import config  # noqa: E402

SQL = Path(__file__).resolve().parent.parent.parent / "sql" / "init_db.sql"


def main() -> None:
    admin = psycopg2.connect(host=config.DB_HOST, port=config.DB_PORT, dbname="postgres",
                             user=config.DB_USER, password=config.DB_PASSWORD)
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (config.DB_NAME,))
        if not cur.fetchone():
            cur.execute(f'CREATE DATABASE "{config.DB_NAME}";')
            print(f"Base de datos '{config.DB_NAME}' creada.")
    admin.close()

    conn = psycopg2.connect(host=config.DB_HOST, port=config.DB_PORT, dbname=config.DB_NAME,
                            user=config.DB_USER, password=config.DB_PASSWORD)
    with conn, conn.cursor() as cur:
        cur.execute(SQL.read_text(encoding="utf-8"))
    conn.close()
    print("Script SQL ejecutado correctamente (tablas y datos de prueba).")


if __name__ == "__main__":
    main()
