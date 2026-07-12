import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { HistorialSolicitud, Solicitud } from '../../../models/solicitud';
import { Usuario } from '../../../models/usuario';
import { SesionService } from '../../../services/sesion.service';
import { SolicitudService } from '../../../services/solicitud.service';
import { UsuarioService } from '../../../services/usuario.service';

@Component({
  selector: 'app-detalle',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './detalle.html'
})
export class DetalleComponent implements OnInit {

  private solicitudService = inject(SolicitudService);
  private usuarioService = inject(UsuarioService);
  sesion = inject(SesionService);
  private route = inject(ActivatedRoute);

  id = '';
  solicitud: Solicitud | null = null;
  historial: HistorialSolicitud[] = [];
  solicitante: Usuario | null = null;
  usuarios: Usuario[] = [];

  cargando = true;
  error = '';
  procesando = false;

  comentarioJefe = '';
  comentarioRRHH = '';

  ngOnInit(): void {
    this.id = this.route.snapshot.paramMap.get('id') || '';
    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios) => this.usuarios = usuarios
    });
    this.cargar();
  }

  cargar(): void {
    this.cargando = true;
    this.error = '';

    this.solicitudService.obtenerSolicitud(this.id).subscribe({
      next: (solicitud) => {
        this.solicitud = solicitud;
        this.cargando = false;

        this.usuarioService.obtenerUsuario(solicitud.id_usuario).subscribe({
          next: (usuario) => this.solicitante = usuario,
          error: (err) => console.error(err)
        });
      },
      error: (err) => {
        this.error = 'No se pudo cargar la solicitud.';
        this.cargando = false;
        console.error(err);
      }
    });

    this.solicitudService.obtenerHistorial(this.id).subscribe({
      next: (historial) => {
        this.historial = [...historial].sort(
          (a, b) => a.fecha_creacion.localeCompare(b.fecha_creacion)
        );
      },
      error: (err) => console.error(err)
    });
  }

  nombreUsuario(id: string): string {
    const usuario = this.usuarios.find(u => u.id_usuario === id);
    return usuario ? usuario.nombre : id;
  }

  claseEstado(estado: string): string {
    switch (estado) {
      case 'confirmada_rrhh': return 'bg-success';
      case 'rechazada_jefe':
      case 'rechazada_rrhh': return 'bg-danger';
      case 'pendiente_jefe':
      case 'pendiente_rrhh': return 'bg-warning text-dark';
      case 'aprobada_jefe': return 'bg-info text-dark';
      default: return 'bg-secondary';
    }
  }

  puedeDecidirJefe(): boolean {
    return !!this.solicitud
      && this.solicitud.estado === 'pendiente_jefe'
      && this.sesion.esJefe();
  }

  puedeDecidirRRHH(): boolean {
    return !!this.solicitud
      && this.solicitud.estado === 'pendiente_rrhh'
      && this.sesion.esRRHH();
  }

  decidirJefe(accion: 'Aprobar' | 'Rechazar'): void {
    const actor = this.sesion.obtenerUsuarioActual();
    if (!actor || !this.solicitud) {
      return;
    }
    this.procesando = true;
    this.error = '';
    this.solicitudService.decidirJefe(this.solicitud.id_solicitud, {
      accion,
      comentario: this.comentarioJefe || null,
      id_actor: actor.id_usuario
    }).subscribe({
      next: () => {
        this.procesando = false;
        this.comentarioJefe = '';
        this.cargar();
      },
      error: (err) => {
        this.procesando = false;
        this.error = err?.error?.detail || 'No se pudo procesar la decisión.';
      }
    });
  }

  decidirRRHH(accion: 'Confirmar' | 'Rechazar'): void {
    const actor = this.sesion.obtenerUsuarioActual();
    if (!actor || !this.solicitud) {
      return;
    }
    this.procesando = true;
    this.error = '';
    this.solicitudService.decidirRRHH(this.solicitud.id_solicitud, {
      accion,
      comentario: this.comentarioRRHH || null,
      id_actor: actor.id_usuario
    }).subscribe({
      next: () => {
        this.procesando = false;
        this.comentarioRRHH = '';
        this.cargar();
      },
      error: (err) => {
        this.procesando = false;
        this.error = err?.error?.detail || 'No se pudo procesar la decisión.';
      }
    });
  }
}