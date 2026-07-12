import { Injectable } from '@angular/core';
import { Usuario } from '../models/usuario';

@Injectable({
  providedIn: 'root'
})
export class SesionService {
  private usuarioActual: Usuario | null = null;
  private token = '';

  iniciarSesion(usuario: Usuario): void {
    this.usuarioActual = usuario;
    this.token = `${usuario.id_usuario}-${usuario.rol}`;
  }

  cerrarSesion(): void {
    this.usuarioActual = null;
    this.token = '';
  }

  obtenerToken(): string {
    return this.token;
  }

  obtenerUsuarioActual(): Usuario | null {
    return this.usuarioActual;
  }

  esRRHH(): boolean {
    return this.usuarioActual?.rol === 'RRHH';
  }

  esJefe(): boolean {
    return this.usuarioActual?.rol === 'Jefe';
  }

  estaAutenticado(): boolean {
    return this.usuarioActual !== null;
  }
}
