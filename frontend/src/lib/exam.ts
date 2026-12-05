import api from './api';

export interface Exam {
  id: number;
  mode: 'PRACTICE' | 'MOCK';
  status: string;
  totalQuestions: number;
  answeredQuestions: number;
  correctAnswers: number;
  incorrectAnswers: number;
  unansweredQuestions: number;
  score: number;
  startedAt: string | null;
  expiresAt: string | null;
  submittedAt: string | null;
  createdAt: string | null;
}

export interface ExamQuestion {
  id: number;
  position: number;
  content: string;
  choices: { key: string; text: string }[];
  correctAnswer: string | null;
  explanation: string | null;
}

export interface ExamDetail extends Exam {
  questions: ExamQuestion[];
}

export interface ExamResult {
  id: number;
  examId: number;
  totalQuestions: number;
  answeredQuestions: number;
  correctAnswers: number;
  incorrectAnswers: number;
  unansweredQuestions: number;
  score: number;
  timeTakenSeconds: number;
  submittedAt: string | null;
  createdAt: string | null;
}

export interface CreateExamRequest {
  mode?: 'PRACTICE' | 'MOCK';
  questionCount?: number;
  categoryId?: number;
  difficulty?: string;
}

export interface SaveAnswerRequest {
  questionId: number;
  selectedChoice?: string;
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

export const examApi = {
  create: async (payload: CreateExamRequest): Promise<Exam> => {
    const res = await api.post<{ data?: Exam }>('/exams', payload);
    return res.data.data!;
  },

  list: async (params?: {
    page?: number;
    pageSize?: number;
    mode?: string;
    status?: string;
  }) => {
    const res = await api.get<{ data?: ListResponse<Exam> }>('/exams', { params });
    return res.data.data!;
  },

  detail: async (examId: number): Promise<ExamDetail> => {
    const res = await api.get<{ data?: ExamDetail }>(`/exams/${examId}`);
    return res.data.data!;
  },

  saveAnswer: async (examId: number, payload: SaveAnswerRequest) => {
    const res = await api.post(`/exams/${examId}/answers`, payload);
    return res.data;
  },

  submit: async (examId: number): Promise<ExamResult> => {
    const res = await api.post<{ data?: ExamResult }>(`/exams/${examId}/submit`);
    return res.data.data!;
  },

  result: async (examId: number): Promise<ExamResult> => {
    const res = await api.get<{ data?: ExamResult }>(`/exams/${examId}/result`);
    return res.data.data!;
  },

  delete: async (examId: number): Promise<void> => {
    await api.delete(`/exams/${examId}`);
  },
};
