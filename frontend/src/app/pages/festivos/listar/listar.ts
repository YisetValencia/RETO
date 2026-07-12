import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { FestivoService } from '../../../services/festivo.service';
import { SesionService } from '../../../services/sesion.service';
import { UsuarioService } from '../../../services/usuario.service';

@Component({
  selector: 'app-listar',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './listar.html',
})
export class Listar implements OnInit {

  sesion = inject(SesionService);
  private festivoService = inject(FestivoService);
  private usuarioService = inject(UsuarioService);

  festivo: any[] = [];
  cargando = true;
  error = '';

  private nombresPorId = new Map<string, string>();

  ngOnInit(): void {
    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios) => {
        usuarios.forEach(u => this.nombresPorId.set(u.id_usuario, u.nombre));
      }
    });

    this.festivoService.obtenerFestivos().subscribe({
      next: (data) => {
        this.festivo = data;
        this.cargando = false;
      },
      error: (err) => {
        this.error = JSON.stringify(err);
        this.cargando = false;
      }
    });
  }

  nombreUsuario(id: string | null): string {
    if (!id) return '—';
    return this.nombresPorId.get(id) ?? id;
  }
}