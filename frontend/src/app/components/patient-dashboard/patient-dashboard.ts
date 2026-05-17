import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { MedicalService } from '../../services/medical.service';
import { PatientRecord } from '../../models/medical.model';

@Component({
  selector: 'app-patient-dashboard',
  templateUrl: './patient-dashboard.html',
  styleUrls: ['./patient-dashboard.css']
})
export class PatientDashboardComponent implements OnInit {
  records: PatientRecord[] = [];
  recordForm: FormGroup;
  selectedFiles: File[] = [];
  isLoading = false;

  constructor(
    private medicalService: MedicalService,
    private fb: FormBuilder
  ) {
    this.recordForm = this.fb.group({
      symptoms: ['', [Validators.required]],
      severity: ['moderate', [Validators.required]]
    });
  }

  ngOnInit(): void {
    this.loadRecords();
  }

  loadRecords(): void {
    this.medicalService.getPatientRecords().subscribe({
      next: (response) => {
        this.records = response.records;
      },
      error: (error) => {
        console.error('Error loading records:', error);
      }
    });
  }

  onSubmit(): void {
    if (this.recordForm.valid) {
      this.isLoading = true;
      
      this.medicalService.createRecord(this.recordForm.value).subscribe({
        next: (response: any) => {
          const newRecord = response.record;
          
          // Upload files if any
          if (this.selectedFiles.length > 0) {
            this.uploadFiles(newRecord.id, this.selectedFiles);
          } else {
            this.isLoading = false;
            this.recordForm.reset({ severity: 'moderate' });
            this.selectedFiles = [];
            this.loadRecords();
          }
        },
        error: (error) => {
          this.isLoading = false;
          console.error('Error creating record:', error);
        }
      });
    }
  }

  onFileSelected(event: any): void {
    this.selectedFiles = Array.from(event.target.files);
  }

  uploadFiles(recordId: number, files: File[]): void {
    let uploadCount = 0;
    
    files.forEach(file => {
      this.medicalService.uploadFile(recordId, file).subscribe({
        next: () => {
          uploadCount++;
          if (uploadCount === files.length) {
            this.isLoading = false;
            this.recordForm.reset({ severity: 'moderate' });
            this.selectedFiles = [];
            this.loadRecords();
          }
        },
        error: (error) => {
          console.error('Error uploading file:', error);
          uploadCount++;
          if (uploadCount === files.length) {
            this.isLoading = false;
            this.loadRecords();
          }
        }
      });
    });
  }

  getFileIcon(fileType: string): string {
    if (fileType.includes('image')) return 'fas fa-image';
    if (fileType === 'pdf') return 'fas fa-file-pdf';
    if (fileType.includes('word') || fileType === 'docx' || fileType === 'doc') return 'fas fa-file-word';
    if (fileType === 'txt') return 'fas fa-file-alt';
    return 'fas fa-file';
  }
}