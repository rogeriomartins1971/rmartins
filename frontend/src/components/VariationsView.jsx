import React, { useState } from 'react';
import axios from 'axios';

const PROVIDER_OPTIONS = [
  { value: 'anthropic_claude', label: 'Claude (Anthropic)' },
  { value: 'openai_gpt4',      label: 'GPT-4 (OpenAI)' },
  { value: 'openai_gpt35',     label: 'GPT-3.5 (OpenAI)' },
];

export default function VariationsView({ apiUrl, faq, onUpdated, onNext }) {
  const [generating, setGenerating] = useState(false);
  const [numVariations, setNumVariations] = useState(10);
  const [provider, setProvider] = useState('anthropic_claude');
  const [error, setError] = useState('');
  const [expandedId, setExpandedId] = useState(null);

  const handleGenerate = async () => {
    setGenerating(true);
    setError('');
    try {
      await axios.post(`${apiUrl}/api/geo/faq/${faq.id}/variations`, {
        num_variations: numVariations,
        llm_provider: provider,
      });
      await onUpdated();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao gerar variações.');
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="variations-view">
      <div className="section-header">
        <div>
          <h2>Gerador de Variações</h2>
          <p className="section-desc">
            A IA cria múltiplas reformulações do seu FAQ para maximizar a cobertura
            nas respostas das LLMs.
          </p>
        </div>
        {faq.variations?.length > 0 && (
          <button className="btn btn-primary" onClick={onNext}>
            Validar →
          </button>
        )}
      </div>

      {/* Original FAQ */}
      <div className="card original-faq">
        <h4>FAQ Original</h4>
        <p className="faq-question">❓ {faq.question}</p>
        <p className="faq-answer">💡 {faq.answer}</p>
        {faq.context && <p className="faq-context">🏢 {faq.context}</p>}
      </div>

      {/* Generation controls */}
      <div className="card gen-controls">
        <h4>Configurar geração</h4>
        <div className="form-row">
          <div className="form-group">
            <label>Número de variações</label>
            <div className="range-group">
              <input
                type="range"
                min="5"
                max="50"
                step="5"
                value={numVariations}
                onChange={(e) => setNumVariations(Number(e.target.value))}
              />
              <span className="range-value">{numVariations}</span>
            </div>
          </div>
          <div className="form-group">
            <label>LLM para gerar variações</label>
            <select value={provider} onChange={(e) => setProvider(e.target.value)}>
              {PROVIDER_OPTIONS.map((p) => (
                <option key={p.value} value={p.value}>{p.label}</option>
              ))}
            </select>
          </div>
        </div>

        {error && <p className="error-msg">{error}</p>}

        <button
          className="btn btn-primary btn-lg"
          onClick={handleGenerate}
          disabled={generating}
        >
          {generating ? (
            <>
              <span className="spinner-sm"></span>
              Gerando {numVariations} variações...
            </>
          ) : (
            `✨ Gerar ${numVariations} variações`
          )}
        </button>
        {generating && (
          <p className="hint">Isso pode levar alguns segundos dependendo da LLM escolhida.</p>
        )}
      </div>

      {/* Variations list */}
      {faq.variations?.length > 0 && (
        <div className="variations-section">
          <div className="variations-header">
            <h4>{faq.variations.length} variações geradas</h4>
            <button className="btn btn-primary" onClick={onNext}>
              Próximo: Validar →
            </button>
          </div>
          <div className="variations-grid">
            {faq.variations.map((v, i) => (
              <div
                key={v.id}
                className={`variation-card ${expandedId === v.id ? 'expanded' : ''}`}
                onClick={() => setExpandedId(expandedId === v.id ? null : v.id)}
              >
                <div className="variation-number">#{i + 1}</div>
                <div className="variation-content">
                  <p className="variation-question">❓ {v.question}</p>
                  {expandedId === v.id && (
                    <p className="variation-answer">💡 {v.answer}</p>
                  )}
                  {expandedId !== v.id && (
                    <p className="variation-hint">Clique para ver a resposta</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {!faq.variations?.length && !generating && (
        <div className="empty-state">
          <span className="empty-icon">🔄</span>
          <h3>Nenhuma variação gerada ainda</h3>
          <p>Configure as opções acima e clique em "Gerar variações".</p>
        </div>
      )}
    </div>
  );
}
