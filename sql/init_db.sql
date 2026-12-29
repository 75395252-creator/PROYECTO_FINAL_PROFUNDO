-- =====================================================================
-- MODELO DE DATOS  (PostgreSQL)
-- Se puede ejecutar varias veces sin duplicar datos.
-- =====================================================================
CREATE TABLE IF NOT EXISTS informes (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(30) UNIQUE NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    fecha DATE NOT NULL,
    area VARCHAR(120) NOT NULL,
    solicitante VARCHAR(150) NOT NULL,
    responsable VARCHAR(150) NOT NULL,
    categoria VARCHAR(60) DEFAULT 'Técnico',
    plantilla_sugerida VARCHAR(60) DEFAULT 'informe_tecnico',
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Por si la tabla venía de la versión anterior
ALTER TABLE informes ADD COLUMN IF NOT EXISTS categoria VARCHAR(60) DEFAULT 'Técnico';
ALTER TABLE informes ADD COLUMN IF NOT EXISTS plantilla_sugerida VARCHAR(60) DEFAULT 'informe_tecnico';

CREATE INDEX IF NOT EXISTS idx_informes_area ON informes (area);
CREATE INDEX IF NOT EXISTS idx_informes_categoria ON informes (categoria);

-- Caché de resultados de la IA (hace instantáneas las generaciones repetidas)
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

-- 14 informes de prueba (mínimo requerido: 5)
INSERT INTO informes (codigo, titulo, fecha, area, solicitante, responsable, categoria, plantilla_sugerida) VALUES
('INF-2026-001', 'Evaluación de Rendimiento de Servidores en Producción', '2026-03-10', 'Infraestructura TI', 'Ing. Carlos Mendoza', 'Ana Gómez', 'Técnico', 'informe_tecnico'),
('INF-2026-002', 'Auditoría de Seguridad en Aplicaciones Web Internas', '2026-03-15', 'Ciberseguridad', 'Dra. Elena Ríos', 'Luis Fernández', 'Técnico', 'informe_auditoria'),
('INF-2026-003', 'Análisis de Deserción Estudiantil Semestre 2025-II', '2026-03-20', 'Bienestar Universitario', 'Mg. Jorge Quispe', 'María Torres', 'Ejecutivo', 'informe_ejecutivo'),
('INF-2026-004', 'Diagnóstico de Conectividad de Red en Laboratorios', '2026-03-25', 'Soporte Técnico', 'Ing. Pedro Mamani', 'Carlos Vargas', 'Técnico', 'informe_mantenimiento'),
('INF-2026-005', 'Reporte de Consumo Energético del Centro de Datos', '2026-04-01', 'Operaciones y Mantenimiento', 'Arq. Sofía Paredes', 'Diego Rojas', 'Técnico', 'informe_tecnico'),
('INF-2026-006', 'Caída del Servicio de Correo Institucional', '2026-04-08', 'Infraestructura TI', 'Ing. Carlos Mendoza', 'Ana Gómez', 'Técnico', 'informe_incidente'),
('INF-2026-007', 'Avance del Proyecto de Digitalización de Trámites', '2026-04-15', 'Oficina de Planeamiento', 'Mg. Jorge Quispe', 'Rosa Condori', 'Técnico', 'informe_avance'),
('INF-2026-008', 'Medición de Latencia en Redes Inalámbricas', '2026-04-22', 'Escuela de Ingeniería de Sistemas', 'Ing. Marco Huanca', 'Equipo de Laboratorio 3', 'Académico', 'informe_laboratorio'),
('INF-2026-009', 'Prácticas Pre-Profesionales en Soporte Técnico', '2026-05-02', 'Escuela de Ingeniería de Sistemas', 'Ing. Marco Huanca', 'Luz Apaza', 'Académico', 'informe_practicas'),
('INF-2026-010', 'Capacitación en Ciberseguridad para Personal Administrativo', '2026-05-12', 'Ciberseguridad', 'Dra. Elena Ríos', 'Luis Fernández', 'Administrativo', 'informe_comision'),
('INF-2026-011', 'Reorganización del Archivo Central', '2026-05-20', 'Secretaría General', 'Lic. Rosa Mamani', 'Julio Ccari', 'Administrativo', 'informe_administrativo'),
('INF-2026-012', 'Implementación de Respaldos en la Nube', '2026-06-03', 'Infraestructura TI', 'Ing. Carlos Mendoza', 'Ana Gómez', 'Comercial', 'propuesta_tecnica'),
('INF-2026-013', 'Convocatoria a Reunión de Coordinación de Seguridad', '2026-06-10', 'Ciberseguridad', 'Dra. Elena Ríos', 'Luis Fernández', 'Administrativo', 'memorando'),
('INF-2026-014', 'Comité de Seguridad de la Información', '2026-06-17', 'Ciberseguridad', 'Dra. Elena Ríos', 'Luis Fernández', 'Administrativo', 'acta_reunion')
ON CONFLICT (codigo) DO UPDATE SET
    categoria = EXCLUDED.categoria,
    plantilla_sugerida = EXCLUDED.plantilla_sugerida;
