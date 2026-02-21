import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import FAQManager from './FAQManager';
import VariationsView from './VariationsView';
import ValidationView from './ValidationView';
import IngestView from './IngestView';

const STEPS = [
  { id: 'faqs',       label: '1. FAQs',       icon: '📝' },
  { id: 'variations', label: '2. Variações',   icon: '🔄' },
  { id: 'validate',   label: '3. Validação',   icon: '✅' },
  { id: 'ingest',     label: '4. Exportar',    icon: '🚀' },
];

export default function GeoAeoTool({ apiUrl }) {
  const [step, setStep] = useState('faqs');
  const [faqs, setFaqs] = useState([]);
  const [selectedFaq, setSelectedFaq] = useState(null);
  const [loadingFaqs, setLoadingFaqs] = useState(false);
  const [stats, setStats] = useState(null);

  const fetchFaqs = useCallback(async () => {
    setLoadingFaqs(true);
    try {
      const [faqsRes, statsRes] = await Promise.all([
        axios.get(`${apiUrl}/api/geo/faq`),
        axios.get(`${apiUrl}/api/geo/stats`),
      ]);
      setFaqs(faqsRes.data);
      setStats(statsRes.data);
      // Keep selected FAQ in sync
      if (selectedFaq) {
        const updated = faqsRes.data.find((f) => f.id === selectedFaq.id);
        if (updated) setSelectedFaq(updated);
      }
    } catch (err) {
      console.error('Erro ao buscar FAQs:', err);
    } finally {
      setLoadingFaqs(false);
    }
  }, [apiUrl, selectedFaq?.id]);

  useEffect(() => {
    fetchFaqs();
  }, [apiUrl]);

  const handleSelectFaq = (faq) => {
    setSelectedFaq(faq);
    setStep('variations');
  };

  const handleFaqUpdated = async () => {
    await fetchFaqs();
  };

  return (
    <div className="geo-tool">
      {/* Stats bar */}
      {stats && (
        <div className="stats-bar">
          <div className="stat-pill">
            <span className="stat-value">{stats.total_faqs}</span>
            <span className="stat-label">FAQs</span>
          </div>
          <div className="stat-pill">
            <span className="stat-value">{stats.total_variations}</span>
            <span className="stat-label">Variações</span>
          </div>
          <div className="stat-pill">
            <span className="stat-value">{stats.status_breakdown?.has_variations || 0}</span>
            <span className="stat-label">Otimizados</span>
          </div>
          <div className="stat-pill">
            <span className="stat-value">{stats.status_breakdown?.validated || 0}</span>
            <span className="stat-label">Validados</span>
          </div>
        </div>
      )}

      {/* Step navigation */}
      <div className="step-nav">
        {STEPS.map((s) => (
          <button
            key={s.id}
            className={`step-btn ${step === s.id ? 'active' : ''} ${
              s.id !== 'faqs' && !selectedFaq ? 'disabled' : ''
            }`}
            onClick={() => {
              if (s.id === 'faqs' || selectedFaq) setStep(s.id);
            }}
            title={s.id !== 'faqs' && !selectedFaq ? 'Selecione um FAQ primeiro' : ''}
          >
            <span className="step-icon">{s.icon}</span>
            <span className="step-label">{s.label}</span>
          </button>
        ))}
      </div>

      {/* Selected FAQ banner */}
      {selectedFaq && step !== 'faqs' && (
        <div className="selected-faq-banner">
          <span className="selected-label">FAQ selecionado:</span>
          <span className="selected-question">"{selectedFaq.question}"</span>
          <button className="btn-link" onClick={() => setStep('faqs')}>
            Trocar
          </button>
        </div>
      )}

      {/* Step content */}
      <div className="step-content">
        {step === 'faqs' && (
          <FAQManager
            apiUrl={apiUrl}
            faqs={faqs}
            loading={loadingFaqs}
            selectedFaq={selectedFaq}
            onSelect={handleSelectFaq}
            onRefresh={handleFaqUpdated}
          />
        )}
        {step === 'variations' && selectedFaq && (
          <VariationsView
            apiUrl={apiUrl}
            faq={selectedFaq}
            onUpdated={handleFaqUpdated}
            onNext={() => setStep('validate')}
          />
        )}
        {step === 'validate' && selectedFaq && (
          <ValidationView
            apiUrl={apiUrl}
            faq={selectedFaq}
            onNext={() => setStep('ingest')}
          />
        )}
        {step === 'ingest' && (
          <IngestView
            apiUrl={apiUrl}
            faqs={faqs}
            selectedFaq={selectedFaq}
          />
        )}
        {step !== 'faqs' && !selectedFaq && (
          <div className="card">
            <div className="empty-state">
              <span className="empty-icon">📝</span>
              <h3>Nenhum FAQ selecionado</h3>
              <p>Selecione um FAQ na aba "FAQs" para continuar.</p>
              <button className="btn btn-primary" onClick={() => setStep('faqs')}>
                Ir para FAQs
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
