import axios from 'axios';
import { AuthResponse, LoginRequest, RegisterRequest, Project, MovieData, PredictionLog, User } from '../types';

const api = axios.create({
  baseURL: '/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth
export const register = (data: RegisterRequest) => api.post<AuthResponse>('/auth/register', data);
export const login = (data: LoginRequest) => api.post<AuthResponse>('/auth/login', data);
export const getMe = () => api.get<User>('/me');

// Projects
export const createProject = (name: string) => api.post<Project>('/projects', { name });
export const getProjects = () => api.get<Project[]>('/projects');
export const deleteProject = (id: number) => api.delete(`/projects/${id}`);

// Predictions
export const createPrediction = (projectId: number, movieData: MovieData) =>
  api.post<{ rating: number }>(`/projects/${projectId}/predictions`, movieData);
export const getProjectPredictions = (projectId: number) =>
  api.get<PredictionLog[]>(`/projects/${projectId}/predictions`);

export default api;