import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { PredictionLog } from '../types';

interface RatingChartProps {
  predictions: PredictionLog[];
  onPointClick?: (prediction: PredictionLog) => void;
}

const RatingChart: React.FC<RatingChartProps> = ({ predictions, onPointClick }) => {
  if (predictions.length === 0) {
    return <div className="text-white/60 text-center py-10">Нет прогнозов для отображения</div>;
  }

  // Sort by created_at asc for line
  const sorted = [...predictions].sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime());
  const data = sorted.map((p, idx) => ({
    name: `#${idx+1}`,
    rating: p.rating,
    fullDate: new Date(p.created_at).toLocaleString(),
    id: p.id,
    prediction: p,
  }));

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const point = payload[0].payload;
      return (
        <div className="bg-black/80 backdrop-blur p-3 rounded-xl border border-white/20 text-white text-sm">
          <p className="font-bold">Рейтинг: {point.rating.toFixed(1)}</p>
          <p className="text-white/60">{point.fullDate}</p>
          <button
            onClick={() => onPointClick && onPointClick(point.prediction)}
            className="mt-2 text-xs bg-purple-600 px-2 py-1 rounded hover:bg-purple-700"
          >
            Детали прогноза
          </button>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="w-full h-80 mt-4">
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#ffffff30" />
          <XAxis dataKey="name" stroke="#ccc" />
          <YAxis domain={[0, 10]} stroke="#ccc" />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
          <Line type="monotone" dataKey="rating" stroke="#f97316" strokeWidth={3} dot={{ r: 6, fill: '#f97316' }} activeDot={{ r: 8 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default RatingChart;