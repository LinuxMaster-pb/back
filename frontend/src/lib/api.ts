import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios';

export const BASE_URL = 'https://linuxmaster.run.place/api/v1';

let accessToken: string | null = null;
let refreshToken: string | null = null;
let isRefreshing = false;
let refreshPromise: Promise<string | null> | null = null;

export const setTokens = (at: string, rt: string) => {
  accessToken = at;
  refreshToken = rt;
};

export const clearTokens = () => {
  accessToken = null;
  refreshToken = null;
};

export const getAccessToken = () => accessToken;

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        if (!refreshPromise) return Promise.reject(error);
        const newToken = await refreshPromise;
        if (!newToken) return Promise.reject(error);
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest);
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        const newToken = await refreshAccessToken();
        refreshPromise = null;
        accessToken = newToken;
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest);
      } catch (refreshErr) {
        clearTokens();
        window.location.href = '/login';
        return Promise.reject(refreshErr);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

async function refreshAccessToken(): Promise<string> {
  if (!refreshToken) throw new Error('No refresh token');

  const res = await axios.post<{ data?: { accessToken: string; refreshToken: string } }>(
    `${BASE_URL}/auth/refresh`,
    { refreshToken }
  );

  const data = res.data.data;
  if (!data) throw new Error('Refresh failed');

  setTokens(data.accessToken, data.refreshToken);
  return data.accessToken;
}

export default api;
