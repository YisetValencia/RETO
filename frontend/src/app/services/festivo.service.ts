import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

import { Observable } from 'rxjs';

import { API } from '../core/api';
import { Festivo } from '../models/festivo';

@Injectable({
    providedIn: 'root'
})
export class FestivoService {

    private http = inject(HttpClient);

    obtenerFestivos(): Observable<Festivo[]> {
        return this.http.get<Festivo[]>(`${API.URL}${API.festivos}`);
    }
    crearFestivo(festivo: Partial<Festivo>): Observable<Festivo> {
        return this.http.post<Festivo>(`${API.URL}${API.festivos}`, festivo);
    }

}