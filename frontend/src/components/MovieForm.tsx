import React, { useState } from 'react';
import { MovieData } from '../types';

interface MovieFormProps {
  onSubmit: (data: MovieData) => Promise<void>;
  loading: boolean;
}

const initialMovieData: MovieData = {
  title: '',
  description: '',
  directors: '',
  writers: '',
  stars: '',
  genres: '',
  budget: 0,
  runtime_raw: '',
  release_date: '',
  countries_origin: '',
  languages: 'English',
  mpa_rating: '',
  production_company: '',
};

const MovieForm: React.FC<MovieFormProps> = ({ onSubmit, loading }) => {
  const [formData, setFormData] = useState<MovieData>(initialMovieData);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'budget' ? (value === '' ? 0 : parseInt(value)) : value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await onSubmit(formData);
    // не сбрасываем форму, чтобы можно было быстро скорректировать
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div>
          <label className="block text-sm font-medium text-white/80">Название фильма</label>
          <input type="text" name="title" value={formData.title} onChange={handleChange} required className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">MPA Рейтинг</label>
          <input type="text" name="mpa_rating" value={formData.mpa_rating} onChange={handleChange} placeholder="PG-13" className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-white/80">Описание</label>
          <textarea name="description" value={formData.description} onChange={handleChange} rows={3} className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Режиссеры</label>
          <input type="text" name="directors" value={formData.directors} onChange={handleChange} required className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Сценаристы</label>
          <input type="text" name="writers" value={formData.writers} onChange={handleChange} className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Главные актеры</label>
          <input type="text" name="stars" value={formData.stars} onChange={handleChange} required className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Жанры</label>
          <input type="text" name="genres" value={formData.genres} onChange={handleChange} required className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Страны производства</label>
          <input type="text" name="countries_origin" value={formData.countries_origin} onChange={handleChange} className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Языки</label>
          <input type="text" name="languages" value={formData.languages} onChange={handleChange} className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Продолжительность (мин) – 1h 48m</label>
          <input type="text" name="runtime_raw" value={formData.runtime_raw} onChange={handleChange} placeholder="2h 15m" className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Бюджет ($ млн)</label>
          <input type="number" name="budget" value={formData.budget} onChange={handleChange} className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Дата релиза (ГГГГ-ММ-ДД)</label>
          <input type="text" name="release_date" value={formData.release_date} onChange={handleChange} placeholder="2024-07-19" className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
        <div>
          <label className="block text-sm font-medium text-white/80">Кинокомпания</label>
          <input type="text" name="production_company" value={formData.production_company} onChange={handleChange} className="mt-1 w-full bg-white/10 border border-white/20 rounded-lg p-2 text-white" />
        </div>
      </div>
      <button type="submit" disabled={loading} className="w-full md:w-auto px-8 py-3 bg-gradient-to-r from-amber-500 to-pink-600 text-white font-bold rounded-xl hover:shadow-lg transition disabled:opacity-50">
        {loading ? 'Прогнозирование...' : 'Получить прогноз'}
      </button>
    </form>
  );
};

export default MovieForm;