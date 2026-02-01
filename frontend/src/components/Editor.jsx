
import React, { useState, useEffect, useRef } from 'react';
import { Download, Brain, Sparkles, Home as HomeIcon, Play, Copy, Share2, Send } from 'lucide-react';
import { MoodMomentumChart } from './Charts';
import Transcription from './Transcription';
import ThemeToggle from './ThemeToggle';
import { Link, useLocation } from 'react-router-dom';

/**
 * Editor Page Component.
 * 
 * Provides a chat-like interface for journaling.
 * Allows users to:
 * - Write journal entries
 * - Receive AI reflections and analysis
 * - View sentiment history
 * - Use voice transcription
 */
export default function Editor() {
  const location = useLocation();
  const initialPrompt = location.state?.prompt || "What's on your mind?";

  // State mgmt
  const [blocks, setBlocks] = useState([]);
  const [currentInput, setCurrentInput] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [sentimentHistory, setSentimentHistory] = useState([]);

  const textareaRef = useRef(null);
  const bottomRef = useRef(null);

  /**
   * Effect: Auto-scroll to bottom when new content is added.
   */
  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [blocks, isAnalyzing]);

  useEffect(() => {
    fetchStats();
  }, []);

  /**
   * Fetches latest sentiment analytics from the backend.
   */
  const fetchStats = async () => {
    try {
      const sRes = await fetch('/api/analytics/sentiment');
      const sData = await sRes.json();
      setSentimentHistory(sData);
    } catch (e) {
      console.error("Failed to fetch stats", e);
    }
  };

  /**
   * Handles keyboard shortcuts (Ctrl/Meta + Enter to submit).
   * @param {KeyboardEvent} e 
   */
  const handleKeyDown = async (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      submitEntry();
    }
  };

  /**
   * Submits a journal entry for analysis.
   * 1. Adds user message to the UI.
   * 2. Sends content to backend `/api/entries/analyze`.
   * 3. Appends AI response block.
   * 
   * @param {string} [textOverride] - Optional text to submit (e.g. for follow-up buttons).
   */
  const submitEntry = async (textOverride = null) => {
    const textToSubmit = typeof textOverride === 'string' ? textOverride : currentInput;
    if (!textToSubmit.trim()) return;
    
    // Add User Block
    const userBlock = {
      id: Date.now(), 
      type: 'user', 
      content: textToSubmit
    };
    
    setBlocks(prev => [...prev, userBlock]);
    
    if (!textOverride) setCurrentInput(''); 
    setIsAnalyzing(true);

    try {
      // Call API
      const res = await fetch('/api/entries/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: textToSubmit })
      });
      const data = await res.json();
      
      // Add AI Block
      const aiBlock = {
        id: Date.now() + 1,
        type: 'ai',
        content: data.reflection,
        sentiment: data.sentiment
      };
      setBlocks(prev => [...prev, aiBlock]);
      
      // Refresh stats
      fetchStats();
    } catch (e) {
      console.error(e);
      alert("Analysis failed. Is the backend running?");
    } finally {
      setIsAnalyzing(false);
    }
  };

  /**
   * Appends transcribed text to the current input.
   * @param {string} text - Transcribed text.
   */
  const handleTranscription = (text) => {
    setCurrentInput(prev => (prev ? prev + " " + text : text));
  };

  const FOLLOW_UP_OPTIONS = [
    "Suggest some ideas.",
    "Help me think through this.",
    "Analyze further.",
    "Offer different perspective.",
    "Suggest next steps."
  ];

  const handleExport = () => {
    window.location.href = "/api/export/csv";
  };
  
  return (
    <div className="editor-page">
      {/* Top Header */}
      <header className="editor-header">
         <div className="header-left">
            <div className="brand">
              <div className="brand-icon-leaf" style={{width: '24px', height: '24px'}}></div> 
              <div><span className="brand-r" style={{fontSize: '1.4rem'}}>R</span><span>eflect</span></div>
            </div>
         </div>
         
         <div className="header-right">
             <ThemeToggle />
             <Link to="/" className="icon-btn" title="Back to Home">
                <HomeIcon size={20} />
             </Link>
         </div>
      </header>

      {/* Main Content */}
      <main className="zen-workspace centered-workspace">
        <div className="date-display-centered">
             {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}
        </div>

        <div className="conversation-flow">
            {blocks.length === 0 && (
                <div className="empty-prompt">{initialPrompt}</div>
            )}
            
            {blocks.map((block, index) => (
                <div key={block.id} className={`interaction-block ${block.type}-block`}>
                    <div className="block-content">
                        {block.content}
                    </div>
                    {block.type === 'ai' && (
                        <>
                            <div className="block-actions">
                                 <button className="action-btn" title="Listen"><Play size={16}/></button>
                                 <button className="action-btn" title="Copy"><Copy size={16}/></button>
                                 <button className="action-btn" title="Share"><Share2 size={16}/></button>
                            </div>
                            {/* Render Follow-up Buttons only for the last AI block */}
                            {index === blocks.length - 1 && !isAnalyzing && (
                                <div className="follow-up-container">
                                    {FOLLOW_UP_OPTIONS.map((opt, i) => (
                                        <button 
                                            key={i} 
                                            className="follow-up-btn"
                                            onClick={() => submitEntry(opt)}
                                        >
                                            {opt}
                                        </button>
                                    ))}
                                </div>
                            )}
                        </>
                    )}
                </div>
            ))}
            
            {isAnalyzing && (
                 <div className="interaction-block ai-block analyzing">
                    <Sparkles size={16} className="animate-spin" /> Deepening connection...
                 </div>
            )}

            {/* Input Area - Inline */}
            <div className="input-area inline-input">
                 <textarea
                    ref={textareaRef}
                    className="zen-input"
                    placeholder="Write..."
                    value={currentInput}
                    onChange={(e) => setCurrentInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    rows={1}
                    autoFocus
                    style={{ height: 'auto', minHeight: '24px'}}
                    onInput={(e) => {
                        e.target.style.height = "auto";
                        e.target.style.height = e.target.scrollHeight + "px";
                    }}
                 />
                 <div className="input-controls">
                    <Transcription onTranscription={handleTranscription} />
                    <div className="right-controls">
                        <span className="hint-text">Ctrl+Enter to send</span>
                        <button className="send-btn" onClick={() => submitEntry()} title="Send">
                            <Send size={18} />
                        </button>
                    </div>
                 </div>
            </div>

            <div ref={bottomRef} />
        </div>
      </main>
    </div>
  );
}
