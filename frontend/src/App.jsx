import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Home from './components/Home';
import Editor from './components/Editor';
import EntryDetail from './components/EntryDetail';

/**
 * Main Application Component.
 * 
 * Defines the client-side routing structure using React Router.
 * 
 * Routes:
 * - / : Home Dashboard (Streak, Daily Question, Recent Entries)
 * - /app : Journal Editor (Chat-based interface)
 * - /entry/:id : Detailed view of a past journal entry
 * 
 * @returns {JSX.Element} The routed application tree.
 */
function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/app" element={<Editor />} />
      <Route path="/entry/:id" element={<EntryDetail />} />
    </Routes>
  );
}

export default App;

