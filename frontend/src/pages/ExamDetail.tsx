import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { examApi, type ExamDetail } from '@/lib/exam';
import { ErrorAlert } from '@/components/ErrorAlert';

export function ExamDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [exam, setExam] = useState<ExamDetail | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    if (!id) return;
    examApi
      .detail(Number(id))
      .then((ex) => {
        setExam(ex);
        // Initialize empty answers
        const initial: Record<string, string> = {};
        ex.questions.forEach((q) => { initial[q.id] = ''; });
        setAnswers(initial);
      })
      .catch((err: any) => setError(err.response?.data?.error?.code || '시험 로드 실패'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleSaveAnswer = async (questionId: number, choice: string) => {
    setAnswers({ ...answers, [questionId]: choice });
    try {
      await examApi.saveAnswer(Number(id), { questionId, selectedChoice: choice });
    } catch (err: any) {
      setError(err.response?.data?.error?.code || '답안 저장 실패');
    }
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      await examApi.submit(Number(id));
      setSubmitted(true);
      navigate(`/exams/${id}/result`);
    } catch (err: any) {
      setError(err.response?.data?.error?.code || '시험 제출 실패');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="text-center py-20">시험 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;
  if (!exam) return null;

  const answeredCount = Object.values(answers).filter((a) => a !== '').length;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <div className="bg-white p-6 rounded-lg shadow border border-slate-200 mb-6">
        <h1 className="text-xl font-bold text-slate-800 mb-2">시험 #{exam.id}</h1>
        <p className="text-slate-600 text-sm mb-4">
          모드: {exam.mode} | 상태: {exam.status} | 총 문제 수: {exam.totalQuestions}
        </p>
        <div className="flex gap-3">
          <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
            진행: {answeredCount}/{exam.totalQuestions}
          </span>
          {submitted ? (
            <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">제출 완료</span>
          ) : null}
        </div>
      </div>

      {!submitted ? (
        <>
          <form onSubmit={(e) => e.preventDefault()} className="space-y-6">
            {exam.questions.map((q) => (
              <div
                key={q.id}
                className="bg-white p-5 rounded-lg shadow border border-slate-200"
              >
                <div className="flex justify-between items-start mb-4">
                  <span className="font-bold text-slate-700">문제 {q.position}</span>
                  <span className="text-xs text-slate-400">난이도: {q.content.length > 0 ? '보기 참조' : '-'}</span>
                </div>
                <div className="prose prose-sm max-w-none mb-4">{q.content}</div>

                <div className="space-y-2">
                  {q.choices.map((c) => (
                    <label
                      key={c.key}
                      className={`block p-3 rounded border cursor-pointer transition ${answers[q.id] === c.key ? 'bg-blue-50 border-blue-500' : 'bg-white border-slate-300 hover:border-slate-400'}`}
                    >
                      <input
                        type="radio"
                        name={`q-${q.id}`}
                        value={c.key}
                        checked={answers[q.id] === c.key}
                        onChange={() => handleSaveAnswer(q.id, c.key)}
                        className="mr-2"
                      />
                      <span className="text-slate-700">{c.key}. {c.text}</span>
                    </label>
                  ))}
                </div>
              </div>
            ))}
          </form>

          <div className="flex justify-end gap-3 mt-6">
            <button
              onClick={handleSubmit}
              disabled={submitting || answeredCount === 0}
              className="px-6 py-2 bg-red-600 hover:bg-red-700 disabled:bg-red-400 text-white font-medium rounded"
            >
              {submitting ? '제출 중...' : '시험 제출 및 채점'}
            </button>
          </div>
        </>
      ) : null}
    </div>
  );
}
