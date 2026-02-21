# ⚡ GEO & AEO SaaS

Plataforma completa de **Generative Engine Optimization (GEO)** e **Answer Engine Optimization (AEO)** com análise de ranking de marcas em LLMs.

---

## 🎯 O que é GEO/AEO?

- **GEO (Generative Engine Optimization):** Técnicas para fazer seu conteúdo aparecer nas respostas geradas por LLMs (ChatGPT, Claude, Gemini, etc.).
- **AEO (Answer Engine Optimization):** Otimização do conteúdo para que motores de resposta (AI assistants) utilizem sua informação como fonte.

Esta ferramenta permite **criar FAQs otimizados, gerar variações via IA e testá-los/injetá-los nas principais LLMs do mercado**.

---

## 🚀 Funcionalidades

### Ferramenta GEO/AEO (novo)

| Passo | Funcionalidade | Descrição |
|-------|---------------|-----------|
| 1 | **Gerenciar FAQs** | Crie pares pergunta/resposta com contexto de marca |
| 2 | **Gerador de Variações** | A IA gera N reformulações do mesmo FAQ (até 50) |
| 3 | **Validação** | Testa as LLMs com/sem injeção de contexto e mede o impacto |
| 4 | **Exportar / Ingerir** | Exporta dataset (OpenAI JSONL, JSONL, CSV) ou submete fine-tuning |

### Brand Ranking (existente)

- Consulta simultânea a múltiplas LLMs (GPT-4, Claude, Gemini, Cohere)
- Análise de posicionamento e sentimento de marcas
- Dashboard comparativo com ranking consolidado

---

## 🏗️ Arquitetura

```
├── backend/
│   ├── main.py               # FastAPI – todos os endpoints
│   ├── models.py             # Pydantic models (Brand Ranking + GEO/AEO)
│   ├── llm_service.py        # Integrações com LLMs (+ query_with_system)
│   ├── analyzer.py           # Análise de ranking de marcas
│   ├── faq_service.py        # CRUD de FAQs + geração de variações via IA
│   ├── validation_service.py # Validação com/sem contexto
│   ├── ingest_service.py     # Export de datasets e fine-tuning
│   ├── faq_storage.json      # Armazenamento persistente (gerado em runtime)
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── App.jsx                        # Navegação (GEO/AEO + Brand Ranking)
│       ├── components/
│       │   ├── GeoAeoTool.jsx             # Container da ferramenta GEO/AEO
│       │   ├── FAQManager.jsx             # Criar/listar/editar/excluir FAQs
│       │   ├── VariationsView.jsx         # Gerador de variações
│       │   ├── ValidationView.jsx         # Validação contra LLMs
│       │   ├── IngestView.jsx             # Exportar/ingerir datasets
│       │   ├── AnalysisForm.jsx           # Formulário Brand Ranking
│       │   └── ResultsDisplay.jsx         # Resultados Brand Ranking
│       └── index.css
└── docs/
```

---

## 🔧 Instalação

### Pré-requisitos
- Python 3.9+
- Node.js 16+
- API keys das LLMs desejadas

### Backend

```bash
cd backend

# Criar e ativar ambiente virtual
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Edite .env com suas API keys
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env   # opcional
```

### Variáveis de ambiente (backend/.env)

```env
ANTHROPIC_API_KEY=sk-ant-...   # Recomendado para geração de variações
OPENAI_API_KEY=sk-...          # GPT-4/3.5 + fine-tuning
GOOGLE_API_KEY=AI...           # Gemini
COHERE_API_KEY=...             # Cohere Command
```

---

## ▶️ Como usar

### Iniciar o backend

```bash
cd backend
source venv/bin/activate
python main.py
# API em http://localhost:8000
# Docs em http://localhost:8000/docs
```

### Iniciar o frontend

```bash
cd frontend
npm start
# Interface em http://localhost:3000
```

---

## 📋 Fluxo GEO/AEO

### 1. Criar FAQ
- Insira a pergunta original, a resposta e (opcionalmente) contexto de marca e categoria.

### 2. Gerar Variações
- Selecione a LLM geradora (Claude recomendado) e a quantidade (5–50).
- A IA cria variações com diferentes formulações, estilos e níveis de formalidade.

### 3. Validar
- Escolha as LLMs a testar.
- O sistema envia as perguntas **sem contexto** (baseline) e **com contexto** (FAQs injetados como system prompt).
- Veja o score de relevância e o impacto da injeção.

### 4. Exportar / Ingerir
- **OpenAI JSONL:** Formato para fine-tuning de modelos GPT.
- **JSONL Genérico:** Pares Q&A universais.
- **CSV:** Planilha para uso em RAG e outros sistemas.
- Opção de submeter o job de fine-tuning diretamente à API da OpenAI.

---

## 🔌 API Endpoints

### GEO/AEO

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/api/geo/faq` | Criar FAQ |
| `GET`  | `/api/geo/faq` | Listar FAQs |
| `GET`  | `/api/geo/faq/{id}` | Obter FAQ |
| `PUT`  | `/api/geo/faq/{id}` | Atualizar FAQ |
| `DELETE` | `/api/geo/faq/{id}` | Remover FAQ |
| `POST` | `/api/geo/faq/{id}/variations` | Gerar variações |
| `POST` | `/api/geo/faq/{id}/validate` | Validar contra LLMs |
| `POST` | `/api/geo/ingest` | Exportar/ingerir dataset |
| `GET`  | `/api/geo/stats` | Estatísticas gerais |

### Brand Ranking

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/api/analyze` | Analisar ranking de marcas |
| `GET`  | `/api/providers` | LLMs disponíveis |
| `GET`  | `/health` | Health check |

Documentação interativa: `http://localhost:8000/docs`

---

## 🛠️ Tecnologias

**Backend:** FastAPI · Pydantic · Anthropic SDK · OpenAI SDK · Google Generative AI · Cohere · python-dotenv

**Frontend:** React 18 · Axios · CSS customizado

---

## 📄 Licença

Fornecido para fins educacionais e de demonstração.
