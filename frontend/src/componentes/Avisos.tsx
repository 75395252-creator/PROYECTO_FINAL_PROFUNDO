import type { Aviso } from '../tipos/tipos'

interface Props {
  avisos: Aviso[]
  alCerrar: (id: number) => void
}

export function Avisos({ avisos, alCerrar }: Props) {
  return (
    <div className="avisos" role="status" aria-live="polite">
      {avisos.map((a) => (
        <div key={a.id} className={`aviso aviso-${a.tipo}`}>
          <span>{a.tipo === 'error' ? '⚠️' : a.tipo === 'exito' ? '✅' : 'ℹ️'}</span>
          <p>{a.texto}</p>
          <button type="button" aria-label="Cerrar aviso" onClick={() => alCerrar(a.id)}>×</button>
        </div>
      ))}
    </div>
  )
}
