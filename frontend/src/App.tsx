import { useCallback, useEffect, useRef, useState } from 'react'
import { api, descargarDocx } from './api/clienteApi'
import { Avisos } from './componentes/Avisos'
import { BarraLateral } from './componentes/BarraLateral'
import { CatalogoPlantillas } from './componentes/CatalogoPlantillas'
import { EstadoSistema } from './componentes/EstadoSistema'
import { FormularioNuevoInforme } from './componentes/FormularioNuevoInforme'
import { SelectorInforme } from './componentes/SelectorInforme'
import { SelectorPlantilla } from './componentes/SelectorPlantilla'
import { VistaPrevia } from './componentes/VistaPrevia'
import type {
  Aviso, CatalogoPlantillasResp, DatosBase, Encabezado, EstadoSistema as Estado,
  NuevoInformeForm, TipoAviso, Vista, VistaPreviaDatos,
} from './tipos/tipos'

export default function App() {
  const [vista, setVista] = useState<Vista>('generar')
  const [informes, setInformes] = useState<Encabezado[]>([])
  const [categorias, setCategorias] = useState<string[]>([])
  const [cargandoLista, setCargandoLista] = useState(true)
  const [catalogo, setCatalogo] = useState<CatalogoPlantillasResp | null>(null)
  const [estado, setEstado] = useState<Estado | null>(null)
  const [sinConexion, setSinConexion] = useState(false)

  const [codigo, setCodigo] = useState('')
  const [plantilla, setPlantilla] = useState('informe_tecnico')
  const [base, setBase] = useState<DatosBase | null>(null)
  const [completa, setCompleta] = useState<VistaPreviaDatos | null>(null)
  const [generandoIA, setGenerandoIA] = useState(false)
  const [descargando, setDescargando] = useState(false)
  const [guardando, setGuardando] = useState(false)
  const [avisos, setAvisos] = useState<Aviso[]>([])

  const controlador = useRef<AbortController | null>(null)
  const contadorAvisos = useRef(0)

  const avisar = useCallback((tipo: TipoAviso, texto: string) => {
    const id = ++contadorAvisos.current
    setAvisos((prev) => [...prev, { id, tipo, texto }])
    window.setTimeout(() => setAvisos((prev) => prev.filter((a) => a.id !== id)), tipo === 'error' ? 8000 : 4500)
  }, [])

  const mensaje = (e: unknown) => (e instanceof Error ? e.message : 'Error inesperado.')

  // ---------- carga inicial
  const cargarInformes = useCallback(async () => {
    setCargandoLista(true)
    try {
      const r = await api.informes()
      setInformes(r.informes)
      setCategorias(r.categorias)
    } catch (e) {
      avisar('error', mensaje(e))
    } finally {
      setCargandoLista(false)
    }
  }, [avisar])

  useEffect(() => {
    if (sinConexion) return
    void cargarInformes()
    api.plantillas().then(setCatalogo).catch((e) => avisar('error', mensaje(e)))
  }, [sinConexion, cargarInformes, avisar])

  // ---------- estado del sistema (sondeo)
  useEffect(() => {
    let activo = true
    let temporizador = 0
    const sondear = async () => {
      let listo = false
      try {
        const e = await api.estado()
        if (!activo) return
        setEstado(e)
        setSinConexion(false)
        listo = e.modelo_listo && e.bd_ok
      } catch {
        if (activo) setSinConexion(true)
      }
      if (activo) temporizador = window.setTimeout(sondear, listo ? 30000 : 4000)
    }
    void sondear()
    return () => {
      activo = false
      window.clearTimeout(temporizador)
    }
  }, [])

  // ---------- vista previa: datos al instante, IA después
  const cargarVistaPrevia = useCallback(
    async (cod: string, plant: string, forzar = false) => {
      controlador.current?.abort()
      const ctl = new AbortController()
      controlador.current = ctl
      setGenerandoIA(true)
      if (forzar) setCompleta(null)
      try {
        const completa = await api.vistaPrevia(cod, plant, forzar, ctl.signal)
        setBase({ encabezado: completa.encabezado, cuerpo: completa.cuerpo })
        setCompleta(completa)
      } catch (e) {
        if (e instanceof DOMException && e.name === 'AbortError') return
        avisar('error', mensaje(e))
      } finally {
        if (controlador.current === ctl) setGenerandoIA(false)
      }
    },
    [avisar],
  )

  const elegirInforme = async (informe: Encabezado, plantillaForzada?: string) => {
    const plant = plantillaForzada ?? informe.plantilla_sugerida ?? 'informe_tecnico'
    controlador.current?.abort()
    setCodigo(informe.codigo)
    setPlantilla(plant)
    setCompleta(null)
    setBase(null)
    try {
      setBase(await api.datos(informe.codigo)) // aparece en milisegundos
    } catch (e) {
      avisar('error', mensaje(e))
      return
    }
    void cargarVistaPrevia(informe.codigo, plant)
  }

  const elegirPlantilla = (id: string) => {
    setPlantilla(id)
    if (codigo) {
      setCompleta(null)
      void cargarVistaPrevia(codigo, id)
    }
  }

  const usarPlantillaDesdeCatalogo = (id: string) => {
    setPlantilla(id)
    setVista('generar')
    if (codigo) {
      setCompleta(null)
      void cargarVistaPrevia(codigo, id)
    } else {
      avisar('info', 'Plantilla seleccionada. Ahora elige un informe para generarlo.')
    }
  }

  const descargar = async () => {
    if (!codigo) return
    setDescargando(true)
    try {
      const nombre = await descargarDocx(codigo, plantilla)
      avisar('exito', `Documento «${nombre}» descargado correctamente.`)
    } catch (e) {
      avisar('error', mensaje(e))
    } finally {
      setDescargando(false)
    }
  }

  const guardarNuevo = async (datos: NuevoInformeForm) => {
    setGuardando(true)
    try {
      const creado = await api.crearInforme(datos)
      avisar('exito', `Informe ${creado.codigo} creado correctamente.`)
      await cargarInformes()
      setVista('generar')
      await elegirInforme(creado, datos.plantilla_sugerida)
    } catch (e) {
      avisar('error', mensaje(e))
    } finally {
      setGuardando(false)
    }
  }

  return (
    <div className="app">
      <BarraLateral vista={vista} alCambiar={setVista} estado={estado} sinConexion={sinConexion} />

      <main className="contenido">
        {vista === 'generar' && (
          <>
            <div className="encabezado-vista">
              <div>
                <h1>Generar informe</h1>
                <p>Elige un informe y una plantilla; revisa la vista previa y descarga el documento Word.</p>
              </div>
            </div>
            <div className="rejilla-generar">
              <div className="columna-izq">
                <SelectorInforme
                  informes={informes}
                  categorias={categorias}
                  seleccionado={codigo}
                  cargando={cargandoLista}
                  alSeleccionar={(i) => void elegirInforme(i)}
                />
                <SelectorPlantilla catalogo={catalogo} seleccionada={plantilla} alSeleccionar={elegirPlantilla} />
              </div>
              <div className="columna-der">
                <VistaPrevia
                  base={base}
                  completa={completa}
                  generandoIA={generandoIA}
                  descargando={descargando}
                  alDescargar={() => void descargar()}
                  alRegenerar={() => void cargarVistaPrevia(codigo, plantilla, true)}
                />
              </div>
            </div>
          </>
        )}

        {vista === 'plantillas' && <CatalogoPlantillas catalogo={catalogo} alUsar={usarPlantillaDesdeCatalogo} />}
        {vista === 'nuevo' && <FormularioNuevoInforme catalogo={catalogo} guardando={guardando} alGuardar={(d) => void guardarNuevo(d)} />}
        {vista === 'sistema' && <EstadoSistema estado={estado} sinConexion={sinConexion} />}
      </main>

      <Avisos avisos={avisos} alCerrar={(id) => setAvisos((prev) => prev.filter((a) => a.id !== id))} />
    </div>
  )
}
