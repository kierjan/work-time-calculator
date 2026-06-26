export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

import axios from 'axios';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: { email: string; password: string; full_name?: string }) => 
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) => 
    api.post('/auth/login', data),
};

export const organizationsAPI = {
  getMyOrganizations: () => api.get('/organizations'),
  createOrganization: (data: { name: string }) => 
    api.post('/organizations', data),
  getStores: (orgId: string) => api.get(`/organizations/${orgId}/stores`),
};

export const chargebacksAPI = {
  getChargebacks: (params?: { org_id?: string; status_filter?: string }) => 
    api.get('/chargebacks', { params }),
  getChargeback: (id: string) => api.get(`/chargebacks/${id}`),
  createChargeback: (data: { 
    chargeback_id: string; 
    order_id: string; 
    amount: number; 
    currency?: string; 
    reason?: string;
    shopify_store_id: string;
  }) => api.post('/chargebacks', data),
  updateChargeback: (id: string, data: any) => 
    api.put(`/chargebacks/${id}`, data),
  deleteChargeback: (id: string) => api.delete(`/chargebacks/${id}`),
};

export const evidenceAPI = {
  generateEvidence: (chargebackId: string) => 
    api.post(`/evidence/${chargebackId}/generate`),
  downloadPDF: (chargebackId: string) => 
    api.get(`/evidence/${chargebackId}/download`),
};
