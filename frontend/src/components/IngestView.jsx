import React, { useState } from 'react';
import axios from 'axios';

const FORMAT_OPTIONS = [
  {
    value: 'openai_finetune',
    label: 'OpenAI Fine-tuning (JSONL)',
    desc: 'Formato ideal para fine-tuning de modelos GPT via API da OpenAI.',
  },
  {
    value: 'jsonl',
    label: 'JSONL Genérico',
    desc: 'Pares pergunta/resposta em formato JSONL universal.',
  },
  {
    value: 'csv',
    label: 'CSV',
    desc: 'Planilha com colunas "question" e "answer".',
  },
];

export default function IngestView({ apiUrl, faqs, selectedFaq }) {
  const [selectedIds, setSelectedIds] = useState(
    selectedFaq ? [selectedFaq.id] : faqs.map((f) => f.id)
  );
  const [format, setFormat] = useState('openai_finetune');
  const [includeVariations, setIncludeVariations] = useState(true);
  const [submitFinetune, setSubmitFinetune] = useState(false);
  const [systemPrompt, setSystemPrompt] = useState(
    'Você é um assistente útil que responde perguntas com precisão e clareza.'
  );
  const [exporting, setExporting] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const toggleId = (id) =>
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    );

  const selectAll = () => setSelectedIds(faqs.map((f) => f.id));
  const clearAll = () => setSelectedIds([]);

  const handleExport = async () => {
    if (!selectedIds.length) {
      setError('Selecione pelo menos um FAQ.');
      return;
    }
    setExporting(true);
    setError('');
    setResult(null);
    try {
      const res = await axios.post(`${apiUrl}/api/geo/ingest`, {
        faq_ids: selectedIds,
        export_format: format,
        include_variations: includeVariations,
        system_prompt: systemPrompt,
        submit_finetune: submitFinetune,
      });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao exportar FAQs.');
    } finally {
      setExporting(false);
    }
  };

  const downloadFile = () => {
    if (!result) return;
    let content, filename, mime;

    if (format === 'csv') {
      content = result.data.map((row) => row.map((v) => `"${v}"`).join(',')).join('\n');
      filename = 'faqs_export.csv';
      mime = 'text/csv';
    } else {
      content = Array.isArray(result.data)
        ? result.data.map((r) => JSON.stringify(r)).join('\n')
        : JSON.stringify(result.data, null, 2);
      filename = format === 'openai_finetune' ? 'training.jsonl' : 'faqs_export.jsonl';
      mime = 'application/jsonl';
    }

    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="ingest-view">
      <div className="section-header">
        <div>
          <h2>Exportar / Ingerir FAQs</h2>
          <p className="section-desc">
            Exporte seu dataset otimizado para fine-tuning ou use-o como base de
            conhecimento em seus sistemas.
          </p>
        </div>
      </div>

      <div className="ingest-layout">
        {/* Left column: FAQ selector */}
        <div className="card ingest-selector">
          <div className="selector-header">
            <h4>FAQs a exportar</h4>
            <div className="selector-actions">
              <button className="btn-link" onClick={selectAll}>Todos</button>
              <span className="divider">|</span>
              <button className="btn-link" onClick={clearAll}>Nenhum</button>
            </div>
          </div>
          <div className="faq-checkboxes">
            {faqs.map((f) => (
              <label key={f.id} className="faq-checkbox-item">
                <input
                  type="checkbox"
                  checked={selectedIds.includes(f.id)}
                  onChange={() => toggleId(f.id)}
                />
                <div className="checkbox-content">
                  <p className="checkbox-question">{f.question}</p>
                  <span className="checkbox-meta">
                    {f.variations?.length || 0} variações
                  </span>
                </div>
              </label>
            ))}
            {!faqs.length && <p className="hint">Nenhum FAQ disponível.</p>}
          </div>
          <p className="selected-count">
            {selectedIds.length} de {faqs.length} selecionados
          </p>
        </div>

        {/* Right column: Options */}
        <div className="ingest-options">
          <div className="card">
            <h4>Formato de exportação</h4>
            <div className="format-options">
              {FORMAT_OPTIONS.map((f) => (
                <label
                  key={f.value}
                  className={`format-option ${format === f.value ? 'active' : ''}`}
                >
                  <input
                    type="radio"
                    name="format"
                    value={f.value}
                    checked={format === f.value}
                    onChange={() => setFormat(f.value)}
                  />
                  <div>
                    <strong>{f.label}</strong>
                    <p>{f.desc}</p>
                  </div>
                </label>
              ))}
            </div>
          </div>

          <div className="card">
            <h4>Opções</h4>
            <label className="toggle-label">
              <input
                type="checkbox"
                checked={includeVariations}
                onChange={(e) => setIncludeVariations(e.target.checked)}
              />
              Incluir variações geradas
            </label>

            {format === 'openai_finetune' && (
              <>
                <div className="form-group" style={{ marginTop: '1rem' }}>
                  <label>System prompt</label>
                  <textarea
                    value={systemPrompt}
                    onChange={(e) => setSystemPrompt(e.target.value)}
                    rows={3}
                  />
                </div>
                <label className="toggle-label">
                  <input
                    type="checkbox"
                    checked={submitFinetune}
                    onChange={(e) => setSubmitFinetune(e.target.checked)}
                  />
                  Enviar job de fine-tuning para OpenAI (requer API key configurada)
                </label>
                {submitFinetune && (
                  <div className="info-box" style={{ marginTop: '0.5rem' }}>
                    <p>
                      O dataset será enviado diretamente à API da OpenAI e um job
                      de fine-tuning será iniciado no modelo GPT-3.5-turbo.
                    </p>
                  </div>
                )}
              </>
            )}
          </div>

          {error && <p className="error-msg">{error}</p>}

          <button
            className="btn btn-primary btn-lg btn-full"
            onClick={handleExport}
            disabled={exporting}
          >
            {exporting ? (
              <>
                <span className="spinner-sm"></span>
                Exportando...
              </>
            ) : (
              '🚀 Exportar dataset'
            )}
          </button>
        </div>
      </div>

      {/* Result */}
      {result && (
        <div className="card result-card">
          <div className="result-header">
            <h4>✅ Dataset gerado com sucesso!</h4>
            <button className="btn btn-primary" onClick={downloadFile}>
              ⬇ Baixar arquivo
            </button>
          </div>
          <div className="result-stats">
            <div className="rstat">
              <span className="rstat-value">{result.total_pairs}</span>
              <span className="rstat-label">Pares Q&A</span>
            </div>
            <div className="rstat">
              <span className="rstat-value">{result.faq_ids.length}</span>
              <span className="rstat-label">FAQs incluídos</span>
            </div>
            <div className="rstat">
              <span className="rstat-value">{result.export_format}</span>
              <span className="rstat-label">Formato</span>
            </div>
          </div>
          {result.finetune_job_id && (
            <div className="info-box" style={{ marginTop: '1rem' }}>
              <strong>Fine-tuning iniciado!</strong>
              <p>Job ID: <code>{result.finetune_job_id}</code></p>
              <p>
                Acompanhe o status no dashboard da OpenAI em{' '}
                <a
                  href="https://platform.openai.com/finetune"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  platform.openai.com/finetune
                </a>
              </p>
            </div>
          )}
          <details style={{ marginTop: '1rem' }}>
            <summary className="btn-link">Visualizar dados exportados</summary>
            <pre className="code-preview">
              {Array.isArray(result.data)
                ? result.data.slice(0, 3).map((r) => JSON.stringify(r, null, 2)).join('\n---\n')
                : JSON.stringify(result.data, null, 2)}
              {result.data?.length > 3 && `\n... e mais ${result.data.length - 3} registros`}
            </pre>
          </details>
        </div>
      )}
    </div>
  );
}
