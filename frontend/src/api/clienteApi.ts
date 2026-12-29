import type {
  CatalogoPlantillasResp, DatosBase, Encabezado, EstadoSistema,
  ListadoInformes, NuevoInformeForm, VistaPreviaDatos,
} from '../tipos/tipos'

export const API_BASE: string = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

function textoDeError(detalle: unknown): string {
  if (typeof detalle === 'string') return detalle
  if (Array.isArray(detalle)) {
    return detalle
      .map((d) => (typeof d === 'object' && d && 'msg' in d ? String((d as { msg: unknown }).msg) : String(d)))
      .join(' · ')
  }
  return 'Ocurrió un error inesperado.'
}

async function pedir<T>(ruta: string, opciones?: RequestInit): Promise<T> {
  let resp: Response
  try {
    resp = await fetch(`${API_BASE}${ruta}`, opciones)
  } catch (e) {
    if (e instanceof DOMException && e.name === 'AbortError') throw e
    throw new Error('No se pudo conectar con el servidor. Verifica que el backend esté en ejecución.')
  }
  const cuerpo = await resp.json().catch(() => ({}))
  if (!resp.ok) throw new Error(textoDeError((cuerpo as { detail?: unknown }).detail))
  return cuerpo as T
}

const enc = encodeURIComponent

export const api = {
  informes: (q = '', categoria = '') =>
    pedir<ListadoInformes>(`/api/informes?q=${enc(q)}&categoria=${enc(categoria)}`),
  datos: (codigo: string, senal?: AbortSignal) =>
    pedir<DatosBase>(`/api/informes/${enc(codigo)}/datos`, { signal: senal }),
  vistaPrevia: (codigo: string, plantilla: string, forzar = false, senal?: AbortSignal) =>
    pedir<VistaPreviaDatos>(
      `/api/informes/${enc(codigo)}/vista-previa?plantilla=${enc(plantilla)}&forzar=${forzar}`,
      { signal: senal },
    ),
  plantillas: () => pedir<CatalogoPlantillasResp>('/api/plantillas'),
  estado: () => pedir<EstadoSistema>('/api/sistema/estado'),
  crearInforme: (datos: NuevoInformeForm) =>
    pedir<Encabezado>('/api/informes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos),
    }),
}

/** Descarga el .docx y dispara la descarga en el navegador. Devuelve el nombre del archivo. */
export async function descargarDocx(codigo: string, plantilla: string): Promise<string> {
  const resp = await fetch(`${API_BASE}/api/informes/${enc(codigo)}/generar?plantilla=${enc(plantilla)}`).catch(() => {
    throw new Error('No se pudo conectar con el servidor.')
  })
  if (!resp.ok) {
    const cuerpo = await resp.json().catch(() => ({}))
    throw new Error(textoDeError((cuerpo as { detail?: unknown }).detail) || 'Error al generar el archivo Word.')
  }
  const nombre = `${codigo}_${plantilla}.docx`
  const url = URL.createObjectURL(await resp.blob())
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = nombre
  document.body.appendChild(enlace)
  enlace.click()
  enlace.remove()
  URL.revokeObjectURL(url)
  return nombre
}
