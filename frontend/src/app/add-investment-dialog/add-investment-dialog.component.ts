import { Component, Inject, OnInit } from '@angular/core';
import { MatDialogRef, MAT_DIALOG_DATA } from '@angular/material/dialog';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { StockDataService } from '../services/stock-data.service';
import { Observable, of } from 'rxjs';
import { startWith, switchMap, debounceTime, distinctUntilChanged, catchError } from 'rxjs/operators';

export interface InvestmentData {
  symbol: any;
  transactionDate: Date;
  quantity: number;
  price: number;
  commission: number;
  total: number;
}

@Component({
  selector: 'app-add-investment-dialog',
  templateUrl: './add-investment-dialog.component.html',
  styleUrls: ['./add-investment-dialog.component.css']
})
export class AddInvestmentDialogComponent implements OnInit {
  investmentForm: FormGroup;
  filteredSymbols: Observable<any[]>;

  constructor(
    public dialogRef: MatDialogRef<AddInvestmentDialogComponent>,
    @Inject(MAT_DIALOG_DATA) public data: InvestmentData,
    private fb: FormBuilder,
    private stockDataService: StockDataService) {}

  ngOnInit(): void {
    this.investmentForm = this.fb.group({
      symbol: ['', Validators.required],
      transactionDate: [null, Validators.required],
      quantity: [null, [Validators.required, Validators.min(0)]],
      price: [null, [Validators.required, Validators.min(0)]],
      commission: [null, [Validators.min(0)]],
      total: [{value: null, disabled: true}]
    });

    this.filteredSymbols = this.investmentForm.get('symbol').valueChanges.pipe(
      startWith(''),
      debounceTime(300),
      distinctUntilChanged(),
      switchMap(value => {
        const searchTerm = typeof value === 'string' ? value : value?.symbol;
        if (searchTerm && searchTerm.length > 0) {
          return this._filter(searchTerm);
        } else {
          return of([]);
        }
      })
    );

    this.investmentForm.valueChanges.subscribe(() => {
      this.calculateTotal();
    });
  }

  private _filter(value: string): Observable<any[]> {
    const filterValue = value.toLowerCase();
    return this.stockDataService.searchSymbols(filterValue).pipe(
      catchError(() => {
        return of([]); // Return an empty array on error
      })
    );
  }

  displayFn(stock: any): string {
    return stock && stock.symbol ? stock.symbol : '';
  }

  calculateTotal() {
    const quantity = this.investmentForm.get('quantity').value;
    const price = this.investmentForm.get('price').value;
    const commission = this.investmentForm.get('commission').value || 0;
    if (quantity && price) {
      const total = quantity * price + commission;
      this.investmentForm.get('total').setValue(total.toFixed(2), { emitEvent: false });
    }
  }

  onSubmit(): void {
    if (this.investmentForm.valid) {
      const investmentData = { ...this.investmentForm.value };
      // Ensure the symbol is a string, not an object from the autocomplete
      if (investmentData.symbol && typeof investmentData.symbol === 'object') {
        investmentData.symbol = investmentData.symbol.symbol;
      }
      this.dialogRef.close(investmentData);
    }
  }

  onNoClick(): void {
    this.dialogRef.close();
  }
}
