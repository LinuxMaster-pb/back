# LinuxMaster 문제은행 API — 프론트엔드 통합 클라이언트 가이드

이 문서는 프론트엔드(CSR, TypeScript + axios 또는 fetch)가 백엔드 API를 연동할 때 **바로 복사해서 쓸 수 있는 코드**를 담고 있습니다.

HTML 문서나 Postman 컬렉션보다 우선해서 보세요.

---

## 1. 기본 설정

```ts
// lib/api.ts
import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';

export const BASE_URL = 'https://linuxmaster.run.place/api/v1';

// 토큰 스토리지 (권장: httpOnly 쿠키는 백엔드가 설정하므로 프론트는 메모리 + localStorage 대안)
// 보안 민감 프로젝트는 httpOnly 쿠키 전용 사용을 권장합니다.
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
```

---

## 2. 표준 응답 타입

모든 엔드포인트는 이 봉투(envelope) 형식을 따릅니다.

```ts
// types/api.ts
export interface ApiEnvelope<T> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details: Record<string, unknown> | null;
  };
}

export interface Pagination {
  page: number;
  pageSize: number;
  totalItems: number;
  totalPages: number;
  hasNext: boolean;
  hasPrevious: boolean;
}

export interface ListEnvelope<T> extends ApiEnvelope<T[]> {
  data: T[];
  pagination: Pagination;
}
```

---

## 3. 도메인 타입 (필요한 것만)

```ts
// types/domain.ts
export interface User {
  id: number;
  username: string;
  email: string;
  role: 'USER' | 'ADMIN' | 'SUPER_ADMIN';
  emailVerified: boolean;
  createdAt: string; // ISO-8601 UTC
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
  answer: string | null;       // 관리자 또는 시험 제출 후 노출
  explanation: string | null;  // 관리자 또는 시험 제출 후 노출
}

export interface Category {
  id: number;
  name: string;
  description: string | null;
}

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

export interface ExamDetail extends Exam {
  questions: {
    id: number;
    position: number;
    content: string;
    choices: Choice[];
    correctAnswer: string | null;
    explanation: string | null;
  }[];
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

export interface Bookmark {
  id: number;
  questionId: number;
  createdAt: string | null;
}

export interface WrongAnswer {
  id: number;
  questionId: number;
  selectedChoice: string;
  correctAnswer: string;
  resolved: boolean;
  attemptCount: number;
  lastIncorrectAt: string | null;
  createdAt: string | null;
  updatedAt: string | null;
}

export interface Notice {
  id: number;
  title: string;
  content: string;
  isPublished: boolean;
  createdAt: string | null;
  updatedAt: string | null;
}

export interface StudyHistory {
  id: number;
  mode: string;
  score: number;
  totalQuestions: number;
  answeredQuestions: number;
  correctAnswers: number;
  durationMinutes: number;
  createdAt: string | null;
}
```

---

## 4. axios 인스턴스 + 토큰 재발급 인터셉터

```ts
// lib/api.ts (계속)
const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// 요청 인터셉터: 액세스 토큰 주입
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 응답 인터셉터: 401 시 토큰 재발급 후 재시도
api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError<ApiEnvelope<unknown>>) => {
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
        // 리프레시 실패 → 로그인 화면으로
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

  const res = await axios.post<ApiEnvelope<{ accessToken: string; refreshToken: string }>>(
    `${BASE_URL}/auth/refresh`,
    { refreshToken }
  );

  const data = res.data.data;
  if (!data) throw new Error('Refresh failed');

  setTokens(data.accessToken, data.refreshToken);
  return data.accessToken;
}

export default api;
```

---

## 5. 인증 API (로그인 / 토큰 저장)

