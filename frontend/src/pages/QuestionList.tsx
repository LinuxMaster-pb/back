import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { publicApi, type Question } from '@/lib/public';
import { ErrorAlert } from '@/components/ErrorAlert';

export function QuestionList() {
  const [questions, setQuestions] = useState<Question[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    publicApi
      .listQuestions({ page: 1, pageSize: 50 })
      .then((data) => setQuestions(data.items))
      .catch((err: any) => setError(err.response?.data?.error?.code || '문제 로드 실패'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-20">문제 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;

  return (
    <div className="max-w-6xl mx-auto py-8">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">문제 목록</h1>
      <div className="space-y-3">
        {questions.map((q) => (
          <div
            key={q.id}
            className="bg-white p-5 rounded-lg shadow border border-slate-200 hover:shadow-md transition"
          >
            <Link to={`/questions/${q.id}`} className="font-semibold text-blue-600 hover:text-blue-800 mb-1 block">
              Q{q.id}. {q.content.length > 100 ? q.content.slice(0, 100) + '...' : q.content}
            </Link>
            <div className="flex gap-3 text-xs text-slate-500">
              <span>난이도: {q.difficulty}</span>
              <span>상태: {q.status}</span>
              <span>카테고리 ID: {q.categoryId}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
