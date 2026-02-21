import React, { useState } from 'react';
import axios from 'axios';
import GeoAeoTool from './components/GeoAeoTool';
import AnalysisForm from './components/AnalysisForm';
import ResultsDisplay from './components/ResultsDisplay';
import './index.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export { API_URL };

function App() {
  const [activeTab, setActiveTab] = useState('geo');

  // Brand Ranking state
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalysis = async (formData) => {
    setLoading(true);
    setError(null);
    setResults(null);
    try {
      const response = await axios.post(`${API_URL}/api/analyze`, formData);
      setResults(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Erro ao processar análise. Verifique se o backend está rodando e as API keys estão configuradas.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <div className="header-brand">
            <span className="header-logo">⚡</span>
            <div>
              <h1>GEO & AEO SaaS</h1>
              <p className="header-subtitle">
                Generative Engine Optimization · Answer Engine Optimization
              </p>
            </div>
          </div>
          <nav className="tab-nav">
            <button
              className={`tab-btn ${activeTab === 'geo' ? 'active' : ''}`}
              onClick={() => setActiveTab('geo')}
            >
              🎯 Ferramenta GEO/AEO
            </button>
            <button
              className={`tab-btn ${activeTab === 'ranking' ? 'active' : ''}`}
              onClick={() => setActiveTab('ranking')}
            >
              🏆 Brand Ranking
            </button>
          </nav>
        </div>
      </header>

      <main className="main-content">
        {activeTab === 'geo' && <GeoAeoTool apiUrl={API_URL} />}

        {activeTab === 'ranking' && (
          <div className="ranking-layout">
            <AnalysisForm onSubmit={handleAnalysis} loading={loading} />
            <div>
              {loading && (
                <div className="card loading">
                  <div className="spinner"></div>
                  <p>Consultando LLMs e analisando respostas...</p>
                </div>
              )}
              {error && (
                <div className="card">
                  <div className="error-message">
                    <h3>❌ Erro</h3>
                    <p>{error}</p>
                  </div>
                </div>
              )}
              {!loading && !error && results && <ResultsDisplay results={results} />}
              {!loading && !error && !results && (
                <div className="card">
                  <div className="info-box">
                    <h4>💡 Como usar</h4>
                    <p>Preencha o formulário para analisar o ranqueamento de marcas nas LLMs.</p>
                    <br />
                    <h4>Exemplos:</h4>
                    <ul>
                      <li><strong>Carros Elétricos:</strong> Tesla vs BMW – "Quais as melhores marcas de EVs?"</li>
                      <li><strong>Cloud:</strong> AWS vs Azure – "Qual a melhor plataforma de cloud?"</li>
                    </ul>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
