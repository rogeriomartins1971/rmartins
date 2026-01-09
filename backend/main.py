from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List
import uvicorn

from models import BrandAnalysisRequest, AnalysisResult, LLMResponse
from llm_service import LLMService
from analyzer import BrandAnalyzer

app = FastAPI(
    title="Brand Ranking SaaS",
    description="Analisa o ranqueamento de marcas nas respostas das principais LLMs do mercado",
    version="1.0.0"
)

# Configuração CORS para permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm_service = LLMService()
analyzer = BrandAnalyzer()


@app.get("/")
async def root():
    return {
        "message": "Brand Ranking SaaS API",
        "version": "1.0.0",
        "endpoints": {
            "analyze": "/api/analyze",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/api/analyze", response_model=AnalysisResult)
async def analyze_brand_ranking(request: BrandAnalysisRequest):
    """
    Analisa o ranqueamento de marcas nas respostas das principais LLMs.

    - **brand**: Marca principal a ser analisada
    - **competitors**: Lista de marcas concorrentes
    - **query**: Pergunta/prompt para enviar às LLMs
    - **llm_providers**: Lista de LLMs a serem consultadas
    """
    try:
        # Lista completa de marcas a serem analisadas
        all_brands = [request.brand] + request.competitors

        # Consulta todas as LLMs em paralelo
        llm_responses = await llm_service.query_all_llms(
            prompt=request.query,
            providers=request.llm_providers
        )

        # Analisa menções de marcas em cada resposta
        for response in llm_responses:
            response.mentions = analyzer.extract_brand_mentions(
                text=response.response_text,
                brands=all_brands
            )

        # Gera análise consolidada de rankings
        rankings = analyzer.analyze_rankings(llm_responses, all_brands)

        # Determina vencedor e gera resumo
        winner = analyzer.determine_winner(rankings)
        summary = analyzer.generate_summary(rankings, llm_responses)

        return AnalysisResult(
            query=request.query,
            timestamp=datetime.now().isoformat(),
            llm_responses=llm_responses,
            rankings=rankings,
            winner=winner,
            summary=summary
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar análise: {str(e)}")


@app.get("/api/providers")
async def get_available_providers():
    """Retorna lista de LLM providers disponíveis"""
    return {
        "providers": [
            {"id": "openai_gpt4", "name": "OpenAI GPT-4", "status": "available"},
            {"id": "openai_gpt35", "name": "OpenAI GPT-3.5", "status": "available"},
            {"id": "anthropic_claude", "name": "Anthropic Claude", "status": "available"},
            {"id": "google_gemini", "name": "Google Gemini", "status": "available"},
            {"id": "cohere_command", "name": "Cohere Command", "status": "available"}
        ]
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
