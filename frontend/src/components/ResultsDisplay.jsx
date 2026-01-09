import React from 'react';

const ResultsDisplay = ({ results }) => {
  if (!results) return null;

  const getSentimentClass = (score) => {
    if (score > 0.3) return 'sentiment-positive';
    if (score < -0.3) return 'sentiment-negative';
    return 'sentiment-neutral';
  };

  const getSentimentText = (score) => {
    if (score > 0.3) return 'Positivo';
    if (score < -0.3) return 'Negativo';
    return 'Neutro';
  };

  const getRankBadgeClass = (index) => {
    if (index === 0) return 'rank-badge rank-1';
    if (index === 1) return 'rank-badge rank-2';
    if (index === 2) return 'rank-badge rank-3';
    return 'rank-badge rank-other';
  };

  return (
    <div className="results-container">
      <div className="card">
        <h2>Resumo da Análise</h2>
        <div className="summary-cards">
          <div className="summary-card">
            <h3>Vencedor</h3>
            <div className="value">🏆 {results.winner}</div>
          </div>
          <div className="summary-card">
            <h3>LLMs Analisadas</h3>
            <div className="value">{results.summary.total_llms_analyzed}</div>
          </div>
          <div className="summary-card">
            <h3>Marcas Comparadas</h3>
            <div className="value">{results.summary.total_brands}</div>
          </div>
          <div className="summary-card">
            <h3>Mais Mencionada</h3>
            <div className="value">{results.summary.most_mentioned}</div>
          </div>
        </div>
      </div>

      <div className="card">
        <h2>Ranking de Marcas</h2>
        <table className="rankings-table">
          <thead>
            <tr>
              <th>Posição</th>
              <th>Marca</th>
              <th>Posição Média</th>
              <th>Menções</th>
              <th>Top 1</th>
              <th>Sentimento</th>
            </tr>
          </thead>
          <tbody>
            {results.rankings.map((ranking, index) => (
              <tr key={ranking.brand}>
                <td>
                  <span className={getRankBadgeClass(index)}>
                    #{index + 1}
                  </span>
                </td>
                <td><strong>{ranking.brand}</strong></td>
                <td>{ranking.average_position.toFixed(2)}</td>
                <td>{ranking.mention_count}</td>
                <td>{ranking.top_position_count}</td>
                <td>
                  <span className={`sentiment-badge ${getSentimentClass(ranking.sentiment_average)}`}>
                    {getSentimentText(ranking.sentiment_average)} ({ranking.sentiment_average.toFixed(2)})
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        <div style={{ marginTop: '20px' }}>
          <h3>Detalhamento por LLM</h3>
          {results.rankings.map(ranking => (
            <div key={ranking.brand} style={{ marginBottom: '15px' }}>
              <strong>{ranking.brand}:</strong>
              <div className="mentions-list" style={{ marginTop: '8px' }}>
                {Object.entries(ranking.llm_rankings).map(([llm, position]) => (
                  <span key={llm} className="mention-badge">
                    {llm}: #{position}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <h2>Respostas das LLMs</h2>
        <div className="llm-responses">
          {results.llm_responses.map((response, index) => (
            <div key={index} className="llm-response-card">
              <h3>🤖 {response.provider}</h3>
              <div className="response-meta">
                <span>⏱️ Tempo: {response.response_time.toFixed(2)}s</span>
                {response.total_tokens && (
                  <span>🎯 Tokens: {response.total_tokens}</span>
                )}
                <span>📊 Menções: {response.mentions.length}</span>
              </div>

              <div className="response-text">
                {response.response_text}
              </div>

              {response.mentions.length > 0 && (
                <div>
                  <strong>Marcas mencionadas (em ordem):</strong>
                  <div className="mentions-list" style={{ marginTop: '10px' }}>
                    {response.mentions.map((mention, idx) => (
                      <span key={idx} className="mention-badge">
                        #{mention.position} {mention.brand}
                        <span className={`sentiment-badge ${getSentimentClass(mention.sentiment_score)}`}
                              style={{ marginLeft: '8px', fontSize: '0.8rem' }}>
                          {getSentimentText(mention.sentiment_score)}
                        </span>
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ResultsDisplay;
