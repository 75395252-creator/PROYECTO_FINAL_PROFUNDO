export interface Encabezado {
  codigo: string
  titulo: string
  fecha: string
  fecha_iso: string
  area: string
  solicitante: string
  responsable: string
  categoria: string
  plantilla_sugerida: string
}

export interface PlantillaInfo {
  id: string
  nombre: string
  categoria: string
  descripcion: string
  icono: string
  usa_ia: boolean
  personalizada: boolean
  secciones: string[]
}

export interface DatosBase {
  encabezado: Encabezado
  cuerpo: string
}

export interface VistaPreviaDatos extends DatosBase {
  conclusiones: string
  recomendaciones: string
  plantilla: PlantillaInfo
  meta: { desde_cache: boolean; usa_ia: boolean; segundos_ia: number; segundos_total: number }
}

export interface ListadoInformes {
  informes: Encabezado[]
  areas: string[]
  categorias: string[]
}

export interface CatalogoPlantillasResp {
  categorias: string[]
  plantillas: PlantillaInfo[]
  total: number
}

export interface EstadoSistema {
  bd_ok: boolean
  modelo: string
  modelo_listo: boolean
  dispositivo: string
  plantillas: number
  cache_memoria: number
  cache_bd: number
  institucion: string
}

export interface NuevoInformeForm {
  titulo: string
  area: string
  solicitante: string
  responsable: string
  categoria: string
  plantilla_sugerida: string
  fecha: string
  cuerpo: string
}

export type Vista = 'generar' | 'plantillas' | 'nuevo' | 'sistema'
export type TipoAviso = 'error' | 'exito' | 'info'
export interface Aviso {
  id: number
  tipo: TipoAviso
  texto: string
}
