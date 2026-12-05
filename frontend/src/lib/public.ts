import api from './api';

export interface Category {
  id: number;
  name: string;
  description: string | null;
}

export interface Choice {
  key: string;
  text: string;
}

export interface Question {
  id: number;
  categoryId: number;
  content: string;
  choices: Choice[];
  difficulty: string;
  status: 'DRAFT' | 'PUBLISHED' | 'ARCHIVED';
  createdAt: string;
  updatedAt: string | null;
  answer: string | null;
  explanation: string | null;
}

export interface Notice {
  id: number;
  title: string;
  content: string;
  isPublished: boolean;
  createdAt: string | null;
  updatedAt: string | null;
}

export interface Pagination {
  page: number;
  pageSize: number;
  totalItems: number;
  totalPages: number;
  hasNext: boolean;
  hasPrevious: boolean;
}

export interface ListResponse<T> {
  items: T[];
  pagination: Pagination;
}

export const publicApi = {
  listCategories: async (params?: {
    page?: number;
    pageSize?: number;
    search?: string;
    sortBy?: string;
    sortOrder?: 'asc' | 'desc';
  }) => {
    const res = await api.get<{ data?: ListResponse<Category> }>('/categories', { params });
    return res.data.data!;
  },

  getCategory: async (categoryId: number): Promise<Category> => {
    const res = await api.get<{ data?: Category }>(`/categories/${categoryId}`);
    return res.data.data!;
  },

  listQuestions: async (params?: {
    page?: number;
    pageSize?: number;
    categoryId?: number;
    search?: string;
    difficulty?: string;
    sortBy?: string;
    sortOrder?: 'asc' | 'desc';
  }) => {
    const res = await api.get<{ data?: ListResponse<Question> }>('/questions', { params });
    return res.data.data!;
  },

  getQuestion: async (questionId: number): Promise<Question> => {
    const res = await api.get<{ data?: Question }>(`/questions/${questionId}`);
    return res.data.data!;
  },

  listNotices: async (params?: {
    page?: number;
    pageSize?: number;
    publishedOnly?: boolean;
  }) => {
    const res = await api.get<{ data?: ListResponse<Notice> }>('/notices', { params });
    return res.data.data!;
  },

  getNotice: async (noticeId: number): Promise<Notice> => {
    const res = await api.get<{ data?: Notice }>(`/notices/${noticeId}`);
    return res.data.data!;
  },
};
