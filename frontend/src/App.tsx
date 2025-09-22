import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import Setup from './components/Setup';
import Header from './components/Header';
import { AppProvider } from './context/AppContext';
import './App.css';

function App() {
  const [isSetupComplete, setIsSetupComplete] = useState(false);

  useEffect(() => {
    // Check if setup is complete by looking for API keys
    const hasApiKey = localStorage.getItem('openai_api_key') || 
                     localStorage.getItem('google_api_key') || 
                     localStorage.getItem('anthropic_api_key');
    setIsSetupComplete(!!hasApiKey);
  }, []);

  return (
    <AppProvider>
      <Router>
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
          <Header />
          <main className="container mx-auto px-4 py-8">
            <Routes>
              <Route 
                path="/" 
                element={isSetupComplete ? <Dashboard /> : <Setup />} 
              />
              <Route path="/setup" element={<Setup />} />
              <Route path="/dashboard" element={<Dashboard />} />
            </Routes>
          </main>
        </div>
      </Router>
    </AppProvider>
  );
}

export default App;
