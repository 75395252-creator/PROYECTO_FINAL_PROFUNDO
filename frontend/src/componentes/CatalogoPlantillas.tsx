import { useState } from 'react'
import type { CatalogoPlantillasResp } from '../tipos/tipos'

interface Props {
  catalogo: CatalogoPlantillasResp | null
  alUsar: (id: string) => void
}

export function CatalogoPlantillas({ catalogo, alUsar }: Props) {
  const [busqueda, setBusqueda] = useState('')
  if (!catalogo) return <p className="vacio">Cargando catálogo…</p>

  const t = busqueda.trim().toLowerCase()
  const coincide = (texto: string) => !t || texto.toLowerCase().includes(t)

  return (
    <div>
      <div className="encabezado-vista">
        <div>
          <h1>Catálogo de plantillas</h1>
          <p>{catalogo.total} plantillas en {catalogo.categorias.length} categorías. Todas se generan con marcadores Jinja2 y docxtpl.</p>
        </div>
        <input type="search" placeholder="Buscar plantilla…" value={busqueda} onChange={(e) => setBusqueda(e.target.value)} />
      </div>

      {catalogo.categorias.map((cat) => {
        const lista = catalogo.plantillas.filter((p) => p.categoria === cat && coincide(`${p.nombre} ${p.descripcion}`))
        if (lista.length === 0) return null
        return (
          <section key={cat} className="bloque-categoria">
            <h2>{cat} <small>{lista.length}</small></h2>
            <div className="rejilla-plantillas">
              {lista.map((p) => (
                <article key={p.id} className="tarjeta-catalogo">
                  <div className="cab">
                    <span className="icono">{p.icono}</span>
                    {p.usa_ia ? <span className="etiqueta ia">Con IA</span> : <span className="etiqueta">Sin IA</span>}
                  </div>
                  <h3>{p.nombre}</h3>
                  <p>{p.descripcion}</p>
                  {p.secciones.length > 0 && <small className="secciones">{p.secciones.length} secciones: {p.secciones.slice(0, 3).join(' · ')}{p.secciones.length > 3 ? '…' : ''}</small>}
                  <button type="button" className="btn btn-secundario" onClick={() => alUsar(p.id)}>Usar esta plantilla</button>
                </article>
              ))}
            </div>
          </section>
        )
      })}
    </div>
  )
}
