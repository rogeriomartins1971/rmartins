# ⚡ Quick Start

Guia rápido para começar a usar o Brand Ranking SaaS em 5 minutos.

## 🚀 Início Rápido

### 1️⃣ Clone e Configure (1 minuto)

```bash
# Execute o script de setup
./setup.sh
```

### 2️⃣ Configure API Keys (2 minutos)

Edite `backend/.env` e adicione pelo menos UMA chave de API:

```bash
nano backend/.env
```

**Você só precisa de uma para começar!** Escolha a mais fácil:

- **Google Gemini** (GRÁTIS): https://makersuite.google.com/app/apikey
- **OpenAI GPT**: https://platform.openai.com/api-keys
- **Anthropic Claude**: https://console.anthropic.com/

```env
GOOGLE_API_KEY=AI...    # Mais fácil e grátis!
# OU
OPENAI_API_KEY=sk-...
# OU
ANTHROPIC_API_KEY=sk-ant-...
```

### 3️⃣ Inicie a Aplicação (1 minuto)

```bash
./start.sh
```

Aguarde alguns segundos e acesse: **http://localhost:3000**

## 🎯 Sua Primeira Análise (1 minuto)

1. **Sua Marca**: Digite `Tesla`
2. **Concorrentes**: Adicione `BMW`, `Mercedes`, `Nissan`
3. **Pergunta**: `Quais são as melhores marcas de carros elétricos?`
4. **Clique em**: `Analisar Ranking`

Pronto! Você verá:
- 🏆 Qual marca "venceu"
- 📊 Ranking completo
- 💬 Respostas de cada LLM
- 📈 Análise de sentimento

## 💡 Exemplos Prontos

### Exemplo 1: Smartphones
```
Marca: Apple
Concorrentes: Samsung, Xiaomi, Google
Pergunta: Qual o melhor smartphone de 2024?
```

### Exemplo 2: Cloud Computing
```
Marca: AWS
Concorrentes: Azure, Google Cloud
Pergunta: Qual a melhor plataforma de cloud?
```

### Exemplo 3: Fast Food
```
Marca: McDonald's
Concorrentes: Burger King, KFC, Subway
Pergunta: Qual a melhor rede de fast food?
```

## 🔧 Comandos Úteis

```bash
# Parar a aplicação
Ctrl + C

# Reiniciar
./start.sh

# Ver logs do backend
cd backend && source venv/bin/activate && python main.py

# Ver logs do frontend
cd frontend && npm start
```

## ❓ Problemas Comuns

### "API key not found"
- Verifique se editou o arquivo `backend/.env`
- Reinicie o backend após adicionar as chaves

### "Connection refused"
- Aguarde alguns segundos após executar `./start.sh`
- Verifique se a porta 8000 não está em uso

### "Module not found"
- Execute `./setup.sh` novamente

## 📚 Próximos Passos

- Leia o [README.md](README.md) completo
- Consulte a [documentação da API](docs/API_DOCUMENTATION.md)
- Veja o [guia de setup](docs/SETUP_GUIDE.md) detalhado

---

**Dica:** Comece com Google Gemini (grátis) e depois adicione outras LLMs conforme necessário!
