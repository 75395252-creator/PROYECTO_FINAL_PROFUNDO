"""
CONSULTAS SQL (tabla `informes` y caché de IA `informes_ia_cache`)
------------------------------------------------------------------
Aquí está TODO el SQL del proyecto.
"""
from app.db.conexion_postgresql import obtener_conexion
from app.errores import ErrorBaseDatos

_SELECT_INFORME = """
    SELECT codigo, titulo,
           TO_CHAR(fecha, 'DD/MM/YYYY') AS fecha,
           TO_CHAR(fecha, 'YYYY-MM-DD') AS fecha_iso,
           area, solicitante, responsable,
           COALESCE(categoria, 'Técnico') AS categoria,
           COALESCE(plantilla_sugerida, 'informe_tecnico') AS plantilla_sugerida
    FROM informes
"""


def asegurar_estructura() -> None:
    """Crea/actualiza tablas al iniciar (por si la BD venía de la versión anterior)."""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("ALTER TABLE informes ADD COLUMN IF NOT EXISTS categoria VARCHAR(60) DEFAULT 'Técnico';")
            cur.execute("ALTER TABLE informes ADD COLUMN IF NOT EXISTS plantilla_sugerida VARCHAR(60) DEFAULT 'informe_tecnico';")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS informes_ia_cache (
                    id SERIAL PRIMARY KEY,
                    codigo VARCHAR(30) NOT NULL,
                    hash_cuerpo CHAR(64) NOT NULL,
                    modelo VARCHAR(120) NOT NULL,
                    conclusiones TEXT NOT NULL,
                    recomendaciones TEXT NOT NULL,
                    segundos_generacion NUMERIC(8,2),
                    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (codigo, hash_cuerpo, modelo)
                );
                """
            )


# ---------------------------------------------------------------- informes
def obtener_encabezado_por_codigo(codigo: str) -> dict | None:
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(_SELECT_INFORME + " WHERE codigo = %s;", (codigo.strip().upper(),))
            fila = cur.fetchone()
            return dict(fila) if fila else None


def listar_informes(texto: str = "", area: str = "", categoria: str = "", limite: int = 200) -> list[dict]:
    condiciones, params = [], []
    if texto:
        condiciones.append("(codigo ILIKE %s OR titulo ILIKE %s OR solicitante ILIKE %s OR responsable ILIKE %s)")
        params += [f"%{texto}%"] * 4
    if area:
        condiciones.append("area = %s")
        params.append(area)
    if categoria:
        condiciones.append("COALESCE(categoria, 'Técnico') = %s")
        params.append(categoria)
    where = (" WHERE " + " AND ".join(condiciones)) if condiciones else ""
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(_SELECT_INFORME + where + " ORDER BY codigo LIMIT %s;", (*params, limite))
            return [dict(f) for f in cur.fetchall()]


def listar_areas_y_categorias() -> dict:
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT DISTINCT area FROM informes ORDER BY area;")
            areas = [f["area"] for f in cur.fetchall()]
            cur.execute("SELECT DISTINCT COALESCE(categoria,'Técnico') AS c FROM informes ORDER BY c;")
            categorias = [f["c"] for f in cur.fetchall()]
    return {"areas": areas, "categorias": categorias}


def siguiente_codigo(anio: int) -> str:
    prefijo = f"INF-{anio}-"
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM informes WHERE codigo LIKE %s;", (prefijo + "%",))
            n = cur.fetchone()["n"]
            while True:
                n += 1
                candidato = f"{prefijo}{n:03d}"
                cur.execute("SELECT 1 FROM informes WHERE codigo = %s;", (candidato,))
                if not cur.fetchone():
                    return candidato


def insertar_informe(d: dict) -> None:
    try:
        with obtener_conexion() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO informes (codigo, titulo, fecha, area, solicitante, responsable,
                                          categoria, plantilla_sugerida)
                    VALUES (%(codigo)s, %(titulo)s, %(fecha)s, %(area)s, %(solicitante)s,
                            %(responsable)s, %(categoria)s, %(plantilla_sugerida)s);
                    """,
                    d,
                )
    except Exception as e:  # noqa: BLE001
        if "duplicate key" in str(e).lower():
            raise ErrorBaseDatos(f"Ya existe un informe con el código '{d['codigo']}'.", 409)
        raise ErrorBaseDatos(f"No se pudo guardar el informe: {e}")


# --------------------------------------------------------------- caché de IA
def leer_cache_ia(codigo: str, hash_cuerpo: str, modelo: str) -> dict | None:
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT conclusiones, recomendaciones, segundos_generacion
                   FROM informes_ia_cache
                   WHERE codigo = %s AND hash_cuerpo = %s AND modelo = %s;""",
                (codigo, hash_cuerpo, modelo),
            )
            fila = cur.fetchone()
            return dict(fila) if fila else None


def guardar_cache_ia(codigo: str, hash_cuerpo: str, modelo: str,
                     conclusiones: str, recomendaciones: str, segundos: float) -> None:
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO informes_ia_cache
                       (codigo, hash_cuerpo, modelo, conclusiones, recomendaciones, segundos_generacion)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (codigo, hash_cuerpo, modelo) DO UPDATE
                   SET conclusiones = EXCLUDED.conclusiones,
                       recomendaciones = EXCLUDED.recomendaciones,
                       segundos_generacion = EXCLUDED.segundos_generacion,
                       creado_en = CURRENT_TIMESTAMP;""",
                (codigo, hash_cuerpo, modelo, conclusiones, recomendaciones, round(segundos, 2)),
            )


def contar_cache_ia() -> int:
    with obtener_conexion() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM informes_ia_cache;")
            return int(cur.fetchone()["n"])
