import React, { useState } from 'react';
import { Zap, Activity, Quote, X } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

/**
 * Journey Strip Component.
 * 
 * Visualizes the last 7 days of entries as interactive "pills".
 * Displays mood emojis and wellness metrics (energy, stress) for each day.
 * Clicking a day reveals detailed insights in an overlay card.
 * 
 * @param {Object} props
 * @param {Array} props.entries - List of recent journal entries.
 */
export default function JourneyStrip({ entries }) {
  const [selectedEntry, setSelectedEntry] = useState(null);
  const navigate = useNavigate();

  // Generate last 7 days entries (filling gaps)
  const days = [];
  const today = new Date();
  
  for (let i = 6; i >= 0; i--) {
    const d = new Date(today);
    d.setDate(today.getDate() - i);
    days.push(d);
  }

  /**
   * Helper: Finds an entry matching a specific date.
   * @param {Date} dateObj 
   * @returns {Object|undefined} The matching entry or undefined.
   */
  const getEntryForDate = (dateObj) => {
    return entries.find(e => {
        const eDate = new Date(e.date);
        return eDate.getDate() === dateObj.getDate() && 
               eDate.getMonth() === dateObj.getMonth() && 
               eDate.getFullYear() === dateObj.getFullYear();
    });
  };

  /**
   * Helper: Determines the emoji based on sentiment score.
   * @param {number} sentiment 
   * @returns {string} Emoji character.
   */
  const getMoodEmoji = (sentiment) => {
    if (sentiment >= 0.5) return "😄";
    if (sentiment >= 0.1) return "🙂";
    if (sentiment >= -0.1) return "😐";
    if (sentiment >= -0.5) return "😕";
    return "😔";
  };

  return (
    <div className="journey-container">
        <h3>Journey so far</h3>
        <div className="journey-strip">
            {days.map((dateObj, index) => {
                const entry = getEntryForDate(dateObj);
                
                return (
                 <div 
                    key={index} 
                    className={`day-pill ${selectedEntry?.id === entry?.id && entry ? 'active' : ''} ${!entry ? 'empty' : ''}`}
                    onClick={() => entry && setSelectedEntry(selectedEntry?.id === entry.id ? null : entry)}
                    style={{ cursor: entry ? 'pointer' : 'default', opacity: entry ? 1 : 0.5 }}
                >
                    <span className="day-label">
                        {dateObj.toLocaleDateString('en-US', { weekday: 'narrow' })}
                    </span>
                    
                    {entry ? (
                        <>
                            <span className="mood-emoji">{getMoodEmoji(entry.sentiment)}</span>
                            <div className="metrics-dots">
                                <div className="metric-dot energy" style={{ opacity: (entry.energy_level || 5)/10 }}>
                                    <Zap size={8} fill="currentColor" />
                                </div>
                                <div className="metric-dot stress" style={{ opacity: (entry.stress_level || 5)/10 }}>
                                     <Activity size={8} />
                                </div>
                            </div>
                        </>
                    ) : (
                        <div className="no-entry-dot"></div>
                    )}
                </div>
               );
            })}
        </div>

        {selectedEntry && (
            <div className="journey-card-overlay">
                <div className="journey-card">
                    <button className="close-btn" onClick={() => setSelectedEntry(null)}>
                        <X size={16} />
                    </button>
                    
                    <div className="card-header">
                        <h4>{new Date(selectedEntry.date).toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}</h4>
                        <button className="view-btn" onClick={() => navigate(`/entry/${selectedEntry.id}`)}>View Entry</button>
                    </div>

                    <div className="card-stats">
                        <div className="stat-item">
                            <span className="label">Energy</span>
                            <div className="bar-container">
                                <div className="bar energy-bar" style={{ width: `${(selectedEntry.energy_level || 5) * 10}%` }}></div>
                            </div>
                        </div>
                        <div className="stat-item">
                            <span className="label">Stress</span>
                            <div className="bar-container">
                                <div className="bar stress-bar" style={{ width: `${(selectedEntry.stress_level || 5) * 10}%` }}></div>
                            </div>
                        </div>
                    </div>

                    <div className="card-content">
                        {selectedEntry.what_helped && (
                            <div className="insight-section">
                                <span className="icon">🌱</span>
                                <div className="text">
                                    <strong>What helped:</strong> {selectedEntry.what_helped}
                                </div>
                            </div>
                        )}
                        
                        {selectedEntry.entry_quote && (
                            <div className="quote-section">
                                <Quote size={14} className="quote-icon" />
                                <em>"{selectedEntry.entry_quote}"</em>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        )}
    </div>
  );
}
