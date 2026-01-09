#!/bin/bash

# Script para iniciar o Brand Ranking SaaS (Backend + Frontend)

echo "🏆 Iniciando Brand Ranking SaaS..."
echo ""

# Verificar se estamos no diretório correto
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Erro: Execute este script na raiz do projeto"
    exit 1
fi

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar e iniciar backend
echo -e "${BLUE}📡 Iniciando Backend...${NC}"
cd backend

if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Ambiente virtual não encontrado. Criando...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  Arquivo .env não encontrado. Copie .env.example para .env e configure suas API keys${NC}"
    exit 1
fi

# Iniciar backend em background
python main.py &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend iniciado (PID: $BACKEND_PID)${NC}"
echo ""

# Aguardar backend estar pronto
sleep 3

# Iniciar frontend
echo -e "${BLUE}🎨 Iniciando Frontend...${NC}"
cd ../frontend

if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}⚠️  Dependências não instaladas. Instalando...${NC}"
    npm install
fi

# Iniciar frontend
npm start &
FRONTEND_PID=$!
echo -e "${GREEN}✅ Frontend iniciado (PID: $FRONTEND_PID)${NC}"
echo ""

echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✅ Brand Ranking SaaS iniciado com sucesso!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "📡 Backend: ${BLUE}http://localhost:8000${NC}"
echo -e "🎨 Frontend: ${BLUE}http://localhost:3000${NC}"
echo ""
echo -e "Para parar os serviços, pressione ${YELLOW}Ctrl+C${NC}"
echo ""

# Aguardar por interrupção
trap "echo ''; echo 'Parando serviços...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM

# Manter script rodando
wait
