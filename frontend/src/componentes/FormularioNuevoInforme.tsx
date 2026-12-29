import { useState } from 'react'
import type { CatalogoPlantillasResp, NuevoInformeForm } from '../tipos/tipos'

interface Props {
  catalogo: CatalogoPlantillasResp | null
  guardando: boolean
  alGuardar: (datos: NuevoInformeForm) => void
}

const CATEGORIAS = ['Técnico', 'Administrativo', 'Académico', 'Ejecutivo', 'Comercial']
const hoy = () => new Date().toISOString().slice(0, 10)

const VACIO: NuevoInformeForm = {
  titulo: '', area: '', solicitante: '', responsable: '',
  categoria: 'Técnico', plantilla_sugerida: 'informe_tecnico', fecha: hoy(), cuerpo: '',
}

export function FormularioNuevoInforme({ catalogo, guardando, alGuardar }: Props) {
  const [f, setF] = useState<NuevoInformeForm>(VACIO)
  const poner = (campo: keyof NuevoInformeForm) =>
    (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
      setF((prev) => ({ ...prev, [campo]: e.target.value }))

  const enviar = (e: React.FormEvent) => {
    e.preventDefault()
    alGuardar(f)
  }

  return (
    <div>
      <div className="encabezado-vista">
        <div>
          <h1>Nuevo informe</h1>
          <p>Se guarda el encabezado en PostgreSQL y el desarrollo en un archivo .txt con el código asignado automáticamente.</p>
        </div>
      </div>

      <form className="panel formulario" onSubmit={enviar}>
        <label className="ancho-total">Título del informe
          <input required minLength={5} value={f.titulo} onChange={poner('titulo')} placeholder="Ej. Evaluación del sistema de respaldos" />
        </label>
        <label>Área
          <input required value={f.area} onChange={poner('area')} placeholder="Ej. Infraestructura TI" />
        </label>
        <label>Fecha
          <input type="date" required value={f.fecha} onChange={poner('fecha')} />
        </label>
        <label>Solicitante
          <input required value={f.solicitante} onChange={poner('solicitante')} placeholder="Ej. Ing. Carlos Mendoza" />
        </label>
        <label>Responsable
          <input required value={f.responsable} onChange={poner('responsable')} placeholder="Ej. Ana Gómez" />
        </label>
        <label>Categoría
          <select value={f.categoria} onChange={poner('categoria')}>
            {CATEGORIAS.map((c) => <option key={c}>{c}</option>)}
          </select>
        </label>
        <label>Plantilla sugerida
          <select value={f.plantilla_sugerida} onChange={poner('plantilla_sugerida')}>
            {(catalogo?.plantillas ?? []).map((p) => <option key={p.id} value={p.id}>{p.nombre}</option>)}
          </select>
        </label>
        <label className="ancho-total">Desarrollo del informe (hallazgos, datos, hechos)
          <textarea required minLength={30} rows={9} value={f.cuerpo} onChange={poner('cuerpo')}
            placeholder="Escribe el contenido principal. La IA redactará las conclusiones y recomendaciones a partir de este texto." />
          <small>{f.cuerpo.length} caracteres</small>
        </label>
        <div className="ancho-total acciones-form">
          <button type="button" className="btn btn-secundario" onClick={() => setF({ ...VACIO, fecha: hoy() })}>Limpiar</button>
          <button type="submit" className="btn btn-primario" disabled={guardando}>{guardando ? 'Guardando…' : 'Guardar informe'}</button>
        </div>
      </form>
    </div>
  )
}
