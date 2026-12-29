import { useState } from 'react'
import type { CatalogoPlantillasResp } from '../tipos/tipos'

interface Props {
  catalogo: CatalogoPlantillasResp | null
  seleccionada: string
  alSeleccionar: (id: string) => void
}

export function SelectorPlantilla({ catalogo, seleccionada, alSeleccionar }: Props) {
  const [categoria, setCategoria] = useState('')
  if (!catalogo) return <section className="panel"><p className="vacio">Cargando plantillas…</p></section>

  const actual = catalogo.plantillas.find((p) => p.id === seleccionada)
  const visibles = catalogo.plantillas.filter((p) => !categoria || p.categoria === categoria)

  return (
    <section className="panel">
      <div className="panel-titulo">
        <span className="paso">2</span>
        <h2>Elige la plantilla</h2>
        <small>{catalogo.total} disponibles</small>
      </div>

      <div className="chips">
        <button type="button" className={`chip ${!categoria ? 'activo' : ''}`} onClick={() => setCategoria('')}>Todas</button>
        {catalogo.categorias.map((c) => (
          <button key={c} type="button" className={`chip ${categoria === c ? 'activo' : ''}`} onClick={() => setCategoria(c)}>
            {c}
          </button>
        ))}
      </div>

      <div className="rejilla-plantillas compacta">
        {visibles.map((p) => (
          <button
            key={p.id}
            type="button"
            className={`tarjeta-plantilla ${seleccionada === p.id ? 'activo' : ''}`}
            onClick={() => alSeleccionar(p.id)}
            title={p.descripcion}
          >
            <span className="icono">{p.icono}</span>
            <span className="nombre">{p.nombre}</span>
            {p.usa_ia ? <span className="etiqueta ia">IA</span> : <span className="etiqueta">Rápida</span>}
          </button>
        ))}
      </div>

      {actual && <p className="descripcion-plantilla"><strong>{actual.nombre}:</strong> {actual.descripcion}</p>}
    </section>
  )
}
