import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import App from './App.tsx'
import Dashboard from './components/Dashboard'
import ResultsPage from './components/ResultsPage'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Router>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/results/:jobId" element={
          <ResultsPage jobId={new URL(window.location.href).pathname.split('/')[2]} />
        } />
      </Routes>
    </Router>
  </React.StrictMode>,
)
