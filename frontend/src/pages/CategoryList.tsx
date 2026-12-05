import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { publicApi, type Category } from '@/lib/public';
import { ErrorAlert } from '@/components/ErrorAlert';

export function CategoryList() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    publicApi
      .listCategories({ page: 1, pageSize: 100 })
      .then((data) => setCategories(data.items))
      .catch((err: any) => setError(err.response?.data?.error?.code || '카테고리 로드 실패'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="text-center py-20">카테고리 로드 중...</div>;
  if (error) return <ErrorAlert message={error} />;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">카테고리</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {categories.map((cat) => (
          <div
            key={cat.id}
            className="bg-white p-6 rounded-lg shadow border border-slate-200 hover:shadow-md transition"
          >
            <Link to={`/categories/${cat.id}`} className="text-xl font-semibold text-blue-600 hover:text-blue-800">
              {cat.name}
            </Link>
            {cat.description && (
              <p className="mt-2 text-sm text-slate-600">{cat.description}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
