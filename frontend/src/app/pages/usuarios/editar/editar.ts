import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';

import { Usuario } from '../../../models/usuario';
import { SesionService } from '../../../services/sesion.service';
import { UsuarioService } from '../../../services/usuario.service';

@Component({
  selector: 'app-editar',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './editar.html',
  styleUrl: './editar.css',
})
export class Editar implements OnInit {

  private fb = inject(FormBuilder);
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  private usuarioService = inject(UsuarioService);
  private sesion = inject(SesionService);

  idUsuario = '';
  jefes: Usuario[] = [];

  error = '';
  cargando = false;
  guardando = false;

  formulario = this.fb.group({
    nombre: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    rol: ['' as 'Empleado' | 'Jefe' | 'RRHH' | '', Validators.required],
    id_jefe: [''],
    fecha_ingreso: ['', Validators.required],
    activo: [true, Validators.required],
  });

  ngOnInit(): void {
    this.idUsuario = this.route.snapshot.paramMap.get('id') ?? '';

    if (!this.idUsuario) {
      this.error = 'No se especificó un usuario para editar';
      return;
    }

    this.cargarJefes();
    this.cargarUsuario();
  }

  cargarJefes(): void {
    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios) => {
        this.jefes = usuarios.filter(u => u.rol === 'Jefe' && u.id_usuario !== this.idUsuario);
      },
      error: () => { }
    });
  }

  cargarUsuario(): void {
    this.cargando = true;
    this.usuarioService.obtenerUsuario(this.idUsuario).subscribe({
      next: (usuario) => {
        this.formulario.patchValue({
          nombre: usuario.nombre,
          email: usuario.email,
          rol: usuario.rol,
          id_jefe: usuario.id_jefe ?? '',
          fecha_ingreso: usuario.fecha_ingreso,
          activo: usuario.activo,
        });
        this.cargando = false;
      },
      error: (err) => {
        this.error = err?.error?.detail ?? 'Error al cargar el usuario';
        this.cargando = false;
      }
    });
  }

  guardar(): void {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }

    const idActor = this.sesion.obtenerUsuarioActual()?.id_usuario;

    if (!idActor) {
      this.error = 'No hay una sesión activa. Por favor inicia sesión nuevamente.';
      return;
    }

    const valores = this.formulario.value;

    this.error = '';
    this.guardando = true;

    this.usuarioService.actualizarUsuario(this.idUsuario, {
      nombre: valores.nombre!,
      email: valores.email!,
      rol: valores.rol as 'Empleado' | 'Jefe' | 'RRHH',
      id_jefe: valores.id_jefe || null,
      fecha_ingreso: valores.fecha_ingreso!,
      activo: valores.activo!,
      id_actor: idActor,
    }).subscribe({
      next: () => {
        this.guardando = false;
        this.router.navigate(['/usuarios']);
      },
      error: (err) => {
        this.guardando = false;
        this.error = err?.error?.detail?.[0]?.msg ?? err?.error?.detail ?? 'Error al actualizar el usuario';
      }
    });
  }

  cancelar(): void {
    this.router.navigate(['/usuarios']);
  }
}