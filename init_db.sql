-- Crear tabla de informes
CREATE TABLE IF NOT EXISTS informes (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(30) UNIQUE NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    fecha DATE NOT NULL,
    area VARCHAR(120) NOT NULL,
    solicitante VARCHAR(150) NOT NULL,
    responsable VARCHAR(150) NOT NULL,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insertar 5 registros de prueba (mínimo requerido)
INSERT INTO informes (codigo, titulo, fecha, area, solicitante, responsable) VALUES
('INF-2026-001', 'Evaluación de Rendimiento de Servidores en Producción', '2026-03-10', 'Infraestructura TI', 'Ing. Carlos Mendoza', 'Ana Gómez'),
('INF-2026-002', 'Auditoría de Seguridad en Aplicaciones Web Internas', '2026-03-15', 'Ciberseguridad', 'Dra. Elena Ríos', 'Luis Fernández'),
('INF-2026-003', 'Análisis de Deserción Estudiantil Semestre 2025-II', '2026-03-20', 'Bienestar Universitario', 'Mg. Jorge Quispe', 'María Torres'),
('INF-2026-004', 'Diagnóstico de Conectividad de Red en Laboratorios', '2026-03-25', 'Soporte Técnico', 'Ing. Pedro Mamani', 'Carlos Vargas'),
('INF-2026-005', 'Reporte de Consumo Energético del Centro de Datos', '2026-04-01', 'Operaciones y Mantenimiento', 'Arq. Sofía Paredes', 'Diego Rojas')
ON CONFLICT (codigo) DO NOTHING;