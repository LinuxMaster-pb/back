import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { publicApi, type Question } from '@/lib/public';
import { ErrorAlert } from '@/components/ErrorAlert';

export function QuestionDetail() {
  const { id } = useParams();
  const [question, setQuestion] = useState<Question | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    publicApi
      .getQuestion(Number(id))
      .then((q) => setQuestion(q))
      .catch((err: any) => setError(err.response?.data?.error?.code || '문제 로드 실패'))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="text-center py-20">문제 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;
  if (!question) return null;

  return (
    <div className="max-w-3xl mx-auto py-8">
      <Link to="/questions" className="text-sm text-blue-600 hover:text-blue-800 mb-4 inline-block">
        ← 목록으로
      </Link>

      <div className="bg-white p-6 rounded-lg shadow border border-slate-200">
        <h1 className="text-xl font-bold text-slate-800 mb-4">
          문제 #{question.id}
        </h1>
        <div className="prose prose-sm max-w-none mb-6">{question.content}</div>

        <div className="space-y-2">
          {question.choices.map((c) => (
            <div key={c.key} className="flex items-center gap-3 p-3 bg-slate-50 rounded border border-slate-200">
              <span className="w-6 text-center font-bold text-slate-600">{c.key}</span>
              <span className="text-slate-700">{c.text}</span>
            </div>
          ))}
        </div>

        {question.explanation && (
          <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded">
            <p className="font-semibold text-blue-800 mb-1">해설</p>
            <p className="text-sm text-blue-700">{question.explanation}</p>
          </div>
        )}
      </div>
    </div>
  );
}
