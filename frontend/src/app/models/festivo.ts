export interface Festivo {
  id_festivo: string;
  fecha: string;
  descripcion: string;
  id_usuario_crea: string;
  fecha_creacion: string;
  usuario_crea?: {
    id_usuario: string;
    nombre: string;
  };
}