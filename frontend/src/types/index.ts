export interface User {
  id: number;
  first_name: string;
  last_name: string;
  company: string;
  email: string;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  token: string;
  user: User;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  first_name: string;
  last_name: string;
  company: string;
  email: string;
  password: string;
}

export interface Project {
  id: number;
  name: string;
  created_at: string;
  updated_at: string;
}

export interface MovieData {
  title: string;
  description: string;
  directors: string;
  writers: string;
  stars: string;
  genres: string;
  budget: number;
  runtime_raw: string;
  release_date: string;
  countries_origin: string;
  languages: string;
  mpa_rating: string;
  production_company: string;
}

export interface PredictionLog {
  id: number;
  created_at: string;
  updated_at: string;
  project_id: number;
  rating: number;
  input_data: string; // JSON string of MovieData
}