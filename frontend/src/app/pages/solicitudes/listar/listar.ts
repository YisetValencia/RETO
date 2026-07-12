import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';

import { Solicitud } from '../../../models/solicitud';
import { Usuario } from '../../../models/usuario';
import { SesionService } from '../../../services/sesion.service';
import { SolicitudService } from '../../../services/solicitud.service';
import { UsuarioService } from '../../../services/usuario.service';

type Vista = 'mias' | 'por_aprobar';

@Component({
  selector: 'app-listar',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  templateUrl: './listar.html'
})
export class Listar implements OnInit {

  private solicitudService = inject(SolicitudService);
  private usuarioService = inject(UsuarioService);
  private router = inject(Router);
  public sesion = inject(SesionService);

  solicitudes: Solicitud[] = [];
  usuarios: Usuario[] = [];

  vista: Vista = 'mias';
  error = '';
  cargando = false;

  get puedeVerPorAprobar(): boolean {
    return this.sesion.esJefe() || this.sesion.esRRHH();
  }

  ngOnInit(): void {
    this.cargarUsuarios();
    this.cargar();
  }

  cargarUsuarios(): void {
    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios) => this.usuarios = usuarios,
      error: () => { } // no bloqueante, solo se usa para mostrar nombres
    });
  }

  cambiarVista(vista: Vista): void {
    this.vista = vista;
    this.cargar();
  }

  cargar(): void {
    const idUsuario = this.sesion.obtenerUsuarioActual()?.id_usuario;
    if (!idUsuario) {
      this.error = 'No hay una sesión activa.';
      return;
    }

    this.error = '';
    this.cargando = true;

    let peticion: typeof this.solicitudService.obtenerSolicitudes;

    if (this.vista === 'mias') {
      this.solicitudService.listarPorUsuario(idUsuario).subscribe({
        next: (data) => { this.solicitudes = data; this.cargando = false; },
        error: (err) => this.manejarError(err)
      });
      return;
    }

    // vista === 'por_aprobar'
    if (this.sesion.esRRHH()) {
      this.solicitudService.listarPendientesRRHH().subscribe({
        next: (data) => { this.solicitudes = data; this.cargando = false; },
        error: (err) => this.manejarError(err)
      });
    } else if (this.sesion.esJefe()) {
      this.solicitudService.listarPendientesJefe(idUsuario).subscribe({
        next: (data) => { this.solicitudes = data; this.cargando = false; },
        error: (err) => this.manejarError(err)
      });
    }
  }

  private manejarError(err: any): void {
    this.error = err?.error?.detail ?? 'Error al cargar las solicitudes';
    this.cargando = false;
  }

  nuevaSolicitud(): void {
    this.router.navigate(['/solicitudes/crear']);
  }

  nombreUsuario(id: string): string {
    const usuario = this.usuarios.find(u => u.id_usuario === id);
    return usuario ? usuario.nombre : id;
  }

  obtenerColorEstado(estado: string): string {
    switch (estado) {
      case 'pendiente_jefe': return 'bg-warning text-dark';
      case 'pendiente_rrhh': return 'bg-info';
      case 'confirmada_rrhh': return 'bg-success';
      case 'rechazada_jefe':
      case 'rechazada_rrhh': return 'bg-danger';
      default: return 'bg-secondary';
    }
  }

  obtenerTextoEstado(estado: string): string {
    switch (estado) {
      case 'pendiente_jefe': return 'Pendiente Jefe';
      case 'pendiente_rrhh': return 'Pendiente RRHH';
      case 'confirmada_rrhh': return 'Confirmada';
      case 'rechazada_jefe': return 'Rechazada por Jefe';
      case 'rechazada_rrhh': return 'Rechazada por RRHH';
      default: return estado;
    }
  }

  aprobarJefe(s: Solicitud, accion: 'Aprobar' | 'Rechazar'): void {
    const idActor = this.sesion.obtenerUsuarioActual()?.id_usuario;
    if (!idActor) return;

    const accionBackend = accion === 'Aprobar' ? 'Aprobar' : 'Rechazar';

    this.solicitudService.decidirJefe(s.id_solicitud, {
      accion: accionBackend, comentario: null, id_actor: idActor
    }).subscribe({
      next: () => this.cargar(),
      error: (err) => this.manejarError(err)
    });
  }

  decidirRRHH(s: Solicitud, accion: 'Confirmar' | 'Rechazar'): void {
    const idActor = this.sesion.obtenerUsuarioActual()?.id_usuario;
    if (!idActor) return;

    const accionBackend = accion === 'Confirmar' ? 'Confirmar' : 'Rechazar';

    this.solicitudService.decidirRRHH(s.id_solicitud, {
      accion: accionBackend, comentario: null, id_actor: idActor
    }).subscribe({
      next: () => this.cargar(),
      error: (err) => this.manejarError(err)
    });
  }
}