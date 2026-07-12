export interface Solicitud {
  id_solicitud: string;
  id_usuario: string;
  fecha_inicio: string;
  fecha_fin: string;
  dias_habiles: number;
  tipo: 'Vacaciones' | 'Personal' | 'Otro';
  motivo?: string | null;
  estado:
  | 'pendiente_jefe'
  | 'aprobada_jefe'
  | 'rechazada_jefe'
  | 'pendiente_rrhh'
  | 'confirmada_rrhh'
  | 'rechazada_rrhh';
  comentario_jefe?: string | null;
  comentario_rrhh?: string | null;
  id_usuario_crea: string;
  id_usuario_edita?: string | null;
  fecha_creacion: string;
  fecha_edicion?: string | null;
}
export interface CrearSolicitudPayload {
  id_usuario: string;
  fecha_inicio: string;
  fecha_fin: string;
  tipo: string;
  motivo?: string | null;
}
export interface HistorialSolicitud {
  id_historial: string;
  id_solicitud: string;
  estado_anterior?: string | null;
  estado_nuevo: string;
  id_actor: string;
  comentario?: string | null;
  fecha_creacion: string;
}