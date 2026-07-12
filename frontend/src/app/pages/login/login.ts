import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { Router } from '@angular/router';

import { Usuario } from '../../models/usuario';
import { SesionService } from '../../services/sesion.service';
import { UsuarioService } from '../../services/usuario.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './login.html',
  styleUrl: './login.css'
})
export class LoginComponent implements OnInit {

  private usuarioService = inject(UsuarioService);
  private sesion = inject(SesionService);
  private router = inject(Router);

  usuarios: Usuario[] = [];
  cargando = true;
  error = '';

  ngOnInit(): void {
    console.log('Login iniciado');

    this.usuarioService.obtenerUsuarios().subscribe({
      next: (usuarios) => {
        this.usuarios = usuarios;
        this.cargando = false;

        console.log(this.usuarios);
        console.log(this.cargando);

        setTimeout(() => {
          console.log('Después del timeout');
          console.log(this.usuarios.length);
          console.log(this.cargando);
        }, 1000);
      },
      error: (err) => {
        console.error('ERROR', err);

        this.error = JSON.stringify(err);
        this.cargando = false;
      },
      complete: () => {
        console.log('COMPLETE');
      }
    });
  }

  entrarComo(usuario: Usuario): void {
    this.sesion.iniciarSesion(usuario);
    this.router.navigateByUrl('/');
  }

  claseRol(rol: string): string {
    switch (rol) {
      case 'RRHH': return 'bg-success';
      case 'Jefe': return 'bg-primary';
      default: return 'bg-secondary';
    }
  }
}