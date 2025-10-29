import { Component, NgZone } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.css']
})
export class LoginComponent {
  credentials = { email: '', password: '' };
  errorMessage: string | null = null;

  constructor(private authService: AuthService, private router: Router, private ngZone: NgZone) { }

  login() {
    this.authService.login(this.credentials).subscribe({
      next: () => {
        this.ngZone.run(() => this.router.navigateByUrl('/dashboard'));
      },
      error: (error) => {
        console.error('Login failed', error);
        this.errorMessage = error.error.detail || 'Login failed. Please check your credentials.';
      }
    });
  }
}
