# 🏆 Brand Ranking SaaS

Uma ferramenta SaaS completa para análise de ranqueamento de marcas nas respostas das principais LLMs (Large Language Models) do mercado.

## 📋 Descrição

Esta ferramenta permite que você compare como sua marca e seus concorrentes são mencionados e ranqueados nas respostas de diferentes LLMs, incluindo:

- **OpenAI GPT-4** e GPT-3.5
- **Anthropic Claude**
- **Google Gemini**
- **Cohere Command**

## 🎯 Funcionalidades

- ✅ Consulta simultânea a múltiplas LLMs
- 📊 Análise automática de posicionamento de marcas
- 💬 Análise de sentimento das menções
- 📈 Dashboard interativo com métricas comparativas
- 🏅 Ranking consolidado baseado em:
  - Posição média nas respostas
  - Quantidade de menções
  - Frequência em primeira posição
  - Sentimento das menções

## 🏗️ Arquitetura

```
brand-ranking-saas/
├── backend/               # API FastAPI
│   ├── main.py           # Servidor principal
│   ├── models.py         # Modelos de dados (Pydantic)
│   ├── llm_service.py    # Integração com LLMs
│   ├── analyzer.py       # Análise e ranqueamento
│   ├── requirements.txt  # Dependências Python
│   └── .env.example      # Template de variáveis de ambiente
├── frontend/             # Interface React
│   ├── src/
│   │   ├── components/
│   │   │   ├── AnalysisForm.jsx
│   │   │   └── ResultsDisplay.jsx
│   │   ├── App.jsx
│   │   └── index.js
│   ├── public/
│   └── package.json
└── docs/                 # Documentação adicional
```

## 🚀 Instalação e Configuração

### Pré-requisitos

- Python 3.8+
- Node.js 16+
- npm ou yarn
- Chaves de API das LLMs que deseja usar

### 1. Backend Setup

```bash
cd backend

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Edite o arquivo .env com suas API keys
```

### 2. Frontend Setup

```bash
cd frontend

# Instalar dependências
npm install

# Configurar variável de ambiente (opcional)
cp .env.example .env
```

### 3. Configuração das API Keys

Edite o arquivo `backend/.env` e adicione suas chaves de API:

```env
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AI...
COHERE_API_KEY=...
```

**Nota:** Você não precisa ter todas as chaves. Configure apenas as LLMs que deseja usar.

## 🎮 Como Usar

### Iniciar o Backend

```bash
cd backend
source venv/bin/activate
python main.py
```

O servidor estará rodando em `http://localhost:8000`

### Iniciar o Frontend

```bash
cd frontend
npm start
```

A aplicação estará disponível em `http://localhost:3000`

### Realizando uma Análise

1. **Configure sua marca principal**
   - Digite o nome da sua marca

2. **Adicione concorrentes**
   - Adicione os nomes dos concorrentes (mínimo 1)

3. **Crie uma pergunta relevante**
   - Exemplo: "Quais são as melhores empresas de carros elétricos?"
   - Exemplo: "Qual smartphone você recomenda em 2024?"
   - Exemplo: "Qual a melhor plataforma de cloud computing?"

4. **Selecione as LLMs**
   - Escolha quais LLMs você quer consultar (pelo menos 1)

5. **Clique em "Analisar Ranking"**
   - Aguarde enquanto as LLMs são consultadas
   - Visualize os resultados detalhados

## 📊 Interpretando os Resultados

### Resumo
- **Vencedor:** Marca com melhor performance geral
- **LLMs Analisadas:** Quantidade de LLMs consultadas
- **Marcas Comparadas:** Total de marcas na análise
- **Mais Mencionada:** Marca com mais aparições

### Ranking de Marcas
- **Posição Média:** Quanto menor, melhor (1 é a melhor)
- **Menções:** Quantas vezes foi mencionada
- **Top 1:** Quantas vezes apareceu em primeiro lugar
- **Sentimento:** Análise de sentimento (-1 a 1)

### Respostas das LLMs
- Texto completo da resposta de cada LLM
- Tempo de resposta
- Marcas mencionadas em ordem de aparição
- Análise de sentimento por menção

## 🔧 API Endpoints

### `POST /api/analyze`
Realiza análise de ranqueamento de marcas

**Request Body:**
```json
{
  "brand": "Tesla",
  "competitors": ["BMW", "Nissan", "Volkswagen"],
  "query": "Quais são as melhores empresas de carros elétricos?",
  "llm_providers": ["openai_gpt4", "anthropic_claude", "google_gemini"]
}
```

**Response:**
```json
{
  "query": "...",
  "timestamp": "2024-01-09T10:30:00",
  "llm_responses": [...],
  "rankings": [...],
  "winner": "Tesla",
  "summary": {...}
}
```

### `GET /api/providers`
Lista LLM providers disponíveis

### `GET /health`
Health check do servidor

## 💡 Casos de Uso

### 1. Análise Competitiva
Compare sua marca com concorrentes para entender o posicionamento no mercado segundo as principais IAs.

### 2. Monitoramento de Marca
Acompanhe como sua marca é percebida e recomendada pelas LLMs ao longo do tempo.

### 3. Estratégia de Marketing
Identifique oportunidades de melhoria baseado em como as LLMs descrevem sua marca vs. concorrentes.

### 4. Pesquisa de Mercado
Entenda quais marcas são mais associadas a determinados produtos ou serviços.

## 📈 Exemplos de Análises

### Tecnologia
```
Marca: Apple
Concorrentes: Samsung, Xiaomi, Google
Query: "Qual o melhor smartphone para comprar em 2024?"
```

### Automotivo
```
Marca: Tesla
Concorrentes: BMW, Mercedes, Audi
Query: "Qual a melhor marca de carros elétricos de luxo?"
```

### Cloud Computing
```
Marca: AWS
Concorrentes: Azure, Google Cloud, Oracle Cloud
Query: "Qual a melhor plataforma de cloud para empresas?"
```

## 🛠️ Tecnologias Utilizadas

### Backend
- **FastAPI** - Framework web moderno e rápido
- **Pydantic** - Validação de dados
- **OpenAI SDK** - Integração com GPT-4/3.5
- **Anthropic SDK** - Integração com Claude
- **Google Generative AI** - Integração com Gemini
- **Cohere SDK** - Integração com Command

### Frontend
- **React** - Biblioteca UI
- **Axios** - Cliente HTTP
- **CSS3** - Estilização moderna

## 🔒 Segurança e Privacidade

- As API keys nunca são expostas no frontend
- Todas as requisições passam pelo backend
- Não armazenamos dados das análises
- Seguimos as melhores práticas de segurança

## 📝 Limitações

- Depende da disponibilidade das APIs das LLMs
- Custos associados ao uso das APIs (tokens)
- Análise de sentimento é baseada em palavras-chave (simples)
- Limitado pela qualidade e viés das LLMs

## 🚧 Futuras Melhorias

- [ ] Persistência de histórico de análises
- [ ] Gráficos e visualizações avançadas
- [ ] Análise de tendências ao longo do tempo
- [ ] Exportação de relatórios (PDF, CSV)
- [ ] Análise multilíngue
- [ ] Webhooks para notificações
- [ ] Sistema de cache para economizar tokens
- [ ] Análise de sentimento com NLP avançado

## 📄 Licença

Este projeto é fornecido como está, para fins educacionais e de demonstração.

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues e pull requests.

## 📧 Suporte

Para dúvidas ou sugestões, abra uma issue no repositório.

---

Desenvolvido com ❤️ usando FastAPI e React
