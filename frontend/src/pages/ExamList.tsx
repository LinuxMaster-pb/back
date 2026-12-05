import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { examApi } from '@/lib/exam';
import { ErrorAlert } from '@/components/ErrorAlert';

export function ExamList() {
  const [exams, setExams] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    examApi
      .list({ page: 1, pageSize: 50 })
      .then((data) => setExams(data.items))
      .catch((err: any) => setError(err.response?.data?.error?.code || '시험 목록 로드 실패'))
      .finally(() => setLoading(false));
  }, []);

  const handleCreate = async () => {
    try {
      const exam = await examApi.create({ mode: 'PRACTICE', questionCount: 10 });
      navigate(`/exams/${exam.id}`);
    } catch (err: any) {
      setError(err.response?.data?.error?.code || '시험 생성 실패');
    }
  };

  if (loading) return <div className="text-center py-20">시험 목록 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-slate-800">시험 목록</h1>
        <button
          onClick={handleCreate}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded"
        >
          새 시험 생성
        </button>
      </div>

      {exams.length === 0 ? (
        <p className="text-slate-500 text-center">시험이 없습니다.</p>
      ) : (
        <div className="space-y-3">
          {exams.map((exam) => (
            <div
              key={exam.id}
              className="bg-white p-5 rounded-lg shadow border border-slate-200 hover:shadow-md transition flex justify-between items-center"
            >
              <div>
                <Link to={`/exams/${exam.id}`} className="font-semibold text-blue-600 hover:text-blue-800">
                  시험 #{exam.id}
                </Link>
                <p className="text-sm text-slate-500">
                  모드: {exam.mode} | 상태: {exam.status} | 점수: {exam.score}
                </p>
              </div>
              {exam.status !== 'SUBMITTED' && (
                <Link
                  to={`/exams/${exam.id}`}
                  className="px-3 py-1 bg-green-600 hover:bg-green-700 text-white text-sm rounded"
                >
                  응시
                </Link>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
