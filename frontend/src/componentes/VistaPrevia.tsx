import type { DatosBase, VistaPreviaDatos } from '../tipos/tipos'

interface Props {
  base: DatosBase | null
  completa: VistaPreviaDatos | null
  generandoIA: boolean
  descargando: boolean
  alDescargar: () => void
  alRegenerar: () => void
}

function Esqueleto() {
  return (
    <div className="esqueleto" aria-hidden>
      <span /><span /><span className="corto" />
    </div>
  )
}

export function VistaPrevia({ base, completa, generandoIA, descargando, alDescargar, alRegenerar }: Props) {
  if (!base) {
    return (
      <section className="panel vista-vacia">
        <div className="ilustracion">📄</div>
        <h3>Vista previa del documento</h3>
        <p>Selecciona un informe y una plantilla. Los datos aparecen al instante y la IA redacta las conclusiones y recomendaciones.</p>
      </section>
    )
  }

  const { encabezado: enc, cuerpo } = base
  const usaIA = completa ? completa.meta.usa_ia : true
  const meta = completa?.meta

  return (
    <section className="panel vista-previa">
      <div className="barra-accion">
        <div>
          <h2>{enc.codigo}</h2>
          <div className="etiquetas">
            {completa && <span className="etiqueta fuerte">{completa.plantilla.nombre}</span>}
            {meta && usaIA && (
              <span className={`etiqueta ${meta.desde_cache ? 'ok' : 'ia'}`}>
                {meta.desde_cache ? '⚡ Desde caché (instantáneo)' : `🤖 Redactado por Qwen en ${meta.segundos_ia} s`}
              </span>
            )}
            {meta && !usaIA && <span className="etiqueta ok">Plantilla sin IA · inmediato</span>}
          </div>
        </div>
        <div className="acciones">
          {completa && usaIA && (
            <button type="button" className="btn btn-secundario" onClick={alRegenerar} disabled={generandoIA}>
              ↻ Regenerar con IA
            </button>
          )}
          <button type="button" className="btn btn-primario" onClick={alDescargar} disabled={descargando || generandoIA}>
            {descargando ? 'Preparando…' : '⬇ Descargar Word (.docx)'}
          </button>
        </div>
      </div>

      {generandoIA && (
        <div className="progreso" role="progressbar" aria-label="Redactando con IA">
          <div className="barra"><div className="barra-relleno" /></div>
          <span>Qwen3-1.7B está redactando conclusiones y recomendaciones… la primera vez puede tardar; las siguientes son instantáneas.</span>
        </div>
      )}

      <article className="hoja">
        <header>
          <small>{completa?.plantilla.categoria ?? 'Documento'}</small>
          <h3>{enc.titulo}</h3>
        </header>

        <dl className="datos">
          <div><dt>Fecha</dt><dd>{enc.fecha}</dd></div>
          <div><dt>Área</dt><dd>{enc.area}</dd></div>
          <div><dt>Solicitante</dt><dd>{enc.solicitante}</dd></div>
          <div><dt>Responsable</dt><dd>{enc.responsable}</dd></div>
        </dl>

        <h4>Desarrollo <span className="origen">archivo .txt</span></h4>
        <p className="texto">{cuerpo}</p>

        {usaIA && (
          <>
            <h4>Conclusiones <span className="origen ia">Qwen3-1.7B</span></h4>
            {completa ? <p className="texto">{completa.conclusiones}</p> : <Esqueleto />}

            <h4>Recomendaciones <span className="origen ia">Qwen3-1.7B</span></h4>
            {completa ? <p className="texto">{completa.recomendaciones}</p> : <Esqueleto />}
          </>
        )}
      </article>

      {completa && completa.plantilla.secciones.length > 0 && (
        <p className="pie-vista">
          Estructura del Word: {completa.plantilla.secciones.join(' › ')}
        </p>
      )}
    </section>
  )
}
