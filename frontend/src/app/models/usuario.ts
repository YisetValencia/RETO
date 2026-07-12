export interface Usuario {
  id_usuario: string;
  nombre: string;
  email: string;
  rol: 'Empleado' | 'Jefe' | 'RRHH';
  id_jefe?: string | null;
  fecha_ingreso: string;
  activo: boolean;
  fecha_creacion?: string;
}