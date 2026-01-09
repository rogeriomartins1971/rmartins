# 📡 Documentação da API

## Base URL

```
http://localhost:8000
```

## Autenticação

Atualmente não há autenticação. As API keys das LLMs são configuradas no servidor.

## Endpoints

### 1. Health Check

Verifica se a API está funcionando.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-09T10:30:00.000000"
}
```

---

### 2. Root

Informações básicas da API.

**Endpoint:** `GET /`

**Response:**
```json
{
  "message": "Brand Ranking SaaS API",
  "version": "1.0.0",
  "endpoints": {
    "analyze": "/api/analyze",
    "health": "/health"
  }
}
```

---

### 3. Listar Providers

Lista todos os providers de LLM disponíveis.

**Endpoint:** `GET /api/providers`

**Response:**
```json
{
  "providers": [
    {
      "id": "openai_gpt4",
      "name": "OpenAI GPT-4",
      "status": "available"
    },
    {
      "id": "openai_gpt35",
      "name": "OpenAI GPT-3.5",
      "status": "available"
    },
    {
      "id": "anthropic_claude",
      "name": "Anthropic Claude",
      "status": "available"
    },
    {
      "id": "google_gemini",
      "name": "Google Gemini",
      "status": "available"
    },
    {
      "id": "cohere_command",
      "name": "Cohere Command",
      "status": "available"
    }
  ]
}
```

---

### 4. Analisar Ranking de Marcas

Endpoint principal que realiza a análise completa.

**Endpoint:** `POST /api/analyze`

**Request Body:**
```json
{
  "brand": "Tesla",
  "competitors": ["BMW", "Mercedes", "Audi"],
  "query": "Quais são as melhores marcas de carros elétricos de luxo?",
  "llm_providers": ["openai_gpt4", "anthropic_claude", "google_gemini"]
}
```

**Campos:**
- `brand` (string, required): Nome da marca principal a ser analisada
- `competitors` (array[string], required): Lista de marcas concorrentes (mínimo 1)
- `query` (string, required): Pergunta/prompt para enviar às LLMs
- `llm_providers` (array[enum], optional): Lista de providers a consultar
  - Valores aceitos: `openai_gpt4`, `openai_gpt35`, `anthropic_claude`, `google_gemini`, `cohere_command`
  - Default: `["openai_gpt4", "anthropic_claude", "google_gemini"]`

**Response:** (Status 200)
```json
{
  "query": "Quais são as melhores marcas de carros elétricos de luxo?",
  "timestamp": "2024-01-09T10:30:00.123456",
  "llm_responses": [
    {
      "provider": "OpenAI GPT-4",
      "response_text": "As melhores marcas de carros elétricos de luxo incluem...",
      "mentions": [
        {
          "brand": "Tesla",
          "position": 1,
          "context": "...Tesla é líder no mercado...",
          "sentiment_score": 0.8
        }
      ],
      "total_tokens": 450,
      "response_time": 2.34
    }
  ],
  "rankings": [
    {
      "brand": "Tesla",
      "average_position": 1.33,
      "mention_count": 3,
      "top_position_count": 2,
      "sentiment_average": 0.75,
      "llm_rankings": {
        "OpenAI GPT-4": 1,
        "Anthropic Claude": 1,
        "Google Gemini": 2
      }
    }
  ],
  "winner": "Tesla",
  "summary": {
    "total_llms_analyzed": 3,
    "total_brands": 4,
    "winner": "Tesla",
    "most_mentioned": "Tesla",
    "best_sentiment": "Tesla",
    "avg_response_time": 2.15
  }
}
```

**Campos da Response:**

#### LLMResponse
- `provider`: Nome do provider LLM
- `response_text`: Texto completo da resposta
- `mentions`: Array de menções de marcas encontradas
- `total_tokens`: Total de tokens utilizados (quando disponível)
- `response_time`: Tempo de resposta em segundos

#### BrandMention
- `brand`: Nome da marca
- `position`: Posição de aparição no texto (1 = primeira)
- `context`: Contexto ao redor da menção (±100 caracteres)
- `sentiment_score`: Score de sentimento (-1 a 1)

#### RankingAnalysis
- `brand`: Nome da marca
- `average_position`: Posição média nas respostas
- `mention_count`: Quantidade total de menções
- `top_position_count`: Vezes que apareceu em primeiro
- `sentiment_average`: Média de sentimento
- `llm_rankings`: Objeto com posição em cada LLM

**Error Response:** (Status 500)
```json
{
  "detail": "Erro ao processar análise: [detalhes do erro]"
}
```

## Códigos de Status

- `200 OK`: Requisição bem-sucedida
- `422 Unprocessable Entity`: Erro de validação nos dados enviados
- `500 Internal Server Error`: Erro no processamento

## Modelos de Dados

### BrandAnalysisRequest
```typescript
{
  brand: string;
  competitors: string[];
  query: string;
  llm_providers?: LLMProvider[];
}
```

### AnalysisResult
```typescript
{
  query: string;
  timestamp: string;
  llm_responses: LLMResponse[];
  rankings: RankingAnalysis[];
  winner: string;
  summary: object;
}
```

## Exemplos de Uso

### cURL

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "Apple",
    "competitors": ["Samsung", "Xiaomi"],
    "query": "Qual o melhor smartphone de 2024?",
    "llm_providers": ["openai_gpt4", "anthropic_claude"]
  }'
```

### Python

```python
import requests

response = requests.post(
    "http://localhost:8000/api/analyze",
    json={
        "brand": "AWS",
        "competitors": ["Azure", "Google Cloud"],
        "query": "Qual a melhor plataforma de cloud?",
        "llm_providers": ["openai_gpt4"]
    }
)

results = response.json()
print(f"Vencedor: {results['winner']}")
```

### JavaScript

```javascript
const response = await fetch('http://localhost:8000/api/analyze', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    brand: 'Nike',
    competitors: ['Adidas', 'Puma'],
    query: 'Qual a melhor marca de tênis esportivos?',
    llm_providers: ['openai_gpt4', 'google_gemini']
  })
});

const results = await response.json();
console.log('Winner:', results.winner);
```

## Limitações

- Timeout padrão de requisição: 120 segundos
- Máximo de 10 marcas por análise (1 principal + 9 concorrentes)
- Máximo de 5 providers por análise
- Query limitada a 2000 caracteres

## Rate Limiting

Atualmente não há rate limiting implementado, mas depende dos limites das APIs das LLMs utilizadas.

## Swagger/OpenAPI

Acesse a documentação interativa em:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
