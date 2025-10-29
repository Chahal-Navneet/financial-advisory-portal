import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class AdvisorService {
  private apiUrl = 'http://localhost:8003/advisors';

  constructor(private http: HttpClient) { }

  getAdvisors(): Observable<any> {
    return this.http.get(this.apiUrl);
  }
}
