import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';

import { DashboardService } from '../../services/dashboard.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.css'
})
export class DashboardComponent implements OnInit {

  private dashboardService = inject(DashboardService);

  totalUsuarios = 0;
  totalSolicitudes = 0;
  totalFestivos = 0;
  pendientes = 0;

  solicitudes: any[] = [];

  ngOnInit(): void {

    this.dashboardService.cargarDashboard().subscribe({

      next: (data) => {

        this.totalUsuarios = data.usuarios.length;

        this.totalSolicitudes = data.solicitudes.length;

        this.totalFestivos = data.festivos.length;

        this.pendientes = data.solicitudes.filter(
          s => s.estado === 'pendiente_jefe'
        ).length;

        this.solicitudes = data.solicitudes;

      },

      error: (err) => console.error(err)

    });

  }

}