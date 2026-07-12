import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API } from '../core/api';
import { CrearSolicitudPayload, HistorialSolicitud, Solicitud } from '../models/solicitud';

@Injectable({
  providedIn: 'root'
})
export class SolicitudService {
  private http = inject(HttpClient);

  /**
   * Arma la URL final evitando slashes duplicados,
   * sin importar si API.solicitudes termina o no en '/'.
   */
  private url(...partes: string[]): string {
    const base = `${API.URL}${API.solicitudes}`;
    return [base, ...partes].join('/').replace(/([^:]\/)\/+/g, '$1');
  }

  crear(payload: CrearSolicitudPayload): Observable<Solicitud> {
    return this.http.post<Solicitud>(this.url(), payload);
  }

  obtenerSolicitudes(): Observable<Solicitud[]> {
    return this.http.get<Solicitud[]>(this.url());
  }

  obtenerSolicitud(id: string): Observable<Solicitud> {
    return this.http.get<Solicitud>(this.url(id));
  }

  obtenerHistorial(id: string): Observable<HistorialSolicitud[]> {
    return this.http.get<HistorialSolicitud[]>(this.url(id, 'historial'));
  }

  listarPorUsuario(idUsuario: string): Observable<Solicitud[]> {
    return this.http.get<Solicitud[]>(this.url('usuario', idUsuario));
  }

  listarPendientesJefe(idJefe: string): Observable<Solicitud[]> {
    return this.http.get<Solicitud[]>(this.url('jefe', idJefe, 'pendientes'));
  }

  listarPendientesRRHH(): Observable<Solicitud[]> {
    return this.http.get<Solicitud[]>(this.url('rrhh', 'pendientes'));
  }

  decidirJefe(
    id: string,
    payload: { accion: 'Aprobar' | 'Rechazar'; comentario: string | null; id_actor: string }
  ): Observable<Solicitud> {
    return this.http.patch<Solicitud>(this.url(id, 'decision-jefe'), payload);
  }

  decidirRRHH(
    id: string,
    payload: { accion: 'Confirmar' | 'Rechazar'; comentario: string | null; id_actor: string }
  ): Observable<Solicitud> {
    return this.http.patch<Solicitud>(this.url(id, 'decision-rrhh'), payload);
  }
}