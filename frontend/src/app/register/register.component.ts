import { Component } from '@angular/core';
import { AuthService } from '../services/auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-register',
  templateUrl: './register.component.html',
  styleUrls: ['./register.component.css']
})
export class RegisterComponent {
  user = {
    firstName: '',
    lastName: '',
    dob_day: '',
    dob_month: '',
    dob_year: '',
    email: '',
    language: 'english',
    username: '',
    password: '',
    re_password: ''
  };
  errorMessage: string | null = null;

  months = [
    { value: '01', viewValue: 'January' },
    { value: '02', viewValue: 'February' },
    { value: '03', viewValue: 'March' },
    { value: '04', viewValue: 'April' },
    { value: '05', viewValue: 'May' },
    { value: '06', viewValue: 'June' },
    { value: '07', viewValue: 'July' },
    { value: '08', viewValue: 'August' },
    { value: '09', viewValue: 'September' },
    { value: '10', viewValue: 'October' },
    { value: '11', viewValue: 'November' },
    { value: '12', viewValue: 'December' }
  ];

  constructor(private authService: AuthService, private router: Router) { }

  register(): void {
    // Combine first and last name for the backend
    const userToRegister = {
      name: `${this.user.firstName} ${this.user.lastName}`,
      email: this.user.email,
      password: this.user.password
    };

    this.authService.register(userToRegister).subscribe({
      next: (response) => {
        console.log('Registration successful', response);
        this.router.navigate(['/login']);
      },
      error: (err) => {
        console.error('Registration failed', err);
        this.errorMessage = err.error.detail || 'Registration failed. Please try again.';
      }
    });
  }
}