```ts
// lib/auth.ts
import api, { setTokens } from './api';
import type { ApiEnvelope, User } from './types';

export interface LoginRequest {
  identifier: string; // 사용자명 또는 이메일
  password: string;
}

export interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  tokenType: string;
  expiresIn: number;
  user: User;
}

export const authApi = {
  login: async (payload: LoginRequest): Promise<LoginResponse> => {
    const res = await api.post<ApiEnvelope<LoginResponse>>('/auth/login', payload);
    const data = res.data.data;
    if (!data) throw new Error('Login failed: no data');
    setTokens(data.accessToken, data.refreshToken);
    return data;
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
    clearTokens();
  },

  me: async (): Promise<User> => {
    const res = await api.get<ApiEnvelope<User>>('/auth/me');
    const data = res.data.data;
    if (!data) throw new Error('Me failed: no data');
    return data;
  },

  register: async (payload: { username: string; email: string; password: string }) => {
    const res = await api.post<ApiEnvelope<User>>('/auth/register', payload);
    return res.data.data!;
  },
};
```

사용 예:

```ts
// pages/login.tsx
import { authApi } from '@/lib/auth';

const handleLogin = async (identifier: string, password: string) => {
  try {
    const { accessToken, refreshToken, user } = await authApi.login(identifier, password);
    // 토큰은 이미 setTokens()로 저장됨
    console.log('로그인 사용자:', user);
    // 홈으로 이동
  } catch (err: any) {
    const code = err.response?.data?.error?.code;
    if (code === 'INVALID_CREDENTIALS') {
      alert('아이디 또는 비밀번호가 틀렸습니다.');
    }
  }
};
```

---

## 6. 공개 API (인증 불필요)

```ts
// lib/public.ts
import api from './api';
import type { ApiEnvelope, Question, Category, Notice, Pagination } from './types';

export const publicApi = {
  // 카테고리 목록
  listCategories: async (params?: {
    page?: number;
    pageSize?: number;
    search?: string;
    sortBy?: string;
    sortOrder?: 'asc' | 'desc';
  }) => {
    const res = await api.get<ApiEnvelope<{ items: Category[]; pagination: Pagination }>>(
      '/categories',
      { params }
    );
    return res.data.data!;
  },

  // 카테고리 상세
  getCategory: async (categoryId: number) => {
    const res = await api.get<ApiEnvelope<Category>>(`/categories/${categoryId}`);
    return res.data.data!;
  },

  // 문제 목록 (PUBLISHED만)
  listQuestions: async (params?: {
    page?: number;
    pageSize?: number;
    categoryId?: number;
    search?: string;
    difficulty?: string;
    sortBy?: string;
    sortOrder?: 'asc' | 'desc';
  }) => {
    const res = await api.get<ApiEnvelope<{ items: Question[]; pagination: Pagination }>>(
      '/questions',
      { params }
    );
    return res.data.data!;
  },

  // 문제 상세 (관리자는 answer/explanation 포함)
  getQuestion: async (questionId: number) => {
    const res = await api.get<ApiEnvelope<Question>>(`/questions/${questionId}`);
    return res.data.data!;
  },

  // 공지사항 목록
  listNotices: async (params?: { page?: number; pageSize?: number; publishedOnly?: boolean }) => {
    const res = await api.get<ApiEnvelope<{ items: Notice[]; pagination: Pagination }>>(
      '/notices',
      { params }
    );
    return res.data.data!;
  },

  // 공지사항 상세
  getNotice: async (noticeId: number) => {
    const res = await api.get<ApiEnvelope<Notice>>(`/notices/${noticeId}`);
    return res.data.data!;
  },
};
```

---

## 7. 인증 필요 API (시험, 북마크, 오답 등)

