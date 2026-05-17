import { Routes } from '@angular/router';
import { LandingComponent } from './components/landing/landing';
import { PatientDashboardComponent } from './components/patient-dashboard/patient-dashboard';
import { DoctorDashboardComponent } from './components/doctor-dashboard/doctor-dashboard';
import { AuthGuard, PatientGuard, DoctorGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: '', component: LandingComponent },
  { 
    path: 'patient/dashboard', 
    component: PatientDashboardComponent, 
    canActivate: [AuthGuard, PatientGuard] 
  },
  { 
    path: 'doctor/dashboard', 
    component: DoctorDashboardComponent, 
    canActivate: [AuthGuard, DoctorGuard] 
  },
  { path: '**', redirectTo: '' }
];