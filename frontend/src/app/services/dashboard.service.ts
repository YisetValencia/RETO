import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { forkJoin } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class DashboardService {

  private http = inject(HttpClient);

  private api = 'http://127.0.0.1:8000';

  cargarDashboard() {
    return forkJoin({
      usuarios: this.http.get<any[]>(`${this.api}/usuarios`),
      solicitudes: this.http.get<any[]>(`${this.api}/solicitudes`),
      festivos: this.http.get<any[]>(`${this.api}/festivos`)
    });
  }

}