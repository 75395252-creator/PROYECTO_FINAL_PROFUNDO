import { useMemo, useState } from 'react'
import type { Encabezado } from '../tipos/tipos'

interface Props {
  informes: Encabezado[]
  categorias: string[]
  seleccionado: string
  cargando: boolean
  alSeleccionar: (informe: Encabezado) => void
}

export function SelectorInforme({ informes, categorias, seleccionado, cargando, alSeleccionar }: Props) {
  const [texto, setTexto] = useState('')
  const [categoria, setCategoria] = useState('')

  // El filtrado es local: responde al instante mientras se escribe
  const filtrados = useMemo(() => {
    const t = texto.trim().toLowerCase()
    return informes.filter(
      (i) =>
        (!categoria || i.categoria === categoria) &&
        (!t || `${i.codigo} ${i.titulo} ${i.area} ${i.solicitante} ${i.responsable}`.toLowerCase().includes(t)),
    )
  }, [informes, texto, categoria])

  return (
    <section className="panel">
      <div className="panel-titulo">
        <span className="paso">1</span>
        <h2>Elige el informe</h2>
        <small>{filtrados.length} de {informes.length}</small>
      </div>

      <div className="fila-filtros">
        <input
          type="search"
          placeholder="Buscar por código, título, área o persona…"
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          aria-label="Buscar informe"
        />
        <select value={categoria} onChange={(e) => setCategoria(e.target.value)} aria-label="Filtrar por categoría">
          <option value="">Todas</option>
          {categorias.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>

      <ul className="lista-informes">
        {cargando && <li className="vacio">Cargando informes…</li>}
        {!cargando && filtrados.length === 0 && <li className="vacio">No hay informes que coincidan.</li>}
        {filtrados.map((i) => (
          <li key={i.codigo}>
            <button
              type="button"
              className={`item-informe ${seleccionado === i.codigo ? 'activo' : ''}`}
              onClick={() => alSeleccionar(i)}
            >
              <span className="codigo">{i.codigo}</span>
              <span className="titulo">{i.titulo}</span>
              <span className="meta">{i.area} · {i.fecha}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}
