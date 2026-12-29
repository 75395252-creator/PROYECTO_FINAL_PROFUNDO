"""
CONEXIÓN A POSTGRESQL (con pool de conexiones)
----------------------------------------------
Un pool reutiliza conexiones abiertas: es mucho más rápido que abrir una
conexión nueva en cada consulta (como hacía la versión anterior).
"""
from contextlib import contextmanager

from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

from app import config
from app.errores import ErrorBaseDatos

_pool: ThreadedConnectionPool | None = None


def _obtener_pool() -> ThreadedConnectionPool:
    global _pool
    if _pool is None:
        try:
            _pool = ThreadedConnectionPool(
                1,
                8,
                host=config.DB_HOST,
                port=config.DB_PORT,
                dbname=config.DB_NAME,
                user=config.DB_USER,
                password=config.DB_PASSWORD,
                cursor_factory=RealDictCursor,
            )
        except Exception as e:  # noqa: BLE001
            raise ErrorBaseDatos(f"Error de conexión con PostgreSQL: {e}")
    return _pool


@contextmanager
def obtener_conexion():
    """Uso:  with obtener_conexion() as conn:  with conn.cursor() as cur: ..."""
    pool = _obtener_pool()
    conn = pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)


def verificar_conexion() -> bool:
    try:
        with obtener_conexion() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
        return True
    except Exception:  # noqa: BLE001
        return False
