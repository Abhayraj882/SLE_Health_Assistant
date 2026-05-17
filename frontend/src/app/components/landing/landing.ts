import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth.service';
import { LoginComponent } from '../login/login';
import { RegisterComponent } from '../register/register';

@Component({
  selector: 'app-landing',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, LoginComponent, RegisterComponent],
  templateUrl: './landing.html',
  styleUrls: ['./landing.css']
})
export class LandingComponent {
  showLoginModal = false;
  showRegisterModal = false;
  modalUserType: 'patient' | 'doctor' = 'patient';

  constructor(public authService: AuthService) {}

  openLoginModal(userType: 'patient' | 'doctor'): void {
    this.modalUserType = userType;
    this.showLoginModal = true;
  }

  openRegisterModal(userType: 'patient' | 'doctor'): void {
    this.modalUserType = userType;
    this.showRegisterModal = true;
  }

  closeModals(): void {
    this.showLoginModal = false;
    this.showRegisterModal = false;
  }

  logout(): void {
    this.authService.logout();
  }
}