/**
 * @fileoverview Main entry point for the React application.
 * 
 * Bootstraps the app with:
 * - StrictMode for development checks
 * - BrowserRouter for routing
 * - ThemeProvider for global theme context
 */
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import './index.css'
import App from './App.jsx'
import { ThemeProvider } from './context/ThemeContext'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <ThemeProvider>
        <App />
      </ThemeProvider>
    </BrowserRouter>
  </StrictMode>,
)
