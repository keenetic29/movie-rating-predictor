import React from 'react';
import { PredictionLog, MovieData } from '../types';

const PredictionList: React.FC<{ predictions: PredictionLog[] }> = ({ predictions }) => {
  if (predictions.length === 0) return null;
  return (
    <div className="space-y-3">
      {predictions.map(p => {
        let movieData: MovieData | null = null;
        try { movieData = JSON.parse(p.input_data); } catch(e) {}
        return (
          <div key={p.id} className="border-l-4 border-amber-500 bg-white/5 p-4 rounded-lg">
            <div className="flex justify-between items-start">
              <div>
                <p className="font-semibold text-white">{movieData?.title || 'Без названия'}</p>
                <p className="text-sm text-white/60">{new Date(p.created_at).toLocaleString()}</p>
              </div>
              <div className="text-right">
                <span className="text-2xl font-bold text-amber-400">{p.rating.toFixed(1)}</span>
                <span className="text-white/60">/10</span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};
export default PredictionList;