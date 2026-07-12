import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API } from '../core/api';
import { Usuario } from '../models/usuario';

@Injectable({
  providedIn: 'root'
})
export class UsuarioService {

  private http = inject(HttpClient);

  private url(...partes: string[]): string {
    const base = `${API.URL}${API.usuarios}`;
    return [base, ...partes].join('/').replace(/([^:]\/)\/+/g, '$1');
  }

  obtenerUsuarios(): Observable<Usuario[]> {
    return this.http.get<Usuario[]>(this.url());
  }

  obtenerUsuario(id: string): Observable<Usuario> {
    return this.http.get<Usuario>(this.url(id));
  }

  crearUsuario(usuario: Partial<Usuario>): Observable<Usuario> {
    return this.http.post<Usuario>(this.url(), usuario);
  }

  actualizarUsuario(id: string, usuario: Partial<Usuario> & { id_actor: string }): Observable<Usuario> {
    return this.http.put<Usuario>(this.url(id), usuario);
  }

  eliminarUsuario(id: string): Observable<void> {
    return this.http.delete<void>(this.url(id));
  }

  desactivarUsuario(id: string, actor: string): Observable<void> {
    return this.http.patch<void>(this.url(id, 'desactivar'), { actor });
  }
}