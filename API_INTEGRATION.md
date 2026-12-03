# LinuxMaster 문제은행 API — 프론트엔드 연동 가이드

이 문서는 프론트엔드(CSR)가 백엔드 API를 연동할 때 보는 **실무 가이드**입니다. HTML 문서(`API_DOCS.html`)보다 간결하게, 당장 코드에 쓸 수 있는 예시 위주로 작성했습니다.

## 기본 정보

| 항목 | 값 |
|------|-----|
| Base URL | `https://linuxmaster.run.place/api/v1` |
| 프로토콜 | HTTPS only |
| 인증 | `Authorization: Bearer <access_token>` |
| 응답 형식 | `{ success: true, data }` / `{ success: false, error: { code, message, details } }` |
| JSON 키 | camelCase |
| 날짜 | ISO-8601 UTC (`2026-12-02T14:30:00Z`) |

---

## 1. 인증 흐름 (먼저 구현하세요)

### 1-1. 로그인

```bash
curl -X POST https://linuxmaster.run.place/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"사용자명","password":"비밀번호"}'
```

응답:

```json
{
  "success": true,
  "data": {
    "accessToken": "eyJ...",
    "refreshToken": "eyJ...",
    "tokenType": "Bearer",
    "expiresIn": 900,
    "user": { "id": 1, "username": "minjae", "role": "USER", ... }
  }
}
```

`accessToken`은 15분, `refreshToken`은 7일 만료입니다.

### 1-2. 토큰 저장

- **권장:** httpOnly 쿠키 또는 메모리 상태
- **비권장:** localStorage (XSS 위험)

### 1-3. 인증 필요 요청

모든 인증 필요 엔드포인트에 헤더를 붙입니다:

```
Authorization: Bearer <accessToken>
```

### 1-4. 401 응답 처리 (토큰 재발급)

액세스 토큰 만료 시 `POST /auth/refresh`로 새 토큰을 받고, 원래 요청을 재시도합니다:

```bash
curl -X POST https://linuxmaster.run.place/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refreshToken":"<기존 refreshToken>"}'
```

`refreshToken`이 만료되면 사용자를 로그인 화면으로 보냅니다.

---

## 2. 주요 엔드포인트 예시

### 회원가입

```bash
curl -X POST https://linuxmaster.run.place/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"minjae","email":"minjae@example.com","password":"password123"}'
```

### 카테고리 목록 (공개)

```bash
curl https://linuxmaster.run.place/api/v1/categories
```

### 문제 목록 (공개, PUBLISHED만)

```bash
curl "https://linuxmaster.run.place/api/v1/questions?page=1&pageSize=20&categoryId=1"
```

### 내 정보 조회 (인증 필요)

```bash
curl https://linuxmaster.run.place/api/v1/auth/me \
  -H "Authorization: Bearer <accessToken>"
```

### 시험 생성 (인증 필요)

```bash
curl -X POST https://linuxmaster.run.place/api/v1/exams \
  -H "Authorization: Bearer <accessToken>" \
  -H "Content-Type: application/json" \
  -d '{"mode":"PRACTICE","questionCount":10}'
```

### 답안 저장 (인증 필요)

```bash
curl -X POST https://linuxmaster.run.place/api/v1/exams/123/answers \
  -H "Authorization: Bearer <accessToken>" \
  -H "Content-Type: application/json" \
  -d '{"questionId":456,"selectedChoice":"A"}'
```

### 시험 제출 및 채점 (인증 필요)

```bash
curl -X POST https://linuxmaster.run.place/api/v1/exams/123/submit \
  -H "Authorization: Bearer <accessToken>"
```

### 북마크 추가 (인증 필요)

```bash
curl -X POST https://linuxmaster.run.place/api/v1/bookmarks \
  -H "Authorization: Bearer <accessToken>" \
  -H "Content-Type: application/json" \
  -d '{"questionId":456}'
```

### 공지사항 목록 (공개)

```bash
curl https://linuxmaster.run.place/api/v1/notices
```

### 헬스체크

```bash
curl https://linuxmaster.run.place/health/live
curl https://linuxmaster.run.place/health/ready
```

---

## 3. 에러 코드 처리

모든 실패 응답은 `{ success: false, error: { code, message, details } }` 형태입니다. `code`로 분기하세요:

| 코드 | HTTP | 의미 | 프론트엔드 대응 |
|------|------|------|----------------|
| `INVALID_CREDENTIALS` | 401 | 잘못된 인증 정보 | 로그인 실패 메시지 |
| `REFRESH_TOKEN_EXPIRED` | 401 | 리프레시 토큰 만료 | 재로그인 유도 |
| `REFRESH_TOKEN_REVOKED` | 401 | 리프레시 토큰 해지 | 재로그인 유도 |
| `EMAIL_NOT_VERIFIED` | 403 | 이메일 미인증 | 인증 메일 재발송 안내 |
| `ACCOUNT_DISABLED` | 403 | 계정 비활성화 | 계정 정지 안내 |
| `USERNAME_ALREADY_EXISTS` | 409 | 중복 사용자명 | 다른 사용자명 입력 유도 |
| `EMAIL_ALREADY_EXISTS` | 409 | 중복 이메일 | 로그인 또는 비밀번호 찾기 안내 |
| `VALIDATION_ERROR` | 422 | 요청 검증 실패 | `details` 필드별 메시지 표시 |
| `INVALID_QUESTION` | 422 | 잘못된 문제 데이터 | 관리자 기능 |
| `INSUFFICIENT_QUESTIONS` | 400 | 문제 수 부족 | 시험 생성 불가 안내 |
| `EXAM_ALREADY_SUBMITTED` | 409 | 이미 제출된 시험 | 재제출 불가 안내 |
| `EXAM_EXPIRED` | 409 | 시험 만료 | 시험 만료 안내 |
| `NOT_FOUND` | 404 | 리소스 없음 | 존재하지 않는 리소스 안내 |
| `FORBIDDEN` | 403 | 관리자 권한 필요 | 관리자 전용 기능 접근 불가 |
| `INTERNAL_SERVER_ERROR` | 500 | 서버 오류 | 재시도 또는 나중에 다시 시도 |

---

## 4. 연동 체크리스트

- [ ] Base URL이 `https://linuxmaster.run.place/api/v1`인가?
- [ ] 모든 API 호출이 HTTPS인가? (HTTP는 301 리다이렉트)
- [ ] 로그인 후 `accessToken`과 `refreshToken`을 저장하는가?
- [ ] 인증 필요 엔드포인트에 `Authorization: Bearer <token>` 헤더를 붙이는가?
- [ ] 401 응답 시 `/auth/refresh`로 토큰 재발급 후 재시도하는가?
- [ ] 응답을 봉투 형식(`{ success, data }` / `{ success, error }`)으로 파싱하는가?
- [ ] JSON 키를 camelCase로 다루는가? (스네이크_case가 아님)
- [ ] 날짜 문자열을 ISO-8601 UTC로 파싱하는가?

---

## 5. 참고 자료

- **Swagger UI (대화형 테스트):** `https://linuxmaster.run.place/swagger/swagger.html`
- **OpenAPI 스펙 (기계 판독):** `https://linuxmaster.run.place/swagger/openapi.json`
