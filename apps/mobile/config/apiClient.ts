/**
 * apps/mobile/config/apiClient.ts
 * ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 * Centralised Axios instance for all API calls.
 *
 * - Base URL from environment config (never hardcoded)
 * - Automatically attaches the JWT Bearer token if present in SecureStore
 * - Response interceptor: surfaces server error messages cleanly
 *
 * Usage:
 *   import api from '@/config/apiClient';
 *   const { data } = await api.get('/api/products', { params: { page: 1 } });
 */

import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import * as SecureStore from 'expo-secure-store';

import { API_URL } from './env';

const api = axios.create({
  baseURL: API_URL,
  timeout: 15_000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ── Request interceptor: attach auth token ────────────────────────────────────
api.interceptors.request.use(
  async (config: InternalAxiosRequestConfig) => {
    const token = await SecureStore.getItemAsync('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// ── Response interceptor: normalise errors ────────────────────────────────────
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError<{ detail?: string; error?: string }>) => {
    const message =
      error.response?.data?.detail ??
      error.response?.data?.error ??
      error.message ??
      'An unexpected error occurred.';
    return Promise.reject(new Error(message));
  },
);

export default api;
