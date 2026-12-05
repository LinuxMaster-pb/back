import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/context/AuthContext';

export function Navbar() {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <nav className="bg-slate-900 text-white p-4 shadow-lg">
      <div className="max-w-7xl mx-auto flex justify-between items-center">
        <Link to="/" className="text-xl font-bold text-blue-400">
          LinuxMaster
        </Link>

        <div className="flex gap-4">
          {!isAuthenticated ? (
            <>
              <Link to="/login" className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded">
                로그인
              </Link>
              <Link to="/register" className="px-4 py-2 border border-slate-600 hover:bg-slate-800 rounded">
                회원가입
              </Link>
            </>
          ) : (
            <>
              <Link to="/categories" className="px-4 py-2 hover:bg-slate-800 rounded">
                카테고리
              </Link>
              <Link to="/questions" className="px-4 py-2 hover:bg-slate-800 rounded">
                문제
              </Link>
              <Link to="/exams" className="px-4 py-2 hover:bg-slate-800 rounded">
                시험
              </Link>
              <Link to="/bookmarks" className="px-4 py-2 hover:bg-slate-800 rounded">
                북마크
              </Link>
              <Link to="/me" className="px-4 py-2 hover:bg-slate-800 rounded">
                마이페이지
              </Link>
              <button onClick={handleLogout} className="px-4 py-2 bg-red-600 hover:bg-red-700 rounded">
                로그아웃 ({user?.username})
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
