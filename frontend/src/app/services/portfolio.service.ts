import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class PortfolioService {
  private apiUrl = 'http://localhost:8002/portfolio';

  constructor(private http: HttpClient) { }

  getPortfolio(userId: number): Observable<any> {
    return this.http.get(`${this.apiUrl}/${userId}`);
  }

  addInvestment(userId: number, investment: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/${userId}/assets`, investment);
  }
}
