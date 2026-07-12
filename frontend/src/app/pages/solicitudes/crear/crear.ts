import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { SesionService } from '../../../services/sesion.service'; // ajusta la ruta real
import { SolicitudService } from '../../../services/solicitud.service'; // ajusta la ruta real

@Component({
  selector: 'app-crear-solicitud',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './crear.html',
  styleUrl: './crear.css'
})
export class Crear {

  private fb = inject(FormBuilder);
  private router = inject(Router);
  private solicitudService = inject(SolicitudService);
  private sesion = inject(SesionService);

  error = '';
  cargando = false;
  diasHabiles = 0;

  formulario = this.fb.group({
    tipo: ['', Validators.required],
    fecha_inicio: ['', Validators.required],
    fecha_fin: ['', Validators.required],
    motivo: ['']
  });

  constructor() {
    this.formulario.valueChanges.subscribe(v => {
      if (v.fecha_inicio && v.fecha_fin) {
        this.diasHabiles = this.calcularDiasHabiles(v.fecha_inicio, v.fecha_fin);
      }
    });
  }

  calcularDiasHabiles(inicioStr: string, finStr: string): number {
    const inicio = new Date(inicioStr);
    const fin = new Date(finStr);
    if (fin < inicio) return 0;

    let dias = 0;
    const actual = new Date(inicio);

    while (actual <= fin) {
      const diaSemana = actual.getDay();
      if (diaSemana !== 0 && diaSemana !== 6) {
        dias++;
      }
      actual.setDate(actual.getDate() + 1);
    }

    return dias;
  }

  guardar(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }

    const idUsuario = this.sesion.obtenerUsuarioActual()?.id_usuario;

    if (!idUsuario) {
      this.error = 'No hay una sesión activa. Por favor inicia sesión nuevamente.';
      return;
    }

    this.error = '';
    this.cargando = true;

    const valores = this.formulario.value;

    this.solicitudService.crear({
      id_usuario: idUsuario,
      fecha_inicio: valores.fecha_inicio!,
      fecha_fin: valores.fecha_fin!,
      tipo: valores.tipo!,
      motivo: valores.motivo ?? ''
    }).subscribe({
      next: () => {
        this.cargando = false;
        this.router.navigate(['/solicitudes']);
      },
      error: (err) => {
        this.cargando = false;
        this.error = err?.error?.detail?.[0]?.msg
          ?? err?.error?.detail
          ?? 'Ocurrió un error al guardar la solicitud';
      }
    });
  }

  cancelar(): void {
    this.router.navigate(['/solicitudes']);
  }
}