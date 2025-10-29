import { Component, Input, OnInit } from '@angular/core';

@Component({
  selector: 'app-investment-list',
  templateUrl: './investment-list.component.html',
  styleUrls: ['./investment-list.component.css']
})
export class InvestmentListComponent implements OnInit {
  @Input() portfolio: any;
  investments: any[] = [];
  displayedColumns: string[] = ['symbol', 'marketValue', 'gain', 'costBasis', 'fiftyTwoWeek', 'actions'];
  quotesUpdatedDate: Date = new Date();

  constructor() { }

  ngOnInit(): void {
    if (this.portfolio && this.portfolio.assets) {
      this.investments = this.portfolio.assets;
    }
  }

  calculateTotalMarketValue(): number {
    if (!this.investments) {
      return 0;
    }
    return this.investments.reduce((acc, investment) => acc + (investment.marketValue || 0), 0);
  }

  calculateTodaysGain(): number {
    if (!this.investments) {
      return 0;
    }
    return this.investments.reduce((acc, investment) => acc + (investment.gain || 0), 0);
  }

  calculateTotalGainPercent(): number {
    if (!this.investments) {
      return 0;
    }
    const totalMarketValue = this.calculateTotalMarketValue();
    const totalCostBasis = this.investments.reduce((acc, investment) => acc + (investment.costBasis || 0), 0);
    if (totalCostBasis === 0) {
      return 0;
    }
    return ((totalMarketValue - totalCostBasis) / totalCostBasis) * 100;
  }
}
