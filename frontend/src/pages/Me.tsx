import { useState } from 'react';
import { useAuth } from '@/context/AuthContext';

export function Me() {
  const { user, fetchMe } = useAuth();
  const [refreshing, setRefreshing] = useState(false);

  return (
    <div className="max-w-2xl mx-auto py-8">
      <div className="bg-white p-6 rounded-lg shadow mb-6">
        <h1 className="text-xl font-bold text-slate-800 mb-4">마이페이지</h1>
        <div className="space-y-3">
          <div className="flex justify-between items-center">
            <span className="text-slate-600">사용자명</span>
            <span className="font-medium">{user?.username}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-slate-600">이메일</span>
            <span className="font-medium">{user?.email}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-slate-600">역할</span>
            <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
              {user?.role}
            </span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-slate-600">이메일 인증</span>
            <span className={user?.emailVerified ? 'text-green-600' : 'text-red-600'}>
              {user?.emailVerified ? '완료' : '미인증'}
            </span>
          </div>
        </div>
        <button
          onClick={() => { setRefreshing(true); fetchMe().finally(() => setRefreshing(false)); }}
          disabled={refreshing}
          className="mt-4 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded text-sm"
        >
          새로고침
        </button>
      </div>
    </div>
  );
}
