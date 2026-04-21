import React, { useState } from 'react';
import axios from 'axios';

const PROVIDER_OPTIONS = [
  { value: 'anthropic_claude', label: 'Claude' },
  { value: 'openai_gpt4',      label: 'GPT-4' },
  { value: 'openai_gpt35',     label: 'GPT-3.5' },
  { value: 'google_gemini',    label: 'Gemini' },
];

function ScoreBadge({ score }) {
  const pct = Math.round(score * 100);
  const cls = pct >= 70 ? 'score-high' : pct >= 40 ? 'score-mid' : 'score-low';
  return <span className={`score-badge ${cls}`}>{pct}%</span>;
}

function ImprovementBadge({ value }) {
  const pct = Math.round(value * 100);
  const positive = pct > 0;
  return (
    <span className={`improvement-badge ${positive ? 'positive' : 'neutral'}`}>
      {positive ? '+' : ''}{pct}% com contexto
    </span>
  );
}

export default function ValidationView({ apiUrl, faq, onNext }) {
  const [selectedProviders, setSelectedProviders] = useState(['anthropic_claude']);
  const [validating, setValidating] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('without');

  const toggleProvider = (val) => {
    setSelectedProviders((prev) =>
      prev.includes(val) ? prev.filter((p) => p !== val) : [...prev, val]
    );
  };

  const handleValidate = async () => {
    if (!selectedProviders.length) {
      setError('Selecione pelo menos uma LLM.');
      return;
    }
    setValidating(true);
    setError('');
    setResult(null);
    try {
      const res = await axios.post(`${apiUrl}/api/geo/faq/${faq.id}/validate`, {
        llm_providers: selectedProviders,
      });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao validar FAQ.');
    } finally {
      setValidating(false);
    }
  };

  const renderResults = (results) => (
    <div className="validation-results">
      {results.map((r, i) => (
        <div key={i} className="validation-item">
          <div className="validation-item-header">
            <span className="provider-tag">{r.provider}</span>
            <ScoreBadge score={r.relevance_score} />
            <span className={`bool-badge ${r.mentions_key_info ? 'yes' : 'no'}`}>
              {r.mentions_key_info ? '✓ Menciona' : '✗ Não menciona'}
            </span>
            <span className="time-tag">{r.response_time}s</span>
          </div>
          <p className="validation-question">
            <strong>Pergunta:</strong> {r.question_asked}
          </p>
          <div className="validation-response">
            <strong>Resposta da LLM:</strong>
            <p>{r.response_text}</p>
          </div>
        </div>
      ))}
    </div>
  );

  return (
    <div className="validation-view">
      <div className="section-header">
        <div>
          <h2>Validação GEO/AEO</h2>
          <p className="section-desc">
            Testa se as LLMs respondem corretamente às perguntas, com e sem
            injeção de contexto (seus FAQs como system prompt).
          </p>
        </div>
        {result && (
          <button className="btn btn-primary" onClick={onNext}>
            Exportar →
          </button>
        )}
      </div>

      {/* Controls */}
      <div className="card">
        <h4>Selecionar LLMs para testar</h4>
        <div className="provider-pills">
          {PROVIDER_OPTIONS.map((p) => (
            <button
              key={p.value}
              className={`provider-pill ${selectedProviders.includes(p.value) ? 'active' : ''}`}
              onClick={() => toggleProvider(p.value)}
            >
              {p.label}
            </button>
          ))}
        </div>
        {error && <p className="error-msg">{error}</p>}
        <button
          className="btn btn-primary btn-lg"
          onClick={handleValidate}
          disabled={validating}
        >
          {validating ? (
            <>
              <span className="spinner-sm"></span>
              Validando...
            </>
          ) : (
            '🔍 Iniciar validação'
          )}
        </button>
        {validating && (
          <p className="hint">
            Testando com e sem contexto em paralelo. Pode demorar alguns segundos.
          </p>
        )}
      </div>

      {/* Results */}
      {result && (
        <>
          {/* Summary */}
          <div className="validation-summary card">
            <h4>Resumo</h4>
            <div className="summary-pills">
              <div className="summary-pill">
                <span className="pill-label">Score com contexto</span>
                <ScoreBadge score={result.overall_score} />
              </div>
              <div className="summary-pill">
                <span className="pill-label">Melhoria</span>
                <ImprovementBadge value={result.improvement_with_context} />
              </div>
              <div className="summary-pill">
                <span className="pill-label">Testes realizados</span>
                <span className="pill-value">
                  {result.results_with_context.length + result.results_without_context.length}
                </span>
              </div>
            </div>
          </div>

          {/* Tabs */}
          <div className="result-tabs">
            <button
              className={`result-tab ${activeTab === 'without' ? 'active' : ''}`}
              onClick={() => setActiveTab('without')}
            >
              Sem contexto ({result.results_without_context.length})
            </button>
            <button
              className={`result-tab ${activeTab === 'with' ? 'active' : ''}`}
              onClick={() => setActiveTab('with')}
            >
              Com contexto ({result.results_with_context.length})
            </button>
          </div>

          <div className="card">
            {activeTab === 'without'
              ? renderResults(result.results_without_context)
              : renderResults(result.results_with_context)}
          </div>

          <div className="card next-step-hint">
            <p>
              A injeção de contexto melhora as respostas das LLMs imediatamente.
              Para uma solução permanente, exporte os dados como dataset de fine-tuning.
            </p>
            <button className="btn btn-primary" onClick={onNext}>
              Próximo: Exportar / Fine-tuning →
            </button>
          </div>
        </>
      )}

      {!result && !validating && (
        <div className="empty-state">
          <span className="empty-icon">✅</span>
          <h3>Pronto para validar</h3>
          <p>
            Selecione as LLMs e clique em "Iniciar validação" para ver como elas
            respondem com e sem os seus FAQs como contexto.
          </p>
        </div>
      )}
    </div>
  );
}