```ts
// lib/exam.ts
import api from './api';
import type { ApiEnvelope, Exam, ExamDetail, ExamResult } from './types';

export interface CreateExamRequest {
  mode?: 'PRACTICE' | 'MOCK';
  questionCount?: number; // 1~100
  categoryId?: number;
  difficulty?: string;
}

export interface SaveAnswerRequest {
  questionId: number;
  selectedChoice?: string;
}

export const examApi = {
  create: async (payload: CreateExamRequest): Promise<Exam> => {
    const res = await api.post<ApiEnvelope<Exam>>('/exams', payload);
    return res.data.data!;
  },

  list: async (params?: { page?: number; pageSize?: number; mode?: string; status?: string }) => {
    const res = await api.get<ApiEnvelope<{ items: Exam[]; pagination: Pagination }>>(
      '/exams',
      { params }
    );
    return res.data.data!;
  },

  detail: async (examId: number): Promise<ExamDetail> => {
    const res = await api.get<ApiEnvelope<ExamDetail>>(`/exams/${examId}`);
    return res.data.data!;
  },

  saveAnswer: async (examId: number, payload: SaveAnswerRequest) => {
    const res = await api.post<ApiEnvelope<unknown>>(`/exams/${examId}/answers`, payload);
    return res.data.data;
  },

  submit: async (examId: number): Promise<ExamResult> => {
    const res = await api.post<ApiEnvelope<ExamResult>>(`/exams/${examId}/submit`);
    return res.data.data!;
  },

  result: async (examId: number): Promise<ExamResult> => {
    const res = await api.get<ApiEnvelope<ExamResult>>(`/exams/${examId}/result`);
    return res.data.data!;
  },

  delete: async (examId: number): Promise<void> => {
    await api.delete(`/exams/${examId}`);
  },
};
```

북마크:

```ts
// lib/bookmark.ts
import api from './api';
import type { ApiEnvelope, Bookmark } from './types';

export const bookmarkApi = {
  add: async (questionId: number): Promise<Bookmark> => {
    const res = await api.post<ApiEnvelope<Bookmark>>('/bookmarks', { questionId });
    return res.data.data!;
  },

  list: async (params?: { page?: number; pageSize?: number }) => {
    const res = await api.get<ApiEnvelope<{ items: Bookmark[]; pagination: Pagination }>>(
      '/bookmarks',
      { params }
    );
    return res.data.data!;
  },

  remove: async (questionId: number): Promise<void> => {
    await api.delete(`/bookmarks/${questionId}`);
  },
};
```

---

## 8. 에러 코드 처리 예시

```ts
// lib/error.ts
import type { AxiosError } from 'axios';
import type { ApiEnvelope } from './types';

export const getErrorCode = (err: unknown): string | null => {
  if (!axios.isAxiosError(err)) return null;
  return (err.response?.data as ApiEnvelope<unknown>)?.error?.code ?? null;
};

// 사용 예
try {
  await authApi.login('user', 'pass');
} catch (err) {
  const code = getErrorCode(err);
  switch (code) {
    case 'INVALID_CREDENTIALS':
      alert('로그인 정보가 올바르지 않습니다.');
      break;
    case 'REFRESH_TOKEN_EXPIRED':
    case 'REFRESH_TOKEN_REVOKED':
      alert('세션이 만료되었습니다. 다시 로그인해주세요.');
      window.location.href = '/login';
      break;
    case 'VALIDATION_ERROR':
      alert('입력값을 확인해주세요.');
      break;
    default:
      alert('알 수 없는 오류가 발생했습니다.');
  }
}
```

---

## 9. 연동 체크리스트

* Base URL: `https://linuxmaster.run.place/api/v1`
* 모든 요청은 HTTPS (HTTP는 301 리다이렉트)
* 로그인 후 `accessToken` / `refreshToken` 저장
* 인증 필요 엔드포인트에 `Authorization: Bearer <token>` 헤더
* 401 응답 시 토큰 재발급 후 재시도 (위 axios 인터셉터가 자동 처리)
* 응답은 `{ success, data }` / `{ success, error }` 봉투 파싱
* JSON 키는 camelCase (예: `accessToken`, `categoryId`, `pageSize`)
* 날짜는 ISO-8601 UTC 문자열 (`2026-12-02T14:30:00Z`)

---

## 10. 참고 자료

* **Swagger UI (대화형 테스트)**: `https://linuxmaster.run.place/swagger/swagger.html`
* **OpenAPI 스펙 (기계 판독)**: `https://linuxmaster.run.place/swagger/openapi.json`
