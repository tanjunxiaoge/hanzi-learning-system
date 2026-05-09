import axios from 'axios';
import { message } from 'antd';

const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    const msg = error.response?.data?.detail || error.response?.data?.error || '请求失败';
    message.error(msg);
    return Promise.reject(error);
  }
);

// ---- Auth ----
export const login = (username, password) =>
  api.post('/auth/login/', { username, password }).then(r => {
    localStorage.setItem('access_token', r.data.access);
    localStorage.setItem('refresh_token', r.data.refresh);
    return r.data;
  });

export const register = (data) => api.post('/auth/register/register/', data);

// ---- Children ----
export const getChildren = () => api.get('/auth/parent/children/').then(r => r.data);
export const createChild = (data) => api.post('/auth/children/', data);
export const updateChild = (id, data) => api.put(`/auth/children/${id}/`, data);
export const deleteChild = (id) => api.delete(`/auth/children/${id}/`);
export const updateChildSettings = (id, data) =>
  api.put(`/auth/children/${id}/settings/`, data);

// ---- Learning (Ledger) ----
export const getTodayStudy = (childId) =>
  api.get(`/learning/child/${childId}/today-study/`).then(r => r.data);
export const getLedger = (childId, params = {}) =>
  api.get(`/learning/child/${childId}/ledger/`, { params }).then(r => r.data);
export const getLedgerStats = (childId) =>
  api.get(`/learning/child/${childId}/stats/`).then(r => r.data);
export const submitFeedback = (childId, recordId, data) =>
  api.post(`/learning/child/${childId}/records/${recordId}/feedback/`, data);
export const batchUpdateStatus = (childId, data) =>
  api.post(`/learning/child/${childId}/batch-status/`, data);

// ---- Testing ----
export const generateTest = (childId, questionCount = 10) =>
  api.post(`/testing/child/${childId}/generate/`, { question_count: questionCount });
export const submitTest = (childId, data) =>
  api.post(`/testing/child/${childId}/submit/`, data);
export const getTestHistory = (childId, params) =>
  api.get(`/testing/child/${childId}/history/`, { params }).then(r => r.data);
export const getTestDetail = (recordId) =>
  api.get(`/testing/records/${recordId}/`).then(r => r.data);

// ---- Hanzi Library ----
export const getHanziLibrary = (params) =>
  api.get('/hanzi/library/', { params }).then(r => r.data);
export const getHanziDetail = (id) =>
  api.get(`/hanzi/library/${id}/`).then(r => r.data);
export const getCustomContent = () =>
  api.get('/hanzi/custom/').then(r => r.data);
export const createCustomContent = (data) =>
  api.post('/hanzi/custom/', data);
export const deleteCustomContent = (id) =>
  api.delete(`/hanzi/custom/${id}/`);

// ---- Rewards ----
export const getRewardProfile = (childId) =>
  api.get(`/rewards/child/${childId}/profile/`).then(r => r.data);
export const checkin = (childId) =>
  api.post(`/rewards/child/${childId}/checkin/`);
export const getPointHistory = (childId) =>
  api.get(`/rewards/child/${childId}/history/`).then(r => r.data);

export default api;
