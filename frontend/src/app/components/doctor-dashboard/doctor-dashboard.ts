import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { MedicalService } from '../../services/medical.service';
import { PatientWithRecords } from '../../models/medical.model';

@Component({
  selector: 'app-doctor-dashboard',
  templateUrl: './doctor-dashboard.html',
  styleUrls: ['./doctor-dashboard.css']
})
export class DoctorDashboardComponent implements OnInit {
  patients: PatientWithRecords[] = [];
  selectedRecord: any = null;
  diagnosisForm: FormGroup;
  isLoading = false;

  constructor(
    private medicalService: MedicalService,
    private fb: FormBuilder
  ) {
    this.diagnosisForm = this.fb.group({
      diagnosis: ['', [Validators.required]],
      notes: [''],
      severity: ['moderate', [Validators.required]]
    });
  }

  ngOnInit(): void {
    this.loadPatients();
  }

  loadPatients(): void {
    this.medicalService.getDoctorPatients().subscribe({
      next: (response) => {
        this.patients = response.patients;
      },
      error: (error) => {
        console.error('Error loading patients:', error);
      }
    });
  }

  selectRecord(record: any): void {
    this.selectedRecord = record;
    this.diagnosisForm.patchValue({
      diagnosis: record.diagnosis || '',
      notes: record.notes || '',
      severity: record.severity || 'moderate'
    });
  }

  onSubmitDiagnosis(): void {
    if (this.diagnosisForm.valid && this.selectedRecord) {
      this.isLoading = true;
      
      this.medicalService.updateDiagnosis(this.selectedRecord.id, this.diagnosisForm.value).subscribe({
        next: () => {
          this.isLoading = false;
          this.selectedRecord = null;
          this.diagnosisForm.reset({ severity: 'moderate' });
          this.loadPatients();
        },
        error: (error) => {
          this.isLoading = false;
          console.error('Error updating diagnosis:', error);
        }
      });
    }
  }

  getFileIcon(fileType: string): string {
    if (fileType.includes('image')) return 'fas fa-image';
    if (fileType === 'pdf') return 'fas fa-file-pdf';
    if (fileType.includes('word') || fileType === 'docx' || fileType === 'doc') return 'fas fa-file-word';
    if (fileType === 'txt') return 'fas fa-file-alt';
    return 'fas fa-file';
  }
}