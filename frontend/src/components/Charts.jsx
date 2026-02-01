import React from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, BarChart, Bar, Cell } from 'recharts';

/**
 * Renders a line chart showing mood/sentiment trends over time.
 * 
 * Uses Recharts to plot sentiment scores (-1.0 to 1.0) against dates.
 * 
 * @param {Object} props
 * @param {Array<{date: string, sentiment: number}>} props.data - Array of sentiment data points.
 * @returns {JSX.Element} The rendered chart or a "No data" message.
 */
export const MoodMomentumChart = ({ data }) => {
  if (!data || data.length === 0) return <div className="no-data">No mood data yet</div>;
  
  const formattedData = data.map(d => ({
    ...d,
    date: new Date(d.date).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
  }));

  return (
    <div className="chart-container">
      <h3>Mood Momentum</h3>
      <div style={{ width: '100%', height: 150 }}>
        <ResponsiveContainer>
          <LineChart data={formattedData}>
            <XAxis dataKey="date" hide />
            <YAxis domain={[-1, 1]} hide />
            <Tooltip />
            <Line type="monotone" dataKey="sentiment" stroke="#8884d8" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};


