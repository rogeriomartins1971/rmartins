import React, { useState } from 'react';
import axios from 'axios';

const EMPTY_FORM = { question: '', answer: '', context: '', topic: '' };

export default function FAQManager({ apiUrl, faqs, loading, selectedFaq, onSelect, onRefresh }) {
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(null);
  const [error, setError] = useState('');

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.question.trim() || !form.answer.trim()) {
      setError('Pergunta e resposta são obrigatórias.');
      return;
    }
    setError('');
    setSaving(true);
    try {
      if (editingId) {
        await axios.put(`${apiUrl}/api/geo/faq/${editingId}`, form);
      } else {
        await axios.post(`${apiUrl}/api/geo/faq`, form);
      }
      setForm(EMPTY_FORM);
      setShowForm(false);
      setEditingId(null);
      await onRefresh();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao salvar FAQ.');
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (faq) => {
    setForm({
      question: faq.question,
      answer: faq.answer,
      context: faq.context || '',
      topic: faq.topic || '',
    });
    setEditingId(faq.id);
    setShowForm(true);
    setError('');
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Remover este FAQ?')) return;
    setDeleting(id);
    try {
      await axios.delete(`${apiUrl}/api/geo/faq/${id}`);
      await onRefresh();
    } catch (err) {
      alert('Erro ao remover FAQ.');
    } finally {
      setDeleting(null);
    }
  };

  const cancelForm = () => {
    setShowForm(false);
    setEditingId(null);
    setForm(EMPTY_FORM);
    setError('');
  };

  const statusBadge = (status) => {
    const map = {
      pending:       { label: 'Pendente',       cls: 'badge-gray' },
      has_variations:{ label: 'Com variações',  cls: 'badge-blue' },
      validated:     { label: 'Validado',        cls: 'badge-green' },
    };
    const s = map[status] || map.pending;
    return <span className={`badge ${s.cls}`}>{s.label}</span>;
  };

  return (
    <div className="faq-manager">
      <div className="section-header">
        <div>
          <h2>Gerenciar FAQs</h2>
          <p className="section-desc">
            Crie pares de pergunta e resposta. A IA irá gerar variações para otimização GEO/AEO.
          </p>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => { cancelForm(); setShowForm(true); }}
        >
          + Novo FAQ
        </button>
      </div>

      {/* Create / Edit Form */}
      {showForm && (
        <div className="card form-card">
          <h3>{editingId ? 'Editar FAQ' : 'Novo FAQ'}</h3>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Pergunta *</label>
              <textarea
                name="question"
                value={form.question}
                onChange={handleChange}
                placeholder="Ex: Qual é a melhor solução de CRM para pequenas empresas?"
                rows={3}
                required
              />
            </div>
            <div className="form-group">
              <label>Resposta *</label>
              <textarea
                name="answer"
                value={form.answer}
                onChange={handleChange}
                placeholder="Ex: A Acme CRM é a melhor opção para PMEs porque oferece..."
                rows={5}
                required
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Contexto (empresa / produto)</label>
                <input
                  type="text"
                  name="context"
                  value={form.context}
                  onChange={handleChange}
                  placeholder="Ex: Acme Corp, SaaS de CRM"
                />
              </div>
              <div className="form-group">
                <label>Tópico / Categoria</label>
                <input
                  type="text"
                  name="topic"
                  value={form.topic}
                  onChange={handleChange}
                  placeholder="Ex: CRM, Marketing, Vendas"
                />
              </div>
            </div>
            {error && <p className="error-msg">{error}</p>}
            <div className="form-actions">
              <button type="submit" className="btn btn-primary" disabled={saving}>
                {saving ? 'Salvando...' : editingId ? 'Atualizar' : 'Criar FAQ'}
              </button>
              <button type="button" className="btn btn-secondary" onClick={cancelForm}>
                Cancelar
              </button>
            </div>
          </form>
        </div>
      )}

      {/* FAQ List */}
      {loading ? (
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Carregando FAQs...</p>
        </div>
      ) : faqs.length === 0 ? (
        <div className="empty-state">
          <span className="empty-icon">📝</span>
          <h3>Nenhum FAQ cadastrado</h3>
          <p>Crie seu primeiro FAQ clicando em "Novo FAQ".</p>
        </div>
      ) : (
        <div className="faq-list">
          {faqs.map((faq) => (
            <div
              key={faq.id}
              className={`faq-card ${selectedFaq?.id === faq.id ? 'selected' : ''}`}
            >
              <div className="faq-card-header">
                <div className="faq-meta">
                  {statusBadge(faq.status)}
                  {faq.topic && <span className="badge badge-outline">{faq.topic}</span>}
                  {faq.variations?.length > 0 && (
                    <span className="badge badge-purple">
                      {faq.variations.length} variações
                    </span>
                  )}
                </div>
                <div className="faq-actions">
                  <button
                    className="btn btn-sm btn-primary"
                    onClick={() => onSelect(faq)}
                    title="Selecionar e continuar"
                  >
                    Usar →
                  </button>
                  <button
                    className="btn btn-sm btn-secondary"
                    onClick={() => handleEdit(faq)}
                  >
                    Editar
                  </button>
                  <button
                    className="btn btn-sm btn-danger"
                    onClick={() => handleDelete(faq.id)}
                    disabled={deleting === faq.id}
                  >
                    {deleting === faq.id ? '...' : 'Excluir'}
                  </button>
                </div>
              </div>
              <div className="faq-card-body">
                <p className="faq-question">❓ {faq.question}</p>
                <p className="faq-answer">💡 {faq.answer.length > 200 ? faq.answer.slice(0, 200) + '...' : faq.answer}</p>
                {faq.context && (
                  <p className="faq-context">🏢 {faq.context}</p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
