import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from '@/context/AuthContext';
import { Navbar } from '@/components/Navbar';
import { ProtectedRoute } from '@/components/ProtectedRoute';

import { Login } from '@/pages/Login';
import { Register } from '@/pages/Register';
import { Me } from '@/pages/Me';
import { CategoryList } from '@/pages/CategoryList';
import { QuestionList } from '@/pages/QuestionList';
import { QuestionDetail } from '@/pages/QuestionDetail';
import { ExamList } from '@/pages/ExamList';
import { ExamDetail } from '@/pages/ExamDetail';
import { ExamResult } from '@/pages/ExamResult';
import { BookmarkList } from '@/pages/BookmarkList';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navbar />
        <div className="min-h-screen bg-slate-50">
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/categories" element={<CategoryList />} />
            <Route path="/questions" element={<QuestionList />} />
            <Route path="/questions/:id" element={<QuestionDetail />} />
            <Route path="/me" element={<Me />} />
            <Route element={<ProtectedRoute />}>
              <Route path="/exams" element={<ExamList />} />
              <Route path="/exams/:id" element={<ExamDetail />} />
              <Route path="/exams/:id/result" element={<ExamResult />} />
              <Route path="/bookmarks" element={<BookmarkList />} />
            </Route>
            <Route path="/" element={<CategoryList />} />
          </Routes>
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
