import { Routes } from '@angular/router';

import { LayoutComponent } from './layouts/layout/layout';
import { rolGuard } from './services/rol.guard';
import { sesionGuard } from './services/sesion.guard';

import { LoginComponent } from './pages/login/login';

import { DashboardComponent } from './pages/dashboard/dashboard';

import { Crear as UsuarioCrearComponent } from './pages/usuarios/crear/crear';
import { Editar as UsuarioEditarComponent } from './pages/usuarios/editar/editar';
import { ListarComponent as UsuarioListarComponent } from './pages/usuarios/listar/listar';

import { Crear as SolicitudCrearComponent } from './pages/solicitudes/crear/crear';
import { DetalleComponent } from './pages/solicitudes/detalle/detalle';
import { Listar as SolicitudListarComponent } from './pages/solicitudes/listar/listar';

import { Crear as FestivoCrearComponent } from './pages/festivos/crear/crear';
import { Listar as FestivoListarComponent } from './pages/festivos/listar/listar';

export const routes: Routes = [

  {
    path: 'login',
    component: LoginComponent
  },

  {
    path: '',
    component: LayoutComponent,
    canActivate: [sesionGuard],

    children: [

      {
        path: '',
        component: DashboardComponent,
        canActivate: [rolGuard(['RRHH', 'Jefe'])]
      },

      {
        path: 'usuarios',
        component: UsuarioListarComponent,
        canActivate: [rolGuard(['RRHH'])]
      },

      {
        path: 'usuarios/crear',
        component: UsuarioCrearComponent,
        canActivate: [rolGuard(['RRHH'])]
      },

      {
        path: 'usuarios/editar/:id',
        component: UsuarioEditarComponent,
        canActivate: [rolGuard(['RRHH'])]
      },

      {
        path: 'solicitudes',
        component: SolicitudListarComponent
      },

      {
        path: 'solicitudes/crear',
        component: SolicitudCrearComponent
      },

      {
        path: 'solicitudes/:id',
        component: DetalleComponent
      },

      {
        path: 'festivos',
        component: FestivoListarComponent,
        canActivate: [rolGuard(['RRHH'])]
      },

      {
        path: 'festivos/crear',
        component: FestivoCrearComponent,
        canActivate: [rolGuard(['RRHH'])]
      }

    ]

  }

];