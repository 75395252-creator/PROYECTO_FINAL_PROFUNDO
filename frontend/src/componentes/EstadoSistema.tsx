import type { EstadoSistema as Estado } from '../tipos/tipos'

interface Props {
  estado: Estado | null
  sinConexion: boolean
}

function Tarjeta({ titulo, valor, ok, detalle }: { titulo: string; valor: string; ok: boolean | null; detalle?: string }) {
  return (
    <div className="tarjeta-estado">
      <small>{titulo}</small>
      <strong className={ok === null ? '' : ok ? 'texto-ok' : 'texto-alerta'}>{valor}</strong>
      {detalle && <span>{detalle}</span>}
    </div>
  )
}

export function EstadoSistema({ estado, sinConexion }: Props) {
  return (
    <div>
      <div className="encabezado-vista">
        <div>
          <h1>Estado del sistema</h1>
          <p>Monitoreo en vivo de la base de datos, el modelo de IA y la caché de resultados.</p>
        </div>
      </div>
      {sinConexion && <div className="panel alerta-grande">No hay conexión con el backend. Inícialo con <code>uvicorn app.main:app --port 8000</code>.</div>}
      {estado && (
        <div className="rejilla-estado">
          <Tarjeta titulo="PostgreSQL" valor={estado.bd_ok ? 'Conectada' : 'Sin conexión'} ok={estado.bd_ok} />
          <Tarjeta titulo="Modelo de IA" valor={estado.modelo_listo ? 'Listo' : 'Cargando…'} ok={estado.modelo_listo} detalle={estado.modelo} />
          <Tarjeta titulo="Dispositivo" valor={estado.dispositivo.toUpperCase()} ok={null} detalle={estado.dispositivo === 'cpu' ? 'Sin GPU: la IA tarda más' : 'Aceleración por GPU'} />
          <Tarjeta titulo="Plantillas" valor={String(estado.plantillas)} ok={null} />
          <Tarjeta titulo="Caché en memoria" valor={String(estado.cache_memoria)} ok={null} detalle="resultados de IA reutilizables" />
          <Tarjeta titulo="Caché en BD" valor={String(estado.cache_bd)} ok={null} detalle="persisten tras reiniciar" />
        </div>
      )}
    </div>
  )
}
