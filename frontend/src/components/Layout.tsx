import React from 'react';
import { Link, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Layout: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Glassmorphism navbar */}
      <nav className="bg-black/30 backdrop-blur-md border-b border-white/10 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <Link to="/" className="text-2xl font-bold bg-gradient-to-r from-amber-400 to-pink-500 bg-clip-text text-transparent">
                CinePredict AI
              </Link>
              {user && (
                <div className="ml-10 flex space-x-6">
                  <Link to="/dashboard" className="text-gray-200 hover:text-white transition">Проекты</Link>
                </div>
              )}
            </div>
            <div className="flex items-center space-x-4">
              {user ? (
                <>
                  <span className="text-gray-200">👋 {user.first_name}</span>
                  <button onClick={handleLogout} className="px-3 py-1 rounded bg-red-500/20 text-red-200 hover:bg-red-500/30 transition">Выйти</button>
                </>
              ) : (
                <>
                  <Link to="/login" className="text-gray-200 hover:text-white">Вход</Link>
                  <Link to="/register" className="px-4 py-2 rounded bg-purple-600 text-white hover:bg-purple-700">Регистрация</Link>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>

      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full">
        <Outlet />
      </main>

      <footer className="text-center text-white/50 text-sm py-6 border-t border-white/10">
        © 2026 CinePredict AI.
      </footer>
    </div>
  );
};

export default Layout;