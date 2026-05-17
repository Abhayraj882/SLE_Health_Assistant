// import { NgModule } from '@angular/core';
// import { BrowserModule } from '@angular/platform-browser';
// import { HttpClientModule, HTTP_INTERCEPTORS } from '@angular/common/http';
// import { ReactiveFormsModule } from '@angular/forms';
// import { JwtModule } from '@auth0/angular-jwt';

// import { AppRoutingModule } from './app-routing.module';
// import { AppComponent } from './app';
// import { LandingComponent } from './components/landing/landing';
// import { LoginComponent } from './components/login/login';
// import { RegisterComponent } from './components/register/register';
// import { PatientDashboardComponent } from './components/patient-dashboard/patient-dashboard';
// import { DoctorDashboardComponent } from './components/doctor-dashboard/doctor-dashboard';

// import { AuthGuard, PatientGuard, DoctorGuard } from './guards/auth.guard';

// export function tokenGetter() {
//   return localStorage.getItem('token');
// }

// @NgModule({
//   declarations: [
//     AppComponent,
//     LandingComponent,
//     LoginComponent,
//     RegisterComponent,
//     PatientDashboardComponent,
//     DoctorDashboardComponent
//   ],
//   imports: [
//     BrowserModule,
//     AppRoutingModule,
//     HttpClientModule,
//     ReactiveFormsModule,
//     JwtModule.forRoot({
//       config: {
//         tokenGetter: tokenGetter,
//         allowedDomains: ['localhost:5000'],
//         disallowedRoutes: ['localhost:5000/api/auth/']
//       }
//     })
//   ],
//   providers: [
//     AuthGuard,
//     PatientGuard,
//     DoctorGuard
//   ],
//   bootstrap: [AppComponent]
// })
// export class AppModule { }