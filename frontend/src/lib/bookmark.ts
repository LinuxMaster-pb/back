import api from './api';

export interface Bookmark {
  id: number;
  questionId: number;
  createdAt: string | null;
}

export interface ListResponse<T> {
  items: T[];
  pagination: {
    page: number;
    pageSize: number;
    totalItems: number;
    totalPages: number;
    hasNext: boolean;
    hasPrevious: boolean;
  };
}

export const bookmarkApi = {
  add: async (questionId: number): Promise<Bookmark> => {
    const res = await api.post<{ data?: Bookmark }>('/bookmarks', { questionId });
    return res.data.data!;
  },

  list: async (params?: { page?: number; pageSize?: number }) => {
    const res = await api.get<{ data?: ListResponse<Bookmark> }>('/bookmarks', { params });
    return res.data.data!;
  },

  remove: async (questionId: number): Promise<void> => {
    await api.delete(`/bookmarks/${questionId}`);
  },
};
