import React, { useState, useEffect } from 'react';
import { Sparkles, Edit3, Flame, HelpCircle, User, ChevronRight, BookOpen, Brain, Palette } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import ThemeToggle from './ThemeToggle';
import JourneyStrip from './JourneyStrip';
import UserProfileModal from './UserProfileModal';
import { useTheme } from '../context/ThemeContext';

const DAYS = ['S', 'M', 'T', 'W', 'T', 'F', 'S'];
const THEME_COLORS = [
    { color: '#fb923c', name: 'Energetic' }, // Mood Energetic
    { color: '#3b82f6', name: 'Calm' },      // Mood Calm
    { color: '#22c55e', name: 'Growth' },    // Mood Growth
    { color: '#ef4444', name: 'Passion' },   // Mood Passion
    { color: '#a855f7', name: 'Creative' },  // Mood Creative
    { color: '#06b6d4', name: 'Balance' }    // Mood Balance
];

/**
 * Home Dashboard Component.
 * 
 * Displays the main dashboard including:
 * - Current Date & Streak
 * - Question of the Day (QOTD)
 * - Journey Strip (visual history)
 * - Recent thoughts list
 * - Theme picker and User profile access
 * 
 * Fetches initial data from `/api/home` and `/api/profile`.
 */
export default function Home() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  
  const { accentColor, setAccentColor } = useTheme();
  const [showThemePicker, setShowThemePicker] = useState(false);
  
  const [showProfile, setShowProfile] = useState(false);
  const [profileData, setProfileData] = useState(null);

  const navigate = useNavigate();

  useEffect(() => {
    // Fetch home data
    const fetchHome = fetch('/api/home').then(res => res.json());
    // Fetch profile
    const fetchProfile = fetch('/api/profile').then(res => res.json());

    Promise.all([fetchHome, fetchProfile])
      .then(([homeData, profileRes]) => {
        setData(homeData);
        setProfileData(profileRes.exists ? profileRes : null);
        setLoading(false);
        
        // Auto-show modal if no profile exists
        if (!profileRes.exists) {
            setShowProfile(true);
        }
      })
      .catch(err => {
        console.error("Failed to load initial data", err);
        setLoading(false);
      });
  }, []);

  /**
   * Handles saving updated user profile data.
   * 
   * @param {Object} formData - The updated profile data.
   */
  const handleSaveProfile = async (formData) => {
    try {
        const res = await fetch('/api/profile', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        const updated = await res.json();
        setProfileData(updated);
        setShowProfile(false);
    } catch (e) {
        console.error("Failed to save profile", e);
    }
  };

  /**
   * Formats the current date for display.
   * @returns {string} Formatted date (e.g. "Saturday, Jan 31st")
   */
  const formatDate = () => {
    const d = new Date();
    const options = { weekday: 'long', month: 'short', day: 'numeric' };
    return d.toLocaleDateString('en-US', options);
  };

  const getDayIndex = () => new Date().getDay();

  if (loading) {
    return (
      <div className="home-loading">
         <div className="brand-icon-leaf"></div>
         <div>Loading your space...</div>
      </div>
    );
  }

  // Fallback if API fails
  const streak = data?.streak || 0;
  const question = data?.daily_question || "What is on your mind today?";
  const recentEntries = data?.recent_entries || [];

  return (
    <div className="home-container" onClick={() => setShowThemePicker(false)}>
      <UserProfileModal 
         isOpen={showProfile} 
         onClose={() => setShowProfile(false)}
         initialData={profileData}
         onSave={handleSaveProfile}
      />

      {/* Header */}
      <header className="home-header">
        <div className="brand-section">
          <div className="brand-icon-leaf"></div>
          <h1><span className="brand-r">R</span>eflect</h1>
        </div>
        <div className="actions">
          <ThemeToggle />
          <button className="icon-btn" onClick={() => navigate('/app')} title="Write">
            <Edit3 size={20} />
          </button>
          
          {/* Theme Picker */}
          <div className="theme-picker-container" onClick={e => e.stopPropagation()} style={{position:'relative'}}>
              <button 
                className="icon-btn" 
                title="Theme Mood" 
                onClick={() => setShowThemePicker(!showThemePicker)}
              >
                <Palette size={20} />
              </button>
              
              {showThemePicker && (
                  <div className="theme-dropdown" style={{
                      position: 'absolute',
                      top: '120%',
                      right: 0,
                      background: 'var(--bg-panel)',
                      border: '1px solid var(--border)',
                      padding: '12px',
                      borderRadius: '12px',
                      boxShadow: '0 4px 20px rgba(0,0,0,0.3)',
                      display: 'grid',
                      gridTemplateColumns: 'repeat(3, 1fr)',
                      gap: '8px',
                      zIndex: 100,
                      width: '140px'
                  }}>
                      {THEME_COLORS.map(t => (
                          <div 
                            key={t.name}
                            onClick={() => setAccentColor(t.color)}
                            title={t.name}
                            style={{
                                width: '32px',
                                height: '32px',
                                borderRadius: '50%',
                                background: t.color,
                                cursor: 'pointer',
                                border: accentColor === t.color ? '2px solid var(--text-main)' : '2px solid transparent',
                                transition: 'all 0.2s'
                            }}
                          />
                      ))}
                  </div>
              )}
          </div>

          <button className="icon-btn" title="Profile" onClick={() => setShowProfile(true)}>
            <User size={20} />
          </button>
        </div>
      </header>
      
      <div className="home-content">
        {/* Date & Streak */}
        <section className="date-streak-section">
          <div className="date-streak-header">
             <h2>{formatDate()}</h2>
             <div className="streak-display">
                <span className="label">Streak</span>
                <div className="count">
                    <Flame size={20} className="flame-icon" fill="currentColor" />
                    <span>{streak}</span>
                </div>
             </div>
          </div>
          
          <div className="timeline">
            {DAYS.map((day, idx) => (
                <div key={idx} className={`day-bubble ${idx === getDayIndex() ? 'active' : ''}`}>
                    {day}
                </div>
            ))}
          </div>
        </section>

        <hr className="divider" />

        {/* Question of the Day */}
        <section className="qotd-section">
            <h3>Question of the day</h3>
            <div className="qotd-card">
                <p>"{question}"</p>
                <div className="qotd-actions">
                    <button className="btn-outline" onClick={() => navigate('/app', { state: { prompt: question } })}>
                         <HelpCircle size={16} /> See question
                    </button>
                    <button className="btn-primary" onClick={() => navigate('/app')}>
                        <Edit3 size={16} /> Write your thoughts
                    </button>
                </div>
            </div>
        </section>

        {/* Journey So Far */}
        {data?.journey && data.journey.length > 0 && (
            <JourneyStrip entries={data.journey} />
        )}

        {/* My Thoughts */}
        <section className="my-thoughts-section">
            <div className="section-header">
                <h3>My Thoughts <span className="badge">{recentEntries.length} entries</span></h3>
            </div>
            
            <div className="entries-list">
                {recentEntries.length === 0 ? (
                    <div className="empty-state">No entries yet. Start writing!</div>
                ) : (
                    recentEntries.map(entry => (
                        <div 
                            key={entry.id} 
                            className="entry-card" 
                            onClick={() => navigate(`/entry/${entry.id}`)}
                            style={{ cursor: 'pointer' }}
                        >
                            <div className="entry-meta">
                                <span className="time">{new Date(entry.date).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                            </div>
                            <div className="entry-content">
                                <div className="entry-title">{entry.title}</div>
                                <div className="entry-summary">
                                    {entry.summary}
                                </div>
                            </div>
                            <button className="more-btn"><ChevronRight size={16}/></button>
                        </div>
                    ))
                )}
            </div>
        </section>
      </div>
    </div>
  );
}
