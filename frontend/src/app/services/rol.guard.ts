import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';

import { SesionService } from './sesion.service';

export function rolGuard(rolesPermitidos: string[]): CanActivateFn {
    return () => {
        const sesion = inject(SesionService);
        const router = inject(Router);

        const usuario = sesion.obtenerUsuarioActual();

        if (usuario && rolesPermitidos.includes(usuario.rol)) {
            return true;
        }

        router.navigate(['/solicitudes']);
        return false;
    };
}