import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';

import { Usuario } from '../../../models/usuario';
import { UsuarioService } from '../../../services/usuario.service';

@Component({
  selector: 'app-crear',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './crear.html',
  styleUrl: './crear.css'
})
export class Crear implements OnInit {

  private fb = inject(FormBuilder);
  private usuarioService = inject(UsuarioService);
  private router = inject(Router);

  jefes: Usuario[] = [];

  formulario = this.fb.group({
    nombre: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    rol: ['Empleado', Validators.required],
    id_jefe: [''],
    fecha_ingreso: ['', Validators.required],
    activo: [true]
  });

  ngOnInit(): void {
    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios) => {
        this.jefes = usuarios.filter(u => u.rol === 'Jefe');
      },
      error: (err) => console.error(err)
    });
  }

  guardar() {
    if (this.formulario.invalid) {
      this.formulario.markAllAsTouched();
      return;
    }

    const valores = this.formulario.getRawValue();

    const usuario = {
      ...valores,
      id_jefe: valores.id_jefe || null
    };

    this.usuarioService.crearUsuario(usuario as any).subscribe({
      next: () => {
        alert('Usuario creado correctamente');
        this.router.navigate(['/usuarios']);
      },
      error: (error) => {
        console.error(error);
        alert('Error al crear usuario');
      }
    });
  }
}