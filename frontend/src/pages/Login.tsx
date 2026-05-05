import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Login: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login({ email, password });
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Неверные учетные данные');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto card p-8">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-amber-400 to-pink-500 bg-clip-text text-transparent">CinePredict AI</h1>
        <p className="text-white/70 mt-2">Профессиональная система прогнозирования успешности фильмов</p>
      </div>
      <h2 className="text-2xl font-semibold text-white mb-6">Добро пожаловать</h2>
      {error && <div className="bg-red-500/20 border border-red-500 text-red-200 p-3 rounded mb-4">{error}</div>}
      <form onSubmit={handleSubmit} className="space-y-5">
        <div>
          <label className="block text-white/80 mb-1">Email</label>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-white/80 mb-1">Пароль</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <button type="submit" disabled={loading} className="w-full py-3 bg-gradient-to-r from-amber-500 to-pink-600 text-white font-bold rounded-xl hover:shadow-lg transition">
          {loading ? 'Вход...' : 'Войти'}
        </button>
      </form>
      <p className="mt-6 text-center text-white/60">
        Нет аккаунта? <Link to="/register" className="text-amber-400 hover:underline">Регистрация</Link>
      </p>
      <p className="text-xs text-white/40 text-center mt-6">Регистрируясь, вы соглашаетесь с условиями использования.</p>
    </div>
  );
};

export default Login;