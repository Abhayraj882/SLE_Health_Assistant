import { User } from './user.model';

export interface MedicalFile {
  id: number;
  filename: string;
  file_type: string;
  file_size: number;
  uploaded_at: string;
}

export interface PatientRecord {
  id: number;
  patient_id: number;
  doctor_id?: number;
  symptoms: string;
  diagnosis?: string;
  notes?: string;
  severity: string;
  created_at: string;
  updated_at: string;
  medical_files: MedicalFile[];
  patient_name?: string;
}

export interface PatientWithRecords {
  patient: User;
  records: PatientRecord[];
}