import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { Usuario } from '../../../models/usuario';
import { SesionService } from '../../../services/sesion.service';
import { UsuarioService } from '../../../services/usuario.service';

@Component({
  selector: 'app-listar',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './listar.html',
  styleUrl: './listar.css',
})
export class ListarComponent implements OnInit {
  private usuarioService = inject(UsuarioService);
  sesion = inject(SesionService);

  usuarios: Usuario[] = [];
  cargando = true;
  error = '';
  procesando: string | null = null;

  ngOnInit(): void {
    this.cargar();
  }

  cargar(): void {
    this.cargando = true;
    this.error = '';
    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios: Usuario[]) => {
        this.usuarios = usuarios;
        this.cargando = false;
      },
      error: (err: unknown) => {
        this.error = 'No se pudo cargar la lista de usuarios.';
        this.cargando = false;
        console.error(err);
      }
    });
  }

  desactivar(usuario: Usuario): void {
    if (!usuario.id_usuario) {
      return;
    }

    this.procesando = usuario.id_usuario;
    this.error = '';

     const actor = this.sesion.obtenerUsuarioActual()?.id_usuario ?? '';
    this.usuarioService.desactivarUsuario(usuario.id_usuario, actor).subscribe({
      next: () => {
        this.procesando = null;
        this.cargar();
      },
      error: (err: unknown) => {
        this.procesando = null;
        this.error = 'No se pudo desactivar el usuario.';
        console.error(err);
      }
    });
  }

  nombreJefe(idJefe?: string | null): string {
    if (!idJefe) {
      return '—';
    }
    const Jefe = this.usuarios.find((u) => u.id_usuario === idJefe);
    return Jefe ? Jefe.nombre : idJefe;
  }

  claseRol(rol: string): string {
    switch (rol) {
      case 'RRHH': return 'bg-success';
      case 'Jefe': return 'bg-primary';
      default: return 'bg-secondary';
    }
  }
}