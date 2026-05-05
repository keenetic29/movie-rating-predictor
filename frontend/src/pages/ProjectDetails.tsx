import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getProjectPredictions, createPrediction } from '../api/client';
import { PredictionLog, MovieData } from '../types';
import MovieForm from '../components/MovieForm';
import RatingChart from '../components/RatingChart';
import PredictionList from '../components/PredictionList';

const ProjectDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [predictions, setPredictions] = useState<PredictionLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [predictionLoading, setPredictionLoading] = useState(false);
  const [lastRating, setLastRating] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState<'new' | 'history'>('new');
  const [error, setError] = useState('');

  const fetchPredictions = async () => {
    if (!id) return;
    try {
      const res = await getProjectPredictions(parseInt(id));
      setPredictions(res.data);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Ошибка загрузки истории');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPredictions();
  }, [id]);

  const handlePrediction = async (movieData: MovieData) => {
    if (!id) return;
    setPredictionLoading(true);
    setLastRating(null);
    try {
      const res = await createPrediction(parseInt(id), movieData);
      setLastRating(res.data.rating);
      // Refresh history after short delay
      await fetchPredictions();
      // Optional: auto-switch to history tab after prediction? Not required, but user can see result.
    } catch (err: any) {
      alert(err.response?.data?.error || 'Ошибка прогнозирования');
    } finally {
      setPredictionLoading(false);
    }
  };

  const handlePointClick = (pred: PredictionLog) => {
    // Можно показать детали в модалке, для простоты alert
    try {
      const movie = JSON.parse(pred.input_data);
      alert(`Детали прогноза #${pred.id}:\n${movie.title}\nРейтинг: ${pred.rating}`);
    } catch {
      alert(`Прогноз от ${new Date(pred.created_at).toLocaleString()}\nРейтинг: ${pred.rating}`);
    }
  };

  if (loading) return <div className="text-white">Загрузка проекта...</div>;

  return (
    <div>
      <div className="mb-4">
        <Link to="/dashboard" className="text-amber-400 hover:underline">&larr; Все проекты</Link>
      </div>

      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-white">Проект</h1>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-white/20 mb-8">
        <button
          onClick={() => setActiveTab('new')}
          className={`px-6 py-2 text-lg font-medium transition ${activeTab === 'new' ? 'text-amber-400 border-b-2 border-amber-400' : 'text-white/60 hover:text-white'}`}
        >
          Новый прогноз
        </button>
        <button
          onClick={() => setActiveTab('history')}
          className={`px-6 py-2 text-lg font-medium transition ${activeTab === 'history' ? 'text-amber-400 border-b-2 border-amber-400' : 'text-white/60 hover:text-white'}`}
        >
          История ({predictions.length})
        </button>
      </div>

      {error && <div className="bg-red-500/20 text-red-200 p-3 rounded mb-4">{error}</div>}

      {activeTab === 'new' && (
        <div className="space-y-6">
          {lastRating !== null && (
            <div className="card p-6 text-center animate-pulse">
              <p className="text-white/80 text-lg">Прогнозируемый рейтинг IMDB</p>
              <p className="text-6xl font-bold bg-gradient-to-r from-amber-400 to-pink-500 bg-clip-text text-transparent mt-2">{lastRating.toFixed(1)}</p>
              <p className="text-white/60">/ 10.0</p>
            </div>
          )}
          <MovieForm onSubmit={handlePrediction} loading={predictionLoading} />
        </div>
      )}

      {activeTab === 'history' && (
        <div className="space-y-8">
          {predictions.length === 0 ? (
            <div className="card p-12 text-center">
              <p className="text-white/60">Пока нет прогнозов для этого проекта. Создайте первый прогноз, чтобы начать.</p>
            </div>
          ) : (
            <>
              <div className="card p-5">
                <h3 className="text-xl font-semibold text-white mb-2">График изменения рейтинга</h3>
                <RatingChart predictions={predictions} onPointClick={handlePointClick} />
                <p className="text-xs text-white/40 mt-4 text-center">Нажмите на точку графика для деталей прогноза</p>
              </div>
              <div className="card p-5">
                <h3 className="text-xl font-semibold text-white mb-4">Все прогнозы</h3>
                <PredictionList predictions={predictions} />
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default ProjectDetails;