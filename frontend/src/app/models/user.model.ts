export interface User {
  id: number;
  email: string;
  user_type: 'patient' | 'doctor';
  first_name: string;
  last_name: string;
  created_at: string;
}

export interface LoginResponse {
  message: string;
  token: string;
  user: User;
}