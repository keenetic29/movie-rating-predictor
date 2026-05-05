import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Register: React.FC = () => {
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    company: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (formData.password !== formData.confirmPassword) {
      setError('Пароли не совпадают');
      return;
    }
    setError('');
    setLoading(true);
    try {
      await register({
        first_name: formData.first_name,
        last_name: formData.last_name,
        company: formData.company,
        email: formData.email,
        password: formData.password,
      });
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.error || 'Ошибка регистрации');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-lg mx-auto card p-8">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold text-white">Создать аккаунт</h2>
        <p className="text-white/60">Присоединяйтесь к CinePredict AI</p>
      </div>
      {error && <div className="bg-red-500/20 border border-red-500 text-red-200 p-3 rounded mb-4">{error}</div>}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-white/80">Имя</label>
            <input type="text" name="first_name" value={formData.first_name} onChange={handleChange} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
          </div>
          <div>
            <label className="block text-white/80">Фамилия</label>
            <input type="text" name="last_name" value={formData.last_name} onChange={handleChange} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
          </div>
        </div>
        <div>
          <label className="block text-white/80">Компания</label>
          <input type="text" name="company" value={formData.company} onChange={handleChange} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-white/80">Email</label>
          <input type="email" name="email" value={formData.email} onChange={handleChange} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-white/80">Пароль</label>
          <input type="password" name="password" value={formData.password} onChange={handleChange} required minLength={6} className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-white/80">Подтвердите пароль</label>
          <input type="password" name="confirmPassword" value={formData.confirmPassword} onChange={handleChange} required className="w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <button type="submit" disabled={loading} className="w-full py-3 bg-gradient-to-r from-amber-500 to-pink-600 text-white font-bold rounded-xl hover:shadow-lg transition">
          {loading ? 'Создание...' : 'Создать аккаунт'}
        </button>
      </form>
      <p className="mt-6 text-center text-white/60">Уже есть аккаунт? <Link to="/login" className="text-amber-400 hover:underline">Войти</Link></p>
    </div>
  );
};

export default Register;