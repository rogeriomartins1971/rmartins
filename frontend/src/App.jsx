import React, { useState } from 'react';
import axios from 'axios';
import AnalysisForm from './components/AnalysisForm';
import ResultsDisplay from './components/ResultsDisplay';
import './index.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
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
      setError(err.response?.data?.detail || 'Erro ao processar análise. Verifique se o backend está rodando e as API keys estão configuradas.');
      console.error('Erro:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>🏆 Brand Ranking SaaS</h1>
        <p>Analise o ranqueamento de marcas nas respostas das principais LLMs do mercado</p>
      </header>

      <div className="main-content">
        <AnalysisForm onSubmit={handleAnalysis} loading={loading} />

        <div>
          {loading && (
            <div className="card loading">
              <div className="spinner"></div>
              <p>Consultando LLMs e analisando respostas...</p>
              <p style={{ fontSize: '0.9rem', color: '#666', marginTop: '10px' }}>
                Isso pode levar alguns segundos
              </p>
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

          {!loading && !error && results && (
            <ResultsDisplay results={results} />
          )}

          {!loading && !error && !results && (
            <div className="card">
              <div className="info-box">
                <h4>💡 Dica</h4>
                <p>Preencha o formulário ao lado para começar a análise de ranqueamento de marcas.</p>
                <br />
                <h4>Exemplos de análises:</h4>
                <ul>
                  <li><strong>Carros Elétricos:</strong> Tesla vs BMW vs Nissan - "Quais as melhores marcas de carros elétricos?"</li>
                  <li><strong>Smartphones:</strong> Apple vs Samsung vs Xiaomi - "Qual o melhor smartphone de 2024?"</li>
                  <li><strong>Cloud:</strong> AWS vs Azure vs Google Cloud - "Qual a melhor plataforma de cloud computing?"</li>
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
