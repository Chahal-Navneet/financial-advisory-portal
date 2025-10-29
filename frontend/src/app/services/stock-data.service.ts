import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { tap } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class StockDataService {
  private apiUrl = 'http://localhost:8002'; // portfolio-service

  constructor(private http: HttpClient) { }

  getStockPrice(symbol: string): Observable<any> {
    return this.http.get(`${this.apiUrl}/stocks/query/${symbol}`);
  }

  searchSymbols(keywords: string): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/stocks/search/${keywords}`);
  }
}
