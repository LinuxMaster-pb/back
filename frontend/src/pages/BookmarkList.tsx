import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { bookmarkApi } from '@/lib/bookmark';
import { ErrorAlert } from '@/components/ErrorAlert';

export function BookmarkList() {
  const [bookmarks, setBookmarks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    bookmarkApi
      .list({ page: 1, pageSize: 100 })
      .then((data) => setBookmarks(data.items))
      .catch((err: any) => setError(err.response?.data?.error?.code || '북마크 로드 실패'))
      .finally(() => setLoading(false));
  }, []);

  const handleRemove = async (questionId: number) => {
    try {
      await bookmarkApi.remove(questionId);
      setBookmarks(bookmarks.filter((b) => b.questionId !== questionId));
    } catch (err: any) {
      setError(err.response?.data?.error?.code || '북마크 삭제 실패');
    }
  };

  if (loading) return <div className="text-center py-20">북마크 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">북마크</h1>

      {bookmarks.length === 0 ? (
        <p className="text-slate-500 text-center py-20">북마크한 문제가 없습니다.</p>
      ) : (
        <div className="space-y-3">
          {bookmarks.map((b) => (
            <div
              key={b.id}
              className="bg-white p-5 rounded-lg shadow border border-slate-200 flex justify-between items-center"
            >
              <div>
                <Link to={`/questions/${b.questionId}`} className="font-semibold text-blue-600 hover:text-blue-800">
                  문제 #{b.questionId}
                </Link>
              </div>
              <button
                onClick={() => handleRemove(b.questionId)}
                className="text-red-500 hover:text-red-700 text-sm"
              >
                삭제
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
