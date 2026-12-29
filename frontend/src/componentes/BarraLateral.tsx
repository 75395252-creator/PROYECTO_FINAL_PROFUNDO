import type { EstadoSistema, Vista } from '../tipos/tipos'

interface Props {
  vista: Vista
  alCambiar: (v: Vista) => void
  estado: EstadoSistema | null
  sinConexion: boolean
}

const MENU: { id: Vista; icono: string; texto: string }[] = [
  { id: 'generar', icono: '⚡', texto: 'Generar informe' },
  { id: 'plantillas', icono: '🗂️', texto: 'Plantillas' },
  { id: 'nuevo', icono: '➕', texto: 'Nuevo informe' },
  { id: 'sistema', icono: '🖥️', texto: 'Estado del sistema' },
]

export function BarraLateral({ vista, alCambiar, estado, sinConexion }: Props) {
  let clase = 'punto punto-rojo'
  let texto = 'Sin conexión con el servidor'
  if (!sinConexion && estado) {
    if (estado.modelo_listo && estado.bd_ok) {
      clase = 'punto punto-verde'
      texto = 'IA y base de datos listas'
    } else {
      clase = 'punto punto-ambar'
      texto = estado.bd_ok ? 'Cargando modelo de IA…' : 'Base de datos no disponible'
    }
  }

  return (
    <aside className="lateral">
      <div className="marca">
        <span className="marca-logo">📄</span>
        <div>
          <strong>InformesIA</strong>
          <small>Generador de documentos</small>
        </div>
      </div>

      <nav className="menu" aria-label="Navegación principal">
        {MENU.map((m) => (
          <button
            key={m.id}
            type="button"
            className={`menu-item ${vista === m.id ? 'activo' : ''}`}
            onClick={() => alCambiar(m.id)}
          >
            <span aria-hidden>{m.icono}</span>
            {m.texto}
          </button>
        ))}
      </nav>

      <div className="lateral-pie">
        <div className="estado-mini">
          <span className={clase} />
          <span>{texto}</span>
        </div>
        <small>Qwen3-1.7B · FastAPI · PostgreSQL</small>
      </div>
    </aside>
  )
}
