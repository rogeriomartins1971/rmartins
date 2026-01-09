# 📖 Guia Completo de Configuração

## Obtendo API Keys

### OpenAI (GPT-4 / GPT-3.5)

1. Acesse [platform.openai.com](https://platform.openai.com)
2. Faça login ou crie uma conta
3. Vá em "API Keys" no menu lateral
4. Clique em "Create new secret key"
5. Copie a chave (formato: `sk-...`)
6. Adicione créditos em "Billing" se necessário

**Custo aproximado:**
- GPT-4: ~$0.03 por 1K tokens
- GPT-3.5: ~$0.002 por 1K tokens

### Anthropic (Claude)

1. Acesse [console.anthropic.com](https://console.anthropic.com)
2. Faça login ou crie uma conta
3. Vá em "API Keys"
4. Clique em "Create Key"
5. Copie a chave (formato: `sk-ant-...`)
6. Configure método de pagamento se necessário

**Custo aproximado:**
- Claude 3.5 Sonnet: ~$0.003 por 1K tokens (input)

### Google (Gemini)

1. Acesse [makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
2. Faça login com sua conta Google
3. Clique em "Create API Key"
4. Copie a chave (formato: `AI...`)

**Custo:**
- Gemini Pro: Grátis até certo limite de uso

### Cohere

1. Acesse [dashboard.cohere.com](https://dashboard.cohere.com)
2. Faça login ou crie uma conta
3. Vá em "API Keys"
4. Copie a chave de produção ou trial

**Custo:**
- Trial gratuito disponível
- Command: ~$0.001 por 1K tokens

## Instalação Detalhada

### Windows

```powershell
# Backend
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

### macOS / Linux

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

## Configuração do Ambiente

### Arquivo backend/.env

```env
# Obrigatórias (pelo menos uma)
OPENAI_API_KEY=sk-proj-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AI...
COHERE_API_KEY=...

# Opcionais
HOST=0.0.0.0
PORT=8000
```

### Arquivo frontend/.env (opcional)

```env
REACT_APP_API_URL=http://localhost:8000
```

## Testando a Instalação

### 1. Testar Backend

```bash
cd backend
source venv/bin/activate  # Windows: .\venv\Scripts\activate
python main.py
```

Acesse: http://localhost:8000/health

Deve retornar:
```json
{"status": "healthy", "timestamp": "..."}
```

### 2. Testar Frontend

```bash
cd frontend
npm start
```

Acesse: http://localhost:3000

## Solução de Problemas

### Erro: "Module not found"

**Backend:**
```bash
pip install -r requirements.txt --upgrade
```

**Frontend:**
```bash
rm -rf node_modules package-lock.json
npm install
```

### Erro: "API key not found"

- Verifique se o arquivo `.env` existe em `backend/`
- Verifique se as chaves estão corretas (sem espaços)
- Certifique-se de que o backend foi reiniciado após adicionar as chaves

### Erro: "CORS policy"

- Verifique se o backend está rodando
- Confirme que a URL do backend está correta no frontend
- O CORS já está configurado no backend para aceitar todas as origens

### Erro: "Connection refused"

- Certifique-se de que o backend está rodando na porta 8000
- Verifique se nenhum firewall está bloqueando as conexões
- Tente acessar http://localhost:8000 diretamente no navegador

## Executando em Produção

### Backend (usando Gunicorn)

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

### Frontend (build para produção)

```bash
npm run build
# Os arquivos estáticos estarão em build/
# Sirva com nginx, Apache, ou outro servidor web
```

### Docker (Opcional)

Criar `Dockerfile` para backend:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Criar `Dockerfile` para frontend:
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
CMD ["npx", "serve", "-s", "build", "-l", "3000"]
```

## Monitoramento de Custos

- Configure alertas de billing em cada plataforma
- Monitore o uso através dos dashboards das APIs
- Implemente rate limiting se necessário
- Considere cache para queries repetidas

## Backup e Recuperação

Não há persistência de dados por padrão, mas você pode:

1. Salvar resultados em banco de dados
2. Implementar logging de análises
3. Exportar resultados em JSON/CSV

## Próximos Passos

1. Configure pelo menos uma API key
2. Execute o backend e frontend
3. Faça sua primeira análise
4. Explore diferentes queries e marcas
5. Analise os resultados e insights
