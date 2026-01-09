import React, { useState } from 'react';

const AnalysisForm = ({ onSubmit, loading }) => {
  const [brand, setBrand] = useState('');
  const [competitors, setCompetitors] = useState([]);
  const [competitorInput, setCompetitorInput] = useState('');
  const [query, setQuery] = useState('');
  const [selectedProviders, setSelectedProviders] = useState([
    'openai_gpt4',
    'anthropic_claude',
    'google_gemini'
  ]);

  const providers = [
    { id: 'openai_gpt4', name: 'OpenAI GPT-4' },
    { id: 'openai_gpt35', name: 'OpenAI GPT-3.5' },
    { id: 'anthropic_claude', name: 'Anthropic Claude' },
    { id: 'google_gemini', name: 'Google Gemini' },
    { id: 'cohere_command', name: 'Cohere Command' }
  ];

  const handleAddCompetitor = (e) => {
    e.preventDefault();
    if (competitorInput.trim() && !competitors.includes(competitorInput.trim())) {
      setCompetitors([...competitors, competitorInput.trim()]);
      setCompetitorInput('');
    }
  };

  const handleRemoveCompetitor = (index) => {
    setCompetitors(competitors.filter((_, i) => i !== index));
  };

  const handleProviderToggle = (providerId) => {
    if (selectedProviders.includes(providerId)) {
      setSelectedProviders(selectedProviders.filter(p => p !== providerId));
    } else {
      setSelectedProviders([...selectedProviders, providerId]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (brand && competitors.length > 0 && query && selectedProviders.length > 0) {
      onSubmit({
        brand,
        competitors,
        query,
        llm_providers: selectedProviders
      });
    }
  };

  return (
    <div className="card">
      <h2>Configurar Análise</h2>
      <div className="info-box">
        <h4>Como funciona:</h4>
        <ul>
          <li>Defina sua marca e concorrentes</li>
          <li>Crie uma pergunta relevante para o mercado</li>
          <li>Selecione quais LLMs consultar</li>
          <li>Veja onde sua marca aparece nas respostas</li>
        </ul>
      </div>

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Sua Marca</label>
          <input
            type="text"
            value={brand}
            onChange={(e) => setBrand(e.target.value)}
            placeholder="Ex: Tesla"
            required
          />
        </div>

        <div className="form-group">
          <label>Concorrentes</label>
          <div className="tag-input-container">
            {competitors.map((competitor, index) => (
              <span key={index} className="tag">
                {competitor}
                <button type="button" onClick={() => handleRemoveCompetitor(index)}>
                  ×
                </button>
              </span>
            ))}
          </div>
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={competitorInput}
              onChange={(e) => setCompetitorInput(e.target.value)}
              placeholder="Adicionar concorrente"
              onKeyPress={(e) => e.key === 'Enter' && handleAddCompetitor(e)}
            />
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleAddCompetitor}
              style={{ width: 'auto', padding: '0 20px' }}
            >
              +
            </button>
          </div>
        </div>

        <div className="form-group">
          <label>Pergunta/Prompt</label>
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ex: Quais são as melhores empresas de carros elétricos em 2024?"
            required
          />
        </div>

        <div className="form-group">
          <label>Selecione as LLMs para Consultar</label>
          <div className="checkbox-group">
            {providers.map(provider => (
              <label key={provider.id} className="checkbox-item">
                <input
                  type="checkbox"
                  checked={selectedProviders.includes(provider.id)}
                  onChange={() => handleProviderToggle(provider.id)}
                />
                {provider.name}
              </label>
            ))}
          </div>
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          disabled={loading || !brand || competitors.length === 0 || !query || selectedProviders.length === 0}
        >
          {loading ? 'Analisando...' : 'Analisar Ranking'}
        </button>
      </form>
    </div>
  );
};

export default AnalysisForm;
