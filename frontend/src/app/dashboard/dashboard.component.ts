import { Component, OnInit } from '@angular/core';
import { MatDialog } from '@angular/material/dialog';
import { AddInvestmentDialogComponent } from '../add-investment-dialog/add-investment-dialog.component';
import { PortfolioService } from '../services/portfolio.service';
import { AdvisorService } from '../services/advisor.service';
import { AuthService } from '../services/auth.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent implements OnInit {
  portfolio: any;
  advisors: any[] = [];
  user: any;

  constructor(
    private portfolioService: PortfolioService,
    private advisorService: AdvisorService,
    public dialog: MatDialog,
    private authService: AuthService
  ) { }

  ngOnInit(): void {
    this.authService.user$.subscribe(user => {
      this.user = user;
      if (this.user) {
        this.portfolioService.getPortfolio(this.user.id).subscribe(data => {
          this.portfolio = data;
        });
      }
    });

    this.advisorService.getAdvisors().subscribe(data => {
      this.advisors = data;
    });
  }

  openAddInvestmentDialog(): void {
    // Manually blur the active element to prevent focus restoration issues
    (document.activeElement as HTMLElement).blur();

    const dialogRef = this.dialog.open(AddInvestmentDialogComponent, {
      width: '400px',
      data: { symbol: '', transactionDate: null, quantity: null, price: null, commission: null, total: null },
      restoreFocus: false
    });

    dialogRef.afterClosed().subscribe(result => {
      if (result) {
        const investmentData = {
          ...result,
          transaction_date: result.transactionDate
        };
        delete investmentData.transactionDate;

        this.portfolioService.addInvestment(this.user.id, investmentData).subscribe(newAsset => {
          // Refresh portfolio
          this.portfolioService.getPortfolio(this.user.id).subscribe(data => {
            this.portfolio = data;
          });
        });
      }
    });
  }
}
