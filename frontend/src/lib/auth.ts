import api, { setTokens, clearTokens } from './api';

export interface User {
  id: number;
  username: string;
  email: string;
  role: 'USER' | 'ADMIN' | 'SUPER_ADMIN';
  emailVerified: boolean;
  createdAt: string;
}

export interface LoginRequest {
  identifier: string;
  password: string;
}

export interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  tokenType: string;
  expiresIn: number;
  user: User;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface ErrorResponse {
  code: string;
  message: string;
  details: Record<string, unknown> | null;
}

export const authApi = {
  login: async (payload: LoginRequest): Promise<LoginResponse> => {
    const res = await api.post<{ data?: LoginResponse }>('/auth/login', payload);
    const data = res.data.data;
    if (!data) throw new Error('Login failed: no data');
    setTokens(data.accessToken, data.refreshToken);
    return data;
  },

  register: async (payload: RegisterRequest): Promise<User> => {
    const res = await api.post<{ data?: User }>('/auth/register', payload);
    return res.data.data!;
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
    clearTokens();
  },

  me: async (): Promise<User> => {
    const res = await api.get<{ data?: User }>('/auth/me');
    const data = res.data.data;
    if (!data) throw new Error('Me failed: no data');
    return data;
  },
};
