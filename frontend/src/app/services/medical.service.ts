import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { PatientRecord, PatientWithRecords } from '../models/medical.model';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class MedicalService {
  private apiUrl = `${environment.apiUrl}/medical`;

  constructor(private http: HttpClient) { }

  createRecord(recordData: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/records`, recordData);
  }

  uploadFile(recordId: number, file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post(`${this.apiUrl}/records/${recordId}/files`, formData);
  }

  getPatientRecords(): Observable<{ records: PatientRecord[] }> {
    return this.http.get<{ records: PatientRecord[] }>(`${this.apiUrl}/patient/records`);
  }

  getDoctorPatients(): Observable<{ patients: PatientWithRecords[] }> {
    return this.http.get<{ patients: PatientWithRecords[] }>(`${this.apiUrl}/doctor/patients`);
  }

  updateDiagnosis(recordId: number, diagnosisData: any): Observable<any> {
    return this.http.put(`${this.apiUrl}/records/${recordId}/diagnosis`, diagnosisData);
  }
}