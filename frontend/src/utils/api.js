import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if it exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.authorization = token;
  }
  return config;
});

// API functions
export const login = async (username, password) => {
  const response = await api.post('/api/login', { username, password });
  return response.data;
};

export const getStandards = async (grade, subject) => {
  const params = {};
  if (grade) params.grade = grade;
  if (subject) params.subject = subject;
  const response = await api.get('/api/standards', { params });
  return response.data;
};

export const generateLesson = async (lessonData) => {
  const response = await api.post('/api/generate_lesson', lessonData);
  return response.data;
};

export const saveLesson = async (lessonData) => {
  const response = await api.post('/api/save_lesson', lessonData);
  return response.data;
};

export const getMyLessons = async () => {
  const response = await api.get('/api/my_lessons');
  return response.data;
};

export const exportDocx = async (lessonId) => {
  const response = await api.get(`/api/export_docx/${lessonId}`, {
    responseType: 'blob',
  });
  return response.data;
};

export default api;