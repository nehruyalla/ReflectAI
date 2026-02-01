import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Brain, ArrowLeft, Calendar, Share2, Printer } from 'lucide-react';
import ThemeToggle from './ThemeToggle';

/**
 * Entry Detail Page Component.
 * 
 * Fetches and displays a specific past journal entry by ID.
 * Shows:
 * - Date and Time
 * - Title and Summary
 * - Original User Content
 * - AI Reflection
 */
export default function EntryDetail() {
    const { id } = useParams();
    const [entry, setEntry] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        /**
         * Fetches entry data from API.
         */
        const fetchEntry = async () => {
            try {
                const res = await fetch(`/api/entries/${id}`);
                if (!res.ok) throw new Error("Entry not found");
                const data = await res.json();
                setEntry(data);
            } catch (e) {
                setError(e.message);
            } finally {
                setLoading(false);
            }
        };
        fetchEntry();
    }, [id]);

    if (loading) {
        return (
            <div className="editor-page loading-state">
                <div className="spinner"></div>
            </div>
        );
    }

    if (error || !entry) {
        return (
            <div className="editor-page error-state">
                <h2>Entry not found</h2>
                <Link to="/" className="btn-primary">Return Home</Link>
            </div>
        );
    }

    return (
        <div className="editor-page">
            <header className="editor-header">
                <div className="header-left">
                    <Link to="/" className="icon-btn" title="Back">
                        <ArrowLeft size={20} />
                    </Link>
                    <div className="brand">
                        <Brain className="icon" /> <span>Reflect</span>
                    </div>
                </div>

                <div className="header-right">
                    <ThemeToggle />
                </div>
            </header>

            <main className="zen-workspace centered-workspace">
                <div className="date-display-centered">
                    <Calendar size={14} style={{ marginBottom: '-2px', marginRight: '6px' }} />
                    {new Date(entry.date).toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })}
                    <span style={{ margin: '0 8px', opacity: 0.5 }}>•</span>
                    {new Date(entry.date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>

                <div className="conversation-flow read-only">
                    {entry.title && (
                        <div className="entry-detail-title">
                            <h1>{entry.title}</h1>
                        </div>
                    )}

                    {entry.ai_summary && (
                        <div className="entry-detail-summary">
                            <strong>Goal:</strong> {entry.ai_summary}
                        </div>
                    )}

                    <div className="divider"></div>

                    <div className="interaction-block user-block">
                        <div className="block-content">
                            {entry.content}
                        </div>
                    </div>

                    {entry.reflection && (
                        <div className="interaction-block ai-block">
                            <div className="block-content">
                                {entry.reflection}
                            </div>
                            <div className="block-actions">
                                <button className="action-btn" title="Share"><Share2 size={16} /></button>
                                <button className="action-btn" title="Print" onClick={() => window.print()}><Printer size={16} /></button>
                            </div>
                        </div>
                    )}
                </div>
            </main>
        </div>
    );
}
