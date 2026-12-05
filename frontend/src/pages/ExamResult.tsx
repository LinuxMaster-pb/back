import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { examApi, type ExamResult } from '@/lib/exam';
import { ErrorAlert } from '@/components/ErrorAlert';

export function ExamResult() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [result, setResult] = useState<ExamResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    examApi
      .result(Number(id))
      .then((r) => setResult(r))
      .catch((err: any) => setError(err.response?.data?.error?.code || '결과 로드 실패'))
      .finally(() => setLoading(false));
  }, [id]);

  const scorePercent = result ? Math.round((result.correctAnswers / result.totalQuestions) * 100) : 0;

  if (loading) return <div className="text-center py-20">결과 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;
  if (!result) return null;

  return (
    <div className="max-w-2xl mx-auto py-8">
      <div className="bg-white p-8 rounded-lg shadow border border-slate-200 text-center">
        <h1 className="text-2xl font-bold text-slate-800 mb-2">시험 결과</h1>
        <div className="text-6xl font-bold mb-4">
          {scorePercent}%{' '}
          <span className="text-2xl text-slate-400">{scorePercent >= 60 ? '합격' : '불합격'}</span>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-8">
          <div className="p-4 bg-blue-50 rounded border border-blue-100">
            <p className="text-sm text-blue-600 mb-1">정답</p>
            <p className="text-2xl font-bold text-blue-800">{result.correctAnswers}</p>
          </div>
          <div className="p-4 bg-red-50 rounded border border-red-100">
            <p className="text-sm text-red-600 mb-1">오답</p>
            <p className="text-2xl font-bold text-red-800">{result.incorrectAnswers}</p>
          </div>
        </div>

        <div className="space-y-3 text-sm text-slate-600 mb-8">
          <p>총 문제: {result.totalQuestions}</p>
          <p>답변한 문제: {result.answeredQuestions}</p>
          <p>미답변: {result.unansweredQuestions}</p>
          <p>소요 시간: {Math.floor(result.timeTakenSeconds / 60)}분 {result.timeTakenSeconds % 60}초</p>
        </div>

        <button
          onClick={() => navigate('/exams')}
          className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded"
        >
          시험 목록으로
        </button>
      </div>
    </div>
  );
}
