import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';

import { FestivoService } from '../../../services/festivo.service';
import { SesionService } from '../../../services/sesion.service';

@Component({
  selector: 'app-crear',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './crear.html',
})
export class Crear {

  private festivoService = inject(FestivoService);
  private sesion = inject(SesionService);
  private router = inject(Router);

  fecha = '';
  descripcion = '';
  guardando = false;
  error = '';

  guardar(): void {
    this.guardando = true;
    this.error = '';

    this.festivoService.crearFestivo({
      fecha: this.fecha,
      descripcion: this.descripcion,
      id_usuario_crea: this.sesion.obtenerUsuarioActual()?.id_usuario
    }).subscribe({
      next: () => {
        this.router.navigateByUrl('/festivos');
      },
      error: (err) => {
        this.error = JSON.stringify(err);
        this.guardando = false;
      }
    });
  }
}